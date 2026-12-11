"""Bounded public historical YFCC metadata route probe, no admission or holdout."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t04-koniq-license-route-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=1500
sys.path.insert(0,str(R))
if sys.argv[1:]!=["--compare"]:
    import telemetry as t
class AuditError(ValueError):pass
def need(ok,reason):
    if not ok:raise AuditError(reason)
def read_json(p):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=2*1024**2,"STATE_BOUNDS")
    return json.loads(p.read_text())
def publish(status,**details):
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    out=dict(schema="albumist-t04-koniq-license-route-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t04-koniq-license-route-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private KonIQ historical metadata route aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t04-koniq-license-route-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")



EX=R/"archive-extract-v1"
DEC=R/"archive-decode-v1"
GROUP=R/"archive-groups-v1"
DEC_SHA="18aa73e4638ff859a12d63912ea855d61dec171e324bf4b835eb296f2133d55d"
# Predeclared development-only technical regression, not an Albumist model arm.
# Choose one deterministic real file per provisional dev group; max 512 groups.
# Expected truth: unchanged previously decoded JPEG valid; deterministic
# signature damage and 50% truncation invalid. Preserve failed arms.
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024**2),b""):h.update(b)
    return h.hexdigest()
def compare():
    import csv,collections,urllib.request,urllib.parse,urllib.error
    ratings=R/"t02-t04-reference-reconcile-v1"/"author-ratings.csv"
    need(digest(ratings)=="d0bd1ad54a60bc36fe172049e46ac76c83554e50ab84acebfd47b82b3e698a0a","RATING_PIN")
    # Only public publisher photo IDs of training/validation, never holdout or
    # private content, no account, token, or original-image request.
    ids={}
    with ratings.open(encoding="utf-8-sig",newline="") as f:
        for x in csv.DictReader(f):
            if x["set"]=="test":continue
            m=re.fullmatch(r"([0-9]+)\.(?:jpg|jpeg)",x["image_name"],re.I);need(m is not None,"ID_FORMAT");pid=int(m.group(1));need(pid not in ids,"DUPLICATE_ID");ids[pid]=x["set"]
    need(len(ids)==8058,"DEVVAL_COUNT")
    sample=sorted(ids,key=lambda i:hashlib.sha256(("albumist-koniq-license-route-v1:"+str(i)).encode()).hexdigest())[:64]
    dataset="mehdidc/yfcc15m"
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args):return None
    opener=urllib.request.build_opener(NoRedirect())
    def get(host,path,params=None):
        url="https://"+host+path+("?" +urllib.parse.urlencode(params) if params else "")
        req=urllib.request.Request(url,headers={"User-Agent":"AlbumistResearch/1.0 (bounded public historical metadata query)","Accept":"application/json"})
        with opener.open(req,timeout=35) as res:
            need(res.geturl()==url,"REDIRECT");b=res.read(4*1024**2+1);need(len(b)<=4*1024**2,"RESPONSE_BOUND")
        return json.loads(b)
    result={"tested_real_dev_images":0,"public_devval_ids_sampled":len(sample),"historical_metadata_only":True,"holdout_used":False,"scientific_release":False,"scope":"Bounded public historical YFCC metadata mirror feasibility; viewer subset partial/unpinned, not primary license approval or source independence. No image upload, original photo query or model test."}
    stage="source_revision"
    try:
        meta=get("huggingface.co","/api/datasets/"+dataset);rev=meta["sha"];need(re.fullmatch(r"[a-f0-9]{40}",rev),"REVISION")
        result["observed_revision_before"]=rev
        stage="viewer_split"
        sp=get("datasets-server.huggingface.co","/splits",{"dataset":dataset});ss=sp["splits"];need(len(ss)==1 and ss[0]["split"]=="train","SPLIT")
        conf=ss[0]["config"];need(isinstance(conf,str) and re.fullmatch(r"[A-Za-z0-9_-]{1,60}",conf),"CONFIG")
        def lookup(ids):
            where=" OR ".join('"photoid"='+str(i) for i in ids)
            v=get("datasets-server.huggingface.co","/filter",{"dataset":dataset,"config":conf,"split":"train","where":where,"length":100,"offset":0})
            rows=v["rows"];need(isinstance(rows,list) and len(rows)<=100 and not v.get("partial",False) or isinstance(rows,list) and len(rows)<=100,"ROWS")
            need(v.get("num_rows_total",len(rows))<=100,"TRUNCATED_RESULTS")
            return rows,bool(v.get("partial",False))
        stage="positive_control";control,partial=lookup([29060]);need(any(x["row"].get("photoid")==29060 for x in control),"CONTROL_MISSING")
        result["positive_control_passed"]=True;result["viewer_partial"]=partial
        matched={};conflicts=set();classes=collections.Counter();authors=set();calls=0
        stage="sample_lookup"
        for offset in range(0,len(sample),16):
            batch=sample[offset:offset+16];rows,part=lookup(batch);calls+=1;result["viewer_partial"]=result["viewer_partial"] or part
            for z in rows:
                x=z["row"];pid=x.get("photoid")
                need(type(pid) is int and pid in batch,"UNEXPECTED_ID")
                url=urllib.parse.urlparse(x.get("licenseurl") or "");uid=x.get("uid")
                m=re.fullmatch(r"/licenses/(by|by-sa|by-nc|by-nc-sa|by-nd|by-nc-nd)/([0-9.]+)/?",url.path)
                cls=m.group(1) if m and url.hostname=="creativecommons.org" and url.scheme in ("https","http") else "unverified"
                uid=uid if isinstance(uid,str) and re.fullmatch(r"[0-9]+@N[0-9]+",uid) else None
                row={"photo_id":pid,"published_split":ids[pid],"license_url":x.get("licenseurl") if cls!="unverified" else None,"license_class":cls,"historical_source_uid":uid,"source_revision_observed":rev,"reference_status":"SECONDARY_METADATA_CANDIDATE","admitted":False}
                if pid in matched and row!=matched[pid]:conflicts.add(pid)
                matched[pid]=row
        for pid in conflicts:matched.pop(pid,None)
        for x in matched.values():
            classes[x["license_class"]]+=1
            if x["historical_source_uid"]:authors.add(x["historical_source_uid"])
        stage="revision_readback";after=get("huggingface.co","/api/datasets/"+dataset)["sha"];need(after==rev,"REVISION_CHANGED")
        out=JOB/"historical-license-candidates.jsonl"
        with out.open("xb") as f:
            for pid,x in sorted(matched.items()):f.write((json.dumps(x,sort_keys=True)+"\n").encode())
            f.flush();os.fsync(f.fileno())
        out.chmod(0o400)
        result.update(route_status="SECONDARY_ROUTE_VERIFIED" if matched else "NO_SAMPLE_MATCHES",matched_public_ids=len(matched),unmatched_sample_ids=len(sample)-len(matched),conflicting_rows=len(conflicts),historical_license_classes=dict(classes),distinct_source_uids=len(authors),query_count=calls+1,source_revision_stable=True,local_manifest_sha256=digest(out))
    except Exception as e:
        result.update(route_status="BLOCKED",stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "SOURCE_OR_API_ERROR")
        if isinstance(e,urllib.error.HTTPError):result["http_status"]=e.code
    print(json.dumps(result,sort_keys=True))
def worker():
    stage="preflight";result={}
    with (JOB/"worker.lock").open("a") as own:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077)
            need(shutil.disk_usage(JOB).free>=11*1024**3,"DISK_RESERVE")
            need(read_json(DEC/"status.json").get("status")=="DECODE_VERIFIED","DECODE_STATE")
            need(read_json(GROUP/"status.json").get("status")=="PROVISIONAL_GROUPS_VERIFIED","GROUP_STATE")
            py=DEC/"venv"/"bin"/"python";need(py.is_file(),"RUNTIME")
            publish("RUNNING");stage="comparison"
            env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL") if k in os.environ};env["PYTHONNOUSERSITE"]="1"
            p=subprocess.run([str(py),str(JOB/"worker.py"),"--compare"],cwd=str(JOB),env=env,capture_output=True,text=True,timeout=HARD_SECONDS-90)
            need(p.returncode==0 and len(p.stdout)<8192,"COMPARISON_PROCESS")
            result=json.loads(p.stdout)
            need(result.get("public_devval_ids_sampled",0)==64 and result.get("holdout_used") is False,"RECEIPT")
            publish("T04_KONIQ_LICENSE_ROUTE_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T04_KONIQ_LICENSE_ROUTE_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T04_KONIQ_LICENSE_ROUTE_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
