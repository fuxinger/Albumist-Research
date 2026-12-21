"""Offline cross-check of r6 dish candidates. Print aggregates only."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from oi_inputs import CLASS, PINS

# Image metadata linked from the Open Images V7 download page, 2026-12-20.
METADATA = {
    'validation-images-with-rotation.csv': 'ed93a0e121fe345effdfc7359b848dbc64a1ff6778c8c73563157cb500b33a17',
    'test-images-with-rotation.csv': 'de55c6b8cbda32a79f4a20f28572d54e9c49d527a4006725675764074a51a36d',
}
# ImageTaxonomy blob 702a01dca893fc8423cbf995144b836146186968. Do not expand.
DISH = set('pizza pasta hamburger salad sushi steak soup sandwich cake dessert'.split())
PEOPLE = {'person', 'man', 'woman', 'boy', 'girl', 'human face'}
BY2 = 'https://creativecommons.org/licenses/by/2.0/'


def rows(root, name):
    with (root/name).open(encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


def split_counts(labels, boxes, metadata, split, names, *, diagnostic=None):
    # Apply the box filter to the union, independently of r6's per-label sets.
    blocked = {r['ImageID'] for r in boxes if names[r['LabelName']] in PEOPLE}
    sets = {n: set() for n in DISH | PEOPLE | {'food', 'dish'}}
    food_negative = set()
    for r in labels:
        n = names[r['LabelName']]
        if n not in sets or r['ImageID'] in blocked:
            continue
        if r['Confidence'] not in {'1', '1.0', '0', '0.0'}:
            raise ValueError('unexpected confidence')
        if r['Confidence'] in {'1', '1.0'}:
            sets[n].add(r['ImageID'])
        elif n == 'food':
            food_negative.add(r['ImageID'])
    selected = set().union(*(sets[n] for n in DISH))
    people = set().union(*(sets[n] for n in PEOPLE))
    food = sets['food']
    if food & food_negative:
        raise ValueError('conflicting Food labels')
    records = {}
    profiles = set()
    for r in metadata:
        key = r['ImageID']
        if diagnostic is not None:
            if r['Subset'] != split or not r['AuthorProfileURL'].strip():
                raise ValueError('incomplete profile frame')
            profiles.add(r['AuthorProfileURL'])
        if key not in selected:
            continue
        if key in records or r['Subset'] != split or r['License'] != BY2 or not all(
                r[k].strip() for k in ('Author', 'AuthorProfileURL', 'OriginalURL',
                                       'OriginalLandingURL', 'OriginalMD5')):
            raise ValueError('inconsistent provenance')
        records[key] = (r['AuthorProfileURL'], r['OriginalMD5'])
    if records.keys() != selected:
        raise ValueError('missing provenance')
    if diagnostic is not None:
        diagnostic.update(profiles=profiles, people=selected & people, negative=selected & food_negative,
                          positive=selected & food)
    return records, dict(unique=len(selected), food_total=len(food), also_food=len(selected & food),
                         food_negative=len(selected & food_negative),
                         food_unknown=len(selected - food - food_negative),
                         person_label=len(selected & people),
                         also_dish=len(selected & sets['dish']),
                         by_name={n: len(sets[n]) for n in sorted(DISH)})


def summarize(groups):
    a, b = groups
    if a.keys() & b.keys():
        raise ValueError('shared image ID')
    left, right = ({v[0] for v in group.values()} for group in groups)
    common = left & right
    all_rows = a | b
    return dict(unique_candidates=len(all_rows), unique_profiles=len(left | right),
                profiles_in_both=len(common),
                candidates_on_shared_profiles=sum(p in common for p, _ in all_rows.values()),
                distinct_recorded_md5=len({d for _, d in all_rows.values()}),
                qualified_groups=None)


def separation(groups, flags):
    """Describe overlap on the pinned sources. Does not select a representative or a split."""
    shared = flags[0]['profiles'] & flags[1]['profiles']
    out = {}
    reduced = []
    for name, records, f in zip(('validation', 'test'), groups, flags, strict=True):
        held = f['people'] | f['negative']
        remaining = records.keys() - held
        reduced.append({k: records[k] for k in remaining})
        isolated = {i for i in remaining if records[i][0] not in shared}
        out[name] = dict(both_flags=len(f['people'] & f['negative']), flagged=len(held),
                         remaining=len(remaining), remaining_food_positive=len(remaining & f['positive']),
                         exclusive_candidates=len(isolated),
                         exclusive_profiles=len({records[i][0] for i in isolated}))

    out['after_flags'] = summarize(reduced)
    out['shared_profiles_full_source'] = len(shared)
    return out


def verify(root, *, metadata=False):
    pins = PINS | METADATA if metadata else PINS
    for name, digest in pins.items():
        with (root/name).open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
                raise ValueError('input SHA mismatch: ' + name)


def audit(root):
    verify(root, metadata=True)
    names = {r['LabelName']: r['DisplayName'].casefold() for r in rows(root, CLASS)}
    if not (DISH | PEOPLE | {'food', 'dish'}) <= set(names.values()):
        raise ValueError('missing classes')
    groups, results, flags = [], {}, []
    for split, short in [('validation', 'val'), ('test', 'test')]:
        flags.append({})
        group, results[split] = split_counts(
            rows(root, f'oidv7-{short}-annotations-human-imagelabels.csv'),
            rows(root, f'{split}-annotations-bbox.csv'),
            rows(root, f'{split}-images-with-rotation.csv'), split, names, diagnostic=flags[-1])
        groups.append(group)
    return {**results, **summarize(groups), 'separation': separation(groups, flags)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    print(json.dumps(audit(parser.parse_args().directory), indent=2, sort_keys=True))
