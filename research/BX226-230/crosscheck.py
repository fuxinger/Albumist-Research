import json,itertools,sys,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
p=Path(sys.argv[1]);r=json.loads(p.read_text()); methods=list(r['test']); folds=r['rows']; assert len(folds)==3
sets=[set(x['query'] for x in f) for f in folds];assert all(not (a&b) for a,b in itertools.combinations(sets,2));assert len({x['sha256'] for x in r['manifest']})==23
assert all(len(f)==56 for f in folds);assert sum(len(q['pairs']) for f in folds for q in f)==840
out={};decisions=[]
for fi,fold in enumerate(folds):
 stats={m:Counter() for m in methods}
 for q in fold:
  row={'fold':fi,'query':q['query'],'transform':q['transform'],'truth':q['truth'],'decisions':{}}
  for m in methods:
   sorted_p=sorted(q['pairs'],key=lambda p:(-p['scores'][m],p['id']));best=sorted_p[0];good=best['id']==q['truth'];accept=best['scores'][m]>r['threshold_strictly_greater'][m]; state='correct' if good and accept else 'wrong' if accept else 'abstain';stats[m][state]+=1;stats[m]['top1']+=good;stats[m]['top3']+=q['truth'] in [p['id'] for p in sorted_p[:3]]
   row['decisions'][m]={'state':state,'best':best['id'],'score':best['scores'][m]}
  decisions.append(row)
 if fi in (1,2):
  key='calibration' if fi==1 else 'test'
  for m,s in stats.items():
   for a,b in [('correct','accepted_correct'),('wrong','accepted_wrong'),('abstain','abstain'),('top1','top1'),('top3','top3')]:assert s[a]==r[key][m][b],(key,m,a)
  out[key]={m:dict(s) for m,s in stats.items()}
# Exact family bootstrap, descriptive only; five positive test source families, 8 variants per source.
byfamily={}
for q in decisions:
 if q['fold']==2 and q['truth'] is not None:
  byfamily.setdefault(q['truth'],0);byfamily[q['truth']]+=int(q['decisions']['fusion']['state']=='correct')-int(q['decisions']['sift']['state']=='correct')
d=np.array(list(byfamily.values()))/8
samples=np.array([d[list(x)].mean() for x in itertools.product(range(len(d)),repeat=len(d))]);assert len(samples)==3125
out['fusion_minus_sift']={'family_differences':byfamily,'mean_pp':float(100*d.mean()),'descriptive_bootstrap_percentiles_pp':[float(v*100) for v in np.quantile(samples,[.025,.975])],'resamples':len(samples),'caution':'five source families, not independent real travel libraries or a confirmatory interval'}
out['stereo']=r['stereo_distinct_captures'];out['input_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();out['checks']='PASS: split names and image byte hashes, counts, independent reranking/metric recomputation';out['test_decisions']= [q for q in decisions if q['fold']==2];Path(sys.argv[2]).write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='test_decisions'},indent=2))
