"""Independent coverage checks for the random planning and alternate capture policy."""
import unittest
from collections import defaultdict
import generator_r3 as g
import verify_r3 as v
from plan_r3 import plans_for, COUNTS

class Tests(unittest.TestCase):
    def test_plan_coverage(self):
        counts=defaultdict(set);gaps=defaultdict(set);dest=defaultdict(set);dur=defaultdict(set);close=0
        for seed in range(10000):
            p=seed%10;r=g.RNG(seed);r.below(4);home=[0]*g.N
            plans,actions=plans_for(r,p,seed,home)
            self.assertTrue(COUNTS[p][0]<=len(plans)<=COUNTS[p][1]);counts[p].add(len(plans))
            for i,e in enumerate(plans):
                self.assertEqual(e['id'],f's-e{i}');s=e['start'];end=s+e['days'];self.assertTrue(0<=s<end<=g.N);self.assertTrue(all(home[d]!=e['place'] for d in range(s,end)))
                dest[p].add(e['place']);dur[p].add(e['days'])
                if i:
                    old=plans[i-1];gap=s-(old['start']+old['days']);self.assertGreaterEqual(gap,1);gaps[p].add(gap);close+=gap==1
        for p,(lo,hi) in enumerate(COUNTS):
            self.assertEqual(counts[p],set(range(lo,hi+1)));self.assertGreater(len(gaps[p]),2);self.assertGreater(len(dest[p]),1);self.assertGreater(len(dur[p]),1)
        self.assertGreater(close,0)
    def test_threshold_interpretations(self):
        for seed,n,alt in [(0,4,4),(10,5,4)]:
            d,t=g.generate(seed,v.SPEC);x=t['expected'][0];v.check_truth(d,t)
            self.assertEqual((x['independent_gps'],x['alternative_grouped_capture']['independent_gps']),(n,alt));self.assertEqual(x['alternative_grouped_capture']['decision'],'no_own_trip')
            self.assertEqual(x['decision'],'own_trip' if n==5 else 'no_own_trip')
    def test_corrupted_alternative(self):
        d,t=g.generate(10,v.SPEC);t['expected'][0]['alternative_grouped_capture']['independent_gps']+=1
        with self.assertRaises(AssertionError):v.check_truth(d,t)
    def test_observations_do_not_leak_truth(self):
        d,t=g.generate(10,v.SPEC);o=g.observations(d,t)
        self.assertEqual(set(o),{'schema','library_sha256','burst_ids'});self.assertEqual(set(o['burst_ids']),{a['id'] for a in d['assets']})
        for ev in t['events']:
            if ev['capture_kind']=='rapid':self.assertTrue(all(o['burst_ids'][k] is None for k in ev['members']))
    def test_repeatability(self):
        for seed in (0,10,3,5,8):
            d,t=g.generate(seed,v.SPEC);a,b=g.generate(seed,v.SPEC)
            self.assertEqual(g.canonical(d),g.canonical(a));self.assertEqual(g.canonical(t),g.canonical(b));self.assertEqual(g.canonical(g.observations(d,t)),g.canonical(g.observations(a,b)))
if __name__=='__main__':unittest.main()
