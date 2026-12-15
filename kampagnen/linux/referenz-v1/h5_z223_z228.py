"""Independent targeted H5 expectations; no Swift implementation or result as truth."""
from datetime import date, timedelta
import argparse
import json
import hashlib
from pathlib import Path

COUNTS = 'assets photos videos scoped_assets excluded ignored ring_total ring_sorted ring_unsorted trip_count city_album_count month_album_count original_changes'.split()
START = date(2024, 1, 1)
APP_PIN = '4aaf9847f964f9c07fed11130d91f83a61e4b55f'

def source_blob():
    raw=Path(__file__).read_bytes()
    return hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
HOME = dict(lat=0.0, lon=0.0, city='s-H', country='s-C')
AWAY = dict(lat=6.0, lon=6.0, city='s-X', country='s-C')


def make_case(starts, duration, home_period, *, response='none', seed=0):
    """All dates and coordinates are artificial; eight photos per away day."""
    d = dict(schema='a137-library/1', data_class='synthetic', calendar='gregorian',
             provenance=dict(seed=str(seed), app_commit=APP_PIN, generator_blob=source_blob(),
                             fixture_blob=source_blob(), profile='handwritten'),
             settings=dict(scope_year=None, trips=True, cities=True, months=False,
                           home_album=False, main_areas=['trips','cities']),
             assets=[], albums=[], truth=dict(home_assets=[], home_cities=['s-H'],
                 home_country='s-C', confirmed_home_assets=[], episodes=[]))
    def day(i): return (START + timedelta(days=i)).isoformat()
    def photo(i, loc, j):
        k='s-p'+str(len(d['assets']))
        d['assets'].append(dict(id=k, kind='photo', subtypes=[], captured_at=day(i)+f'T{10+j:02d}:00:00Z',
                                offset_minutes=0, location=loc.copy(), ignored=False, excluded=False))
        return k
    away={j for i in starts for j in range(i,i+duration)}
    for i in range(0,366,home_period):
        if i not in away:
            d['truth']['home_assets'].append(photo(i,HOME,0))
    for i,begin in enumerate(starts):
        members=[photo(j,AWAY,k) for j in range(begin,begin+duration) for k in range(8)]
        d['truth']['episodes'].append(dict(id='s-e'+str(i), start=day(begin), end=day(begin+duration-1),
            destination=AWAY.copy(), members=members, purpose='everyday' if response=='home' else 'vacation',
            answer=response))
    if response=='home':
        d['truth']['home_cities'].append('s-X')
    return d


def grid():
    for period in (14,21,30):
        for n in range(5,11):
            yield f'h5-grid-{period}-{n}', make_case([10+(330*i)//n for i in range(n)],8,period,seed=period*100+n)
    yield 'h5-two-short', make_case([10,130],2,30,seed=1)
    yield 'h5-three-short', make_case([10,130,250],2,30,seed=2)
    yield 'h5-home-response', make_case([10,80,150,220],8,30,response='home',seed=3)
    yield 'h5-four-close', make_case([10,15,20,25],4,1,seed=4)


def expectation(d):
    """For the targeted same-destination, clean, disjoint, within-year profile only.

    Return semantic expectations separately from exact proposal counts. An uncertain
    trip boundary is never permission to hide the whole episode. This is not a
    general location classifier; reject inputs outside the narrow H5 domain.
    """
    if d['schema']!='a137-library/1' or d['data_class']!='synthetic':
        raise ValueError('not a synthetic v1 library')
    if not d['settings']['trips'] or not d['settings']['cities'] or d['settings']['months'] or d['settings']['scope_year'] is not None:
        raise ValueError('H5 needs trips/cities enabled, months off and all years')
    if any(a['offset_minutes']!=0 or a['ignored'] or a['excluded'] or a['captured_at'] is None for a in d['assets']):
        raise ValueError('H5 isolates UTC clean unfiltered assets')
    episodes=sorted(d['truth']['episodes'],key=lambda x:x['start'])
    if not episodes: raise ValueError('empty H5 episodes')
    assets={a['id']:a for a in d['assets']}
    locs={(e['destination']['lat'],e['destination']['lon'],e['destination']['city']) for e in episodes}
    durations=[(date.fromisoformat(e['end'])-date.fromisoformat(e['start'])).days+1 for e in episodes]
    if len(locs)!=1 or min(durations)<1 or (date.fromisoformat(episodes[-1]['end'])-date.fromisoformat(episodes[0]['start'])).days>=365:
        raise ValueError('outside H5 same-place/year domain')
    if any(a['end']>=b['start'] for a,b in zip(episodes,episodes[1:])):raise ValueError('overlap')
    if len({k for e in episodes for k in e['members']})!=sum(len(e['members']) for e in episodes):raise ValueError('overlapping members')
    if any(any(not e['start'] <= assets[k]['captured_at'][:10] <= e['end'] or assets[k]['location'] is None for k in e['members']) for e in episodes):
        raise ValueError('missing episode evidence')
    if any(len(e['members'])<10 or any(assets[k]['excluded'] or assets[k]['ignored'] or assets[k]['kind']!='photo' or assets[k]['subtypes'] for k in e['members']) for e in episodes):
        raise ValueError('H5 isolates clean media, R2 not tested')
    home_dates={assets[k]['captured_at'][:10] for k in d['truth']['home_assets'] if assets[k]['captured_at'] is not None and assets[k]['location'] is not None and not assets[k]['excluded'] and not assets[k]['ignored'] and assets[k]['kind']=='photo' and not assets[k]['subtypes']}
    gaps=sum(any(a['end']<h<b['start'] for h in home_dates) for a,b in zip(episodes,episodes[1:]))
    answers={e['answer'] for e in episodes};purposes={e['purpose'] for e in episodes}
    city=episodes[0]['destination']['city'];members=[sorted(e['members']) for e in episodes]
    if answers=={'home'} and purposes=={'everyday'}:
        return dict(trips=[],city=None,city_members=[],forbidden=members,question='NOT_REQUIRED_CONFIRMED_HOME',home_days=len(home_dates),separators=gaps,planned=len(episodes))
    if answers!={'none'} or purposes!={'vacation'}:raise ValueError('mixed/contradictory purpose and response not decided')
    short=[i for i,n in enumerate(durations) if n<=3]
    routine=set(short) if len(short)>=3 else set()
    trips=[members[i] for i in range(len(episodes)) if i not in routine]
    cm=sorted(k for i in routine for k in members[i])
    question='NOT_REQUIRED_BY_H5'
    if len(trips)>=4:
        question='REQUIRED_BY_E30_53'
        # Candidate band under discussion for R1, not a 28-day product rule.
        if (date.fromisoformat(episodes[-1]['start'])-date.fromisoformat(episodes[0]['start'])).days<28:
            question='R1_PENDING_LT28_DAY_SPAN'
    return dict(trips=trips,city=city if routine else None,city_members=cm,forbidden=[members[i] for i in sorted(routine)],
                question=question,home_days=len(home_dates),separators=gaps,planned=len(episodes))


def response_effect(answer):
    """Separate semantic control for a genuine user answer. v1 has no travel value."""
    if answer=='home':return {'ordinary_home_trip':False,'vacation_trip':None,'repeat_question':None}
    if answer=='travel':return {'ordinary_home_trip':None,'vacation_trip':True,'repeat_question':None}
    raise ValueError('unknown response')


def result(d, raw):
    """Project a validated library to the A137 result contract."""
    e = expectation(d)
    assets = d['assets']
    trips = []
    cities = []
    questions = []
    constraints = []
    unknowns = ['H5_GENERAL_SEGMENTATION_UNSPECIFIED', 'H5_OTHER_CITY_ALBUM_COMPLETENESS_UNSPECIFIED',
                'H5_RING_NOT_SPECIFIED', 'H5_LOCAL_CLOCK_NOT_TESTED']
    def rule(name, kind, members=(), key=None, detail=''):
        constraints.append(dict(rule=name,kind=kind,members=sorted(members),key=key,detail=detail))
    ep = {frozenset(x['members']):x for x in d['truth']['episodes']}
    for members in e['trips']:
        x=ep[frozenset(members)]
        trips.append(dict(members=members,start=x['start'],end=x['end']))
        rule('E30-52/53','trip_contains',members,detail='vacation must remain visible independent of home photo density')
    if e['city'] is not None:
        cities.append(dict(key=e['city'],members=e['city_members']))
        rule('E30-50','city_contains',e['city_members'],e['city'], 'routine short stays must be visible in city album')
    for members in e['forbidden']:
        rule('E30-50' if e['city'] is not None else 'H5-Z207','trip_forbidden',members,detail='short routine or explicitly confirmed ordinary home')
    if e['question']=='REQUIRED_BY_E30_53':
        m=sorted(k for group in e['trips'] for k in group)
        questions.append(dict(members=m))
        rule('E30-53','question_required',m,detail='at least one question for recurring destination')
    elif e['question']=='R1_PENDING_LT28_DAY_SPAN':
        unknowns.append('R1_PENDING_LT28_DAY_SPAN')
    else:
        unknowns.append('H5_OTHER_QUESTION_POLICY_UNSPECIFIED')
    if e['separators']<e['planned']-1 and len(trips)>1:
        unknowns.append('R3_TRIP_SEPARATION_NOT_OBSERVED')
    rule('DECISIONS-18','month_forbidden',detail='month area disabled in H5 fixture')
    counts=dict.fromkeys(COUNTS)
    counts.update(assets=len(assets),photos=sum(a['kind']=='photo' for a in assets),videos=sum(a['kind']=='video' for a in assets),
                  scoped_assets=len(assets),excluded=0,ignored=0,month_album_count=0,original_changes=0)
    return dict(schema='a137-result/1',data_class='synthetic',producer='reference',fixture_sha256=hashlib.sha256(raw).hexdigest(),
                trips=trips,city_albums=cities,month_albums=[],questions=questions,counts=counts,
                constraints=sorted(constraints,key=lambda x:(x['kind'],x['key'] or '',x['members'],x['rule'])),unknowns=sorted(unknowns))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path);args=p.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
        if any(args.out.iterdir()):p.error('empty output directory required')
    for name,d in grid():
        e=expectation(d)
        if args.out:(args.out/(name+'.library.json')).write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
        print(name, e['planned'], len(e['trips']), int(e['city'] is not None), e['question'], e['home_days'],e['separators'])

if __name__=='__main__': main()
