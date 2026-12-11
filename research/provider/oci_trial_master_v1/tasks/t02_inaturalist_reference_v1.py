"""Bounded public CC0 iNaturalist independent source candidate acquisition. Local quarantine only."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t02-inaturalist-reference-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=1200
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
    out=dict(schema="albumist-t02-inaturalist-reference-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t02-inaturalist-reference-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private independent source candidate aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t02-inaturalist-reference-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    from PIL import Image,ImageOps,ImageFile
    import PIL,warnings,collections,urllib.request,urllib.parse,urllib.error
    need(PIL.__version__=="13.0.0","PILLOW_PIN")
    Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    dc=DEC/"decoded.jsonl";need(dc.is_file() and not dc.is_symlink() and digest(dc)==DEC_SHA,"DECODE_HASH")
    prior_sha=set();prior_dh=set()
    with dc.open("rb") as f:
        for line in f:
            z=json.loads(line);need(z["technical_state"]=="DECODE_OK" and z["admitted"] is False,"DECODE_STATE")
            prior_sha.add(z["sha256"]);prior_dh.add(int(z["dhash64"],16))
    need(len(prior_sha)==31902,"DECODE_COUNT")
    # iNaturalist separate source, three natural taxa strata, only CC0 both
    # observation and individual photo; research grade is candidate species truth,
    # not proof of independently adjudicated complete object labels.
    # https://github.com/inaturalist/inaturalist-open-data
    # https://www.inaturalist.org/pages/api+recommended+practices
    # No coordinates, raw user identifiers, names, private data or API tokens
    # saved to Git or sent to external endpoints.
    strata=("Aves","Insecta","Plantae")
    counts=collections.Counter();accepted=collections.Counter();users=set();taxa=set();photos=set();observations=set();new_hash=set();new_dh=set()
    objects=JOB/"objects";objects.mkdir(mode=0o700)
    manifest=JOB/"reference-candidates.jsonl.partial"
    max_total=64*1024**2;total_bytes=0
    user_agent="AlbumistResearch/1.0 (bounded public CC0 reference research)"
    def get(url,limit,host):
        req=urllib.request.Request(url,headers={"User-Agent":user_agent,"Accept":"application/json" if host=="api.inaturalist.org" else "image/jpeg"})
        with urllib.request.urlopen(req,timeout=18) as res:
            u=urllib.parse.urlparse(res.geturl());need(u.scheme=="https" and u.hostname==host,"HOST_BOUND")
            data=res.read(limit+1);need(len(data)<=limit,"DOWNLOAD_BOUND");return data
    def imagehash(data):
        with Image.open(io.BytesIO(data),formats=["JPEG"]) as im:
            need(im.format=="JPEG" and im.width>0 and im.height>0 and im.width*im.height<=60_000_000,"IMAGE_LIMIT");im.verify()
        with Image.open(io.BytesIO(data),formats=["JPEG"]) as im:
            im.load();w,h=im.size
            im=ImageOps.exif_transpose(im).convert("L").resize((9,8),Image.Resampling.LANCZOS)
            vals=list(im.getdata());bits=0
            for y in range(8):
                for x in range(8):bits=(bits<<1)|int(vals[y*9+x]>vals[y*9+x+1])
        return w,h,bits
    with manifest.open("xb") as out:
        for stratum in strata:
            query=urllib.parse.urlencode({"quality_grade":"research","license":"cc0","photo_license":"cc0","rank":"species","iconic_taxa[]":stratum,"per_page":80,"order_by":"id","order":"desc","created_d2":"2026-12-10"})
            url="https://api.inaturalist.org/v1/observations?"+query
            time.sleep(1.05)
            try:
                raw=get(url,12*1024**2,"api.inaturalist.org");rows=json.loads(raw)["results"];need(isinstance(rows,list) and len(rows)<=80,"API_SHAPE")
            except (OSError,ValueError,KeyError,TypeError) as e:
                counts["api_error"]+=1
                continue
            counts["api_batches"]+=1;counts["observations_seen"]+=len(rows)
            for row in rows:
                if accepted[stratum]>=20:break
                if row.get("quality_grade")!="research" or row.get("license_code")!="cc0":counts["license_or_grade_rejected"]+=1;continue
                tax=row.get("taxon") or {};user=row.get("user") or {}
                uid=user.get("id");tid=tax.get("id");oid=row.get("id")
                if not all(type(v) is int and v>0 for v in (uid,tid,oid)) or tax.get("rank")!="species" or tax.get("iconic_taxon_name")!=stratum:counts["taxon_or_group_rejected"]+=1;continue
                if uid in users or tid in taxa or oid in observations:counts["group_rejected"]+=1;continue
                chosen=None
                for photo in row.get("photos",[]):
                    pid=photo.get("id")
                    if photo.get("license_code")!="cc0" or type(pid) is not int or pid<=0 or pid in photos:continue
                    u=urllib.parse.urlparse(photo.get("url") or "")
                    if u.scheme=="https" and u.hostname=="inaturalist-open-data.s3.amazonaws.com" and re.fullmatch(r"/photos/"+str(pid)+r"/(?:square|small|medium|large|original)\.jpe?g",u.path,re.I):
                        chosen=(pid,"https://inaturalist-open-data.s3.amazonaws.com/photos/"+str(pid)+"/medium."+u.path.rsplit(".",1)[-1]);break
                if chosen is None:counts["no_cc0_open_photo"]+=1;continue
                pid,purl=chosen
                time.sleep(1.05)
                try:
                    data=get(purl,2*1024**2,"inaturalist-open-data.s3.amazonaws.com")
                    total_bytes+=len(data);need(total_bytes<=max_total,"TOTAL_BOUND")
                    h=hashlib.sha256(data).hexdigest();w,ht,dh=imagehash(data)
                except (OSError,ValueError,TypeError) as e:
                    counts["download_decode_error"]+=1;continue
                if h in prior_sha or h in new_hash:counts["exact_overlap"]+=1;continue
                if any((dh^v).bit_count()<=4 for v in prior_dh|new_dh):counts["perceptual_overlap_candidate"]+=1;continue
                p=objects/h;need(not p.exists() and shutil.disk_usage(JOB).free>=10*1024**3+len(data),"DISK_RESERVE")
                with p.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
                p.chmod(0o400)
                # Opaque local group keyed from the provider's observer ID;
                # no identity inference, no coordinates or contributor names.
                group=hashlib.sha256(("albumist-inat-source-v1:"+str(uid)).encode()).hexdigest()
                rec={"sha256":h,"bytes":len(data),"width":w,"height":ht,"dhash64":format(dh,"016x"),"source":"iNaturalist","observation_id":oid,"photo_id":pid,"taxon_id":tid,"stratum":stratum,"observation_license":"cc0","photo_license":"cc0","quality_grade":"research","source_group":group,"source_url":purl,"reference_state":"PENDING_INDEPENDENT_REVIEW","admitted":False}
                out.write((json.dumps(rec,sort_keys=True)+"\n").encode());out.flush();os.fsync(out.fileno())
                users.add(uid);taxa.add(tid);observations.add(oid);photos.add(pid);new_hash.add(h);new_dh.add(dh);accepted[stratum]+=1
    sha=digest(manifest);manifest.chmod(0o400);os.rename(manifest,JOB/"reference-candidates.jsonl")
    n=sum(accepted.values());need(n==len(users)==len(taxa)==len(new_hash)==len(photos),"GROUP_COUNTS")
    result={"actual_cc0_images":n,"distinct_source_observer_groups":len(users),"distinct_taxa":len(taxa),"strata_counts":dict(accepted),"screen_counts":dict(counts),"downloaded_bytes":total_bytes,"source_manifest_sha256":sha,"cross_corpus_exact_and_dhash_screened":True,"independent_source_holdout_verified":False,"holdout_used":False,"scientific_release":False,"source":"iNaturalist","scope":"New public CC0 source candidates with research-grade taxon labels, quarantine only; no model testing"}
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
            need(1<=result.get("actual_cc0_images",0)<=60 and result.get("holdout_used") is False,"RECEIPT")
            publish("T02_INDEPENDENT_SOURCE_CANDIDATES_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T02_REFERENCE_SOURCE_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T02_REFERENCE_SOURCE_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
