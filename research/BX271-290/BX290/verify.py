import json,sys,math,itertools,statistics,hashlib
from pathlib import Path
root=Path(sys.argv[1]);h,r,s=[json.loads((root/p/'results.json').read_text()) for p in ('BX280','BX285','BX290')]
assert [len(x['rows']) for x in (h,r,s)]==[156,128,576]
sets=[{x['seed'] for x in d['rows']} for d in (h,r,s)];assert all(len(a)==len(d['rows']) for a,d in zip(sets,(h,r,s))) and all(not a&b for a,b in itertools.combinations(sets,2))
for d in (h,r,s):
 groups=[{a['seed'] for a in d['rows'] if a['split']==k} for k in ('dev','test','stress')];assert all(not a&b for a,b in itertools.combinations(groups,2))
# Original Swift outputs are independently checked with the published haversine formula and input validity.
for a in h['rows']:
 for v,o in zip(a['data'],a['swift']):
  valid=(-90<=v['lat']<=90 and -180<=v['lon']<=180 and not(abs(v['lat'])<.0001 and abs(v['lon'])<.0001) and (v['accuracy'] is None or v['accuracy']<=5000));assert valid==o['accepted']
  if valid:assert abs(o['distance']-6371008.8*abs(math.radians(v['lat']-48)))<1e-6
  else:assert o.get('distance') is None
 for m,p in a['answers'].items():
  y=a['truth'];pred=[int(v>=.5) for v in p];cov=[max(v,1-v)>=h['params'][m]['threshold'] and v!=.5 for v in p];wrong=[x!=z for x,z in zip(pred,y)];z=a['scores'][m];assert z['n']==len(y) and z['covered']==sum(cov) and z['wrong']==sum(c and w for c,w in zip(cov,wrong));assert z['false_away']==sum(c and x==1 and t==0 for c,x,t in zip(cov,pred,y));assert z['false_home']==sum(c and x==0 and t==1 for c,x,t in zip(cov,pred,y));assert z['forced_wrong']==sum(wrong);assert abs(z['brier']-statistics.mean((v-t)**2 for v,t in zip(p,y)))<1e-12
  b=[x!=z for x,z in zip(pred,pred[1:])];a0=[x!=z for x,z in zip(y,y[1:])];assert (z['btp'],z['bfp'],z['bfn'])==(sum(x and t for x,t in zip(b,a0)),sum(x and not t for x,t in zip(b,a0)),sum(not x and t for x,t in zip(b,a0)))
for split,groups in h['summary'].items():
 for reg,arms in groups.items():
  rr=[a for a in h['rows'] if a['split']==split and (reg=='all' or a['regime']==reg)]
  for arm,metrics in arms.items():
   for k,val in metrics.items():assert abs(val-(statistics.mean if k=='brier' else sum)(a['scores'][arm][k] for a in rr))<1e-10
for m,opts in h['tuning'].items():assert min(opts,key=lambda a:a['brier'])['opt']==h['params'][m]['opt']
# Independent exhaustive 8-state-sequence enumeration for short prefixes of 12 libraries.
sys.path.insert(0,str(root/'BX280'));from probe import probs
for row in h['rows'][::13]:
 k=8;short={a:row[a][:k] for a in ('t','data','swift')};temp,tau=h['params']['hmm']['opt'];em=probs(short,'logistic',temp,tau);weight=0.;post=[0.]*k
 for path in itertools.product((0,1),repeat=k):
  w=.5
  for i,state in enumerate(path):
   w*=em[i] if state else 1-em[i]
   if i:
    sw=(1-math.exp(-(short['t'][i]-short['t'][i-1])/tau))/2;w*=sw if state!=path[i-1] else 1-sw
  weight+=w
  for i,state in enumerate(path):post[i]+=w*state
 assert max(abs(x/weight-y) for x,y in zip(post,probs(short,'hmm',temp,tau)))<1e-10
# Distances and quantile via independent scalar operations; radius checks from saved anchor and prediction values.
for a in r['rows']:
 ix=a['ix'];hid=a['hidden'];assert set(hid)==set(range(len(a['t'])))-set(ix);t=a['t'];truth=a['truth'];obs=a['obs']
 def quantile(v,q):
  x=sorted(v);j=q*(len(x)-1);lo=math.floor(j);hi=math.ceil(j);return x[lo]+(j-lo)*(x[hi]-x[lo])
 for m,p in a['pred'].items():
  e=[math.dist(v,truth[i]) for i,v in zip(hid,p)];assert all(abs(a['scores'][m][k]-val)<1e-10 for k,val in [('mean',statistics.mean(e)),('q90',quantile(e,.9)),('max',max(e))])
 e=[math.dist(v,truth[i]) for i,v in zip(hid,a['pred']['linear'])];bounds=[]
 for i,v in zip(hid,a['pred']['linear']):
  l=max(j for j,k in enumerate(ix) if k<i);u=min(j for j,k in enumerate(ix) if k>i);bounds.append(min(math.dist(v,obs[l])+1.5*(t[i]-t[ix[l]])+.15,math.dist(v,obs[u])+1.5*(t[ix[u]]-t[i])+.15))
 assert max(abs(x-y) for x,y in zip(bounds,a['radius']))<1e-10;assert a['inside']==sum(x<=y+1e-10 for x,y in zip(e,bounds));assert a['selected']==sum(v<=1 for v in bounds);assert abs(a['selected_error_sum']-sum(x for x,y in zip(e,bounds) if y<=1))<1e-10
 assert a['anchor_bound_valid']==all(math.dist(x,truth[i])<=.15 for x,i in zip(obs,ix));assert a['speed_bound_valid']==all(math.dist(x,y)<=1.5 for x,y in zip(truth,truth[1:]))
for split,groups in r['summary'].items():
 for reg,val in groups.items():
  rr=[a for a in r['rows'] if a['split']==split and (reg=='all' or a['regime']==reg)]
  assert val['hidden']==sum(len(a['hidden']) for a in rr) and val['inside']==sum(a['inside'] for a in rr) and val['selected']==sum(a['selected'] for a in rr) and val['valid_libraries']==sum(a['anchor_bound_valid'] and a['speed_bound_valid'] for a in rr)
  for m,metrics in val['metrics'].items():
   for k,v in metrics.items():assert abs(v-statistics.mean(a['scores'][m][k] for a in rr))<1e-10
for split,groups in s['summary'].items():
 for density,arms in groups.items():
  rr=[a for a in s['rows'] if a['split']==split and (density=='all' or a['density']==density)]
  for m,v in arms.items():
   c={k:0 for k in ('tp','fp','tn','fn','unknown')}
   for a in rr:
    x=a['pred'][m];y=a['truth'];assert y==(a['truth_diameter']<=.3);c['unknown' if x is None else 'tp' if x and y else 'fp' if x else 'fn' if y else 'tn']+=1
    if m=='bounded':
     d=max(math.dist(x,y) for x,y in itertools.combinations(a['obs'],2));dt=max(y-x for x,y in zip(a['t'],a['t'][1:]));assert x==(False if d-.08>.3 else True if d+.08+1.5*dt<=.3 else None)
   assert c==v
for m,opts in s['tuning'].items():assert max(opts,key=lambda v:v['f1'])==s['params'][m]
raw={}
for split in ('test','stress'):
 rr=[a for a in h['rows'] if a['split']==split];raw[split]={}
 for reg in ('all','bias','quick','missing','boundary'):
  rows=[a for a in rr if reg=='all' or a['regime']==reg];y=[t for a in rows for t in a['truth']];p=[v for a in rows for v in a['answers']['original_point']];raw[split][reg]={'accepted':sum(v!=.5 for v in p),'wrong':sum(v!=.5 and v!=t for v,t in zip(p,y))}
out={'status':'PASS','libraries':[len(d['rows']) for d in (h,r,s)],'swift_observations':156*60,'state_decisions':156*60*4,'route_points':sum(len(a['hidden']) for a in r['rows']),'route_method_decisions':3*sum(len(a['hidden']) for a in r['rows']),'stop_method_decisions':576*4,'hmm_exhaustive_short_prefixes':len(h['rows'][::13]),'original_raw_accepted':raw,'source_hashes':{p:hashlib.sha256((root/p/'results.json').read_bytes()).hexdigest() for p in ('BX280','BX285','BX290')},'scope':'Recalculated stored outputs and HMM enumeration; not independent external data or original full detector.'};Path(sys.argv[2]).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
