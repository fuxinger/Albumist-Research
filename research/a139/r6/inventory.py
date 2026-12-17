"""Reconcile pinned public search counts only. No media or training."""
import hashlib
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parents[3]
PINS = (
    '4c3f5f12c4d199cbd3d2698ff0186c6c461d6944961adbf2c6250a1aec218a7a',
    'c041cda2d42f7b8201b0ecab1280e38fa0266ff8c2b7a265051164c4f9d9a799',
    '08dda9d50296effc42b207097ac32ef3e36e4578c075b4009ec5a35fbb533d10',
)


def read(path, pin):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError(f'Unexpected input: {path}')
    return raw.decode()


def reconcile(contract, table, extra):
    labels = contract['primary_labels']
    counts = contract['counts']
    minimum = counts['development_positive_per_label_min'] + counts['test_positive_per_label_min']
    rows = {}
    missing = set()
    for line in table.splitlines():
        if not line.startswith('|'):
            continue
        parts = line.strip('|').split('|')
        if parts[0] not in labels:
            continue
        key, commons, recent, val, test, total = parts
        if key in rows:
            raise ValueError('duplicate label')
        if commons == '?':
            missing.add(key)
            q = {name: item['count'] for name,item in extra[key].items()}
            if any(type(n) is not int or n < 0 for n in q.values()):
                raise ValueError('invalid count')
            if any(q[k+'_q5'] > q[k] for k in ('cc0','by')):
                raise ValueError('invalid subset')
            commons = sum(q[k]-q[k+'_q5'] for k in ('cc0','by'))
            recent = q['cc0_new']
        oi = None if total == '—' else int(total)
        if oi is not None and int(val)+int(test) != oi:
            raise ValueError('OI total')
        # No proxy substitution. Never pool sources as independent groups.
        direct = oi if key != 'food.dish' else None
        rows[key] = dict(commons=int(commons), recent_cc0=int(recent), oi_direct=direct,
                         oi_broad_food=oi if key=='food.dish' else None,
                         raw_gap_in_counted_direct_pools=max(0,minimum-int(commons)-(direct or 0)),
                         qualified_groups=None)
    if set(rows)!=set(labels) or len(labels)!=len(rows) or missing!=set(extra):
        raise ValueError('label mismatch')
    return dict(schema='a139-raw-inventory/1', status=contract['status'],
                minimum_dev_plus_test=minimum, input_sha256=PINS, labels=rows)


if __name__ == '__main__':
    data = reconcile(json.loads(read(BASE/'research/a139/r6/contract.json', PINS[0])),
                     read(BASE/'handoffs/chatgpt-20261216-A139-DATENREIFE.md', PINS[1]),
                     json.loads(read(sys.argv[1], PINS[2]))['commons'])
    print(json.dumps(data, ensure_ascii=False, indent=2))
