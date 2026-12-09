import json,math,statistics,sys,hashlib
from pathlib import Path
p1,p2=map(Path,sys.argv[1:3]);a,b=[json.loads(p.read_text()) for p in (p1,p2)];assert len(a['rows'])==672 and len(b['rows'])==720
assert not {r['seed'] for r in a['rows']}&{r['seed'] for r in b['rows']}
for d in (a,b):
 keys=set()
 for r in d['rows']:
  key=(r['seed'],r['arm'],r.get('budget'));assert key not in keys;keys.add(key);g=r['relevance'];truth=sorted(range(len(g)),key=lambda i:-g[i])[:10];assert truth==r['truth'];chosen=r['chosen'];assert len(set(chosen))==10 and all(0<=i<len(g) for i in chosen)
  def dcg(order):return sum(g[i]/math.log2(j+2) for j,i in enumerate(order))
  assert abs(dcg(chosen)/dcg(truth)-r['ndcg'])<1e-12;assert len(set(chosen)&set(truth))/10==r['top10_recall'];assert abs(statistics.mean(g[i] for i in chosen)-r['utility'])<1e-12
 for regime,items in d['summary'].items():
  groups=[(None,items)] if d is a else [(int(k),v) for k,v in items.items()]
  for budget,arms in groups:
   for arm,metrics in arms.items():
    rr=[r for r in d['rows'] if r['regime']==regime and r['arm']==arm and r.get('budget')==budget]
    for metric,val in metrics.items():assert abs(statistics.mean(r[metric] for r in rr)-val)<1e-12
for arm,rs in a['tuning'].items():assert max(rs,key=lambda x:x['ndcg'])==a['params'][arm]
out={'status':'PASS','rows':[len(a['rows']),len(b['rows'])],'input_sha256':[hashlib.sha256(p.read_bytes()).hexdigest() for p in (p1,p2)],'note':'Recomputed stored scores, not new human feedback or model execution.'};Path(sys.argv[3]).write_text(json.dumps(out,indent=2));print(out)
