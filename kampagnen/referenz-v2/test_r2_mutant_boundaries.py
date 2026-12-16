"""Independent exact four/five and local-date mutation witnesses; no Swift mutation run."""
import copy
from datetime import timedelta
from hashlib import sha256
import unittest
import contract_v2 as v
import properties_r2 as p
from test_properties_r2 import fixture, obs, APP, EXACT


def isolated(n):
    d=p.ref.load(fixture()); e=d['truth']['episodes'][0]; m=e['members']; example=next(a for a in d['assets'] if a['id']==m[0]); first=p.ref.timestamp(example['captured_at'])
    d['assets']=[a for a in d['assets'] if a['id'] in d['truth']['home_assets']]
    e['members']=[]; d['truth']['episodes']=[e]
    for i in range(n):
        a=copy.deepcopy(example); a['id']='s-test-%d'%i
        # All are independently planned captures, first/last local dates are witnessed.
        t=first+timedelta(days=i//5,minutes=i*5)
        a['captured_at']=t.isoformat().replace('+00:00','Z');a['offset_minutes']=120
        d['assets'].append(a);e['members'].append(a['id'])
    p.episode_bounds(d);return p.canonical(d)


class Boundaries(unittest.TestCase):
    def test_m01_four_five(self):
        r=isolated(4);a=obs(r,trip_proposals=[])
        self.assertEqual(p.rm7(r,a,app=APP,context=EXACT)['status'],'PASS')
        a=obs(r);self.assertEqual(p.rm7(r,a,app=APP,context=EXACT)['findings'],['OWN_PROPOSAL_BELOW_FIVE'])
        s=isolated(5);self.assertEqual(p.rm7(s,obs(s),app=APP,context=EXACT)['status'],'PASS')
        self.assertEqual(p.rm7(s,obs(s,trip_proposals=[]),app=APP,context=EXACT)['status'],'FINDING')

    def test_m05_both_local_edges(self):
        r=isolated(10); d=p.ref.load(r);e=d['truth']['episodes'][0]
        self.assertNotEqual(p.ref.timestamp(next(a for a in d['assets'] if a['id']==e['members'][0])['captured_at']).date().isoformat(),e['start'])
        # Independent truth sets the observation test double; the real comparator checks it.
        b=p.ref.reference(r);b.update(producer='swift',constraints=[],unknowns=[])
        self.assertEqual(len(b['trips']),1)
        o=dict(schema='a148-observation/2',data_class='synthetic',app_commit=APP,base=b,trip_details=None,question_details=None,country_folders=None,ring_ids=None)
        good=v.compare(r,o,expected_app_commit=APP);self.assertNotIn('V2_LOCAL_BOUNDARY',good['findings'])
        for k,delta in [('start',-1),('end',1)]:
            a=copy.deepcopy(o);a['base']['trips'][0][k]=(p.ref.day(e[k])+timedelta(days=delta)).isoformat()
            self.assertEqual(v.compare(r,a,expected_app_commit=APP)['findings']['V2_LOCAL_BOUNDARY'],1)
        a=copy.deepcopy(o);a['base']['trips'][0]['end']=None
        x=v.compare(r,a,expected_app_commit=APP);self.assertNotIn('V2_LOCAL_BOUNDARY',x['findings']);self.assertIn('BOUNDARY_NOT_MEASURED',x['unknown'])


if __name__=='__main__':unittest.main()
