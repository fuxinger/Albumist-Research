import json,sys,hashlib
from pathlib import Path
from collections import Counter
p,q=map(Path,sys.argv[1:3]);a,b=[json.loads(x.read_text()) for x in (p,q)]
assert len(a['rows'])==60 and len(b['rows'])==40
assert len({r['sha256'] for r in a['rows']+b['rows']})==100
for d in (a,b):
 counts={}
 for r in d['rows']:
  for o in r.get('observations',[r]):
   for m,pred in o['pred'].items():
    key=f"{o['psm']}/{m}" if d is a else m
    for role,v in pred.items():
     t=r['truth'][role]
     expected=('unknown_correct' if v is None else 'false_assertion') if t is None else ('abstain' if v is None else 'correct' if v==t else 'wrong')
     assert o['decisions'][m][role]==expected
     for g in ('all',r['layout'] if d is a else r['case']):counts.setdefault(key,{}).setdefault(g,Counter())[expected]+=1
 assert counts==d['summary']
out={'status':'PASS','documents':100,'ocr_calls':160,'method_decisions':1280,'inputs':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in (p,q)}}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2));print(out)
