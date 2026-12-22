import json
from hashlib import sha256
import unittest
import generator_g1_unnamed as g
import rm5_eligibility_witness as base


class Unnamed(unittest.TestCase):
    def setUp(self):
        self.raw, self.side = g.build('a'*40, 'unnamed')
        self.groups = [sorted(x) for x in g.verify(self.raw, self.side)]

    def compare(self, trips, cities, **flags):
        ctx = dict(context_verified=True, complete=True)
        ctx.update(flags)
        return g.compare(self.raw, self.side, trips, cities, **ctx)

    def test_three_separate_trips(self):
        self.assertEqual([len(x) for x in self.groups], [12, 12, 12])
        self.assertEqual(len(self.side['lookup']), 1)
        self.assertEqual(self.compare(self.groups, []), 'PASS')
        self.assertEqual(self.compare(list(reversed(self.groups)), []), 'PASS')

    def test_missing_merged_or_partial_trip(self):
        self.assertEqual(self.compare(self.groups[:2], []), 'FINDING')
        self.assertEqual(self.compare([sum(self.groups, [])], []), 'FINDING')
        self.assertEqual(self.compare([self.groups[0][1:], *self.groups[1:]], []), 'FINDING')

    def test_no_city_fallback(self):
        self.assertEqual(self.compare([], [sum(self.groups, [])]), 'FINDING')
        self.assertEqual(self.compare(self.groups, [self.groups[0]]), 'FINDING')

    def test_unknown_context(self):
        self.assertEqual(self.compare(self.groups, [], complete=False), 'UNMEASURED')
        self.assertEqual(self.compare(self.groups, [], context_verified=False), 'UNMEASURED')
        self.assertEqual(self.compare(None, []), 'UNMEASURED')

    def test_distinct_named_control(self):
        raw, side = g.build('a'*40, 'distinct-named')
        self.assertEqual(len(g.verify(raw, side)), 3)
        self.assertEqual(len({x['city'] for x in side['lookup'].values()}), 3)
        self.assertEqual(g.compare(raw, side, [], [], context_verified=True, complete=True), 'UNMEASURED')

    def test_repin_wrong_lookup(self):
        f = json.loads(self.raw)
        f['truth']['episodes'][0]['destination']['city'] = 's-fake'
        raw = base.canonical(f)
        self.side['fixture_sha256'] = sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            g.verify(raw, self.side)


if __name__ == '__main__':
    unittest.main()
