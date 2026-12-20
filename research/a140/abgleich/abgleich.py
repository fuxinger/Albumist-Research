"""Offline screening. No media, network access or model decision."""
import argparse
import json
from pathlib import Path

MINIMUM = 300 + 300  # r6 development and main test only
MOTIFS = {
    'construction': 'haswbstatement:P180=Q360418',
    'renovation': 'haswbstatement:P180=Q2144402',
    'interior': '"interior renovation"',
    'painting': '"painting interior walls"',
    'flooring': '"floor installation"',
}
LICENCES = {'cc0': 'Q6938433', 'by': 'Q20007257'}


def queries():
    return {f'{name}.{lic}.{kind}':
            f'{term} filetype:bitmap haswbstatement:P275={qid}' + extra
            for name, term in MOTIFS.items() for lic, qid in LICENCES.items()
            for kind, extra in [('all', ''), ('q5', ' haswbstatement:P180=Q5')]}


def screen(data):
    """One indexed snapshot. A missing result set is never an empty set."""
    stamp = data['snapshot']
    if not isinstance(stamp, str) or not stamp.strip():
        raise ValueError('snapshot required')
    expected = queries()
    if set(data['sets']) != set(expected):
        raise ValueError('incomplete query plan')
    raw = {}
    for key, query in expected.items():
        row = data['sets'][key]
        ids = row['pageids']
        if (row['query'] != query or row['snapshot'] != stamp or row['complete'] is not True
                or type(row['total']) is not int or not isinstance(ids, list)
                or any(type(i) is not int or i <= 0 for i in ids)
                or len(ids) != row['total'] or len(set(ids)) != len(ids)):
            raise ValueError('invalid or incomplete result: ' + key)
        raw[key] = set(ids)
    marked = set().union(*(v for k, v in raw.items() if k.endswith('.q5')))
    clean = {}
    for key, ids in raw.items():
        if key.endswith('.all'):
            base = key[:-4]
            if ids & marked != raw[base + '.q5']:
                raise ValueError('inconsistent Q5 membership: ' + base)
            clean[base] = ids - marked
    pools = {}
    out = {'snapshot': stamp, 'qualified_groups': None, 'motifs': {}}
    for name in MOTIFS:
        a, b = clean[name+'.cc0'], clean[name+'.by']
        pools[name] = a | b
        out['motifs'][name] = dict(cc0=len(a), by=len(b), overlap=len(a & b),
                                   distinct_pages=len(a | b))
    extra = set().union(*(pools[k] for k in ('interior', 'painting', 'flooring')))
    out['construction_and_direct_renovation'] = len(pools['construction'] & pools['renovation'])
    out['construction_and_any_renovation'] = len(pools['construction'] & (pools['renovation'] | extra))
    out['additional_renovation_candidates'] = len(extra - pools['renovation'])
    out['renovation_screening_gap'] = max(0, MINIMUM - len(extra | pools['renovation']))
    out['construction_screening_gap'] = max(0, MINIMUM - len(pools['construction']))
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', nargs='?', type=Path)
    path = parser.parse_args().snapshot
    result = screen(json.loads(path.read_text(encoding='utf-8'))) if path else queries()
    print(json.dumps(result, indent=2, sort_keys=True))
