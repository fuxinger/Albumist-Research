import json,itertools,statistics,sys,hashlib
from pathlib import Path
def independent(d):
    seen=set()
    for row in d['rows']:
        key=(row['split'],row['seed'],row['arm']);assert key not in seen;seen.add(key)
        a,b=row['truth'],row['pred'];pairs=list(itertools.combinations(range(len(a)),2))
        true={ij for ij in pairs if a[ij[0]]==a[ij[1]]}
        pred={ij for ij in pairs if b[ij[0]]==b[ij[1]]}
        tp,fp,fn=len(true&pred),len(pred-true),len(true-pred)
        assert (tp,fp,fn)==(row['tp'],row['fp'],row['fn'])
        assert abs(row['f1']-2*tp/(2*tp+fp+fn))<1e-12
        assert abs(row['precision']-(tp/(tp+fp) if tp+fp else 0))<1e-12
        assert abs(row['recall']-tp/(tp+fn))<1e-12
        assert row['splits']==sum(len({b[i] for i in range(len(a)) if a[i]==k})>1 for k in set(a))
        assert row['merges']==sum(len({a[i] for i in range(len(a)) if b[i]==k})>1 for k in set(b))
    for split,arms in d['summary'].items():
        for arm,metrics in arms.items():
            rs=[r for r in d['rows'] if r['split']==split and r['arm']==arm]
            for metric,val in metrics.items():assert abs(statistics.mean(r[metric] for r in rs)-val)<1e-12
    for arm,opts in d['tuning'].items():
        assert max(opts,key=lambda c:(c['f1'],c['precision']))==d['params'][arm]
    return {"rows":len(seen),"pair_decisions":sum(len(r['truth'])*(len(r['truth'])-1)//2 for r in d['rows'])}
p1,p2=map(Path,sys.argv[1:3]);ds=[json.loads(p.read_text()) for p in (p1,p2)]
assert not {r['seed'] for r in ds[0]['rows']}&{r['seed'] for r in ds[1]['rows']}
out={"status":"PASS","inputs":[{"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),**independent(d)} for p,d in zip((p1,p2),ds)]}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
