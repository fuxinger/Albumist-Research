import json,sys,hashlib
from collections import Counter
from pathlib import Path
import numpy as np
SCENARIOS=('clean','copied_error','shared_error','missing','single')
ARMS=('flat','camera','dedup','strict')
CITIES='Berlin Paris Roma Madrid Wien Praha Bern Oslo Porto Lyon Pisa Graz Bonn Riga Nice Bari Lund Gent Linz Metz'.split()
def plurality(v):
 c=Counter(v).most_common();return c[0][0] if c and (len(c)==1 or c[0][1]>c[1][1]) else None
def predict(obs,arm):
 if arm=='flat':return plurality([o['value'] for o in obs])
 cam=[o for o in obs if o['kind']=='capture']
 if arm=='camera':return plurality([o['value'] for o in cam])
 groups={o['source'] for o in cam};v=[]
 for g in sorted(groups):
  vals={o['value'] for o in cam if o['source']==g}
  if len(vals)!=1:
   if arm=='strict':return None
  else:v.append(next(iter(vals)))
 if arm=='dedup':return plurality(v)
 return v[0] if len(v)>=2 and len(set(v))==1 else None

def run(path,out):
 d=json.loads(Path(path).read_text());rows=[]
 for i,r in enumerate(d['rows']):
  doc=next(o for o in r['observations'] if o['psm']==11)['pred']['geometry'];rng=np.random.default_rng(261000+i);actual,wrong=rng.choice(CITIES,2,replace=False).tolist()
  for scene in SCENARIOS:
   obs=[dict(kind='document',source='ocr',role=k,value=v) for k,v in doc.items() if v is not None]
   def add(source,value,n=1):obs.extend(dict(kind='capture',source=source,role='location',value=value) for _ in range(n))
   if scene=='clean':add('gps',actual);add('neighbor',actual)
   elif scene=='copied_error':add('gps',wrong,3);add('neighbor',actual)
   elif scene=='shared_error':add('gps',wrong);add('neighbor',wrong)
   elif scene=='single':add('gps',actual)
   pred={m:predict(obs,m) for m in ARMS};rows.append(dict(doc_sha256=r['sha256'],scene=scene,truth=actual,obs=obs,pred=pred))
 summary={scene:{m:dict(Counter('abstain' if r['pred'][m] is None else 'correct' if r['pred'][m]==r['truth'] else 'wrong' for r in rows if scene=='all' or r['scene']==scene)) for m in ARMS} for scene in ('all',*SCENARIOS)}
 data={'input_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),'rows':rows,'summary':summary,'witness':{'same_observation':[{'kind':'capture','source':'gps','value':'Berlin'},{'kind':'capture','source':'neighbor','value':'Berlin'}],'possible_truths':['Berlin','Paris']}}
 Path(out).write_text(json.dumps(data,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':run(*sys.argv[1:3])
