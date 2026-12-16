"""G5: explicit recurring-place confirmation, not automatic residence inference."""
import copy
import unittest
import generator_g4_years as g4
import reference as ref

TARGET = 's-away'
ACTIONS = ('answer-yes', 'add-own-place')


def build(app_commit, action):
    if action not in ACTIONS:
        raise ValueError('unknown action')
    raw, world = g4.build(app_commit, 'within')
    return raw, dict(schema='a148-g5-home/1', world=world, target=TARGET,
                     action=action, steps=['before', action, 'settled', 'restart', 'settled'])


def compare(raw, plan, trace, *, context_verified, complete):
    """Only the clean named recurring-place role, no competing owned albums.

    Context must bind explicit action, target, stable analysis, unchanged settings,
    full proposal/stand-in membership and absence of competing curation.
    No inference of move date, automatic home or exact album title.
    """
    f = ref.load(raw)
    if (raw, plan) != build(f['provenance']['app_commit'], plan['action']):
        raise ValueError('invalid plan')
    g4.verify(raw, plan['world'])
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if not isinstance(trace, list) or len(trace) != len(plan['steps']):
        return 'UNMEASURED'
    if any(not isinstance(o, dict) or o.get('step') != step or o.get('target') != TARGET
           for o, step in zip(trace, plan['steps'])):
        return 'UNMEASURED'
    before, action, first, restart, again = trace
    if plan['action'] == 'answer-yes' and before.get('prompt_shown') is not True:
        return 'UNMEASURED'
    if action.get('executed') is not True or restart.get('executed') is not True:
        return 'UNMEASURED'
    ids = {a['id'] for a in f['assets']}
    needed = {k for e in f['truth']['episodes'] for k in e['members']}
    for o in (before, first, again):
        if (type(o.get('explicit_place')) is not bool
                or not isinstance(o.get('travel_members'), list)
                or not isinstance(o.get('place_members'), list)):
            return 'UNMEASURED'
        ref.unique(o['travel_members'], ids)
        ref.unique(o['place_members'], ids)
    if before['explicit_place'] or not needed <= set(before['travel_members']):
        return 'UNMEASURED'
    return 'FINDING' if any(not o['explicit_place'] or needed & set(o['travel_members'])
                            or not needed <= set(o['place_members']) for o in (first, again)) else 'PASS'


class Home(unittest.TestCase):
    def make(self, action):
        raw, plan = build('a'*40, action)
        members = [k for e in ref.load(raw)['truth']['episodes'] for k in e['members']]
        t = [dict(step=s, target=TARGET) for s in plan['steps']]
        t[0].update(prompt_shown=True, explicit_place=False, travel_members=members[:], place_members=[])
        for i in (1, 3):
            t[i]['executed'] = True
        for i in (2, 4):
            t[i].update(explicit_place=True, travel_members=[], place_members=members[:])
        return raw, plan, t

    def check(self, data, expected, **kw):
        flags = dict(context_verified=True, complete=True)
        flags.update(kw)
        self.assertEqual(compare(*data, **flags), expected)

    def test_confirm_or_add(self):
        for action in ACTIONS:
            data = self.make(action)
            self.check(data, 'PASS')
            self.assertEqual(len(data[2][4]['place_members']), 48)
            self.assertEqual(data[:2], build('a'*40, action))

    def test_decision_lost(self):
        for i in (2, 4):
            data = self.make('answer-yes')
            data[2][i]['explicit_place'] = False
            self.check(data, 'FINDING')

    def test_travel_reappears_or_place_loses_members(self):
        for action in ACTIONS:
            for i in (2, 4):
                data = self.make(action)
                data[2][i]['travel_members'] = data[2][0]['travel_members'][:1]
                self.check(data, 'FINDING')
                data = self.make(action)
                data[2][i]['place_members'].pop()
                self.check(data, 'FINDING')

    def test_missing_evidence(self):
        data = self.make('answer-yes')
        self.check(data, 'UNMEASURED', context_verified=False)
        self.check(data, 'UNMEASURED', complete=False)
        for i, field in ((0, 'prompt_shown'), (1, 'executed'), (3, 'executed'), (4, 'place_members')):
            d = copy.deepcopy(data)
            d[2][i].pop(field)
            self.check(d, 'UNMEASURED')
        data = self.make('add-own-place')
        data[2][0]['prompt_shown'] = False
        self.check(data, 'PASS')

    def test_initial_state_unbound(self):
        data = self.make('add-own-place')
        data[2][0]['explicit_place'] = True
        self.check(data, 'UNMEASURED')
        data = self.make('answer-yes')
        data[2][0]['travel_members'] = []
        self.check(data, 'UNMEASURED')

    def test_wrong_target_and_unknown_asset(self):
        data = self.make('answer-yes')
        data[2][1]['target'] = 's-other'
        self.check(data, 'UNMEASURED')
        data = self.make('add-own-place')
        data[2][4]['place_members'] = ['s-unknown']
        with self.assertRaises(ValueError):
            self.check(data, 'PASS')
