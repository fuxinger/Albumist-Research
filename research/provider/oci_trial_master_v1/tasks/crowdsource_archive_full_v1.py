"""One bounded full-archive acquisition on the existing master, quarantine only.
The short queue task launches one specifically scoped worker with its own deadline.
A durable exclusive launch record prevents duplicate starts even after a crash.
"""
import base64, datetime as dt, fcntl, hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
R=Path.home()/".albumist-oci"
ROOT=R/"public-corpus"
OUT=ROOT/"master30k_crowdsource_bulk"
JOB=R/"archive-full-v1"
EXPECTED=805306368
SIZE=6445457585
FLOOR=8*1024**3+512*1024**2
HARD_SECONDS=1500
BASE="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"
DOWN=BASE+"de515447fba4ad2efa4536c3488517a16167e459/research/testsuite/master10k/acquire_crowdsource_archive.py"
HELPER=BASE+"11116d1a6e64ca9f85dcb5cb3ff29cabc5a08c2a/research/provider/oci_trial_master_v1/tasks/crowdsource_archive_continue_01.py"
def need(ok,msg):
    if not ok: raise ValueError(msg)
def get(url,blob,dest):
    with urllib.request.urlopen(url,timeout=10) as f:
        need(f.geturl()==url,"redirect")
        b=f.read(65537)
    need(len(b)<=65536 and hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()==blob,"source digest")
    dest.write_bytes(b)
def load(p,name):
    s=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def state():
    s=json.loads((OUT/"state.json").read_text())
    need(s["identity"]["size"]==SIZE and type(s["committed_bytes"]) is int and EXPECTED<=s["committed_bytes"]<=SIZE,"unexpected checkpoint")
    return s
def check_space(free,remaining):
    need(remaining>0 and free>=FLOOR+remaining,"full remaining archive cannot fit with retained reserve")
def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()
def report(status,**details):
    x=dict(schema="albumist-archive-full-v1",status=status,utc=utc(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(x,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    sys.path.insert(0,str(R))
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    phase="started" if status=="RUNNING" else "terminal"
    with tempfile.TemporaryDirectory(prefix="archive-full-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo"
        r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-full-v1.json"
        need(not dest.is_symlink(),"unsafe target")
        dest.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Archive full workload evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-full-v1-"+phase).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
def publisher_md5(part,header):
    # Fail closed if publisher supplied no MD5; self-computed digest is not publisher verification.
    values=[v.strip()[4:] for v in (header or "").split(",") if v.strip().startswith("md5=")]
    need(len(values)==1,"publisher MD5 unavailable")
    h=hashlib.md5(usedforsecurity=False)
    with part.open("rb") as f:
        for b in iter(lambda:f.read(8*1024**2),b""):h.update(b)
    need(base64.b64encode(h.digest()).decode()==values[0],"publisher MD5 mismatch")
    return True
def worker():
    with (JOB/"worker.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        sys.path.insert(0,str(R))
        import telemetry as t
        need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"deadline")
        s=state()
        need(s["committed_bytes"]==EXPECTED,"checkpoint changed before start")
        remaining=SIZE-EXPECTED
        check_space(shutil.disk_usage(OUT).free,remaining)
        report("RUNNING",committed_bytes=EXPECTED,retained_free_bytes=FLOOR,hard_seconds=HARD_SECONDS)
        try:
            m=load(JOB/"acquire.py","archive_source")
            m.MIN_FREE=FLOOR;m.BUDGET=remaining;m.SECONDS=1200
            result=m.run(ROOT,remaining,1200)
            n=result["committed_bytes"]
            need(EXPECTED<n<=SIZE and n-EXPECTED==result["new_bytes"],"byte delta")
            need(result["admitted_images"]==0 and not result["model_tests_authorized"],"admission forbidden")
            need(state()["committed_bytes"]==n,"checkpoint mismatch")
            if n==SIZE:
                need(result["archive_sha256"] is not None,"missing digest")
                publisher_md5(OUT/(m.OBJECT+".part"),result["archive_identity"].get("publisher_hash"))
                report("ARCHIVE_BYTES_AND_PUBLISHER_MD5_VERIFIED_QUARANTINE",committed_bytes=n,new_bytes=n-EXPECTED,archive_sha256=result["archive_sha256"],publisher_md5_verified=True,structure_verified=False,free_bytes=shutil.disk_usage(OUT).free)
            else:
                report("PARTIAL_RESUMABLE_ARCHIVE",committed_bytes=n,new_bytes=n-EXPECTED,free_bytes=shutil.disk_usage(OUT).free)
        except Exception as e:
            report("RECONCILE_CHECKPOINT_BEFORE_RETRY",error_type=type(e).__name__)
            return 75
    return 0
def launch():
    need(os.getuid()!=0,"no root")
    sys.path.insert(0,str(R))
    import telemetry as t
    need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"deadline")
    need(state()["committed_bytes"]==EXPECTED,"unexpected initial checkpoint")
    check_space(shutil.disk_usage(OUT).free,SIZE-EXPECTED)
    JOB.mkdir(mode=0o700) # exclusive; any existing job requires reconciliation, never repeat
    get(DOWN,"f58fab19d6b34f1672d4c4eca4d6ac24ab7b6db6",JOB/"acquire.py")
    get(HELPER,"4a0d215642d0d90011fe591df5c96669d2d8d7d3",JOB/"helper.py")
    helper=load(JOB/"helper.py","archive_fixture_helper")
    with tempfile.TemporaryDirectory(prefix="archive-full-fixtures-",dir=str(JOB)) as tmp:
        root=Path(tmp)
        need(helper.fixtures(helper.load(JOB/"acquire.py"),root)==7,"regression fixture count")
        p=root/"md5-test";p.write_bytes(b"test")
        need(publisher_md5(p,"crc32c=abc,md5=CY9rzUYh03PK3k6DJie09g=="),"publisher fixture")
        for fn in (lambda:publisher_md5(p,"md5=wrong"),lambda:publisher_md5(p,None),lambda:check_space(FLOOR+9,10)):
            try:fn()
            except ValueError:pass
            else:raise AssertionError("fail-closed fixture")
        check_space(FLOOR+10,10)
    shutil.copyfile(__file__,JOB/"worker.py")
    (JOB/"launch.json").write_text(json.dumps({"utc":utc(),"hard_seconds":HARD_SECONDS,"fixture_checks":12,"scope":"single public archive, no extraction or cloud changes"})+"\n")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2)
    need(proc.poll() is None,"worker exited during launch")
    print("ARCHIVE_WORKER_LAUNCHED_NOT_COMPLETED",flush=True)
    return 0
if __name__=="__main__":
    sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
