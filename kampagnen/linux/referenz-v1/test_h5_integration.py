"""Check both independent H5 rules and v1 general reference against identical fixture bytes."""
import json
import unittest
from pathlib import Path
from h5_z223_z228 import grid, expectation, result
from reference import reference, load, compare

class H5Integration(unittest.TestCase):
    def check_fixture(self, raw):
        d=load(raw); e=expectation(d); r=reference(raw)
        self.assertEqual({frozenset(x['members']) for x in r['trips']},{frozenset(x) for x in e['trips']})
        for members in e['forbidden']:
            self.assertTrue(any(c['kind']=='trip_forbidden' and set(members)<=set(c['members']) for c in r['constraints']))
        if e['city']:
            self.assertTrue(any(c['key']==e['city'] and set(e['city_members'])<=set(c['members']) for c in r['city_albums']))
        if e['question'] in ('REQUIRED_BY_E30_53','R1_PENDING_LT28_DAY_SPAN'):
            self.assertTrue(r['questions'])  # R1 provisional, not an accepted new product rule
        if e['trips'] and e['separators']<len(e['trips'])-1:
            self.assertIn('R3_TRIP_SEPARATION_NOT_OBSERVED',r['unknowns'])
    def test_grid(self):
        for name,d in grid():
            with self.subTest(name=name):self.check_fixture(json.dumps(d,sort_keys=True).encode())
    def test_original_six(self):
        root=Path(__file__).resolve().parents[2]/'referenz-v1-swift'/'beispiele'
        for i in range(6):
            with self.subTest(i=i):self.check_fixture((root/f'z207-stratified-{i}.library.json').read_bytes())

    def test_targeted_projection_comparator(self):
        for name,d in grid():
            with self.subTest(name=name):
                raw=json.dumps(d,sort_keys=True).encode(); e=result(load(raw),raw)
                observed=dict(e,producer='swift',constraints=[],unknowns=[])
                self.assertEqual(compare(raw,json.dumps(observed).encode(),expected=e)['findings'],[])
                if e['trips']:
                    observed['trips']=[]
                    self.assertTrue(compare(raw,json.dumps(observed).encode(),expected=e)['findings'])
                elif e['city_albums']:
                    observed['city_albums']=[]
                    self.assertTrue(compare(raw,json.dumps(observed).encode(),expected=e)['findings'])

if __name__=='__main__':unittest.main()
