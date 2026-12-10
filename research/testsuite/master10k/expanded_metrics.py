"""Additional metric kernels for expanded coverage; no model execution or acceptance."""
import math
def need(ok,msg):
    if not ok: raise ValueError(msg)
def num(x):return type(x) in (float,int) and math.isfinite(x)
def prob(x):return num(x) and 0<=x<=1
def ratio(a,b):return a/b if b else None

def selective_binary(truth,score,threshold):
    need(len(truth)==len(score)>0 and prob(threshold),"invalid selective inputs")
    need(all(type(y) is int and y in (0,1) for y in truth) and all(prob(p) for p in score),"invalid probability or truth")
    confidence=[max(p,1-p) for p in score]
    correct=[int((p>=.5)==bool(y)) for y,p in zip(truth,score)]
    # All tied confidence values share the same inclusion boundary.
    curve=[]
    for t in sorted(set(confidence),reverse=True):
        idx=[i for i,c in enumerate(confidence) if c>=t]
        curve.append({"threshold":t,"coverage":len(idx)/len(truth),"risk":sum(1-correct[i] for i in idx)/len(idx)})
    answered=[i for i,c in enumerate(confidence) if c>=threshold]
    return {"coverage":len(answered)/len(truth),"risk":ratio(sum(1-correct[i] for i in answered),len(answered)),
            "brier":sum((p-y)**2 for p,y in zip(score,truth))/len(truth),"risk_coverage":curve,
            "answered":len(answered),"total":len(truth),"note":"threshold must be fixed on dev/validation"}

def rank_ndcg(relevance,ranking,k):
    need(isinstance(relevance,dict) and bool(relevance) and all(num(x) and 0<=x<=10 for x in relevance.values()),"invalid grades")
    need(type(k) is int and 1<=k<=len(relevance) and len(ranking)==len(relevance) and set(ranking)==set(relevance),"incomplete or duplicate gallery")
    def dcg(values):return sum((2**v-1)/math.log2(i+2) for i,v in enumerate(values[:k]))
    ideal=dcg(sorted(relevance.values(),reverse=True))
    return {"ndcg":ratio(dcg([relevance[x] for x in ranking]),ideal),"k":k,"gallery_size":len(relevance)}

def temporal_iou(a,b):
    need(all(isinstance(x,(list,tuple)) and len(x)==2 and all(num(v) for v in x) and 0<=x[0]<x[1] for x in (a,b)),"invalid interval")
    inter=max(0,min(a[1],b[1])-max(a[0],b[0]))
    return inter/(a[1]-a[0]+b[1]-b[0]-inter)

def resource_summary(rows,device,execution_kind):
    need(execution_kind=="actual_device_measurement" and isinstance(device,str) and bool(device),"native actual device required")
    need(len(rows)>=2 and len({x["id"] for x in rows})==len(rows),"insufficient/duplicate samples")
    need(set(x["mode"] for x in rows)=={"cold","warm"},"cold and warm required")
    result={}
    for mode in ("cold","warm"):
        subset=[x for x in rows if x["mode"]==mode]
        for x in subset:
            need(all(num(x[k]) and x[k]>=0 for k in ("latency_ms","peak_ram_bytes","energy_j")),"invalid resource value")
            need(x["offline"] is True and x["success"] is True,"failed/offline resource gate")
        lat=sorted(x["latency_ms"] for x in subset)
        quant=lambda q:lat[max(0,math.ceil(q*len(lat))-1)]
        result[mode]={"n":len(subset),"p50_ms":quant(.5),"p95_ms":quant(.95),
                      "peak_ram_bytes":max(x["peak_ram_bytes"] for x in subset),
                      "mean_energy_j":sum(x["energy_j"] for x in subset)/len(subset)}
    return {"device":device,"metrics":result,"note":"sample adequacy, thermal and actual trace provenance separately reviewed"}

def diversity_coverage(selected,truth):
    need(len(selected)==len(set(selected)) and all(x in truth for x in selected) and truth,"invalid selection or inventory")
    need(all(isinstance(v,list) and all(isinstance(z,str) and z for z in v) and len(v)==len(set(v)) for v in truth.values()),"invalid independent coverage groups")
    all_groups=set(g for v in truth.values() for g in v)
    groups=set(g for x in selected for g in truth[x])
    return {"coverage":ratio(len(groups),len(all_groups)),"selected_count":len(selected),"groups_covered":len(groups),"groups_total":len(all_groups),
            "note":"coverage only; no substitute for blind human preference or redundancy metrics"}
