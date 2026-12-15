"""Independent hand-constructed cases; no Swift source or Swift results."""
import copy, json, unittest, hashlib, random
from datetime import date, timedelta
from reference import reference, compare, load, km, MAX_BYTES
from h5 import undo_projection, counter_diagnosis, MAX_INT

BASE=date(2024,1,1)

def raw(d):return (json.dumps(d,sort_keys=True,allow_nan=False)+'\n').encode()
def loc(city='s-X',lat=0,lon=0):return dict(lat=lat,lon=lon,city=city,country='s-C')
def fixture(*,months=False,cities=True,trips=True,main=('trips',),scope=None):
    return dict(schema='a137-library/1',data_class='synthetic',provenance=dict(seed='42',app_commit='a'*40,generator_blob='b'*40,fixture_blob='c'*40,profile='handwritten'),calendar='gregorian',settings=dict(scope_year=scope,trips=trips,cities=cities,months=months,home_album=False,main_areas=list(main)),assets=[],albums=[],truth=dict(home_assets=[],home_cities=['s-H'],home_country='s-C',confirmed_home_assets=[],episodes=[]))
def photo(d,day,location=None,*,offset=0,hour='12:00:00',kind='photo',subtypes=(),ignored=False,excluded=False):
    i='s-p'+str(len(d['assets']));day=BASE+timedelta(days=day) if type(day) is int else day
    d['assets'].append(dict(id=i,kind=kind,subtypes=list(subtypes),captured_at=None if day is None else day.isoformat()+'T'+hour+'Z',offset_minutes=offset,location=location,ignored=ignored,excluded=excluded));return i
def visit(d,start,duration,*,destination=None,purpose='vacation',answer='none',per_day=1):
    destination=destination or loc();m=[photo(d,start+i,destination) for i in range(duration) for _ in range(per_day)]
    d['truth']['episodes'].append(dict(id='s-e'+str(len(d['truth']['episodes'])),start=(BASE+timedelta(days=start)).isoformat(),end=(BASE+timedelta(days=start+duration-1)).isoformat(),destination=destination,members=m,purpose=purpose,answer=answer));return m
def home(d,start,confirmed=False):
    i=photo(d,start,loc('s-H',20,20));d['truth']['home_assets'].append(i)
    if confirmed:d['truth']['confirmed_home_assets'].append(i)
    return i

def observe(d,ref=None):
    r=copy.deepcopy(ref or reference(raw(d)));r['producer']='swift';r['constraints']=[];r['unknowns']=[];return r

def rules(r,kind):return [x for x in r['constraints'] if x['kind']==kind]

class TestReference(unittest.TestCase):
    def test_empty(self):
        r=reference(raw(fixture()));self.assertEqual(r['counts']['trip_count'],0);self.assertEqual(r['counts']['ring_total'],0)
    def test_two_vacations_sparse_home(self):
        d=fixture();home(d,5);home(d,200);a=visit(d,30,9);b=visit(d,210,9);r=reference(raw(d));self.assertEqual([x['members'] for x in r['trips']],[sorted(a),sorted(b)]);self.assertEqual(len(rules(r,'trip_contains')),2)
    def test_home_uncertain_vs_confirmed(self):
        d=fixture();a=home(d,0);b=home(d,10,True);r=reference(raw(d));self.assertEqual(rules(r,'trip_forbidden')[0]['members'],[b]);self.assertNotIn(a,rules(r,'trip_forbidden')[0]['members'])
    def test_two_weekends(self):
        d=fixture();visit(d,0,2);visit(d,30,2);self.assertEqual(len(reference(raw(d))['trips']),2)
    def test_three_short(self):
        d=fixture();m=visit(d,0,1)+visit(d,100,2)+visit(d,300,3);r=reference(raw(d));self.assertEqual(r['trips'],[]);self.assertEqual(r['city_albums'],[dict(key='s-X',members=sorted(m))])
    def test_four_short(self):
        d=fixture();[visit(d,x,2) for x in [0,100,200,300]];self.assertEqual(len(rules(reference(raw(d)),'trip_forbidden')),4)
    def test_mixed(self):
        d=fixture();[visit(d,x,n) for x,n in [(0,2),(100,9),(300,3)]];self.assertEqual(len(reference(raw(d))['trips']),3)
    def test_short_and_long(self):
        d=fixture();[visit(d,x,2) for x in [0,100,200]];v=visit(d,250,9);r=reference(raw(d));self.assertEqual(r['trips'][0]['members'],sorted(v));self.assertEqual(len(r['city_albums']),1)
    def test_time364_366(self):
        for last,expected in [(364,0),(366,3)]:
            with self.subTest(last=last):
                d=fixture();[visit(d,x,1) for x in [0,180,last]];self.assertEqual(len(reference(raw(d))['trips']),expected)
    def test_exact365_unresolved(self):
        d=fixture();[visit(d,x,1) for x in [0,180,365]];r=reference(raw(d));self.assertIn('E30-50_OR_53_WINDOW_DISTANCE_BOUNDARY',r['unknowns']);self.assertEqual(r['trips'],[]);self.assertEqual(r['city_albums'],[])
    def test_long_year_gap(self):
        d=fixture();[visit(d,x,2) for x in [0,1460,2920]];self.assertEqual(len(reference(raw(d))['trips']),3)
    def test_distance_six(self):
        d=fixture();visit(d,0,1);visit(d,100,1);visit(d,200,1,destination=loc('s-Y',0,0.054));self.assertEqual(len(reference(raw(d))['trips']),3)
    def test_chain_no_transitive(self):
        d=fixture();[visit(d,i*100,1,destination=loc(lon=i*0.036)) for i in range(3)];self.assertEqual(len(reference(raw(d))['trips']),3)
    def test_five_km_ambiguous(self):
        d=fixture();[visit(d,i*100,1,destination=loc(lon=0 if i<2 else 5/6371.0088*180/3.141592653589793)) for i in range(3)];self.assertIn('E30-50_OR_53_WINDOW_DISTANCE_BOUNDARY',reference(raw(d))['unknowns'])
    def test_dateline_distance(self):self.assertLess(km(loc(lon=179.99),loc(lon=-179.99)),3)
    def test_z207_strata(self):
        for n in (3,4,5,6,7,8,9,12):
            with self.subTest(n=n):
                d=fixture();[visit(d,i*28,4) for i in range(n)];r=reference(raw(d));self.assertEqual(len(r['trips']),n);self.assertEqual(len(rules(r,'question_required')),int(n>=4))
    def test_two_destinations_do_not_merge_question(self):
        d=fixture();[visit(d,i*40,4,destination=loc('s-X')) for i in range(4)];[visit(d,i*40+15,4,destination=loc('s-Y',0,1)) for i in range(4)];r=reference(raw(d));self.assertEqual(len(rules(r,'question_required')),2)
    def test_recurrence_window(self):
        d=fixture();[visit(d,x,4) for x in [0,100,200,366]];r=reference(raw(d));self.assertEqual(len(r['trips']),4);self.assertFalse(rules(r,'question_required'))
    def test_confirmed_work(self):
        d=fixture();[visit(d,x,12,purpose='everyday',answer='routine') for x in [0,180]];r=reference(raw(d));self.assertEqual(len(rules(r,'trip_forbidden')),2);self.assertFalse(r['trips'])
    def test_unconfirmed_work(self):
        d=fixture();visit(d,0,9,purpose='everyday');self.assertIn('EVERYDAY_WITHOUT_RESPONSE',reference(raw(d))['unknowns'])
    def test_mixed_purpose_same_city(self):
        d=fixture();[visit(d,i*30,4,purpose='everyday',answer='routine') for i in range(5)];[visit(d,160+i*40,9) for i in range(3)];r=reference(raw(d));self.assertEqual(len(r['trips']),3);self.assertEqual(len(rules(r,'trip_forbidden')),5)
    def test_single_city_forbidden(self):
        d=fixture();visit(d,0,7);r=reference(raw(d));self.assertIn('s-X',[x['key'] for x in rules(r,'city_forbidden')])
    def test_multiple_city_threshold_unknown(self):
        d=fixture();visit(d,0,7);visit(d,50,7);r=reference(raw(d));self.assertIn('CITY_MINIMUM_PHOTOS_UNSPECIFIED',r['unknowns']);self.assertFalse(r['city_albums'])
    def test_home_city_forbidden(self):
        d=fixture();home(d,0,True);self.assertIn('s-H',[x['key'] for x in rules(reference(raw(d)),'city_forbidden')])
    def test_month_local_offset(self):
        d=fixture(months=True);a=photo(d,date(2024,1,31),offset=120,hour='23:30:00');b=photo(d,date(2024,2,1),offset=-120,hour='00:30:00');r=reference(raw(d));self.assertEqual(r['month_albums'],[dict(key='2024-01',members=[b]),dict(key='2024-02',members=[a])])
    def test_month_default_off(self):
        d=fixture();photo(d,0);r=reference(raw(d));self.assertEqual(r['counts']['month_album_count'],0);self.assertFalse(r['month_albums'])
    def test_year_local_scope(self):
        d=fixture(scope=2024,months=True);photo(d,date(2023,12,31),offset=120,hour='23:30:00');photo(d,date(2024,12,31),offset=120,hour='23:30:00');self.assertEqual(reference(raw(d))['counts']['scoped_assets'],1)
    def test_unknown_scope(self):
        d=fixture(scope=2024);photo(d,0,offset=None);self.assertIsNone(reference(raw(d))['counts']['scoped_assets'])
    def test_ring_zero_and_exclusions(self):
        d=fixture(main=());photo(d,0,ignored=True,excluded=True);photo(d,1,ignored=True);photo(d,2);r=reference(raw(d));self.assertEqual((r['counts']['ring_total'],r['counts']['excluded'],r['counts']['ignored']),(0,1,1))
    def test_media_unknown(self):
        d=fixture(months=True);photo(d,0,subtypes=['screenshot']);photo(d,1,kind='video');r=reference(raw(d));self.assertEqual((r['counts']['photos'],r['counts']['videos']),(1,1));self.assertFalse(r['month_albums'])
    def test_overlap_date_unknown(self):
        d=fixture();visit(d,0,7);visit(d,4,7);r=reference(raw(d));self.assertFalse(r['trips']);self.assertIn('EPISODE_OVERLAP_OR_INCOMPLETE_INPUT',r['unknowns'])
    def test_clipped_scope(self):
        d=fixture(scope=2024);visit(d,364,4);r=reference(raw(d));self.assertFalse(r['trips']);self.assertIn('EPISODE_OVERLAP_OR_INCOMPLETE_INPUT',r['unknowns'])
    def test_order_invariant(self):
        d=fixture();visit(d,0,4);visit(d,80,4);a=reference(raw(d));d['assets'].reverse();d['truth']['episodes'].reverse();b=reference(raw(d));a.pop('fixture_sha256');b.pop('fixture_sha256');self.assertEqual(a,b)
    def test_source_not_mutated(self):
        d=fixture();m=visit(d,0,4);d['albums']=[dict(id='s-user',owner='user',members=m[:2])];before=raw(d);reference(before);self.assertEqual(raw(d),before)
    def test_bad_input(self):
        d=fixture();photo(d,0);cases=[]
        for mutation in [lambda x:x.update(data_class='real'),lambda x:x['assets'].append(x['assets'][0]),lambda x:x['assets'][0].update(id='real-id'),lambda x:x['assets'][0].update(ignored=1),lambda x:x['assets'][0].update(captured_at='2024-02-31T12:00:00Z'),lambda x:x['assets'][0].update(location=loc(lat=91)),lambda x:x['provenance'].update(seed=str(2**64)),lambda x:x['albums'].append(dict(id='s-a',owner='user',members=['s-missing'])),lambda x:x.update(freetext='secret')]:
            v=copy.deepcopy(d);mutation(v);cases.append(v)
        for v in cases:
            with self.subTest(v=v),self.assertRaises(ValueError):load(raw(v))
    def test_duplicate_json_keys(self):
        with self.assertRaises(ValueError):load(b'{"schema":1,"schema":2}')
    def test_nonfinite_json(self):
        with self.assertRaises(ValueError):load(b'{"x":NaN}')
    def test_oversize(self):
        with self.assertRaises(ValueError):load(b' '*(MAX_BYTES+1))
    def test_differential_good_partial(self):
        d=fixture();visit(d,0,4);r=compare(raw(d),raw(observe(d)));self.assertEqual(r['status'],'NO_SPECIFIED_DIFFERENCE');self.assertTrue(r['unknowns']);self.assertTrue(r['not_a_gate'])
    def test_mutation_hidden_vacation(self):
        d=fixture();[visit(d,i*40,4) for i in range(4)];o=observe(d);o['trips'].pop();self.assertEqual(compare(raw(d),raw(o))['status'],'FINDING')
    def test_mutation_missing_question(self):
        d=fixture();[visit(d,i*40,4) for i in range(4)];o=observe(d);o['questions']=[];self.assertTrue(any(x['rule']=='E30-53' for x in compare(raw(d),raw(o))['findings']))
    def test_mutation_duplicate_trip(self):
        d=fixture();visit(d,0,4);o=observe(d);o['trips'].append(o['trips'][0]);self.assertTrue(any(x['rule']=='TRIP_DISJOINT' for x in compare(raw(d),raw(o))['findings']))
    def test_mutation_merged_trips(self):
        d=fixture();visit(d,0,4);home(d,50);visit(d,100,4);o=observe(d);o['trips'][0]['members']+=o['trips'][1]['members'];o['trips'].pop();o['counts']['trip_count']=1;self.assertTrue(any(x['rule']=='TRIP_SEPARATION' for x in compare(raw(d),raw(o))['findings']))
    def test_merge_unobservable_gap(self):
        d=fixture();visit(d,0,4);visit(d,100,4);o=observe(d);o['trips'][0]['members']+=o['trips'][1]['members'];o['trips'].pop();o['counts']['trip_count']=1;r=compare(raw(d),raw(o));self.assertFalse(any(x['rule']=='TRIP_SEPARATION' for x in r['findings']));self.assertIn('R3_TRIP_SEPARATION_NOT_OBSERVED',r['unknowns'])
    def test_mutation_routine_missing(self):
        d=fixture();[visit(d,i*100,2) for i in range(3)];o=observe(d);o['city_albums']=[];self.assertEqual(compare(raw(d),raw(o))['status'],'FINDING')
    def test_mutation_wrong_month(self):
        d=fixture(months=True);photo(d,0);o=observe(d);o['month_albums'][0]['key']='2024-02';self.assertTrue(any(x['rule']=='DECISIONS-114' for x in compare(raw(d),raw(o))['findings']))
    def test_mutation_original_changes(self):
        d=fixture();o=observe(d);o['counts']['original_changes']=1;self.assertEqual(compare(raw(d),raw(o))['status'],'FINDING')
    def test_missing_counter_not_pass(self):
        d=fixture();o=observe(d);o['counts']['original_changes']=None;r=compare(raw(d),raw(o));self.assertIn('original_changes',r['unmeasured']);self.assertEqual(r['status'],'INCOMPLETE_OBSERVATION')
    def test_exact_trip_count_clean(self):
        d=fixture();home(d,0,True);visit(d,30,4);self.assertEqual(reference(raw(d))['counts']['trip_count'],1)
    def test_excluded_proposal_finding(self):
        d=fixture(months=True);k=photo(d,0,excluded=True);o=observe(d);o['month_albums']=[dict(key='2024-01',members=[k])];self.assertTrue(any(x['rule']=='DECISIONS-22' for x in compare(raw(d),raw(o))['findings']))
    def test_wrong_hash(self):
        d=fixture();o=observe(d);o['fixture_sha256']='a'*64
        with self.assertRaises(ValueError):compare(raw(d),raw(o))


def node(i,parent=None,kind='album',owner='plan',state='present',protected=False):return dict(id=i,parent=parent,kind=kind,owner=owner,state=state,protected=protected)
class TestH5(unittest.TestCase):
    def test_z204_direct(self):
        rows=[node('F',kind='folder'),node('A','F',protected=True)];r=undo_projection(rows,closure_verified=True,charged=2,refunded=0);self.assertEqual(r['retained'],['A','F']);self.assertEqual(r['state'],'complete_with_protected_remainder');self.assertEqual(r['credit_recommendation'],2)
    def test_z204_nested(self):
        rows=[node('F1',kind='folder'),node('F2','F1','folder'),node('F3','F2','folder'),node('A','F3',protected=True)];r=undo_projection(rows,closure_verified=True,charged=1,refunded=0);self.assertEqual(len(r['retained']),4)
    def test_z204_second_undo(self):
        r=undo_projection([node('A',protected=True)],closure_verified=True,charged=1,refunded=1);self.assertEqual(r['credit_recommendation'],0);self.assertFalse(r['retry_candidates'])
    def test_z204_other_album(self):
        rows=[node('F',kind='folder'),node('A','F',protected=True),node('B','F',owner='other')];self.assertEqual(undo_projection(rows,closure_verified=True,charged=1,refunded=0)['retained'],['A','B','F'])
    def test_z204_user_album(self):
        rows=[node('F',kind='folder'),node('A','F',protected=True),node('B','F',owner='user')];self.assertEqual(undo_projection(rows,closure_verified=True,charged=1,refunded=0)['retained'],['A','B','F'])
    def test_z204_interrupted(self):
        rows=[node('A',protected=True),node('B',state='unknown')];r=undo_projection(rows,closure_verified=False,charged=2,refunded=0);self.assertEqual(r['state'],'open');self.assertEqual(r['credit_recommendation'],0);self.assertTrue(r['retry_requires_reconciliation'])
    def test_z204_pending_removal_not_complete(self):
        r=undo_projection([node('A')],closure_verified=True,charged=1,refunded=0);self.assertEqual(r['state'],'open');self.assertEqual(r['removal_candidates'],['A']);self.assertEqual(r['credit_recommendation'],0)
    def test_z204_absent_verified(self):
        r=undo_projection([node('A',state='absent')],closure_verified=True,charged=1,refunded=0);self.assertEqual(r['state'],'complete');self.assertEqual(r['credit_recommendation'],1)
    def test_z204_cycle(self):
        with self.assertRaises(ValueError):undo_projection([node('F','F','folder')],closure_verified=True,charged=0,refunded=0)
    def test_z198_negative_each_field(self):
        for i in range(3):
            vs=[1,1,1];vs[i]=-1;eff={'used':2,'free':8};r=counter_diagnosis([dict(state='readable',values=vs)],eff);self.assertTrue(r['damaged']);self.assertEqual(r['effective'],eff)
    def test_z198_max(self):
        r=counter_diagnosis([dict(state='readable',values=[MAX_INT])],{'used':MAX_INT,'free':0});self.assertTrue(r['limit_reached']);self.assertFalse(r['damaged'])
    def test_z198_exact_vs_overflow(self):
        c=[dict(state='readable',values=[MAX_INT-1,1])];e={'used':MAX_INT,'free':0};self.assertFalse(counter_diagnosis(c,e)['damaged']);self.assertTrue(counter_diagnosis(c,e,arithmetic_overflow=True)['damaged'])
    def test_z198_bad_copy(self):
        r=counter_diagnosis([dict(state='malformed'),dict(state='readable',values=[4])],{'used':4,'free':6});self.assertTrue(r['damaged']);self.assertEqual(r['effective']['used'],4)
    def test_z198_unreadable(self):
        r=counter_diagnosis([dict(state='unreadable')],{'used':4,'free':6});self.assertFalse(r['damaged']);self.assertTrue(r['not_verifiable'])
    def test_z198_missing_distinct(self):
        r=counter_diagnosis([dict(state='missing')],{'used':4,'free':6});self.assertTrue(r['missing_copy']);self.assertFalse(r['not_verifiable']);self.assertFalse(r['damaged'])
    def test_z198_valid_over_ten(self):
        for n in [9,10,11,1000]:
            e={'used':n,'free':max(0,10-n)};r=counter_diagnosis([dict(state='readable',values=[n])],e);self.assertFalse(r['damaged']);self.assertEqual(r['effective'],e)

if __name__=='__main__':unittest.main(verbosity=2)
