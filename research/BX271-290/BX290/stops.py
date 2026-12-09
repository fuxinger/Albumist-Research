import json,sys,itertools
from pathlib import Path
import numpy as np,sklearn
from scipy.spatial.distance import pdist
from sklearn.cluster import DBSCAN
REG=('stationary','small','creep','line','loop','two_visits');DENS=('dense','sparse','ends')
ARMS=('endpoint','diameter','dbscan','bounded')
def make(seed,reg,density,stress):
 r=np.random.default_rng(seed);t=np.linspace(0,20,201);u=t/20;z=r.uniform(.8,1.2);a=r.uniform(0,2*np.pi)
 if reg=='stationary':p=np.stack([.02*np.sin(t),.02*np.cos(t)],1)
 elif reg=='small':p=np.stack([.10*np.sin(t/2),.06*np.cos(t/2)],1)
 elif reg=='creep':p=np.stack([.55*u,.02*np.sin(t)],1)
 elif reg=='line':p=np.stack([8*u,3*u],1)
 elif reg=='loop':p=np.stack([1.5*np.sin(2*np.pi*u),1.5*(1-np.cos(2*np.pi*u))],1)
 else:p=np.stack([2*np.clip((t-5)/3,0,1)-2*np.clip((t-12)/3,0,1),np.zeros_like(t)],1)
 p=z*p@np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])+r.normal(0,1,2)
 ix=np.arange(201) if density=='dense' else np.arange(0,201,20) if density=='sparse' else np.array([0,200]);
 if stress:ix=ix[(ix==0)|(ix==200)|(r.random(len(ix))>.35)]
 noise=r.normal(0,.04 if stress else .007,(len(ix),2));obs=p[ix]+noise
 if stress and len(ix)>2 and r.random()<.3:obs[len(ix)//2]+=[.4,-.3]
 return dict(seed=seed,regime=reg,density=density,t=t[ix].tolist(),obs=obs.tolist(),truth=bool(pdist(p).max()<=.3),truth_diameter=float(pdist(p).max()),anchor_error=float(np.linalg.norm(obs-p[ix],axis=1).max()),max_speed=float((np.linalg.norm(np.diff(p,axis=0),axis=1)/.1).max()))
def predict(r,arm,eps=.3,min_samples=2):
 obs=np.array(r['obs']);d=float(pdist(obs).max())
 if arm=='endpoint':return bool(np.linalg.norm(obs[0]-obs[-1])<=eps)
 if arm=='diameter':return bool(d<=eps)
 if arm=='dbscan':
  labs=DBSCAN(eps=eps,min_samples=min_samples).fit_predict(obs);return bool(labs[0]>=0 and np.all(labs==labs[0]))
 if d-.08>.3:return False
 if d+.08+1.5*max(np.diff(r['t']))<=.3:return True
 return None

def counts(rows,arm,pred):
 c=dict(tp=0,fp=0,tn=0,fn=0,unknown=0)
 for r,v in zip(rows,pred):
  c['unknown' if v is None else 'tp' if v and r['truth'] else 'fp' if v else 'fn' if r['truth'] else 'tn']+=1
 return c

def f1(c):return 2*c['tp']/max(1,2*c['tp']+c['fp']+c['fn'])
def run():
 rows=[dict(split=s,**make(b+i*1000+k*100+j,g,d,s=='stress')) for s,b,n in [('dev',340000,8),('test',350000,12),('stress',360000,12)] for i,g in enumerate(REG) for k,d in enumerate(DENS) for j in range(n)];dev=[r for r in rows if r['split']=='dev'];params={};tuning={}
 for arm in ARMS:
  opts=[(.3,2)] if arm=='bounded' else list(itertools.product((.1,.2,.3,.5,1.),(2,3,5) if arm=='dbscan' else (2,)))
  res=[]
  for opt in opts:
   pp=[predict(r,arm,*opt) for r in dev];f=[f1(counts([r for r in dev if r['density']==d],arm,[v for r,v in zip(dev,pp) if r['density']==d])) for d in DENS];res.append(dict(opt=opt,f1=float(np.mean(f))))
  params[arm]=max(res,key=lambda v:v['f1']);tuning[arm]=res
 for r in rows:r['pred']={m:predict(r,m,*params[m]['opt']) for m in ARMS}
 summary={s:{d:{m:counts(rr,m,[r['pred'][m] for r in rr]) for m in ARMS} for d in ('all',*DENS) for rr in [[r for r in rows if r['split']==s and (d=='all' or r['density']==d)]]} for s in ('dev','test','stress')}
 out=dict(rows=rows,summary=summary,params=params,tuning=tuning,versions={'numpy':np.__version__,'sklearn':sklearn.__version__});Path(sys.argv[1]).write_text(json.dumps(out,indent=2));print(json.dumps({'params':params,'summary':summary},indent=2))
if __name__=='__main__':run()
