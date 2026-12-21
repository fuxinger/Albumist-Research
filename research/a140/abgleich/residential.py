"""Descriptive audit of private Commons source records. No media or training split."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from commons_metadata import EXPECTED

POOLS = {'initial': 191, 'categories': 5, 'titles': 101}
TOKEN = re.compile(r'(?:\{\{|\|)\s*(cc-zero|cc0|cc-by-4\.0)(?=\s*[|}])', re.I)
BUILDINGS = ('government house', 'white house', 'house of commons')


def context(title, source):
    """High-specificity review flags for this collection only. First matching reason wins."""
    title = title.lower().replace('_', ' ')
    text = source.lower().replace('_', ' ')
    if 'mount carmel' in title and 'parish' in text and 'mount carmel' in text:
        return 'shrine'
    if any(w in title and w in text for w in BUILDINGS):
        return 'official_building'
    if any(w in title and w in text for w in ('logo', 'product catalog')):
        return 'graphic'
    if any(w in title and w in text for w in
           ('rizal high school', 'sundt department store', 'artis zoo', 'romsey depot',
            'university campus', 'k-12 school', 'sint-michielskerk')):
        return 'other_site'
    if 'mairie' in title and 'mairie avant travaux' in text:
        return 'town_hall'
    return None


def license_hint(meta, source):
    pair = tuple(meta.get(key, {}).get('value', '').strip()
                 for key in ('LicenseShortName', 'LicenseUrl'))
    tokens = {x.lower() for x in TOKEN.findall(source)}
    if 'review needed' in source.lower():
        return 'review'
    if pair == EXPECTED['cc0'] and tokens in ({'cc-zero'}, {'cc0'}):
        return 'cc0'
    if pair == EXPECTED['by'] and tokens == {'cc-by-4.0'}:
        return 'by'
    return 'unresolved'


def audit(rows):
    if not rows:
        raise ValueError('empty inventory')
    fields, reasons, licenses, pools = Counter(), Counter(), Counter(), Counter()
    kitchen, all_fields, unknown, both = Counter(), set(), 0, 0
    pins = []
    kitchen_project = Counter()
    pending_pools = Counter()
    for key, row in rows.items():
        rev, sha = row['rev'], row['info']['sha1']
        if (not key.isascii() or not key.isdecimal() or int(key) <= 0 or str(int(key)) != key
                or type(rev) is not int or rev <= 0 or not re.fullmatch('[a-f0-9]{40}', sha)
                or row['pool'] not in POOLS or not row['title'].strip() or not row['text'].strip()):
            raise ValueError('invalid record')
        pools[row['pool']] += 1
        meta = row['info']['extmetadata']
        artist = meta.get('Artist', {}).get('value', '').strip()
        reason = context(row['title'], row['text'])
        lic = license_hint(meta, row['text'])
        licenses[lic] += 1
        if artist:
            all_fields.add(artist)
        if reason:
            reasons[reason] += 1
            both += lic not in ('cc0', 'by')
        elif lic in ('cc0', 'by'):
            pending_pools[row['pool']] += 1
            if artist:
                fields[artist] += 1
                if 'kitchen' in row['title'].lower():
                    kitchen[artist] += 1
                    if re.search(r'(?im)^\s*\|\s*description\s*=[^\n]*kitchen renovation project', row['text']):
                        kitchen_project[artist] += 1
            else:
                unknown += 1
        pins.append(f'{key}:{rev}:{sha}')
    return dict(pools=dict(pools), pages=len(rows), artist_fields=len(all_fields),
                license_hints=dict(licenses), context_flags=dict(reasons),
                flags_both=both, pending_review=sum(fields.values())+unknown,
                pending_pools=dict(pending_pools), kitchen_project_mentions=sum(kitchen_project.values()),
                kitchen_project_fields=len(kitchen_project),
                pending_unknown_artist=unknown, pending_artist_fields=len(fields),
                largest_pending_field=max(fields.values(), default=0),
                kitchen_with_artist=sum(kitchen.values()), kitchen_largest_field=max(kitchen.values(), default=0),
                revision_pin=hashlib.sha256(''.join(v+'\n' for v in sorted(pins)).encode()).hexdigest(),
                qualified_groups=None)


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate key')
        result[key] = value
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export', type=Path)
    args = parser.parse_args()
    result = audit(json.loads(args.export.read_text(encoding='utf-8'), object_pairs_hook=unique_pairs))
    if result['pools'] != POOLS:
        raise ValueError('unexpected inventory')
    print(json.dumps(result, sort_keys=True, indent=2))
