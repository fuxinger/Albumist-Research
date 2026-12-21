"""Reproduce the two possible interpretations of r1 Confidence=1, no network."""
import argparse
import json
from pathlib import Path

from oi_inputs import CLASS
from dish_audit import rows, verify

# A140-ZAEHLUNG-r1, Git blob 3b232e8706c40a8d5033fd5d59982833726c8022.
CLASSES = ('Car Bicycle Airplane Train Boat Dog Cat Bird Horse Food Drink '
           'Mountain Lake Sea Forest Flower Furniture Garden').split()
PERSON = {'Person', 'Man', 'Woman', 'Boy', 'Girl', 'Human face'}


def compare(labels, boxes, names):
    people = {row['ImageID'] for row in boxes if names[row['LabelName']] in PERSON}
    hits = {name: {'1': set(), '1.0': set()} for name in CLASSES}
    for row in labels:
        name = names[row['LabelName']]
        if name in hits and row['Confidence'] in hits[name]:
            hits[name][row['Confidence']].add(row['ImageID'])

    def counts(ids):
        return [len(ids), len(ids - people)]

    return {name: {'literal': counts(s['1']), 'numeric': counts(s['1'] | s['1.0'])}
            for name, s in hits.items()}


def recount(root):
    verify(root)
    names = {r['LabelName']: r['DisplayName'] for r in rows(root, CLASS)}
    if not (PERSON | set(CLASSES)) <= set(names.values()):
        raise ValueError('missing classes')
    return {split: compare(rows(root, f'oidv7-{short}-annotations-human-imagelabels.csv'),
                           rows(root, f'{split}-annotations-bbox.csv'), names)
            for split, short in [('validation', 'val'), ('test', 'test')]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    print(json.dumps(recount(parser.parse_args().directory), indent=2, sort_keys=True))
