import pathlib,json,subprocess,sys,numpy as np
from collections import Counter,defaultdict
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
P=pathlib.Path(__file__).parent;R=6371.0088
# Standalone new generator: local points on geodesic offsets from one of 5 geographically different origins.
def coord(x,y,lat,lon):
 p,l=np.radians([lat,lon]);b=np.arctan2(x,y);d=np.hypot(x,y)/R;q=np.arcsin(np.sin(p)*np.cos(d)+np.cos(p)*np.sin(d)*np.cos(b));m=l+np.arctan2(np.sin(b)*np.sin(d)*np.cos(p),np.cos(d)-np.sin(p)*np.sin(q));return [float(np.degrees(q)),float((np.degrees(m)+180)%360-180)]
def distances(coords):
 a=np.radians(coords);v=np.c_[np.cos(a[:,0])*np.cos(a[:,1]),np.cos(a[:,0])*np.sin(a[:,1]),np.sin(a[:,0])];delta=v[:,None]-v[None,:];return 2*R*np.arcsin(np.clip(np.linalg.norm(delta,axis=-1)/2,0,1))
patterns=[('single',[[0]]*6,65),('two_same',[[0,1]]*6,65),('three',[[0],[1],[2],[0],[1],[2]],65),('four_mixed',[[0,1],[1,2],[2,3],[3,0],[1,3],[0,2]],65),('close',[[0,1],[1],[2],[2,3],[3],[0,1]],16)]
rows=[]
for fi,(name,nights,sep) in enumerate(patterns):
 for split,n,base in [('dev',16,411000),('test',24,421000),('stress',24,431000)]:
  for k in range(n):
   rng=np.random.default_rng(base+fi*100+k);lat,lon=[(52,13),(-30,151),(69,179.95),(4,-76),(-54,-68)][k%5];xy=[];days=[];evening=[];labels=[];times=[];centers=[(0,0),(sep,0),(0,sep),(sep,sep)];singles=0
   for day,areas in enumerate(nights):
    xy.append(np.array([160+day*45,-120]));days.append(day);evening.append(False);labels.append(10+day);times.append(1704067200+86400*day+43200)
    shift=rng.normal(0,6 if split=='stress' else 1,2);minute=0
    for area in areas:
     support=1 if rng.random()<.30 else 3;singles+=support==1
     for _ in range(support):
      xy.append(np.array(centers[area])+shift+rng.normal(0,4 if split=='stress' else 1.5,2));days.append(day);evening.append(True);labels.append(area);times.append(1704067200+86400*day+19*3600+minute*60);minute+=1
    if split=='stress' and rng.random()<.7:
     # A real observation from the first area with corrupted GPS far from it.
     xy.append(np.array(centers[areas[0]])+rng.uniform(45,95,2));days.append(day);evening.append(True);labels.append(areas[0]);times.append(1704067200+86400*day+19*3600+minute*60)
   cnt=Counter(a for night in nights for a in set(night));truth=len(cnt);road=truth>=3 and max(cnt.values())/sum(cnt.values())<.5
   rows.append(dict(id=len(rows),family=name,split=split,coords=[coord(*p,lat,lon) for p in xy],days=days,evening=evening,labels=labels,times=times,truth=truth,road=road,singletons=singles))
(P/'counter_cases.json').write_text(json.dumps(rows,separators=(',',':')));p=subprocess.run([sys.argv[1]],input=json.dumps(rows).encode(),capture_output=True,check=True);(P/'counter_swift.json').write_bytes(p.stdout);o={a['id']:a for a in json.loads(p.stdout)}
fixed=json.loads((P/'summary.json').read_text())['selected'];grid=[(l,g,s) for l in [8,15,25] for g in [10,20,30] for s in [1,2,3]]
def cl(D,ix,method,t):
 if len(ix)<=1:return np.ones(len(ix),dtype=int)
 return fcluster(linkage(squareform(D[np.ix_(ix,ix)],checks=False),method=method),t,criterion='distance')
def output(row,ix,lab):
 nights=defaultdict(set)
 for i,k in zip(ix,lab):
  if row['evening'][i]:nights[int(k)].add(row['days'][i])
 if not nights:return None
 return [len(nights),len(nights)>=3 and len(set(lab))>=4 and max(map(len,nights.values()))/sum(map(len,nights.values()))<.5]
for row in rows:
 D=distances(row['coords']);day=np.flatnonzero(~np.array(row['evening']));night=np.flatnonzero(row['evening']);per=[[i for i in night if row['days'][i]==d] for d in range(6)];med=lambda ix:int(ix[np.argmin(D[np.ix_(ix,ix)].sum(axis=1))]);results={}
 for m,t in fixed.items():
  ix=list(range(len(D))) if m!='night_medoid_complete' else sorted(list(day)+[med(x) for x in per]);results[m]=output(row,ix,cl(D,ix,'complete' if m.startswith('night_') else m,t))
 for l,g,s in grid:
  selected=[];valid=True
  for ix in per:
   labels=cl(D,ix,'complete',l);groups=[[i for i,k in zip(ix,labels) if k==a] for a in sorted(set(labels))];good=[med(q) for q in groups if len(q)>=s]
   if not good:valid=False;break
   selected+=good
  ix=sorted(list(day)+selected);results[f'{l}:{g}:{s}']=output(row,ix,cl(D,ix,'complete',g)) if valid else None
 row['pred']=results;row['original']=[o[row['id']]['stops'],o[row['id']]['kind']=='roadTrip']
keys=[f'{l}:{g}:{s}' for l,g,s in grid];dev=[r for r in rows if r['split']=='dev'];loss=lambda k:sum(abs(r['pred'][k][0]-r['truth']) if r['pred'][k] is not None else 2 for r in dev);best=min(keys,key=loss)
sumry={'selected':best,'dev_losses':{k:loss(k) for k in keys},'scores':{}}
for s in ['dev','test','stress']:
 rr=[r for r in rows if r['split']==s];sumry['scores'][s]={}
 for m in ['original']+list(fixed)+['support']:
  def p(r):return r['original'] if m=='original' else r['pred'][best if m=='support' else m]
  def stats(rs):
   ps=[(r,p(r)) for r in rs if p(r) is not None];return dict(n=len(rs),accepted=len(ps),exact=sum(q[0]==r['truth'] for r,q in ps),mae=sum(abs(q[0]-r['truth']) for r,q in ps)/len(ps) if ps else None,road_wrong=sum(q[1]!=r['road'] for r,q in ps))
  sumry['scores'][s][m]={**stats(rr),'families':{name:stats([r for r in rr if r['family']==name]) for name,*_ in patterns}}
(P/'counter_raw.json').write_text(json.dumps(rows,separators=(',',':')));(P/'counter_summary.json').write_text(json.dumps(sumry,indent=2));print('selected',best);print(json.dumps({s:{m:{k:v for k,v in a.items() if k!='families'} for m,a in d.items()} for s,d in sumry['scores'].items()},indent=2))
