"""A148 F5/F7/F9/F10: compare controlled synthetic outcomes, not a product gate."""
import argparse
import json
from collections import Counter
from pathlib import Path
from lifecycle_compare import obj, need, string, pin, seq, unique, path, parse, digest, canonical, read, is_city, is_trip

MODES=('repeat','append','permutation','delete','resume','timezone')
FLAGS=('build_verified','same_final_input','same_settings_and_decisions','complete_analysis','cooldown_complete','same_controlled_geocoder')
BUCKETS=('open','dismissed','withheld')
FIELDS=('id','kind','title','folder','members','optional','details')
DETAILS=('reliability','reasons','date_range','place_keys','cover','sensitive','requires_name','made_of_trips')
LOCALITY=4  # PlaceLevel.locality in the App, written as {"placeCollection":{"_0":4}}
KINDS=('trip','placeCollection','frequentPlace','chronology','customPeriod','imageCategory','screenshotCategory','documentCategory',
       'messenger','mediaType','personOrPet','personalCategory','rule')


def kind_of(text):
    """trip, city or other, from the JSON spelling of this export or the words of the lifecycle trace.
    None for an unknown spelling: F-30 is then unmeasured and never passes by not recognising anything."""
    if is_trip(text):return 'trip'
    if is_city(text):return 'city'
    if text.split('(')[0] in KINDS:return 'other'
    try:value=json.loads(text)
    except ValueError:return None
    if type(value) is not dict or len(value)!=1:return None
    name,inner=next(iter(value.items()))
    if name not in KINDS:return None
    if name=='trip':return 'trip'
    if name!='placeCollection':return 'other'
    level=inner.get('_0') if type(inner) is dict else None
    return None if type(level) is not int else 'city' if level==LOCALITY else 'other'


def project(s,strict,full):
    if s is None:return None
    obj(s,(*BUCKETS,'standins','matches'))
    known={};buckets={};photos=set();bad=[];trips=[];cities=[];readable=True
    for bucket in BUCKETS:
        rows=s[bucket];buckets[bucket]=None if rows is None else []
        if rows is None:continue
        for row in seq(rows):
            obj(row,FIELDS);i=string(row['id']);need(i not in known,'duplicate proposal ID')
            members=unique(row['members']);optional=unique(row['optional']);need(not members&optional,'overlapping required and optional')
            photos|=members|optional
            d=row['details']
            if d is not None:
                obj(d,DETAILS)
                if d['cover'] is not None:photos.add(string(d['cover']))
                string(d['reliability']);seq(d['reasons']);seq(d['place_keys'])
                need(all(type(v) is dict and v for v in d['reasons']),'invalid reason payload')
                need(type(d['sensitive']) is bool and type(d['requires_name']) is bool and
                     (d['made_of_trips'] is None or type(d['made_of_trips']) is bool),'invalid detail flags')
                dr=d['date_range']
                need(dr is None or type(dr) is list and len(dr)==2 and all(type(v) is int for v in dr) and dr[0]<=dr[1],'invalid date range')
                # Structured values are actual observations, not oracle reconstructions.
                canonical(d)
            what=kind_of(string(row['kind']));readable=readable and what is not None
            if what=='trip':trips.append(members)
            if bucket=='open' and what=='city':cities.append(members)
            v=dict(kind=string(row['kind']),title=string(row['title']),folder=list(path(row['folder'])),members=sorted(members),optional=sorted(optional))
            if strict:v['id']=i
            if full:v['details']=d
            key=canonical(v);known[i]=(key,members|optional,d is not None)
            buckets[bucket].append(key)
    complete=all(s[k] is not None for k in BUCKETS)
    # E30-91 F-30: "aus zwei Reisen in dieselbe Stadt" the city album is an extra beside the
    # trips and no open proposal. Three and more trips have no wording: open question.
    # The photos decide, as in lifecycle_compare, never the App's own label made_of_trips.
    extra=[]
    for m in cities:
        inside=[g for g in trips if g&m]
        if inside and m<=frozenset().union(*inside):extra.append(len(inside))
    f30=dict(measured=readable,two=extra.count(2),more=sum(n>2 for n in extra))
    standins=None if s['standins'] is None else [];unresolved=False;standchecks=0
    if standins is not None:
        for row in seq(s['standins']):
            obj(row,('suggestion','area','reason','members','dropped'))
            i=string(row['suggestion']);m=unique(row['members']);photos|=m
            area,reason=string(row['area']),string(row['reason']);drop=row['dropped']
            if drop is not None:string(drop)
            if i not in known:
                if complete:bad.append('F7_TARGET_ABSENT');standchecks+=1
                unresolved=True;continue
            standchecks+=1
            if not m<=known[i][1]:bad.append('F7_PHOTOS_NOT_IN_TARGET')
            # Dropped IDs may denote a trip no longer present in proposals. Never invent its identity.
            if strict:dropkey=drop
            elif drop is None:dropkey=None
            elif drop in known:dropkey=known[drop][0].decode()
            else:dropkey=None;unresolved=True
            standins.append(canonical([known[i][0].decode(),area,reason,sorted(m),dropkey]))
    matches=None if s['matches'] is None else [];match_unresolved=False
    if matches is not None:
        for row in seq(s['matches']):
            obj(row,('proposal','content'));i=string(row['proposal'])
            c=obj(row['content'],('status','best','alternatives','same_name_albums','reasons'));string(c['status'])
            need(c['best'] is None or type(c['best']) is dict and c['best'],'invalid best candidate')
            need(all(type(v) is dict and v for v in seq(c['alternatives'])),'invalid alternatives')
            unique(c['same_name_albums']);need(all(type(v) is dict and v for v in seq(c['reasons'])),'invalid match reasons')
            c=dict(c,same_name_albums=sorted(c['same_name_albums']))
            if i not in known:match_unresolved=True;continue
            matches.append(canonical([known[i][0].decode(),c]))
    return dict(f30=f30,buckets=buckets,photos=photos,bad=bad,standchecks=standchecks,standins=standins,matches=matches,
                complete=complete,details=all(v[2] for v in known.values()),unresolved=unresolved,match_unresolved=match_unresolved)


def compare(plan_raw,left_raw,right_raw,context_raw,*,expected_plan_sha256,comparison_commit):
    need(digest(plan_raw)==pin(expected_plan_sha256,64),'plan pin mismatch');pin(comparison_commit,40)
    p=obj(parse(plan_raw),('schema','data_class','app_commit','final_input_sha256','asset_ids','mode'))
    need(p['schema']=='a148-outcome-plan/1' and p['data_class']=='synthetic' and p['mode'] in MODES,'plan schema')
    app=pin(p['app_commit'],40);final=pin(p['final_input_sha256'],64);assets=unique(p['asset_ids']);mode=p['mode']
    c=obj(parse(context_raw),('schema','data_class','plan_sha256','left_sha256','right_sha256','evidence_kind','flags'))
    need(c['schema']=='a148-outcome-context/1' and c['data_class']=='synthetic' and c['plan_sha256']==expected_plan_sha256 and c['left_sha256']==digest(left_raw) and c['right_sha256']==digest(right_raw),'context binding')
    need(c['evidence_kind'] in ('native_reported','test_double'),'evidence kind');f=obj(c['flags'],FLAGS);need(all(type(v) is bool for v in f.values()),'invalid flags')
    full=mode in ('repeat','permutation','timezone');strict=mode=='timezone'
    values=[]
    for raw in (left_raw,right_raw):
        o=obj(parse(raw),('schema','data_class','app_commit','final_input_sha256','plan_sha256','snapshot'))
        need(o['schema']=='a148-outcome-observation/1' and o['data_class']=='synthetic' and o['app_commit']==app and o['final_input_sha256']==final and o['plan_sha256']==expected_plan_sha256,'observation binding')
        values.append(project(o['snapshot'],strict,full))
    a,b=values;findings=Counter();unknown=[];checks=0;ready=all(f.values());rule='F5' if mode=='repeat' else 'F10' if mode in ('permutation','timezone') else 'F9'
    def check(code,measured,ok):
        nonlocal checks
        if not measured:unknown.append(code+'_UNMEASURED');return
        checks+=1
        if not ok:findings[code]+=1
    for label,v in zip(('LEFT','RIGHT'),values):
        check('F9_FOREIGN_ASSETS_'+label,ready and v is not None,v is not None and v['photos']<=assets)
        if not ready or v is None or v['standins'] is None or not v['complete']:unknown.append('F7_'+label+'_UNMEASURED')
        else:
            checks+=max(1,v['standchecks']);findings.update(v['bad'])
        if ready and v is not None and v['complete']:
            check('F30_CITY_OF_TWO_TRIPS_OPEN_'+label,v['f30']['measured'],not v['f30']['two'])
            if v['f30']['more']:unknown.append('F30_CITY_OF_MORE_TRIPS_'+label)
    both=ready and a is not None and b is not None
    for k in BUCKETS:
        measured=both and a['buckets'][k] is not None and b['buckets'][k] is not None and (not full or a['details'] and b['details'])
        check(rule+'_'+k.upper(),measured,measured and Counter(a['buckets'][k])==Counter(b['buckets'][k]))
    measured=both and a['complete'] and b['complete'] and a['standins'] is not None and b['standins'] is not None and not a['unresolved'] and not b['unresolved'] and (not full or a['details'] and b['details'])
    check(rule+'_STANDINS',measured,measured and Counter(a['standins'])==Counter(b['standins']))
    if full:
        measured=both and a['complete'] and b['complete'] and a['details'] and b['details'] and a['matches'] is not None and b['matches'] is not None and not a['match_unresolved'] and not b['match_unresolved']
        check(rule+'_MATCHES',measured,measured and Counter(a['matches'])==Counter(b['matches']))
    return dict(schema='a148-outcome-report/1',data_class='synthetic',not_a_gate=True,app_commit=app,comparison_commit=comparison_commit,plan_sha256=expected_plan_sha256,left_sha256=digest(left_raw),right_sha256=digest(right_raw),context_sha256=digest(context_raw),mode=mode,evidence_kind=c['evidence_kind'],checks=checks,findings=dict(sorted(findings.items())),unknown=sorted(unknown),status='FINDING' if findings else 'UNMEASURED' if unknown or not checks else 'PASS')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('plan','left','right','context','output'):p.add_argument(k,type=Path)
    p.add_argument('--plan-sha256',required=True);p.add_argument('--comparison-commit',required=True);a=p.parse_args()
    r=compare(read(a.plan),read(a.left),read(a.right),read(a.context),expected_plan_sha256=a.plan_sha256,comparison_commit=a.comparison_commit)
    with a.output.open('xb') as f:f.write(canonical(r)+b'\n')


if __name__=='__main__':main()
