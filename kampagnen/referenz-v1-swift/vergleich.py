"""Compare every exported case with ChatGPT's reference; summary by finding class (local helper, not committed)."""
import collections, hashlib, json, subprocess, sys
from pathlib import Path
out = Path(sys.argv[1]); ref = Path(sys.argv[2])
status = collections.Counter(); classes = collections.Counter(); per = collections.defaultdict(list); checks = 0; bad_hash = 0
for lib in sorted(out.glob('*.library.json')):
    n = lib.name[:-len('.library.json')]
    res = out / f'{n}.result.json'
    if hashlib.sha256(lib.read_bytes()).hexdigest() != json.loads(res.read_bytes())['fixture_sha256']:
        bad_hash += 1
    p = subprocess.run([sys.executable, '-I', str(ref / 'reference.py'), str(lib), '--observed', str(res)], capture_output=True, text=True)
    d = json.loads(p.stdout); (out / f'{n}.diff.json').write_text(p.stdout)
    status[d['status']] += 1; checks += d['checks']
    for f in d['findings']:
        k = f['rule'] + ': ' + f['detail'].split(' s-')[0].split(': s-')[0]
        classes[k] += 1; per[k].append(n)
print('cases', sum(status.values()), 'hash mismatches', bad_hash, 'checks', checks)
print('status', dict(status))
for k, v in classes.most_common():
    print(f'{v:5d}  {k}  e.g. {sorted(set(per[k]))[:6]} ({len(set(per[k]))} cases)')
