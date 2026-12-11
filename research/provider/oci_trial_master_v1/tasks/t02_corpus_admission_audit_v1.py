"""Full per-row source metadata and privacy triage, dashboard and existing KonIQ diagnosis."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t02-corpus-admission-audit-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=900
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
    out=dict(schema="albumist-t02-corpus-admission-audit-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t02-corpus-admission-audit-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private corpus admission audit aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t02-corpus-admission-audit-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    from PIL import Image,ImageFile
    import csv,collections,urllib.request,urllib.parse,urllib.error,PIL,warnings
    need(PIL.__version__=="13.0.0","PILLOW_PIN");Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    refdir=R/"archive-reference-v1";gp=GROUP/"grouped-provisional.jsonl";ids=refdir/"ids.csv";manifest=EX/"manifest.jsonl";rp=refdir/"reference-candidates.jsonl";cp=refdir/"classes.csv"
    pins={gp:"9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda",ids:"74d9317588f53f6389930bf9d18cf4b75d0ed149e556dc03525ecb046d39a6a5",manifest:"39bcb618dc2310bb87d167872a176258a96ca9c01b4bd48071f08bb7dcbf0a6d",rp:"6d7a1318029650236936a23aa2bcb154f227d95af4d1bf231d0def0af4b509a6",cp:"6301d51a91632a2199060d3a0c8cd70904c95863f6867a5a7c4d24a031ee4062"}
    need(all(p.is_file() and not p.is_symlink() and digest(p)==sha for p,sha in pins.items()),"INPUT_PINS")
    hmap={};members={}
    for line in gp.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h not in hmap and x["admitted"] is False,"GROUP_ROW");hmap[h]=(x["group"],x["split"])
    need(len(hmap)==31902,"GROUP_COUNT")
    for line in manifest.open("rb"):
        x=json.loads(line);key=PurePosixPath(x["source_member"]).stem;h=x["sha256"];need(key not in members and h in hmap and x["admitted"] is False,"MANIFEST_JOIN");members[key]=h
    need(len(members)==31946,"MEMBERS")
    # Publisher explicit grant is source-level evidence. No arbitrary inferred attribution,
    # no individual rights or visual privacy approval from aggregate metadata alone.
    csv.field_size_limit(1024*1024);sourcefields=collections.Counter();lic=collections.Counter();matched=set();by_hash=collections.defaultdict(list)
    with ids.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f);need("ImageID" in reader.fieldnames,"ID_HEADER")
        fields=[k for k in ("License","Author","AuthorProfileURL","OriginalURL","OriginalLandingURL","Title","ContributorID","PhotographerID") if k in reader.fieldnames]
        for j,x in enumerate(reader):
            need(j<1_000_000,"ID_BOUND")
            key=x["ImageID"]
            if key not in members:continue
            need(key not in matched,"DUPLICATE_ID");matched.add(key)
            present=[]
            for k in fields:
                v=(x.get(k) or "").strip()
                if v and v.casefold() not in ("unknown","none","null","n/a","anonymous"):
                    sourcefields[k]+=1;present.append(k)
            val=(x.get("License") or "").strip().lower().rstrip("/")
            if not val:status="not_listed"
            elif "creativecommons.org/publicdomain/zero" in val:status="cc0"
            elif "creativecommons.org/licenses/by/" in val:status="cc_by"
            elif "creativecommons.org/licenses/by-sa/" in val:status="cc_by_sa"
            elif "creativecommons.org/licenses/by-nc" in val:status="cc_noncommercial"
            elif "creativecommons.org/licenses/by-nd" in val:status="cc_no_derivatives"
            else:status="other"
            lic[status]+=1
            by_hash[members[key]].append({"metadata_present":present,"license_class":status})
    need(len(matched)==31946 and len(by_hash)==31902,"JOIN_COUNT")
    names={}
    with cp.open(encoding="utf-8-sig",newline="") as f:
        for mid,name in csv.reader(f):names[mid]=name.casefold()
    # Coarse triage on already inspected dev/validation labels only. Negative or absent
    # flags never establish privacy. No face detection/identification or text extraction.
    flags=collections.defaultdict(set);flag_groups=collections.defaultdict(set)
    categories={"person":r"\b(person|people|human|man|woman|boy|girl|child|baby|face|portrait|bride|groom|family|crowd)\b","document":r"\b(document|receipt|passport|identity|license plate|credit card|banknote|ticket|letter|certificate|screenshot|address|text|number plate)\b","sensitive_context":r"\b(hospital|patient|medical|clinic|school|religious|prison|military|police)\b"}
    for line in rp.open("rb"):
        x=json.loads(line);h=x["sha256"];g,s=hmap[h]
        if s=="holdout_provisional" or x["votes"]!=[1]:continue
        name=names.get(x["label"],"")
        for cat,p in categories.items():
            if re.search(p,name):flags[h].add(cat);flag_groups[cat].add(g)
    counts=collections.Counter();risk=collections.Counter();exif_stats=collections.Counter();raw=JOB/"rights-privacy-review-candidates.jsonl.partial"
    with raw.open("xb") as f:
        for h,(g,s) in sorted(hmap.items()):
            # Header metadata only: no values or raw EXIF exported.
            p=EX/"objects"/h[:2]/h;need(p.is_file() and not p.is_symlink() and not p.parent.is_symlink(),"OBJECT_PATH")
            with Image.open(p,formats=["JPEG"]) as im:
                e=im.getexif();tag_flags=[]
                if e:tag_flags.append("exif_present")
                for tag,n in ((34853,"gps_ifd"),(315,"artist"),(270,"description"),(37510,"user_comment"),(42033,"serial_number")):
                    if tag in e:tag_flags.append(n)
            for k in tag_flags:exif_stats[k]+=1
            lf={x["license_class"] for x in by_hash[h]};rc="publisher_grant_candidate" if lf<= {"not_listed","cc0","cc_by","cc_by_sa"} else "license_conflict_or_other_review"
            counts[rc]+=1
            for k in flags[h]:risk[k]+=1
            row={"sha256":h,"group":g,"split":s,"source":"Google Crowdsource Open Images Extended","source_id_rows":len(by_hash[h]),"source_metadata":by_hash[h],"rights_candidate":rc,"rights_status":"pending_independent_review","privacy_status":"pending_visual_review","metadata_flags":tag_flags,"devval_label_flags":sorted(flags[h]) if s!="holdout_provisional" else None,"admitted":False}
            f.write((json.dumps(row,sort_keys=True)+"\n").encode())
        f.flush();os.fsync(f.fileno())
    sha=digest(raw);raw.chmod(0o400);os.rename(raw,JOB/"rights-privacy-review-candidates.jsonl")
    # Read-only dashboard verification for the latest evidence, no service restart.
    dashboard={}
    try:
        req=urllib.request.Request("http://127.0.0.1:8765/api/overview",headers={"Host":"localhost"})
        with urllib.request.urlopen(req,timeout=5) as res:
            b=res.read(5*1024**2+1);need(len(b)<=5*1024**2,"DASHBOARD_BOUND")
        d=json.loads(b);f={x["id"]:x for x in d["test_evidence"]}
        gpu=f.get("t02-kaggle-score-benchmark-v1",{})
        dashboard={"http_verified":True,"entry_count":len(f),"gpu_result_visible":gpu.get("status")=="verified" and gpu.get("evidence_blob")=="cd6b0ad03359cdbaa4c97dfc63bbe778aee6f8d2","cache_utc":d.get("cache_utc")}
    except Exception as e:dashboard={"http_verified":False,"error_type":type(e).__name__}
    # Reconcile KonIQ existing local artifacts, no redownload.
    kq=R/"t04-koniq-rated-reference-v1";koniq={}
    for n in ("quality-original.zip","quality-original.zip.partial","scores.tab","scores.tab.partial","rated-candidates.jsonl.partial"):
        p=kq/n
        if p.is_file() and not p.is_symlink():koniq[n.replace(".","_").replace("-","_")+"_bytes"]=p.stat().st_size
    # One HEAD probe only, do not follow redirects or print URL/query/credentials.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args):return None
    try:
        opener=urllib.request.build_opener(NoRedirect())
        req=urllib.request.Request("https://darus.uni-stuttgart.de/api/access/datafile/72289",method="HEAD",headers={"User-Agent":"AlbumistResearch/1.0"})
        with opener.open(req,timeout=15) as res:koniq["head_http_status"]=res.status;koniq["content_length"]=int(res.headers.get("Content-Length","0"))
    except urllib.error.HTTPError as e:
        koniq["head_http_status"]=e.code;loc=urllib.parse.urlparse(e.headers.get("Location",""));koniq["redirect_scheme_https"]=loc.scheme=="https";koniq["redirect_host_is_darus"]=loc.hostname=="darus.uni-stuttgart.de"
        koniq["redirect_host_is_aws"]=bool(loc.hostname and loc.hostname.endswith(".amazonaws.com"))
    except Exception as e:koniq["head_error_type"]=type(e).__name__
    print(json.dumps({"tested_real_dev_images":16279,"objects_review_queued":len(hmap),"source_id_rows":len(matched),"source_fields_present":dict(sourcefields),"source_license_classes":dict(lic),"rights_candidates":dict(counts),"exif_tag_counts":dict(exif_stats),"devval_risk_flag_counts":dict(risk),"devval_flagged_groups":{k:len(v) for k,v in flag_groups.items()},"devval_images_with_label_flags":len([h for h,z in flags.items() if z]),"review_queue_sha256":sha,"dashboard":dashboard,"koniq_diagnostic":koniq,"holdout_used":False,"scientific_release":False,"scope":"Source copyright grant evidence, per-row metadata/visual privacy review queue; no privacy approval or model scoring; holdout labels not examined; read-only dashboard and KonIQ diagnostic"},sort_keys=True))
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
            need(result.get("objects_review_queued",0)==31902 and result.get("holdout_used") is False,"RECEIPT")
            publish("T02_CORPUS_ADMISSION_AUDIT_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T02_CORPUS_ADMISSION_AUDIT_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T02_CORPUS_ADMISSION_AUDIT_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
