"""Actual old/new research pipeline benchmark and regression controls."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"pipeline-optimization-controls-v1"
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
    out=dict(schema="albumist-pipeline-optimization-controls-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-pipeline-optimization-controls-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private research pipeline benchmark aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-pipeline-optimization-controls-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    base="c212e5d6cb346ea4c39da0189be7cfeda5ed11fa";rev="09aca3220ceab376f7a9228b36ff89b2a35588c1"
    files={
      "campaign_runner.py":(rev,"campaign_runner.py","dc18ba3aadbaccd54ab89b763b7f218a04ce4647"),
      "campaign_runner_baseline.py":(base,"campaign_runner.py","91331e5f6775a93976a343937d20ad4128b4c957"),
      "input_gate.py":(rev,"input_gate.py","423142baa7bf96c1d5bc0a21d7226ccd801e8ddd"),
      "input_gate_baseline.py":(base,"input_gate.py","248e6b4b5362b2f974c19be03c25bca8a79d9cc2"),
      "sample_plan.py":(base,"sample_plan.py","b4d639058938fc8cbb47ec78a6c0972599859b97"),
      "pipeline_optimization_controls_v1.py":(rev,"pipeline_optimization_controls_v1.py","db8e5832e89673674de734d6562fd2ba9019f4d4")}
    # Existing control blobs fetched at exact base revision and verified against
    # their Git object digest declared in the dispatch source.
    files.update({"campaign_runner_controls.py":("c212e5d6cb346ea4c39da0189be7cfeda5ed11fa","campaign_runner_controls.py","849cba1a45710f2e4b287981bea9bba8236d24f4"),"input_gate_controls.py":("c212e5d6cb346ea4c39da0189be7cfeda5ed11fa","input_gate_controls.py","c06cbf166bb103d02fdec3315dcc32466be20153")})
    src=JOB/"source";src.mkdir(mode=0o700)
    def get(x):
        n,(revision,original,pin)=x
        url="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"+revision+"/research/testsuite/master10k/"+original
        with urllib.request.urlopen(url,timeout=15) as res:
            need(res.geturl()==url,"SOURCE_REDIRECT");b=res.read(2*1024**2+1)
        need(len(b)<=2*1024**2 and hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()==pin,"SOURCE_PIN")
        compile(b,n,"exec");(src/n).write_bytes(b)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(get,files.items()))
    env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL") if k in os.environ};env["PYTHONNOUSERSITE"]="1"
    reports={}
    for n,status in (("campaign_runner_controls.py","PASS_SYNTHETIC_ORCHESTRATION_CONTROLS"),("input_gate_controls.py","PASS_SYNTHETIC_GATE_CONTROLS"),("pipeline_optimization_controls_v1.py","PIPELINE_OPTIMIZATION_CONTROLS_PASS")):
        p=subprocess.run([sys.executable,str(src/n)],cwd=str(src),env=env,capture_output=True,text=True,timeout=300)
        if p.returncode!=0:
            # Generated fixtures only. Emit exception category and named assertion, never arbitrary stderr.
            tail=p.stderr.splitlines()[-1] if p.stderr else ""
            reason=tail if len(tail)<=200 and re.fullmatch(r"[a-zA-Z0-9_ .:()\-]+",tail) else "CONTROL_FAILED"
            print(json.dumps({"failure":True,"failed_control":n,"failure_reason":reason,"returncode":p.returncode,"holdout_used":False}));return
        need(len(p.stdout)<128*1024,"CONTROL_OUTPUT");j=json.loads(p.stdout);need(j["status"]==status,"CONTROL_STATUS");reports[n]=j
    dest=JOB/"controls-raw.json";dest.write_text(json.dumps(reports,sort_keys=True));dest.chmod(0o400)
    result=reports["pipeline_optimization_controls_v1.py"];result.pop("check_names");result.pop("status")
    result.update(objects_processed=0,tested_real_dev_images=0,source_pins_verified=len(files),baseline_revision=base,candidate_revision=rev,legacy_campaign_controls=reports["campaign_runner_controls.py"]["count"],legacy_input_gate_controls=reports["input_gate_controls.py"]["count"],raw_controls_sha256=digest(dest),scope="Generated fixtures and actual old/new code execution only; no scientific admission, no production deployment or real corpus test.")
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
                publish("PIPELINE_OPTIMIZATION_CONTROLS_BLOCKED",**result);return 75
            need(result.get("checks",0)>=30 and result.get("holdout_used") is False,"RECEIPT")
            publish("PIPELINE_OPTIMIZATION_CONTROLS_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("PIPELINE_OPTIMIZATION_CONTROLS_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("PIPELINE_OPTIMIZATION_CONTROLS_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
