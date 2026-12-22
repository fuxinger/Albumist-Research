import json
from hashlib import sha256
import unittest
import generator_g10_sparse_home as g
import rm5_eligibility_witness as base


class SparseHome(unittest.TestCase):
    def test_four_strata(self):
        for recurrence in (14,30):
            for blocks in (2,3):
                with self.subTest(recurrence=recurrence, blocks=blocks):
                    raw, side = g.build('a'*40, recurrence, blocks)
                    self.assertEqual(g.verify(raw,side), dict(home_photo_days=blocks,
                        away_photo_days=12,residence_days=109,visits=2))
                    self.assertEqual((raw,side), g.build('a'*40,recurrence,blocks))

    def test_photo_free_home_still_home(self):
        _, s = g.build('a'*40,14,2)
        self.assertEqual(s['intervals'][2]['physical_place'],'s-home')
        self.assertFalse(any(e['interval']=='s-stay-2' for e in s['events']))

    def test_spacing_is_visit_start_to_start(self):
        for recurrence in (14,30):
            _, s = g.build('a'*40,recurrence,3)
            self.assertEqual((g.date.fromisoformat(s['intervals'][3]['start'])-
                g.date.fromisoformat(s['intervals'][1]['start'])).days, recurrence)

    def test_repin_home_relabel_rejected(self):
        raw,s = g.build('a'*40,14,3)
        f=json.loads(raw)
        f['truth']['home_cities']=['s-away']
        raw=base.canonical(f); s['fixture_sha256']=sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            g.verify(raw,s)

    def test_timeline_and_event_mutations(self):
        for mutation in ('gap','place','missing','duplicate'):
            raw,s=g.build('a'*40,30,2)
            if mutation=='gap': s['intervals'][2]['start']='2024-01-22'
            elif mutation=='place': s['events'][0]['physical_place']='s-away'
            elif mutation=='missing': s['events'].pop()
            else: s['events'][1]=s['events'][0].copy()
            with self.assertRaises(ValueError):
                g.verify(raw,s)

    def test_bad_parameters(self):
        for recurrence,blocks in ((13,2),(14,1),(True,2),(14,True)):
            with self.assertRaises(ValueError):
                g.build('a'*40,recurrence,blocks)


if __name__ == '__main__':
    unittest.main()
