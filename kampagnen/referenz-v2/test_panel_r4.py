import unittest
import panel_r4 as p
from contract_v2 import canonical
from hashlib import sha256

PINS=dict(app_commit='a'*40,generator_blob='b'*40,spec_blob='c'*40)

def pair(c):return p.generate(c,**PINS)

class Panel(unittest.TestCase):
    def test_all_cases_reproducible(self):
        hashes=set()
        for c in p.CASES:
            raw,side=pair(c);self.assertEqual((raw,side),pair(c));x=p.verify(raw,side)
            self.assertEqual(x['case'],c);self.assertNotEqual(x['travel'],'INVALID_GENERATOR')
            hashes.add(sha256(raw).hexdigest())
        self.assertEqual(len(hashes),len(p.CASES))

    def test_sparse_home_both_modes(self):
        for c in ('sparse-home','sparse-home-confirmed'):
            raw,s=pair(c);d=p.ref.load(raw);self.assertEqual(len(d['truth']['home_assets']),6)
            self.assertEqual(len(d['truth']['confirmed_home_assets']),0 if c=='sparse-home' else 6)
            self.assertEqual(sum(len(e['members']) for e in d['truth']['episodes']),180)

    def test_unnamed_and_gap(self):
        for c,n in [('unnamed-three',3),('gap-three',1),('gap-home',2),('gap-four',2)]:
            raw,s=pair(c);self.assertEqual(len(p.ref.strict_json(s)['expected_trip_proposals']),n)

    def test_rule_worlds_reject_the_opposite_answer(self):
        for c in p.CASES[18:]:
            raw,s=pair(c);t=p.ref.strict_json(s);want=t['expected_trip_proposals']
            wrong=[] if want else [[k for k in t['events'] if t['events'][k]['role']!='home'][:5]]
            for bad in (wrong,[sum(want,[])] if len(want)>1 else [want[0][:5],want[0][5:]] if want and len(want[0])>5 else wrong):
                with self.subTest(case=c),self.assertRaises(ValueError):p.verify(raw,canonical(dict(t,expected_trip_proposals=bad)))

    def test_rule_condition_is_part_of_the_world(self):
        # The same answer on a world that misses the condition of its rule is refused.
        raw,s=pair('home-before-departure');d=p.ref.load(raw);t=p.ref.strict_json(s)
        k=next(a for a in d['assets'] if a['captured_at']=='2024-02-03T04:00:00Z');k['captured_at']='2024-02-02T20:00:00Z'
        bad=canonical(d);t['library_sha256']=sha256(bad).hexdigest()
        with self.assertRaises(ValueError):p.verify(bad,canonical(t))
        raw,s=pair('near-pause');t=dict(p.ref.strict_json(s),case='near-pause-short')
        with self.assertRaises(ValueError):p.verify(raw,canonical(t))

    def test_mutated_truth_rejected(self):
        raw,s=pair('unnamed-three');t=p.ref.strict_json(s);t['expected_trip_proposals']=[sum(t['expected_trip_proposals'],[])]
        with self.assertRaises(ValueError):p.verify(raw,canonical(t))
        t=p.ref.strict_json(s);t['assignment'][next(iter(t['assignment']))]['place']='s-other'
        with self.assertRaises(ValueError):p.verify(raw,canonical(t))
        t=p.ref.strict_json(s);t['library_sha256']='0'*64
        with self.assertRaises(ValueError):p.verify(raw,canonical(t))

    def test_dst_offsets_not_interchangeable(self):
        for c in ('dst-spring','dst-fall'):
            raw,s=pair(c);d=p.ref.load(raw);t=p.ref.strict_json(s)
            for a in d['assets']:
                if a['id'] in d['truth']['episodes'][0]['members']:a['offset_minutes']=180-a['offset_minutes']
            bad=canonical(d);t['library_sha256']=sha256(bad).hexdigest()
            with self.assertRaises(ValueError):p.verify(bad,canonical(t))

    def test_core_not_proposal(self):
        for c,n in [('four',0),('five',1)]:
            t=p.ref.strict_json(pair(c)[1]);self.assertEqual(len(t['expected_core_trips']),n);self.assertEqual(len(t['expected_trip_proposals']),n)
        # Where the rule speaks about the album only, the core trip keeps its own expectation.
        t=p.ref.strict_json(pair('home-airport')[1]);self.assertEqual([len(t[k][0]) for k in ('expected_core_trips','expected_trip_proposals')],[15,19])
        self.assertIsNone(p.ref.strict_json(pair('commute')[1])['expected_core_trips'])

    def test_shared_actor_not_home(self):
        raw,s=pair('multi-target');t=p.ref.strict_json(s);k=next(k for k,v in t['events'].items() if v['role']=='shared')
        self.assertNotIn(k,p.ref.load(raw)['truth']['home_assets']);t['assignment'][k]['actor']='s-owner'
        with self.assertRaises(ValueError):p.verify(raw,canonical(t))

    def test_large_and_empty(self):
        self.assertEqual(p.verify(*pair('large'))['assets'],10100);self.assertEqual(p.verify(*pair('empty'))['assets'],0)

    def test_action_plans_not_results(self):
        for c,n in [('answers',4),('albums',4),('lifecycle',6)]:
            raw,s=pair(c);self.assertEqual(p.verify(raw,s)['actions'],n);self.assertIsNone(p.ref.strict_json(s)['expected_trip_proposals'])

if __name__=='__main__':unittest.main()
