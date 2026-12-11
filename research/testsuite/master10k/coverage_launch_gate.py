"""Coverage binding for autonomous launches. Validates structure, never certifies scientific review."""
import json,re,hashlib
from pathlib import Path
from validate_expanded_coverage import validate
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def pinned(root,rel,digest):
    p=(root/rel).resolve()
    need(p.is_relative_to(root) and p.is_file(),"missing or escaped pinned input")
    need(isinstance(digest,str) and re.fullmatch("[0-9a-f]{64}",digest) and sha(p)==digest,"coverage pin mismatch: "+str(rel))
    return p
def design(here):
    raw=(here/"owner_expanded_candidate_pool.json").read_bytes()
    matrix=json.loads((here/"expanded_test_coverage.json").read_text())
    summary,rows=validate(json.loads(raw),matrix,raw)
    return summary,rows
def reviewed_launch(source,here,spec,registry,rows,allowed_tasks=None):
    # All local design files and implementation must be bound to the reviewed launch.
    for name in ("owner_expanded_candidate_pool.json","expanded_test_coverage.json","validate_expanded_coverage.py","coverage_launch_gate.py","autonomous_runner.py","sample_plan.py"):
        p=here/name
        need(p.is_relative_to(source),"coverage source isolation")
        pinned(source,str(p.relative_to(source)),spec["coverage_pins"][name])
    path=pinned(source,spec["coverage_plan_path"],spec["coverage_plan_sha256"])
    plan=json.loads(path.read_text())
    need(plan["schema"]=="albumist-reviewed-coverage-plan-v1" and plan["reviewed"] is True,"coverage plan not reviewed")
    need(plan["registry_sha256"]==spec["registry_sha256"] and plan["manifest_sha256"]==spec["manifest_sha256"] and plan["coverage_pins"]==spec["coverage_pins"],"coverage plan identity mismatch")
    round_no=plan["round"]
    need(type(round_no) is int and round_no in (1,2,3),"invalid round")
    expected={(x["entry_id"],x["task"]):x for x in rows}
    by={s["id"]:s for s in registry["stages"]}
    actual={};used=set();methods={};counts={}
    evidence_cache=set()
    for x in plan["obligations"]:
        key=(x["entry_id"],x["task"])
        need(key in expected and key not in actual,"unknown or duplicate obligation")
        actual[key]=x
        disposition=x["disposition"]
        need(disposition in ("execute","reuse","blocked","excluded","deferred","reference_only","not_applicable"),"invalid disposition")
        need(isinstance(x.get("reason"),str) and x["reason"].strip(),"missing disposition rationale")
        counts[disposition]=counts.get(disposition,0)+1
        if expected[key]["state"]=="blocked_existing_product_use_terms":
            need(disposition in ("blocked","excluded","not_applicable"),"restricted path cannot execute or be reused")
        if disposition in ("execute","reuse","excluded","reference_only","not_applicable"):
            e=(x["review_evidence_path"],x["review_evidence_sha256"])
            if e not in evidence_cache:
                pinned(source,*e);evidence_cache.add(e)
        if disposition=="execute":
            if allowed_tasks is not None:need(x["task"] in allowed_tasks,"task outside reviewed sample plan")
            need(x.get("eligibility_review")=="approved" and x.get("reference_review")=="approved","eligibility/reference review missing")
            stages=x["stage_ids"]
            need(isinstance(stages,list) and stages and len(stages)==len(set(stages)) and all(s in by and s!="corpus-gate" and by[s]["kind"]=="command" and by[s].get("reviewed") is True for s in stages),"missing reviewed executable adapter")
            fp=x["method_identity_sha256"]
            need(isinstance(fp,str) and re.fullmatch("[0-9a-f]{64}",fp),"missing exact method identity")
            # A fingerprint counts once even if it is mapped to many tasks.
            need(type(x["ai_method"]) is bool,"missing method classification")
            need(fp not in methods or methods[fp]==x["ai_method"],"inconsistent method identity")
            methods[fp]=x["ai_method"]
            used.update(stages)
        else:
            need(not x.get("stage_ids"),"non-executable obligation has stages")
            if disposition=="deferred":
                need(type(x.get("target_round")) is int and round_no<x["target_round"]<=3,"invalid deferral")
    need(set(actual)==set(expected),"unmapped coverage obligation")
    need(bool(used),"no executable reviewed obligation")
    # Dependencies may be shared feature extraction/support, but no unrelated command runs.
    pending=list(used)
    while pending:
        k=pending.pop()
        for d in by[k].get("depends",[]):
            need(d in by,"unknown coverage dependency")
            if d not in used:used.add(d);pending.append(d)
    need(all(s["id"] in used for s in by.values() if s["kind"]=="command"),"unmapped executable stage")
    if round_no>1:
        previous=set();holdouts=set()
        prior=plan["previous_rounds"]
        need(len(prior)==round_no-1,"prior freeze count")
        for i,p in enumerate(prior,1):
            receipt=json.loads(pinned(source,p["path"],p["sha256"]).read_text())
            need(receipt["schema"]=="albumist-reviewed-round-freeze-v1" and receipt["round"]==i and receipt["reviewed"] is True and receipt["status"]=="FROZEN_REVIEWED_RESULTS","missing prior reviewed freeze")
            need(isinstance(receipt["method_identities"],list) and receipt["method_identities"] and all(isinstance(z,str) and re.fullmatch("[0-9a-f]{64}",z) for z in receipt["method_identities"]),"missing prior methods")
            previous.update(receipt["method_identities"]);holdouts.add(receipt["holdout_manifest_sha256"])
        holdout=pinned(source,plan["holdout_manifest_path"],plan["holdout_manifest_sha256"])
        need(sha(holdout) not in holdouts and plan.get("independent_holdout_review")=="approved","fresh independently reviewed holdout required")
        new=set(methods)-previous
        need(len(new if round_no==2 else {m for m in new if methods[m]})>=10,"insufficient distinct new methods")
    else:
        need(not plan.get("previous_rounds"),"unexpected prior rounds")
    return {"round":round_no,"dispositions":counts,"mapped_commands":len(used),"unique_method_identities":len(methods),"scientific_acceptance":False}
