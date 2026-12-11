"""Read-only quarantine manifest and image-object verification, local catalog only."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t01-jpeg-integrity-v1"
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
    out=dict(schema="albumist-t01-jpeg-integrity-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t01-jpeg-integrity-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private photo catalog verification aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t01-jpeg-integrity-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    import PIL,warnings,collections
    need(PIL.__version__=="13.0.0","PILLOW_PIN")
    Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    groups=read_json(GROUP/"status.json")
    need(groups.get("status")=="PROVISIONAL_GROUPS_VERIFIED","GROUP_STATE")
    gp=GROUP/"grouped-provisional.jsonl"
    need(gp.is_file() and not gp.is_symlink() and digest(gp)==groups.get("provisional_group_sha256"),"GROUP_HASH")
    dc=DEC/"decoded.jsonl";need(dc.is_file() and not dc.is_symlink() and digest(dc)==DEC_SHA,"DECODE_HASH")
    seen=set();candidates={};total=0
    with gp.open("rb") as f:
        for line in f:
            need(len(line)<=8192 and total<31902,"GROUP_BOUND")
            r=json.loads(line);h=r["sha256"];g=r["group"]
            need(re.fullmatch(r"[a-f0-9]{64}",h) and re.fullmatch(r"[a-f0-9]{64}",g) and h not in seen and r["admitted"] is False,"GROUP_ROW")
            seen.add(h);total+=1
            if r["split"]=="dev":candidates[g]=min(h,candidates.get(g,h))
    need(total==31902 and len(candidates)>=32,"DEV_GROUPS")
    chosen=[candidates[k] for k in sorted(candidates,key=lambda k:hashlib.sha256(("t01-v1:"+k).encode()).hexdigest())[:512]]
    chosen=set(chosen)
    catalog={}
    with dc.open("rb") as f:
        for line in f:
            r=json.loads(line)
            if r["sha256"] in chosen:
                need(r["technical_state"]=="DECODE_OK" and r["admitted"] is False,"DECODE_STATE");catalog[r["sha256"]]=r
    need(set(catalog)==chosen,"CATALOG_JOIN")
    def marker(raw):return raw.startswith(b"\xff\xd8\xff")
    def verify(raw):
        try:
            with Image.open(io.BytesIO(raw),formats=["JPEG"]) as im:im.verify()
            return True
        except Exception:return False
    def load(raw):
        try:
            with Image.open(io.BytesIO(raw),formats=["JPEG"]) as im:im.load()
            return True
        except Exception:return False
    arms={"jpeg_magic":marker,"pillow_verify":verify,"pillow_full_decode":load}
    scores={a:collections.Counter() for a in arms};elapsed={a:0 for a in arms};cases=collections.Counter()
    rawfile=JOB/"t01-dev-results.jsonl.partial"
    with rawfile.open("xb") as out:
        for h in sorted(chosen):
            p=EX/"objects"/h[:2]/h
            need(p.is_file() and not p.is_symlink() and not p.parent.is_symlink() and 128<=p.stat().st_size<=128*1024**2 and digest(p)==h,"OBJECT_HASH")
            raw=p.read_bytes()
            # Synthetic damage tier kept distinct from unchanged real input.
            caseset=[("real_intact",raw,True),("synthetic_bad_signature",b"\x00\x00\x00"+raw[3:],False),("synthetic_half_truncated",raw[:len(raw)//2],False)]
            for kind,buf,expected in caseset:
                cases[kind]+=1
                rec={"sha256":h,"case":kind,"expected_valid":expected,"arms":{}}
                for a,fn in arms.items():
                    start=time.perf_counter_ns();actual=bool(fn(buf));duration=time.perf_counter_ns()-start
                    elapsed[a]+=duration
                    key=("tp" if actual else "fn") if expected else ("fp" if actual else "tn")
                    scores[a][key]+=1
                    scores[a][kind+"_accepted"]+=int(actual)
                    rec["arms"][a]={"valid":actual,"elapsed_ns":duration}
                out.write((json.dumps(rec,sort_keys=True)+"\n").encode())
            need(shutil.disk_usage(JOB).free>=10*1024**3,"DISK_RESERVE")
        out.flush();os.fsync(out.fileno())
    sha=digest(rawfile);rawfile.chmod(0o400);os.rename(rawfile,JOB/"t01-dev-results.jsonl")
    n=len(chosen)
    need(sum(cases.values())==n*3 and all(sum(s[k] for k in ("tp","tn","fp","fn"))==n*3 for s in scores.values()),"COUNT")
    result={"tested_real_dev_images":n,"synthetic_corruption_cases":2*n,"case_counts":dict(cases),"arms":{a:{**dict(s),"false_accept_rate":s["fp"]/(2*n),"false_reject_rate":s["fn"]/n,"elapsed_seconds":round(elapsed[a]/1e9,4)} for a,s in scores.items()},"raw_results_sha256":sha,"group_manifest_sha256":groups["provisional_group_sha256"],"holdout_used":False,"scientific_release":False,"scope":"T01 development technical regression; no model or original/native comparison"}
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
            need(32<=result.get("tested_real_dev_images",0)<=512 and result.get("holdout_used") is False,"RECEIPT")
            publish("T01_DEV_COMPARISON_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T01_COMPARISON_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T01_DEV_COMPARISON_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
