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

    def test_m01_m02_native_core_not_proposal(self):
        context=dict(truth_independent=True,independent_shots=True,travel_feasible=True,core_config_five=True,home_confirmed=True)
        r=isolated(4);a=obs(r,core=[],trip_proposals=[])
        self.assertEqual(p.core_minimum_witness(r,a,app=APP,context=context)['status'],'PASS')
        a['core_trips']=[p.ref.load(r)['truth']['episodes'][0]['members']]
        # Proposal stays empty even if the core incorrectly recognizes four shots.
        self.assertEqual(p.core_minimum_witness(r,a,app=APP,context=context)['findings'],['CORE_FOUR_FIVE_BOUNDARY'])
        s=isolated(5);self.assertEqual(p.core_minimum_witness(s,obs(s),app=APP,context=context)['status'],'PASS')
        self.assertEqual(p.core_minimum_witness(s,obs(s,core=[],trip_proposals=[]),app=APP,context=context)['status'],'FINDING')
        self.assertEqual(p.core_minimum_witness(s,obs(s),app=APP,context=dict(context,core_config_five=False))['status'],'UNMEASURED')

    def test_m09_four_visits_cross_calendar_year(self):
        r=isolated(10);d=p.ref.load(r);old=d['truth']['episodes'][0];old_assets=[a for a in d['assets'] if a['id'] in old['members']];home=copy.deepcopy(d['assets'][0]);d['assets']=[];d['truth']['episodes']=[];d['truth']['home_assets']=[];d['truth']['confirmed_home_assets']=[]
        for i in range(4):
            start=p.ref.day('2024-12-01')+timedelta(days=12*i)
            e=copy.deepcopy(old);e.update(id='s-visit%d'%i,members=[],start=start.isoformat(),end=(start+timedelta(days=3)).isoformat())
            for j,a in enumerate(old_assets):
                b=copy.deepcopy(a);b['id']='s-visit%d-%d'%(i,j);day=start+timedelta(days=0 if j<5 else 3);b['captured_at']=day.isoformat()+'T12:%02d:00Z'%j
                d['assets'].append(b);e['members'].append(b['id'])
            d['truth']['episodes'].append(e)
            h=copy.deepcopy(home);h['id']='s-h%d'%i;h['captured_at']=(start+timedelta(days=6)).isoformat()+'T12:00:00Z';d['assets'].append(h);d['truth']['home_assets'].append(h['id']);d['truth']['confirmed_home_assets'].append(h['id'])
        r=p.canonical(d);b=p.ref.reference(r);self.assertTrue(b['questions']);b.update(producer='swift',constraints=[],unknowns=[])
        o=dict(schema='a148-observation/2',data_class='synthetic',app_commit=APP,base=b,trip_details=None,question_details=None,country_folders=None,ring_ids=None)
        self.assertNotIn('V1:E30-53',v.compare(r,o,expected_app_commit=APP)['findings'])
        # Calendar-year-only mutant would see three visits in 2024 and one in 2025.
        b['questions']=[];self.assertIn('V1:E30-53',v.compare(r,o,expected_app_commit=APP)['findings'])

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
