from pathlib import Path
import copy,sys,json,hashlib
p=Path.cwd()/"albumist_expanded_tests_v1"
sys.path.insert(0,str(p))
from validate_expanded_coverage import validate
from expanded_metrics import selective_binary,rank_ndcg,temporal_iou,resource_summary,diversity_coverage
raw=(p/"owner_expanded_candidate_pool.json").read_bytes()
pool=json.loads(raw);matrix=json.loads((p/"expanded_test_coverage.json").read_text())
summary,rows=validate(pool,matrix,raw)
checks={"all_source_ids_mapped":summary["entries"]==477 and summary["obligations"]==1876,"all_14_areas":len(summary["by_task"])==14}
def rejects(name,fn):
    try:fn()
    except (ValueError,KeyError,TypeError):checks[name]=True
    else:checks[name]=False
def mutate(name,fn):
    x=copy.deepcopy(matrix);fn(x);rejects(name,lambda:validate(pool,x,raw))
mutate("missing_candidate_rejected",lambda x:x["entries"].pop(0))
mutate("duplicate_id_rejected",lambda x:x["entries"].append(copy.deepcopy(x["entries"][0])))
mutate("missing_task_rejected",lambda x:x["entries"][0]["tasks"].pop())
mutate("false_pass_rejected",lambda x:x["entries"][0].update(state="passed"))
mutate("missing_suite_rejected",lambda x:x["task_profiles"].pop("T14"))
mutate("round_minimum_rejected",lambda x:x["requirements"].update(round3_min_further_ai=5))
mutate("rights_gate_rejected",lambda x:x["requirements"]["release_gates"].remove("rights"))
mutate("restricted_model_rejected",lambda x:next(y for y in x["entries"] if y["name"]=="MobileCLIP2").update(state="planned_identity_and_eligibility"))
rejects("pool_change_rejected",lambda:validate(pool,matrix,raw+b" "))
a=selective_binary([1,0,1,0],[.9,.8,.6,.1],.85)
checks["selective_risk_coverage"]=a["coverage"]==.5 and a["risk"]==0 and len(a["risk_coverage"])==3
checks["zero_answer_risk_undefined"]=selective_binary([1],[.6],.9)["risk"] is None
rejects("invalid_probability_rejected",lambda:selective_binary([1],[1.2],.9))
checks["perfect_graded_rank"]=rank_ndcg({"a":3,"b":1},["a","b"],2)["ndcg"]==1
checks["inverted_rank_lower"]=rank_ndcg({"a":3,"b":1},["b","a"],2)["ndcg"]<1
rejects("partial_gallery_rejected",lambda:rank_ndcg({"a":3,"b":1},["a"],1))
checks["temporal_overlap"]=abs(temporal_iou([0,2],[1,3])-1/3)<1e-12
checks["disjoint_temporal_overlap"]=temporal_iou([0,1],[1,2])==0
rejects("invalid_interval_rejected",lambda:temporal_iou([2,1],[0,2]))
samples=[{"id":str(i),"mode":mode,"latency_ms":lat,"peak_ram_bytes":100,"energy_j":.1,"offline":True,"success":True} for i,(mode,lat) in enumerate([("cold",5),("cold",10),("warm",2),("warm",3)])]
checks["resource_calculation_only"]=resource_summary(samples,"synthetic_control_device","actual_device_measurement")["metrics"]["cold"]["p95_ms"]==10
rejects("linux_proxy_rejected",lambda:resource_summary(samples,"synthetic_control_device","linux_proxy"))
checks["group_coverage"]=diversity_coverage(["a"],{"a":["g1"],"b":["g2"]})["coverage"]==.5
rejects("duplicate_selection_rejected",lambda:diversity_coverage(["a","a"],{"a":["g1"]}))
assert all(checks.values()),checks
out=Path.cwd()/"master10k_expanded_coverage_controls_v1";out.mkdir(exist_ok=True)
with (out/"obligations.json").open("x") as f:json.dump(rows,f,indent=2)
receipt={"scope":"new design and synthetic metric infrastructure controls only, no real model tests or actual device measurement","checks":checks,"passed":sum(checks.values()),"coverage":summary,"obligations_sha256":hashlib.sha256((out/"obligations.json").read_bytes()).hexdigest()}
with (out/"summary.json").open("x") as f:json.dump(receipt,f,indent=2)
print(json.dumps(receipt,sort_keys=True))
