"""Deterministic A141 r4 boundary panel; no App code, no media, no external jobs."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from copy import deepcopy
import reference as ref
from contract_v2 import canonical
from generator_r4_checks import verify_travel

CASES = ('sparse-home','sparse-home-confirmed','dst-spring','dst-fall','eight-years','unnamed-three',
         'gap-three','gap-four','gap-home','answers','multi-target','albums',
         'media','empty','four','five','large','lifecycle')
UTC = timezone.utc
PLACES = {'s-home': (20,10,'s-home','s-land1'),
          's-away': (40,30,'s-away','s-land2'),
          's-other': (-10,70,'s-other','s-land3'),
          's-unnamed': (35,35,None,None)}


def loc(p):
    lat,lon,city,country=PLACES[p]
    return dict(lat=lat,lon=lon,city=city,country=country)


def at(day,h=12,m=0):
    return datetime.fromisoformat(day).replace(hour=h,minute=m,tzinfo=UTC)


class Plan:
    def __init__(self,case,app_commit,generator_blob,spec_blob):
        self.case=case;self.assignment={};self.events={};self.actions=[];self.expected=None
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

    def home(self,day):return self.photo(at(day),'s-home')

    def finish(self):
        raw=canonical(self.d);ref.load(raw)
        truth=dict(schema='a141-boundary-truth/1',data_class='synthetic',case=self.case,library_sha256=sha256(raw).hexdigest(),
                   assignment=self.assignment,events=self.events,actions=self.actions,test_clock='2025-01-01T00:00:00Z',
                   expected_trip_proposals=self.expected,expected_core_trips=None if self.case not in ('four','five') else self.expected)
        if self.case in ('four','five'):truth['expected_trip_proposals']=None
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
        p.expected=[members]
    elif case=='eight-years':
        for year in range(2017,2025):
            p.home('%d-01-01'%year);p.home('%d-12-01'%year)
        for year in (2017,2020,2024):p.trip('%d-06-10'%year,'s-away')
        p.expected=[e['members'] for e in p.d['truth']['episodes']]
    elif case=='unnamed-three':
        p.home('2024-01-01');p.home('2024-12-01')
        for month in (2,5,8):
            p.trip('2024-%02d-10'%month,'s-unnamed');p.home('2024-%02d-14'%month)
        p.expected=[e['members'] for e in p.d['truth']['episodes']]
    elif case.startswith('gap-'):
        p.home('2024-01-01');a=p.trip('2024-02-01','s-away');b=p.trip('2024-02-06' if case=='gap-four' else '2024-02-05','s-other');p.home('2024-03-01')
        if case=='gap-home':p.home('2024-02-03')
        p.expected=[a+b] if case=='gap-three' else [a,b] if case=='gap-home' else None
    elif case=='answers':
        p.home('2024-01-01')
        for month in (2,4,6,8):p.trip('2024-%02d-10'%month,'s-away',days=4);p.home('2024-%02d-20'%month)
        # Requested harness actions, not a record that the App displayed a question.
        p.actions=[dict(op='answer_if_present',target='s-away',value='no'),dict(op='reanalyze'),dict(op='withdraw_if_present',target='s-away'),dict(op='reanalyze')]
    elif case=='multi-target':
        p.home('2024-01-01');a=p.trip('2024-02-01','s-away',days=2);b=p.trip('2024-02-04','s-other',days=2);p.home('2024-03-01');p.expected=[a+b]
        # Shared photo is independently attributed, not evidence that the owner returned.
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
    elif case=='empty':p.expected=[]
    elif case in ('four','five'):
        p.home('2024-01-01');a=p.trip('2024-02-01','s-away',n=4 if case=='four' else 5);p.home('2024-03-01');p.expected=[] if case=='four' else [a]
    elif case=='large':
        for i in range(10000):p.photo(at('2024-01-01')+timedelta(minutes=i),'s-home')
        p.trip('2024-03-01','s-away',days=5,n=20)
    elif case=='lifecycle':
        p.home('2024-01-01');p.trip('2024-02-01','s-away',days=5);p.home('2024-03-01');p.actions=[dict(op='partial_import',through='2024-02-03'),dict(op='pause'),dict(op='resume'),dict(op='full_import'),dict(op='restart'),dict(op='reanalyze_after_cooldown')]
    else:raise ValueError('unknown scenario')
    return p.finish()


def verify(raw,sidecar):
    d=ref.load(raw);t=ref.strict_json(sidecar);ref.obj(t,'schema data_class case library_sha256 assignment events actions test_clock expected_trip_proposals expected_core_trips')
    ref.need(t['schema']=='a141-boundary-truth/1' and t['data_class']=='synthetic' and t['case'] in CASES and t['library_sha256']==sha256(raw).hexdigest(),'sidecar binding')
    A={a['id']:a for a in d['assets']};ref.need(set(t['events'])==set(A)==set(t['assignment']),'asset partition')
    E={e['id']:e for e in d['truth']['episodes']};H=set(d['truth']['home_assets']);members={k:e for e,v in E.items() for k in v['members']}
    for k,a in A.items():
        x=ref.obj(t['events'][k],'role episode capture');ref.key(x['capture']);q=ref.obj(t['assignment'][k],'actor place');ref.need(q['place'] in PLACES,'physical place')
        ref.need(a['location'] is None or a['location']==loc(q['place']),'physical place alias')
        ref.enum(x['role'],'home travel shared unassigned')
        ref.need((k in H)==(x['role']=='home') and (k in members)==(x['role']=='travel'),'truth role mismatch')
        ref.need(x['episode']==members.get(k),'episode membership')
        if k in members:
            e=E[members[k]];day=ref.local_day(a);ref.need(day is not None and ref.day(e['start'])<=day<=ref.day(e['end']),'local episode day')
    ref.need(t['test_clock']=='2025-01-01T00:00:00Z','clock pin')
    groups=[sorted(e['members']) for e in sorted(E.values(),key=lambda e:(e['start'],e['id']))]
    proposal=None;core=None;case=t['case']
    if case in ('dst-spring','dst-fall','eight-years','unnamed-three','gap-home'):proposal=groups
    if case in ('gap-three','multi-target'):proposal=[sorted(members)]
    if case=='empty':proposal=[]
    if case in ('four','five'):
        ref.need(len(groups)==1 and len(groups[0])==(4 if case=='four' else 5),'core threshold witness')
        core=[] if case=='four' else groups
    for field,want in [('expected_trip_proposals',proposal),('expected_core_trips',core)]:
        got=t[field]
        if want is None:ref.need(got is None,'unjustified exact expectation')
        else:
            ref.need(type(got) is list,'missing expected groups');seen=set()
            for g in got:
                ids=ref.unique(g,set(members));ref.need(ids and not ids&seen,'invalid expected groups');seen|=ids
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
    # Actions are planned synthetic harness requests, never evidence of execution.
    ref.need(type(t['actions']) is list and all(type(v) is dict and v.get('op') in ('answer_if_present','reanalyze','withdraw_if_present','preview','apply_if_confirmed','undo_if_applied','partial_import','pause','resume','full_import','restart','reanalyze_after_cooldown') for v in t['actions']),'invalid action plan')
    result=verify_travel(raw,t['assignment']);ref.need(result['status']!='INVALID_GENERATOR','infeasible fixture')
    return dict(case=t['case'],assets=len(A),episodes=len(E),travel=result['status'],travel_checks=result['checks'],actions=len(t['actions']),exact_groups=t['expected_trip_proposals'] is not None or t['expected_core_trips'] is not None)
