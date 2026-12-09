import json,sys,hashlib,itertools
from pathlib import Path
from statistics import mean
p=Path(sys.argv[1]);d=json.loads(p.read_text());rows=d["rows"]
assert len(rows)==416 and len({(r["split"],r["seed"],r["arm"]) for r in rows})==416
sets={s:{r["seed"] for r in rows if r["split"]==s} for s in ("dev","test","stress")}
assert [len(sets[s]) for s in sets]==[24,40,40] and all(not a&b for a,b in itertools.combinations(sets.values(),2))
for r in rows:
    y,pred=r["truth"],r["pred"];tp=fp=fn=0
    for i,j in itertools.combinations(range(len(y)),2):
        actual=y[i]==y[j];called=pred[i]==pred[j]
        tp+=actual and called;fp+=not actual and called;fn+=actual and not called
    assert (tp,fp,fn)==(r["tp"],r["fp"],r["fn"])
    assert abs(2*tp/(2*tp+fp+fn)-r["f1"])<1e-12
    assert abs((tp/(tp+fp) if tp+fp else 0)-r["precision"])<1e-12
    assert abs(tp/(tp+fn)-r["recall"])<1e-12
    assert sum(len({pred[i] for i in range(len(y)) if y[i]==k})>1 for k in set(y))==r["splits"]
    assert sum(len({y[i] for i in range(len(y)) if pred[i]==k})>1 for k in set(pred))==r["merges"]
slices={}
for split in sets:
    for arm in d["params"]:
        rr=[r for r in rows if r["split"]==split and r["arm"]==arm]
        for metric,v in d["summary"][split][arm].items():assert abs(mean(r[metric] for r in rr)-v)<1e-12
        slices[split+"/"+arm]={k:mean(r["f1"] for r in rr if r["kind"]==k) for k in ("regular","repeat","drift","interleave")}
for arm,options in d["tuning"].items():
    assert max(options,key=lambda r:(r["f1"],r["precision"]))==d["params"][arm]
out={"source_sha256":hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),"checked_rows":len(rows),"pair_decisions":sum(len(r["truth"])*(len(r["truth"])-1)//2 for r in rows),"split_counts":{s:len(v) for s,v in sets.items()},"slices":slices,"status":"PASS"}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
