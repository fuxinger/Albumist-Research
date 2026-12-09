import json,sys,subprocess,itertools,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.special import expit
ROOT=Path(__file__).resolve().parent
REG=('ordinary','boundary','missing','quick','bias','gaps')
ARMS=('original_point','nearest','logistic','hmm')

def make(seed,reg,stress):
 r=np.random.default_rng(seed);n=60;t=np.cumsum(r.uniform(.1,4,n));
 if reg=='gaps':t+=np.cumsum(r.choice([0,18,48],n,p=[.85,.10,.05]))
 y=np.zeros(n,dtype=int);state=int(r.integers(2));i=0
 while i<n:
  k=int(r.integers(1,5) if reg=='quick' else r.integers(5,16));y[i:i+k]=state;i+=k;state=1-state
 d=np.where(y==1,r.uniform(45,100,n),r.uniform(0,15,n))
 if reg=='boundary':d=np.where(y==1,r.uniform(30.3,34,n),r.uniform(26,29.7,n))
 if reg=='quick':d=np.where(y==1,r.uniform(33,55,n),r.uniform(12,27,n))
 # accuracy is reported metadata, not guaranteed bound on actual error.
 sigma=r.choice([.05,.5,2,4,8],n,p=[.30,.25,.2,.15,.1]);noise=r.normal(0,sigma*(1.7 if stress else 1));
 if reg=='bias':noise[20:36]+=np.where(y[20:36]==1,-45,45)
 observed=np.maximum(0,d+noise);missing=r.random(n)<(.25 if stress else .1)
 if reg=='missing':missing[20:40]=True
 data=[{'lat':0. if m else 48+float(x)/111.19508,'lon':0. if m else 11.,'accuracy':None if m else float(s*1000)} for x,s,m in zip(observed,sigma,missing)]
 return dict(seed=seed,regime=reg,t=t.tolist(),truth=y.tolist(),data=data)

def probs(row,arm,temp=1.,tau=4.):
 t=np.array(row['t']);d=np.array([s['distance']/1000 if s.get('distance') is not None else np.nan for s in row['swift']]);a=np.array([s['accuracy']/1000 if s['accuracy'] is not None else 0 for s in row['data']]);ok=np.isfinite(d);p=np.where(ok,expit((d-30)/np.maximum(.1,temp*(1+a))),.5)
 if arm=='original_point':return np.where(ok,(d>30).astype(float),.5)
 if arm=='nearest':
  if not ok.any():return np.full(len(t),.5)
  k=np.flatnonzero(ok);return (d[k[np.argmin(abs(t[:,None]-t[k]),axis=1)]]>30).astype(float)
 if arm=='logistic':return p
 # time-inhomogeneous symmetric two-state Markov smoother, normalized forward/backward messages
 emit=np.stack([1-p,p],1);f=np.empty_like(emit);b=np.ones_like(emit);f[0]=emit[0]/emit[0].sum();trans=[]
 for i in range(1,len(t)):
  sw=.5*(-np.expm1(-(t[i]-t[i-1])/tau));M=np.array([[1-sw,sw],[sw,1-sw]]);trans.append(M);v=(f[i-1]@M)*emit[i];f[i]=v/v.sum()
 for i in range(len(t)-2,-1,-1):
  v=trans[i]@(emit[i+1]*b[i+1]);b[i]=v/v.sum()
 v=f*b;return v[:,1]/v.sum(1)

def metrics(y,p,threshold):
 y=np.array(y);p=np.array(p);pred=(p>=.5).astype(int);covered=(np.maximum(p,1-p)>=threshold)&(p!=.5);wrong=(pred!=y);tp=np.sum((pred[1:]!=pred[:-1])&(y[1:]!=y[:-1]));fp=np.sum((pred[1:]!=pred[:-1])&(y[1:]==y[:-1]));fn=np.sum((pred[1:]==pred[:-1])&(y[1:]!=y[:-1]));
 return dict(n=len(y),covered=int(covered.sum()),wrong=int((covered&wrong).sum()),false_away=int((covered&(pred==1)&(y==0)).sum()),false_home=int((covered&(pred==0)&(y==1)).sum()),forced_wrong=int(wrong.sum()),brier=float(np.mean((p-y)**2)),btp=int(tp),bfp=int(fp),bfn=int(fn))

def run():
 rows=[]
 for split,base,n in [('dev',271000,6),('test',281000,10),('stress',291000,10)]:
  for i,reg in enumerate(REG):
   for j in range(n):rows.append(dict(split=split,**make(base+i*100+j,reg,split=='stress')))
 inp=ROOT/'swift_input.json';out=ROOT/'swift_output.json';inp.write_text(json.dumps([x for r in rows for x in r['data']]));subprocess.run([sys.argv[1],str(inp),str(out)],check=True);sw=json.loads(out.read_text());assert len(sw)==len(rows)*60
 for i,r in enumerate(rows):r['swift']=sw[60*i:60*(i+1)]
 dev=[r for r in rows if r['split']=='dev'];params={};tuning={}
 for arm in ARMS:
  opts=list(itertools.product((.25,.5,1,2,4) if arm in ('logistic','hmm') else (1,),(.5,2,6,18,48) if arm=='hmm' else (4,)))
  tr=[{'opt':o,'brier':float(np.mean([metrics(r['truth'],probs(r,arm,*o),.5)['brier'] for r in dev]))} for o in opts];best=min(tr,key=lambda r:r['brier']);
  pp=[probs(r,arm,*best['opt']) for r in dev];y=np.concatenate([r['truth'] for r in dev]);p=np.concatenate(pp)
  gates=[(g,metrics(y,p,g)) for g in np.linspace(.5,1,101)];good=[(g,m) for g,m in gates if m['covered'] and m['wrong']/m['covered']<=.05];g=max(good,key=lambda z:z[1]['covered'])[0] if good else 1.01
  params[arm]=dict(**best,threshold=float(g));tuning[arm]=tr
 for r in rows:
  r['answers']={arm:probs(r,arm,*params[arm]['opt']).tolist() for arm in ARMS};r['scores']={arm:metrics(r['truth'],p,params[arm]['threshold']) for arm,p in r['answers'].items()}
 summary={}
 for split in ('dev','test','stress'):
  summary[split]={}
  for reg in ('all',*REG):
   rr=[r for r in rows if r['split']==split and (reg=='all' or r['regime']==reg)];summary[split][reg]={}
   for arm in ARMS:
    ss=[r['scores'][arm] for r in rr];agg={k:sum(s[k] for s in ss) for k in ss[0] if k!='brier'};agg['brier']=float(np.mean([s['brier'] for s in ss]));summary[split][reg][arm]=agg
 data=dict(rows=rows,summary=summary,params=params,tuning=tuning,versions={'numpy':np.__version__},swift_input_sha256=hashlib.sha256(inp.read_bytes()).hexdigest(),swift_output_sha256=hashlib.sha256(out.read_bytes()).hexdigest());Path(sys.argv[2]).write_text(json.dumps(data,indent=2));print(json.dumps({'params':params,'summary':{s:v['all'] for s,v in summary.items()}},indent=2))
if __name__=='__main__':run()
