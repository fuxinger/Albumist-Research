"""Independent input-side burst counts and targeted r2 controls."""
import unittest
from collections import defaultdict
from datetime import datetime,timedelta
import generator_r2 as g
import verify_r2 as v


def count_from_observations(library,observed,members):
    if observed['library_sha256']!=g.sha(g.canonical(library)):
        raise ValueError('input pin')
    assets={a['id']:a for a in library['assets']}; ids=observed['burst_ids']
    if set(ids)!=set(assets) or not set(members)<=assets.keys():raise ValueError('coverage')
    keys=set()
    for k in members:
        a=assets[k];b=ids[k]
        if b is not None and (not isinstance(b,str) or not b.startswith('s-b')):raise ValueError('burst id')
        if a['location'] and a['captured_at'] and not (a['ignored'] or a['excluded']) and a['kind']=='photo' and not a['subtypes']:
            keys.add(('burst',b) if b is not None else ('single',k))
    return len(keys)


class R2Tests(unittest.TestCase):
    def test_exact_thresholds(self):
        for seed,n,decision,raw_n in [(0,4,'no_own_trip',6),(10,5,'own_trip',5)]:
            d,t=g.generate(seed,v.SPEC);o=g.observations(d,t);x=t['expected'][0]
            self.assertEqual(len(x['required_clean_members']),raw_n)
            self.assertEqual(count_from_observations(d,o,x['required_clean_members']),n)
            self.assertEqual(x['decision'],decision)
    def test_independent_observed_counts(self):
        for seed in range(20):
            d,t=g.generate(seed,v.SPEC);o=g.observations(d,t)
            for x in t['expected']:
                self.assertEqual(count_from_observations(d,o,x['required_clean_members']),x['independent_gps'])
    def test_bad_observations(self):
        d,t=g.generate(0,v.SPEC);x=t['expected'][0]
        for kind in ('missing','hash','bad_id'):
            o=g.observations(d,t)
            if kind=='missing':o['burst_ids'].pop(next(iter(o['burst_ids'])))
            elif kind=='hash':o['library_sha256']='bad'
            else:o['burst_ids'][x['required_clean_members'][0]]=3
            with self.assertRaises(ValueError):count_from_observations(d,o,x['required_clean_members'])
    def test_utc_shift_and_night(self):
        d,t=g.generate(8,v.SPEC);r=v.check_truth(d,t)
        self.assertGreater(r['night_assets'],0);self.assertGreater(r['utc_day_shift'],0)
    def test_variation_close_trips(self):
        fingerprints=set();close=0
        for seed in range(5,100,10):
            d,t=g.generate(seed,v.SPEC);r=v.check_truth(d,t);close+=r['close_trips']
            fingerprints.add(tuple((e['end'],e['start'],e['destination']['city']) for e in t['episodes']))
        self.assertGreater(len(fingerprints),1);self.assertGreater(close,0)
    def test_determinism(self):
        for seed in (0,10,5,8):
            d,t=g.generate(seed,v.SPEC);a,b=g.generate(seed,v.SPEC)
            self.assertEqual(g.canonical(d),g.canonical(a));self.assertEqual(g.canonical(t),g.canonical(b));self.assertEqual(g.canonical(g.observations(d,t)),g.canonical(g.observations(a,b)))
if __name__=='__main__':unittest.main()
