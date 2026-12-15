"""Synthetic negative and boundary controls for the A141 generator."""
import unittest
import generator as g
import verify as v

class GeneratorTests(unittest.TestCase):
    def test_rng_known(self):
        r=g.RNG(0)
        self.assertEqual([r.next() for _ in range(3)],[0xe220a8397b1dcdaf,0x6e789e6aa1b965f4,0x06c45d188009454f])
    def test_invalid_seed_and_pin(self):
        for seed in (-1,True,1<<64):
            with self.assertRaises(ValueError):g.generate(seed,v.SPEC)
        with self.assertRaises(ValueError):g.generate(0,'wrong')
    def test_4_5_independent(self):
        for seed,n,decision in [(0,4,'no_own_trip'),(10,5,'own_trip')]:
            d,t=g.generate(seed,v.SPEC);x=t['expected'][0];self.assertEqual((x['independent_gps'],x['decision']),(n,decision));v.check_truth(d,t)
    def test_routine_and_recurrence(self):
        d,t=g.generate(2,v.SPEC);self.assertEqual(sum(x['decision']=='routine_city' for x in t['expected']),3);self.assertEqual(sum(x['question']=='required' for x in t['expected']),4)
        d,t=g.generate(9,v.SPEC);self.assertEqual(sum(x['decision']=='routine_city' for x in t['expected']),4);self.assertEqual(sum(x['question']=='required' for x in t['expected']),4)
    def test_date_line(self):
        d,t=g.generate(3,v.SPEC);self.assertIn(840,{a['offset_minutes'] for a in d['assets']});self.assertIn(-600,{a['offset_minutes'] for a in d['assets']});v.check_truth(d,t)
    def test_move(self):
        d,t=g.generate(6,v.SPEC);self.assertEqual(len(t['home_intervals']),2);self.assertEqual([a['action'] for a in t['answer_events']],['travel','revoke']);self.assertFalse(d['truth']['home_cities']);self.assertEqual(len(t['state_expectations']),3)
    def test_determinism(self):
        for seed in (0,1,6,8,9):
            a,b=g.generate(seed,v.SPEC);c,d=g.generate(seed,v.SPEC);self.assertEqual(g.canonical(a),g.canonical(c));self.assertEqual(g.canonical(b),g.canonical(d))
    def test_mutated_truth(self):
        for mutation in ('wrong_count','duplicate_membership','missing_home_interval','wrong_question','wrong_place','wrong_episode_members'):
            with self.subTest(mutation=mutation):
                d,t=g.generate(2,v.SPEC)
                if mutation=='wrong_count':t['expected'][0]['independent_gps']+=1
                elif mutation=='duplicate_membership':t['events'][1]['members'].append(t['events'][0]['members'][0])
                elif mutation=='missing_home_interval':t['home_intervals'][0]['end']='2024-12-30'
                elif mutation=='wrong_question':t['expected'][0]['question']='not_required'
                elif mutation=='wrong_place':t['events'][0]['place']=5
                else:t['episodes'][0]['members'].pop()
                with self.assertRaises(AssertionError):v.check_truth(d,t)
    def test_mutated_asset(self):
        for mutation in ('wrong_offset','duplicate_asset','invalid_album_member'):
            with self.subTest(mutation=mutation):
                d,t=g.generate(1,v.SPEC)
                if mutation=='wrong_offset':d['assets'][0]['offset_minutes']+=60
                elif mutation=='duplicate_asset':d['assets'].append(d['assets'][0])
                else:d['albums'].append(dict(id='s-u999',owner='user',members=['s-unknown']))
                t['library_sha256']=g.sha(g.canonical(d))
                with self.assertRaises(AssertionError):v.check_truth(d,t)
if __name__=='__main__':unittest.main()
