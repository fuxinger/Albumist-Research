import json,sys,itertools,hashlib
from pathlib import Path
import numpy as np,scipy
from scipy.interpolate import PchipInterpolator
REG=('straight','detour','loop','stops')
ARMS=('nearest','linear','pchip')
def make(seed,reg,stress):
 r=np.random.default_rng(seed);t=np.arange(121,dtype=float);u=t/120;scale=r.uniform(.7,1.3);theta=r.uniform(0,2*np.pi);phase=r.uniform(-.08,.08)
 if reg=='straight':x=60*u;y=np.zeros_like(u)
 elif reg=='detour':x=60*u;y=12*np.sin(np.pi*u)+4*np.sin(4*np.pi*u)
 elif reg=='loop':x=12*np.sin(2*np.pi*u);y=12*(1-np.cos(2*np.pi*u))
 else:
  # Plateau on 0..20, 40..65 and 90..120, with two travel intervals.
  v=np.clip(t+phase*60,0,120);x= .65*np.clip(v-20,0,20)+.8*np.clip(v-65,0,25);y=.2*np.clip(v-20,0,20)-.3*np.clip(v-65,0,25)
 rot=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]]);truth=scale*np.stack([x,y],1)@rot.T+r.uniform(-5,5,2)
 ix=np.flatnonzero(r.random(len(t))<(.09 if stress else .28));ix=np.unique(np.r_[0,ix,120]);
 if stress:ix=ix[(ix<40)|(ix>80)]
 noise=r.normal(0,.22 if stress else .035,(len(ix),2));obs=truth[ix]+noise
 if stress and len(ix)>4:obs[len(ix)//2]+=np.array([2.,-3.])
 return dict(seed=seed,regime=reg,t=t.tolist(),truth=truth.tolist(),ix=ix.tolist(),obs=obs.tolist())
def evaluate(r):
 t=np.array(r['t']);ix=np.array(r['ix']);obs=np.array(r['obs']);tt=t[ix];truth=np.array(r['truth']);hidden=np.setdiff1d(np.arange(len(t)),ix);h=t[hidden];p={}
 p['nearest']=obs[np.argmin(abs(h[:,None]-tt),axis=1)]
 p['linear']=np.stack([np.interp(h,tt,obs[:,k]) for k in range(2)],1)
 p['pchip']=PchipInterpolator(tt,obs,axis=0)(h)
 scores={};
 for m,v in p.items():
  e=np.linalg.norm(v-truth[hidden],axis=1);scores[m]=dict(mean=float(e.mean()),q90=float(np.quantile(e,.9)),max=float(e.max()))
 k=np.searchsorted(tt,h);left=k-1;right=k;q=p['linear'];rad=np.minimum(np.linalg.norm(q-obs[left],axis=1)+1.5*(h-tt[left])+.15,np.linalg.norm(q-obs[right],axis=1)+1.5*(tt[right]-h)+.15);err=np.linalg.norm(q-truth[hidden],axis=1);sel=rad<=1
 return dict(**r,hidden=hidden.tolist(),pred={m:v.tolist() for m,v in p.items()},scores=scores,radius=rad.tolist(),inside=int((err<=rad+1e-10).sum()),selected=int(sel.sum()),selected_error_sum=float(err[sel].sum()),speed_bound_valid=bool((np.linalg.norm(np.diff(truth,axis=0),axis=1)<=1.5).all()),anchor_bound_valid=bool((np.linalg.norm(obs-truth[ix],axis=1)<=.15).all()))
def run():
 rows=[dict(split=s,**evaluate(make(b+i*100+j,g,s=='stress'))) for s,b,n in [('dev',310000,8),('test',320000,12),('stress',330000,12)] for i,g in enumerate(REG) for j in range(n)]
 summary={}
 for s in ('dev','test','stress'):
  summary[s]={}
  for g in ('all',*REG):
   rr=[r for r in rows if r['split']==s and (g=='all' or r['regime']==g)];n=sum(len(r['hidden']) for r in rr);k=sum(r['selected'] for r in rr);summary[s][g]={'metrics':{m:{k:float(np.mean([r['scores'][m][k] for r in rr])) for k in ('mean','q90','max')} for m in ARMS},'hidden':n,'inside':sum(r['inside'] for r in rr),'selected':k,'selected_mae':sum(r['selected_error_sum'] for r in rr)/k if k else None,'valid_libraries':sum(r['anchor_bound_valid'] and r['speed_bound_valid'] for r in rr),'libraries':len(rr)}
 witness={'times':[0,60,120],'observed':[[0,0],[0,0],[0,0]],'static':[[0,0],[0,0],[0,0],[0,0],[0,0]],'out_and_back':[[0,0],[10,0],[0,0],[-10,0],[0,0]],'hidden_times':[0,30,60,90,120]}
 out=dict(rows=rows,summary=summary,witness=witness,versions={'numpy':np.__version__,'scipy':scipy.__version__});Path(sys.argv[1]).write_text(json.dumps(out,indent=2));print(json.dumps({s:v['all'] for s,v in summary.items()},indent=2))
if __name__=='__main__':run()
