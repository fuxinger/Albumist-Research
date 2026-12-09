import itertools as it, collections as co, random, json, pathlib, subprocess, sys, statistics as st, hashlib, inspect, importlib.metadata as md
import numpy as np, networkx as nx, scipy
from scipy.cluster.hierarchy import linkage,fcluster
P=pathlib.Path(__file__).parent
splits={'dev':(83101,16),'val':(83102,24),'test':(83103,48),'stress':(83104,48)}
families=['cohesive','bridge_twins','overlap','nested','coincidental','protected']
rows=[]
for split,(seed,n) in splits.items():
 rng=random.Random(seed)
 for f in families:
  for rep in range(n):
   m=rng.randint(10,20); cursor=0
   def block(k):
    global cursor
    a=set(range(cursor,cursor+k));cursor+=k;return a
   x=block(m);y=block(m+rng.randint(4,10));z=block(m);u=[block(rng.randint(2,5)) for _ in range(6)];excluded=[];restricted=[]
   if f=='cohesive': a=[x|u[0],x|u[1],x|u[2],z|u[3]];truth=[[[0,1,2]]]
   elif f=='bridge_twins': a=[x|u[0],x|y|u[1],y|z|u[2],z|u[3]];truth=[[[0,1],[2,3]],[[0,1,2,3]]]
   elif f=='overlap': a=[x|u[0],x|z|u[1],z|u[2]];truth=[[[0,1],[1,2]]]
   elif f=='nested': a=[x,x|z,x|z|y, y];truth=[[]]
   elif f=='coincidental': a=[x|u[0],x|u[1],z|u[2]];truth=[[]]
   else: a=[x|u[0],x|u[1],x|u[2],x|u[3],set(sorted(x)[:3])];excluded=[2];restricted=[3];truth=[[[0,1]]]
   # Stress: corrupt every observed album except tiny control, symmetric across methods.
   if split=='stress':
    for i,p in enumerate(a):
     if f=='protected' and i==4:continue
     remove=round(len(p)*rng.uniform(.1,.28));p=p-set(rng.sample(sorted(p),remove));pool=sorted((x|y|z|set().union(*u))-p);a[i]=p|set(rng.sample(pool,min(len(pool),round(len(p)*rng.uniform(.12,.28)))))
   # random ID permutation, truth labels correspond, no repeated seeds within split
   perm=list(range(len(a)));rng.shuffle(perm);inv={v:k for k,v in enumerate(perm)};a=[a[i] for i in perm];truth=[[[inv[v] for v in g] for g in t] for t in truth]
   rows.append(dict(id=len(rows),split=split,family=f,albums=[list(map(str,sorted(p))) for p in a],excluded=[inv[i] for i in excluded],restricted=[inv[i] for i in restricted],truth=truth))
(P/'cases.json').write_text(json.dumps(rows,separators=(',',':')))
grid=list(it.product([.2,.3,.4],[.6,.7,.8]));margin=[0,.15,.3]
def pairs(gs):return set().union(*(set(it.combinations(sorted(g),2)) for g in gs)) if gs else set()
def score(row,gs):
 pred=pairs(gs);out=[]
 for t in row['truth']:
  tru=pairs(t);tp=len(tru&pred);fp=len(pred-tru);fn=len(tru-pred)
  out.append(dict(tp=tp,fp=fp,fn=fn,f1=2*tp/(2*tp+fp+fn) if tp+fp+fn else 1,exact=pred==tru,unsafe=fp>0))
 return out
def evaluate(rr,gg):
 d=[x for r,g in zip(rr,gg) for x in score(r,g)];tp=sum(x['tp'] for x in d);fp=sum(x['fp'] for x in d);fn=sum(x['fn'] for x in d)
 # equally weight physical libraries even when twins have two alternatives
 macro=st.mean(st.mean(x['f1'] for x in score(r,g)) for r,g in zip(rr,gg))
 return dict(groups=len(rr),truth_alternatives=len(d),tp=tp,fp=fp,fn=fn,macro_f1=macro,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,exact=sum(x['exact'] for x in d),unsafe=sum(x['unsafe'] for x in d),mean_suggestions=st.mean(map(len,gg)),overlapping_recs=sum(sum(co.Counter(v for g in gs for v in g)[v]>1 for v in set(v for g in gs for v in g)) for gs in gg))
def norm(gs):return sorted([sorted(g) for g in gs])
def methods(r,j,c,method,margin=0):
 a=list(map(set,r['albums']));eligible=[i for i,p in enumerate(a) if len(p)>=5 and i not in r['excluded'] and i not in r['restricted']];G=nx.Graph();G.add_nodes_from(eligible);aff={}
 for i,k in it.combinations(eligible,2):
  v=len(a[i]&a[k]);s=max(v/len(a[i]|a[k])/j,v/min(len(a[i]),len(a[k]))/c);aff[i,k]=s
  if s>=1-1e-12:G.add_edge(i,k)
 def valid(g):return len(g)>1 and len(set.union(*(a[i] for i in g)))>max(len(a[i]) for i in g)
 if method=='complete':
  if len(eligible)<2:return []
  ds=[max(0,2-min(2,aff[i,k])) for i,k in it.combinations(eligible,2)];lab=fcluster(linkage(np.array(ds),method='complete'),1+1e-12,criterion='distance');groups=co.defaultdict(list)
  for i,k in zip(eligible,lab):groups[int(k)].append(i)
  return norm([g for g in groups.values() if valid(g)])
 cliques=[sorted(g) for g in nx.find_cliques(G) if valid(g)]
 if method=='clique':return norm(cliques)
 if method=='selective':
  strength=[min(aff[i,k] for i,k in it.combinations(g,2)) for g in cliques];return norm([g for i,g in enumerate(cliques) if all(not set(g)&set(h) or strength[i]>strength[k]+margin+1e-12 for k,h in enumerate(cliques) if k!=i)])
 raise ValueError(method)
def swift(rr,params):
 inputs=[]
 for j,c in params:
  for r in rr:inputs.append({k:r[k] for k in ['albums','excluded','restricted']}|dict(id=len(inputs),j=j,c=c))
 cp=subprocess.run([sys.argv[1]],input=json.dumps(inputs).encode(),capture_output=True,check=True);out=json.loads(cp.stdout);assert len(out)==len(inputs)
 return inputs,out
# all dev original grid; later call exactly default and tuned (even if same, deduplicate).
dev=[r for r in rows if r['split']=='dev'];inp,out=swift(dev,grid);n=len(dev);raw_swift=[dict(stage='dev',case_id=r['id'],input=x,output=y) for i,(x,y) in enumerate(zip(inp,out)) for r in [dev[i%n]]]
fit={};options={}
for method in ['original','complete','clique','selective']:
 records=[]
 for idx,(j,c) in enumerate(grid):
  for mar in margin if method=='selective' else [0]:
   gs=[norm([g['ids'] for g in z['groups']]) for z in out[idx*n:(idx+1)*n]] if method=='original' else [methods(r,j,c,method,mar) for r in dev]
   met=evaluate(dev,gs);records.append(dict(j=j,c=c,margin=mar,metrics=met))
 best=max(records,key=lambda z:(z['metrics']['macro_f1'],-z['metrics']['mean_suggestions'],-(abs(z['j']-.3)+abs(z['c']-.7))));fit[method]=records;options[method]={k:best[k] for k in ['j','c','margin']}
summary={'options':options,'fit':fit,'splits':{},'versions':{'networkx':nx.__version__,'scipy':scipy.__version__,'networkx_source_sha256':hashlib.sha256(pathlib.Path(inspect.getfile(nx.algorithms.clique)).read_bytes()).hexdigest()}}
raw=[]
for split in splits:
 rr=[r for r in rows if r['split']==split];n=len(rr);params=list(dict.fromkeys([(.3,.7),(options['original']['j'],options['original']['c'])]));inp,out=swift(rr,params);raw_swift.extend(dict(stage='evaluation',case_id=rr[i%n]['id'],input=x,output=y) for i,(x,y) in enumerate(zip(inp,out)))
 vals={}
 for arm,method,param in [('original_default','original',(.3,.7,0)),('original_tuned','original',tuple(options['original'][k] for k in ['j','c','margin']))]+[(k,k,tuple(options[k][x] for x in ['j','c','margin'])) for k in ['complete','clique','selective']]:
  j,c,mar=param
  gs=[norm([g['ids'] for g in z['groups']]) for z in out[params.index((j,c))*n:(params.index((j,c))+1)*n]] if method=='original' else [methods(r,j,c,method,mar) for r in rr]
  vals[arm]=gs
 for i,r in enumerate(rr):raw.append(dict(id=r['id'],pred={k:v[i] for k,v in vals.items()}))
 summary['splits'][split]={}
 for f in ['all']+families:
  ii=[i for i,r in enumerate(rr) if f=='all' or r['family']==f];summary['splits'][split][f]={k:evaluate([rr[i] for i in ii],[gs[i] for i in ii]) for k,gs in vals.items()}
(P/'raw_swift.json').write_text(json.dumps(raw_swift,separators=(',',':')));(P/'raw.json').write_text(json.dumps(raw,separators=(',',':')));summary['swift_calls']=len(raw_swift);(P/'summary.json').write_text(json.dumps(summary,indent=2));print('versions',summary['versions'],'options',options,'actual calls',len(raw_swift),'physical cases',len(rows));
for split,ss in summary['splits'].items():
 print(split,ss['all'])
