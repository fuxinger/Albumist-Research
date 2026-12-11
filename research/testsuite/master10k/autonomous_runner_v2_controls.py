from pathlib import Path
import sys,json,tempfile,copy
project=Path.cwd().resolve(); source=project/"albumist_autorunner_v2"
sys.path.insert(0,str(source))
import autonomous_runner as runner
import coverage_launch_gate as gate
summary,rows=gate.design(source)
checks={"actual_design":summary["entries"]==477 and summary["obligations"]==1876}
def reject(name,fn,reason):
    try:fn()
    except (ValueError,KeyError,TypeError) as e:checks[name]=reason in str(e)
    else:checks[name]=False
with tempfile.TemporaryDirectory() as d:
    p=Path(d);s=p/"source";s.mkdir()
    files=["owner_expanded_candidate_pool.json","expanded_test_coverage.json","validate_expanded_coverage.py","coverage_launch_gate.py","autonomous_runner.py","sample_plan.py"]
    for name in files:(s/name).write_bytes((source/name).read_bytes())
    (s/"review.json").write_text('{"scope":"synthetic control only"}')
    pins={name:gate.sha(s/name) for name in files}
    reg={"stages":[{"id":"corpus-gate","kind":"command"},{"id":"synthetic-stage","kind":"command","reviewed":True,"depends":["corpus-gate"]}]}
    spec={"coverage_pins":pins,"registry_sha256":"a"*64,"manifest_sha256":"b"*64,"coverage_plan_path":"plan.json"}
    entries=[{"entry_id":x["entry_id"],"task":x["task"],"disposition":"blocked","reason":"synthetic control"} for x in rows]
    entries[0].update(disposition="execute",eligibility_review="approved",reference_review="approved",stage_ids=["synthetic-stage"],method_identity_sha256="c"*64,ai_method=True,review_evidence_path="review.json",review_evidence_sha256=gate.sha(s/"review.json"))
    plan={"schema":"albumist-reviewed-coverage-plan-v1","reviewed":True,"registry_sha256":spec["registry_sha256"],"manifest_sha256":spec["manifest_sha256"],"coverage_pins":pins,"round":1,"obligations":entries}
    def invoke(x):
        (s/"plan.json").write_text(json.dumps(x));spec["coverage_plan_sha256"]=gate.sha(s/"plan.json")
        return gate.reviewed_launch(s,s,spec,reg,rows)
    checks["synthetic_complete_plan"]=invoke(plan)["dispositions"]["blocked"]==1875
    reject("task outside sample scope",lambda:gate.reviewed_launch(s,s,spec,reg,rows,allowed_tasks=[]),"task outside reviewed sample plan")
    x=copy.deepcopy(plan);x["obligations"].pop();reject("omission_blocks",lambda:invoke(x),"unmapped coverage")
    x=copy.deepcopy(plan);x["obligations"].append(x["obligations"][0]);reject("duplicate_blocks",lambda:invoke(x),"duplicate obligation")
    x=copy.deepcopy(plan);x["obligations"][0]["reference_review"]="pending";reject("unreviewed_reference_blocks",lambda:invoke(x),"reference review")
    x=copy.deepcopy(plan);x["obligations"][0]["stage_ids"]=["missing"];reject("missing_adapter_blocks",lambda:invoke(x),"executable adapter")
    x=copy.deepcopy(plan);x["obligations"][1].update(disposition="deferred",target_round=1);reject("invalid_deferral_blocks",lambda:invoke(x),"invalid deferral")
    x=copy.deepcopy(plan);x["round"]=2;x["previous_rounds"]=[];reject("missing_freeze_blocks",lambda:invoke(x),"prior freeze")
    reg["stages"].append({"id":"unmapped","kind":"command","reviewed":True,"depends":["corpus-gate"]});reject("unmapped_stage_blocks",lambda:invoke(plan),"unmapped executable stage");reg["stages"].pop()
    (s/"owner_expanded_candidate_pool.json").write_bytes((s/"owner_expanded_candidate_pool.json").read_bytes()+b" ")
    reject("changed_pool_blocks",lambda:invoke(plan),"coverage pin mismatch")
actual=runner.supervise(project,source,project/"albumist_autorunner_state_v2")
checks["real_admission_still_blocks"]=actual["status"]=="BLOCKED" and not actual["engine_invoked"]
assert all(checks.values()),checks
print(json.dumps({"scope":"synthetic launch structure controls only; no model tests","checks":checks,"passed":sum(checks.values()),"actual":actual,"runner_sha256":runner.sha(source/"autonomous_runner.py"),"gate_sha256":runner.sha(source/"coverage_launch_gate.py")},sort_keys=True))
