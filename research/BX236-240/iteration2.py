import json,itertools,sys
from pathlib import Path
import numpy as np
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from probe import library,predict,score,KINDS
def adaptive(t,x,tau,delta,penalty,method):
    dt=np.abs(t[:,None]-t); dx=np.linalg.norm(x[:,None]-x,axis=2)/np.sqrt(x.shape[1])
    d=np.where(np.isfinite(dt),.5*dt/tau+.5*dx/delta,penalty*dx/delta)
    np.fill_diagonal(d,0)
    return fcluster(linkage(squareform(d),method=method),1,criterion="distance")
def run():
    def make(base,n,stress):
        return [(base+100*k+i,kind,library(base+100*k+i,kind,stress)) for k,kind in enumerate(KINDS) for i in range(n)]
    dev=make(4000,6,False)+make(5000,6,True)
    tests={"clean":make(6000,10,False),"stress":make(7000,10,True)}
    rows=[];params={};summary={};tuning={}
    for arm in ("time","single","complete","adjacent","adaptive_single","adaptive_complete"):
        opts=list(itertools.product((10,20,35,50,75,110),(1.,) if arm=="time" else (.35,.6,.9,1.2,1.8,2.5),(1.25,1.75,2.5) if arm.startswith("adaptive") else (1.,)))
        def pred(t,x,opt):
            tau,delta,p=opt
            return adaptive(t,x,tau,delta,p,arm.split("_")[1]) if arm.startswith("adaptive") else predict(t,x,arm,tau,delta)
        candidates=[]
        for opt in opts:
            scores=[score(y,pred(t,x,opt)) for _,_,(t,x,y) in dev]
            candidates.append({"opt":opt,"f1":float(np.mean([s["f1"] for s in scores])),"precision":float(np.mean([s["precision"] for s in scores]))})
        best=max(candidates,key=lambda c:(c["f1"],c["precision"]));params[arm]=best;tuning[arm]=candidates
        for split,libs in tests.items():
            for seed,kind,(t,x,y) in libs:
                p=pred(t,x,best["opt"]);rows.append(dict(split=split,kind=kind,seed=seed,arm=arm,truth=y.tolist(),pred=p.tolist(),**score(y,p)))
    for split in tests:
        summary[split]={}
        for arm in params:
            rr=[r for r in rows if r["split"]==split and r["arm"]==arm]
            summary[split][arm]={k:float(np.mean([r[k] for r in rr])) for k in ("f1","precision","recall","splits","merges")}
    Path(sys.argv[1]).write_text(json.dumps(dict(params=params,summary=summary,tuning=tuning,rows=rows),indent=2));print(json.dumps(summary,indent=2));print(params)
if __name__=="__main__":run()
