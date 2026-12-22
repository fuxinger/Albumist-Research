"""A148 comparison extension: synthetic observations; no app or product decisions."""
from collections import Counter
from hashlib import sha256
import json
from datetime import timedelta
import reference as ref


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def member_key(members):
    return sha256(canonical(sorted(members))).hexdigest()


def compare_extensions(raw, obs, *, expected_app_commit, reference_result=None, default_tree=False):
    """Strict v2 extension. v1 comparison remains a separate required component."""
    d=ref.load(raw); A={a['id']:a for a in d['assets']}; ids=set(A)
    expected=ref.reference(raw) if reference_result is None else reference_result
    ref.need(expected['fixture_sha256']==sha256(raw).hexdigest(), 'wrong reference fixture')
    ref.obj(obs,'schema data_class app_commit base trip_details question_details country_folders ring_ids')
    ref.need(obs['schema']=='a148-observation/2' and obs['data_class']=='synthetic','wrong schema')
    ref.pin(expected_app_commit,40);ref.need(obs['app_commit']==expected_app_commit,'wrong app pin');ref.flag(default_tree)
    b=ref.obj(obs['base'],'schema data_class producer fixture_sha256 trips city_albums month_albums questions counts constraints unknowns')
    ref.need(b['schema']=='a137-result/1' and b['producer']=='swift' and b['data_class']=='synthetic' and b['fixture_sha256']==sha256(raw).hexdigest() and b['constraints']==[], 'wrong observed fixture')
    findings=Counter(); unknown=Counter(); checks=0
    def check(code,ok):
        nonlocal checks
        checks+=1
        if not ok: findings[code]+=1
    trips={}
    for t in ref.seq(b['trips']):
        ref.obj(t,'members start end');m=ref.unique(t['members'],ids);ref.need(m,'empty trip')
        for k in ('start','end'):
            if t[k] is not None:ref.day(t[k])
        k=member_key(m);ref.need(k not in trips,'duplicate trip');trips[k]=(t,m)
    detail=obs['trip_details']; folders=obs['country_folders']; ring=obs['ring_ids']; D={}
    if detail is None:unknown['DESTINATION_TITLE_NOT_MEASURED']+=1
    else:
        for t in ref.seq(detail):
            ref.obj(t,'trip_key city country title_kind title_country title_year');k=t['trip_key'];ref.pin(k,64)
            ref.need(k in trips and k not in D,'bad trip detail key');D[k]=t
            for name in ('city','country','title_country'):
                if t[name] is not None:ref.key(t[name])
            ref.enum(t['title_kind'],'default custom unknown')
            if t['title_year'] is not None:ref.integer(t['title_year'],1,9999)
        ref.need(set(D)==set(trips),'incomplete detail list; use null for unavailable fields')
    # Exact assertions only in a closed, fully clean, independently identified episode.
    # No tolerance for a known date or membership; uncertain extra media are not false positives.
    E={frozenset(e['members']):e for e in d['truth']['episodes']}
    known_country={}; assigned=set()
    for e in expected['trips']:
        m=set(e['members']); matches=[k for k,(_,v) in trips.items() if m<=v]
        if len(matches)!=1:unknown['V1_REQUIRED_GROUP_NOT_MATCHED']+=1;continue
        k=matches[0];t,v=trips[k]; episode=E.get(frozenset(m))
        if episode is None or v!=m or k in assigned:
            unknown['EXACT_TRIP_DETAILS_UNRESOLVED']+=1;continue
        assigned.add(k)
        days=[ref.local_day(A[x]) for x in m]
        if all(x is not None for x in days) and min(days).isoformat()==e['start'] and max(days).isoformat()==e['end']:
            if t['start'] is None or t['end'] is None:unknown['BOUNDARY_NOT_MEASURED']+=1
            else:check('V2_LOCAL_BOUNDARY',t['start']==e['start'] and t['end']==e['end'])
        else:unknown['BOUNDARY_NOT_WITNESSED']+=1
        for field in ('city','country'):
            target=episode['destination'][field]
            # Synthetic fake geocoder may alias home and destination; no exact label assertion.
            if field=='city' and target in ref.aliased_home_keys(d):target=None
            if target is None or not all(A[x]['location'] and A[x]['location'][field]==target for x in m):
                unknown['DESTINATION_'+field.upper()+'_UNRESOLVED']+=1;continue
            if field=='country':known_country[k]=target
            if k not in D or D[k][field] is None:unknown['DESTINATION_'+field.upper()+'_NOT_MEASURED']+=1
            else:check('V2_DESTINATION_'+field.upper(),D[k][field]==target)
        if default_tree and k in D and D[k]['title_kind']=='default' and k in known_country and e['start'][:4]==e['end'][:4]:
            t=D[k]
            if t['title_country'] is None or t['title_year'] is None:unknown['DEFAULT_TITLE_NOT_MEASURED']+=1
            else:check('V2_DEFAULT_TITLE_TOKEN',t['title_country']==known_country[k] and t['title_year']==int(e['start'][:4]))
        else:unknown['TITLE_CUSTOM_OR_UNRESOLVED']+=1
    qs={}
    for q in ref.seq(b['questions']):
        ref.obj(q,'members');m=ref.unique(q['members'],ids);ref.need(m,'empty question')
        k=member_key(m);ref.need(k not in qs,'duplicate question');qs[k]=m
    Q={}
    if obs['question_details'] is None:unknown['QUESTION_TARGET_NOT_MEASURED']+=1
    else:
        for q in ref.seq(obs['question_details']):
            ref.obj(q,'question_key city country');k=q['question_key'];ref.pin(k,64)
            ref.need(k in qs and k not in Q,'invalid question detail')
            for field in ('city','country'):
                if q[field] is not None:ref.key(q[field])
            Q[k]=q
        ref.need(Q.keys()==qs.keys(),'incomplete question details')
    for c in expected['constraints']:
        if c['kind']!='question_required':continue
        members=set(c['members']);matched=[k for k,m in qs.items() if m&members]
        if not matched:continue # v1 records missing question
        targets={tuple(A[k]['location'][f] for f in ('city','country')) if A[k]['location'] else (None,None) for k in members}
        if len(targets)!=1 or any(None in t or t[0] in ref.aliased_home_keys(d) for t in targets):
            unknown['QUESTION_TARGET_UNRESOLVED']+=1;continue
        values=[(Q[k]['city'],Q[k]['country']) if k in Q else (None,None) for k in matched]
        if any(v in targets for v in values):check('V2_QUESTION_TARGET_PAIR',True)
        elif any(None in v for v in values):unknown['QUESTION_TARGET_NOT_MEASURED']+=1
        else:check('V2_QUESTION_TARGET_PAIR',False)
    if folders is None:unknown['COUNTRY_FOLDERS_NOT_MEASURED']+=1
    else:
        seen=set(); links={}
        for f in ref.seq(folders):
            ref.obj(f,'key trip_keys');key=ref.key(f['key']);ref.need(key not in seen,'duplicate folder');seen.add(key)
            ts=ref.seq(f['trip_keys']);ref.need(len(ts)==len(set(ts)) and all(x in trips for x in ts),'invalid folder links')
            for k in ts:links.setdefault(k,[]).append(key)
        if default_tree:
            for k,c in known_country.items():check('V2_COUNTRY_FOLDER',links.get(k,[])==[c])
            for k in set(trips)-known_country.keys():unknown['COUNTRY_FOLDER_TARGET_UNRESOLVED']+=1
        else:unknown['COUNTRY_FOLDER_MODE_UNRESOLVED']+=1
    if ring is None:unknown['RING_IDS_NOT_MEASURED']+=1
    else:
        ref.obj(ring,'counted sorted not_sorted');c,s,u=(ref.unique(ring[k],ids) for k in ('counted','sorted','not_sorted'))
        check('V2_RING_PARTITION',s.isdisjoint(u) and s|u==c)
        eligible={k for k,a in A.items() if not a['ignored'] and not a['excluded'] and (d['settings']['scope_year'] is None or ref.local_day(a) is not None and ref.local_day(a).year==d['settings']['scope_year'])}
        ambiguous={k for k in c if d['settings']['scope_year'] is not None and ref.local_day(A[k]) is None and not A[k]['ignored'] and not A[k]['excluded']}
        if ambiguous:unknown['RING_SCOPE_UNRESOLVED']+=1
        check('V2_RING_ELIGIBLE',c-ambiguous<=eligible)
        for field,v in [('ring_total',c),('ring_sorted',s),('ring_unsorted',u)]:
            n=b['counts'][field]
            if n is None:unknown['RING_COUNT_NOT_MEASURED']+=1
            else:check('V2_RING_COUNT_'+field.upper(),type(n) is int and n==len(v))
    return dict(checks=checks,findings=dict(sorted(findings.items())),unknown=dict(sorted(unknown.items())))


def compare(raw,obs,*,expected_app_commit,reference_impl=ref,default_tree=False):
    """Campaign adapter: require real existing v1 comparison, never silently skip it."""
    expected=reference_impl.reference(raw)
    ext=compare_extensions(raw,obs,expected_app_commit=expected_app_commit,reference_result=expected,default_tree=default_tree)
    v1=reference_impl.compare(raw,canonical(obs['base']),expected=expected)
    findings=Counter(ext['findings']);findings.update('V1:'+f['rule'] for f in v1['findings'])
    unknown=Counter(ext['unknown']);unknown.update('V1:'+x for x in v1['unknowns']);unknown.update('UNMEASURED:'+x for x in v1['unmeasured']);unknown.update('OBSERVED:'+x for x in obs['base']['unknowns'])
    return dict(schema='a148-diff/2',seed=ref.load(raw)['provenance']['seed'],fixture_sha256=sha256(raw).hexdigest(),app_commit=obs['app_commit'],observation_canonical_sha256=sha256(canonical(obs)).hexdigest(),
                status='FINDING' if findings else 'INCOMPLETE_OBSERVATION' if unknown else 'NO_SPECIFIED_DIFFERENCE',
                checks=v1['checks']+ext['checks'],findings=dict(sorted(findings.items())),unknown=dict(sorted(unknown.items())),not_a_gate=True)


def compare_a141(raw,obs,truth,*,expected_app_commit,reference_impl=ref,default_tree=False):
    """Use the already independently verified A141 r3 truth adapter, never app-derived truth."""
    import verify_r3
    d=ref.load(raw);ref.need(truth['schema']=='a141-truth/4' and truth['data_class']=='synthetic','wrong A141 truth schema')
    verify_r3.check_truth(d,truth)
    bursts=verify_r3.g.observations(d,truth)['burst_ids']
    out=compare(raw,obs,expected_app_commit=expected_app_commit,reference_impl=reference_impl,default_tree=default_tree)
    A={a['id']:a for a in d['assets']}
    for t in obs['base']['trips']:
        # Generous upper bound: even live, videos, unknown time and other media count
        # if georeferenced and not excluded/ignored; known native burst counts once.
        shots=set()
        for k in t['members']:
            a=A[k];day=ref.local_day(a)
            if a['location'] is None or a['ignored'] or a['excluded']:continue
            if d['settings']['scope_year'] is not None and day is not None and day.year!=d['settings']['scope_year']:continue
            shots.add(('burst',bursts[k]) if bursts[k] is not None else ('asset',k))
        out['checks']+=1
        if len(shots)<5:out['findings']['V2_R2_BELOW_FIVE_UPPER_BOUND']=out['findings'].get('V2_R2_BELOW_FIVE_UPPER_BOUND',0)+1
    history=bool(truth['answer_events'] or len(truth['home_intervals'])>1)
    groups=[set(t['members']) for t in obs['base']['trips']]
    for e in truth['expected']:
        if (not history and d['settings']['scope_year'] is None and d['settings']['trips'] and e['decision']==e['alternative_grouped_capture']['decision']=='own_trip' and 5<=len(e['required_clean_members'])<10):
            out['checks']+=1
            if sum(set(e['required_clean_members'])<=m for m in groups)!=1:out['findings']['V2_R2_REQUIRED_SMALL_TRIP_COVERAGE']=out['findings'].get('V2_R2_REQUIRED_SMALL_TRIP_COVERAGE',0)+1
        if e['decision']!=e['alternative_grouped_capture']['decision'] or e['decision'].endswith('unresolved'):
            out['unknown']['A141_CAPTURE_OR_LIVE_POLICY_UNRESOLVED']=out['unknown'].get('A141_CAPTURE_OR_LIVE_POLICY_UNRESOLVED',0)+1
    if history:
        out['unknown']['A141_HISTORY_TRACE_REQUIRED']=1
    out['truth_canonical_sha256']=sha256(canonical(truth)).hexdigest()
    out['status']='FINDING' if out['findings'] else 'INCOMPLETE_OBSERVATION' if out['unknown'] else 'NO_SPECIFIED_DIFFERENCE'
    return out
