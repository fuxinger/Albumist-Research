import numpy as np, json, pathlib, subprocess, sys, scipy, sklearn
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from collections import Counter
P=pathlib.Path(__file__).parent
R=6371.0088
families=[('single',[(0,0)],[0]*6),('two',[(0,0),(65,0)],[0,1]*3),('three',[(0,0),(90,0),(0,90)],[0,1,2]*2),('adjacent',[(0,0),(22,0),(0,22),(22,22)],[0,1,2,3,2,3]),('chain',[(0,0),(18,0),(36,0),(54,0)],[0,1,2,3,2,3]),('main',[(0,0),(70,0),(0,70)],[0,0,0,0,1,2])]
def project(xy,lat,lon,rot):
 x,y=np.array(xy).T; b=np.arctan2(x,y)+rot; d=np.hypot(x,y)/R; p=np.radians(lat); l=np.radians(lon); q=np.arcsin(np.sin(p)*np.cos(d)+np.cos(p)*np.sin(d)*np.cos(b)); m=l+np.arctan2(np.sin(b)*np.sin(d)*np.cos(p),np.cos(d)-np.sin(p)*np.sin(q));return np.c_[np.degrees(q),(np.degrees(m)+180)%360-180].tolist()
def matrix(coords):
 a=np.radians(coords);dp=a[:,None,0]-a[None,:,0];dl=a[:,None,1]-a[None,:,1];h=np.sin(dp/2)**2+np.cos(a[:,None,0])*np.cos(a[None,:,0])*np.sin(dl/2)**2;d=2*R*np.arcsin(np.sqrt(np.clip(h,0,1)));np.fill_diagonal(d,0);return d
rows=[]
for fi,(fam,centers,nights) in enumerate(families):
 for split,ns,offset in [('dev',12,10000),('test',18,20000),('stress',18,30000)]:
  for seed in range(ns):
   rng=np.random.default_rng(offset+fi*100+seed); points=[]; labels=[]; days=[]; times=[]; evening=[]
   for day,area in enumerate(nights):
    # independent daytime destination is deliberately distant from overnight centers
    points.append(np.array([160+day*50,-110])+rng.normal(0,2,2));labels.append(10+day);days.append(day);times.append(1704067200+86400*day+43200);evening.append(False)
    shift=rng.normal(0,10 if split=='stress' else .7,2)
    for j in range(3):
     points.append(np.array(centers[area])+shift+rng.normal(0,7 if split=='stress' else 2,2));labels.append(area);days.append(day);times.append(1704067200+86400*day+19*3600+j*60);evening.append(True)
   for gi,lat in enumerate([-55,0,47,70]):
    lon=[179.95,0.03,8.04,-145.08][gi]+rng.uniform(-.15,.15);rot=rng.uniform(-np.pi,np.pi)
    rows.append(dict(id=len(rows),family=fam,split=split,seed=seed,geo=gi,coords=project(points,lat,lon,rot),times=times,labels=labels,days=days,evening=evening,truth=len(set(nights)),road=len(set(nights))>=3 and max(Counter(nights).values())/6<.5))
(P/'cases.json').write_text(json.dumps(rows,separators=(',',':')))
r=subprocess.run([sys.argv[1]],input=json.dumps(rows).encode(),capture_output=True,check=True);(P/'swift.json').write_bytes(r.stdout); orig={x['id']:x for x in json.loads(r.stdout)}
thresholds=[10,15,20,25,30,40]; methods=['single','average','complete','night_medoid_complete']
for row in rows:
 d=matrix(row['coords']);night=np.flatnonzero(row['evening']);day=np.flatnonzero(~np.array(row['evening']));med=[]
 for k in range(6):
  ix=np.array([i for i in night if row['days'][i]==k]);med.append(int(ix[np.argmin(d[np.ix_(ix,ix)].sum(axis=1))]))
 results={}
 for method in methods:
  ix=np.arange(len(d)) if method!='night_medoid_complete' else np.array(sorted(list(day)+med));D=d[np.ix_(ix,ix)];z=linkage(squareform(D,checks=False),method='complete' if method.startswith('night_') else method)
  for t in thresholds:
   lab=fcluster(z,t,criterion='distance'); nightdays={}
   for idx,label in zip(ix,lab):
    if row['evening'][idx]: nightdays.setdefault(int(label),set()).add(row['days'][idx])
   count=len(nightdays);share=max(map(len,nightdays.values()))/sum(map(len,nightdays.values()));road=count>=3 and len(set(lab))>=4 and share<.5
   results[f'{method}:{t}']=[count,bool(road)]
 row['pred']=results;row['original']=[orig[row['id']]['stops'],orig[row['id']]['kind']=='roadTrip']
selected={m:min(thresholds,key=lambda t:(np.mean([abs(r['pred'][f'{m}:{t}'][0]-r['truth']) for r in rows if r['split']=='dev']),t)) for m in methods}
summary={'versions':{'scipy':scipy.__version__,'numpy':np.__version__,'sklearn':sklearn.__version__},'selected':selected,'scores':{}}
for split in ['dev','test','stress']:
 subset=[r for r in rows if r['split']==split];summary['scores'][split]={}
 for name in ['original']+methods:
  def p(r):return r['original'] if name=='original' else r['pred'][f'{name}:{selected[name]}']
  def stats(a):return {'n':len(a),'exact':sum(p(r)[0]==r['truth'] for r in a),'mae':float(np.mean([abs(p(r)[0]-r['truth']) for r in a])),'road_wrong':sum(p(r)[1]!=r['road'] for r in a)}
  groups={(r['family'],r['seed']) for r in subset};summary['scores'][split][name]={**stats(subset),'geo_variable':sum(len({tuple(p(r)) for r in subset if (r['family'],r['seed'])==g})>1 for g in groups),'groups':len(groups),'families':{f:stats([r for r in subset if r['family']==f]) for f,*_ in families}}
(P/'raw.json').write_text(json.dumps(rows,separators=(',',':')));(P/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps({s:{m:{k:v for k,v in a.items() if k!='families'} for m,a in d.items()} for s,d in summary['scores'].items()},indent=2));print('selected',selected)
