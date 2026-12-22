"""A148 F12 independent checks for controlled synthetic proposal facts; no App gate."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

FLAGS=('build_verified','input_replayed','scope_complete','quiescent',
       'geo_truth_controlled','exact_trip_dates','reason_projection_complete','optional_projection_complete')
LIMIT=32*1024*1024


def need(ok,msg):
    if not ok:raise ValueError(msg)


def obj(v,keys):
    need(type(v) is dict and set(v)==set(keys.split()),'invalid fields');return v


def token(v):
    need(type(v) is str and 0<len(v)<=256 and not any(ord(c)<32 for c in v),'invalid token');return v


def pin(v,n):
    need(type(v) is str and re.fullmatch('[0-9a-f]{%d}'%n,v) is not None,'invalid pin');return v


def seq(v):
    need(type(v) is list and len(v)<=100000,'invalid list');return v


def ids(v,allowed):
    out=[token(k) for k in seq(v)];need(len(set(out))==len(out) and all(k in allowed for k in out),'duplicate/foreign asset');return set(out)


def count(v):
    need(type(v) is int and 0<=v<=100000,'invalid count');return v


def instant(v):
    need(type(v) is int and -(2**53-1)<=v<=2**53-1,'invalid UTC microseconds');return v


def parse(raw):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,'duplicate key');d[k]=v
        return d
    def bad(_):raise ValueError('nonfinite JSON')
    need(type(raw) is bytes and 0<len(raw)<=LIMIT,'invalid bytes')
    return json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=bad)


def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(raw):return sha256(raw).hexdigest()


def compare(plan_raw,obs_raw,context_raw,*,expected_plan_sha256,comparison_commit):
    need(digest(plan_raw)==pin(expected_plan_sha256,64),'plan pin mismatch');pin(comparison_commit,40)
    p=obj(parse(plan_raw),'schema data_class app_commit fixture_sha256 trip_root assets city_truth')
    need(p['schema']=='a148-proposal-facts-plan/1' and p['data_class']=='synthetic','plan schema')
    app=pin(p['app_commit'],40);fix=pin(p['fixture_sha256'],64);root=token(p['trip_root']);A={}
    for a in seq(p['assets']):
        obj(a,'id utc_us country gps screenshot');k=token(a['id']);need(k not in A,'duplicate asset');A[k]=a
        for key in ('gps','screenshot'):need(type(a[key]) is bool,'invalid asset flag')
        if a['utc_us'] is not None:instant(a['utc_us'])
        if a['country'] is not None:token(a['country']);need(a['gps'],'country without GPS')
    cities=p['city_truth'];need(type(cities) is dict and len(cities)<=100000,'city truth')
    for k,v in cities.items():
        token(k);obj(v,'visits home');count(v['visits']);need(type(v['home']) is bool,'home truth')
    o=obj(parse(obs_raw),'schema data_class app_commit fixture_sha256 plan_sha256 proposals')
    need(o['schema']=='a148-proposal-facts-observation/1' and o['data_class']=='synthetic' and o['app_commit']==app and o['fixture_sha256']==fix and o['plan_sha256']==expected_plan_sha256,'observation binding')
    c=obj(parse(context_raw),'schema data_class plan_sha256 observation_sha256 evidence_kind flags')
    need(c['schema']=='a148-proposal-facts-context/1' and c['data_class']=='synthetic' and c['plan_sha256']==expected_plan_sha256 and c['observation_sha256']==digest(obs_raw),'context binding')
    need(c['evidence_kind'] in ('native_reported','test_double'),'evidence kind');f=obj(c['flags'],' '.join(FLAGS));need(all(type(v) is bool for v in f.values()),'invalid flags')
    ready=all(f[k] for k in FLAGS[:4]);findings=[];unknown=[];checks=0
    def check(code,measured,ok,proposal=None):
        nonlocal checks
        if not measured:unknown.append(dict(code=code,proposal=proposal));return
        checks+=1
        if not ok:findings.append(dict(code=code,proposal=proposal))
    rows=o['proposals'];names=set();seen=set();optional_counts=Counter();trip_n=0;city_n=0
    if rows is None:unknown.append(dict(code='F12_PROPOSALS_UNMEASURED',proposal=None));rows=[]
    for r in seq(rows):
        obj(r,'id kind title folder members optional city_key date_range cover primary_count inferred_count')
        k=token(r['id']);need(k not in seen,'duplicate proposal ID');seen.add(k)
        need(r['kind'] in ('trip','city','other'),'invalid kind');title=token(r['title']);folder=tuple(token(v) for v in seq(r['folder']));need(len(folder)<=32,'folder depth')
        m=ids(r['members'],A);optional=None if r['optional'] is None else ids(r['optional'],A);need(optional is None or not m&optional,'overlapping members')
        if r['city_key'] is not None:token(r['city_key']);need(r['kind']=='city','unexpected city key')
        if r['cover'] is not None:token(r['cover'])
        dates=r['date_range']
        if dates is not None:need(type(dates) is list and len(dates)==2 and instant(dates[0])<=instant(dates[1]),'invalid range')
        for field in ('primary_count','inferred_count'):
            if r[field] is not None:count(r[field])
        check('F12_NAME_COLLISION',ready,(folder,title) not in names,k);names.add((folder,title))
        if r['cover'] is not None:check('F12_COVER_MEMBER',ready,r['cover'] in m,k)
        else:check('F12_COVER_MEMBER',False,False,k)
        if r['kind']=='city':
            city_n+=1;v=cities.get(r['city_key']);measured=ready and f['geo_truth_controlled'] and v is not None
            check('F12_CITY_TWO_VISITS',measured,measured and v['visits']>=2,k)
            check('F12_CITY_NOT_HOME',measured,measured and not v['home'],k)
        if r['kind']!='trip':continue
        trip_n+=1;countries=Counter(A[x]['country'] for x in m if A[x]['country'] is not None)
        # E30-91 R2: among tied leaders the first photographed country wins.
        # Neither input order nor an arbitrary ordering of simultaneous shots is evidence.
        winner=None
        if countries and sum(countries.values())==len(m):
            peak=max(countries.values())
            leaders={c for c,n in countries.items() if n==peak}
            if len(leaders)==1:
                winner=next(iter(leaders))
            elif f['exact_trip_dates']:
                timed=[(A[x]['utc_us'],A[x]['country']) for x in m if A[x]['country'] in leaders]
                if all(t is not None for t,_ in timed):
                    first=min(t for t,_ in timed)
                    earliest={c for t,c in timed if t==first}
                    if len(earliest)==1:
                        winner=next(iter(earliest))
        check('F12_TRIP_ROOT',ready,len(folder)==2 and folder[0]==root,k)
        measured=ready and f['geo_truth_controlled'] and winner is not None
        check('F12_TRIP_COUNTRY_FOLDER',measured,measured and folder==(root,winner),k)
        times=[A[x]['utc_us'] for x in m];measured=ready and f['exact_trip_dates'] and bool(times) and None not in times and dates is not None
        check('F12_TRIP_DATE_RANGE',measured,measured and dates==[min(times),max(times)],k)
        check('F12_TRIP_REASON_COUNT',ready and f['reason_projection_complete'] and r['primary_count'] is not None,r['primary_count']==len(m),k)
        check('F12_TRIP_REQUIRED_GPS',ready and f['optional_projection_complete'],all(A[x]['gps'] for x in m),k)
        measured=ready and f['optional_projection_complete'] and optional is not None
        check('F12_OPTIONAL_NO_SCREENSHOT',measured,measured and all(not A[x]['screenshot'] for x in optional),k)
        if optional is not None:optional_counts.update(x for x in optional if not A[x]['gps'])
        check('F12_INFERRED_REASON_COUNT',measured and f['reason_projection_complete'] and (r['inferred_count'] is not None or not optional),measured and (r['inferred_count'] or 0)==len(optional),k)
    complete_optional=ready and o['proposals'] is not None and f['optional_projection_complete'] and all(r['optional'] is not None for r in rows if r['kind']=='trip')
    check('F12_NO_GPS_AT_MOST_ONE_TRIP',complete_optional,all(v<=1 for v in optional_counts.values()))
    if not trip_n:unknown.append(dict(code='F12_NO_TRIP_WITNESS',proposal=None))
    if not city_n:unknown.append(dict(code='F12_NO_CITY_WITNESS',proposal=None))
    return dict(schema='a148-proposal-facts-report/1',data_class='synthetic',not_a_gate=True,app_commit=app,fixture_sha256=fix,comparison_commit=comparison_commit,plan_sha256=expected_plan_sha256,observation_sha256=digest(obs_raw),context_sha256=digest(context_raw),evidence_kind=c['evidence_kind'],checks=checks,findings=findings,unknown=unknown,status='FINDING' if findings else 'UNMEASURED' if unknown or not checks else 'PASS')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('plan','observation','context','output'):p.add_argument(k,type=Path)
    p.add_argument('--plan-sha256',required=True);p.add_argument('--comparison-commit',required=True);a=p.parse_args()
    def read(path):
        with path.open('rb') as f:return f.read(LIMIT+1)
    result=compare(read(a.plan),read(a.observation),read(a.context),expected_plan_sha256=a.plan_sha256,comparison_commit=a.comparison_commit)
    with a.output.open('xb') as f:f.write(canonical(result)+b'\n')


if __name__=='__main__':main()
