"""Seeded A141 r4 extension: independent synthetic cases, separate from fixed panel.
A variant seed identifies one generated scenario, never an old campaign seed.
No native execution, no real media, no product gate.
"""
import argparse
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
import panel_r4 as p
import reference as ref
from contract_v2 import canonical
from generator_r4_checks import verify_travel

PROFILES=('years-3','years-5','years-10','gap-0','gap-1','gap-2','shots-1','shots-9',
          'shots-10','size-3000','size-50000','home-14','home-30','unnamed-varied')
MASK=(1<<64)-1


class Random:
    def __init__(self,seed):self.state=seed
    def next(self,n):
        self.state=(self.state+0x9E3779B97F4A7C15)&MASK;z=self.state
        z=((z^(z>>30))*0xBF58476D1CE4E5B9)&MASK;z=((z^(z>>27))*0x94D049BB133111EB)&MASK
        return (z^(z>>31))%n


def digest(raw):return sha256(raw).hexdigest()


def generate(profile,seed,*,app_commit,generator_blob,spec_blob):
    ref.enum(profile,' '.join(PROFILES));ref.integer(seed,0,MASK)
    for value in (app_commit,generator_blob,spec_blob):ref.pin(value,40)
    rng=Random(seed);world=p.Plan('four',app_commit,generator_blob,spec_blob)
    world.case=profile;world.d['provenance']['seed']=str(seed)
    day=1+rng.next(10);n=5+rng.next(8);core=None;proposal=None
    def home(s):world.home(s)
    def trip(s,place,days=1,shots=n):return world.trip(s,place,days=days,n=shots)
    if profile.startswith('years-'):
        years=int(profile.split('-')[1]);first=2025-years
        for year in range(first,2025):home('%d-01-01'%year);home('%d-12-01'%year)
        for year in (first,first+years//2,2024):trip('%d-06-%02d'%(year,day),'s-away')
        proposal=[e['members'] for e in world.d['truth']['episodes']]
    elif profile.startswith('gap-'):
        gap=int(profile.split('-')[1]);home('2024-01-01');t=p.at('2024-02-%02d'%day)
        a=trip(t.date().isoformat(),'s-away');b=trip((t+timedelta(days=gap+1)).date().isoformat(),'s-other');home('2024-03-01');proposal=[a+b]
    elif profile.startswith('shots-'):
        count=int(profile.split('-')[1]);home('2024-01-01');a=trip('2024-02-%02d'%day,'s-away',shots=count);home('2024-03-01');core=[] if count<5 else [a]
    elif profile.startswith('size-'):
        count=int(profile.split('-')[1]);t=p.at('2024-01-01')
        # Dense but distinct capture instants in a controlled home block.
        for i in range(count-100):world.photo(t+timedelta(seconds=i*10),'s-home')
        trip('2024-04-%02d'%day,'s-away',days=5,shots=20)
    elif profile.startswith('home-'):
        step=int(profile.split('-')[1]);home('2024-01-01');home('2024-01-02');home('2024-12-01');home('2024-12-02')
        t=p.at('2024-02-%02d'%day)
        for i in range(6):trip((t+timedelta(days=step*i)).date().isoformat(),'s-away',days=4)
        world.d['truth']['confirmed_home_assets']=[]
    elif profile=='unnamed-varied':
        home('2024-01-01');home('2024-12-01')
        for month in (2,5,8):trip('2024-%02d-%02d'%(month,day),'s-unnamed');home('2024-%02d-25'%month)
        trip('2024-10-%02d'%day,'s-other');proposal=[e['members'] for e in world.d['truth']['episodes']]
    if proposal is None:proposal=core
    else:core=proposal
    raw=canonical(world.d);ref.load(raw)
    t=dict(schema='a141-variant-truth/1',data_class='synthetic',case=profile,seed=str(seed),library_sha256=digest(raw),
           assignment=world.assignment,events=world.events,actions=[],test_clock='2025-01-01T00:00:00Z',
           expected_trip_proposals=proposal,expected_core_trips=core)
    return raw,canonical(t)


def verify(raw,side):
    d=ref.load(raw);t=ref.obj(ref.strict_json(side),'schema data_class case seed library_sha256 assignment events actions test_clock expected_trip_proposals expected_core_trips')
    case=t['case'];ref.enum(case,' '.join(PROFILES));ref.need(t['schema']=='a141-variant-truth/1' and t['data_class']=='synthetic' and t['seed']==d['provenance']['seed'] and t['library_sha256']==digest(raw),'variant binding')
    ref.need(t['actions']==[] and t['test_clock']=='2025-01-01T00:00:00Z','variant context')
    ref.need(d['settings']==dict(scope_year=None,trips=True,cities=False,months=False,home_album=False,main_areas=['trips']) and not d['albums'],'uncontrolled settings')
    A={a['id']:a for a in d['assets']};H=set(d['truth']['home_assets']);E=sorted(d['truth']['episodes'],key=lambda x:x['start']);T={k:e for e in E for k in e['members']}
    ref.need(set(A)==set(t['assignment'])==set(t['events'])==H|set(T),'complete partition')
    captures=set();instants=set()
    ref.need(set(d['truth']['confirmed_home_assets'])==(set() if case.startswith('home-') else H),'home confirmation mode')
    for k,a in A.items():
        q=ref.obj(t['assignment'][k],'actor place');x=ref.obj(t['events'][k],'role episode capture')
        ref.need(q['actor']=='s-owner' and q['place'] in p.PLACES and a['location']==p.loc(q['place']),'physical place or actor')
        ref.need(a['kind']=='photo' and not a['subtypes'] and not a['ignored'] and not a['excluded'] and a['offset_minutes']==0,'uncontrolled asset')
        ref.key(x['capture']);ref.need(x['capture'] not in captures,'nonindependent captures');captures.add(x['capture'])
        instant=ref.timestamp(a['captured_at']);ref.need(instant not in instants,'duplicate capture instant');instants.add(instant)
        if k in H:ref.need(x['role']=='home' and x['episode'] is None and q['place']=='s-home','home truth')
        else:ref.need(x['role']=='travel' and x['episode']==T[k]['id'] and a['location']==T[k]['destination'],'travel truth')
    for e in E:
        days=[ref.local_day(A[k]) for k in e['members']];ref.need(min(days)==ref.day(e['start']) and max(days)==ref.day(e['end']) and e['purpose']=='vacation' and e['answer']=='none','episode bounds')
    home_days={ref.local_day(A[k]) for k in H};groups=[sorted(e['members']) for e in E];core=None;proposal=None
    if case.startswith('years-'):
        n=int(case.split('-')[1]);ref.need({x.year for x in home_days}==set(range(2025-n,2025)) and len(E)==3 and {ref.day(e['start']).year for e in E}=={2025-n,2025-n+n//2,2024},'year coverage');proposal=groups
    elif case.startswith('gap-'):
        n=int(case.split('-')[1]);ref.need(len(E)==2 and (ref.day(E[1]['start'])-ref.day(E[0]['end'])).days-1==n and E[0]['destination']!=E[1]['destination'] and not any(ref.day(E[0]['end'])<x<ref.day(E[1]['start']) for x in home_days),'gap coverage');proposal=[sorted(T)]
    elif case.startswith('shots-'):
        n=int(case.split('-')[1]);ref.need(len(E)==1 and len(groups[0])==n,'shot coverage');core=[] if n<5 else groups
    elif case.startswith('size-'):
        ref.need(len(A)==int(case.split('-')[1]) and len(T)==100 and len(E)==1,'size coverage')
    elif case.startswith('home-'):
        n=int(case.split('-')[1]);ref.need(len(home_days)==4 and len(E)==6 and not d['truth']['confirmed_home_assets'] and all((ref.day(b['start'])-ref.day(a['start'])).days==n for a,b in zip(E,E[1:])),'sparse home coverage')
    elif case=='unnamed-varied':
        unnamed=[e for e in E if e['destination']['city'] is None];ref.need(len(E)==4 and len(unnamed)==3 and all(e['destination']==unnamed[0]['destination'] for e in unnamed),'unnamed coverage');proposal=groups
    if proposal is None:proposal=core
    else:core=proposal
    for field,want in [('expected_core_trips',core),('expected_trip_proposals',proposal)]:
        got=t[field]
        if want is None:ref.need(got is None,'unjustified expected group')
        else:
            ref.seq(got);seen=set()
            for g in got:
                s=ref.unique(g,set(T));ref.need(s and not s&seen,'duplicate/empty group');seen|=s
            ref.need(sorted(map(sorted,got))==sorted(want),'wrong expected group')
    ref.need(all(len(e['members'])>=5 for e in E) or case=='shots-1','unexpected small visit')
    res=verify_travel(raw,t['assignment']);ref.need(res['status']=='PASS','unproven travel')
    return dict(case=case,assets=len(A),episodes=len(E),travel='PASS',travel_checks=res['checks'],actions=0,exact_groups=core is not None or proposal is not None)


def build(profile,seed,**pins):
    raw,side=generate(profile,seed,**pins);stats=verify(raw,side);d=ref.load(raw);t=ref.strict_json(side)
    observed=canonical(dict(schema='a141-boundary-input/1',data_class='synthetic',test_clock=t['test_clock'],assets=d['assets'],albums=d['albums'],settings=d['settings'],burst_ids={a['id']:None for a in d['assets']}))
    actions=canonical(dict(schema='a141-boundary-actions/1',data_class='synthetic',actions=[],confirmed_home_locations=[p.loc('s-home')] if d['truth']['confirmed_home_assets'] else []))
    files={'reference/'+profile+'.json':raw,'truth/'+profile+'.json':side,'input/'+profile+'.json':observed,'actions/'+profile+'.json':actions}
    row=dict(stats,seed=str(seed),fixture_sha256=digest(raw),truth_sha256=digest(side),input_sha256=digest(observed),actions_sha256=digest(actions))
    manifest=dict(schema='a141-variant-manifest/1',data_class='synthetic',cases=[row],not_a_gate=True,**pins)
    return files,manifest


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('profile',choices=PROFILES);a.add_argument('seed',type=int);a.add_argument('output',type=Path)
    for k in ('app-commit','generator-blob','spec-blob'):a.add_argument('--'+k,required=True)
    x=a.parse_args();files,m=build(x.profile,x.seed,app_commit=x.app_commit,generator_blob=x.generator_blob,spec_blob=x.spec_blob)
    x.output.mkdir(exist_ok=False)
    for name in ('reference','truth','input','actions'):(x.output/name).mkdir()
    for name,raw in files.items():(x.output/name).write_bytes(raw)
    (x.output/'manifest.json').write_bytes(canonical(m)+b'\n')


if __name__=='__main__':main()
