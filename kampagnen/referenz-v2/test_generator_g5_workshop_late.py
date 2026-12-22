"""G5/I07: late imports obey an existing split time, not old member IDs."""
import copy
import hashlib
import unittest
import generator_g4_years as g4
import rm5_eligibility_witness as base
import test_generator_g5_workshop as w
import reference as ref

STEPS = ('before', 'split', 'settled', 'append', 'settled', 'restart', 'settled')
ADDITIONS = (('s-late-left', '2022-12-31T12:30:00Z'),
             ('s-late-right', '2023-01-02T12:30:00Z'))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def build(app_commit):
    raw, world = g4.build(app_commit, 'within')
    f = ref.load(raw)
    episode = f['truth']['episodes'][0]
    for key, stamp in ADDITIONS:
        f['assets'].append(dict(id=key, kind='photo', subtypes=[], captured_at=stamp,
                                offset_minutes=0, location=dict(episode['destination']),
                                ignored=False, excluded=False))
        episode['members'].append(key)
    extended = base.canonical(f)
    ref.load(extended)
    return raw, extended, dict(schema='a148-g5-late-split/1', world=world,
                              before_sha256=digest(raw), after_sha256=digest(extended),
                              boundary=w.BOUNDARY, steps=list(STEPS),
                              added_ids=[k for k, _ in ADDITIONS])


def compare(raw, extended, plan, trace, *, context_verified, complete):
    """Complete detected trips, not album proposals; no native evidence implied.

    Adapter must bind successful split/append/restart actions, the time boundary,
    actual input hashes, stable analysis and unchanged non-import context.
    Only two independently specified clean photos from the same existing stay
    are appended; no boundary-equality or unrelated-import semantics inferred.
    """
    f = ref.load(raw)
    if (raw, extended, plan) != build(f['provenance']['app_commit']):
        raise ValueError('invalid plan')
    g4.verify(raw, plan['world'])
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if type(trace) is not list or len(trace) != len(STEPS):
        return 'UNMEASURED'
    if any(type(o) is not dict or o.get('step') != step for o, step in zip(trace, STEPS)):
        return 'UNMEASURED'
    if any(trace[i].get('executed') is not True for i in (1, 3, 5)):
        return 'UNMEASURED'
    if trace[1].get('boundary') != w.BOUNDARY or trace[3].get('added_ids') != plan['added_ids']:
        return 'UNMEASURED'
    original, split = w.expected(raw)
    after = [split[0] | {'s-late-left'}, split[1] | {'s-late-right'}, *split[2:]]
    actual = {}
    for i, data in ((0, raw), (2, raw), (4, extended), (6, extended)):
        o = trace[i]
        if o.get('fixture_sha256') != digest(data) or type(o.get('trips')) is not list:
            return 'UNMEASURED'
        ids = {a['id'] for a in ref.load(data)['assets']}
        actual[i] = [frozenset(ref.unique(r, ids)) for r in o['trips']]
    def same(a, b):
        return len(a) == len(b) and set(a) == set(b)
    if not same(actual[0], original):
        return 'UNMEASURED'
    return 'PASS' if same(actual[2], split) and all(same(actual[i], after) for i in (4, 6)) else 'FINDING'


class LateSplit(unittest.TestCase):
    def setUp(self):
        self.raw, self.extended, self.plan = build('a'*40)
        original, split = w.expected(self.raw)
        after = [split[0] | {'s-late-left'}, split[1] | {'s-late-right'}, *split[2:]]
        self.trace = [dict(step=s) for s in STEPS]
        for i in (1, 3, 5):
            self.trace[i]['executed'] = True
        self.trace[1]['boundary'] = w.BOUNDARY
        self.trace[3]['added_ids'] = self.plan['added_ids'][:]
        for i, rows, data in ((0, original, self.raw), (2, split, self.raw),
                              (4, after, self.extended), (6, after, self.extended)):
            self.trace[i].update(trips=[sorted(x) for x in rows], fixture_sha256=digest(data))

    def check(self, trace=None, **kw):
        flags = dict(context_verified=True, complete=True)
        flags.update(kw)
        return compare(self.raw, self.extended, self.plan, self.trace if trace is None else trace, **flags)

    def test_import_on_both_sides(self):
        self.assertEqual(self.check(), 'PASS')
        self.assertEqual(list(map(len, self.trace[6]['trips'])), [7, 7, 12, 12, 12])
        for i in (0, 2, 4, 6):
            self.trace[i]['trips'].reverse()
        self.assertEqual(self.check(), 'PASS')

    def test_wrong_side_loss_or_duplicate(self):
        for i in (4, 6):
            for change in ('wrong', 'loss', 'duplicate'):
                t = copy.deepcopy(self.trace)
                rows = t[i]['trips']
                if change != 'duplicate':
                    rows[0].remove('s-late-left')
                if change != 'loss':
                    rows[1].append('s-late-left')
                self.assertEqual(self.check(t), 'FINDING')

    def test_lost_split_or_other_trip(self):
        for i in (4, 6):
            t = copy.deepcopy(self.trace)
            rows = t[i]['trips']
            rows[0].extend(rows.pop(1))
            self.assertEqual(self.check(t), 'FINDING')
            t = copy.deepcopy(self.trace)
            t[i]['trips'][2].pop()
            self.assertEqual(self.check(t), 'FINDING')

    def test_unmeasured_context_or_wrong_input(self):
        self.assertEqual(self.check(complete=False), 'UNMEASURED')
        self.assertEqual(self.check(context_verified=False), 'UNMEASURED')
        for i, field in ((1, 'boundary'), (3, 'added_ids'), (4, 'fixture_sha256'), (5, 'executed')):
            t = copy.deepcopy(self.trace)
            t[i].pop(field)
            self.assertEqual(self.check(t), 'UNMEASURED')

    def test_repin_wrong_plan_rejected(self):
        self.plan['after_sha256'] = '0'*64
        with self.assertRaises(ValueError):
            self.check()
