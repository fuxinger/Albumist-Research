import json
from hashlib import sha256
import unittest
import generator_g4_residence as g
import rm5_eligibility_witness as base


class Residence(unittest.TestCase):
    def test_three_worlds(self):
        for name, days in (('temporary-364',364), ('temporary-366',366), ('move',0)):
            with self.subTest(name=name):
                raw, side = g.build('a'*40, name)
                report = g.verify(raw, side)
                self.assertEqual(report['residence_days'], 1096)
                self.assertEqual(report['temporary_days'], days)
                self.assertEqual(report['app_expectation'], 'UNMEASURED')
                self.assertEqual((raw, side), g.build('a'*40, name))

    def test_return_vs_move(self):
        for name in ('temporary-364', 'temporary-366'):
            _, s = g.build('a'*40, name)
            self.assertEqual(s['intervals'][-1]['physical_place'], 's-old')
        _, s = g.build('a'*40, 'move')
        self.assertEqual(s['intervals'][-1]['physical_place'], 's-new')
        self.assertEqual(s['intervals'][-1]['role'], 'ordinary-home')

    def test_no_invented_confirmation(self):
        for name in g.DURATIONS:
            raw, _ = g.build('a'*40, name)
            t = json.loads(raw)['truth']
            self.assertEqual(t['home_cities'], [])
            self.assertIsNone(t['home_country'])
            self.assertEqual(t['confirmed_home_assets'], [])
            self.assertEqual(t['episodes'], [])

    def test_repin_relabel_rejected(self):
        raw,s = g.build('a'*40, 'move')
        f = json.loads(raw)
        f['truth']['home_assets'].pop()
        raw = base.canonical(f); s['fixture_sha256'] = sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            g.verify(raw,s)

    def test_mutated_timeline_and_events(self):
        for mutation in ('gap','place','missing','duplicate','pass'):
            raw,s = g.build('a'*40, 'temporary-366')
            if mutation == 'gap': s['intervals'][1]['start'] = '2022-06-02'
            elif mutation == 'place': s['events'][0]['physical_place'] = 's-new'
            elif mutation == 'missing': s['events'].pop()
            elif mutation == 'duplicate': s['events'][1] = s['events'][0].copy()
            else: s['app_expectation'] = 'PASS'
            with self.assertRaises(ValueError):
                g.verify(raw,s)

    def test_unknown_world(self):
        with self.assertRaises(ValueError):
            g.build('a'*40, 'unapproved')


if __name__ == '__main__':
    unittest.main()
