"""G5/I07: time-based split, merge, reset witnesses, not native evidence."""
import copy
import unittest
import generator_g4_years as g4
import reference as ref

BOUNDARY = '2023-01-01'
STEPS = ('before', 'split', 'settled', 'restart', 'settled', 'merge',
         'settled', 'restart', 'settled', 'split', 'settled', 'reset', 'settled')
ACTION = {1: 'split', 3: 'restart', 5: 'merge', 7: 'restart', 9: 'split', 11: 'reset'}
SPLIT_STATES = (2, 4, 10)
MERGED_STATES = (0, 6, 8, 12)


def build(app_commit):
    raw, world = g4.build(app_commit, 'within')
    return raw, dict(schema='a148-g5-workshop/1', world=world,
                     episode='s-e0', boundary=BOUNDARY, steps=list(STEPS))


def expected(raw):
    f = ref.load(raw)
    episodes = f['truth']['episodes']
    assets = {a['id']: a for a in f['assets']}
    target = episodes[0]
    left = frozenset(k for k in target['members'] if ref.local_day(assets[k]).isoformat() < BOUNDARY)
    right = frozenset(target['members']) - left
    if len(left) != 6 or len(right) != 6:
        raise ValueError('invalid split witness')
    original = [frozenset(e['members']) for e in episodes]
    return original, [left, right, *original[1:]]


def compare(raw, plan, trace, *, context_verified, complete):
    """Complete detected-trip membership, not album proposals or Swift IDs.

    Adapter must bind exact user actions, their local time boundary, unchanged
    input, stable analysis and the conflict-free state (no created albums,
    other manual changes or competing actors). Merge is between adjacent
    pieces of the same original trip. Reset removes all manual changes here.
    """
    f = ref.load(raw)
    if (raw, plan) != build(f['provenance']['app_commit']):
        raise ValueError('invalid plan')
    g4.verify(raw, plan['world'])
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if type(trace) is not list or len(trace) != len(STEPS):
        return 'UNMEASURED'
    if any(type(o) is not dict or o.get('step') != step for o, step in zip(trace, STEPS)):
        return 'UNMEASURED'
    for i, action in ACTION.items():
        if trace[i].get('executed') is not True:
            return 'UNMEASURED'
        if action in ('split', 'merge') and trace[i].get('boundary') != BOUNDARY:
            return 'UNMEASURED'
    original, split = expected(raw)
    ids = {a['id'] for a in f['assets']}
    actual = {}
    for i in (*MERGED_STATES, *SPLIT_STATES):
        rows = trace[i].get('trips')
        if type(rows) is not list:
            return 'UNMEASURED'
        actual[i] = [frozenset(ref.unique(row, ids)) for row in rows]
    def same(a, b):
        return len(a) == len(b) and set(a) == set(b)
    if not same(actual[0], original):
        return 'UNMEASURED'
    return ('PASS' if all(same(actual[i], split) for i in SPLIT_STATES)
            and all(same(actual[i], original) for i in MERGED_STATES) else 'FINDING')


class Workshop(unittest.TestCase):
    def setUp(self):
        self.raw, self.plan = build('a'*40)
        self.original, self.split = expected(self.raw)
        self.trace = [dict(step=s) for s in STEPS]
        for i, action in ACTION.items():
            self.trace[i]['executed'] = True
            if action in ('split', 'merge'):
                self.trace[i]['boundary'] = BOUNDARY
        for i in (*MERGED_STATES, *SPLIT_STATES):
            self.trace[i]['trips'] = [sorted(x) for x in (self.split if i in SPLIT_STATES else self.original)]

    def check(self, trace=None, **kw):
        flags = dict(context_verified=True, complete=True)
        flags.update(kw)
        return compare(self.raw, self.plan, self.trace if trace is None else trace, **flags)

    def test_literal_trace_and_order(self):
        self.assertEqual(self.check(), 'PASS')
        self.assertEqual(list(map(len, self.split)), [6, 6, 12, 12, 12])
        for i in (*MERGED_STATES, *SPLIT_STATES):
            self.trace[i]['trips'] = [list(reversed(x)) for x in reversed(self.trace[i]['trips'])]
        self.assertEqual(self.check(), 'PASS')

    def test_split_lost(self):
        for i in SPLIT_STATES:
            t = copy.deepcopy(self.trace)
            t[i]['trips'] = t[0]['trips']
            self.assertEqual(self.check(t), 'FINDING')

    def test_merge_or_reset_lost(self):
        for i in (6, 8, 12):
            t = copy.deepcopy(self.trace)
            t[i]['trips'] = t[2]['trips']
            self.assertEqual(self.check(t), 'FINDING')

    def test_member_loss_duplicate_or_other_trip_changed(self):
        for mutation in ('loss', 'duplicate', 'other'):
            t = copy.deepcopy(self.trace)
            rows = t[4]['trips']
            if mutation == 'loss': rows[0].pop()
            elif mutation == 'duplicate': rows.append(rows[0][:])
            else: rows[2].extend(rows.pop())
            self.assertEqual(self.check(t), 'FINDING')

    def test_incomplete_or_wrong_boundary(self):
        self.assertEqual(self.check(complete=False), 'UNMEASURED')
        self.assertEqual(self.check(context_verified=False), 'UNMEASURED')
        for i, field in ((1, 'boundary'), (3, 'executed'), (4, 'trips'), (11, 'executed')):
            t = copy.deepcopy(self.trace)
            t[i].pop(field)
            self.assertEqual(self.check(t), 'UNMEASURED')
        self.trace[1]['boundary'] = '2022-12-31'
        self.assertEqual(self.check(), 'UNMEASURED')

    def test_unbound_initial_state_and_plan(self):
        self.trace[0]['trips'] = []
        self.assertEqual(self.check(), 'UNMEASURED')
        self.plan['boundary'] = '2022-12-31'
        with self.assertRaises(ValueError):
            self.check()
