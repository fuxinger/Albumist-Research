import copy, json, sys, tempfile
from pathlib import Path
p=Path.cwd();sys.path.insert(0,str(p/"albumist_role_dispatch_v1"))
import role_dispatcher as d
e={"schema":"albumist-role-evidence-v1","head":"0439fceb40083772034add726d8689340d873a14","revisions":{k:d.digest({"fixture":k}) for k in d.ROLES},"run_inventory_verified":True,"active_writable_runs":[],"additional_cost_allowed":False,"basic_free_confirmed":True,"acquisition_needed":True,"new_unreviewed_batch":True,"material_progress":True,"admission":{"approved_natural_rows":0,"physical_rights_cleared_git_photos":0}}
s=d.fresh();c={}
def roles(e,s):return [x["role"] for x in d.plan(e,s)["chosen"]]
def rejects(fn):
 try:fn()
 except (ValueError,KeyError):return True
 return False
c["eight_roles"]=len(d.ROLES)==8
c["one_compute_and_noncompute"]=roles(e,s)==["data","research","development"]
c["real_test_roles_blocked"]=all(k in d.plan(e,s)["blocked"] for k in ("test","optimization","validation"))
x=copy.deepcopy(e);x["basic_free_confirmed"]=False;c["no_entitlement_no_compute"]=roles(x,s)==["research","development","handoff"]
x=copy.deepcopy(e);x["active_writable_runs"]=["real-run"];c["active_writer_no_second_compute"]=roles(x,s)==["research","development","handoff"]
x=copy.deepcopy(e);x["run_inventory_verified"]=False;c["unverified_inventory_blocks_compute_only"]=roles(x,s)==["research","development","handoff"] and all("inventory unverified" in d.plan(x,s)["blocked"][k] for k in ("data","audit","test","optimization"))
key="data:"+e["revisions"]["data"];d.lease(e,s,key,"dispatch-1")
c["lease_blocks_audit"]=all(k not in roles(e,s) for k in ("data","audit"))
c["duplicate_lease_rejected"]=rejects(lambda:d.lease(e,s,key,"dispatch-2"))
receipt={"external_id":"wrong","revision":e["revisions"]["data"],"status":"success","receipt_commit":"a"*40,"receipt_sha256":"b"*64}
c["wrong_receipt_rejected"]=rejects(lambda:d.finish(s,key,receipt))
receipt["external_id"]="dispatch-1";receipt["status"]="blocked";d.finish(s,key,receipt)
c["same_blocked_revision_not_repeated"]="data" not in roles(e,s)
x=copy.deepcopy(e);x["revisions"]["data"]=d.digest("new inputs");s["cursor"]=0;c["changed_revision_reopens"]="data" in roles(x,s)
x=copy.deepcopy(e);x["admission"].update(approved_natural_rows=29999,physical_rights_cleared_git_photos=2000,receipt_sha256="b"*64,**{k:True for k in ("rights_review_complete","privacy_review_complete","source_independent_holdout_complete","model_tests_authorized","reference_review_complete","reviewed_launch_v2")});c["missing_reviewed_plan_rejected"]=not d.admission(x)
x["admission"].update(approved_natural_rows=12,physical_rights_cleared_git_photos=0,sample_plan_review_complete=True,sample_plan_sha256="c"*64);c["task_plan_with_all_reviews"]=d.admission(x)
c["no_optimization_without_dev_results"]=d.gate("optimization",x,d.fresh()) is not None
c["no_validation_without_independent_reviewer"]=d.gate("validation",x,d.fresh()) is not None
with tempfile.TemporaryDirectory() as t:
 q=Path(t)/"state.json";d.atomic(q,s);c["state_resume"]=json.loads(q.read_text())==s
assert all(c.values()),c
actual_admission=json.loads((p/"master10k_admission/summary.json").read_text())
actual={"approved_natural_rows":actual_admission.get("approved_natural_rows",0),"physical_rights_cleared_git_photos":actual_admission.get("physical_rights_cleared_git_photos",0),**{k:actual_admission.get(k,False) for k in ("rights_review_complete","privacy_review_complete","source_independent_holdout_complete","model_tests_authorized","reference_review_complete","reviewed_launch_v2")}}
# Actual state only observed, never grant launch/cost from the notebook.
out={"scope":"synthetic dispatcher controls; no model tests or work execution","checks":c,"passed":sum(c.values()),"actual_admission":actual,"model_gate":False}
d.atomic(p/"albumist_role_dispatch_v1/controls.json",out);print(json.dumps(out,sort_keys=True))
