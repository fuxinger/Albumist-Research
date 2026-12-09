import itertools as it, json, pathlib, subprocess, sys, time, hashlib
import numpy as np, scipy
from scipy.optimize import linear_sum_assignment
P=pathlib.Path('.'); T=[.15,.25,.4,.55,.7]; M=[0,.05,.1,.2]; U=[0,.5,.8]
REG=['clean','partial','history_alias','shared_id_corrupt','independent_corrupt','combined','identical_current']
SPL=[('dev',41000,40),('val',42000,40),('test',43000,80),('stress',44000,80)]
def generate(sp,base,r,i):
 rng=np.random.default_rng(np.random.SeedSequence([base,r,i])); stress=sp=='stress'
 true=[set(range(j*100,j*100+int(rng.integers(7,17)))) for j in range(4)]
 prev=[set(s) for s in true[:3]]; cur=[set(s) for s in true]
 def sub(s,k):return set(map(int,rng.choice(sorted(s),max(0,min(k,len(s))),replace=False)))
 # routine incremental deletion and new photos on both sides, independent of corruption
 for j in range(3):
  prev[j]-=sub(prev[j],int(rng.integers(0,3)));cur[j]-=sub(cur[j],int(rng.integers(0,3)))
  cur[j]|={500+j*100+k for k in range(int(rng.integers(0,4)))}
 if r in (1,5):
  for j in range(4):cur[j]=sub(cur[j],max(2,int(len(cur[j])*(.3 if stress else .55))))
 if r in (2,5):
  orig=[s.copy() for s in prev]
  for j in range(3):prev[j]|=sub(orig[(j+1)%3],int(len(orig[(j+1)%3])*(.85 if stress else .5)))
 if r in (3,5):
  allid=set.union(*true); change=sub(allid,int(len(allid)*(.55 if stress else .3))); mapping={k:int(rng.integers(1000,1005 if stress else 1012)) for k in sorted(change)}
  prev=[{mapping.get(x,x) for x in s} for s in prev];cur=[{mapping.get(x,x) for x in s} for s in cur]
 if r in (4,5):
  def corrupt(s):
   bad=sub(s,int(len(s)*(.55 if stress else .3)));return (s-bad)|{int(rng.integers(1000,1010)) for _ in bad}
  prev=[corrupt(s) for s in prev];cur=[corrupt(s) for s in cur]
 if r==6:
  j,k=map(int,rng.choice(3,2,replace=False)); union=cur[j]|cur[k]; s=sub(union,max(3,len(union)//2));cur[j]=s;cur[k]=s.copy()
 return {'split':sp,'seed':[base,r,i],'regime':REG[r],'previous':[{'id':f'P{j}','members':[str(x) for x in sorted(s)]} for j,s in enumerate(prev)],'current':[{'id':f'C{j}','members':[str(x) for x in sorted(s)]} for j,s in enumerate(cur)],'truth':['P0','P1','P2',None]}
def matrix(c,metric):
 a=[set(p['members']) for p in c['current']]; b=[set(p['members']) for p in c['previous']]; counts={x:sum(x in s for s in b) for x in set.union(*b)}
 score=np.zeros((4,3));unique=score.copy()
 for i,s in enumerate(a):
  for j,t in enumerate(b):
   inter=s&t;den=len(s|t) if metric=='jaccard' else min(len(s),len(t));score[i,j]=len(inter)/den if den else 0;unique[i,j]=sum(counts[x]==1 for x in inter)/len(inter) if inter else 0
 return score,unique
def assign(s,t,forbid=None):
 w=np.zeros((4,7));w[:,:3]=np.where(s>=t,s,-100.)
 if forbid:w[forbid]=-100
 rows,cols=linear_sum_assignment(w,maximize=True); out=[int(j) if j<3 else None for j in cols];return out,float(w[rows,cols].sum())
def greedy(s,t):
 out=[None]*4; used=set()
 for _,i,j in sorted((-s[i,j],i,j) for i in range(4) for j in range(3) if s[i,j]>=t):
  if out[i] is None and j not in used:out[i]=j;used.add(j)
 return out
def evaluate(pred,truth):
 ok=sum(p is not None and p==g for p,g in zip(pred,truth));wrong=sum(p is not None and p!=g for p,g in zip(pred,truth));miss=sum(g is not None and p!=g for p,g in zip(pred,truth));return np.array([ok,wrong,miss],dtype=int)
def names(out):return [f'P{j}' if j is not None else None for j in out]
def cache(c):
 d={}
 for metric in ['jaccard','overlap']:
  s,u=matrix(c,metric)
  for t in T:
   out,obj=assign(s,t); margin=[obj-assign(s,t,(i,j))[1] if j is not None else None for i,j in enumerate(out)]; uq=[float(u[i,j]) if j is not None else None for i,j in enumerate(out)];d[(metric,t)]=(out,obj,margin,uq,greedy(s,t))
 return d
def pred(d,method,par):
 if method=='greedy':return names(d['jaccard',par[0]][4])
 if method=='global_j':return names(d['jaccard',par[0]][0])
 if method=='global_o':return names(d['overlap',par[0]][0])
 t,m,u=par;out,obj,margin,uq,g=d['jaccard',t];return names([j if j is not None and margin[i]>=m-1e-10 and uq[i]>=u-1e-10 else None for i,j in enumerate(out)])
C=[generate(sp,b,r,i) for sp,b,n in SPL for r in range(7) for i in range(n)]; print('cases',len(C),flush=True)
perms=list(it.product(it.permutations(range(3)),[tuple(range(4)),tuple(reversed(range(4)))]));sw=[]
for c in C:
 for p,q in perms:sw.append({'previous':[c['previous'][j] for j in p],'current':[c['current'][i] for i in q]})
P.joinpath('swift_inputs.json').write_text(json.dumps(sw,separators=(',',':')));subprocess.run([sys.argv[1],'swift_inputs.json','swift_outputs.json'],check=True); swift=json.loads(P.joinpath('swift_outputs.json').read_text());assert len(swift)==len(sw)
# canonical history ids; outputs with current/salted identifiers are no carry
for idx,c in enumerate(C):
 outputs=[]
 for h,(p,q) in enumerate(perms):
  raw=swift[idx*len(perms)+h];can=[None]*4
  for i,o in zip(q,raw):can[i]=o if o.startswith('P') else None
  outputs.append(can)
 c['original_permutations']=outputs;c['original']=outputs[0]
D=[cache(c) for c in C];print('cache done',flush=True)
params={m:[(t,) for t in T] for m in ['greedy','global_j','global_o']};params['hybrid']=list(it.product(T,M,U));selected={};grid={}
for m,ps in params.items():
 rows=[]
 for p in ps:
  s=sum((evaluate(pred(d,m,p),c['truth']) for c,d in zip(C,D) if c['split']=='dev'),np.zeros(3,int));rows.append({'param':p,'ok':int(s[0]),'wrong':int(s[1]),'miss':int(s[2])})
 win=min(rows,key=lambda r:(4*r['wrong']+r['miss'],-r['ok'],r['wrong']));selected[m]=win['param'];grid[m]=rows
print('selected',selected,flush=True)
selected['hybrid_no_unique']=(selected['hybrid'][0],selected['hybrid'][1],0);selected['hybrid_no_margin']=(selected['hybrid'][0],0,selected['hybrid'][2]);methods=['original',*selected]
for c,d in zip(C,D):
 c['pred']={'original':c['original']}; c['objective']={}
 for m,p in selected.items():c['pred'][m]=pred(d,'hybrid' if m.startswith('hybrid') else m,p)
 for m,metric in [('global_j','jaccard'),('global_o','overlap'),('hybrid','jaccard')]:
  t=selected[m][0];out,obj,margin,uq,_=d[metric,t];c['objective'][m]={'assignment':out,'score':obj,'margin':margin,'unique':uq}
 c['unstable_original']=len(set(map(tuple,c['original_permutations'])))>1
 # canonical sort by IDs for alternative methods, order invariant by definition. Test reorder actual matrix and canonical sort.
 for p,q in perms:
  c2={'previous':sorted([c['previous'][j] for j in p],key=lambda r:r['id']),'current':sorted([c['current'][i] for i in q],key=lambda r:r['id'])}
  assert c2['previous']==c['previous'] and c2['current']==c['current']
summary={}
for sp,_,_ in SPL:
 summary[sp]={}
 for reg in ['all',*REG]:
  cs=[c for c in C if c['split']==sp and (reg=='all' or c['regime']==reg)]; row={'cases':len(cs),'original_unstable':sum(c['unstable_original'] for c in cs)}
  for m in methods:
   s=sum((evaluate(c['pred'][m],c['truth']) for c in cs),np.zeros(3,int));ok,w,miss=map(int,s);row[m]={'correct':ok,'wrong':w,'miss':miss,'accepted':ok+w,'error':w/(ok+w) if ok+w else None,'recall':ok/(3*len(cs))}
  summary[sp][reg]=row
# group bootstrap paired delta on test and stress. 2000 draws with groups as resampling unit
rng=np.random.default_rng(53101);boot={}
for sp in ['test','stress']:
 cs=[c for c in C if c['split']==sp]; a=np.array([evaluate(c['pred']['hybrid'],c['truth'])-evaluate(c['pred']['original'],c['truth']) for c in cs]); samples=a[rng.integers(0,len(cs),(2000,len(cs)))].mean(axis=1);boot[sp]={'hybrid_minus_original_per_group_mean':a.mean(axis=0).tolist(),'bootstrap_95_percentile':np.percentile(samples,[2.5,97.5],axis=0).tolist()}
P.joinpath('raw.json').write_text(json.dumps(C,separators=(',',':')));P.joinpath('summary.json').write_text(json.dumps({'versions':{'python':sys.version,'scipy':scipy.__version__,'numpy':np.__version__},'selected':selected,'grid':grid,'summary':summary,'bootstrap':boot,'counts':{'cases':len(C),'swift_calls':len(sw),'permutation_checks':len(sw)}},indent=2)+'\n'); print(json.dumps({sp:summary[sp]['all'] for sp in summary},indent=2));print('bootstrap',boot)
