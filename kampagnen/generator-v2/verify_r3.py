"""Independent checks of A141 truth and reference compatibility. Synthetic only."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
import argparse, hashlib, json, math, sys, time
from concurrent.futures import ProcessPoolExecutor
import generator_r3 as g

SPEC='4f32339ec7d3a34d9cf645af496dc149411125c3'

def check(ok,msg):
    if not ok:raise AssertionError(msg)

def asdate(s):return date.fromisoformat(s)

def instant(a):return datetime.fromisoformat(a['captured_at'].replace('Z','+00:00'))

def dist(a,b):
    p,q=math.radians(a['lat']),math.radians(b['lat']);dx=math.radians(b['lon']-a['lon'])
    return 6371*2*math.asin(math.sqrt(min(1,math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(dx/2)**2)))

def check_truth(d,t):
    check(t['library_sha256']==g.sha(g.canonical(d)),'input fingerprint')
    obs=g.observations(d,t);burst_ids=obs['burst_ids'];check(set(burst_ids)=={a['id'] for a in d['assets']},'observations coverage')
    A={a['id']:a for a in d['assets']};E={e['id']:e for e in t['episodes']};X={x['episode']:x for x in t['expected']}
    check(len(A)==len(d['assets']) and len(E)==len(t['episodes']) and set(E)==set(X),'unique keys')
    check(len(g.canonical(d))<=16*1024*1024 and len(A)<=100000,'v1 resource limit')
    homes={};seen=set();events=set();ep_members=defaultdict(set);clean=defaultdict(set);gps=defaultdict(set);possible=defaultdict(set);alt=defaultdict(set);home=set();positions=[]
    for h in t['home_intervals']:
        day=asdate(h['start']);end=asdate(h['end'])
        while day<=end:
            check(day not in homes,'home interval overlap');homes[day]=h['place'];day+=timedelta(days=1)
    check(set(homes)=={g.BASE+timedelta(days=j) for j in range(g.N)},'home interval coverage')
    for ev in t['events']:
        eid=ev['id'];members=set(ev['members']);day=asdate(ev['day']);p=ev['place'];ctx=ev['context']
        check(eid not in events and members and len(members)==len(ev['members']) and members<=A.keys() and not seen&members,'partition');events.add(eid);seen|=members
        if ctx=='home':check(p==homes[day] and ev['episode'] is None,'home assignment');home|=members
        if ctx=='commute':check(ev['episode'] is None and p!=homes[day],'commute assignment')
        if ctx=='travel':
            ep=f"s-e{ev['episode']}";e=E[ep];check(asdate(e['start'])<=day<=asdate(e['end']) and e['destination']['city']==f's-p{p}' and p!=homes[day],'episode date/place');ep_members[ep]|=members
        else:ep=None
        dated=[]
        for k in members:
            a=A[k];z=a['location']
            if z:check(z['city']==f's-p{p}' and dist(z,g.loc(p))<=.16,'synthetic jitter')
            if a['captured_at']:
                check(a['offset_minutes']==g.clock(p,day),'offset')
                ts=instant(a);loc=ts+timedelta(minutes=a['offset_minutes']);check(loc.date()==day and (loc.hour<2 or loc.hour>=6),'local day/window');dated.append(ts)
                positions.append((ts,p))
            else:check(a['offset_minutes'] is None,'null time')
            if ep and z and a['captured_at'] and not (a['ignored'] or a['excluded']) and a['kind']=='photo':
                if not a['subtypes']:clean[ep].add(k);gps[ep].add(k if ev['capture_kind']=='rapid' else eid);alt[ep].add(eid)
                if a['subtypes']==['live']:possible[ep].add(eid)
        check(ev['capture_kind'] in ('single','burst','rapid') and (len(members)>1)==(ev['capture_kind']!='single'),'capture kind')
        check(all(burst_ids[k]==(eid if ev['capture_kind']=='burst' else None) for k in members),'observed burst id')
        if len(members)>1:
            check(all(A[k]['kind']=='photo' and not A[k]['subtypes'] for k in members),'burst type')
            if dated:check(len(dated)==len(members) and (max(dated)-min(dated)).total_seconds()==len(members)-1,'burst timing')
    check(seen==A.keys() and home==set(d['truth']['home_assets']),'all media accounted for')
    # Adjacent observable locations must be reachable under the synthetic conservative model.
    positions.sort()
    for (a,p),(b,q) in zip(positions,positions[1:]):
        if p!=q:
            km=dist(g.loc(p),g.loc(q));check((b-a).total_seconds()/3600>=min(km/250,.5+km/900),'impossible observed transition')
    for x in t['expected']:
        ep=x['episode'];e=E[ep];check(set(e['members'])==ep_members[ep],'episode truth coverage')
        check(x['independent_gps']==len(gps[ep]) and x['possible_with_live']==len(gps[ep]|possible[ep]) and set(x['eligible_event_ids'])==gps[ep] and set(x['required_clean_members'])==clean[ep],'independent counts')
        # Independent rule reconstruction from episode dates and destinations, not generator grouping.
        dur=lambda v:(asdate(v['end'])-asdate(v['start'])).days+1
        same=[v for v in E.values() if dist(e['destination'],v['destination'])<4.99 and abs((asdate(e['start'])-asdate(v['start'])).days)<365]
        short=[v for v in same if dur(v)<=3]
        if dur(e)<=3 and len(short)>=3:
            expected='routine_city' if sum(len(gps[v['id']]) for v in short)>=10 else 'routine_city_threshold_unresolved'
        else:expected='own_trip' if len(gps[ep])>=5 else 'no_own_trip' if len(gps[ep]|possible[ep])<5 else 'live_eligibility_unresolved'
        check(x['decision']==expected,'policy decision')
        q='required' if not expected.startswith('routine') and len(same)>=4 and sum(len(gps[v['id']]) for v in same)>=10 else 'unspecified' if len(same)>=4 else 'not_required'
        check(x['question']==q,'question')
        z=x['alternative_grouped_capture'];n=len(alt[ep]);poss=len(alt[ep]|possible[ep])
        if dur(e)<=3 and len(short)>=3:ad='routine_city' if sum(len(alt[v['id']]) for v in short)>=10 else 'routine_city_threshold_unresolved'
        else:ad='own_trip' if n>=5 else 'no_own_trip' if poss<5 else 'live_eligibility_unresolved'
        aq='required' if not ad.startswith('routine') and len(same)>=4 and sum(len(alt[v['id']]) for v in same)>=10 else 'unspecified' if len(same)>=4 else 'not_required'
        check(z==dict(independent_gps=n,possible_with_live=poss,decision=ad,question=aq),'alternative interpretation')
    check({v['id']:set(v['members']) for v in d['truth']['episodes']}=={k:v for k,v in clean.items() if v},'v1 projection')
    for a in d['albums']:check(set(a['members'])<=A.keys() and a['members'],'existing album')
    return Counter(alternative_decision_diff=sum(x['decision']!=x['alternative_grouped_capture']['decision'] for x in X.values()),alternative_count_diff=sum(x['independent_gps']!=x['alternative_grouped_capture']['independent_gps'] for x in X.values()),assets=len(A),photos=sum(a['kind']=='photo' for a in A.values()),events=len(events),episodes=len(E),burst_events=sum(e['capture_kind']=='burst' for e in t['events']),rapid_events=sum(e['capture_kind']=='rapid' for e in t['events']),night_assets=sum(a['captured_at'] is not None and ((instant(a)+timedelta(minutes=a['offset_minutes'])).hour in (0,1,23)) for a in A.values()),utc_day_shift=sum(a['captured_at'] is not None and instant(a).date()!=(instant(a)+timedelta(minutes=a['offset_minutes'])).date() for a in A.values()),close_trips=sum(0<=(asdate(b['start'])-asdate(a['end'])).days<=2 for a,b in zip(sorted(E.values(),key=lambda x:x['start']),sorted(E.values(),key=lambda x:x['start'])[1:])),no_gps=sum(a['location'] is None for a in A.values()),screenshots=sum('screenshot' in a['subtypes'] for a in A.values()),missing_time=sum(a['captured_at'] is None for a in A.values()),**Counter(x['decision'] for x in X.values()))

def compare_v1(d,t,ref):
    out=ref.reference(g.canonical(d));mapping={frozenset(x['members']):x['id'] for x in d['truth']['episodes']}
    trips={mapping[frozenset(v['members'])] for v in out['trips']}
    cities={mapping[frozenset(v['members'])] for v in out['constraints'] if v['rule']=='E30-50' and v['kind']=='city_contains'}
    questions=set().union(*(set(v['members']) for v in out['questions']))
    counts=Counter();examples=[]
    for x in t['expected']:
        k=x['episode'];decision=x['decision'];members=set(x['required_clean_members']);q=bool(members&questions)
        flag=None
        if decision=='own_trip' and k not in trips:
            flag='V1_TRIP_COVERAGE_DIFFERENCE' if len(members)>=10 else 'V1_BURST_INDEPENDENCE_UNREPRESENTED'
        elif decision=='no_own_trip' and k in trips:flag='V1_BURST_OVERCOUNT' if len(members)>=10 else 'V1_UNEXPECTED_SMALL_PROPOSAL'
        elif decision=='routine_city' and k not in cities:flag='V1_ROUTINE_PROJECTION_DIFFERENCE'
        elif decision.endswith('unresolved'):flag='POLICY_UNRESOLVED'
        if flag:counts[flag]+=1;examples.append((k,flag))
        if x['question']=='required' and not q:counts['V1_QUESTION_DIFFERENCE']+=1;examples.append((k,'V1_QUESTION_DIFFERENCE'))
        if x['question']=='unspecified' and q:counts['QUESTION_RULE_UNRESOLVED']+=1
    if len(t['home_intervals'])>1:counts['V1_HOME_HISTORY_UNREPRESENTED']+=1
    if t['answer_events']:counts['V1_ANSWER_HISTORY_UNREPRESENTED']+=1
    return counts,examples

def one(seed):
    import reference as ref
    d,t=g.generate(seed,SPEC);counts=check_truth(d,t);diff,examples=compare_v1(d,t,ref)
    return dict(seed=seed,persona=t['persona'],library_sha256=t['library_sha256'],truth_sha256=g.sha(g.canonical(t)),observations_sha256=g.sha(g.canonical(g.observations(d,t))),counts=counts,differences=diff,examples=examples)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--reference-dir',required=True,type=Path);p.add_argument('--first',type=int,default=0);p.add_argument('--count',type=int,default=20);p.add_argument('--workers',type=int,default=4);p.add_argument('--out',required=True,type=Path);p.add_argument('--examples-dir',type=Path);a=p.parse_args();sys.path.insert(0,str(a.reference_dir.resolve()));start=time.monotonic()
    with ProcessPoolExecutor(max_workers=a.workers) as pool:rows=list(pool.map(one,range(a.first,a.first+a.count),chunksize=2))
    totals=Counter();diff=Counter()
    for row in rows:totals.update(row['counts']);diff.update(row['differences'])
    result=dict(count=len(rows),first=a.first,totals=totals,differences=diff,rows=rows,elapsed_seconds=round(time.monotonic()-start,3))
    a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print({k:v for k,v in result.items() if k!='rows'})
    if a.examples_dir:
        a.examples_dir.mkdir(parents=True,exist_ok=True)
        for row in rows:
            d,t=g.generate(row['seed'],SPEC)
            for name,obj,h in [('library',d,row['library_sha256']),('truth',t,row['truth_sha256']),('observations',g.observations(d,t),row['observations_sha256'])]:
                raw=g.canonical(obj);check(g.sha(raw)==h,'repeatability');(a.examples_dir/f"{row['seed']}.{name}.json").write_bytes(raw)
if __name__=='__main__':main()
