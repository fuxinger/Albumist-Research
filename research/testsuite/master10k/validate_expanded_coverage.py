"""Validate expanded test design coverage; never authorizes or executes a model."""
import argparse, hashlib, json
from pathlib import Path
from collections import Counter

TASKS={f"T{i:02d}" for i in range(1,15)}
STATES={"blocked_existing_product_use_terms","partial_route_review_required","planned_identity_and_eligibility","planned_hypothesis_implementation_and_ablation"}
def need(ok,message):
    if not ok: raise ValueError(message)
def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()
def validate(pool,matrix,raw_pool):
    need(matrix["schema"]=="albumist-expanded-coverage-v1","schema")
    need(matrix["pool_blob"]==blob(raw_pool),"pool changed: rebuild coverage")
    need(set(matrix["task_profiles"])==TASKS,"missing task profiles")
    for t,p in matrix["task_profiles"].items():
        need(all(p.get(k) for k in ("fixtures","metrics","checks","required_reference","existing_partial_routes")),"incomplete task profile "+t)
    expected={x["id"]:(x,"pool") for x in pool["items"]}
    for x in pool["hybrid_hypotheses"]:
        need(x["id"] not in expected,"duplicate source id")
        expected[x["id"]]=(x,"hypothesis")
    entries=matrix["entries"]
    need(len({x["id"] for x in entries})==len(entries),"duplicate matrix id")
    seen=set();rows=[];counts=Counter()
    for x in entries:
        k=x["id"];source=x["source"];state=x["state"];tasks=x["tasks"]
        need(state in STATES,"unverified/invalid state "+k)
        need(x["profile"] in matrix["entry_profiles"],"missing entry profile "+k)
        need(tasks and len(tasks)==len(set(tasks)) and set(tasks)<=TASKS,"invalid tasks "+k)
        if k in expected:
            original,origin=expected[k]
            need(source==origin and x["name"]==original["name"] and set(tasks)==set(original["tasks"]),"changed source obligation "+k)
            seen.add(k)
        else:
            need(source=="legacy" and k.startswith("LEG-") and x.get("route"),"unknown entry "+k)
        if x["name"] in ("MobileCLIP","MobileCLIP2","IQA-PyTorch"):
            need(state=="blocked_existing_product_use_terms","restricted product path "+k)
        for t in tasks:
            rows.append({"entry_id":k,"task":t,"state":state,"reference_status":"pending","adapter_status":"partial" if x.get("route") else "pending","result_status":"not_run","resource_review":"pending","round":None})
        counts[source]+=1
    need(seen==set(expected),"unmapped pool/hypothesis")
    req=matrix["requirements"]
    need(req["all_eligible_full_applicable_corpus"] is True and req["no_additional_cost"] is True and req["real_natural_minimum"]>=10000 and req["physical_git_real_minimum"]>=2000,"weakened data or cost gate")
    need(req["rounds"]==3 and req["round2_min_distinct"]>=10 and req["round3_min_further_ai"]>=10,"weakened rounds")
    need(set(req["release_gates"])>={"rights","privacy","data","independent_source_group_split","task_reference","runtime_cost","native_device","independent_review"},"missing review gates")
    need(matrix["counts"]["task_obligations"]==len(rows),"obligation count mismatch")
    need(matrix["counts"]["pool"]==counts["pool"] and matrix["counts"]["hypotheses"]==counts["hypothesis"] and matrix["counts"]["legacy"]==counts["legacy"] and matrix["counts"]["total"]==len(entries),"entry count mismatch")
    need(matrix["counts"]["scientifically_passed"]==0,"unsupported scientific pass")
    return {"status":"PASS_DESIGN_COVERAGE_ONLY","entries":len(entries),"obligations":len(rows),"by_source":dict(counts),"by_task":dict(sorted(Counter(x["task"] for x in rows).items())),"scientific_results":0,"model_tests_authorized":False},rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--pool",type=Path,required=True);p.add_argument("--matrix",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();raw=a.pool.read_bytes()
    receipt,rows=validate(json.loads(raw),json.loads(a.matrix.read_text()),raw)
    a.out.mkdir(parents=True,exist_ok=True)
    with (a.out/"obligations.json").open("x") as f:json.dump(rows,f,indent=2)
    receipt["obligations_sha256"]=hashlib.sha256((a.out/"obligations.json").read_bytes()).hexdigest()
    with (a.out/"summary.json").open("x") as f:json.dump(receipt,f,indent=2)
    print(json.dumps(receipt,sort_keys=True))
if __name__=="__main__":main()
