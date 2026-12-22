"""Historical original Swift export transport/replay, no new native run."""
import copy
from hashlib import sha1
import os
from pathlib import Path
import unittest
import aggregate as a
import contract_v2 as v
import detail_pairs as p
import reference as ref

APP='4aaf9847f964f9c07fed11130d91f83a61e4b55f'
# Harness pin in this test is a synthetic label, not a build attestation.
COMP='b'*40


def read_pinned(path,pin):
    raw=Path(path).read_bytes()
    if sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()!=pin:
        raise ValueError('historical fixture/result pin mismatch')
    return raw


class NativeBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Required environment; never silently skip the integration proof.
        cls.raw=read_pinned(os.environ['A148_ORIGINAL_LIBRARY'],'83c889a1afaa6795ad9c1dacb7a3d0839c0de199')
        base=ref.strict_json(read_pinned(os.environ['A148_ORIGINAL_RESULT'],'7a875b39275e904e74bf18cf5f56f645b3aaec0b'))
        cls.obs=dict(schema='a148-observation/2',data_class='synthetic',app_commit=APP,base=base,trip_details=None,question_details=None,country_folders=None,ring_ids=None)

    def test_original_diff_aggregates(self):
        d=v.compare(self.raw,self.obs,expected_app_commit=APP)
        self.assertEqual(d['seed'],'2');self.assertEqual(d['findings'],{'V1:E30-50':3})
        self.assertEqual(d['checks'],18);self.assertEqual(d['status'],'FINDING')
        self.assertIn('DESTINATION_TITLE_NOT_MEASURED',d['unknown'])
        plan=dict(schema='a148-block-plan/1',data_class='synthetic',app_commit=APP,comparison_commit=COMP,cases=[dict(seed=d['seed'],fixture_sha256=d['fixture_sha256'],truth_canonical_sha256=None)])
        out=a.aggregate(a.canonical(plan),[a.canonical(d)],comparison_commit=COMP)
        self.assertTrue(out['transport_complete']);self.assertEqual(out['findings'],d['findings']);self.assertEqual(out['unknown'],d['unknown'])

    def test_pair_replay_not_native_permutation(self):
        # Identical historical observation replay checks the real wrapper only.
        r=p.pair(self.raw,self.raw,self.obs,self.obs,mode='R-M2',expected_app_commit=APP,context=dict(same_run_context=True))
        self.assertEqual(r['base']['status'],'PASS');self.assertEqual(r['details']['status'],'UNMEASURED')
        self.assertEqual(r['seed_diff_statuses'],['FINDING','FINDING'])
        self.assertEqual(r['observation_canonical_sha256'][0],r['observation_canonical_sha256'][1])

    def test_pair_history_unproven(self):
        r=p.pair(self.raw,self.raw,self.obs,self.obs,mode='R-M3',expected_app_commit=APP,context=dict(same_final_state=True,quiescent=True,controlled_history=True,lookup_cooldown_complete=False))
        self.assertEqual(r['base']['status'],'UNMEASURED');self.assertEqual(r['details']['status'],'UNMEASURED')

    def test_pair_negative_control(self):
        b=copy.deepcopy(self.obs);b['base']['counts']['trip_count']=1
        r=p.pair(self.raw,self.raw,self.obs,b,mode='R-M2',expected_app_commit=APP,context=dict(same_run_context=True))
        self.assertEqual(r['base']['status'],'FINDING');self.assertNotEqual(*r['observation_canonical_sha256'])

    def test_pair_mixed_pin_rejected(self):
        b=copy.deepcopy(self.obs);b['app_commit']='f'*40
        with self.assertRaises(ValueError):p.pair(self.raw,self.raw,self.obs,b,mode='R-M2',expected_app_commit=APP,context=dict(same_run_context=True))


if __name__=='__main__':unittest.main()
