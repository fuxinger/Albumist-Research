import json,pathlib,collections,math
p=pathlib.Path(__file__).parent;r=json.loads((p/'raw.json').read_text());s=json.loads((p/'summary.json').read_text());n=0;twins=0
for split,d in s['splits'].items():
 x=[o for o in r if o['split']==split];groups=collections.defaultdict(list)
 for o in x:
  groups[o['seed']].append(o);a,b,v,i,rev=o['x']; support={a,b}; base=len(support)==1 and -1 not in support
  assert o['pred']['hybrid']==(a if base and i and rev else None)
  assert o['pred']['no_ind']==(a if base and rev else None)
  assert o['pred']['no_rev']==(a if base and i else None)
  for m,t in s['thresholds'].items():
   q=o['p'][m];assert o['pred'][m]==(int(q>=.5) if t is not None and max(q,1-q)>=t else None)
 for g in groups.values():
  if len(g)==2:
   a,b=g;assert a['x']==b['x'] and a['truth']!=b['truth'] and a['pred']==b['pred'] and a['p']==b['p'];twins+=1
   for m in a['pred']:
    if a['pred'][m] is not None:assert sum(o['pred'][m]!=o['truth'] for o in g)==1
 for m in x[0]['pred']:
  accepted=[o for o in x if o['pred'][m] is not None];assert (len(x),len(accepted),sum(o['pred'][m]!=o['truth'] for o in accepted))==(d[m]['n'],d[m]['accepted'],d[m]['wrong']);n+=len(x)
 for m,v in d['brier'].items():assert math.isclose(v,math.fsum((o['p'][m]-o['truth'])**2 for o in x)/len(x),abs_tol=1e-14)
 assert sum(len(g)==2 for g in groups.values())==d['twin_pairs']
print(n,'stored decisions recounted and gate/threshold outputs reconstructed;',twins,'opposite-truth twin pairs verified; not independent model retraining')
