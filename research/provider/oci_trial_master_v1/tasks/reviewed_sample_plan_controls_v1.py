"""Execute staged research-only gate controls in isolated Oracle Pillow environment."""
import concurrent.futures,datetime as dt,hashlib,json,os,re,subprocess,sys,tempfile,urllib.request
from pathlib import Path
from dulwich import porcelain
from dulwich.client import get_transport_and_path
R=Path.home()/".albumist-oci"
sys.path.insert(0,str(R))
import telemetry as t
REV="dbf4c060c73f8c00113df38b4e4fb76c8885b4ad"
PINS={"autonomous_runner.py":"85b84c98c73b51ebec6320e7f5a12389ed26705d","autonomous_runner_v2_controls.py":"7deff5cc1225d937e0911299f5968758d774ef17","build_registry.py":"f1a9b8cb85536edcf71603284a1bd6d5444889ad","campaign_runner.py":"91331e5f6775a93976a343937d20ad4128b4c957","coverage_launch_gate.py":"fe38fb6d986b1ee2296c93a294a45beff29db8ba","detector_extract.py":"939e610c793543c8072c13d303e805bb3c5d3b87","expanded_test_coverage.json":"287e1f6ebed8bbea293a4356ac2b8bad663b616c","extract_approved.py":"85f42426080ce5a296ef0fe8154a899eca7ac717","extract_classical.py":"a753d6b249c4c11b72f8a9f5189e35349023cad2","geometry_extract.py":"4386283deb88f06e2ec5a2438f3e1d147af0cee2","input_gate.py":"248e6b4b5362b2f974c19be03c25bca8a79d9cc2","input_gate_controls.py":"c06cbf166bb103d02fdec3315dcc32466be20153","learned_probe.py":"f4f5e9064748fb7a2ef382aff07887b897a15aae","owner_expanded_candidate_pool.json":"5c6aec8245e829b2a3e60dda4527e820b210e35a","retrieval_probe.py":"01c1e6382c6d7b1102a2397935c915749c1b24bd","sample_plan.py":"b4d639058938fc8cbb47ec78a6c0972599859b97","search_siglip.py":"eb52e436ec0c79a6d1722f34650b627c3219c68f","semantic_probe.py":"56fe9beecaf3d27eb4388a891b7a4bb44b3406ce","stage_adapter.py":"bf233cc25d741592b5687a5219ca519174ccd882","validate_expanded_coverage.py":"b6fd1c69495d35aa3ce874c4a88b789e53bea168"}
def need(x,msg):
    if not x:raise ValueError(msg)
def publish(report):
    with tempfile.TemporaryDirectory(prefix="sample-plan-receipt-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-reviewed-sample-plan-controls-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private sample plan control evidence",author=ident,committer=ident)
        ref=b"refs/heads/oracle-reviewed-sample-plan-controls-v1"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")
def main():
    report={"schema":"albumist-reviewed-sample-plan-control-v1","utc":dt.datetime.now(dt.timezone.utc).isoformat(),"revision":REV,"status":"BLOCKED","scientific_admission":False,"model_tests_authorized":False}
    try:
        need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)<t.DEADLINE,"SCOPE")
        py=R/"archive-decode-v1"/"venv"/"bin"/"python";need(py.is_file(),"RUNTIME")
        with tempfile.TemporaryDirectory(prefix="sample-plan-controls-",dir=str(R)) as tmp:
            root=Path(tmp);source=root/"albumist_autorunner_v2";source.mkdir()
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
            for name,key in (("input_gate_controls.py","input_gate"),("autonomous_runner_v2_controls.py","coverage_gate")):
                p=subprocess.run([str(py),str(source/name)],cwd=str(root),env=env,capture_output=True,text=True,timeout=35)
                if p.returncode!=0:
                    report["failed_control"]=key;report["returncode"]=p.returncode
                    # Source-controlled fixture assertions only; no private data.
                    report["error_tail"]=p.stderr[-1200:];raise ValueError("CONTROL_FAILED")
                need(len(p.stdout)<32768,"CONTROL_OUTPUT");out=json.loads(p.stdout)
                if key=="input_gate":need(out["status"]=="PASS_SYNTHETIC_GATE_CONTROLS","INPUT_CONTROL");report["input_checks"]=out["count"]
                else:need(all(out["checks"].values()) and out["actual"]["status"]=="BLOCKED" and not out["actual"]["engine_invoked"],"COVERAGE_CONTROL");report["coverage_checks"]=out["passed"]
            report.update(status="REVIEWED_SAMPLE_PLAN_CONTROLS_PASS",compiled_py=sum(n.endswith(".py") for n in PINS),source_pins_verified=len(PINS))
    except Exception as e:
        report.update(error_type=type(e).__name__,reason=str(e) if isinstance(e,ValueError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "RUNTIME_OR_FORMAT")
    publish(report);print(json.dumps(report,sort_keys=True));return 0 if report["status"]=="REVIEWED_SAMPLE_PLAN_CONTROLS_PASS" else 75
if __name__=="__main__":sys.exit(main())
