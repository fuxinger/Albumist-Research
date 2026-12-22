import json
from hashlib import sha256
import unittest
import generator_g10_dst as g
import rm5_eligibility_witness as base


class ClockWitness(unittest.TestCase):
    def test_both_worlds(self):
        for variant in ('spring', 'fall'):
            raw, side = g.build('a'*40, variant)
            self.assertEqual(g.verify(raw, side), 10)
            self.assertEqual((raw, side), g.build('a'*40, variant))

    def test_spring_gap(self):
        _, s = g.build('a'*40, 'spring')
        self.assertEqual(s['events'][4]['wall'], '2024-03-31T01:59:00')
        self.assertEqual(s['events'][5]['wall'], '2024-03-31T03:00:00')
        self.assertFalse(any('T02:' in e['wall'] for e in s['events']))

    def test_fall_distinct_instants(self):
        _, s = g.build('a'*40, 'fall')
        a, b = s['events'][2], s['events'][7]
        self.assertEqual(a['wall'], b['wall'])
        self.assertNotEqual(a['utc'], b['utc'])
        self.assertEqual((a['fold'], b['fold']), (0, 1))
        self.assertNotEqual(a['capture_id'], b['capture_id'])

    def test_repin_wrong_offset(self):
        raw, s = g.build('a'*40, 'fall')
        f = json.loads(raw)
        f['assets'][7]['offset_minutes'] = 120
        raw = base.canonical(f)
        s['fixture_sha256'] = sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            g.verify(raw, s)

    def test_missing_and_duplicate_events(self):
        for mutation in ('missing', 'duplicate', 'fold'):
            raw, s = g.build('a'*40, 'fall')
            if mutation == 'missing':
                s['events'].pop()
            elif mutation == 'duplicate':
                s['events'][7] = s['events'][2].copy()
            else:
                s['events'][7]['fold'] = 0
            with self.assertRaises(ValueError):
                g.verify(raw, s)

    def test_wrong_wall(self):
        raw, s = g.build('a'*40, 'spring')
        s['events'][5]['wall'] = '2024-03-31T02:00:00'
        with self.assertRaises(ValueError):
            g.verify(raw, s)


if __name__ == '__main__':
    unittest.main()
