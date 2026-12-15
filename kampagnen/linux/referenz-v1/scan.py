"""A137 synthetic plan scan; no App predictions. Compressed campaign generator projection.
Two independent routine implementations (combinations vs graph search); compare against
v1 on a full-fixture sample separately. Scan does not implement full v1 I/O or all seven App rules.
"""
import argparse, csv, hashlib, itertools, json, math, time
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
import campaign_generator as g
import reference as ref

RANGES=((2001,32000),(100001,200000))
BASE=(g.BASE-g.START).days
N=(g.END-g.START).days+1


def plan(seed):
    r=g.RNG(seed*0x2545F4914F6CDD1D);home=g.HOMES[r.below(len(g.HOMES))]
    far=[d for d in g.DEST if g.distance(d,home)>400000]
    n=r.integer(0,6);months=sorted(r.shuffled(range(24))[:n]);out=[]
    for month in months:
        start=BASE+month*30+r.below(10)
        near=r.boolean() and r.boolean()
        dest=g.offset(home,r.real(80,250,True),r.real(0,360)) if near else far[r.below(len(far))]
        days=r.integer(2,9);out.append((start,days,dest,r.integer(3,25)))
        if r.boolean():
            other=[d for d in far if g.distance(d,dest)>400000]
            if other:
                d=other[r.below(len(other))];out.append((start+days+2,r.integer(2,6),d,r.integer(5,25)))
    hpd=r.integer(1,3);nth=r.integer(1,4)
    return home,out,hpd,nth


def dkm(a,b):
    p,q=math.radians(a[0]),math.radians(b[0]);dx=math.radians(b[1]-a[1]);h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(dx/2)**2
    return 6371.0088*2*math.asin(math.sqrt(max(0,min(1,h))))


def oracle_graph(es,k,short):
    # Conservative projection of reference.py group_candidates, including uncertainty band.
    indices=[i for i,e in enumerate(es) if not short or e[1]<=3];edges={i:{} for i in indices}
    for i,j in itertools.combinations(indices,2):
        a,b=es[i],es[j];days=b[0]-a[0]
        if days>365 or b[0]<=a[0]+a[1]-1:continue
        km=dkm(a[2],b[2]);
        if km<=5.01:edges[i][j]=edges[j][i]=days<365 and km<4.99 and b[0]+b[1]-1-a[0]<365
    def search(group,remaining,certain):
        if len(group)==k:return True
        if len(group)+len(remaining)<k:return False
        for pos,j in enumerate(remaining):
            if certain and any(not edges[i].get(j,False) for i in group):continue
            if search(group+[j],[v for v in remaining[pos+1:] if v in edges[j] and (not certain or edges[j][v])],certain):return True
        return False
    definite=set();edge=set()
    for i in indices:
        if search([i],sorted(edges[i]),True):definite.add(i)
        elif search([i],sorted(edges[i]),False):edge.add(i)
    return definite,edge


def truth_groups(es,k,short):
    # Independent exhaustive enumeration; explicit inclusive product boundary,
    # use same strict interior only for comparison with the conservative reference.
    ids=[i for i,e in enumerate(es) if not short or 1<=e[1]<=3];yes=set();interior=set();possible=set()
    for group in itertools.combinations(ids,k):
        a,b=es[group[0]],es[group[-1]]
        if b[0]-a[0]>365:continue
        if any(es[j][0]<=es[i][0]+es[i][1]-1 for i,j in zip(group,group[1:])):continue
        ds=[g.distance(es[i][2],es[j][2])/1000 for i,j in itertools.combinations(group,2)]
        if max(ds)<=5:yes.update(group)
        if max(ds)<4.99 and b[0]+b[1]-1-a[0]<365:interior.update(group)
        if max(ds)<=5.01:possible.update(group)
    return yes,interior,possible-interior


def min_hours(a,b):
    km=dkm(a,b)*6371/6371.0088
    return min(km/250,.5+km/900)


def evaluate(seed):
    home,es,hpd,nth=plan(seed);n=len(es)
    # preserve source plan order for IDs; sort by time for comparison.
    assert es==sorted(es,key=lambda e:e[0])
    blocked={j for s,d,_,_ in es for j in range(s,s+d)}
    hdays=[i for i in range(0,N,nth) if i not in blocked]
    hcount=len(hdays)*hpd
    # first/last coordinates in actual asset creation order, matching Fixture.jitter.
    ep_edges=[];counter=hcount
    for s,d,c,p in es:
        ep_edges.append((g.jitter(c,counter+1),g.jitter(c,counter+d*p)));counter+=d*p
    # v1 group rules use exact 365/day and distance uncertainty convention.
    overlaps={i for i,j in itertools.combinations(range(n),2) if es[j][0]<=es[i][0]+es[i][1]-1}|{j for i,j in itertools.combinations(range(n),2) if es[j][0]<=es[i][0]+es[i][1]-1}
    valid=[i for i in range(n) if i not in overlaps]
    ves=[es[i] for i in valid]
    sh,se=oracle_graph(ves,3,True);rec,re=oracle_graph(ves,4,False)
    ts,ti,te=truth_groups(ves,3,True);tr,tri,tre=truth_groups(ves,4,False)
    # Invoke the pinned v1 function itself on the compact episode records.
    records=[dict(id=str(i),start=(g.START+timedelta(days=s)).isoformat(),end=(g.START+timedelta(days=s+d-1)).isoformat(),destination=dict(lat=c[0],lon=c[1])) for i,(s,d,c,p) in enumerate(ves)]
    vsh,vse=ref.group_candidates(records,True);vrec,vre=ref.group_candidates(records,False)
    errors=[];notes=[]
    if (sh,se,rec,re)!=tuple({int(x) for x in v} for v in (vsh,vse,vrec,vre)):errors.append('V1_GROUP_IMPLEMENTATION_DISAGREEMENT')
    if sh!=ti or se!=te or rec!=tri or re!=tre:errors.append('REFERENCE_GROUP_DISAGREEMENT')
    if overlaps:notes.append('OVERLAPPING_PLANS')
    if se or re:notes.append('GROUP_BOUNDARY_UNCERTAIN')
    if ts-ti or tr-tri:notes.append('INCLUSIVE_BOUNDARY_DIFF')
    # conservative v1 output: E30-50 short routines, other valid trips.
    cities={i for i in sh if g.loc(ves[i][2])['city']!=g.loc(home)['city']}
    routine_unknown=sh-cities
    if routine_unknown:notes.append('ROUTINE_HOME_GEOCODER_ALIAS')
    trips=set(range(len(ves)))-sh-se
    required=set(range(len(ves)))-ti-te
    if required!=trips:errors.append('REFERENCE_TRIP_COVERAGE_DISAGREEMENT')
    # old test expected >=10, now 5. All synthetic GPS shots are independent by fixture construction.
    small=[i for i,e in enumerate(es) if 5<=e[1]*e[3]<10]
    small_own=len(set(small)&{valid[i] for i in trips})
    if small_own:notes.append('OLD_10_PHOTO_GATE_MISSES_R2')
    if small_own<len(small):notes.append('SMALL_TRIP_ROUTINE_OR_UNCERTAIN')
    if any(e[1]*e[3]<5 for e in es):notes.append('BELOW_R2_5_PHOTOS')
    if sh:notes.append('E30_50_ROUTINE_NOT_OWN_TRIP')
    if rec:notes.append('E30_58_RECURRENT_QUESTION')
    if rec and not (rec&trips):notes.append('REPEATED_ONLY_ROUTINE_QUESTION_UNSPECIFIED')
    if any(g.loc(e[2])['city']==g.loc(home)['city'] for e in es):notes.append('GEOCODER_HOME_AWAY_ALIAS')
    # prove separation when an actual intervening photo satisfies the existing synthetic travel model.
    # For performance, search the bounded interval of home days directly; compute exact jittered positions.
    import bisect
    unobserved=0;nohome=0;infeasible=0
    sorted_trips=sorted(valid[i] for i in trips)
    for a,b in zip(sorted_trips,sorted_trips[1:]):
        s,d,_,p=es[a];end=s+d-1;start=es[b][0]
        left=end*24+9+(p-1)*37/60;right=start*24+9
        lo=bisect.bisect_right(hdays,end);hi=bisect.bisect_left(hdays,start)
        if lo==hi:unobserved+=1;nohome+=1;continue
        ok=False
        for h in range(lo,hi):
            for k in range(hpd):
                c=g.jitter(home,h*hpd+k+1);clock=hdays[h]*24+18+k*37/60
                if clock-left>=min_hours(ep_edges[a][1],c) and right-clock>=min_hours(c,ep_edges[b][0]):ok=True;break
            if ok:break
        if not ok:unobserved+=1;infeasible+=1
    if nohome:notes.append('NO_OBSERVED_HOME_BETWEEN_TRIPS')
    if infeasible:notes.append('HOME_WITNESS_TRAVEL_MODEL_INFEASIBLE')
    # Any consecutive planned episodes with home witness impossible according to the test model;
    # even direct leg can be impossible. Distinguish diagnosis from product rules.
    direct=0
    for i,(a,b) in enumerate(zip(es,es[1:])):
        gap=(b[0]-(a[0]+a[1]-1))*24-(a[3]-1)*37/60
        if gap<min_hours(ep_edges[i][1],ep_edges[i+1][0]):direct+=1
    if direct:notes.append('DIRECT_TRAVEL_MODEL_INFEASIBLE')
    # Use explicit hypothetical UTC offsets to diagnose day spill, not actual App local clocks.
    # Exact IANA offsets not in the original fixture; 24h rollover risk is separate.
    if any(9*60+(e[3]-1)*37>=22*60 for e in es):notes.append('BERLIN_SUMMER_UTC_DAY_SPILL_RISK')
    if any(e[2]==g.DEST[4] for e in es):notes.append('SYDNEY_TRIP_PRESENT')
    # Z231-like: two 4+ day visits to same destination with start gap <=21 days after first end,
    # interleaved other destination. Hypothesis shortlist, not production-rule reproduction.
    z231=0
    for i,j in itertools.combinations(range(n),2):
        a,b=es[i],es[j]
        if a[1]>=4 and b[1]>=4 and b[0]-(a[0]+a[1]-1)<=21 and dkm(a[2],b[2])<4.99 and any(dkm(a[2],es[k][2])>5.01 for k in range(i+1,j)):z231+=1
    if z231:notes.append('Z231_REPEATED_LONG_INTERLEAVED')
    return dict(seed=seed,trips=n,home_photos=hcount,trip_photos=counter-hcount,reference_trips=len(trips),reference_routine=len(cities),routine_unknown=len(routine_unknown),question_episodes=len(rec&trips),small_r2=len(small),small_r2_own=small_own,unobserved=unobserved,nohome=nohome,infeasible=infeasible,direct=direct,z231=z231,errors=errors,notes=notes)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);p.add_argument('--first',type=int);p.add_argument('--last',type=int);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    ranges=RANGES if a.first is None else ((a.first,a.last),)
    seeds=[i for lo,hi in ranges for i in range(lo,hi+1)]
    if len(seeds)!=len(set(seeds)):raise ValueError('duplicate seeds')
    start=time.monotonic();counts=Counter();examples=defaultdict(list);totals=Counter();blocks=defaultdict(Counter)
    a.out.mkdir(parents=True,exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=a.workers) as pool, (a.out/'seeds.tsv').open('w',newline='') as f:
        cols=['seed','trips','home_photos','trip_photos','reference_trips','reference_routine','routine_unknown','question_episodes','small_r2','small_r2_own','unobserved','nohome','infeasible','direct','z231','errors','notes'];w=csv.DictWriter(f,cols,delimiter='\t',lineterminator='\n');w.writeheader()
        for row in pool.map(evaluate,seeds,chunksize=250):
            block=next(str(lo) for lo,hi in ranges if lo<=row['seed']<=hi);blocks[block]['seeds']+=1
            for k in cols[1:-2]:totals[k]+=row[k];blocks[block][k]+=row[k]
            for key in row['errors']+row['notes']:
                counts[key]+=1;blocks[block][key]+=1
                if len(examples[key])<20:examples[key].append({k:v for k,v in row.items() if k not in ('errors','notes')})
            for k in ('errors','notes'):row[k]=';'.join(row[k])
            w.writerow(row)
    digest=hashlib.sha256((a.out/'seeds.tsv').read_bytes()).hexdigest()
    result=dict(ranges=ranges,seeds=len(seeds),totals=totals,counts=counts,blocks=blocks,examples=examples,sha256=digest,elapsed_seconds=round(time.monotonic()-start,3),method='compressed plan projection plus exact v1 group_candidates; no App output or full v1 validation')
    (a.out/'summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='examples'},indent=2))
if __name__=='__main__':main()
