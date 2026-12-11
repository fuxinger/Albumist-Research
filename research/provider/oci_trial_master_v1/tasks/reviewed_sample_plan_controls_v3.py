"""Execute staged research-only gate controls in isolated Oracle Pillow environment."""
import concurrent.futures,datetime as dt,hashlib,json,os,re,subprocess,sys,tempfile,urllib.request
from pathlib import Path
from dulwich import porcelain
from dulwich.client import get_transport_and_path
R=Path.home()/".albumist-oci"
sys.path.insert(0,str(R))
import telemetry as t
REV="2755be866bd9b1fac941509aab9cb13dafda6732"
PINS={"detector_evaluate.py":"4f4eab07bff97ae710dabe7b3921b7159bd998b6","evaluate_bundle.py":"7dd44013eaf0747c38251ebed827fc1867bfdedd","geometry_evaluate.py":"68bf2d60fb5cacfd7cec2745e504249b5398a49e","role_dispatcher.py":"32bd3de63a6edcd5dcb66981089c3ee598c9a1d2","role_dispatcher_controls.py":"bb6e5e01f0d931f0531a91dc76a8b550f84af43d","role_dispatcher_isolation_controls.py":"71f64c7bacc97dd31ea50d1002a1ad7169e3c277","specialist_run.py":"51d84f6a8c68c073f95fca4e1d0304b2e9a10e8f"}
def need(x,msg):
    if not x:raise ValueError(msg)
def publish(report):
    with tempfile.TemporaryDirectory(prefix="sample-plan-receipt-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-reviewed-sample-plan-controls-v3.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private sample plan control evidence",author=ident,committer=ident)
        ref=b"refs/heads/oracle-reviewed-sample-plan-controls-v3"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")
def main():
    report={"schema":"albumist-reviewed-sample-plan-control-v3","utc":dt.datetime.now(dt.timezone.utc).isoformat(),"revision":REV,"status":"BLOCKED","scientific_admission":False,"model_tests_authorized":False}
    try:
        need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)<t.DEADLINE,"SCOPE")
        py=R/"archive-decode-v1"/"venv"/"bin"/"python";need(py.is_file(),"RUNTIME")
        with tempfile.TemporaryDirectory(prefix="sample-plan-controls-",dir=str(R)) as tmp:
            root=Path(tmp);source=root/"albumist_role_dispatch_v1";source.mkdir()
            def download(item):
                n,blob=item;need(re.fullmatch(r"[a-zA-Z0-9_]+\.(?:py|json)",n),"PATH")
                url="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"+REV+"/research/testsuite/master10k/"+n
                with urllib.request.urlopen(url,timeout=12) as res:
                    need(res.geturl()==url,"REDIRECT");b=res.read(2*1024**2+1)
                need(len(b)<=2*1024**2 and hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()==blob,"SOURCE_HASH")
                (source/n).write_bytes(b)
                if n.endswith(".py"):compile(b,n,"exec")
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(download,PINS.items()))
            env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL") if k in os.environ};env["PYTHONNOUSERSITE"]="1"
            # Existing role controls read a summary; use an explicitly blocked generated fixture,
            # never the real corpus or a fabricated positive admission.
            (root/"master10k_admission").mkdir()
            (root/"master10k_admission"/"summary.json").write_text(json.dumps({"scope":"SYNTHETIC_BLOCKED_CONTROL_ONLY","approved_natural_rows":0,"physical_rights_cleared_git_photos":0,"model_tests_authorized":False}))
            p=subprocess.run([str(py),str(source/"role_dispatcher_controls.py")],cwd=str(root),env=env,capture_output=True,text=True,timeout=35)
            if p.returncode!=0:
                report["returncode"]=p.returncode;report["error_tail"]=p.stderr[-1200:];raise ValueError("ROLE_CONTROL_FAILED")
            out=json.loads(p.stdout);need(all(out["checks"].values()) and out["model_gate"] is False,"ROLE_CONTROL")
            report["role_checks"]=out["passed"]
            p=subprocess.run([str(py),str(source/"role_dispatcher_isolation_controls.py")],cwd=str(root),env=env,capture_output=True,text=True,timeout=35)
            if p.returncode!=0:
                report["returncode"]=p.returncode;report["error_tail"]=p.stderr[-1200:];raise ValueError("ISOLATION_CONTROL_FAILED")
            out=json.loads(p.stdout);need(all(out["checks"].values()),"ISOLATION_CONTROL");report["isolation_checks"]=out["passed"]
            report.update(status="REVIEWED_SAMPLE_PLAN_CONTROLS_PASS",compiled_py=sum(n.endswith(".py") for n in PINS),source_pins_verified=len(PINS))
    except Exception as e:
        report.update(error_type=type(e).__name__,reason=str(e) if isinstance(e,ValueError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "RUNTIME_OR_FORMAT")
    publish(report);print(json.dumps(report,sort_keys=True));return 0 if report["status"]=="REVIEWED_SAMPLE_PLAN_CONTROLS_PASS" else 75
if __name__=="__main__":sys.exit(main())
