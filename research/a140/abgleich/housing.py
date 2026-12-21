"""Private Commons export in, aggregate residential search diagnostics out."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from commons_metadata import EXPECTED

TERMS = ('renovation house', 'renovation apartment', 'renovation kitchen',
         'renovation bathroom', 'renovation home', 'remodel kitchen',
         'remodel bathroom', 'renovierung wohnung')


def query(words):
    return ' '.join('intitle:' + word for word in words.split()) + ' filetype:bitmap -haswbstatement:P180=Q5'


def pin(values):
    return hashlib.sha256(''.join(f'{v}\n' for v in sorted(values)).encode()).hexdigest()


def unique_ids(ids):
    if (not isinstance(ids, list) or any(type(i) is not int or i <= 0 for i in ids)
            or len(ids) != len(set(ids))):
        raise ValueError('invalid page IDs')
    return set(ids)


def inspect(lists, prior, pages):
    if set(lists) != set(TERMS):
        raise ValueError('incomplete search plan')
    by_term = {}
    for term, row in lists.items():
        ids = unique_ids(row['pageids'])
        if (row['complete'] is not True or row['query'] != query(term)
                or type(row['total']) is not int or row['total'] != len(ids)):
            raise ValueError('invalid result set')
        by_term[term] = ids
    all_ids = set().union(*by_term.values())
    old = set(prior)
    if any(not k.isdecimal() or str(int(k)) != k or int(k) <= 0 for k in old):
        raise ValueError('invalid prior ID')
    new = all_ids - {int(k) for k in old}
    if set(pages) != set(map(str, new)):
        raise ValueError('metadata coverage mismatch')
    if any(not isinstance(v, str) or not re.fullmatch('[0-9a-f]{40}', v) for v in prior.values()):
        raise ValueError('invalid prior hash')
    known = set(prior.values())
    hashes, artists, checks, formats = set(), Counter(), Counter(), Counter()
    selected, pd = set(), set()
    revisions = []
    credits = {}
    for i in sorted(new):
        page = pages[str(i)]
        info, = page['imageinfo']
        sha, rev = info['sha1'], page['rev']
        if type(rev) is not int or rev <= 0 or not re.fullmatch('[0-9a-f]{40}', sha):
            raise ValueError('invalid metadata')
        revisions.append(f'{i}:{rev}:{sha}')
        meta = info['extmetadata']

        def field(name):
            return meta.get(name, {}).get('value', '').strip()

        pair = field('LicenseShortName'), field('LicenseUrl')
        if pair[0] == 'Public domain':
            pd.add(i)
        if pair not in EXPECTED.values():
            continue
        selected.add(i)
        checks[pair[0]] += 1
        formats[info['mime']] += 1
        if field('Artist'):
            credits[i] = field('Artist')
            artists[credits[i]] += 1
        hashes.add(sha)
    def concentration(ids):
        counts = Counter(credits[i] for i in ids if i in credits)
        return dict(artist_fields=len(counts), largest_field=max(counts.values(), default=0))

    return dict(searches={term: dict(query=query(term), total=len(ids), sha256=pin(ids),
                                     new_matching_fields=len(ids & selected), **concentration(ids))
                          for term, ids in by_term.items()},
                unique_pages=len(all_ids), prior_overlap=len(all_ids)-len(new),
                prior_ids_sha256=pin(map(int, old)), revision_sha256=pin(revisions),
                additional_pages=len(new), additional_matching_fields=len(selected),
                distinct_hashes=len(hashes), hashes_seen_before=len(hashes & known),
                distinct_artist_fields=len(artists), missing_artist_field=len(selected)-sum(artists.values()),
                largest_artist_field_count=max(artists.values(), default=0),
                public_domain_unchecked=len(pd), licenses=dict(checks), formats=dict(formats),
                qualified_groups=None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_json', type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(**json.loads(args.private_json.read_text(encoding='utf-8'))),
                     sort_keys=True, indent=2))
