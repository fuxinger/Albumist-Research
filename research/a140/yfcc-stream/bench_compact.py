"""Synthetic benchmarks; timings are not real-source throughput."""
import argparse
import tempfile
import time
import resource
import json
from pathlib import Path
from test_compact import make, row, KEY
from compact import scan_compact

p=argparse.ArgumentParser();p.add_argument('profile',choices=['overflow','dense']);a=p.parse_args()
with tempfile.TemporaryDirectory() as tmp:
    source=Path(tmp)/'synthetic.sqlite';spool=Path(tmp)/'spool'
    n=65536 if a.profile=='overflow' else 262144
    make(source,(row(i,uid=f'u{i%1000}',desc=('x'*22000 if i%4 else '') if a.profile=='overflow' else 'x'*320) for i in range(1,n+1)))
    nbytes=source.stat().st_size
    before=time.perf_counter()
    with source.open('rb',buffering=1024*1024) as f:stats=scan_compact(f,spool,KEY,0,expected_bytes=nbytes)
    t=time.perf_counter()-before
    print(json.dumps(dict(profile=a.profile,size_bytes=nbytes,seconds=t,mb_s=nbytes/t/1e6,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,retained_bytes=sum(p.stat().st_size for p in spool.iterdir()),stats=stats),indent=2))
