"""Offline screening only. No asserted ground truth or selection of photos."""
import argparse
from collections import defaultdict, Counter
import hashlib
import json
from pathlib import Path

from dish_audit import PEOPLE, BY2, rows, verify
from oi_inputs import CLASS

# Optional vocabulary diagnostics, never silently counted as literal app terms.
EXTRA = {
    'nature.sunset': ['sunset', 'sunrise'],
    'misc.architecture': ['bridge (structure)'],
    'home.renovation': ['paint brush'],
    'work.construction': ['crane (machine)'],
    'vehicle.car': ['sports car', 'sport utility vehicle'],
    'vehicle.train': ['tram'],
}


def load_terms():
    path = Path(__file__).with_name('terms.json')
    data = path.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(data).hexdigest() != 'fa5981665525d6b8dfca49568474e65046b0f506d1d2b393f52bbbf2d517042b':
        raise ValueError('taxonomy drift')
    return json.loads(data)


def read_split(root, split, short, names, wanted):
    profiles = {}
    for r in rows(root, f'{split}-images-with-rotation.csv'):
        key = r['ImageID']
        if (key in profiles or r['Subset'] != split or not r['AuthorProfileURL'].strip()
                or r['License'] != BY2):
            raise ValueError('inconsistent source table')
        profiles[key] = r['AuthorProfileURL']
    blocked = {r['ImageID'] for r in rows(root, f'{split}-annotations-bbox.csv')
               if names[r['LabelName']] in PEOPLE}
    pos, neg = defaultdict(set), defaultdict(set)
    for r in rows(root, f'oidv7-{short}-annotations-human-imagelabels.csv'):
        name = names[r['LabelName']]
        if name not in wanted:
            continue
        key = r['ImageID']
        value = float(r['Confidence'])
        if key not in profiles or value not in (0, 1):
            raise ValueError('unknown image or invalid confidence')
        (pos if value else neg)[name].add(key)
    if any(pos[n] & neg[n] for n in wanted):
        raise ValueError('contradictory annotations')
    return profiles, blocked, pos, neg


def measure(words, data, other_profiles, food=False, pooled=None):
    if not words:
        return None
    profiles, boxes, pos, neg = data
    hits = set().union(*(pos[n] for n in words)) - boxes
    warnings = set().union(*(pos[n] for n in PEOPLE))
    if food:
        warnings |= neg['food']
    remaining = hits - warnings
    owners = {profiles[k] for k in remaining}
    if pooled is not None:
        pooled.update(owners)
    explicitly_negative = set.intersection(*(neg[n] for n in words)) - boxes - warnings
    return dict(no_box=len(hits), remaining=len(remaining), profiles=len(owners),
                exclusive=len(owners - other_profiles), negative_all_terms=len(explicitly_negative))


def audit(root):
    verify(root, metadata=True)
    # ContentClassifiers.swift @702a01dc, primary_labels from r6 @45ed7ed
    terms = load_terms()
    names = {r['LabelName']: r['DisplayName'].casefold() for r in rows(root, CLASS)}
    vocabulary = set(names.values())
    if not (PEOPLE | {'food'} | set().union(*EXTRA.values())) <= vocabulary:
        raise ValueError('missing reference classes')
    requested = {k: {w.replace('_', ' ') for w in ws} for k, ws in terms.items()}
    wanted = (set.union(*requested.values()) | set().union(*EXTRA.values()) | PEOPLE | {'food'}) & vocabulary
    splits = [read_split(root, s, t, names, wanted) for s, t in [('validation', 'val'), ('test', 'test')]]
    if splits[0][0].keys() & splits[1][0].keys():
        raise ValueError('shared image ID')
    profiles = [set(d[0].values()) for d in splits]
    results = {}
    for label, terms_requested in requested.items():
        literal = terms_requested & vocabulary
        extra = set(EXTRA.get(label, []))
        record = dict(literal=sorted(literal), missing=sorted(terms_requested-literal), extra=sorted(extra))
        for mode, words in [('exact', literal), ('expanded', literal | extra)]:
            if mode == 'expanded' and not extra:
                continue
            pooled = set()
            record[mode] = [measure(words, data, profiles[1-i], label == 'food.dish', pooled)
                            for i, data in enumerate(splits)]
            record[mode + "_profiles"] = len(pooled) if words else None
        results[label] = record
    # Generous necessary condition: at least one negative term for each category.
    # This is weaker than explicitly negative for every term. Include even flagged photos.
    coverage = []
    for _, _, _, neg in splits:
        coverage.append(negative_coverage(requested, neg, EXTRA))
    return dict(split_order=['validation', 'test'], labels=results,
                negative_coverage=coverage, qualified_groups=None)


def negative_coverage(requested, neg, extras):
    counts = Counter()
    for label, words in requested.items():
        counts.update(set().union(*(neg.get(n, set()) for n in words | set(extras.get(label, [])))))
    return dict(max_labels=max(counts.values(), default=0),
                all_labels=sum(v == len(requested) for v in counts.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    print(json.dumps(audit(parser.parse_args().directory), indent=2, sort_keys=True))
