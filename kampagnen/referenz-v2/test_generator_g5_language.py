"""G5/P1-12: locale changes preserve place identity and user choices.

Synthetic map responses and trace witnesses, not native map or app evidence.
"""
import copy
import unittest

STEPS = ('before-de', 'switch-en', 'settled-en', 'rebuild', 'settled-en',
         'switch-de', 'settled-de')
PLACES = ('s-north', 's-south', 's-west')
MAP = {
    's-north': dict(de=('Musterland', 'Nordregion', 'Nordstadt'),
                    en=('Exampleland', 'North region', 'Nordstadt')),
    's-south': dict(de=('Musterland', 'Suedregion', 'Suedstadt'),
                    en=('Exampleland', 'South region', 'Suedstadt')),
    's-west': dict(de=('Musterland', 'Nordregion', 'Weststadt'),
                   en=('Exampleland', 'North region', 'Weststadt')),
}
CHOICES = {'s-north': ('deferred', None), 's-south': ('named', 'Mein Ort'),
           's-west': ('deleted-album', None)}


def compare(trace, *, context_verified, complete):
    """The native adapter must independently bind physical places, pinned map
    responses, unchanged input and successful locale/rebuild actions. Keys are
    opaque; an established legacy key need not equal a new map code. Choices
    are observed effective user decisions for the same logical place/proposal,
    not merely a raw stored value or a match on translated display text.
    """
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if type(trace) is not list or len(trace) != len(STEPS):
        return 'UNMEASURED'
    if any(type(o) is not dict or o.get('step') != s for o, s in zip(trace, STEPS)):
        return 'UNMEASURED'
    if any(trace[i].get('executed') is not True for i in (1, 3, 5)):
        return 'UNMEASURED'
    baseline = None
    failed = False
    for i, lang in ((0, 'de'), (2, 'en'), (4, 'en'), (6, 'de')):
        o = trace[i]
        if o.get('places_language') not in ('de', 'en'):
            return 'UNMEASURED'
        rows = o.get('places')
        if type(rows) is not dict or set(rows) != set(PLACES):
            return 'UNMEASURED'
        keys = {}
        mismatch = o['places_language'] != lang
        for p in PLACES:
            row = rows[p]
            if type(row) is not dict or any(k not in row for k in
                    ('region_key', 'city_key', 'labels', 'choice', 'target_open')):
                return 'UNMEASURED'
            if any(type(row[k]) is not str or not row[k] for k in ('region_key', 'city_key')):
                return 'UNMEASURED'
            if type(row['target_open']) is not bool:
                return 'UNMEASURED'
            keys[p] = (row['region_key'], row['city_key'])
            mismatch |= row['labels'] != list(MAP[p][lang]) or row['choice'] != list(CHOICES[p])
            if p in ('s-north', 's-west'):
                mismatch |= row['target_open']
        distinct = (len({v[1] for v in keys.values()}) == 3
                    and keys['s-north'][0] == keys['s-west'][0]
                    and keys['s-north'][0] != keys['s-south'][0])
        if i == 0:
            if mismatch or not distinct:
                return 'UNMEASURED'
            baseline = keys
        else:
            failed |= mismatch or not distinct or keys != baseline
    return 'FINDING' if failed else 'PASS'


class Language(unittest.TestCase):
    def setUp(self):
        self.trace = [dict(step=s) for s in STEPS]
        for i in (1, 3, 5):
            self.trace[i]['executed'] = True
        for i, lang in ((0, 'de'), (2, 'en'), (4, 'en'), (6, 'de')):
            self.trace[i].update(places_language=lang, places={p: dict(
                region_key='legacy-south' if p == 's-south' else 'legacy-north',
                city_key='legacy-'+p, labels=list(MAP[p][lang]),
                choice=list(CHOICES[p]), target_open=p == 's-south') for p in PLACES})

    def check(self, trace=None, **kw):
        flags = dict(context_verified=True, complete=True)
        flags.update(kw)
        return compare(self.trace if trace is None else trace, **flags)

    def test_roundtrip_and_rebuild(self):
        self.assertEqual(self.check(), 'PASS')

    def test_stale_or_mixed_labels(self):
        for i in (2, 4, 6):
            t = copy.deepcopy(self.trace)
            t[i]['places']['s-north']['labels'][0] = 'Wrong language'
            self.assertEqual(self.check(t), 'FINDING')

    def test_key_drift_or_collision(self):
        for key in ('region_key', 'city_key'):
            t = copy.deepcopy(self.trace)
            t[4]['places']['s-south'][key] = t[4]['places']['s-north'][key]
            self.assertEqual(self.check(t), 'FINDING')
            t = copy.deepcopy(self.trace)
            t[2]['places']['s-south'][key] = 'new-key'
            self.assertEqual(self.check(t), 'FINDING')

    def test_lost_choice_or_reopened_proposal(self):
        for p in PLACES:
            t = copy.deepcopy(self.trace)
            t[4]['places'][p]['choice'] = ['none', None]
            self.assertEqual(self.check(t), 'FINDING')
        for p in ('s-north', 's-west'):
            t = copy.deepcopy(self.trace)
            t[2]['places'][p]['target_open'] = True
            self.assertEqual(self.check(t), 'FINDING')

    def test_missing_context_or_action(self):
        self.assertEqual(self.check(complete=False), 'UNMEASURED')
        self.assertEqual(self.check(context_verified=False), 'UNMEASURED')
        for i, k in ((1, 'executed'), (3, 'executed'), (4, 'places'), (6, 'places_language')):
            t = copy.deepcopy(self.trace)
            t[i].pop(k)
            self.assertEqual(self.check(t), 'UNMEASURED')

    def test_invalid_baseline(self):
        self.trace[0]['places']['s-west']['target_open'] = True
        self.assertEqual(self.check(), 'UNMEASURED')
