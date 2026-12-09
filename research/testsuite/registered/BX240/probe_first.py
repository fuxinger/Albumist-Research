import json, itertools, sys
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from pathlib import Path
KINDS=("regular","repeat","drift","interleave")
def library(seed, kind, stress=False):
    rng=np.random.default_rng(seed)
    centers=rng.normal(0,1,(4,8))
    if kind=="repeat": centers[2]=centers[0]+rng.normal(0,.08,8)
    times=[]; feats=[]; truth=[]
    start=np.array([0,65,130,195.])
    if kind=="interleave":start=np.array([0,12,130,142.])
    for k in range(4):
        offsets=np.sort(rng.uniform(0,45,6))
        direction=rng.normal(0,1,8)
        for j,t in enumerate(offsets):
            times.append(start[k]+t+rng.normal(0,20 if stress else 3))
            feats.append(centers[k]+rng.normal(0,.65 if stress else .3,8)+(j/5)*direction*(2 if kind=="drift" else .15))
            truth.append(k)
    t=np.array(times);x=np.array(feats);y=np.array(truth)
    if stress:t[rng.choice(24,4,replace=False)]=np.nan
    order=rng.permutation(24)
    return t[order],x[order],y[order]
def predict(t,x,arm,tau,delta):
    n=len(t); dt=np.abs(t[:,None]-t); dx=np.linalg.norm(x[:,None]-x,axis=2)/np.sqrt(x.shape[1])
    # Missing times do not imply proximity. Feature-only evidence used for combined arms, with penalty.
    dtime=np.where(np.isfinite(dt),dt/tau,1.25)
    np.fill_diagonal(dtime,0)
    if arm=="time":d=dtime
    else:d=np.maximum(dtime,dx/delta)
    if arm=="adjacent":
        order=np.argsort(np.where(np.isfinite(t),t,np.inf),kind="stable"); lab=np.zeros(n,dtype=int); group=0
        for i,j in zip(order[:-1],order[1:]):
            if d[i,j]>1:group+=1
            lab[j]=group
        return lab
    return fcluster(linkage(squareform(d,checks=True),method="complete" if arm=="complete" else "single"),1,criterion="distance")
def score(y,p):
    i,j=np.triu_indices(len(y),1); a=y[i]==y[j]; b=p[i]==p[j]
    tp=int((a&b).sum());fp=int((~a&b).sum());fn=int((a&~b).sum())
    return dict(tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else 0,recall=tp/(tp+fn),f1=2*tp/(2*tp+fp+fn),split=sum(len(set(p[y==k]))>1 for k in set(y)),merge=sum(len(set(y[p==k]))>1 for k in set(p)))
def run():
    sets={s:[(seed+100*k+i,kind,library(seed+100*k+i,kind,s=="stress")) for k,kind in enumerate(KINDS) for i in range(n)] for s,seed,n in [("dev",1000,6),("test",2000,10),("stress",3000,10)]}
    rows=[]; tuning={}; params={}
    for arm in ("time","single","complete","adjacent"):
        opts=list(itertools.product((10,20,35,50,75,110), (1.,) if arm=="time" else (.35,.6,.9,1.2,1.8,2.5)))
        results=[]
        for tau,delta in opts:
            sc=[score(y,predict(t,x,arm,tau,delta)) for _,_,(t,x,y) in sets["dev"]]
            results.append(dict(tau=tau,delta=delta,f1=float(np.mean([s["f1"] for s in sc])),precision=float(np.mean([s["precision"] for s in sc]))))
        best=max(results,key=lambda r:(r["f1"],r["precision"]));params[arm]=best;tuning[arm]=results
        for split,libs in sets.items():
            for seed,kind,(t,x,y) in libs:
                p=predict(t,x,arm,best["tau"],best["delta"])
                rows.append(dict(split=split,kind=kind,seed=seed,arm=arm,truth=y.tolist(),pred=p.tolist(),**score(y,p)))
    summary={}
    for split in sets:
        summary[split]={}
        for arm in params:
            r=[v for v in rows if v["split"]==split and v["arm"]==arm]
            summary[split][arm]={k:float(np.mean([v[k] for v in r])) for k in ("f1","precision","recall","split","merge")}
    # Distinct events may produce exactly the same observed stream.
    t=np.array([0.,1.,2.,3.]);x=np.zeros((4,8));a=[0,0,0,0];b=[0,0,1,1]
    witness={"time":t.tolist(),"features":x.tolist(),"truth_a":a,"truth_b":b,"same_input":True}
    out=dict(params=params,tuning=tuning,summary=summary,rows=rows,witness=witness,versions={"numpy":np.__version__})
    Path(sys.argv[1]).write_text(json.dumps(out,indent=2));print(json.dumps(summary,indent=2));print(params)
if __name__=="__main__":run()
