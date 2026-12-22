import copy, unittest
from hashlib import sha256
import reference as ref
from contract_v2 import canonical,member_key,compare_extensions,compare,compare_a141
from properties import rm1,rm2,rm3,rm4,rm5,shifted

PIN='a'*40

def fixture():
    assets=[];home=dict(lat=48.,lon=11.,city='s-home',country='s-de');away=dict(lat=41.,lon=12.,city='s-away',country='s-it')
    for i in range(12):
        assets.append(dict(id=f's-a{i}',kind='photo',subtypes=[],captured_at=f'2024-06-{1 if i<2 else 4 if i<7 else 5:02}T09:00:00Z',offset_minutes=120,location=home if i<2 else away,ignored=False,excluded=False))
    m=[a['id'] for a in assets[2:]]
    return dict(schema='a137-library/1',data_class='synthetic',calendar='gregorian',provenance=dict(seed='1',app_commit=PIN,generator_blob=PIN,fixture_blob=PIN,profile='handwritten'),settings=dict(scope_year=None,trips=True,cities=True,months=False,home_album=False,main_areas=['trips','cities']),assets=assets,albums=[],truth=dict(home_assets=['s-a0','s-a1'],home_cities=['s-home'],home_country='s-de',confirmed_home_assets=['s-a0','s-a1'],episodes=[dict(id='s-e1',start='2024-06-04',end='2024-06-05',destination=away,members=m,purpose='vacation',answer='none')]))


def observed(raw):
    e=ref.reference(raw);b={k:copy.deepcopy(v) for k,v in e.items()};b['producer']='swift';b['constraints']=[];b['unknowns']=[];k=member_key(b['trips'][0]['members'])
    return dict(schema='a148-observation/2',data_class='synthetic',app_commit=PIN,base=b,trip_details=[dict(trip_key=k,city='s-away',country='s-it',title_kind='default',title_country='s-it',title_year=2024)],question_details=[],country_folders=[dict(key='s-it',trip_keys=[k])],ring_ids=None)


class Tests(unittest.TestCase):
    def setUp(self):self.d=fixture();self.raw=canonical(self.d);self.o=observed(self.raw)
    def ext(self,o):return compare_extensions(self.raw,o,expected_app_commit=PIN,default_tree=True)
    def test_exact_and_missing(self):
        a=self.ext(self.o);self.assertEqual(a['findings'],{});self.assertIn('RING_IDS_NOT_MEASURED',a['unknown']);self.assertGreaterEqual(a['checks'],5)
        o=copy.deepcopy(self.o);o['trip_details']=None;o['country_folders']=None;a=self.ext(o);self.assertIn('COUNTRY_FOLDERS_NOT_MEASURED',a['unknown'])
    def test_wrong_boundary_destination_title_folder(self):
        o=copy.deepcopy(self.o);o['base']['trips'][0]['start']='2024-06-03';o['trip_details'][0].update(city='s-wrong',country='s-de',title_year=2023);o['country_folders'][0]['key']='s-de'
        self.assertEqual(set(self.ext(o)['findings']),{'V2_LOCAL_BOUNDARY','V2_DESTINATION_CITY','V2_DESTINATION_COUNTRY','V2_DEFAULT_TITLE_TOKEN','V2_COUNTRY_FOLDER'})
    def test_default_mode_is_not_inferred(self):
        o=copy.deepcopy(self.o);o['country_folders'][0]['key']='s-de';o['trip_details'][0]['title_year']=2023
        d=compare_extensions(self.raw,o,expected_app_commit=PIN);self.assertNotIn('V2_COUNTRY_FOLDER',d['findings']);self.assertNotIn('V2_DEFAULT_TITLE_TOKEN',d['findings']);self.assertIn('COUNTRY_FOLDER_MODE_UNRESOLVED',d['unknown'])
    def test_bad_pin_duplicate_detail(self):
        o=copy.deepcopy(self.o);o['app_commit']='b'*40
        with self.assertRaises(ValueError):self.ext(o)
        o=copy.deepcopy(self.o);o['trip_details']*=2
        with self.assertRaises(ValueError):self.ext(o)
    def test_ring_consistency(self):
        o=copy.deepcopy(self.o);o['ring_ids']=dict(counted=['s-a2','s-a3'],sorted=['s-a2'],not_sorted=['s-a3']);o['base']['counts'].update(ring_total=2,ring_sorted=1,ring_unsorted=1)
        self.assertEqual(self.ext(o)['findings'],{})
        o['ring_ids']['not_sorted']=['s-a2'];self.assertIn('V2_RING_PARTITION',self.ext(o)['findings'])
    def test_rm1(self):
        b=self.o['base'];self.assertEqual(rm1(self.raw,b['trips'])['status'],'PASS')
        self.assertEqual(rm1(self.raw,b['trips']+[dict(members=['s-a0'])])['status'],'FINDING')
        d=copy.deepcopy(self.d);d['truth']['confirmed_home_assets']=[]
        self.assertEqual(rm1(canonical(d),b['trips'])['status'],'UNMEASURED')
    def test_rm2(self):
        d=copy.deepcopy(self.d);d['assets'].reverse();d['truth']['episodes'][0]['members'].reverse();r=canonical(d);b=observed(r)['base'];b['trips'][0]['members'].reverse()
        self.assertEqual(rm2(self.raw,r,self.o['base'],b,same_run_context=True)['status'],'PASS')
        b['trips'][0]['members'].pop();self.assertEqual(rm2(self.raw,r,self.o['base'],b,same_run_context=True)['status'],'FINDING')
        self.assertEqual(rm2(self.raw,r,self.o['base'],b,same_run_context=False)['status'],'UNMEASURED')
    def test_rm3(self):
        b=copy.deepcopy(self.o['base']);kw=dict(same_final_state=True,quiescent=True,controlled_history=True)
        self.assertEqual(rm3(self.raw,self.raw,b,b,**kw)['status'],'PASS')
        c=copy.deepcopy(b);c['trips']=[];self.assertEqual(rm3(self.raw,self.raw,b,c,**kw)['status'],'FINDING')
        kw['same_final_state']=False;self.assertEqual(rm3(self.raw,self.raw,b,c,**kw)['status'],'UNMEASURED')
    def test_rm4(self):
        raw=shifted(self.raw,31);b=observed(raw)['base'];kw=dict(clock_shifted=True,offsets_stable=True,history_free=True)
        self.assertEqual(rm4(self.raw,raw,self.o['base'],b,31,**kw)['status'],'PASS')
        b['trips']=[];self.assertEqual(rm4(self.raw,raw,self.o['base'],b,31,**kw)['status'],'FINDING')
        kw['offsets_stable']=False;self.assertEqual(rm4(self.raw,raw,self.o['base'],b,31,**kw)['status'],'UNMEASURED')
    def test_rm5(self):
        req={a['id']:[] for a in self.d['assets']};req.update({'s-a2':['trips','cities'],'s-a3':['trips'],'s-a4':['cities']})
        kw=dict(requirements=req,memberships={'trips':['s-a2','s-a3'],'cities':['s-a2']},counted=['s-a2','s-a3','s-a4'],sorted_ids=['s-a2','s-a3'],not_sorted=['s-a4'],counts=dict(ring_total=3,ring_sorted=2,ring_unsorted=1))
        self.assertEqual(rm5(self.raw,**kw)['status'],'PASS');kw['counts']['ring_sorted']=3;self.assertEqual(rm5(self.raw,**kw)['status'],'FINDING');kw['requirements']=None;self.assertEqual(rm5(self.raw,**kw)['status'],'UNMEASURED')
    def test_actual_v1_adapter(self):
        d=compare(self.raw,self.o,expected_app_commit=PIN)
        self.assertEqual(d['findings'],{});self.assertEqual(d['status'],'INCOMPLETE_OBSERVATION')
        o=copy.deepcopy(self.o);o['base']['trips']=[];o['trip_details']=[];o['country_folders']=[]
        d=compare(self.raw,o,expected_app_commit=PIN);self.assertIn('V1:E30-52/53',d['findings'])
    def test_a141_verified_sidecar(self):
        import verify_r3
        d,t=verify_r3.g.generate(0,verify_r3.SPEC);raw=verify_r3.g.canonical(d);b=ref.reference(raw);b['producer']='swift';b['constraints']=[];b['unknowns']=[]
        k=next(a['id'] for a in d['assets'] if a['location'] is not None and not a['ignored'] and not a['excluded'])
        b['trips'].append(dict(members=[k],start=None,end=None));b['counts']['trip_count']=len(b['trips'])
        o=dict(schema='a148-observation/2',data_class='synthetic',app_commit=PIN,base=b,trip_details=None,question_details=None,country_folders=None,ring_ids=None)
        v=compare_a141(raw,o,t,expected_app_commit=PIN);self.assertGreaterEqual(v['findings']['V2_R2_BELOW_FIVE_UPPER_BOUND'],1)
        t=copy.deepcopy(t);t['library_sha256']='0'*64
        with self.assertRaises(AssertionError):compare_a141(raw,o,t,expected_app_commit=PIN)
    def test_a141_small_required_trip(self):
        import verify_r3
        d,t=verify_r3.g.generate(10,verify_r3.SPEC);raw=verify_r3.g.canonical(d);b=ref.reference(raw);b['producer']='swift';b['constraints']=[];b['unknowns']=[]
        e=next(x for x in t['expected'] if x['episode']=='s-e1');self.assertEqual(len(e['required_clean_members']),5)
        o=dict(schema='a148-observation/2',data_class='synthetic',app_commit=PIN,base=b,trip_details=None,question_details=None,country_folders=None,ring_ids=None)
        v=compare_a141(raw,o,t,expected_app_commit=PIN);self.assertGreaterEqual(v['findings']['V2_R2_REQUIRED_SMALL_TRIP_COVERAGE'],1)
        ep=next(x for x in t['episodes'] if x['id']==e['episode']);b['trips'].append(dict(members=e['required_clean_members'],start=ep['start'],end=ep['end']));b['counts']['trip_count']=len(b['trips'])
        w=compare_a141(raw,o,t,expected_app_commit=PIN);self.assertEqual(w['findings'].get('V2_R2_REQUIRED_SMALL_TRIP_COVERAGE',0),v['findings']['V2_R2_REQUIRED_SMALL_TRIP_COVERAGE']-1)
    def test_question_pair(self):
        from datetime import timedelta
        d=copy.deepcopy(self.d);original=d['truth']['episodes'][0];assets=d['assets'][2:]
        for i in range(1,4):
            e=copy.deepcopy(original);e['id']=f's-e{i+1}';e['members']=[]
            for k in ('start','end'):e[k]=(ref.day(e[k])+timedelta(days=14*i)).isoformat()
            for a in assets:
                x=copy.deepcopy(a);x['id']=f's-extra{i}-{a["id"]}';x['captured_at']=(ref.timestamp(x['captured_at'])+timedelta(days=14*i)).isoformat().replace('+00:00','Z');d['assets'].append(x);e['members'].append(x['id'])
            d['truth']['episodes'].append(e)
        # Four 2-day stays would be routine: extend each to four observed days.
        for e in d['truth']['episodes']:e['end']=(ref.day(e['start'])+timedelta(days=3)).isoformat()
        raw=canonical(d);b=ref.reference(raw);b['producer']='swift';b['constraints']=[];b['unknowns']=[];self.assertTrue(b['questions'])
        q=b['questions'][0];key=member_key(q['members']);o=dict(schema='a148-observation/2',data_class='synthetic',app_commit=PIN,base=b,trip_details=None,question_details=[dict(question_key=key,city='s-away',country='s-it')],country_folders=None,ring_ids=None)
        self.assertNotIn('V2_QUESTION_TARGET_PAIR',compare_extensions(raw,o,expected_app_commit=PIN)['findings']);o['question_details'][0]['country']='s-de';self.assertIn('V2_QUESTION_TARGET_PAIR',compare_extensions(raw,o,expected_app_commit=PIN)['findings'])
    def test_adapter_requires_v1(self):
        class Double:
            reference=staticmethod(ref.reference)
            @staticmethod
            def compare(raw,observed_raw,*,expected):
                assert expected['fixture_sha256']==sha256(raw).hexdigest()
                return dict(checks=1,findings=[dict(rule='TRIP_DISJOINT')],unknowns=[],unmeasured=[])
        d=compare(self.raw,self.o,expected_app_commit=PIN,reference_impl=Double)
        self.assertEqual(d['status'],'FINDING');self.assertEqual(d['findings']['V1:TRIP_DISJOINT'],1)
        with self.assertRaises(AttributeError):compare(self.raw,self.o,expected_app_commit=PIN,reference_impl=object())

if __name__=='__main__':unittest.main()
