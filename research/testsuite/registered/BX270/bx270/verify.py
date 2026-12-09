import json,sys,hashlib
from pathlib import Path
from collections import Counter
from itertools import chain
root=Path(sys.argv[1]);paths=[root/'bx260'/x for x in ('results.json','stress.json','iteration2.json')]+[root/'bx265/fusion.json',root/'bx270/graph.json'];a,b,c,f,g=[json.loads(p.read_text()) for p in paths]
assert [len(d['rows']) for d in (a,b,c,f,g)]==[60,40,50,300,450]
assert len({r['sha256'] for d in (a,b,c) for r in d['rows']})==150
n=0;calls=0
for d in (a,b,c):
    counts={}
    for row in d['rows']:
        for obs in row.get('observations',[row]):
            calls+=1
            for m,pred in obs['pred'].items():
                key=f"{obs['psm']}/{m}" if d is a else m
                for role,v in pred.items():
                    t=row['truth'][role]
                    if t is None: k='unknown_correct' if v is None else 'false_assertion'
                    elif v is None:k='abstain'
                    else:k='correct' if v==t else 'wrong'
                    assert k==obs['decisions'][m][role];n+=1
                    for group in ('all',row['layout'] if d is a else row['case']):counts.setdefault(key,{}).setdefault(group,Counter())[k]+=1
    assert counts==d['summary']
assert (calls,n)==(210,1880)
for d,s in ((f,a),(g,c)):
    source=paths[0] if d is f else paths[2]
    key='input_sha256' if d is f else 'source_sha256'
    assert d[key]==hashlib.sha256(source.read_bytes()).hexdigest()
    assert len({(r['doc_sha256'],r['scene']) for r in d['rows']})==len(d['rows'])
    assert {r['doc_sha256'] for r in d['rows']}=={r['sha256'] for r in s['rows']}
    calc={}
    for r in d['rows']:
        for m,v in r['pred'].items():
            k='abstain' if v is None else 'correct' if v==r['truth'] else 'wrong'
            for grp in ('all',r['scene']):calc.setdefault(grp,{}).setdefault(m,Counter())[k]+=1
        if d is g:
            cam=[o for o in r['obs'] if o['kind']=='capture' and o['asset']=='target' and o['revision']==2]
            val={o['value'] for o in cam};roots={o['root'] for o in cam}
            if r['pred']['lineage'] is not None:assert '' not in roots and len(roots)>=2 and val=={r['pred']['lineage']}
            else:assert not ('' not in roots and len(roots)>=2 and len(val)==1)
    assert calc==d['summary']
assert len(g['checks'])==450 and all(x['permuted']==x['duplicated']==x['original'] for x in g['checks'])
assert len([x for x in g['checks'] if x['conflict_checked']])==50 and all(x['conflict'] is None for x in g['checks'] if x['conflict_checked'])
out={'status':'PASS','ocr_documents':150,'ocr_calls':calls,'ocr_role_decisions':n,'fusion_scenarios':750,'fusion_decisions':300*4+450*3,'permutation_and_duplicate_checks':900,'conflicting_identity_checks':50,'inputs':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'scope':'Stored results independently counted and consistency checked; no independent OCR rerun, no external holdout.'}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
