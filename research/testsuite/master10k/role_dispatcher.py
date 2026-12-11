#!/usr/bin/env python3
"""Eight role modules, one bounded dispatcher. No network, spending, or scientific approval.
The existing scheduled supervisor is the external executor and must verify actual Git/run receipts.
All state is JSON, portable to a future separately approved runtime.
"""
import argparse, hashlib, json, os, re, tempfile, fcntl
from pathlib import Path
ROLES={
 "data": {"kind":"deepnote","action":"resume_pinned_public_acquisition","gate":"basic"},
 "audit": {"kind":"deepnote","action":"incremental_new_vs_existing_audit","gate":"basic"},
 "research": {"kind":"agent","action":"primary_source_candidate_eligibility_and_independent_datasets","gate":"none"},
 "development": {"kind":"agent","action":"implement_missing_adapter_without_model_inference","gate":"none"},
 "test": {"kind":"deepnote","action":"existing_v2_30k_supervisor_only","gate":"admission"},
 "optimization": {"kind":"deepnote","action":"existing_v2_30k_supervisor_only","gate":"development_results"},
 "validation": {"kind":"review","action":"independent_review_of_frozen_round","gate":"frozen_round"},
 "handoff": {"kind":"agent","action":"prepare_evidence_index_not_final_acceptance","gate":"none"},
}
PINS=("data","audit","research","development","test","optimization","validation","handoff")
def need(ok,msg):
    if not ok: raise ValueError(msg)
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def hexpin(x):return isinstance(x,str) and re.fullmatch(r"[a-f0-9]{64}",x) is not None
def gitpin(x):return isinstance(x,str) and re.fullmatch(r"[a-f0-9]{40}",x) is not None
def fresh():
    return {"schema":"albumist-role-state-v1","cursor":0,"jobs":{}}
def validate(e,s):
    need(e.get("schema")=="albumist-role-evidence-v1" and gitpin(e.get("head")),"actual head required")
    need(s.get("schema")=="albumist-role-state-v1" and type(s.get("cursor")) is int and 0<=s["cursor"]<8,"state schema")
    need(set(e["revisions"])==set(ROLES) and all(hexpin(v) for v in e["revisions"].values()),"task input pins")
    need(type(e.get("run_inventory_verified")) is bool,"inventory verification flag required")
    runs=e.get("active_writable_runs")
    if e["run_inventory_verified"]:
        need(type(runs) is list and all(isinstance(v,str) and v for v in runs),"actual active run list")
    else:
        need(runs is None or (type(runs) is list and all(isinstance(v,str) and v for v in runs)),"partial run inventory invalid")
    need(e.get("additional_cost_allowed") is False,"cost policy")
    need(type(e["admission"]["approved_natural_rows"]) is int and type(e["admission"]["physical_rights_cleared_git_photos"]) is int,"admission counts")
    for k,j in s["jobs"].items():
        need(j["role"] in ROLES and hexpin(j["revision"]) and k==j["role"]+":"+j["revision"],"job identity")
        need(j["status"] in ("running","success","blocked","failed"),"job state")
        if j["status"]!="running":need(gitpin(j.get("receipt_commit")) and hexpin(j.get("receipt_sha256")),"terminal evidence")
    need(sum(j["status"]=="running" and ROLES[j["role"]]["kind"]=="deepnote" for j in s["jobs"].values())<=1,"multiple compute leases")
def admission(e):
    a=e["admission"]
    return (a["approved_natural_rows"]>0 and a["physical_rights_cleared_git_photos"]>=0 and a.get("sample_plan_review_complete") is True and hexpin(a.get("sample_plan_sha256")) and
      all(a.get(k) is True for k in ("rights_review_complete","privacy_review_complete","source_independent_holdout_complete","model_tests_authorized","reference_review_complete","reviewed_launch_v2")) and hexpin(a.get("receipt_sha256")))
def gate(role,e,s):
    spec=ROLES[role];g=spec["gate"]
    if spec["kind"]=="deepnote":
        if e.get("run_inventory_verified") is not True:return "compute inventory unverified; noncompute work remains eligible"
        if e.get("basic_free_confirmed") is not True:return "Basic no-cost entitlement unverified"
        if e["active_writable_runs"] or any(j["status"]=="running" and ROLES[j["role"]]["kind"]=="deepnote" for j in s["jobs"].values()):return "compute writer occupied"
    if role=="data" and e.get("acquisition_needed") is not True:return "no justified new acquisition"
    if role=="audit" and e.get("new_unreviewed_batch") is not True:return "no new pinned batch"
    if role in ("test","optimization","validation") and not admission(e):return "30k/2k admission and reviewed launch incomplete"
    if g=="development_results" and not hexpin(e.get("dev_results_sha256")):return "no verified development-only results"
    if g=="frozen_round" and (not hexpin(e.get("frozen_round_sha256")) or e.get("independent_reviewer_available") is not True):return "frozen round or independent reviewer missing"
    if role=="handoff" and e.get("material_progress") is not True:return "no material evidence change"
    return None
def plan(e,s,limit=3):
    validate(e,s);need(type(limit) is int and 1<=limit<=3,"bounded selection")
    chosen=[];blocked={};compute=False
    for i in range(8):
        idx=(s["cursor"]+i)%8;role=PINS[idx];rev=e["revisions"][role];key=role+":"+rev
        prev=s["jobs"].get(key)
        if prev is not None:blocked[role]="already "+prev["status"]+" for identical inputs";continue
        if any(j["role"]==role and j["status"]=="running" for j in s["jobs"].values()):blocked[role]="previous revision running";continue
        why=gate(role,e,s)
        if why:blocked[role]=why;continue
        if ROLES[role]["kind"]=="deepnote" and compute:blocked[role]="one writable compute job per stage";continue
        if len(chosen)>=limit:blocked[role]="next bounded stage";continue
        chosen.append({"key":key,"role":role,"revision":rev,**ROLES[role]})
        compute|=ROLES[role]["kind"]=="deepnote"
    return {"scope":"dispatch plan only; not execution or scientific acceptance","head":e["head"],"chosen":chosen,"blocked":blocked,"model_admission":admission(e),"compute_inventory_verified":e["run_inventory_verified"],"additional_cost_allowed":False}
def lease(e,s,key,external_id):
    validate(e,s);need(isinstance(external_id,str) and bool(external_id),"external execution identity")
    role,rev=key.split(":",1)
    need(role in ROLES and e["revisions"][role]==rev and key not in s["jobs"],"unknown, stale or already processed job")
    need(not any(j["role"]==role and j["status"]=="running" for j in s["jobs"].values()),"role already running")
    why=gate(role,e,s);need(why is None,why or "gate blocked")
    s["jobs"][key]={"role":role,"revision":rev,"status":"running","external_id":external_id,"head":e["head"]}
    s["cursor"]=(PINS.index(role)+1)%8
    return s
def finish(s,key,receipt):
    j=s["jobs"][key];need(j["status"]=="running","not a running lease")
    need(receipt["external_id"]==j["external_id"] and receipt["revision"]==j["revision"],"receipt identity mismatch")
    need(receipt["status"] in ("success","blocked","failed") and gitpin(receipt["receipt_commit"]) and hexpin(receipt["receipt_sha256"]),"verified terminal evidence required")
    j.update({k:receipt[k] for k in ("status","receipt_commit","receipt_sha256")})
    return s
def atomic(path,x):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,"w") as f:json.dump(x,f,indent=2,sort_keys=True);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def main():
    p=argparse.ArgumentParser();p.add_argument("op",choices=("plan","lease","finish"));p.add_argument("--evidence",type=Path);p.add_argument("--state",type=Path,required=True);p.add_argument("--key");p.add_argument("--external-id");p.add_argument("--receipt",type=Path);a=p.parse_args()
    a.state.parent.mkdir(parents=True,exist_ok=True)
    with a.state.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        s=json.loads(a.state.read_text()) if a.state.exists() else fresh()
        if a.op=="finish":result=finish(s,a.key,json.loads(a.receipt.read_text()))
        else:
            e=json.loads(a.evidence.read_text())
            result=plan(e,s) if a.op=="plan" else lease(e,s,a.key,a.external_id)
        if a.op!="plan":atomic(a.state,result)
        print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
