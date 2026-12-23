import copy
import unittest
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import properties_r2 as p

APP='a'*40
CLOCK=dict(clock_shifted=True,offsets_controlled=True,history_free=True)
HOME=dict(truth_independent=True,classification_complete=True)
EXACT=dict(truth_independent=True,independent_shots=True,travel_feasible=True,home_evidence_complete=True,proposal_scope_complete=True)
TRANS=dict(history_free=True,geocoder_and_offsets_controlled=True,thresholds_stable=True,travel_feasible=True)


def fixture(*,gap=8,home_between=False,unnamed=False):
    start=datetime(2025,1,1,23,tzinfo=timezone.utc)
    def loc(city,lat,lon):return dict(city=city,country=None if city is None else 's-country',lat=lat,lon=lon)
    h=loc('s-home',20,10); loc1=loc(None if unnamed else 's-away1',30,20); loc2=loc(None if unnamed else 's-away2',30 if unnamed else 40,20 if unnamed else 30)
    def asset(k,dt,l):return dict(id=k,kind='photo',subtypes=[],captured_at=dt.isoformat().replace('+00:00','Z'),offset_minutes=0,location=copy.deepcopy(l),ignored=False,excluded=False)
    assets=[asset('s-h1',start-timedelta(days=5),h),asset('s-h2',start+timedelta(days=gap+6),h)]
    homes=[a['id'] for a in assets]
    if unnamed:
        # Since E30-91 R3 a long pause at one far place needs a home photo to be three visits.
        for i in (1,2):
            k=f's-between{i}';assets.append(asset(k,start+timedelta(days=(gap+1)*(2*i-1)-4),h));homes.append(k)
    if home_between:
        assets.append(asset('s-h3',start+timedelta(days=2),h));homes.append('s-h3')
    episodes=[]
    for i,dt,l in [(1,start,loc1),(2,start+timedelta(days=gap+1),loc2)]+([(3,start+timedelta(days=gap*3+3),loc2)] if unnamed else []):
        members=[]
        for j in range(5):
            k=f's-e{i}-{j}';members.append(k);assets.append(asset(k,dt+timedelta(minutes=j),l))
        episodes.append(dict(id=f's-e{i}',start=dt.date().isoformat(),end=dt.date().isoformat(),destination=l,members=members,purpose='vacation',answer='none'))
    d=dict(schema='a137-library/1',data_class='synthetic',calendar='gregorian',provenance=dict(seed='1',app_commit=APP,generator_blob='b'*40,fixture_blob='c'*40,profile='handwritten'),settings=dict(scope_year=None,trips=True,cities=False,months=False,home_album=False,main_areas=['trips']),assets=assets,albums=[],truth=dict(home_assets=homes,confirmed_home_assets=homes.copy(),home_cities=['s-home'],home_country='s-country',episodes=episodes))
    return p.canonical(d)


def groups(raw):return [e['members'] for e in p.ref.load(raw)['truth']['episodes']]


def obs(raw,core=None,**kw):
    # Deliberately controlled test double, not a Swift export.
    d=p.ref.load(raw); gs=groups(raw) if core is None else core
    o=dict(schema='a148-core-observation/1',data_class='synthetic',app_commit=APP,fixture_sha256=sha256(raw).hexdigest(),core_trips=copy.deepcopy(gs),home_ids=d['truth']['home_assets'],place_proposals=[],trip_proposals=copy.deepcopy(gs))
    o.update(kw);return o


class Properties(unittest.TestCase):
    def test_hours_green_red(self):
        r=fixture()
        for k in (1,2,11,23):
            s=p.shifted_hours(r,k); a=obs(r);b=obs(s)
            self.assertEqual(p.rm4b(r,s,a,b,k,app=APP,context=CLOCK)['status'],'PASS')
            b['core_trips'].pop()
            self.assertEqual(p.rm4b(r,s,a,b,k,app=APP,context=CLOCK)['status'],'FINDING')

    def test_hours_confounded(self):
        r=fixture();s=p.shifted_hours(r,1)
        self.assertEqual(p.rm4b(r,s,obs(r),obs(s),2,app=APP,context=CLOCK)['status'],'UNMEASURED')
        self.assertEqual(p.rm4b(r,s,obs(r),obs(s),1,app=APP,context=dict(CLOCK,offsets_controlled=False))['status'],'UNMEASURED')
        with self.assertRaises(ValueError):p.rm4b(r,s,obs(r),obs(s),24,app=APP,context=CLOCK)

    def test_home_green_red_and_missing(self):
        r=fixture();a=obs(r);self.assertEqual(p.rm6(r,a,app=APP,context=HOME)['status'],'PASS')
        a['home_ids'].append('s-e1-0');a['trip_proposals'][0].append('s-h1');a['place_proposals']=[['s-h2']]
        self.assertEqual(p.rm6(r,a,app=APP,context=HOME)['findings'],['TRAVEL_PHOTO_CLASSIFIED_HOME','HOME_PHOTO_IN_TRIP_ALBUM','HOME_PHOTO_IN_PLACE_ALBUM'])
        a=obs(r,home_ids=None);self.assertEqual(p.rm6(r,a,app=APP,context=HOME)['status'],'UNMEASURED')

    def test_exact_split_missing_and_extra(self):
        r=fixture();self.assertEqual(p.rm7(r,obs(r),app=APP,context=EXACT)['status'],'PASS')
        gs=groups(r)
        for bad in ([gs[0]], [gs[0]+gs[1]], [gs[0][:-1],gs[0][-1:],gs[1]], [gs[0]+['s-h1'],gs[1]], gs+[gs[0]]):
            self.assertEqual(p.rm7(r,obs(r,trip_proposals=bad),app=APP,context=EXACT)['status'],'FINDING')

    def test_e30_69_no_home_merge_and_home_split(self):
        r=fixture(gap=3);gs=groups(r)
        self.assertEqual(p.rm7(r,obs(r,trip_proposals=[gs[0]+gs[1]]),app=APP,context=EXACT)['status'],'PASS')
        self.assertEqual(p.rm7(r,obs(r),app=APP,context=EXACT)['status'],'FINDING')
        r=fixture(gap=3,home_between=True);gs=groups(r)
        self.assertEqual(p.rm7(r,obs(r),app=APP,context=EXACT)['status'],'PASS')
        self.assertEqual(p.rm7(r,obs(r,trip_proposals=[gs[0]+gs[1]]),app=APP,context=EXACT)['status'],'FINDING')

    def test_e30_69_unnamed_three_visits(self):
        r=fixture(unnamed=True);self.assertEqual(p.rm7(r,obs(r),app=APP,context=EXACT)['status'],'PASS')
        self.assertEqual(p.rm7(r,obs(r,trip_proposals=[]),app=APP,context=EXACT)['status'],'FINDING')
        self.assertEqual(p.rm7(r,obs(r,place_proposals=[groups(r)[0]]),app=APP,context=EXACT)['findings'],['UNNAMED_PLACE_ALBUM'])
        self.assertEqual(p.rm7(r,obs(r,place_proposals=None),app=APP,context=EXACT)['status'],'UNMEASURED')

    # A177: per rule the correct grouping and the deliberately wrong one.
    def visits(self,places,homes=(),counts=None):
        base=datetime(2025,3,1,12,tzinfo=timezone.utc);where={'home':(20,10),'far':(40,30),'other':(-10,70),'near':(21.5,10)}
        def loc(p):return dict(lat=where[p][0],lon=where[p][1],city='s-'+p,country='s-country')
        def asset(k,h,p):return dict(id=k,kind='photo',subtypes=[],captured_at=(base+timedelta(hours=h)).isoformat().replace('+00:00','Z'),offset_minutes=0,location=loc(p),ignored=False,excluded=False)
        d=p.ref.load(fixture());d['assets']=[];home=[]
        for i,h in enumerate((-720,*homes,2400)):home.append('s-h%d'%i);d['assets'].append(asset(home[-1],h,'home'))
        d['truth'].update(home_assets=home,confirmed_home_assets=home[:],episodes=[]);gs=[]
        for i,(place,h) in enumerate(places):
            n=(counts or [5]*len(places))[i];members=['s-v%d-%d'%(i,j) for j in range(n)];gs.append(members)
            for j,k in enumerate(members):d['assets'].append(asset(k,h+j/20,place))
            day=(base+timedelta(hours=h)).date().isoformat();d['truth']['episodes'].append(dict(id='s-e%d'%i,start=day,end=day,destination=loc(place),members=members,purpose='vacation',answer='none'))
        return p.canonical(d),gs

    def judge(self,world,trips):
        raw,_=world;return p.rm7(raw,obs(raw,trip_proposals=trips),app=APP,context=EXACT)

    def pair(self,world,one):
        a,b=world[1];right,wrong=([a+b],[a,b]) if one else ([a,b],[a+b])
        self.assertEqual(self.judge(world,right)['status'],'PASS')
        self.assertEqual(self.judge(world,wrong)['findings'],['EXACT_TRAVEL_PROPOSALS_DIFFER'])

    def open_question(self,world,why):self.assertEqual(self.judge(world,world[1])['unknown'],[why])

    def test_e30_91_r3_four_blank_days_far(self):
        self.pair(self.visits([('far',0),('far',120)]),True)
        self.pair(self.visits([('far',0),('far',192)]),True)
        self.open_question(self.visits([('far',0),('far',216)]),'SAME_TARGET_LONG_PAUSE')

    def test_e30_110_5_near_pause(self):
        self.pair(self.visits([('near',0),('near',72)]),True)      # 71 h 48 min
        self.pair(self.visits([('near',0),('near',96)]),False)
        self.open_question(self.visits([('near',0),('far',96)]),'NEAR_AND_FAR_WITHOUT_RULE')

    def test_e30_91_r17_whole_day_at_home(self):
        self.pair(self.visits([('far',0),('far',24)],homes=(10,)),True)
        self.pair(self.visits([('far',0),('far',96)],homes=(48,)),False)
        self.open_question(self.visits([('far',0),('far',40)],homes=(20,)),'HOME_DAY_BOUNDARY')

    def test_e30_91_r11_photo_shortly_before_departure(self):
        self.pair(self.visits([('other',0),('far',48)],homes=(40,)),False)
        # The same journey without the home photo is one trip, E30-69 (2).
        self.pair(self.visits([('other',0),('far',48)]),True)
        self.pair(self.visits([('other',0),('far',120)]),False)
        # A photo the owner cannot have taken proves nothing.
        self.open_question(self.visits([('other',0),('far',48)],homes=(47,)),'HOME_WITNESS_NOT_PROVEN')

    def test_e30_110_6_small_visit_is_no_short_trip(self):
        days=[('far',0),('far',480),('far',960)];homes=(240,720)
        self.open_question(self.visits(days,homes),'NAMED_ROUTINE_OR_DISTANCE_BOUNDARY')
        w=self.visits(days,homes,counts=[5,5,4]);a,b,c=w[1]
        self.assertEqual(self.judge(w,[a,b])['status'],'PASS')
        self.assertEqual(self.judge(w,[])['status'],'FINDING')
        self.assertEqual(self.judge(w,[a,b,c])['findings'],['OWN_PROPOSAL_BELOW_FIVE'])

    def test_exact_context_and_missing_are_not_pass(self):
        r=fixture();self.assertEqual(p.rm7(r,obs(r),app=APP,context=dict(EXACT,independent_shots=False))['status'],'UNMEASURED')
        self.assertEqual(p.rm7(r,obs(r,trip_proposals=None),app=APP,context=EXACT)['status'],'UNMEASURED')

    def test_all_seven_variants_green_red(self):
        r=fixture();gs=groups(r)
        for kind in ('mirror_lat','mirror_lon','rotate_170','rotate_95','remove_trip','add_home','duplicate'):
            with self.subTest(kind=kind):
                ep='s-e1' if kind=='remove_trip' else None;s,m=p.variant(r,kind,ep)
                expected=[[v for k in g for v in m[k]] for g in gs];expected=[g for g in expected if g]
                self.assertEqual(p.rm8(r,s,obs(r),obs(s,core=expected),kind,app=APP,context=TRANS,episode=ep)['status'],'PASS')
                self.assertEqual(p.rm8(r,s,obs(r),obs(s,core=expected[:-1]),kind,app=APP,context=TRANS,episode=ep)['status'],'FINDING')

    def test_transform_uncontrolled_and_wrong_variant(self):
        r=fixture();s,_=p.variant(r,'rotate_170')
        self.assertEqual(p.rm8(r,s,obs(r),obs(s),'rotate_95',app=APP,context=TRANS)['status'],'UNMEASURED')
        self.assertEqual(p.rm8(r,s,obs(r),obs(s),'rotate_170',app=APP,context=dict(TRANS,travel_feasible=False))['status'],'UNMEASURED')

    def test_binding_and_foreign_member(self):
        r=fixture();a=obs(r);a['fixture_sha256']='a'*64
        with self.assertRaises(ValueError):p.rm6(r,a,app=APP,context=HOME)
        a=obs(r);a['home_ids'].append('s-foreign')
        with self.assertRaises(ValueError):p.rm6(r,a,app=APP,context=HOME)


if __name__=='__main__':unittest.main()
