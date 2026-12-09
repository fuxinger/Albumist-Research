import json,sys,hashlib,statistics,math
from pathlib import Path
p,q=map(Path,sys.argv[1:3]);d=json.loads(p.read_text());v=json.loads(q.read_text());assert len(d['rows'])==len(v['rows'])==24
assert len({(r['seed'],r['regime']) for r in d['rows']})==24
assert len({(r['texture'],r['speed'],r['regime']) for r in v['rows']})==24
for r in d['rows']:
 frames=r['source_frames'];ts=r['pts'];assert len(frames)==len(ts) and all(t==i/25 for t,i in zip(ts,frames))
 truth=[max(i for i in frames if i<=25*t) for t in d['targets']];assert r['selected']['display']==truth
 for m,a in r['selected'].items():
  assert len(a)==6 and set(a)<=set(frames)
  z=r['metrics'][m];assert z['exact']==sum(i==j for i,j in zip(a,truth)) and abs(z['mae']-statistics.mean(abs(i-j)/25 for i,j in zip(a,truth)))<1e-12
  assert z['event_at_2']==(50<=a[2]<75) and z['event_any']==any(50<=i<75 for i in a)
for group,arms in d['summary'].items():
 rr=[r for r in d['rows'] if group=='all' or r['regime']==group]
 for m,vals in arms.items():
  for k,x in vals.items():
   actual=(statistics.mean if k=='mae' else sum)(r['metrics'][m][k] for r in rr);assert math.isclose(actual,x,abs_tol=1e-10)
for r in v['rows']:
 for j,a in enumerate(r['pairs']):
  assert a['dt']>0 and math.isclose(a['dt'],a['t1']-a['t0'])
  if j:assert a['t0']==r['pairs'][j-1]['t1']
  for m,dx in a['dx'].items():
   for u,f in [('nominal',25),('average',r['average_rate']),('pts',1/a['dt'])]:assert math.isclose(a['estimates'][m][u],dx*f,abs_tol=1e-10)
  assert a['accepted']==(a['response']>=.3 and a['dt']<=.20000001)
for groups,key in [(v['summary'],'texture'),(v['by_regime'],'regime')]:
 for group,arms in groups.items():
  rr=[r for r in v['rows'] if group=='all' or r[key]==group]
  for m,units in arms.items():
   for u,vals in units.items():
    errors=[[abs(p['estimates'][m][u]-r['speed']) for p in r['pairs']] for r in rr]
    assert math.isclose(vals['mae'],statistics.mean(statistics.mean(x) for x in errors),abs_tol=1e-10)
    assert math.isclose(vals['within5'],statistics.mean(statistics.mean(e<=5 for e in x) for x in errors),abs_tol=1e-10)
for name,g in v['gate'].items():
 pairs=[(r,p) for r in v['rows'] if r['texture']==name for p in r['pairs']];a=[abs(p['estimates']['phase']['pts']-r['speed']) for r,p in pairs if p['accepted']];assert g['total']==len(pairs) and g['accepted']==len(a)
 if a:assert math.isclose(g['mae'],statistics.mean(a),abs_tol=1e-10) and math.isclose(g['within5'],statistics.mean(e<=5 for e in a),abs_tol=1e-10)
 else:assert g['mae'] is None and g['within5'] is None
out={'status':'PASS','timestamp_rows':len(d['rows']),'timestamp_method_decisions':24*6*4,'motion_rows':len(v['rows']),'motion_pairs':sum(len(r['pairs']) for r in v['rows']),'motion_method_decisions':sum(len(r['pairs'])*6 for r in v['rows']),'decoded_frames':sum(len(r['pts']) for r in d['rows'])+sum(len(r['pairs'])+1 for r in v['rows']),'inputs':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in (p,q)},'scope':'independent arithmetic and consistency check of stored outputs, not independent decode or external holdout'}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
