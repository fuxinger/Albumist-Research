"""Reconcile the prior stopped workload, then conditionally finish the public archive.
No extraction, image admission, root access, resource changes or server shutdown.
One launch, one writer, 25-minute maximum; no automatic retry after failure.
"""
import base64, datetime as dt, fcntl, hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
R=Path.home()/".albumist-oci"
ROOT=R/"public-corpus"
OUT=ROOT/"master30k_crowdsource_bulk"
OLD=R/"archive-full-v1"
JOB=R/"archive-reconcile-resume-v2"
SIZE=6445457585
FLOOR=8*1024**3+512*1024**2
HARD_SECONDS=1500
sys.path.insert(0,str(R))
import telemetry as t
def need(ok,msg):
    if not ok: raise ValueError(msg)
def read(p):
    need(not p.is_symlink() and p.stat().st_size<=2*1024**2,"unsafe local state")
    return json.loads(p.read_text())
def load(path,blob,name):
    need(not path.is_symlink() and path.stat().st_size<=65536,"unsafe pinned source")
    b=path.read_bytes()
    need(hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()==blob,"source digest")
    s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def report(status,**details):
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    x=dict(schema="albumist-archive-reconcile-resume-v2",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(x,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    phase="started" if status=="RUNNING_RECONCILED" else "terminal"
    with tempfile.TemporaryDirectory(prefix="archive-v2-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo"
        r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-reconcile-resume-v2.json"
        need(not dest.is_symlink(),"unsafe target")
        dest.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Archive reconciliation and resume evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-reconcile-resume-v2-"+phase).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
def checkpoint(m):
    s=read(OUT/"state.json")
    n=s["committed_bytes"]
    need(type(n) is int and 0<=n<=SIZE and s["identity"]["size"]==SIZE,"checkpoint range")
    part=OUT/(m.OBJECT+".part")
    need(not part.is_symlink(),"unsafe archive")
    with part.open("rb") as f:
        pos=0
        for c in s["chunks"]:
            need(c["start"]==pos and type(c["bytes"]) is int and 0<c["bytes"]<=m.CHUNK,"checkpoint discontinuity")
            raw=f.read(c["bytes"])
            need(len(raw)==c["bytes"] and hashlib.sha256(raw).hexdigest()==c["sha256"],"checkpoint hash mismatch")
            pos+=len(raw)
        need(pos==n and part.stat().st_size>=n,"checkpoint coverage")
    return s,part
def md5_matches(part,header):
    expected=[v.strip()[4:] for v in (header or "").split(",") if v.strip().startswith("md5=")]
    if not expected:return None
    need(len(expected)==1,"ambiguous publisher MD5")
    h=hashlib.md5(usedforsecurity=False)
    with part.open("rb") as f:
        for b in iter(lambda:f.read(8*1024**2),b""):h.update(b)
    return base64.b64encode(h.digest()).decode()==expected[0]
def worker():
    stage="preflight"; n=None
    with (JOB/"worker.lock").open("a") as own,(OLD/"worker.lock").open("rb") as prior:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB)
        fcntl.flock(prior,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"deadline")
            need(read(OLD/"status.json")["status"]=="RECONCILE_CHECKPOINT_BEFORE_RETRY","prior terminal absent")
            m=load(OLD/"acquire.py","f58fab19d6b34f1672d4c4eca4d6ac24ab7b6db6","archive_pinned")
            helper=load(OLD/"helper.py","4a0d215642d0d90011fe591df5c96669d2d8d7d3","archive_fixture_helper")
            with tempfile.TemporaryDirectory(prefix="fixtures-",dir=str(JOB)) as tmp:
                need(helper.fixtures(helper.load(OLD/"acquire.py"),Path(tmp))==7,"fixture count")
            m.MIN_FREE=FLOOR
            stage="checkpoint_hashes"
            with (OUT/"writer.lock").open("rb") as lock:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                s,part=checkpoint(m);n=s["committed_bytes"]
                need(n>=805306368,"checkpoint regressed")
                stage="publisher_identity"
                need(m.identity(m.OBJECT)==s["identity"],"publisher identity changed")
                need([m.identity(m.IDS),m.identity(m.LABELS)]==s["metadata_objects"],"metadata changed")
                stage="space"
                need(shutil.disk_usage(OUT).free>=FLOOR+SIZE-n,"insufficient disk reserve")
                if n<SIZE:
                    stage="next_range_probe"
                    need(len(m.range_bytes(s["identity"],n,min(n+1048575,SIZE-1)))==min(1048576,SIZE-n),"range probe")
            # The prior exception text was not exported. Recovery is conditional on
            # independent validation, not an assertion that the old cause is known.
            report("RUNNING_RECONCILED",committed_bytes=n,checkpoint_hashes_verified=True,publisher_identity_verified=True,fixture_checks=7,prior_error_cause_known=False,free_bytes=shutil.disk_usage(OUT).free)
            stage="download"
            if n<SIZE:
                m.BUDGET=SIZE-n;m.SECONDS=1100
                result=m.run(ROOT,SIZE-n,1100)
                final=result["committed_bytes"]
                need(n<final<=SIZE and final-n==result["new_bytes"],"byte delta")
                need(result["admitted_images"]==0 and not result["model_tests_authorized"],"admission forbidden")
            else:final=n
            stage="final_checkpoint"
            with (OUT/"writer.lock").open("rb") as lock:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                s,part=checkpoint(m)
                need(s["committed_bytes"]==final,"final checkpoint mismatch")
                if final==SIZE:
                    need(part.stat().st_size==SIZE,"final archive length")
                    stage="publisher_checksum"
                    verified=md5_matches(part,s["identity"].get("publisher_hash"))
                    need(verified is not False,"publisher checksum mismatch")
                    status="ARCHIVE_BYTES_AND_PUBLISHER_MD5_VERIFIED_QUARANTINE" if verified else "ARCHIVE_BYTES_COMPLETE_PUBLISHER_CHECKSUM_UNVERIFIED"
                else:
                    status="PARTIAL_RESUMABLE_ARCHIVE";verified=None
            report(status,initial_bytes=n,committed_bytes=final,new_bytes=final-n,publisher_md5_verified=verified,structure_verified=False,free_bytes=shutil.disk_usage(OUT).free)
            return 0
        except Exception as e:
            # Only fixed stage names and exception class leave host, not raw logs.
            report("RECONCILIATION_BLOCKED_NO_RETRY",stage=stage,error_type=type(e).__name__,last_verified_initial_bytes=n)
            return 75
def launch():
    need(os.getuid()!=0,"no root")
    need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"deadline")
    need(read(OLD/"status.json")["status"]=="RECONCILE_CHECKPOINT_BEFORE_RETRY","prior terminal absent")
    with (OLD/"worker.lock").open("rb") as prior,(OUT/"writer.lock").open("rb") as writer:
        fcntl.flock(prior,fcntl.LOCK_EX|fcntl.LOCK_NB)
        fcntl.flock(writer,fcntl.LOCK_EX|fcntl.LOCK_NB)
        JOB.mkdir(mode=0o700)
        shutil.copyfile(__file__,JOB/"worker.py")
        (JOB/"launch.json").write_text(json.dumps({"hard_seconds":HARD_SECONDS,"scope":"conditional single archive recovery"})+"\n")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2)
    need(proc.poll() is None,"worker exited during launch")
    print("RECOVERY_WORKER_LAUNCHED_NOT_COMPLETED",flush=True)
    return 0
if __name__=="__main__":
    sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
