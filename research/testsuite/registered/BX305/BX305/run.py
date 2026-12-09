from pathlib import Path
import random,json,math,sys,hashlib,inspect
import numpy as np, sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
P=Path(__file__).parent

def gen(seed,split):
 r=random.Random(seed);stress=split=='stress';truth=r.randrange(2);k=seed%5
 def obs(err,miss):return -1 if r.random()<miss else truth^int(r.random()<err)
 a=obs(.12 if not stress else .32,.12); independent=r.random()<(.7 if not stress else .4); b=obs(.13 if not stress else .33,.15) if independent else a
 vis=obs(.28 if not stress else .4,.08);valid=r.random()>(.08 if not stress else .3)
 if k==1 and stress: a=b=1-truth # common systematic error even across purported sources
 x=[a,b,vis,int(independent),int(valid)]
 o=dict(seed=seed,split=split,regime=k,x=x,truth=truth,twin=0)
 return [o,dict(o,truth=1-truth,twin=1)] if k==0 else [o]
def gate(x,ind=True,rev=True):
 a,b,v,i,r=x
 return a if a>=0 and a==b and (i or not ind) and (r or not rev) else None
rows=[o for s,b,n in [('dev',30100,60),('val',30200,60),('test',30300,120),('stress',30500,120)] for seed in range(b,b+n) for o in gen(seed,s)]
def xy(s):
 z=[o for o in rows if o['split']==s];return np.asarray([o['x'] for o in z]),np.asarray([o['truth'] for o in z])
X,y=xy('dev');V,w=xy('val'); models={c:LogisticRegression(C=c,max_iter=1000,random_state=0).fit(X,y) for c in [.1,1,10]};loss={c:float(log_loss(w,m.predict_proba(V))) for c,m in models.items()};c=min(loss,key=loss.get);model=models[c]
for o,p in zip(rows,model.predict_proba(np.asarray([o['x'] for o in rows]))[:,1]):
 obs=[x for x in o['x'][:3] if x>=0];o['p']={'logistic':float(p),'vote':sum(obs)/len(obs) if obs else .5}
thresholds={}
for method in ['logistic','vote']:
 candidates=[]
 for t in [.5,.6,.7,.8,.9,.95,.99]:
  z=[o for o in rows if o['split']=='val' and max(o['p'][method],1-o['p'][method])>=t];wrong=sum(int(o['p'][method]>=.5)!=o['truth'] for o in z)
  if z and wrong/len(z)<=.05:candidates.append((len(z),t))
 thresholds[method]=max(candidates)[1] if candidates else None
for o in rows:
 o['pred']={m:int(p>=.5) if thresholds[m] is not None and max(p,1-p)>=thresholds[m] else None for m,p in o['p'].items()};o['pred'].update(hybrid=gate(o['x']),no_ind=gate(o['x'],False,True),no_rev=gate(o['x'],True,False))
s={}
for split in ['dev','val','test','stress']:
 z=[o for o in rows if o['split']==split];s[split]={m:{'n':len(z),'accepted':sum(o['pred'][m] is not None for o in z),'wrong':sum(o['pred'][m] is not None and o['pred'][m]!=o['truth'] for o in z)} for m in z[0]['pred']};s[split]['brier']={m:sum((o['p'][m]-o['truth'])**2 for o in z)/len(z) for m in z[0]['p']};s[split]['twin_pairs']=sum(o['twin'] for o in z)
result=dict(splits=s,validation_log_loss=loss,C=c,thresholds=thresholds,environment=dict(python=sys.version,sklearn=sklearn.__version__,numpy=np.__version__,logistic_source_sha256=hashlib.sha256(Path(inspect.getfile(LogisticRegression)).read_bytes()).hexdigest()))
(P/'raw.json').write_text(json.dumps(rows,separators=(',',':')));(P/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
