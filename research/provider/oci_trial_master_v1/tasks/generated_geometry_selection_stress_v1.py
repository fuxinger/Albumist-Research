"""Actual generated planar retrieval and representative selection stress."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"generated-geometry-selection-stress-v1"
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
    out=dict(schema="albumist-generated-geometry-selection-stress-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-generated-geometry-selection-stress-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private generated geometry and selection aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-generated-geometry-selection-stress-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    rev="0ace4135dc27c7b326e4791c9d16ca43b5928256"
    pins={"generated_geometry_selection_stress_v1.py":"58e5045649c12f8873ac6d47c9b7b09b6356120b","specialist_candidates.py":"661adb0ed47673a468936475fe81a39fb98f76a2","portable_media_probe.py":"aa8c3f881c895ffbc24c0d0db323605e5e937f7b","evaluate_native.py":"1cbbc481450e840b533e24db82b01fc45cdd49fc"}
    src=JOB/"source";src.mkdir(mode=0o700)
    def get(x):
        n,pin=x;url="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"+rev+"/research/testsuite/master10k/"+n
        with urllib.request.urlopen(url,timeout=15) as res:
            need(res.geturl()==url,"SOURCE_REDIRECT");b=res.read(2*1024**2+1)
        need(len(b)<=2*1024**2 and hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()==pin,"SOURCE_PIN")
        compile(b,n,"exec");(src/n).write_bytes(b)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(get,pins.items()))
    py=Path(sys.executable);env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL") if k in os.environ}
    env.update(PYTHONNOUSERSITE="1",OPENBLAS_NUM_THREADS="2",OMP_NUM_THREADS="2",PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK="1",PIP_NO_INPUT="1")
    probe=subprocess.run([str(py),"-c","import numpy,PIL,cv2"],env=env,capture_output=True,timeout=15)
    installed=False
    if probe.returncode!=0:
        need(shutil.disk_usage(JOB).free>=12*1024**3,"DISK_RESERVE")
        venv=JOB/"venv";p=subprocess.run([str(py),"-m","venv",str(venv)],env=env,capture_output=True,timeout=60)
        need(p.returncode==0,"VENV_FAILED");py=venv/"bin"/"python"
        p=subprocess.run([str(py),"-m","pip","install","--index-url","https://pypi.org/simple","--no-cache-dir","--only-binary=:all:","--no-deps","--retries","0","--timeout","15","numpy==2.2.6","Pillow==13.0.0","opencv-python-headless==4.12.0.88"],env=env,capture_output=True,timeout=150)
        need(p.returncode==0,"INSTALL_FAILED");installed=True
    p=subprocess.run([str(py),str(src/"generated_geometry_selection_stress_v1.py")],cwd=str(src),env=env,capture_output=True,timeout=240)
    need(p.returncode==0 and len(p.stdout)<=4*1024**2,"GENERATED_PROCESS")
    j=json.loads(p.stdout);need(j["status"]=="GENERATED_GEOMETRY_SELECTION_COMPLETE" and j["holdout_used"] is False and j["scientific_release"] is False,"RESULT")
    raw=j.pop("raw");payload=json.dumps(raw,sort_keys=True,allow_nan=False).encode()
    need(hashlib.sha256(payload).hexdigest()==j["raw_result_sha256"] and len(raw)==j["raw_rows"],"RAW_PIN")
    dest=JOB/"generated-raw.json";dest.write_bytes(payload);dest.chmod(0o400);need(digest(dest)==j["raw_result_sha256"],"RAW_READBACK")
    j.pop("status");j.update(objects_processed=0,tested_real_dev_images=0,source_revision=rev,source_pins_verified=len(pins),isolated_runtime_installed=installed,scope="T05 generated coverage and T08 generated planar transform retrieval; actual classical descriptors, not human aesthetic or real landmark accuracy, no iPhone claims.")
    print(json.dumps(j,sort_keys=True,allow_nan=False))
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
            need(result.get("raw_rows",0)==336 and result.get("holdout_used") is False,"RECEIPT")
            publish("GENERATED_GEOMETRY_SELECTION_STRESS_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("GENERATED_GEOMETRY_SELECTION_STRESS_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("GENERATED_GEOMETRY_SELECTION_STRESS_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
