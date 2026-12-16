"""A137 deterministic remaining-seed planner. No external dispatch or claim."""
import argparse
import hashlib
import json
from pathlib import Path

RANGES = ((2001, 32000), (100001, 200000))
COVERAGE_SHA256 = '7e13fb85abd740156dfff941f533f9ca82d8cf75a48c76b9b6192d7002888de1'


def plan(raw, block_size=500):
    if hashlib.sha256(raw).hexdigest() != COVERAGE_SHA256:
        raise ValueError('coverage snapshot differs')
    if not 1 <= block_size <= 5000:
        raise ValueError('block size')
    interval, extra = raw.decode('ascii').splitlines()
    lo, hi = map(int, interval.split('-'))
    completed = set(range(lo, hi + 1))
    extra = list(map(int, extra.split(',')))
    if len(extra) != len(set(extra)) or completed.intersection(extra):
        raise ValueError('duplicate completed seed')
    completed.update(extra)
    population = {s for lo, hi in RANGES for s in range(lo, hi + 1)}
    if not completed <= population or len(completed) != 4913:
        raise ValueError('coverage count')
    shards = []
    for pool, lo, hi in [('local', 6101, 6500), ('oracle', 6501, 32000), ('github-research', 100001, 200000)]:
        for start in range(lo, hi + 1, block_size):
            end = min(start + block_size - 1, hi)
            exclude = sorted(completed.intersection(range(start, end + 1)))
            if end - start + 1 > len(exclude):
                shards.append(dict(id=f'{pool}-{start}-{end}', pool=pool, first=start, last=end,
                                   exclude=exclude, count=end-start+1-len(exclude), state='PROPOSED_NOT_CLAIMED'))
    remaining = [s for q in shards for s in range(q['first'], q['last']+1) if s not in set(q['exclude'])]
    if len(remaining) != len(set(remaining)) or set(remaining) != population-completed:
        raise AssertionError('missing or duplicate planned seed')
    return dict(schema='a137-remaining-plan/1', coverage_sha256=COVERAGE_SHA256,
                completed=len(completed), remaining=len(remaining), shards=shards,
                state='PROPOSED_NOT_CLAIMED')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('coverage', type=Path)
    p.add_argument('--block-size', type=int, default=500)
    a = p.parse_args()
    print(json.dumps(plan(a.coverage.read_bytes(), a.block_size), sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
