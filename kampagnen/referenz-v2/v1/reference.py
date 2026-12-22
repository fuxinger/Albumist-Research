"""Independent, partial decision oracle for a137-library/1; standard library only."""
from __future__ import annotations
import argparse, hashlib, json, math, re, sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contract_policy import home_observations, separated, aliased_home_keys

MAX_BYTES = 16 * 1024 * 1024
KEY = re.compile(r's-[a-zA-Z0-9_-]{1,63}\Z')
COUNTS = 'assets photos videos scoped_assets excluded ignored ring_total ring_sorted ring_unsorted trip_count city_album_count month_album_count original_changes'.split()


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def obj(x, fields):
    need(type(x) is dict and set(x) == set(fields.split()), 'invalid object fields')
    return x


def seq(x, limit=100000):
    need(type(x) is list and len(x) <= limit, 'invalid/oversize array')
    return x


def flag(x):
    need(type(x) is bool, 'invalid boolean')


def integer(x, lo, hi):
    need(type(x) is int and lo <= x <= hi, 'invalid integer')


def enum(x, values):
    need(type(x) is str and x in values.split(), 'invalid enum')


def key(x):
    need(type(x) is str and KEY.fullmatch(x), 'non-synthetic key')
    return x


def pin(x, n):
    need(type(x) is str and re.fullmatch('[0-9a-f]{%d}' % n, x), 'invalid pin')


def unique(x, allowed=None):
    seq(x)
    for k in x:
        key(k)
        need(allowed is None or k in allowed, 'unknown asset')
    need(len(set(x)) == len(x), 'duplicate ID')
    return set(x)


def day(x):
    need(type(x) is str and re.fullmatch(r'\d{4}-\d{2}-\d{2}', x), 'invalid local date')
    return date.fromisoformat(x)


def timestamp(x):
    need(type(x) is str and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?Z', x), 'invalid UTC timestamp')
    return datetime.fromisoformat(x[:-1] + '+00:00')


def location(x):
    obj(x, 'lat lon city country')
    for field, bound in [('lat', 90), ('lon', 180)]:
        n = x[field]
        need(type(n) in (float, int) and -bound <= n <= bound and math.isfinite(n), 'invalid coordinates')
    for k in ('city', 'country'):
        if x[k] is not None:
            key(x[k])


def local_day(asset):
    if asset['captured_at'] is None or asset['offset_minutes'] is None:
        return None
    return (timestamp(asset['captured_at']) + timedelta(minutes=asset['offset_minutes'])).date()


def strict_json(raw):
    need(len(raw) <= MAX_BYTES, 'input too large')
    def pairs(xs):
        d = {}
        for k, v in xs:
            need(k not in d, 'duplicate JSON key')
            d[k] = v
        return d
    def bad(_):
        raise ValueError('nonfinite JSON')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_constant=bad)


def load(raw):
    d = strict_json(raw)
    obj(d, 'schema data_class provenance calendar settings assets albums truth')
    need(d['schema'] == 'a137-library/1' and d['data_class'] == 'synthetic' and d['calendar'] == 'gregorian', 'not synthetic v1')
    p = obj(d['provenance'], 'seed app_commit generator_blob fixture_blob profile')
    need(type(p['seed']) is str and re.fullmatch(r'0|[1-9][0-9]{0,19}', p['seed']), 'invalid seed')
    integer(int(p['seed']), 0, 2**64-1)
    for k in ('app_commit', 'generator_blob', 'fixture_blob'):
        pin(p[k], 40)
    enum(p['profile'], 'random-library z207-stratified handwritten')
    s = obj(d['settings'], 'scope_year trips cities months home_album main_areas')
    if s['scope_year'] is not None:
        integer(s['scope_year'], 1, 9999)
    for k in ('trips', 'cities', 'months', 'home_album'):
        flag(s[k])
    for a in seq(s['main_areas'], 4):
        enum(a, 'trips cities months other')
    need(len(set(s['main_areas'])) == len(s['main_areas']), 'duplicate area')
    ids = set()
    for a in seq(d['assets']):
        obj(a, 'id kind subtypes captured_at offset_minutes location ignored excluded')
        k = key(a['id']); need(k not in ids, 'duplicate asset'); ids.add(k)
        enum(a['kind'], 'photo video')
        for st in seq(a['subtypes'], 4):
            enum(st, 'screenshot live screen_recording other')
        need(len(set(a['subtypes'])) == len(a['subtypes']), 'duplicate subtype')
        if a['captured_at'] is not None:
            timestamp(a['captured_at'])
        if a['offset_minutes'] is not None:
            integer(a['offset_minutes'], -840, 840)
        if a['location'] is not None:
            location(a['location'])
        flag(a['ignored']); flag(a['excluded']); local_day(a)
    album_ids = set()
    for a in seq(d['albums']):
        obj(a, 'id owner members'); k = key(a['id'])
        need(k not in album_ids, 'duplicate album'); album_ids.add(k)
        enum(a['owner'], 'user albumist'); unique(a['members'], ids)
    t = obj(d['truth'], 'home_assets home_cities home_country confirmed_home_assets episodes')
    homes = unique(t['home_assets'], ids); unique(t['home_cities'])
    need(unique(t['confirmed_home_assets'], ids) <= homes, 'confirmed home not home truth')
    if t['home_country'] is not None:
        key(t['home_country'])
    seen = set(); episode_ids = set()
    for e in seq(t['episodes'], 2000):
        obj(e, 'id start end destination members purpose answer')
        k = key(e['id']); need(k not in episode_ids, 'duplicate episode'); episode_ids.add(k)
        need(day(e['start']) <= day(e['end']), 'reverse episode')
        location(e['destination']); members = unique(e['members'], ids)
        need(members and not members & (seen | homes), 'overlapping episode/home members')
        seen |= members
        enum(e['purpose'], 'vacation everyday unknown'); enum(e['answer'], 'none home routine')
    return d


def km(a, b):
    """Independent spherical distance, not Swift's distance or a product threshold choice."""
    lat1, lat2 = math.radians(a['lat']), math.radians(b['lat'])
    delta = math.radians(b['lon'] - a['lon'])
    v = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(delta/2)**2
    return 6371.0088 * 2 * math.asin(math.sqrt(max(0, min(1, v))))


def group_candidates(episodes, short_only=False):
    """Conservative all-pair windows, not transitive clustering. Near boundary = unknown.

    Return IDs in an unambiguous qualifying group and IDs touching an unresolved edge.
    10 m band is a test convention guarding distance-model rounding, not a product rule.
    """
    es = sorted(episodes, key=lambda e: (e['start'], e['id']))
    if short_only:
        es = [e for e in es if 1 <= (day(e['end'])-day(e['start'])).days+1 <= 3]
    threshold = 3 if short_only else 4
    definite, ambiguous = set(), set()
    # Use each observed visit as a candidate. Search for any clique of the necessary size
    # containing it, requiring both date and distance between all pairs. Bound test work.
    n = len(es); ops = 0
    edges = [dict() for _ in es]
    for i, a in enumerate(es):
        for j in range(i+1, n):
            b = es[j]; days = (day(b['start'])-day(a['start'])).days
            if days > 365:
                break
            if day(b['start']) <= day(a['end']):
                continue
            # The H5 cases are fully within the window; spanning its edge is unresolved.
            k = km(a['destination'], b['destination'])
            if k <= 5.01:
                edges[i][j] = edges[j][i] = (days < 365 and k < 4.99 and (day(b['end'])-day(a['start'])).days < 365)
    def search(group, candidates, certain):
        nonlocal ops
        if len(group) == threshold:
            return True
        if len(group)+len(candidates) < threshold:
            return False
        for k, j in enumerate(candidates):
            ops += 1
            need(ops <= 2_000_000, 'reference group search budget exceeded; no result')
            if certain and any(not edges[i].get(j, False) for i in group):
                continue
            if search(group+[j], [v for v in candidates[k+1:] if v in edges[j] and (not certain or edges[j][v])], certain):
                return True
        return False
    for i in range(n):
        if search([i], sorted(edges[i]), True):
            definite.add(es[i]['id'])
        elif search([i], sorted(edges[i]), False):
            ambiguous.add(es[i]['id'])
    return definite, ambiguous


def reference(raw):
    d = load(raw); assets = {a['id']: a for a in d['assets']}; s = d['settings']; t = d['truth']
    dates = {k: local_day(a) for k, a in assets.items()}
    year = s['scope_year']
    in_scope = {k for k, dt in dates.items() if year is None or dt is not None and dt.year == year}
    uncertain_scope = year is not None and any(dt is None for dt in dates.values())
    excluded = {k for k in in_scope if assets[k]['excluded']}
    ignored = {k for k in in_scope-excluded if assets[k]['ignored']}
    eligible = in_scope-excluded-ignored
    unknowns = set(); requirements = []; trips = []; cities = defaultdict(set); months = defaultdict(set)
    def req(rule, kind, members=(), key=None, detail=''):
        requirements.append(dict(rule=rule, kind=kind, members=sorted(members), key=key, detail=detail))
    if uncertain_scope:
        unknowns.add('SCOPE_LOCAL_DATE_UNKNOWN')
    for k in eligible:
        a = assets[k]
        if dates[k] is None or a['kind'] != 'photo' or a['subtypes']:
            unknowns.add('MONTH_DATE_OR_MEDIA_POLICY_UNKNOWN'); continue
        if s['months']:
            months[dates[k].isoformat()[:7]].add(k)
    if s['months']:
        unknowns.add('MONTH_MINIMUM_AND_COMPLETENESS_UNSPECIFIED')
    else:
        req('DECISIONS-18', 'month_forbidden', detail='month area disabled; no new month proposals')
    if not s['cities']:
        req('E30-23', 'city_forbidden', detail='city area disabled; no new city proposals')
    else:
        ambiguous_cities = aliased_home_keys(d)
        if ambiguous_cities:
            unknowns.add('R4_TEST_GEOCODER_HOME_AWAY_ALIAS')
        for city in t['home_cities']:
            if city not in ambiguous_cities:
                req('E30-23', 'city_forbidden', key=city, detail='home city; home album is a separate category')
    confirmed_home = set(t['confirmed_home_assets']) & eligible
    if confirmed_home:
        req('H5-Z193B', 'trip_forbidden', confirmed_home, detail='explicitly confirmed ordinary home')
    # Full clean, disjoint dated episodes only. Ambiguous overlapping planned episodes,
    # clipped scope, missing metadata, excluded/ignored members never turn into hard truth.
    episodes = sorted(t['episodes'], key=lambda e: (e['start'], e['end'], e['id']))
    overlaps = set()
    for i, a in enumerate(episodes):
        for b in episodes[i+1:]:
            if b['start'] > a['end']:
                break
            overlaps.update((a['id'], b['id']))
    valid = []
    for e in episodes:
        m = set(e['members'])
        if not m & in_scope:
            continue
        if (e['id'] in overlaps or not m <= eligible or any(dates[k] is None or not day(e['start']) <= dates[k] <= day(e['end']) or assets[k]['location'] is None or assets[k]['kind'] != 'photo' or assets[k]['subtypes'] for k in m)):
            unknowns.add('EPISODE_OVERLAP_OR_INCOMPLETE_INPUT'); continue
        if e['purpose']=='vacation' and e['answer'] != 'none':
            unknowns.add('EPISODE_CONFLICTING_PURPOSE_AND_ANSWER'); continue
        if e['answer']=='home':
            req('H5-Z207', 'trip_forbidden', m, detail='explicit home response'); continue
        if e['answer']=='routine':
            req('H5-Z207', 'trip_forbidden', m, detail='explicit habitual-place response')
            unknowns.add('CONFIRMED_ROUTINE_ALBUM_TYPE_UNSPECIFIED'); continue
        if e['purpose']=='everyday':
            unknowns.add('EVERYDAY_WITHOUT_RESPONSE'); continue
        valid.append(e)
    short, short_edge = group_candidates(valid, True)
    recurrent, recurrence_edge = group_candidates(valid, False)
    if short_edge or recurrence_edge:
        unknowns.add('E30-50_OR_53_WINDOW_DISTANCE_BOUNDARY')
    visits_by_city = defaultdict(list)
    question_episodes = []
    for e in valid:
        m = set(e['members']); city = e['destination']['city']
        if city is not None:
            visits_by_city[city].append(e)
        if e['id'] in short_edge:
            continue
        if e['id'] in short:
            if city and city not in t['home_cities'] and s['cities']:
                cities[city] |= m
                req('E30-50', 'city_contains', m, city, 'three qualifying short visits; city album')
                req('E30-50', 'trip_forbidden', m, detail='qualifying short routine visit')
            else:
                unknowns.add('ROUTINE_CITY_DISABLED_OR_UNRESOLVED')
            continue
        if s['trips']:
            # E30-58 R2: own proposals need at least five independent GPS shots.
            # All members above are clean GPS photos. Their count is an upper bound
            # on independent shots; v1 has no burst key. Do not invent a separate
            # proposal requirement below five or on an unproven 5..9-shot fixture.
            if len(m) < 5:
                unknowns.add('E30_58_OWN_ALBUM_BELOW_FIVE_SHOTS'); continue
            if len(m) < 10 and d['provenance']['profile'] != 'random-library':
                unknowns.add('E30_58_INDEPENDENT_SHOTS_UNPROVEN'); continue
            trips.append(dict(members=sorted(m), start=e['start'], end=e['end']))
            req('E30-52/53', 'trip_contains', m, detail='planned travel; repeat count alone never hides it')
            if e['id'] in recurrent:
                question_episodes.append(e)
        else:
            unknowns.add('TRIP_SWITCH_DETECTION_VS_PROPOSAL_UNSPECIFIED')
    # One question may cover a repeated destination; conservative connected components
    # are used only for the lower bound on questions, never to merge travel/routine.
    remaining = list(question_episodes)
    while remaining:
        group = [remaining.pop()]
        for a in group:
            near = [b for b in remaining if abs((day(a['start'])-day(b['start'])).days) < 365 and km(a['destination'], b['destination']) < 4.99]
            group.extend(near)
            remaining = [b for b in remaining if b not in near]
        req('E30-53', 'question_required', set().union(*(set(e['members']) for e in group)), detail='at least one question for this repeated unconfirmed destination')
    # A single distinct visit cannot create a new city album. Avoid asserting single if
    # unidentified observations at that city or invalid episodes might contain other visits.
    for city, visits in visits_by_city.items():
        if not s['cities'] or city in t['home_cities']:
            continue
        known_members = set().union(*(set(e['members']) for e in visits))
        actual_city = {k for k in eligible if assets[k]['location'] and assets[k]['location']['city']==city}
        if len(visits)==1 and actual_city <= known_members and not any(e['destination']['city']==city and e not in visits for e in episodes):
            req('E30-23', 'city_forbidden', key=city, detail='only one observed visit')
        elif len(visits)>1 and city not in cities:
            unknowns.add('CITY_MINIMUM_PHOTOS_UNSPECIFIED')
    # No exact trip/city/album totals from unconfirmed home or arbitrary photos.
    unknowns.add('GENERAL_TRIP_SEGMENTATION_AND_HOME_HEURISTIC_UNSPECIFIED')
    unknowns.add('CITY_ALBUM_COMPLETENESS_UNSPECIFIED')
    active = set(s['main_areas']) & {k for k in ('trips','cities','months') if s[k]}
    no_main = not active and 'other' not in s['main_areas']
    if not no_main:
        unknowns.add('RING_MEMBERSHIP_AND_COMPLETION_NOT_FULLY_SPECIFIED')
    counts = dict.fromkeys(COUNTS)
    counts.update(assets=len(assets), photos=sum(a['kind']=='photo' for a in assets.values()), videos=sum(a['kind']=='video' for a in assets.values()), original_changes=0)
    if not uncertain_scope:
        counts.update(scoped_assets=len(in_scope), excluded=len(excluded), ignored=len(ignored))
    if no_main:
        counts.update(ring_total=0, ring_sorted=0, ring_unsorted=0)
    if not s['cities']:
        counts['city_album_count']=0
    if not s['months']:
        counts['month_album_count']=0
    # Exact trip total only for fully covered, clean, confirmed-home cases.
    known=set(confirmed_home)
    for c in requirements:
        if c['kind'] in ('trip_contains','trip_forbidden'):
            known.update(c['members'])
    observed_home = home_observations(d, dates, eligible)
    ordered_trips = sorted(trips, key=lambda x: (x['start'], x['end']))
    if any(not separated(a,b,observed_home,assets) for a,b in zip(ordered_trips,ordered_trips[1:])):
        unknowns.add('R3_TRIP_SEPARATION_NOT_OBSERVED')
    if s['trips'] and not uncertain_scope and in_scope==eligible and known==eligible and not any(u.startswith(('EPISODE_', 'E30-50_OR_53_', 'E30_58_', 'EVERYDAY_', 'ROUTINE_', 'R3_')) for u in unknowns):
        counts['trip_count']=len(trips)
    if not assets:
        counts.update(trip_count=0, city_album_count=0, month_album_count=0, ring_total=0, ring_sorted=0, ring_unsorted=0)
    return dict(schema='a137-result/1', data_class='synthetic', producer='reference', fixture_sha256=hashlib.sha256(raw).hexdigest(),
                trips=trips, city_albums=[dict(key=k,members=sorted(v)) for k,v in sorted(cities.items())],
                month_albums=[dict(key=k,members=sorted(v)) for k,v in sorted(months.items())], questions=[dict(members=c['members']) for c in requirements if c['kind']=='question_required'], counts=counts,
                constraints=sorted(requirements,key=lambda x:(x['kind'],x['key'] or '',x['members'],x['rule'])), unknowns=sorted(unknowns))


def compare(raw, observed_raw, *, expected=None):
    d=load(raw); expected=reference(raw) if expected is None else expected
    need(expected['schema']=='a137-result/1' and expected['producer']=='reference' and expected['data_class']=='synthetic' and expected['fixture_sha256']==hashlib.sha256(raw).hexdigest(), 'invalid reference projection')
    o=strict_json(observed_raw)
    obj(o,'schema data_class producer fixture_sha256 trips city_albums month_albums questions counts constraints unknowns')
    need(o['schema']=='a137-result/1' and o['data_class']=='synthetic' and o['producer']=='swift' and o['fixture_sha256']==expected['fixture_sha256'] and o['constraints']==[], 'wrong result provenance')
    need(type(o['unknowns']) is list and all(type(x) is str for x in o['unknowns']), 'invalid unknowns')
    assets={a['id']:a for a in d['assets']}; ids=set(assets); dates={k:local_day(a) for k,a in assets.items()}
    trips=[]; questions=[]; groups={}; findings=[]; unmeasured=[]; checks=0
    def check(rule, condition, detail):
        nonlocal checks
        checks+=1
        if not condition:findings.append(dict(rule=rule, detail=detail))
    def check_members(m):
        for k in m:
            check('DECISIONS-22',not assets[k]['excluded'] and (d['settings']['scope_year'] is None or dates[k] is None or dates[k].year==d['settings']['scope_year']),'excluded/out-of-scope proposal member: '+k)
    for x in seq(o['trips']):
        obj(x,'members start end'); m=unique(x['members'],ids);need(m,'empty trip')
        if x['start'] is not None:day(x['start'])
        if x['end'] is not None:day(x['end'])
        if x['start'] is not None and x['end'] is not None:need(x['start']<=x['end'],'reverse trip')
        check_members(m);trips.append(m)
    seen=set()
    for m in trips:
        check('TRIP_DISJOINT',not seen&m,'photo belongs to more than one trip'); seen|=m
    for field in ('city_albums','month_albums'):
        groups[field]={}
        for x in seq(o[field]):
            obj(x,'key members'); k=x['key']
            if field=='city_albums':key(k)
            else:need(type(k) is str and re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',k),'invalid month key')
            need(k not in groups[field],'duplicate album key');m=unique(x['members'],ids);need(m,'empty proposal');groups[field][k]=m;check_members(m)
            if field=='month_albums':
                for a in m:
                    if dates[a] is not None:check('DECISIONS-114',dates[a].isoformat()[:7]==k,'wrong local month: '+a)
    for x in seq(o['questions']):
        obj(x,'members'); m=unique(x['members'],ids);need(m,'empty question');questions.append(m)
    counts=obj(o['counts'],' '.join(COUNTS));
    for k,n in counts.items():
        if n is not None:integer(n,0,2**53-1)
        v=expected['counts'][k]
        if v is not None:
            if n is None:unmeasured.append(k)
            else:check('COUNT-'+k,n==v,'expected %s, observed %s'%(v,n))
    for field,k,actual in [('trips','trip_count',trips),('city_albums','city_album_count',groups['city_albums']),('month_albums','month_album_count',groups['month_albums'])]:
        if counts[k] is not None:check('COUNT-'+field,counts[k]==len(actual),'count vs groups')
    if all(counts[k] is not None for k in ('ring_total','ring_sorted','ring_unsorted')):
        check('RING_PARTITION',counts['ring_sorted']+counts['ring_unsorted']==counts['ring_total'],'ring partition')
    if counts['ring_total'] is not None and all(counts[k] is not None for k in ('scoped_assets','excluded','ignored')):
        check('RING_EXCLUSIONS',counts['ring_total']<=counts['scoped_assets']-counts['excluded']-counts['ignored'],'ring includes ineligible assets')
    assigned=defaultdict(list)
    comparison_unknowns=set(expected['unknowns'])
    eligible={k for k,a in assets.items() if not a['excluded'] and not a['ignored'] and (d['settings']['scope_year'] is None or dates[k] is not None and dates[k].year==d['settings']['scope_year'])}
    observed_home=home_observations(d,dates,eligible)
    episode_by_members={frozenset(e['members']):e for e in d['truth']['episodes']}
    for c in expected['constraints']:
        m=set(c['members']);k=c['key']; kind=c['kind']; rule=c['rule']
        if kind=='trip_contains':
            matches=[i for i,t in enumerate(trips) if m<=t]
            check(rule,len(matches)==1,'missing or split required travel episode '+','.join(sorted(m)))
            if len(matches)==1:
                episode=episode_by_members[frozenset(m)]
                for prior in assigned[matches[0]]:
                    if separated(prior,episode,observed_home,assets):
                        check('TRIP_SEPARATION',False,'separate planned visits merged despite model-feasible observed home return')
                    else:
                        comparison_unknowns.add('R3_TRIP_SEPARATION_NOT_OBSERVED')
                assigned[matches[0]].append(episode)
        elif kind=='trip_forbidden':check(rule,not m&seen,'forbidden home/routine photo in trip')
        elif kind=='city_contains':check(rule,m<=groups['city_albums'].get(k,set()),'routine city album missing members')
        elif kind=='city_forbidden':check(rule,not groups['city_albums'] if k is None else k not in groups['city_albums'],'forbidden new city album')
        elif kind=='month_forbidden':check(rule,not groups['month_albums'],'month proposals disabled')
        elif kind=='question_required':check(rule,any(q&m for q in questions),'no corrective question for recurring visit')
    return dict(schema='a137-diff/1',fixture_sha256=expected['fixture_sha256'],status='FINDING' if findings else ('INCOMPLETE_OBSERVATION' if unmeasured else 'NO_SPECIFIED_DIFFERENCE'),checks=checks,findings=findings,unmeasured=sorted(unmeasured),unknowns=sorted(comparison_unknowns),not_a_gate=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('fixture',type=Path);p.add_argument('--observed',type=Path);args=p.parse_args()
    def read(path):
        need(path.is_file() and not path.is_symlink() and path.stat().st_size<=MAX_BYTES,'invalid fixture file')
        return path.read_bytes()
    try:
        raw=read(args.fixture);out=compare(raw,read(args.observed)) if args.observed else reference(raw)
        print(json.dumps(out,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2))
    except (ValueError,TypeError,KeyError,OverflowError,OSError) as exc:
        print(json.dumps(dict(status='INVALID_OR_UNRESOLVED_INPUT',error=type(exc).__name__)),file=sys.stderr);return 2
    return 1 if out.get('status')=='FINDING' else 0

if __name__=='__main__':sys.exit(main())
