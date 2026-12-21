"""Audit observed Commons file metadata against pinned query lists. Aggregate output only."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from abgleich import queries

EXPECTED = {
    'cc0': ('CC0', 'http://creativecommons.org/publicdomain/zero/1.0/deed.en'),
    'by': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0'),
}


def membership(lists, pins):
    plan = queries()
    if set(lists) != set(plan) or set(pins) != set(plan):
        raise ValueError('incomplete query plan')
    by_topic = {'construction': {}, 'renovation': {}}
    for key, q in plan.items():
        pin, ids = pins[key], lists[key]
        if (pin['query'] != q or not isinstance(ids, list)
                or any(type(i) is not int or i <= 0 for i in ids)
                or len(ids) != len(set(ids)) or len(ids) != pin['total']):
            raise ValueError('invalid query list')
        data = ''.join(f'{i}\n' for i in sorted(ids)).encode()
        if hashlib.sha256(data).hexdigest() != pin['sha256']:
            raise ValueError('pin mismatch')
        topic, license_key, kind = key.split('.')
        if kind == 'q5' and ids:
            raise ValueError('only the 20 December inventory with empty Q5 subsets is supported')
        pool = by_topic['construction' if topic == 'construction' else 'renovation']
        for i in ids:
            pool.setdefault(str(i), set()).add(license_key)
    return by_topic


def metrics(pool, files):
    hashes, artists, unmatched, missing_date = set(), Counter(), Counter(), 0
    for key, licenses in pool.items():
        row, = files[key]
        if not re.fullmatch('[a-f0-9]{40}', row['sha1']):
            raise ValueError('invalid original hash field')
        hashes.add(row['sha1'])
        meta = row['extmetadata']

        def field(name):
            return meta.get(name, {}).get('value', '').strip()

        pair = field('LicenseShortName'), field('LicenseUrl')
        if pair not in {EXPECTED[lic] for lic in licenses}:
            label = pair[0] if pair[0] in ('CC BY-SA 4.0', 'Public domain') else 'other_or_missing'
            unmatched[label] += 1
        if field('Artist'):
            artists[field('Artist')] += 1
        if not field('DateTimeOriginal'):
            missing_date += 1
    return dict(pages=len(pool), distinct_reported_sha1=len(hashes),
                matching_license_fields=len(pool)-sum(unmatched.values()),
                unresolved_fields=dict(unmatched), missing_date_field=missing_date,
                distinct_artist_fields=len(artists), missing_artist_field=len(pool)-sum(artists.values()),
                largest_artist_field_count=max(artists.values(), default=0), qualified_groups=None)


def audit(lists, pins, files):
    pools = membership(lists, pins)
    if set(files) != set().union(*pools.values()):
        raise ValueError('metadata coverage mismatch')
    return {name: metrics(pool, files) for name, pool in pools.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('evidence', type=Path)
    parser.add_argument('private_export', type=Path)
    args = parser.parse_args()
    evidence = json.loads(args.evidence.read_text(encoding='utf-8'))
    data = json.loads(args.private_export.read_text(encoding='utf-8'))
    print(json.dumps(audit(data['lists'], evidence['commons']['queries'], data['files']),
                     sort_keys=True, indent=2))
