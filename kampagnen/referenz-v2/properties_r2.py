"""A148 r2: independent, synthetic-only controlled properties. Not a product gate."""
from copy import deepcopy
from datetime import timedelta
from hashlib import sha256
import reference as ref
from contract_v2 import canonical
from properties import normalize_library
from contract_policy import home_observations, leg_possible, minimum_hours, separated


def require(ok, msg):
    ref.need(ok, msg)


def verdict(code, findings=(), unknown=(), checks=0):
    return dict(code=code, status='FINDING' if findings else 'UNMEASURED' if unknown or not checks else 'PASS',
                findings=list(findings), unknown=list(unknown), checks=checks, not_a_gate=True)


def observed(raw, o, app):
    d=ref.load(raw); ids={a['id'] for a in d['assets']}
    ref.pin(app,40)
    ref.obj(o,'schema data_class app_commit fixture_sha256 core_trips home_ids place_proposals trip_proposals')
    require(o['schema']=='a148-core-observation/1' and o['data_class']=='synthetic' and
            o['app_commit']==app and o['fixture_sha256']==sha256(raw).hexdigest(),'observation binding')
    def groups(v):
        if v is None:return None
        out=[]
        for g in ref.seq(v):
            m=ref.unique(g,ids);require(m,'empty group');out.append(frozenset(m))
        return out
    core=groups(o['core_trips']); places=groups(o['place_proposals'])
    homes=None if o['home_ids'] is None else ref.unique(o['home_ids'],ids)
    return d,core,homes,places,groups(o['trip_proposals'])


def controls(context, keys):
    require(type(context) is dict and set(context)==set(keys) and
            all(type(v) is bool for v in context.values()),'invalid independent context')
    return all(context.values())


def clean(d):
    # Deliberately narrow exact-fixture subset. Other cases stay unmeasured.
    a=d['assets']; t=d['truth']; ids={v['id'] for v in a}
    if not d['settings']['trips'] or d['settings']['scope_year'] is not None:return False
    if any(v['ignored'] or v['excluded'] or v['kind']!='photo' or v['subtypes'] or
           v['location'] is None or ref.local_day(v) is None for v in a):return False
    if set(t['home_assets'])!=set(t['confirmed_home_assets']):return False
    if any(e['purpose']!='vacation' or e['answer']!='none' for e in t['episodes']):return False
    return ids==set(t['home_assets'])|{k for e in t['episodes'] for k in e['members']}


def same_input(a,b):
    return normalize_library(a)==normalize_library(b)


def episode_bounds(d):
    a={v['id']:v for v in d['assets']}
    for e in d['truth']['episodes']:
        dates=[ref.local_day(a[k]) for k in e['members']]
        if any(v is None for v in dates):return False
        e['start']=min(dates).isoformat();e['end']=max(dates).isoformat()
    return True


def shifted_hours(raw,hours):
    require(type(hours) is int and 1<=hours<=23,'hour shift outside contract')
    d=ref.load(raw)
    for a in d['assets']:
        if a['captured_at'] is not None:
            a['captured_at']=(ref.timestamp(a['captured_at'])+timedelta(hours=hours)).isoformat().replace('+00:00','Z')
    require(episode_bounds(d),'episode date unknown')
    return canonical(d)


def equal_groups(code,a,b):
    if a is None or b is None:return verdict(code,unknown=['CORE_MEMBERS_NOT_MEASURED'])
    return verdict(code,[] if sorted(map(sorted,a))==sorted(map(sorted,b)) else ['TRIP_MEMBERS_CHANGED'],checks=1)


def rm4b(raw1,raw2,o1,o2,hours,*,app,context):
    d,a,_,_,_=observed(raw1,o1,app); e,b,_,_,_=observed(raw2,o2,app)
    ok=controls(context,('clock_shifted','offsets_controlled','history_free'))
    require(type(hours) is int and 1<=hours<=23,'hour shift outside contract')
    if not ok or not clean(d) or not clean(e):return verdict('R-M4b',unknown=['CLOCK_SCOPE_OR_FIXTURE_UNCONTROLLED'])
    if not same_input(ref.load(shifted_hours(raw1,hours)),e):return verdict('R-M4b',unknown=['NOT_ISOLATED_HOUR_SHIFT'])
    return equal_groups('R-M4b',a,b)


def rm6(raw,o,*,app,context):
    d,_,homes,places,trips=observed(raw,o,app)
    if not controls(context,('truth_independent','classification_complete')) or not clean(d):
        return verdict('R-M6',unknown=['HOME_OR_TRAVEL_TRUTH_UNCONTROLLED'])
    away={k for e in d['truth']['episodes'] for k in e['members']}; home=set(d['truth']['home_assets'])
    bad=[]; missing=[]; n=0
    if homes is None:missing.append('HOME_IDS_NOT_MEASURED')
    else:
        n+=1
        if homes&away:bad.append('TRAVEL_PHOTO_CLASSIFIED_HOME')
    for field,groups in (('TRIP',trips),('PLACE',places)):
        if groups is None:missing.append(field+'_ALBUM_MEMBERS_NOT_MEASURED')
        else:
            n+=1
            if any(home&m for m in groups):bad.append('HOME_PHOTO_IN_'+field+'_ALBUM')
    return verdict('R-M6',bad,missing,n)


def boundary(prev,e,A,home):
    """Do two consecutive visits form one trip? 'one', 'two', or the open question.

    Every number is one of the rules, none is measured in the App. Between two rules
    (for example far away, same place, five blank days) the answer stays open.
    """
    lo=max(ref.timestamp(A[k]['captured_at']) for k in prev['members'])
    hi=min(ref.timestamp(A[k]['captured_at']) for k in e['members'])
    hours=(hi-lo).total_seconds()/3600;blank=(ref.day(e['start'])-ref.day(prev['end'])).days-1
    if blank<0:return 'OVERLAPPING_EPISODES'
    apart=ref.km(prev['destination'],e['destination'])
    if not home:return 'HOME_PLACE_UNKNOWN'
    base=home[0][1]['location'];reach=[ref.km(base,x['destination']) for x in (prev,e)]
    far=min(reach)>300;near=max(reach)<300
    between=[(day,h) for day,h in home if lo<ref.timestamp(h['captured_at'])<hi]
    if between:
        possible=any(leg_possible(A[a],h) and leg_possible(h,A[b]) for _,h in between for a in prev['members'][-1:] for b in e['members'][:1])
        if far and apart<=5.01:
            # E30-91 R17: only a whole possible day at home makes two trips. Between the two
            # sure answers (no day fits; a day fits at half the model speed) it stays open.
            if hours<24:return 'one'
            travel=2*minimum_hours(base,e['destination'])
            return 'two' if possible and hours>=36+2*travel else 'HOME_DAY_BOUNDARY'
        # E30-91 R11: one feasible home photo separates, however short before departure.
        if far and apart>=150 and possible:return 'two'
        return 'two' if separated(prev,e,between,A) else 'HOME_WITNESS_NOT_PROVEN'
    # E30-110 (5): less than 300 km from home more than 72 hours without a photo separate.
    if near:return 'two' if hours>72 else 'one'
    if not far:return 'NEAR_AND_FAR_WITHOUT_RULE'
    # E30-91 R3 decided "one trip, as today" for four blank days; its question sheet names
    # up to seven as today's state. So five to seven only witness that nothing changed.
    if apart<=5.01:return 'one' if blank<=7 else 'SAME_TARGET_LONG_PAUSE'
    # E30-69 (2): two far places stay one trip as long as at most three days are blank.
    if apart>=150:return 'one' if blank<=3 else 'two'
    return 'NEIGHBOUR_TARGETS_WITHOUT_RULE'


def rm7(raw,o,*,app,context):
    """Exact travel proposals only in a clean independently controlled world.

    All photos are single independent shots; no named routine/place-album cases.
    Which consecutive visits form one trip decides boundary(); an open question
    there leaves the world unmeasured. Since A177 with E30-91 R3, R11, R17 and
    E30-110 (5), (6).
    """
    d,_,_,places,albums=observed(raw,o,app)
    if not controls(context,('truth_independent','independent_shots','travel_feasible','home_evidence_complete','proposal_scope_complete')) or not clean(d):
        return verdict('R-M7',unknown=['EXACT_WORLD_UNCONTROLLED'])
    if albums is None:return verdict('R-M7',unknown=['TRIP_PROPOSALS_NOT_MEASURED'])
    t=d['truth']; A={a['id']:a for a in d['assets']}; dates={k:ref.local_day(v) for k,v in A.items()}
    es=sorted(t['episodes'],key=lambda x:(x['start'],x['end'],x['id']))
    if any(min(dates[k] for k in e['members'])!=ref.day(e['start']) or
           max(dates[k] for k in e['members'])!=ref.day(e['end']) for e in es):
        return verdict('R-M7',unknown=['SHOT_THRESHOLD_OR_BOUNDARY_UNPROVEN'])
    for e in es:e['members'].sort(key=lambda k:ref.timestamp(A[k]['captured_at']))
    # E30-110 (6): a visit with fewer than five photos is no short trip, so it does
    # not help to make a place routine.
    short,edge=ref.group_candidates([e for e in es if len(e['members'])>=5],True)
    if edge or any(e['id'] in short and e['destination']['city'] is not None for e in es):
        return verdict('R-M7',unknown=['NAMED_ROUTINE_OR_DISTANCE_BOUNDARY'])
    if len(es)>1 and len({v['offset_minutes'] for v in A.values()})>1:
        return verdict('R-M7',unknown=['GAP_CALENDAR_UNCONTROLLED'])
    home=home_observations(d,dates,set(A)); expected=[]; prev=None
    for e in es:
        answer='two' if prev is None else boundary(prev,e,A,home)
        if answer=='two':expected.append(set(e['members']))
        elif answer=='one':expected[-1].update(e['members'])
        else:return verdict('R-M7',unknown=[answer])
        prev=e
    # E30-58 R2: no own proposal below five independent shots.
    small=[g for g in expected if len(g)<5];expected=[g for g in expected if len(g)>=5]
    bad=[] if sorted(map(sorted,expected))==sorted(map(sorted,albums)) else ['EXACT_TRAVEL_PROPOSALS_DIFFER']
    if any(g<=s for g in albums for s in small):bad=['OWN_PROPOSAL_BELOW_FIVE']
    missing=[]; n=1
    unnamed={k for e in es if e['destination']['city'] is None for k in e['members']}
    if unnamed:
        if places is None:missing.append('UNNAMED_PLACE_ALBUMS_NOT_MEASURED')
        else:
            n+=1
            if any(unnamed&m for m in places):bad.append('UNNAMED_PLACE_ALBUM')
    return verdict('R-M7',bad,missing,n)


def variant(raw,kind,episode=None):
    """Return transformed input and projection old ID -> required new IDs."""
    d=ref.load(raw); require(clean(d),'controlled fixture required'); A=d['assets']; t=d['truth']
    mapping={a['id']:[a['id']] for a in A}
    if kind in ('mirror_lat','mirror_lon','rotate_170','rotate_95'):
        for p in [a['location'] for a in A]+[e['destination'] for e in t['episodes']]:
            if kind=='mirror_lat':p['lat']=-p['lat']
            elif kind=='mirror_lon':p['lon']=-p['lon']
            else:p['lon']=(p['lon']+int(kind.split('_')[1])+180)%360-180
    elif kind=='remove_trip':
        es=[e for e in t['episodes'] if e['id']==episode];require(len(es)==1,'episode not found')
        removed=set(es[0]['members']);d['assets']=[a for a in A if a['id'] not in removed]
        t['episodes']=[e for e in t['episodes'] if e['id']!=episode]
        for a in d['albums']:a['members']=[k for k in a['members'] if k not in removed]
        for k in removed:mapping[k]=[]
    elif kind=='duplicate':
        require(len(A)<=50000,'duplicate exceeds limit')
        for i,a in enumerate(list(A)):
            k='s-rm8-copy-%d'%i;require(k not in mapping,'copy ID collision')
            b=deepcopy(a);b['id']=k;A.append(b);mapping[a['id']].append(k)
        for k in ('home_assets','confirmed_home_assets'):t[k]=[v for old in t[k] for v in mapping[old]]
        for e in t['episodes']:e['members']=[v for old in e['members'] for v in mapping[old]]
        for a in d['albums']:a['members']=[v for old in a['members'] for v in mapping[old]]
    elif kind=='add_home':
        require(A and t['confirmed_home_assets'],'known home required')
        model=next(a for a in A if a['id']==t['confirmed_home_assets'][0]); seen={ref.local_day(a) for a in A}
        require((max(seen)-min(seen)).days<=3660,'span exceeds bound')
        # Never inject a home photo during a planned journey; no altered truth.
        occupied=set()
        first,last=min(seen),max(seen)
        for e in t['episodes']:
            lo,hi=max(first,ref.day(e['start'])),min(last,ref.day(e['end']))
            occupied.update(lo+timedelta(days=i) for i in range((hi-lo).days+1))
        for i in range((max(seen)-min(seen)).days+1):
            day=min(seen)+timedelta(days=i)
            if day in seen or day in occupied:continue
            k='s-rm8-home-%d'%i;require(k not in mapping,'home ID collision')
            b=deepcopy(model); b['id']=k
            shift=day-ref.local_day(model);b['captured_at']=(ref.timestamp(model['captured_at'])+shift).isoformat().replace('+00:00','Z')
            A.append(b);t['home_assets'].append(k);t['confirmed_home_assets'].append(k)
    else:raise ValueError('unknown variant')
    out=canonical(d);ref.load(out)
    return out,mapping


def rm8(raw1,raw2,o1,o2,kind,*,app,context,episode=None):
    d,a,_,_,_=observed(raw1,o1,app);e,b,_,_,_=observed(raw2,o2,app)
    if not controls(context,('history_free','geocoder_and_offsets_controlled','thresholds_stable','travel_feasible')) or not clean(d) or not clean(e):
        return verdict('R-M8',unknown=['TRANSFORM_CONTEXT_UNCONTROLLED'])
    transformed,mapping=variant(raw1,kind,episode)
    if not same_input(ref.load(transformed),e):return verdict('R-M8',unknown=['NOT_ISOLATED_TRANSFORMATION'])
    if a is None or b is None:return verdict('R-M8',unknown=['CORE_MEMBERS_NOT_MEASURED'])
    expected=[frozenset(v for k in g for v in mapping[k]) for g in a]
    return equal_groups('R-M8',[g for g in expected if g],b)


def core_minimum_witness(raw,o,*,app,context):
    """M01/M02 native core boundary, separate from the R2 proposal threshold."""
    d,core,_,_,_=observed(raw,o,app)
    if not controls(context,('truth_independent','independent_shots','travel_feasible','core_config_five','home_confirmed')) or not clean(d):
        return verdict('M01-M02-CORE',unknown=['CORE_WITNESS_CONTEXT_UNCONTROLLED'])
    es=d['truth']['episodes']
    if len(es)!=1 or len(es[0]['members']) not in (4,5):
        return verdict('M01-M02-CORE',unknown=['NOT_ISOLATED_FOUR_FIVE_WITNESS'])
    if core is None:return verdict('M01-M02-CORE',unknown=['CORE_MEMBERS_NOT_MEASURED'])
    expected=[] if len(es[0]['members'])==4 else [frozenset(es[0]['members'])]
    return verdict('M01-M02-CORE',[] if sorted(map(sorted,core))==sorted(map(sorted,expected)) else ['CORE_FOUR_FIVE_BOUNDARY'],checks=1)
