"""Actual passive state batching benchmark and durable execution controls."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"pipeline-state-batch-controls-v6"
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
    out=dict(schema="albumist-pipeline-state-batch-controls-v6",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-pipeline-state-batch-controls-v6.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private scheduler aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-pipeline-state-batch-controls-v6-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    import urllib.request,concurrent.futures
    files={"campaign_runner.py":("d7c42feacf9afb9ea33aab59a7982cd4dadce869","campaign_runner.py","414ce5ba9a647302b404fd7d8f3703b6ef5ee3b7"),"pipeline_state_batch_controls_v6.py":("d7c42feacf9afb9ea33aab59a7982cd4dadce869","pipeline_state_batch_controls_v6.py","242fb2435255bdb814a7b9c18dea4abf8e91834c"),"campaign_runner_baseline.py":("529b052fcc86ccded18d56163327b19a685bf39e","campaign_runner.py","24ca2dc9a1968864afb77769c95c17fddd838a6a"),"campaign_runner_controls.py":("529b052fcc86ccded18d56163327b19a685bf39e","campaign_runner_controls.py","849cba1a45710f2e4b287981bea9bba8236d24f4"),"pipeline_scheduler_controls_v4.py":("529b052fcc86ccded18d56163327b19a685bf39e","pipeline_scheduler_controls_v4.py","16f82e92cfdb1c3da971af17260e65b3f1b4b275")}
    src=JOB/"source";src.mkdir(mode=0o700)
    def get(x):
        n,(revision,original,pin)=x
        url="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"+revision+"/research/testsuite/master10k/"+original
        with urllib.request.urlopen(url,timeout=15) as res:
            need(res.geturl()==url,"SOURCE_REDIRECT");b=res.read(2*1024**2+1)
        need(len(b)<=2*1024**2 and hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()==pin,"SOURCE_PIN")
        compile(b,n,"exec");(src/n).write_bytes(b)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(get,files.items()))
    reports={}
    for n,status in (("campaign_runner_controls.py","PASS_SYNTHETIC_ORCHESTRATION_CONTROLS"),("pipeline_scheduler_controls_v4.py","PIPELINE_SCHEDULER_CONTROLS_PASS"),("pipeline_state_batch_controls_v6.py","PIPELINE_STATE_BATCH_CONTROLS_PASS")):
        p=subprocess.run([sys.executable,str(src/n)],cwd=str(src),capture_output=True,text=True,timeout=180)
        if p.returncode!=0:
            tail=p.stderr.splitlines()[-1] if p.stderr else ""
            reason=tail if len(tail)<=200 and re.fullmatch(r"[a-zA-Z0-9_ .:()\-]+",tail) else "CONTROL_FAILED"
            print(json.dumps({"failure":True,"failed_control":n,"failure_reason":reason,"returncode":p.returncode,"holdout_used":False}));return
        need(len(p.stdout)<128*1024,"CONTROL_OUTPUT");j=json.loads(p.stdout);need(j["status"]==status,"CONTROL_STATUS");reports[n]=j
    dest=JOB/"controls-raw.json";dest.write_text(json.dumps(reports,sort_keys=True));dest.chmod(0o400)
    result=reports["pipeline_state_batch_controls_v6.py"];result.pop("check_names");result.pop("status")
    result.update(objects_processed=0,tested_real_dev_images=0,source_pins_verified=len(files),baseline_revision="529b052fcc86ccded18d56163327b19a685bf39e",candidate_revision="d7c42feacf9afb9ea33aab59a7982cd4dadce869",legacy_campaign_controls=reports["campaign_runner_controls.py"]["count"],scheduler_controls=reports["pipeline_scheduler_controls_v4.py"]["checks"],raw_controls_sha256=digest(dest),scope="Generated commands only; state batching benchmark and durable receipt checks, no model execution or scientific admission.")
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
            if result.get("failure"):
                publish("PIPELINE_STATE_BATCH_CONTROLS_BLOCKED",**result);return 75
            need(result.get("checks",0)>=10 and result.get("holdout_used") is False,"RECEIPT")
            publish("PIPELINE_STATE_BATCH_CONTROLS_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("PIPELINE_STATE_BATCH_CONTROLS_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("PIPELINE_STATE_BATCH_CONTROLS_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
