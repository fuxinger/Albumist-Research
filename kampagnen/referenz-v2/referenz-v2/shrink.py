"""A148/3: deterministic deletion-only reducer of synthetic a137-library/1.
Checker argv + fixture path: 0 = same pinned finding, 1 = absent, else abort.
The checker must recompute reference and App observations, never reuse truth as App input.
"""
import argparse
import copy
import hashlib
import json
import subprocess
import tempfile
from datetime import datetime, timedelta
from pathlib import Path


def encode(d):
    return (json.dumps(d, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(',', ':')) + '\n').encode('utf-8')


def project(d, removed):
    out = copy.deepcopy(d)
    out['assets'] = [a for a in out['assets'] if a['id'] not in removed]
    def keep(ids):
        return [i for i in ids if i not in removed]
    for album in out['albums']:
        album['members'] = keep(album['members'])
    truth = out['truth']
    for k in ('home_assets', 'confirmed_home_assets'):
        truth[k] = keep(truth[k])
    for episode in truth['episodes']:
        episode['members'] = keep(episode['members'])
    truth['episodes'] = [e for e in truth['episodes'] if e['members']]
    return out


def groups(d, mode):
    if mode == 'trips':
        return [set(e['members']) for e in d['truth']['episodes']]
    if mode == 'assets':
        return [{a['id']} for a in d['assets']]
    days = {}
    for a in d['assets']:
        t, offset = a['captured_at'], a['offset_minutes']
        day = None if t is None or offset is None else (
            datetime.fromisoformat(t.replace('Z', '+00:00')) + timedelta(minutes=offset)).date().isoformat()
        days.setdefault(day, set()).add(a['id'])
    return [days[k] for k in sorted(days, key=lambda x: (x is None, x or ''))]


def reduce_fixture(raw, validate, predicate, max_calls=2000):
    if max_calls < 4:
        raise ValueError('at least four checks required')
    current = validate(raw)
    if current['schema'] != 'a137-library/1' or current['data_class'] != 'synthetic':
        raise ValueError('only synthetic a137-library/1')
    calls = 0
    exhausted = False
    def check(data):
        nonlocal calls
        validate(data)
        calls += 1
        result = predicate(data)
        if type(result) is not bool:
            raise RuntimeError('inconclusive checker')
        return result
    def stable(data):
        a, b = check(data), check(data)
        if a != b:
            raise RuntimeError('unstable finding')
        return a
    if not stable(raw):
        raise ValueError('original finding not reproduced')
    while True:
        before = len(current['assets'])
        for mode in ('trips', 'days', 'assets'):
            n = 1
            while True:
                units = groups(current, mode)
                if not units:
                    break
                n = min(n, len(units))
                changed = False
                for i in range(n):
                    if calls + 4 > max_calls:  # reserve final double replay
                        exhausted = True
                        break
                    part = units[i * len(units) // n:(i + 1) * len(units) // n]
                    candidate = project(current, set().union(*part))
                    if stable(encode(candidate)):
                        current = candidate
                        changed = True
                        n = max(1, n - 1)
                        break
                if exhausted or (not changed and n == len(units)):
                    break
                if not changed:
                    n = min(len(units), n * 2)
            if exhausted:
                break
        if exhausted or len(current['assets']) == before:
            break
    final = encode(current)
    if not stable(final):
        raise RuntimeError('final finding not reproduced')
    return final, {'status': 'BUDGET_LIMIT' if exhausted else 'LOCAL_MINIMUM',
                   'calls': calls, 'before': len(validate(raw)['assets']),
                   'after': len(current['assets']),
                   'source_sha256': hashlib.sha256(raw).hexdigest(),
                   'reduced_sha256': hashlib.sha256(final).hexdigest()}


def command_predicate(argv, timeout):
    if not argv or timeout <= 0:
        raise ValueError('checker command and positive timeout required')
    def run(raw):
        with tempfile.TemporaryDirectory(prefix='a148-') as tmp:
            p = Path(tmp) / 'fixture.json'
            p.write_bytes(raw)
            result = subprocess.run([*argv, str(p)], timeout=timeout, check=False,
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
        if result.returncode not in (0, 1):
            raise RuntimeError(f'checker inconclusive (exit {result.returncode})')
        return result.returncode == 0
    return run


def main():
    from reference import load  # PYTHONPATH: exact A137 v1 pin, see FORMAT.md
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--max-calls', type=int, default=2000)
    p.add_argument('--timeout', type=float, default=30)
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('checker', nargs=argparse.REMAINDER)
    a = p.parse_args()
    argv = a.checker[1:] if a.checker[:1] == ['--'] else a.checker
    if a.output.exists():
        p.error('output already exists')
    final, report = reduce_fixture(a.source.read_bytes(), load,
                                   command_predicate(argv, a.timeout), a.max_calls)
    with a.output.open('xb') as f:
        f.write(final)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
