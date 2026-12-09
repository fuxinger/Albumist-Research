import json,itertools,sys
from pathlib import Path
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from statistics import mean
from probe import score
REGIMES=('known','hidden','drift')
ARMS=('generic','old','fresh','fixed_mix','adaptive')
def gen(seed,regime):
 rng=np.random.default_rng(seed);v=rng.normal(size=4);v/=max(np.linalg.norm(v),.001);new=-.5*v+.5*rng.normal(size=4) if regime=='drift' else v
 def sample(n,beta):
  x=rng.normal(size=(n,6));z=rng.normal(size=n);rel=expit(.35*x[:,0]+.15*x[:,1]+1.7*(x[:,2:]@beta)+(1.25 if regime=='hidden' else .65)*z);y=rng.random(n)<rel;p=expit(-.7+1.6*x[:,0]+.9*x[:,1]+(1.8*z if regime=='hidden' else 0));e=rng.random(n)<p;click=rng.random(n)<np.where(y,.8,.08);return dict(x=x,rel=rel,y=y,e=e,click=click)
 hist=sample(240,v);support=sample(24,new);support['y']=support['y']^(rng.random(24)<.05);test=sample(120,new);return hist,support,test
def predict(x,y,c,target):
 if len(set(y))<2:return np.full(len(target),(sum(y)+1)/(len(y)+2))
 m=LogisticRegression(C=c,solver='lbfgs',max_iter=300).fit(x,y);return m.predict_proba(target)[:,1]
def run():
 rows=[]
 grid=[(a/4,b/4,(4-a-b)/4) for a in range(5) for b in range(5-a)]
 for i,reg in enumerate(REGIMES):
  for j in range(24):
   seed=30000+100*i+j;h,s,t=gen(seed,reg)
   for budget in (8,24):
    x=s['x'][:budget];y=s['y'][:budget];test=t['x'];old_s=predict(h['x'][h['e']],h['click'][h['e']],1,x);old=predict(h['x'][h['e']],h['click'][h['e']],1,test);generic=expit(.35*test[:,0]);generic_s=expit(.35*x[:,0]);fresh=predict(x,y,.1,test)
    loo=np.array([predict(np.delete(x,k,0),np.delete(y,k),.1,x[k:k+1])[0] for k in range(budget)])
    stack=np.array([old_s,generic_s,loo]);evals=np.array([old,generic,fresh]);
    def loss(weights):
     p=np.clip(np.array(weights)@stack,1e-6,1-1e-6);return float(-(y*np.log(p)+(1-y)*np.log(1-p)).mean())
    w=min(grid,key=loss)
    preds={'generic':generic,'old':old,'fresh':fresh,'fixed_mix':.5*old+.5*fresh,'adaptive':np.array(w)@evals}
    for arm in ARMS:rows.append(dict(regime=reg,seed=seed,budget=budget,arm=arm,weights=list(w) if arm=='adaptive' else None,**score(t,preds[arm]),relevance=t['rel'].tolist()))
 summary={reg:{str(b):{arm:{m:mean(r[m] for r in rows if r['regime']==reg and r['budget']==b and r['arm']==arm) for m in ('ndcg','top10_recall','utility')} for arm in ARMS} for b in (8,24)} for reg in REGIMES}
 out=dict(summary=summary,rows=rows,profiles=72,grid=grid);Path(sys.argv[1]).write_text(json.dumps(out,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
