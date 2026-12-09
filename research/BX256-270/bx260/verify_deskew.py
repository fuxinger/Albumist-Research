import json,sys,hashlib,statistics
from pathlib import Path
from collections import Counter
p=Path(sys.argv[1]);d=json.loads(p.read_text());rows=d['rows'];assert len(rows)==50 and len({r['sha256'] for r in rows})==50
assert len({(r['lang'],r['angle'],r['style']) for r in rows})==50
for arm,groups in d['summary'].items():
    for angle,expected in groups.items():
        c=Counter()
        for r in rows:
            if angle!='all' and r['angle']!=int(angle):continue
            for role,v in r['pred'][arm].items():
                t=r['truth'][role];assert t is not None
                k='abstain' if v is None else 'correct' if v==t else 'wrong'
                assert k==r['decisions'][arm][role];c[k]+=1
        assert c==expected
assert statistics.mean(abs(r['angle']+r['correction']) for r in rows)==d['angle_mae']
assert max(abs(r['angle']+r['correction']) for r in rows)==d['max_angle_error']
assert abs(statistics.mean(r['seconds'] for r in rows)-d['mean_deskew_seconds'])<1e-10
for name in ('results.json','stress.json','iteration2.json'):
    old=json.loads(p.with_name(name).read_text());assert not {r['sha256'] for r in old['rows']}&{r['sha256'] for r in rows}
out={'status':'PASS','documents':50,'ocr_calls':100,'method_decisions':400,'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scope':'Stored results independently recalculated; not new OCR execution.'}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
