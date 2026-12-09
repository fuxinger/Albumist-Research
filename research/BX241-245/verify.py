import json,sys,hashlib,math
from pathlib import Path
from collections import Counter

def sign(pair):
    a,b=pair
    return 0 if math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9) else (1 if a>b else -1)

def check(p,stress):
    d=json.loads(p.read_text()); rows=d['rows']; seen=set()
    for r in rows:
        key=tuple(r[k] for k in ('source','kind','severity','size','role')+ (('shift',) if stress else ()))
        assert key not in seen; seen.add(key)
        truth=0 if abs(r['reference'][0]-r['reference'][1])<.005 else sign(r['reference']); assert truth==r['truth']
        if stress:
            signs=[[sign(pair) for pair in f] for f in r['scores']]; flat=sum(signs,[])
            got={'gradient':signs[1][0],'noise_ratio':signs[1][1],'consensus':flat[0] if len(set(flat))==1 else 0}
        else: got={k:sign(v) for k,v in r['scores'].items()}
        assert got==r['decisions']
    def stats(rs):
        out={}
        for method in rs[0]['decisions']:
            counts=Counter('unresolved_reference' if r['truth']==0 else ('abstain' if stress else 'tie') if r['decisions'][method]==0 else 'correct' if r['decisions'][method]==r['truth'] else 'wrong' for r in rs)
            out[method]={k:counts[k] for k in ('correct','wrong','abstain' if stress else 'tie','unresolved_reference')}
        return out
    assert stats(rows)==d['summary']['all']
    for group,sub in d['summary'].items():
        if group=='all':continue
        for key,val in sub.items():assert stats([r for r in rows if str(r[group[3:]])==key])==val
    if not stress:
        groups={}
        for r in rows:groups.setdefault(tuple(r[k] for k in ('source','kind','severity','size')),[]).append(r['truth'])
        assert all(len(v)==2 for v in groups.values());assert sum(a*b==-1 for a,b in groups.values())==d['opposite_role_oracle_pairs']
    return {'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':len(seen),'decision_values':sum(len(r['decisions']) for r in rows),'sources':len(d['manifest'])},d
p1,p2=map(Path,sys.argv[1:3]);a,da=check(p1,False);b,db=check(p2,True)
assert not {x['sha256'] for x in da['manifest']}&{x['sha256'] for x in db['manifest']}
out={'status':'PASS','first':a,'second':b,'qualification':'recompute decisions and metrics from archived raw scores; not independent pixel execution or real-world validation'}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
