"""Deterministic A141 r4 boundary panel; no App code, no media, no external jobs."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from copy import deepcopy
import reference as ref
from contract_v2 import canonical
from generator_r4_checks import verify_travel

CASES = ('sparse-home','sparse-home-confirmed','dst-spring','dst-fall','eight-years','unnamed-three',
         'gap-three','gap-four','gap-home','answers','multi-target','albums',
         'media','empty','four','five','large','lifecycle',
         # A177: one world per rule of E30-91, E30-106 and E30-110. Appended, so old seeds stay.
         'far-pause','near-pause','near-pause-short','home-evening','home-full-day','home-before-departure',
         'airport-day','home-airport','at-sea','outing-40','outing-20','commute','small-visits')
UTC = timezone.utc
PLACES = {'s-home': (20,10,'s-home','s-land1'),
          's-away': (40,30,'s-away','s-land2'),
          's-other': (-10,70,'s-other','s-land3'),
          's-unnamed': (35,35,None,None),
          's-near': (21.5,10,'s-near','s-land1'),        # 167 km from s-home
          's-outing': (20.36,10,'s-outing','s-land1'),   # 40 km
          's-suburb': (20.18,10,'s-suburb','s-land1'),   # 20 km
          's-sea': (36,34,None,None),
          's-port': (33,38,'s-port','s-land2'),
          # Public airport reference points (KEF, CPH); the rules name real airports. Nobody's data.
          's-airport': (63.985,-22.6056,'s-airport-town','s-land4'),
          's-cityhome': (55.6761,12.5683,'s-cityhome','s-land5'),
          's-home-airport': (55.618,12.656,'s-airport-suburb','s-land5')}
# Worlds whose expected groups are derived in verify() from the episodes, never from the App.
SEPARATE=('dst-spring','dst-fall','eight-years','unnamed-three','gap-home','gap-four','near-pause',
          'home-full-day','home-before-departure','airport-day','outing-40')
ONE_TRIP=('gap-three','multi-target','far-pause','near-pause-short','home-evening','home-airport','at-sea')
NO_TRIP=('empty','outing-20','commute')


def loc(p):
    lat,lon,city,country=PLACES[p]
    return dict(lat=lat,lon=lon,city=city,country=country)


def at(day,h=12,m=0):
    return datetime.fromisoformat(day).replace(hour=h,minute=m,tzinfo=UTC)


class Plan:
    def __init__(self,case,app_commit,generator_blob,spec_blob):
        self.case=case;self.assignment={};self.events={};self.actions=[];self.expected=None;self.core=None
        self.d=dict(schema='a137-library/1',data_class='synthetic',calendar='gregorian',
            provenance=dict(seed=str(CASES.index(case)),app_commit=app_commit,generator_blob=generator_blob,fixture_blob=spec_blob,profile='handwritten'),
            settings=dict(scope_year=None,trips=True,cities=False,months=False,home_album=False,main_areas=['trips']),
            assets=[],albums=[],truth=dict(home_assets=[],confirmed_home_assets=[],home_cities=['s-home'],home_country='s-land1',episodes=[]))

    def photo(self,t,p,*,role='home',episode=None,offset=0,kind='photo',subtypes=(),gps=True,actor='s-owner',event=None):
        k='s-a%d'%len(self.d['assets']);self.assignment[k]=dict(actor=actor,place=p)
        self.events[k]=dict(role=role,episode=episode,capture=event or k)
        a=dict(id=k,kind=kind,subtypes=list(subtypes),captured_at=t.isoformat().replace('+00:00','Z') if t is not None else None,
               offset_minutes=offset if t is not None else None,location=loc(p) if gps else None,ignored=False,excluded=False)
        self.d['assets'].append(a)
        if role=='home':
            self.d['truth']['home_assets'].append(k);self.d['truth']['confirmed_home_assets'].append(k)
        return k

    def trip(self,start,p,days=1,n=5):
        e='s-e%d'%len(self.d['truth']['episodes']);t=at(start);members=[]
        for i in range(days):
            for j in range(n):members.append(self.photo(t+timedelta(days=i,minutes=j*5),p,role='travel',episode=e))
        self.d['truth']['episodes'].append(dict(id=e,start=start,end=(t+timedelta(days=days-1)).date().isoformat(),destination=loc(p),members=members,purpose='vacation',answer='none'))
        return members

    def home(self,day,h=12):return self.photo(at(day,h),'s-home')

    def both(self,groups):self.expected=self.core=groups

    def finish(self):
        raw=canonical(self.d);ref.load(raw)
        truth=dict(schema='a141-boundary-truth/1',data_class='synthetic',case=self.case,library_sha256=sha256(raw).hexdigest(),
                   assignment=self.assignment,events=self.events,actions=self.actions,test_clock='2025-01-01T00:00:00Z',
                   expected_trip_proposals=self.expected,expected_core_trips=self.core)
        return raw,canonical(truth)


def generate(case,*,app_commit,generator_blob,spec_blob):
    p=Plan(case,app_commit,generator_blob,spec_blob)
    if case in ('sparse-home','sparse-home-confirmed'):
        for day in ('2024-01-01','2024-01-02','2024-01-03','2024-12-01','2024-12-02','2024-12-03'):p.home(day)
        for month in range(2,11):p.trip('2024-%02d-10'%month,'s-away',days=4)
        if case=='sparse-home':p.d['truth']['confirmed_home_assets']=[]
    elif case in ('dst-spring','dst-fall'):
        # Fixed test-world transition at 01:00 UTC, offsets independently specified.
        day='2024-03-31' if case=='dst-spring' else '2024-10-27';before,after=(60,120) if case=='dst-spring' else (120,60)
        p.home('2024-01-01');p.home('2024-12-01');e='s-e0';members=[]
        for i in range(6):
            t=at(day,0,45)+timedelta(minutes=10*i);members.append(p.photo(t,'s-away',role='travel',episode=e,offset=before if t.hour==0 else after))
        p.d['truth']['episodes'].append(dict(id=e,start=day,end=day,destination=loc('s-away'),members=members,purpose='vacation',answer='none'))
        p.both([members])
    elif case=='eight-years':
        for year in range(2017,2025):
            p.home('%d-01-01'%year);p.home('%d-12-01'%year)
        for year in (2017,2020,2024):p.trip('%d-06-10'%year,'s-away')
        p.both([e['members'] for e in p.d['truth']['episodes']])
    elif case=='unnamed-three':
        p.home('2024-01-01');p.home('2024-12-01')
        for month in (2,5,8):
            p.trip('2024-%02d-10'%month,'s-unnamed');p.home('2024-%02d-14'%month)
        p.both([e['members'] for e in p.d['truth']['episodes']])
    elif case.startswith('gap-'):
        p.home('2024-01-01');a=p.trip('2024-02-01','s-away');b=p.trip('2024-02-06' if case=='gap-four' else '2024-02-05','s-other');p.home('2024-03-01')
        if case=='gap-home':p.home('2024-02-03')
        p.both([a+b] if case=='gap-three' else [a,b])
    elif case=='answers':
        p.home('2024-01-01')
        for month in (2,4,6,8):p.trip('2024-%02d-10'%month,'s-away',days=4);p.home('2024-%02d-20'%month)
        # Requested harness actions, not a record that the App displayed a question.
        p.actions=[dict(op='answer_if_present',target='s-away',value='no'),dict(op='reanalyze'),dict(op='withdraw_if_present',target='s-away'),dict(op='reanalyze')]
    elif case=='multi-target':
        p.home('2024-01-01');a=p.trip('2024-02-01','s-away',days=2);b=p.trip('2024-02-04','s-other',days=2);p.home('2024-03-01');p.both([a+b])
        # Shared photo is independently attributed, not evidence that the owner returned.
        # E30-91 R5: a home photo sent during a trip is not a member of the trip album.
        p.photo(at('2024-02-02'),'s-home',role='shared',actor='s-shared')
    elif case=='albums':
        p.home('2024-01-01');a=p.trip('2024-02-01','s-away');p.home('2024-03-01')
        p.d['albums']=[dict(id='s-user-exact',owner='user',members=a.copy()),dict(id='s-user-empty',owner='user',members=[])]
        p.actions=[dict(op='preview'),dict(op='apply_if_confirmed'),dict(op='reanalyze'),dict(op='undo_if_applied')]
    elif case=='media':
        p.home('2024-01-01');p.trip('2024-02-01','s-away');p.home('2024-03-01')
        p.photo(None,'s-home',role='unassigned',gps=False);p.photo(at('1970-01-01'),'s-home',role='unassigned',gps=False)
        p.photo(at('2030-01-01'),'s-home',role='unassigned',subtypes=('screenshot',),gps=False)
        for j in range(3):p.photo(at('2024-02-01',13)+timedelta(seconds=j),'s-away',role='unassigned',event='s-burst')
        p.photo(at('2024-02-01',14),'s-away',role='unassigned',kind='video');p.photo(at('2024-02-01',15),'s-away',role='unassigned',subtypes=('live',))
    elif case=='empty':p.both([])
    elif case in ('four','five'):
        p.home('2024-01-01');a=p.trip('2024-02-01','s-away',n=4 if case=='four' else 5);p.home('2024-03-01');p.both([] if case=='four' else [a])
    elif case=='large':
        for i in range(10000):p.photo(at('2024-01-01')+timedelta(minutes=i),'s-home')
        p.trip('2024-03-01','s-away',days=5,n=20)
    elif case=='lifecycle':
        p.home('2024-01-01');p.trip('2024-02-01','s-away',days=5);p.home('2024-03-01');p.actions=[dict(op='partial_import',through='2024-02-03'),dict(op='pause'),dict(op='resume'),dict(op='full_import'),dict(op='restart'),dict(op='reanalyze_after_cooldown')]
    elif case in ('far-pause','near-pause','near-pause-short'):
        # Same place, no home photo: four blank days (R3 far, E30-110 (5) near) or two.
        place='s-away' if case=='far-pause' else 's-near'
        p.home('2024-01-01');a=p.trip('2024-02-01',place,days=2);b=p.trip('2024-02-05' if case=='near-pause-short' else '2024-02-07',place,days=2);p.home('2024-03-01')
        p.both([a,b] if case=='near-pause' else [a+b])
    elif case in ('home-evening','home-full-day'):
        # R17: 23 h 40 min between the travel photos cannot hold a whole day at home; four days can.
        evening=case=='home-evening';p.home('2024-01-01');a=p.trip('2024-02-01','s-away')
        p.home('2024-02-01' if evening else '2024-02-03',22 if evening else 12)
        b=p.trip('2024-02-02' if evening else '2024-02-05','s-away');p.home('2024-03-01');p.both([a+b] if evening else [a,b])
    elif case=='home-before-departure':
        # R11: one single home photo eight hours before the first photo at the next far place.
        p.home('2024-01-01');a=p.trip('2024-02-01','s-other');p.home('2024-02-03',4);b=p.trip('2024-02-03','s-away');p.home('2024-03-01');p.both([a,b])
    elif case=='airport-day':
        # E30-110 (2): five photos at the airport within 20 minutes are still proposed as a trip.
        p.home('2024-01-01');a=p.trip('2024-02-10','s-airport');p.home('2024-03-01');p.both([a])
    elif case=='home-airport':
        # R4: airport photos near home on the way out and back belong in the trip album.
        def near_home(day,h):return [p.photo(at(day,h,m),'s-home-airport',role='airport') for m in (0,10)]
        p.d['truth'].update(home_cities=['s-cityhome'],home_country='s-land5')
        p.photo(at('2024-01-01'),'s-cityhome');p.photo(at('2024-01-20'),'s-cityhome')
        out=near_home('2024-02-01',7);a=p.trip('2024-02-01','s-away',days=3);back=near_home('2024-02-04',10)
        p.photo(at('2024-02-04',18),'s-cityhome');p.photo(at('2024-03-01'),'s-cityhome');p.expected=[out+a+back];p.core=[a]
    elif case=='at-sea':
        # E30-106 (4): photos at sea between two ports stay in the trip album.
        p.home('2024-01-01');p.both([p.trip('2024-02-01','s-away')+p.trip('2024-02-02','s-sea')+p.trip('2024-02-03','s-port')]);p.home('2024-03-01')
    elif case in ('outing-40','outing-20'):
        # R1: a trip starts 30 km from home.
        p.home('2024-01-01');p.home('2024-02-01');t=at('2024-02-02')
        if case=='outing-40':p.both([p.trip('2024-02-02','s-outing')])
        else:
            for j in range(5):p.photo(t+timedelta(minutes=j*5),'s-suburb',role='unassigned')
            p.both([])
        p.home('2024-02-03');p.home('2024-03-01')
    elif case=='commute':
        # R7: Monday to Friday for six weeks, at home every morning and evening.
        for i in range(42):
            day=(at('2024-01-08')+timedelta(days=i)).date().isoformat();p.home(day,6)
            if i%7<5:
                for h in (12,15):p.photo(at(day,h),'s-outing',role='commute')
            p.home(day,19)
        p.expected=[]
    elif case=='small-visits':
        # E30-50 needs three short trips; E30-110 (6): the visit with four photos is none.
        p.home('2024-01-01');groups=[]
        for month,n in ((2,5),(5,5),(8,4)):
            g=p.trip('2024-%02d-10'%month,'s-away',n=n);p.home('2024-%02d-14'%month)
            if n>=5:groups.append(g)
        p.home('2024-12-01');p.both(groups)
    else:raise ValueError('unknown scenario')
    return p.finish()


def rule_world(case,A,H,E,airport,commute):
    """The controlled condition each rule needs; a world that misses it is no witness."""
    es=sorted(E.values(),key=lambda e:e['start']);when=lambda k:ref.timestamp(A[k]['captured_at'])
    def km(k,place):return ref.km(A[k]['location'],loc(place))
    if len(es)>1:
        last=max(map(when,es[0]['members']));first=min(map(when,es[1]['members']));hours=(first-last).total_seconds()/3600
        between=[k for k in H if last<when(k)<first];blank=(ref.day(es[1]['start'])-ref.day(es[0]['end'])).days-1
        near=max(ref.km(e['destination'],loc('s-home')) for e in es);same=es[0]['destination']==es[1]['destination']
    if case=='gap-four':ref.need(blank==4 and not same and not between and near>300,'gap-four coverage')
    if case=='far-pause':ref.need(blank==4 and same and not between and near>300,'far pause coverage')
    if case.startswith('near-pause'):ref.need((hours>72)==(case=='near-pause') and same and not between and 30<near<300,'near pause coverage')
    if case=='home-evening':ref.need(hours<24 and same and len(between)==1 and near>300,'home evening coverage')
    if case=='home-full-day':ref.need(hours>=72 and same and len(between)==1 and near>300,'home day coverage')
    if case=='home-before-departure':
        ref.need(len(between)==1 and not same and near>300 and (first-when(between[0])).total_seconds()<36000,'departure coverage')
    if case=='airport-day':
        a=es[0]['members'];ref.need(len(a)==5 and max(km(k,'s-airport') for k in a)<=1.5 and max(map(when,a))-min(map(when,a))<=timedelta(hours=6),'airport day coverage')
    if case=='home-airport':
        ref.need(len(airport)==4 and all(km(k,'s-home-airport')<=4 and km(k,'s-cityhome')<30 for k in airport),'home airport coverage')
        ref.need(sorted(ref.local_day(A[k]).isoformat() for k in airport)==['2024-02-01']*2+['2024-02-04']*2,'way out and back')
    if case.startswith('outing-'):
        far=[k for k in A if k not in H];ref.need(len(far)==5 and all((km(k,'s-home')>30)==(case=='outing-40') for k in far),'outing coverage')
    if case=='commute':
        days={ref.local_day(A[k]) for k in commute};ref.need(len(days)==30 and all(d.weekday()<5 for d in days) and all(30<km(k,'s-home')<50 for k in commute),'commute coverage')
    if case=='small-visits':ref.need([len(e['members']) for e in es]==[5,5,4] and same,'small visits coverage')
    if case=='at-sea':ref.need([e['destination']['city'] is None for e in es]==[False,True,False],'sea coverage')


def verify(raw,sidecar):
    d=ref.load(raw);t=ref.strict_json(sidecar);ref.obj(t,'schema data_class case library_sha256 assignment events actions test_clock expected_trip_proposals expected_core_trips')
    ref.need(t['schema']=='a141-boundary-truth/1' and t['data_class']=='synthetic' and t['case'] in CASES and t['library_sha256']==sha256(raw).hexdigest(),'sidecar binding')
    A={a['id']:a for a in d['assets']};ref.need(set(t['events'])==set(A)==set(t['assignment']),'asset partition')
    E={e['id']:e for e in d['truth']['episodes']};H=set(d['truth']['home_assets']);members={k:e for e,v in E.items() for k in v['members']}
    for k,a in A.items():
        x=ref.obj(t['events'][k],'role episode capture');ref.key(x['capture']);q=ref.obj(t['assignment'][k],'actor place');ref.need(q['place'] in PLACES,'physical place')
        ref.need(a['location'] is None or a['location']==loc(q['place']),'physical place alias')
        ref.enum(x['role'],'home travel shared unassigned airport commute')
        ref.need((k in H)==(x['role']=='home') and (k in members)==(x['role']=='travel'),'truth role mismatch')
        ref.need(x['episode']==members.get(k),'episode membership')
        if k in members:
            e=E[members[k]];day=ref.local_day(a);ref.need(day is not None and ref.day(e['start'])<=day<=ref.day(e['end']),'local episode day')
    ref.need(t['test_clock']=='2025-01-01T00:00:00Z','clock pin')
    groups=[sorted(e['members']) for e in sorted(E.values(),key=lambda e:(e['start'],e['id']))]
    airport={k for k,x in t['events'].items() if x['role']=='airport'};commute={k for k,x in t['events'].items() if x['role']=='commute'}
    proposal=None;core=None;case=t['case']
    ref.need((not airport or case=='home-airport') and (not commute or case=='commute'),'role outside its rule world')
    if case in SEPARATE:proposal=core=groups
    if case in ONE_TRIP:core=[sorted(members)];proposal=[sorted(set(members)|airport)]
    if case in NO_TRIP:proposal=[];core=None if case=='commute' else []
    if case=='small-visits':proposal=core=[g for g in groups if len(g)>=5]
    if case in ('four','five'):
        ref.need(len(groups)==1 and len(groups[0])==(4 if case=='four' else 5),'core threshold witness')
        proposal=core=[] if case=='four' else groups
    for field,want in [('expected_trip_proposals',proposal),('expected_core_trips',core)]:
        got=t[field]
        if want is None:ref.need(got is None,'unjustified exact expectation')
        else:
            ref.need(type(got) is list,'missing expected groups');seen=set()
            for g in got:
                ids=ref.unique(g,set(members)|airport);ref.need(ids and not ids&seen,'invalid expected groups');seen|=ids
            ref.need(sorted(map(sorted,got))==sorted(want),'wrong expected groups')
    if case.startswith('sparse-home'):
        hd={ref.local_day(A[k]) for k in H};td={ref.local_day(A[k]) for k in members}
        ref.need(len(hd)==6 and len(td)==36 and len(E)==9,'sparse-home coverage')
        ref.need(set(d['truth']['confirmed_home_assets'])==(set() if case=='sparse-home' else H),'home confirmation mode')
    if case=='unnamed-three':ref.need(len(E)==3 and all(e['destination']['city'] is None for e in E.values()),'unnamed coverage')
    if case.startswith('dst-'):
        a=[A[k] for k in members];ref.need({v['offset_minutes'] for v in a}=={60,120},'DST offsets')
        spring=case=='dst-spring';day='2024-03-31' if spring else '2024-10-27'
        for v in a:
            utc=ref.timestamp(v['captured_at']);ref.need(utc.date().isoformat()==day and v['offset_minutes']==((60 if spring else 120) if utc.hour==0 else (120 if spring else 60)),'DST transition mismatch')
    if case=='eight-years':ref.need({ref.local_day(A[k]).year for k in H}==set(range(2017,2025)),'year coverage')
    rule_world(case,A,H,E,airport,commute)
    # Actions are planned synthetic harness requests, never evidence of execution.
    ref.need(type(t['actions']) is list and all(type(v) is dict and v.get('op') in ('answer_if_present','reanalyze','withdraw_if_present','preview','apply_if_confirmed','undo_if_applied','partial_import','pause','resume','full_import','restart','reanalyze_after_cooldown') for v in t['actions']),'invalid action plan')
    result=verify_travel(raw,t['assignment']);ref.need(result['status']!='INVALID_GENERATOR','infeasible fixture')
    return dict(case=t['case'],assets=len(A),episodes=len(E),travel=result['status'],travel_checks=result['checks'],actions=len(t['actions']),exact_groups=t['expected_trip_proposals'] is not None or t['expected_core_trips'] is not None)
