from pathlib import Path
import sys,json,tempfile,copy,shutil
project=Path.cwd().resolve(); source=project/"albumist_autorunner_v2_30k"
sys.path.insert(0,str(source))
import autonomous_runner as runner
import coverage_launch_gate as gate
from validate_expanded_coverage import validate
raw=(source/"owner_expanded_candidate_pool.json").read_bytes()
pool=json.loads(raw);matrix=json.loads((source/"expanded_test_coverage.json").read_text())
summary,rows=gate.design(source)
checks={"design_30k_bound":matrix["requirements"]["real_natural_minimum"]==30000 and summary["obligations"]==1876}
for n in (10000,29999):
    x=copy.deepcopy(matrix);x["requirements"]["real_natural_minimum"]=n
    try:validate(pool,x,raw)
    except ValueError as e:checks[f"matrix_{n}_rejected"]="weakened data" in str(e)
    else:checks[f"matrix_{n}_rejected"]=False
with tempfile.TemporaryDirectory() as d:
    p=Path(d);s=p/"source";s.mkdir()
    for name in ("autonomous_runner.py","coverage_launch_gate.py","validate_expanded_coverage.py","owner_expanded_candidate_pool.json","expanded_test_coverage.json","campaign_runner.py"):
        shutil.copyfile(source/name,s/name)
    # Isolate test module source path, retain no real media and no executable registry.
    original_file=runner.__file__;runner.__file__=str(s/"autonomous_runner.py")
    try:
        adm=p/"master10k_admission";adm.mkdir();f=adm/"summary.json";l=p/"launch.json"
        def probe(n,g):
            f.write_text(json.dumps({**{k:True for k in runner.GATES},"approved_natural_rows":n,"physical_rights_cleared_git_photos":g}))
            l.write_text(json.dumps({"schema":"albumist-autonomous-launch-v2","reviewed":True,"machine":"lake","additional_cost_allowed":False,"admission_path":"master10k_admission/summary.json","admission_sha256":runner.sha(f)}))
            return runner.supervise(p,s,p/"state",l,basic_free=False)
        for n,g in ((10000,2000),(29999,2000),(30000,1999)):
            x=probe(n,g);checks[f"runner_{n}_{g}_blocks"]=x["status"]=="BLOCKED" and not x["engine_invoked"] and "minimum reviewed real data" in x["reason"]
        x=probe(30000,2000)
        checks["boundary_30k_2k_still_requires_cost_review"]=x["status"]=="BLOCKED" and not x["engine_invoked"] and "cost" in x["reason"]
    finally:runner.__file__=original_file
actual=runner.supervise(project,source,project/"albumist_autorunner_state_v2_30k")
checks["real_admission_still_blocks"]=actual["status"]=="BLOCKED" and not actual["engine_invoked"] and bool(actual.get("open_gates"))
assert all(checks.values()),checks
receipt={"scope":"changed 30k threshold synthetic controls only; no model tests or real corpus admission","checks":checks,"passed":sum(checks.values()),"actual":actual,"runner_sha256":runner.sha(source/"autonomous_runner.py"),"matrix_sha256":runner.sha(source/"expanded_test_coverage.json")}
out=project/"master30k_runner_controls";out.mkdir(exist_ok=True)
with (out/"summary.json").open("x") as f:json.dump(receipt,f,indent=2)
print(json.dumps(receipt,sort_keys=True))
