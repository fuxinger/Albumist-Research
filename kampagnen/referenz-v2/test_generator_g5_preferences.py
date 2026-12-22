"""G5: rejection and ignore survive settled analysis and restart.

Synthetic trace witnesses only. No native observation is fabricated.
"""
import copy
import unittest
import generator_g4_years as g4
import reference as ref

STEPS = ('before', 'action', 'settled', 'restart', 'settled')


def build(app_commit, action):
    if action not in ('ignore', 'reject'):
        raise ValueError('unknown action')
    raw, world = g4.build(app_commit, 'within')
    episode = ref.load(raw)['truth']['episodes'][0]
    return raw, dict(schema='a148-g5-preferences/1', world=world, action=action,
                     target=episode['members'][0] if action == 'ignore' else episode['id'],
                     steps=list(STEPS))


def compare(raw, plan, trace, *, context_verified, complete):
    """Native adapter must bind the same logical proposal, not just its ID.

    Compare complete open proposal and ring membership after stable analysis;
    unchanged fixture/settings, no reversal, no new captures or user actions.
    Rejection does not forbid unrelated proposals sharing some members.
    """
    f = ref.load(raw)
    if (raw, plan) != build(f['provenance']['app_commit'], plan['action']):
        raise ValueError('invalid plan')
    g4.verify(raw, plan['world'])
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if not isinstance(trace, list) or len(trace) != len(STEPS):
        return 'UNMEASURED'
    if any(not isinstance(o, dict) or o.get('step') != step or o.get('target') != plan['target']
           for o, step in zip(trace, STEPS)):
        return 'UNMEASURED'
    before, action, first, restart, again = trace
    if action.get('executed') is not True or restart.get('executed') is not True:
        return 'UNMEASURED'
    if plan['action'] == 'reject':
        if any(type(o.get('target_open')) is not bool for o in (before, first, again)):
            return 'UNMEASURED'
        if not before['target_open']:
            return 'UNMEASURED'
        return 'FINDING' if first['target_open'] or again['target_open'] else 'PASS'
    ids = {a['id'] for a in f['assets']}
    target = plan['target']
    for o in (before, first, again):
        if (type(o.get('ignored')) is not bool or not isinstance(o.get('proposal_members'), list)
                or not isinstance(o.get('ring_members'), list)):
            return 'UNMEASURED'
        ref.unique(o['proposal_members'], ids)
        ref.unique(o['ring_members'], ids)
    if before['ignored'] or target not in before['proposal_members'] or target not in before['ring_members']:
        return 'UNMEASURED'
    return 'FINDING' if any(not o['ignored'] or target in o['proposal_members']
                            or target in o['ring_members'] for o in (first, again)) else 'PASS'


class Preferences(unittest.TestCase):
    def make(self, action):
        raw, plan = build('a'*40, action)
        target = plan['target']
        t = [dict(step=s, target=target) for s in STEPS]
        for i in (1, 3):
            t[i]['executed'] = True
        for i in (0, 2, 4):
            if action == 'reject':
                t[i]['target_open'] = i == 0
            else:
                t[i].update(ignored=i != 0, proposal_members=[target] if i == 0 else [],
                            ring_members=[target] if i == 0 else [])
        return raw, plan, t

    def check(self, data, expected, **kw):
        flags = dict(context_verified=True, complete=True)
        flags.update(kw)
        self.assertEqual(compare(*data, **flags), expected)

    def test_literal_traces(self):
        for action in ('ignore', 'reject'):
            data = self.make(action)
            self.check(data, 'PASS')
            self.assertEqual(data[:2], build('a'*40, action))

    def test_ignored_photo_reappears(self):
        for i in (2, 4):
            for field in ('ignored', 'proposal_members', 'ring_members'):
                data = self.make('ignore')
                data[2][i][field] = False if field == 'ignored' else [data[1]['target']]
                self.check(data, 'FINDING')

    def test_rejected_proposal_reappears(self):
        for i in (2, 4):
            data = self.make('reject')
            data[2][i]['target_open'] = True
            self.check(data, 'FINDING')

    def test_incomplete_or_unbound_trace(self):
        for action in ('ignore', 'reject'):
            data = self.make(action)
            self.check(data, 'UNMEASURED', complete=False)
            self.check(data, 'UNMEASURED', context_verified=False)
            for i, field in ((1, 'executed'), (3, 'executed'), (4, 'target')):
                changed = copy.deepcopy(data)
                changed[2][i].pop(field)
                self.check(changed, 'UNMEASURED')

    def test_missing_precondition(self):
        data = self.make('ignore')
        data[2][0]['ring_members'] = []
        self.check(data, 'UNMEASURED')
        data = self.make('reject')
        data[2][0]['target_open'] = False
        self.check(data, 'UNMEASURED')

    def test_plan_and_unknown_members(self):
        data = self.make('ignore')
        data[1]['target'] = 's-other'
        with self.assertRaises(ValueError):
            compare(*data, context_verified=True, complete=True)
        data = self.make('ignore')
        data[2][4]['ring_members'] = ['s-unknown']
        with self.assertRaises(ValueError):
            compare(*data, context_verified=True, complete=True)
