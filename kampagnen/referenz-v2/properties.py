"""A148 R-M1..5: explicit test preconditions; never learn truth from the app."""
from datetime import timedelta
import reference as ref
from contract_v2 import canonical


def result(code, ok=None, reason=''):
    return dict(code=code,status='UNMEASURED' if ok is None else 'PASS' if ok else 'FINDING',reason=reason)


def rm1(raw, trips):
    d=ref.load(raw); e=ref.reference(raw); ids={a['id'] for a in d['assets']}
    forbidden=set().union(*(set(c['members']) for c in e['constraints'] if c['kind']=='trip_forbidden'))
    seen=set(); groups=[]
    for t in trips:
        m=ref.unique(t['members'],ids);ref.need(m,'empty trip');groups.append(m);seen|=m
    if seen&forbidden:return result('R-M1',False,'explicit home/routine prohibition')
    # Exact trip count only when v1 proves closed-world coverage and separability.
    if e['counts']['trip_count'] is None:return result('R-M1',None,'unconfirmed home/episode evidence or rule boundary')
    expected={frozenset(t['members']) for t in e['trips']}
    return result('R-M1',len(groups)==len(expected) and {frozenset(m) for m in groups}==expected,'closed-world trip membership')


def normalize_library(d):
    # Treat only order as a change; all other facts and synthetic pins stay fixed.
    d=ref.strict_json(canonical(d));d['assets'].sort(key=lambda a:a['id']);d['albums'].sort(key=lambda a:a['id'])
    for a in d['assets']:a['subtypes'].sort()
    for a in d['albums']:a['members'].sort()
    t=d['truth'];t['episodes'].sort(key=lambda a:a['id'])
    for e in t['episodes']:e['members'].sort()
    for k in ('home_assets','home_cities','confirmed_home_assets'):t[k].sort()
    d['settings']['main_areas'].sort()
    return d


def normalized_groups(groups):
    return sorted(tuple(sorted(t['members'])) for t in groups)


def normalized_semantics(b):
    # Exact recorded v1 observations, excluding the source hash and unknown-reason order.
    out=dict(counts=b['counts'],unknowns=sorted(b['unknowns']))
    out['trips']=sorted((tuple(sorted(t['members'])),t['start'] or '',t['end'] or '') for t in b['trips'])
    for k in ('city_albums','month_albums'):out[k]=sorted((a['key'],tuple(sorted(a['members']))) for a in b[k])
    out['questions']=normalized_groups(b['questions'])
    return out


def bound(raw, b):
    from hashlib import sha256
    ref.need(b['schema']=='a137-result/1' and b['producer']=='swift' and b['data_class']=='synthetic' and b['fixture_sha256']==sha256(raw).hexdigest(),'observation not bound to input')


def rm2(raw1,raw2,b1,b2,*,same_run_context):
    d1,d2=ref.load(raw1),ref.load(raw2);bound(raw1,b1);bound(raw2,b2)
    if not same_run_context or normalize_library(d1)!=normalize_library(d2):return result('R-M2',None,'not an isolated permutation with same state and clock')
    return result('R-M2',normalized_semantics(b1)==normalized_semantics(b2),'observed semantics; unmeasured fields stay unmeasured')


def rm3(raw1,raw2,b1,b2,*,same_final_state,quiescent,controlled_history):
    d1,d2=ref.load(raw1),ref.load(raw2);bound(raw1,b1);bound(raw2,b2)
    if not (same_final_state and quiescent and controlled_history) or normalize_library(d1)!=normalize_library(d2):
        return result('R-M3',None,'final settings, decision history, cache/clock or complete input not matched')
    return result('R-M3',normalized_semantics(b1)==normalized_semantics(b2),'final quiescent recomputation only, not intermediate prefix')


def shifted(raw,days):
    d=ref.load(raw);ref.need(type(days) is int and days!=0,'nonzero integer shift required')
    delta=timedelta(days=days)
    for a in d['assets']:
        if a['captured_at'] is not None:a['captured_at']=(ref.timestamp(a['captured_at'])+delta).isoformat().replace('+00:00','Z')
    for e in d['truth']['episodes']:
        for k in ('start','end'):e[k]=(ref.day(e[k])+delta).isoformat()
    return canonical(d)


def rm4(raw1,raw2,b1,b2,days,*,clock_shifted,offsets_stable,history_free):
    d1,d2=ref.load(raw1),ref.load(raw2);bound(raw1,b1);bound(raw2,b2)
    if not (clock_shifted and offsets_stable and history_free) or d1['settings']['scope_year'] is not None or normalize_library(ref.load(shifted(raw1,days)))!=normalize_library(d2):
        return result('R-M4',None,'fixed scope, clock, timezone or state confounder')
    return result('R-M4',normalized_groups(b1['trips'])==normalized_groups(b2['trips']),'only trip memberships; calendar-month labels not invariant')


def rm5(raw, *, requirements, memberships, counted, sorted_ids, not_sorted, counts):
    """Independent controlled fixture requirement map; actual applied memberships, not proposals."""
    d=ref.load(raw);A={a['id']:a for a in d['assets']};ids=set(A)
    if requirements is None or memberships is None:return result('R-M5',None,'no independent area eligibility or actual album linkage')
    ref.need(set(requirements)==ids,'requirement map must cover all inputs')
    active=set(d['settings']['main_areas']) & {k for k in ('trips','cities','months') if d['settings'][k]}
    if 'other' in d['settings']['main_areas']:return result('R-M5',None,'other area semantics not covered')
    ref.need(set(memberships)==active,'missing/extra area membership observation')
    if d['settings']['scope_year'] is not None and any(ref.local_day(a) is None for a in A.values()):return result('R-M5',None,'unknown local date in year scope')
    covered={k:ref.unique(v,ids) for k,v in memberships.items()};expected=set();done=set()
    for k,a in A.items():
        req=set(requirements[k]);ref.need(req<=active,'invalid area requirements')
        if a['excluded'] or a['ignored'] or (d['settings']['scope_year'] is not None and (ref.local_day(a) is None or ref.local_day(a).year!=d['settings']['scope_year'])):continue
        if req:
            expected.add(k)
            # E30-90 (5), E30-92 T2-F2: a photo in its trip album is sorted, whatever else it fits.
            if 'trips' in req and k in covered['trips'] or all(k in covered[area] for area in req):done.add(k)
    C,S,U=(ref.unique(x,ids) for x in (counted,sorted_ids,not_sorted))
    actual=(counts['ring_total'],counts['ring_sorted'],counts['ring_unsorted'])
    if any(v is None for v in actual):return result('R-M5',None,'missing ring counts')
    return result('R-M5',C==expected and S==done and U==expected-done and actual==(len(expected),len(done),len(expected-done)),'distinct IDs in their trip album or in every required active area; not sum of albums')
