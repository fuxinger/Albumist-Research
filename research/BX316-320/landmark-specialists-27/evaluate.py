import itertools,json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path("landmark27")
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
manifest=json.loads((ROOT/"manifest.json").read_text())
rows=manifest["rows"];n=len(rows);ids=[r["id"] for r in rows];labels=np.array([r["label"] for r in rows])
assert len(set(ids))==n and len({r["sha256"] for r in rows})==n
dev=[i for i,r in enumerate(rows) if r["split"]=="dev"];test=[i for i,r in enumerate(rows) if r["split"]=="heldout"]
assert not set(labels[dev])&set(labels[test])
scores={};pins={}
for arm in ["dinov2","siglip2","resnet50","rgb","orb_geometry"]:
    p=ROOT/(arm+".npy")
    if not p.exists():continue
    a=np.load(p,allow_pickle=False);assert a.shape[0]==n and np.isfinite(a).all()
    if arm!="orb_geometry":
        assert a.ndim==2 and np.allclose(np.linalg.norm(a,axis=1),1,atol=1e-5)
        a=np.clip((a@a.T+1)/2,0,1)
    assert a.shape==(n,n) and np.allclose(a,a.T,atol=1e-6)
    scores[arm]=a;pins[arm]=sha(p)
single=list(scores);complexity={k:1 for k in single}
for a,b in itertools.combinations(single,2):
    k=a+"+"+b;scores[k]=(scores[a]+scores[b])*.5;complexity[k]=2
if {"dinov2","siglip2"}<=set(single):
    for w in [.25,.75]:
        k=f"dino{w}+siglip{1-w}"
        scores[k]=w*scores["dinov2"]+(1-w)*scores["siglip2"];complexity[k]=2
assert len(single)>=2,"insufficient arms"
def evaluate(mat,idx):
    aps=[];hits=[];positives=[];negatives=[]
    for i in idx:
        cand=sorted((j for j in idx if j!=i),key=lambda j:(-float(mat[i,j]),ids[j]))
        y=np.array([labels[i]==labels[j] for j in cand]);assert y.sum()==3
        aps.append(float(((np.cumsum(y)/np.arange(1,len(y)+1))*y).sum()/y.sum()))
        hits.append((bool(y[0]),bool(y[:3].any())))
        for j in idx:
            if j>i:(positives if labels[i]==labels[j] else negatives).append(float(mat[i,j]))
    p=np.array(positives);q=np.array(negatives)
    # AUC via sorted negative ranks
    nq=np.sort(q);auc=float(((np.searchsorted(nq,p,"left")+np.searchsorted(nq,p,"right"))*.5).sum()/(len(p)*len(q)))
    # independent all-pairs tie-corrected AUC and AP based on explicit positive positions
    alt=float(((p[:,None]>q[None,:]).sum()+.5*(p[:,None]==q[None,:]).sum())/(len(p)*len(q)))
    assert abs(auc-alt)<1e-12
    for ix,i in enumerate(idx):
        cand=sorted((j for j in idx if j!=i),key=lambda j:(-float(mat[i,j]),ids[j]))
        pos=[r for r,j in enumerate(cand,1) if labels[i]==labels[j]]
        ap=sum(k/r for k,r in enumerate(pos,1))/len(pos)
        assert abs(ap-aps[ix])<1e-12
    return {"mAP":float(np.mean(aps)),"hit1":int(sum(x[0] for x in hits)),"hit3":int(sum(x[1] for x in hits)),"queries":len(idx),"auc":auc,"positive_pairs":len(p),"negative_pairs":len(q),"per_query_ap":aps}
# choose only dev; test evaluation performed after choice is frozen in memory
d={k:evaluate(v,dev) for k,v in scores.items()}
winner=min(d,key=lambda k:(-d[k]["mAP"],complexity[k],k))
t={k:evaluate(v,test) for k,v in scores.items()}
# group bootstrap for locked winner vs strongest development single; diagnostic uncertainty
baseline=min(single,key=lambda k:(-d[k]["mAP"],k))
diff=np.array(t[winner]["per_query_ap"])-np.array(t[baseline]["per_query_ap"])
group_delta=np.array([np.mean(diff[labels[test]==g]) for g in sorted(set(labels[test]))])
rng=np.random.default_rng(27);bt=group_delta[rng.integers(0,len(group_delta),(4000,len(group_delta)))].mean(axis=1)
res={"manifest_sha256":sha(ROOT/"manifest.json"),"feature_pins":pins,"dev_groups":len(set(labels[dev])),"heldout_groups":len(set(labels[test])),"single_arms":single,"locked_choice":winner,"locked_single":baseline,"heldout_delta_mAP":float(diff.mean()),"group_bootstrap_95pct":np.quantile(bt,[.025,.975]).tolist(),"dev":d,"heldout":t,"audit":{"matrix_count":len(scores),"ap_queries":len(scores)*n,"auc_replays":2*len(scores),"scope":"independent metric arithmetic, not model rerun"}}
(ROOT/"comparison.json").write_text(json.dumps(res,indent=2,allow_nan=False))
np.savez_compressed(ROOT/"pair_scores.npz",**scores)
summary={**{k:v for k,v in res.items() if k not in ["dev","heldout"]},"dev":{k:{a:b for a,b in v.items() if a!="per_query_ap"} for k,v in d.items()},"heldout":{k:{a:b for a,b in v.items() if a!="per_query_ap"} for k,v in t.items()}}
print(json.dumps(summary,allow_nan=False))
