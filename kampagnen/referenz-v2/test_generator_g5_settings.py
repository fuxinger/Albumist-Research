"""G5: injected exclusion and explicit ring-area switches, synthetic traces."""
import copy
import hashlib
import unittest
import rm5_eligibility_witness as base
import reference as ref

STEPS = ('before', 'exclude-fixture', 'settled', 'areas-off', 'settled',
         'areas-on', 'settled', 'restart', 'settled')
TARGET = base.TRIP[0]


def build(app_commit):
    f, _ = base.build(app_commit, 'trips')
    before = base.canonical(f)
    next(a for a in f['assets'] if a['id'] == TARGET)['excluded'] = True
    after = base.canonical(f)
    f['settings']['main_areas'] = []
    off = base.canonical(f)
    fixtures = (before, after, off)
    for raw in fixtures:
        ref.load(raw)
    return fixtures, dict(schema='a148-g5-settings/1', target=TARGET, steps=list(STEPS),
                          hashes=[hashlib.sha256(raw).hexdigest() for raw in fixtures])


def compare(fixtures, plan, trace, *, context_verified, complete):
    """Complete ring/asset membership and proposals in a clean trip-only world.

    Exclusion is injected test input, not a user-facing UI action. The adapter
    must verify actual setting values, eligible trip, full input hashes, settled
    analysis and successful changes. Disabling a main area only affects the ring;
    it does not imply a prohibition on generating that category's proposals.
    """
    f = ref.load(fixtures[0])
    if (fixtures, plan) != build(f['provenance']['app_commit']):
        raise ValueError('invalid plan')
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if type(trace) is not list or len(trace) != len(STEPS):
        return 'UNMEASURED'
    if any(type(o) is not dict or o.get('step') != step for o, step in zip(trace, STEPS)):
        return 'UNMEASURED'
    if any(trace[i].get('executed') is not True for i in (1, 3, 5, 7)):
        return 'UNMEASURED'
    ids = {a['id'] for a in f['assets']}
    trip = set(base.TRIP)
    eligible = trip - {TARGET}
    expected = {0: (0, trip), 2: (1, eligible), 4: (2, set()),
                6: (1, eligible), 8: (1, eligible)}
    failures = []
    for i, (state, ring) in expected.items():
        o = trace[i]
        if o.get('fixture_sha256') != plan['hashes'][state]:
            return 'UNMEASURED'
        if any(type(o.get(k)) is not list for k in ('ring_members', 'proposal_members', 'all_members')):
            return 'UNMEASURED'
        actual = ref.unique(o['ring_members'], ids)
        proposals = ref.unique(o['proposal_members'], ids)
        all_members = ref.unique(o['all_members'], ids)
        if i == 0:
            if actual != ring or not trip <= proposals or all_members != ids:
                return 'UNMEASURED'
        else:
            failures.append(actual != ring or all_members != ids or TARGET in proposals)
    return 'FINDING' if any(failures) else 'PASS'


class Settings(unittest.TestCase):
    def setUp(self):
        self.fixtures, self.plan = build('a'*40)
        ids = [a['id'] for a in ref.load(self.fixtures[0])['assets']]
        self.trace = [dict(step=s) for s in STEPS]
        for i in (1, 3, 5, 7):
            self.trace[i]['executed'] = True
        eligible = list(base.TRIP[1:])
        for i, state, ring in ((0, 0, list(base.TRIP)), (2, 1, eligible),
                               (4, 2, []), (6, 1, eligible), (8, 1, eligible)):
            self.trace[i].update(fixture_sha256=self.plan['hashes'][state],
                                 ring_members=ring[:], proposal_members=list(base.TRIP) if i == 0 else eligible[:],
                                 all_members=ids[:])

    def check(self, trace=None, **kw):
        flags = dict(context_verified=True, complete=True)
        flags.update(kw)
        return compare(self.fixtures, self.plan, self.trace if trace is None else trace, **flags)

    def test_literal_trace(self):
        self.assertEqual(self.check(), 'PASS')
        self.assertEqual([len(self.trace[i]['ring_members']) for i in (0,2,4,6,8)], [10,9,0,9,9])
        self.assertEqual(len(self.trace[8]['all_members']), 16)

    def test_exclusion_leaks(self):
        for i in (2, 4, 6, 8):
            for k in ('ring_members', 'proposal_members'):
                t = copy.deepcopy(self.trace)
                t[i][k].append(TARGET)
                self.assertEqual(self.check(t), 'FINDING')

    def test_disabled_or_restored_area_wrong(self):
        for i, members in ((4, list(base.TRIP[1:])), (6, []), (8, [])):
            t = copy.deepcopy(self.trace)
            t[i]['ring_members'] = members
            self.assertEqual(self.check(t), 'FINDING')

    def test_excluded_photo_still_in_library(self):
        t = copy.deepcopy(self.trace)
        t[8]['all_members'].remove(TARGET)
        self.assertEqual(self.check(t), 'FINDING')

    def test_incomplete_or_wrong_state(self):
        self.assertEqual(self.check(complete=False), 'UNMEASURED')
        self.assertEqual(self.check(context_verified=False), 'UNMEASURED')
        for i, k in ((1,'executed'), (4,'fixture_sha256'), (8,'all_members')):
            t = copy.deepcopy(self.trace)
            t[i].pop(k)
            self.assertEqual(self.check(t), 'UNMEASURED')
        t = copy.deepcopy(self.trace)
        t[4]['fixture_sha256'] = self.plan['hashes'][1]
        self.assertEqual(self.check(t), 'UNMEASURED')

    def test_invalid_plan_and_unknown_asset(self):
        t = copy.deepcopy(self.trace)
        t[8]['ring_members'].append('s-unknown')
        with self.assertRaises(ValueError):
            self.check(t)
        self.plan['target'] = 's-other'
        with self.assertRaises(ValueError):
            self.check()
