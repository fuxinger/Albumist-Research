import json,math,statistics
from pathlib import Path
p=Path('.');raw=json.loads((p/'raw.json').read_text()); summary=json.loads((p/'summary.json').read_text()); inputs=json.loads((p/'swift_inputs.json').read_text()); outs=json.loads((p/'swift_outputs.json').read_text()); assert len(inputs)==len(outs)==2*len(raw)+2
# independently implement original selected function bodies, no imports from run.py
# Swift comparable order and integer-floor index selection

def ord_(p):return (p['time'] is None,0 if p['time'] is None else p['time'],p['id'])
def spread(a,c,k):
 if not (k>0 and len(a)>k):return a
 groups=[]
 for i,x in enumerate(a):
  if groups and a[groups[-1][-1]]['time'] is not None and x['time'] is not None and x['time']-a[groups[-1][-1]]['time']<60:groups[-1].append(i)
  else:groups.append([i])
 cand=[g[len(g)//2] for g in groups] if len(groups)>=k else list(range(len(a)))
 ix=[cand[0]] if k==1 else [cand[j*(len(cand)-1)//(k-1)] for j in range(k)]
 co=next((i for i,x in enumerate(a) if x['id']==c),None)
 if co is not None and co not in ix:
  j=min(range(len(ix)),key=lambda j:abs(ix[j]-co));ix[j]=co;ix.sort()
 return [a[i] for i in ix]
def original(x):
 a=sorted([v for v in x['photos'] if v['rank']!=3],key=ord_);k=x['count'];c=x['cover']
 if not (k>0 and len(a)>k):return [v['id'] for v in a]
 result=[]
 for r in range(3):
  v=[x for x in a if x['rank']==r];left=k-len(result)
  if len(v)>=left:return [x['id'] for x in sorted(result+spread(v,c,left),key=ord_)]
  result+=v
 return [x['id'] for x in sorted(result,key=ord_)]
for x,y in zip(inputs,outs):assert original(x)==y,(x,y,original(x))
checks=0;agg={}
for n,c in enumerate(raw):
 assert c['pred']['original']==outs[n*2]==outs[n*2+1]
 d={x['id']:x for x in c['photos']};assert len(d)==len(c['photos'])
 eligible={x['episode'] for x in d.values() if x['rank']!=3 and not x['sensitive']}
 count=min(c['count'],sum(x['rank']<3 for x in d.values()));req_ranks=sorted(x['rank'] for x in d.values() if x['rank']<3)[:count]
 cover=c['cover'];required=cover in d and d[cover]['rank']<3 and bool(req_ranks) and d[cover]['rank']<=max(req_ranks)
 for m,ids in c['pred'].items():
  assert len(ids)==count==len(set(ids));v=[d[i] for i in ids];assert v==sorted(v,key=ord_);assert sorted(x['rank'] for x in v)==req_ranks;assert not required or cover in ids
  safe=[x for x in v if not x['sensitive']];ev={x['episode'] for x in safe}
  values={'coverage':len(ev&eligible)/max(1,len(eligible)),'repeated_safe':len(safe)-len(ev),'quality':statistics.mean(x['quality'] for x in safe) if safe else 0,'known_sensitive':sum(x['rank']==3 for x in v),'latent_sensitive':sum(x['sensitive'] for x in v),'cover_required':int(required),'cover_lost':int(required and cover not in ids),'n':len(v)}
  assert all(abs(values[k]-c['metrics'][m][k])<1e-12 for k in values)
  for r in ['all',c['regime']]:agg.setdefault((c['split'],r,m),[]).append(values)
  checks+=1
for (s,r,m),rows in agg.items():
 for k in rows[0]:
  v=statistics.mean(x[k] for x in rows) if k in ['coverage','repeated_safe','quality'] else sum(x[k] for x in rows)
  assert abs(v-summary['summary'][s][r][m][k])<1e-12
assert outs[-2:]==[['a','c'],['a','c']]
print(json.dumps({'original_output_lists_replayed':len(outs),'original_asset_outputs_replayed':sum(map(len,outs)),'scored_selection_lists_recounted':checks,'rank_cover_count_chronology_contract_lists':checks,'metrics_recounted':checks*8,'boundary_nonpositive_count':outs[-2:]},indent=2))
