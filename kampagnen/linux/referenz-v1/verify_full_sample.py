"""Check compact projection against complete generated fixtures and actual v1 reference.
Deterministic stratified sample (not a statistical estimate). No App execution.
"""
import argparse,csv,hashlib,json,time,random
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import campaign_generator as g
import scan
import reference as r
import h5_z223_z228 as h5


def verify(seed,exact_boundaries=False):
    d=g.generate(seed);raw=g.canonical(d);out=r.reference(raw);row=scan.evaluate(seed)
    t=d['truth'];episodes=t['episodes'];assets={a['id']:a for a in d['assets']}
    epmap={frozenset(e['members']):i for i,e in enumerate(episodes)}
    expected_trips={epmap[frozenset(x['members'])] for x in out['trips']}
    expected_routine={epmap[frozenset(x['members'])] for x in out['constraints'] if x['kind']=='trip_forbidden' and x['rule']=='E30-50'}
    qs=set().union(*(set(x['members']) for x in out['questions']))
    expected_questions={i for i,e in enumerate(episodes) if set(e['members'])<=qs}
    h,plans,hpd,nth=scan.plan(seed)
    def same(k,a,b):
        if a!=b:raise AssertionError((seed,k,a,b))
    same('planned',len(plans),len(episodes));same('home photos',row['home_photos'],len(t['home_assets']))
    for (s,days,c,p),ep in zip(plans,episodes):
        same('start',(g.START+scan.timedelta(days=s)).isoformat(),ep['start']);same('end',(g.START+scan.timedelta(days=s+days-1)).isoformat(),ep['end']);same('count',days*p,len(ep['members']));same('destination',g.loc(c),ep['destination'])
    same('trip photos',row['trip_photos'],sum(len(e['members']) for e in episodes))
    if exact_boundaries:
        short,edge=scan.oracle_graph(plans,3,True);rec,rec_edge=scan.oracle_graph(plans,4,False)
        same('required episode identities',expected_trips,set(range(len(plans)))-short-edge)
        same('routine episode identities',expected_routine,{i for i in short if g.loc(plans[i][2])['city']!=g.loc(h)['city']})
        same('question episode identities',expected_questions,rec&expected_trips)
        dates={k:r.local_day(a) for k,a in assets.items()};home_obs=r.home_observations(d,dates,set(assets))
        ordered=[episodes[i] for i in sorted(expected_trips)]
        same('unobserved boundary count',row['unobserved'],sum(not r.separated(a,b,home_obs,assets) for a,b in zip(ordered,ordered[1:])))
    same('required trips',row['reference_trips'],len(expected_trips));same('routine episodes',row['reference_routine'],len(expected_routine));same('question episodes',row['question_episodes'],len(expected_questions))
    same('unobserved separation',row['unobserved']>0,'R3_TRIP_SEPARATION_NOT_OBSERVED' in out['unknowns'])
    same('alias','GEOCODER_HOME_AWAY_ALIAS' in row['notes'],'R4_TEST_GEOCODER_HOME_AWAY_ALIAS' in out['unknowns'])
    same('boundary','GROUP_BOUNDARY_UNCERTAIN' in row['notes'],'E30-50_OR_53_WINDOW_DISTANCE_BOUNDARY' in out['unknowns'])
    same('routine unresolved',row['routine_unknown']>0,'ROUTINE_CITY_DISABLED_OR_UNRESOLVED' in out['unknowns'])
    same('5-9 eligible',row['small_r2_own'],sum(5<=len(episodes[i]['members'])<10 for i in expected_trips))
    # full fixture reference properties that can be observed without the App
    seen=set()
    for x in out['trips']:
        m=set(x['members']);assert m and m<=set(assets) and not seen&m;seen|=m
    assert out['fixture_sha256']==hashlib.sha256(raw).hexdigest()
    assert out['counts']['assets']==len(assets)==out['counts']['photos']
    assert out['counts']['original_changes']==0 and out['counts']['month_album_count']==0
    assert not out['month_albums']
    return dict(seed=seed,assets=len(assets),trips=len(episodes),sha256=out['fixture_sha256'])


def verify_h5():
    rows=[]
    for name,d in h5.grid():
        raw=g.canonical(d);a=r.reference(raw);b=h5.result(d,raw)
        trips=lambda x:{frozenset(t['members']) for t in x['trips']}
        cities=lambda x:{(t['key'],frozenset(t['members'])) for t in x['city_albums']}
        assert trips(a)==trips(b),(name,'trips');assert cities(a)==cities(b),(name,'cities')
        assert bool(a['questions'])==bool(b['questions']),(name,'question')
        rows.append(name)
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('index',type=Path);p.add_argument('out',type=Path);p.add_argument('--random',type=int,default=300);p.add_argument('--workers',type=int,default=4);p.add_argument('--exact-only',action='store_true');a=p.parse_args()
    rng=random.Random(137);population=[s for lo,hi in scan.RANGES for s in range(lo,hi+1)];seeds=set(rng.sample(population,a.random));known={7,22,116,188395,175182,230,582,967,1667,1830,16314};seeds|=known
    if a.exact_only:
        start=time.monotonic();rows=[verify(s,True) for s in sorted(known)];result=dict(seeds=sorted(known),rows=rows,elapsed_seconds=round(time.monotonic()-start,3));a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(result['seeds'],sum(x['assets'] for x in rows),result['elapsed_seconds']);return
    rare={'Z231_REPEATED_LONG_INTERLEAVED','E30_58_RECURRENT_QUESTION','E30_50_ROUTINE_NOT_OWN_TRIP','GROUP_BOUNDARY_UNCERTAIN','ROUTINE_HOME_GEOCODER_ALIAS','SMALL_TRIP_ROUTINE_OR_UNCERTAIN','REPEATED_ONLY_ROUTINE_QUESTION_UNSPECIFIED'}
    counts=Counter()
    with a.index.open() as f:
        for row in csv.DictReader(f,delimiter='\t'):
            labels=set(row['notes'].split(';'))-{''};s=int(row['seed'])
            if labels&rare or any(counts[k]<20 for k in labels):seeds.add(s)
            counts.update(labels)
    start=time.monotonic();h5rows=verify_h5()
    with ProcessPoolExecutor(max_workers=a.workers) as pool:rows=list(pool.map(verify,sorted(seeds),chunksize=8))
    result=dict(sample_count=len(rows),assets=sum(x['assets'] for x in rows),episodes=sum(x['trips'] for x in rows),h5_cases=h5rows,random_seed=137,random_sample_size=a.random,rows=rows,elapsed_seconds=round(time.monotonic()-start,3),method='full v1 reference(raw) validation and semantic projection, not App')
    a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ('rows','h5_cases')});print('h5',len(h5rows))
if __name__=='__main__':main()
