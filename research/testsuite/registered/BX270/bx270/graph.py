import json,sys,hashlib,random,itertools
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bx265'))
from fusion import predict as old
SCENES=('clean','copied','shared_error','stale','other_asset','contradictory','unknown_root','single','missing')
ARMS=('source','target','lineage')
CITIES='Berlin Paris Roma Madrid Wien Praha Bern Oslo Porto Lyon Pisa Graz Bonn Riga Nice Bari Lund Gent Linz Metz'.split()
def solve(obs,arm):
    if arm=='source':return old(obs,'strict')
    cam=[o for o in obs if o['kind']=='capture' and o['asset']=='target' and o['revision']==2]
    if arm=='target':return old(cam,'strict')
    if not cam or any(not o['root'] for o in cam):return None
    ids={}
    for o in cam:
        sig=(o['source'],o['root'],o['value'])
        if o['id'] in ids and ids[o['id']]!=sig:return None
        ids[o['id']]=sig
    roots={o['root'] for o in cam};values={o['value'] for o in cam}
    return next(iter(values)) if len(roots)>=2 and len(values)==1 else None

def run(src,dest):
    rows=[];checks=[];data=json.loads(Path(src).read_text())
    for i,row in enumerate(data['rows']):
        rng=random.Random(266000+i);actual,bad=rng.sample(CITIES,2)
        for scene in SCENES:
            obs=[dict(kind='document',source='ocr',role=k,value=v) for k,v in row['pred']['occurrence'].items() if v is not None]
            def add(source,root,value,asset='target',revision=2):
                obs.append(dict(kind='capture',source=source,root=root,value=value,asset=asset,revision=revision,id=f'{source}-{len(obs)}'))
            if scene=='clean':add('gps','r1',actual);add('landmark','r2',actual)
            elif scene=='copied':add('gps','r1',bad);add('cached','r1',bad)
            elif scene=='shared_error':add('gps','r1',bad);add('landmark','r2',bad)
            elif scene=='stale':add('gps','r1',bad,revision=1);add('landmark','r2',bad,revision=1)
            elif scene=='other_asset':add('gps','r1',bad,asset='other');add('landmark','r2',bad,asset='other')
            elif scene=='contradictory':add('gps','r1',actual);add('gps','r1',bad);add('landmark','r2',actual)
            elif scene=='unknown_root':add('gps','',actual);add('landmark','r2',actual)
            elif scene=='single':add('gps','r1',actual)
            pred={m:solve(obs,m) for m in ARMS};rows.append(dict(doc_sha256=row['sha256'],scene=scene,truth=actual,obs=obs,pred=pred))
            shuffled=obs[:];rng.shuffle(shuffled);cam=[o for o in obs if o['kind']=='capture'];dup=obs+cam[:1]
            conflict=None
            if cam and scene=='clean':
                altered=dict(cam[0],value=bad);conflict=solve(obs+[altered],'lineage');assert conflict is None
            checks.append(dict(doc=row['sha256'],scene=scene,permuted=solve(shuffled,'lineage'),duplicated=solve(dup,'lineage'),original=pred['lineage'],conflict_checked=scene=='clean',conflict=conflict))
    summary={s:{m:dict(Counter('abstain' if r['pred'][m] is None else 'correct' if r['pred'][m]==r['truth'] else 'wrong' for r in rows if s=='all' or r['scene']==s)) for m in ARMS} for s in ('all',*SCENES)}
    assert all(c['permuted']==c['duplicated']==c['original'] for c in checks)
    out=dict(source_sha256=hashlib.sha256(Path(src).read_bytes()).hexdigest(),rows=rows,checks=checks,summary=summary)
    Path(dest).write_text(json.dumps(out,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':run(*sys.argv[1:3])
