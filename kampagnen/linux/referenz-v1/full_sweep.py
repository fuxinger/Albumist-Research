"""Restartable synthetic A137 full-fixture sweep; no App or external execution."""
import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from verify_full_sample import verify


def one(seed):
    try:
        return {'status': 'PASS', **verify(seed)}
    except Exception as exc:
        return {'seed': seed, 'status': 'FAIL', 'error_type': type(exc).__name__, 'detail': str(exc)[:500]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--first',type=int,required=True);p.add_argument('--last',type=int,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--workers',type=int,default=4)
    a=p.parse_args()
    if not any(lo<=a.first<=a.last<=hi for lo,hi in ((2001,32000),(100001,200000))):
        raise ValueError('outside approved synthetic seed ranges')
    if a.out.exists():raise FileExistsError(a.out)
    here=Path(__file__).resolve().parent
    pins={name:hashlib.sha256((here/name).read_bytes()).hexdigest() for name in ('full_sweep.py','verify_full_sample.py','scan.py','reference.py','campaign_generator.py','contract_policy.py')}
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=list(pool.map(one,range(a.first,a.last+1),chunksize=8))
    if [r['seed'] for r in rows]!=list(range(a.first,a.last+1)):raise AssertionError('seed coverage')
    good=[r for r in rows if r['status']=='PASS'];bad=[r for r in rows if r['status']!='PASS']
    summary=dict(first=a.first,last=a.last,checked=len(rows),passed=len(good),failed=len(bad),assets=sum(r['assets'] for r in good),episodes=sum(r['trips'] for r in good),pins=pins,rows=rows,scope='full synthetic reference(raw) plus plan projection comparison; no App observation')
    raw=(json.dumps(summary,sort_keys=True,separators=(',',':'))+'\n').encode()
    with a.out.open('xb') as f:f.write(raw)
    print({k:v for k,v in summary.items() if k not in ('rows','pins')},'sha256',hashlib.sha256(raw).hexdigest(),flush=True)
    if bad:print('first failures',bad[:10],flush=True);raise SystemExit(1)

if __name__=='__main__':main()
