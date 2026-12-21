"""LVIS v1 validation vocabulary diagnostic. No photo or polygon processing."""
import argparse
from collections import Counter
import hashlib
import json
from zipfile import ZipFile

from panels import load_terms

URL = 'https://s3-us-west-2.amazonaws.com/dl.fbaipublicfiles.com/LVIS/lvis_v1_val.json.zip'
ARCHIVE = '5cae9a3c79aadb667550c2b5dcf7f4d86e059a41ec91ef690225b667e28e9ba5'
MEMBER = 'lvis_v1_val.json'
DIGEST = '2bf946b92c3037f53c172d80017f5b74ea035f00a21b20e0766b3b638b2363f9'


def read_metadata(path):
    with open(path, 'rb') as f:
        if hashlib.sha256(f.read()).hexdigest() != ARCHIVE:
            raise ValueError('unexpected archive')
        with ZipFile(f) as z:
            raw = z.read(MEMBER)
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('unexpected JSON')
    # Only for the byte-pinned layout above. Skip the large polygon array.
    return json.loads(raw[:raw.index(b'"annotations": [')] + raw[raw.index(b'"images": ['):])


def coverage(data, terms):
    categories = {c['id']: {s.casefold() for s in c['synonyms']} for c in data['categories']}
    matches = {k: {i for i, names in categories.items() if names.intersection(
        s.casefold() for s in words)} for k, words in terms.items()}
    seen, hist, any_hit, all_hits = set(), Counter(), Counter(), Counter()
    largest = empty = 0
    for row in data['images']:
        neg = set(row['neg_category_ids'])
        if (row['id'] in seen or not neg <= categories.keys()
                or neg.intersection(row['not_exhaustive_category_ids'])):
            raise ValueError('inconsistent image metadata')
        seen.add(row['id'])
        largest = max(largest, len(neg))
        empty += not neg
        hits = [k for k, ids in matches.items() if ids & neg]
        hist[len(hits)] += 1
        any_hit.update(hits)
        all_hits.update(k for k in hits if matches[k] <= neg)
    return dict(images=len(seen), categories=len(categories), max_negative_ids=largest,
                without_negative_ids=empty, themes_with_any_match_histogram=dict(hist),
                all_themes_any_match=hist[len(terms)],
                themes={k: dict(mapped_categories=len(ids),
                                any_negative=any_hit[k] if ids else None,
                                all_mapped_negative=all_hits[k] if ids else None)
                        for k, ids in matches.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive')
    result = coverage(read_metadata(parser.parse_args().archive), load_terms())
    print(json.dumps(dict(source=URL, archive_sha256=ARCHIVE, json_sha256=DIGEST,
                          **result), indent=2, sort_keys=True))
