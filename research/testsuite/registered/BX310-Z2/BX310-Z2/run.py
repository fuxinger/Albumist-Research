import itertools as it,json,sys,pathlib,subprocess
import numpy as np, sklearn, scipy
from sklearn.cluster import KMeans
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
P=pathlib.Path('.');REG=['balanced','burst','chain','long_gap','missing_time','correlated_errors'];SPL=[('dev',51000,30),('val',52000,20),('test',53000,40),('stress',54000,40)]
def generate(sp,base,r,i):
 rng=np.random.default_rng(np.random.SeedSequence([base,r,i])); stress=sp=='stress';N=12;photos=[];t=0.;latent_centers=rng.normal(0,1,(N,2));prev=0.
 for e in range(N):
  if r==2:t=prev+30 # chain across successive episodes via intervals <60s
  elif r==3:t+=float(rng.choice([100,200,300,3600,86400]))
  else:t+=float(rng.uniform(120,1800))
  n=int(rng.integers(2,5)) if r==0 else int(rng.integers(1,13));
  if r==1:n=12 if e in (3,6,8) else 1
  for j in range(n):
   tt=t+j*(35 if r==2 else 2);prev=tt
   qual=float(rng.beta(2,2));sens=bool(rng.random()<(.15 if r==5 else .06));
   if sens:rank=3 if rng.random()<(.55 if stress and r==5 else .94) else int(rng.choice([0,1,2]))
   else:rank=int(rng.choice([0,1,2,3],p=[.67,.19,.12,.02] if r==5 else [.85,.1,.04,.01]))
   obtime=None if rng.random()<((.55 if stress else .3) if r==4 else .02) else float(tt+rng.normal(0,2))
   if stress and r in (4,5) and obtime is not None and rng.random()<.22:obtime+=float(rng.choice([-3600,3600,86400]))
   center=latent_centers[e]
   if stress and r==5:center=latent_centers[(e+1)%N] if e%2==0 else latent_centers[e]
   semantic=center+rng.normal(0,.9 if stress else .3,2)
   observedq=float(np.clip(qual+rng.normal(0,.35 if stress else .12)+(0.45 if sens and r==5 else 0),0,1))
   photos.append({'id':f'p{len(photos):03d}','time':obtime,'rank':rank,'episode':e,'quality':qual,'sensitive':sens,'semantic':semantic.tolist(),'observedq':observedq})
 cover=photos[int(rng.integers(len(photos)))]['id'] if rng.random()<.8 else None
 rng.shuffle(photos);return {'split':sp,'seed':[base,r,i],'regime':REG[r],'photos':photos,'cover':cover,'count':8}
def order(p):return (p['time'] is None,p['time'] if p['time'] is not None else 0,p['id'])
def partial(c):
 photos=sorted(c['photos'],key=order);fixed=[]
 for r in range(3):
  a=[p for p in photos if p['rank']==r];k=c['count']-len(fixed)
  if k<=0:return fixed,[],0,None
  if len(a)>k:return fixed,a,k,next((i for i,p in enumerate(a) if p['id']==c['cover']),None)
  fixed+=a
 return fixed,[],0,None
def features(a,sw):
 x=np.array([np.nan if p['time'] is None else p['time'] for p in a]);valid=np.isfinite(x);t=np.full(len(a),.5)
 if valid.any():
  lo,hi=x[valid].min(),x[valid].max();t[valid]=(x[valid]-lo)/max(1.,hi-lo)
 sem=np.array([p['semantic'] for p in a]);sem=(sem-sem.mean(0))/np.maximum(sem.std(0),.1);f=np.column_stack([t,~valid,sw*sem*.35]);return t,f

def finish(fixed,a,idx):return [p['id'] for p in sorted(fixed+[a[j] for j in idx],key=order)]
def uniform(a,k,c):
 t,f=features(a,0);targets=np.linspace(0,1,k) if k>1 else [.5];idx=[] if c is None else [c];remain=list(range(len(a)))
 if c is not None:remain.remove(c);targets=np.delete(targets,int(np.argmin(abs(np.asarray(targets)-t[c]))))
 for target in targets:
  j=min(remain,key=lambda i:(abs(t[i]-target),a[i]['id']));idx.append(j);remain.remove(j)
 return idx

def km(a,k,c,sw):
 t,f=features(a,sw);centers=KMeans(n_clusters=k,random_state=812,n_init=5,algorithm='lloyd').fit(f).cluster_centers_;cost=cdist(centers,f,'sqeuclidean');idx=[]
 if c is not None:
  q=int(np.argmin(cost[:,c]));centers=np.delete(centers,q,axis=0);cost=np.delete(cost,q,axis=0);cost[:,c]=1e9;idx=[c]
 if len(centers):
  rows,cols=linear_sum_assignment(cost);idx+=list(map(int,cols))
 return idx

def fac(a,k,c,sw,alpha,qw):
 t,f=features(a,sw);D=cdist(f,f,'sqeuclidean');S=np.exp(-D/(2*.22**2));density=S.sum(1);w=density**(-alpha);w/=w.sum();q=np.array([p['observedq'] for p in a]);idx=[] if c is None else [c];best=np.zeros(len(a)) if c is None else S[:,c].copy()
 while len(idx)<k:
  gains=(np.maximum(S,best[:,None])-best[:,None]).T@w+qw*q/k
  gains[idx]=-np.inf;j=int(np.argmax(gains));idx.append(j);best=np.maximum(best,S[:,j])
 return idx

def predict(c,method,param):
 fixed,a,k,cover=partial(c)
 if not a:return finish(fixed,[],[])
 if method=='uniform':idx=uniform(a,k,cover)
 elif method=='kmeans':idx=km(a,k,cover,*param)
 else:idx=fac(a,k,cover,*param)
 assert len(idx)==k and len(set(idx))==k
 return finish(fixed,a,idx)
def measures(c,pred):
 ph={p['id']:p for p in c['photos']};eligible={p['episode'] for p in ph.values() if not p['sensitive'] and p['rank']!=3};selected=[ph[x] for x in pred];safe=[p for p in selected if not p['sensitive']];episodes={p['episode'] for p in safe};fixed,a,k,cover=partial(c);required=(c['cover'] in [p['id'] for p in fixed] or cover is not None)
 return {'coverage':len(episodes&eligible)/max(1,len(eligible)),'repeated_safe':len(safe)-len(episodes),'quality':float(np.mean([p['quality'] for p in safe])) if safe else 0,'known_sensitive':sum(p['rank']==3 for p in selected),'latent_sensitive':sum(p['sensitive'] for p in selected),'cover_required':int(required),'cover_lost':int(required and c['cover'] not in pred),'n':len(selected)}
C=[generate(sp,b,r,i) for sp,b,n in SPL for r in range(6) for i in range(n)];print('cases',len(C),flush=True)
# actual exact historic probe, reversed order control, and isolated boundary probes
trials=[]
for c in C:
 for seq in [c['photos'],list(reversed(c['photos']))]:trials.append({'photos':[{k:p[k] for k in ['id','time','rank']} for p in seq],'cover':c['cover'],'count':8})
base={'photos':[{'id':'a','time':1,'rank':0},{'id':'b','time':2,'rank':3},{'id':'c','time':3,'rank':1}],'cover':None};trials += [dict(base,count=0),dict(base,count=-1)]
P.joinpath('swift_inputs.json').write_text(json.dumps(trials,separators=(',',':')));subprocess.run([sys.argv[1],'swift_inputs.json','swift_outputs.json'],check=True);out=json.loads(P.joinpath('swift_outputs.json').read_text());assert len(out)==len(trials)
for i,c in enumerate(C):c['pred']={'original':out[2*i]};assert out[2*i]==out[2*i+1]
print('original executed',flush=True)
D=[c for c in C if c['split']=='dev'];grid={};selected={}
for m,ps in [('kmeans',[(s,) for s in [0,.5,1]]),('facility',list(it.product([0,.5,1],[0,.5,1],[0,.15,.3])))]:
 rows=[]
 for p in ps:
  mm=[measures(c,predict(c,m,p)) for c in D];cov=np.mean([x['coverage'] for x in mm]);qual=np.mean([x['quality'] for x in mm]);rows.append({'param':p,'coverage':float(cov),'quality':float(qual),'objective':float(cov+.25*qual)})
 grid[m]=rows;selected[m]=max(rows,key=lambda r:r['objective'])['param'];
 if m=='facility':selected['facility_time']=max([r for r in rows if r['param'][0]==0 and r['param'][2]==0],key=lambda r:r['objective'])['param']
print('selected',selected,flush=True)
selected['kmeans_time']=(0,);methods=['original','uniform',*selected]
for c in C:
 c['pred']['uniform']=predict(c,'uniform',())
 for m,param in selected.items():c['pred'][m]=predict(c,'kmeans' if m.startswith('kmeans') else 'facility',param)
 c['metrics']={m:measures(c,pred) for m,pred in c['pred'].items()}
summary={}
for sp,_,_ in SPL:
 summary[sp]={}
 for r in ['all',*REG]:
  subset=[c for c in C if c['split']==sp and (r=='all' or c['regime']==r)];row={'cases':len(subset)}
  for m in methods:
   vals=[c['metrics'][m] for c in subset];row[m]={k:float(np.mean([x[k] for x in vals])) if k in ['coverage','quality','repeated_safe'] else int(sum(x[k] for x in vals)) for k in vals[0]}
  summary[sp][r]=row
P.joinpath('raw.json').write_text(json.dumps(C,separators=(',',':')));P.joinpath('summary.json').write_text(json.dumps({'versions':{'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'python':sys.version},'selected':selected,'grid':grid,'summary':summary,'boundary':out[-2:],'counts':{'libraries':len(C),'swift_calls':len(trials)}},indent=2)+'\n');print(json.dumps({sp:summary[sp]['all'] for sp in ['test','stress']},indent=2));print('boundary',out[-2:])
