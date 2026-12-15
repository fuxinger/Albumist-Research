import tempfile, sqlite3, time, resource, json, os
from pathlib import Path
from test_stream import make, row, KEY
from stream import scan
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'synthetic.sqlite';s=Path(tmp)/'spool.sqlite'
    # ~1.07 GB, artificial long irrelevant text; every 4th row has small text.
    # This profile tests overflow-heavy input, not YFCC throughput.
    n=65536
    make(p,(row(i,uid=f'u{i%1000}',desc='x'*22000 if i%4 else '') for i in range(1,n+1)))
    nbytes=p.stat().st_size
    before=time.perf_counter()
    with p.open('rb',buffering=1024*1024) as f: r=scan(f,s,KEY,0,expected_bytes=nbytes)
    t=time.perf_counter()-before
    print(json.dumps(dict(profile='synthetic overflow heavy',size_bytes=nbytes,seconds=t,mb_s=nbytes/t/1e6,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,spool_bytes=s.stat().st_size,stats=r,projection_seconds_65_64GB=t*65644027904/nbytes),indent=2))
