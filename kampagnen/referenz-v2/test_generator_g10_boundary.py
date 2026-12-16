import json
from hashlib import sha256
import unittest
import generator_g10_boundary as g
import rm5_eligibility_witness as base


class Boundary(unittest.TestCase):
    def test_four_worlds(self):
        for variant in ('resolved', 'unknown'):
            for order in ('forward', 'reverse'):
                raw, side = g.build('a'*40, variant, order)
                self.assertEqual(g.verify(raw, side), dict(trip_assets=10, physical_points=3,
                    unknown=2 if variant=='unknown' else 0))
                self.assertEqual((raw, side), g.build('a'*40, variant, order))

    def test_order_pairs(self):
        for variant in ('resolved', 'unknown'):
            a = g.build('a'*40, variant, 'forward')
            b = g.build('a'*40, variant, 'reverse')
            self.assertNotEqual(a[0], b[0])
            self.assertTrue(g.verify_pair(a,b))

    def test_changed_lookup_not_order_pair(self):
        a = g.build('a'*40, 'resolved', 'forward')
        b = g.build('a'*40, 'unknown', 'reverse')
        with self.assertRaises(ValueError):
            g.verify_pair(a,b)
        with self.assertRaises(ValueError):
            g.verify_pair(a,a)

    def test_independent_physical_identity(self):
        _, s = g.build('a'*40,'resolved','forward')
        self.assertNotEqual(s['point_microdegrees']['s-west'], s['point_microdegrees']['s-edge'])
        self.assertEqual(s['lookup']['s-west']['country'],s['lookup']['s-edge']['country'])
        self.assertNotEqual(s['lookup']['s-west']['country'],s['lookup']['s-east']['country'])

    def test_repin_wrong_label(self):
        raw,s = g.build('a'*40,'unknown','forward')
        f = json.loads(raw)
        f['assets'][2]['location']['country'] = 's-west-land'
        raw=base.canonical(f); s['fixture_sha256']=sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            g.verify(raw,s)

    def test_alias_and_missing_event(self):
        for mutation in ('alias', 'missing', 'duplicate', 'lookup'):
            raw,s = g.build('a'*40,'unknown','forward')
            if mutation=='alias': s['events'][1]['physical_place']='s-west'
            elif mutation=='missing': s['events'].pop()
            elif mutation=='duplicate': s['events'][1]=s['events'][0].copy()
            else: s['lookup']['s-edge']['country']='s-west-land'
            with self.assertRaises(ValueError):
                g.verify(raw,s)


if __name__ == '__main__':
    unittest.main()
