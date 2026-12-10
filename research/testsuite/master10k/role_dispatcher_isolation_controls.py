"""Focused regression for inventory isolation; no real media or model inference."""
import copy,json,tempfile
from pathlib import Path
import role_dispatcher as d

def fixture():
    return {"schema":"albumist-role-evidence-v1","head":"a"*40,"revisions":{r:d.digest({"fixture":r}) for r in d.ROLES},"run_inventory_verified":False,"active_writable_runs":None,"additional_cost_allowed":False,"basic_free_confirmed":False,"acquisition_needed":True,"new_unreviewed_batch":True,"material_progress":True,"admission":{"approved_natural_rows":0,"physical_rights_cleared_git_photos":0}}
def rejects(fn):
    try:fn()
    except (ValueError,KeyError,TypeError):return True
    return False
def roles(e,s):return [j["role"] for j in d.plan(e,s)["chosen"]]
e=fixture();s=d.fresh();c={}
c["unknown_inventory_independent_work"]=roles(e,s)==["research","development","handoff"]
c["all_compute_roles_blocked"]=all("inventory unverified" in d.plan(e,s)["blocked"][r] for r in ("data","audit","test","optimization"))
c["model_and_validation_still_blocked"]=not d.plan(e,s)["model_admission"] and "validation" in d.plan(e,s)["blocked"]
x=copy.deepcopy(e);x["basic_free_confirmed"]=True;c["entitlement_alone_insufficient"]=roles(x,s)==roles(e,s)
x["active_writable_runs"]=["known-partial"];c["partial_inventory_independent_work"]=roles(x,s)==roles(e,s)
x["run_inventory_verified"]=True;x["active_writable_runs"]=None;c["verified_without_list_rejected"]=rejects(lambda:d.plan(x,s))
x["active_writable_runs"]=[];c["verified_idle_restores_compute"]=roles(x,s)==["data","research","development"]
x["active_writable_runs"]=["active"];c["verified_active_preserves_noncompute"]=roles(x,s)==roles(e,s)
x["active_writable_runs"]=[];x["basic_free_confirmed"]=False;c["verified_idle_no_cost_evidence_blocks_compute"]=roles(x,s)==roles(e,s)
x=copy.deepcopy(e);del x["run_inventory_verified"];c["missing_inventory_flag_rejected"]=rejects(lambda:d.plan(x,s))
x=copy.deepcopy(e);x["additional_cost_allowed"]=True;c["paid_policy_rejected"]=rejects(lambda:d.plan(x,s))
key="research:"+e["revisions"]["research"];d.lease(e,s,key,"test-dispatch");c["independent_lease_with_unknown_inventory"]=s["jobs"][key]["status"]=="running"
c["compute_lease_with_unknown_inventory_rejected"]=rejects(lambda:d.lease(e,s,"data:"+e["revisions"]["data"],"test-compute"))
d.finish(s,key,{"external_id":"test-dispatch","revision":e["revisions"]["research"],"status":"success","receipt_commit":"b"*40,"receipt_sha256":"c"*64});c["same_revision_not_repeated"]="research" not in roles(e,s)
with tempfile.TemporaryDirectory() as t:
    q=Path(t)/"state.json";d.atomic(q,s);c["restart_preserves_completed_lease"]=json.loads(q.read_text())==s
assert all(c.values()),c
print(json.dumps({"scope":"synthetic inventory isolation; no new model tests or Deepnote runs","passed":sum(c.values()),"checks":c},sort_keys=True))
