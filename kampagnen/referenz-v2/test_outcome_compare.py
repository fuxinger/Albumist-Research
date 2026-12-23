import copy
import unittest
import outcome_compare as o
from lifecycle_compare import canonical,digest

APP='a'*40;COMP='b'*40;FINAL='c'*64

def sample(mode='repeat'):
    p=dict(schema='a148-outcome-plan/1',data_class='synthetic',app_commit=APP,final_input_sha256=FINAL,asset_ids=['a','b','c'],mode=mode)
    details=dict(reliability='likely',reasons=[{'count':2}],date_range=[1,2],place_keys=['s-place'],cover='a',sensitive=False,requires_name=False,made_of_trips=None)
    row=dict(id='p1',kind='trip',title='Trip',folder=['Trips','Country'],members=['a','b'],optional=['c'],details=details)
    s=dict(open=[row],dismissed=[],withheld=[],standins=[dict(suggestion='p1',area='places',reason='placeOfTrip',members=['c'],dropped=None)],matches=[dict(proposal='p1',content={'status':'extendable','best':{'album_id':'album1'},'alternatives':[],'same_name_albums':[],'reasons':[]})])
    a=dict(schema='a148-outcome-observation/1',data_class='synthetic',app_commit=APP,final_input_sha256=FINAL,plan_sha256=digest(canonical(p)),snapshot=s)
    return p,a,copy.deepcopy(a)

def run(p,a,b,**overrides):
    plan,left,right=map(canonical,(p,a,b));c=dict(schema='a148-outcome-context/1',data_class='synthetic',plan_sha256=digest(plan),left_sha256=digest(left),right_sha256=digest(right),evidence_kind='test_double',flags=dict.fromkeys(o.FLAGS,True));c.update(overrides)
    return o.compare(plan,left,right,canonical(c),expected_plan_sha256=digest(plan),comparison_commit=COMP)

class Outcomes(unittest.TestCase):
    def test_equal_and_permuted_sets(self):
        for mode in o.MODES:
            p,a,b=sample(mode);b['snapshot']['open'][0]['members'].reverse();self.assertEqual(run(p,a,b)['status'],'PASS')

    def test_same_id_changed_content(self):
        for field,value in [('title','wrong'),('folder',[]),('members',['a']),('optional',[])]:
            p,a,b=sample();b['snapshot']['open'][0][field]=value;self.assertIn('F5_OPEN',run(p,a,b)['findings'])

    def test_full_details_and_matching(self):
        for field,value in [('cover','b'),('date_range',[1,3]),('reasons',[{'count':3}])]:
            p,a,b=sample();b['snapshot']['open'][0]['details'][field]=value;self.assertIn('F5_OPEN',run(p,a,b)['findings'])
        p,a,b=sample();b['snapshot']['matches'][0]['content']['best']={'album_id':'other'};self.assertIn('F5_MATCHES',run(p,a,b)['findings'])

    def test_standin_missing_and_outside(self):
        p,a,b=sample();b['snapshot']['standins'][0]['suggestion']='missing';self.assertIn('F7_TARGET_ABSENT',run(p,a,b)['findings'])
        p,a,b=sample();b['snapshot']['open'][0]['optional']=[];self.assertIn('F7_PHOTOS_NOT_IN_TARGET',run(p,a,b)['findings'])

    def test_all_three_buckets_are_valid_targets(self):
        for k in ('dismissed','withheld'):
            p,a,b=sample()
            for x in (a,b):x['snapshot'][k]=x['snapshot']['open'];x['snapshot']['open']=[]
            self.assertEqual(run(p,a,b)['status'],'PASS')
        p,a,b=sample();b['snapshot']['withheld']=b['snapshot']['open'];b['snapshot']['open']=[];self.assertIn('F5_WITHHELD',run(p,a,b)['findings'])

    def test_history_id_remapping_and_timezone_strict(self):
        for mode in ('append','delete','resume','permutation','timezone'):
            p,a,b=sample(mode);b['snapshot']['open'][0]['id']='p2';b['snapshot']['standins'][0]['suggestion']='p2';b['snapshot']['matches'][0]['proposal']='p2'
            self.assertEqual(run(p,a,b)['status'],'FINDING' if mode=='timezone' else 'PASS')

    def test_deleted_asset_still_in_proposal(self):
        p,a,b=sample('delete');b['snapshot']['open'][0]['members'].append('deleted');self.assertIn('F9_FOREIGN_ASSETS_RIGHT',run(p,a,b)['findings'])

    def test_cooldown_and_missing_fields(self):
        p,a,b=sample('resume');f=dict.fromkeys(o.FLAGS,True);f['cooldown_complete']=False;b['snapshot']['open'][0]['title']='different';r=run(p,a,b,flags=f);self.assertEqual((r['status'],r['checks']),('UNMEASURED',0))
        p,a,b=sample();b['snapshot']['open'][0]['details']=None;self.assertEqual(run(p,a,b)['status'],'UNMEASURED')
        p,a,b=sample();b['snapshot']['withheld']=None;self.assertEqual(run(p,a,b)['status'],'UNMEASURED')

    def test_unresolved_dropped_id_not_invented(self):
        p,a,b=sample('append');b['snapshot']['standins'][0]['dropped']='unknown-trip';self.assertIn('F9_STANDINS_UNMEASURED',run(p,a,b)['unknown'])

    def test_reject_incomplete_detail_match_payload(self):
        p,a,b=sample();b['snapshot']['open'][0]['details']['date_range']=[2,1]
        with self.assertRaises(ValueError):run(p,a,b)
        p,a,b=sample();b['snapshot']['matches'][0]['content']={}
        with self.assertRaises(ValueError):run(p,a,b)

    def test_reject_duplicate_and_unbound(self):
        p,a,b=sample();b['snapshot']['dismissed']=b['snapshot']['open'].copy()
        with self.assertRaises(ValueError):run(p,a,b)
        p,a,b=sample();b['plan_sha256']='d'*64
        with self.assertRaises(ValueError):run(p,a,b)
        p,a,b=sample()
        with self.assertRaises(ValueError):run(p,a,b,right_sha256='e'*64)


class CityOfTrips(unittest.TestCase):
    """E30-91 F-30: the city album of two trips is an extra, no open proposal."""
    def world(self,trips,made=True,bucket='open',mode='repeat',trip='trip',city='placeCollection(locality(s-rom))'):
        p,x,_=sample(mode);row=x['snapshot']['open'][0];rows=[dict(copy.deepcopy(row),id='t%d'%i,kind=trip,members=m,optional=[]) for i,m in enumerate(trips)]
        city=dict(copy.deepcopy(row),id='city',kind=city,members=['a','b'],optional=[]);city['details']['made_of_trips']=made
        x['snapshot'].update(open=rows,standins=[],matches=[]);x['snapshot'][bucket]=x['snapshot'][bucket]+[city];return run(p,x,copy.deepcopy(x))

    def test_open_is_wrong_withheld_is_right(self):
        self.assertEqual(self.world([['a'],['b']],bucket='withheld')['status'],'PASS')
        self.assertEqual(self.world([['a'],['b']])['findings'],dict(F30_CITY_OF_TWO_TRIPS_OPEN_LEFT=1,F30_CITY_OF_TWO_TRIPS_OPEN_RIGHT=1))
        self.assertEqual(self.world([['a'],['c']])['status'],'PASS')  # holds a photo of no trip
        self.assertEqual(self.world([['a','b']])['status'],'PASS')  # one trip: no wording

    def test_three_trips_have_no_wording(self):
        r=self.world([['a'],['b'],['a','b']]);self.assertEqual((r['status'],r['findings']),('UNMEASURED',{}))
        self.assertIn('F30_CITY_OF_MORE_TRIPS_LEFT',r['unknown'])

    def test_the_photos_decide_not_the_label_of_the_app(self):
        for made in (False,None):self.assertEqual(self.world([['a'],['b']],made=made)['findings'],dict(F30_CITY_OF_TWO_TRIPS_OPEN_LEFT=1,F30_CITY_OF_TWO_TRIPS_OPEN_RIGHT=1))

    def test_the_spelling_of_the_real_export(self):
        # Copied from an export of the App: kinds are JSON there. Until 22.12.2026 neither was recognised and F-30 passed unseen.
        trip,level='{"trip":{}}','{"placeCollection":{"_0":%d}}'
        self.assertEqual(self.world([['a'],['b']],trip=trip,city=level%4)['findings'],dict(F30_CITY_OF_TWO_TRIPS_OPEN_LEFT=1,F30_CITY_OF_TWO_TRIPS_OPEN_RIGHT=1))
        self.assertEqual(self.world([['a'],['b']],trip=trip,city=level%2)['status'],'PASS')  # a region: no wording

    def test_an_unknown_spelling_is_not_a_pass(self):
        for kind in ('{"journey":{}}','{"placeCollection":{}}','journey','[]','{}'):
            r=self.world([['a'],['b']],trip=kind);self.assertEqual((r['status'],r['findings']),('UNMEASURED',{}),kind)
            self.assertIn('F30_CITY_OF_TWO_TRIPS_OPEN_LEFT_UNMEASURED',r['unknown'])

if __name__=='__main__':unittest.main()
