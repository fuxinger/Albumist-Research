"""Actual old/new feature extraction benchmark and regression controls."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"pipeline-extraction-controls-v2"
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
    out=dict(schema="albumist-pipeline-extraction-controls-v2",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-pipeline-extraction-controls-v2.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private feature extraction benchmark aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-pipeline-extraction-controls-v2-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    files={"campaign_runner.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","campaign_runner.py","4486ede27135e5c998672402af6a73fe7f5394b0"),"input_gate.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","input_gate.py","41c682fcc4b3b698dfec2b790b4e5ef260dea118"),"sample_plan.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","sample_plan.py","b4d639058938fc8cbb47ec78a6c0972599859b97"),"frozen_media_reader.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","frozen_media_reader.py","8c7a475e98a42e509d802dd50ce13aaf0ece817f"),"extract_classical.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","extract_classical.py","5342e65dc55e9b6096a22349070c4c2059afd239"),"extract_approved.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","extract_approved.py","f30d9de24f44284ebd2a22c58ec5edcb167f67a4"),"stage_adapter.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","stage_adapter.py","566f19a3548f47b0600be5dfe81ccae8261e6809"),"build_registry.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","build_registry.py","bad1f32a32a78bbdd90d8b9d0b89446f78b6b822"),"autonomous_runner.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","autonomous_runner.py","f157cbbfa285850fe573dd69819d3cb697301c13"),"coverage_launch_gate.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","coverage_launch_gate.py","1f67e178dc69d2aad7c5e57743f103b927f4a035"),"validate_expanded_coverage.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","validate_expanded_coverage.py","b6fd1c69495d35aa3ce874c4a88b789e53bea168"),"owner_expanded_candidate_pool.json":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","owner_expanded_candidate_pool.json","5c6aec8245e829b2a3e60dda4527e820b210e35a"),"expanded_test_coverage.json":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","expanded_test_coverage.json","287e1f6ebed8bbea293a4356ac2b8bad663b616c"),"autonomous_runner_v2_controls.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","autonomous_runner_v2_controls.py","7deff5cc1225d937e0911299f5968758d774ef17"),"campaign_runner_controls.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","campaign_runner_controls.py","849cba1a45710f2e4b287981bea9bba8236d24f4"),"input_gate_controls.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","input_gate_controls.py","c06cbf166bb103d02fdec3315dcc32466be20153"),"pipeline_extraction_controls_v2.py":("5bfbd5d442442bf8318441d0ed669c8f43cbadbb","pipeline_extraction_controls_v2.py","03463ffa3c1e895bbb3f34af7e16cf94811739dc"),"extract_classical_baseline.py":("98b6cf67cee0b2f879c0f21a3875b913c690faa2","extract_classical.py","a753d6b249c4c11b72f8a9f5189e35349023cad2")}
    src=JOB/"albumist_autorunner_v2";src.mkdir(mode=0o700)
    def get(x):
        n,(revision,original,pin)=x
        url="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"+revision+"/research/testsuite/master10k/"+original
        with urllib.request.urlopen(url,timeout=15) as res:
            need(res.geturl()==url,"SOURCE_REDIRECT");b=res.read(4*1024**2+1)
        need(len(b)<=4*1024**2 and hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()==pin,"SOURCE_PIN")
        if n.endswith(".py"):compile(b,n,"exec")
        (src/n).write_bytes(b)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(get,files.items()))
    py=R/"generated-multisuite-stress-v1"/"venv"/"bin"/"python";need(py.is_file(),"EXISTING_RUNTIME")
    env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL") if k in os.environ}
    env.update(PYTHONNOUSERSITE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
    probe=subprocess.run([str(py),"-c","import numpy,PIL;assert numpy.__version__=='2.2.6' and PIL.__version__=='13.0.0'"],capture_output=True,env=env,timeout=15)
    need(probe.returncode==0,"RUNTIME_PIN")
    # Explicit blocked synthetic supervisor fixture; never access real admission state.
    (JOB/"master10k_admission").mkdir();(JOB/"master10k_admission"/"summary.json").write_text(json.dumps({"scope":"SYNTHETIC_BLOCKED_CONTROL_ONLY","model_tests_authorized":False,"rights_review_complete":False,"privacy_review_complete":False,"source_independent_holdout_complete":False}))
    reports={}
    for n,status in (("campaign_runner_controls.py","PASS_SYNTHETIC_ORCHESTRATION_CONTROLS"),("input_gate_controls.py","PASS_SYNTHETIC_GATE_CONTROLS"),("autonomous_runner_v2_controls.py",None),("pipeline_extraction_controls_v2.py","PIPELINE_EXTRACTION_CONTROLS_PASS")):
        p=subprocess.run([str(py),str(src/n)],cwd=str(JOB),env=env,capture_output=True,text=True,timeout=300)
        if p.returncode!=0:
            tail=p.stderr.splitlines()[-1] if p.stderr else ""
            reason=tail if len(tail)<=200 and re.fullmatch(r"[a-zA-Z0-9_ .:()\-]+",tail) else "CONTROL_FAILED"
            print(json.dumps({"failure":True,"failed_control":n,"failure_reason":reason,"returncode":p.returncode,"holdout_used":False}));return
        need(len(p.stdout)<128*1024,"CONTROL_OUTPUT");j=json.loads(p.stdout)
        if status:need(j["status"]==status,"CONTROL_STATUS")
        else:need(all(j["checks"].values()) and j["actual"]["engine_invoked"] is False,"SUPERVISOR_CONTROL")
        reports[n]=j
    dest=JOB/"controls-raw.json";dest.write_text(json.dumps(reports,sort_keys=True));dest.chmod(0o400)
    result=reports["pipeline_extraction_controls_v2.py"];result.pop("check_names");result.pop("status")
    result.update(objects_processed=0,tested_real_dev_images=0,source_pins_verified=len(files),baseline_revision="98b6cf67cee0b2f879c0f21a3875b913c690faa2",candidate_revision="5bfbd5d442442bf8318441d0ed669c8f43cbadbb",legacy_campaign_controls=reports["campaign_runner_controls.py"]["count"],legacy_input_gate_controls=reports["input_gate_controls.py"]["count"],supervisor_controls=reports["autonomous_runner_v2_controls.py"]["passed"],raw_controls_sha256=digest(dest),scope="Generated fixtures and actual old/new classical extraction; learned extractor compiled and shared reader tested, no AI forward, real corpus admission or production deployment.")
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
                publish("PIPELINE_EXTRACTION_CONTROLS_BLOCKED",**result);return 75
            need(result.get("checks",0)>=50 and result.get("holdout_used") is False,"RECEIPT")
            publish("PIPELINE_EXTRACTION_CONTROLS_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("PIPELINE_EXTRACTION_CONTROLS_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("PIPELINE_EXTRACTION_CONTROLS_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
