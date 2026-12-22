"""G1: independent physical place and lookup response; E30-69 witness."""
from datetime import date, timedelta
from hashlib import sha256
import rm5_eligibility_witness as base
import reference as ref

VARIANTS = ('unnamed', 'distinct-named')
STARTS = (date(2024, 2, 10), date(2024, 5, 10), date(2024, 9, 10))
HOME = dict(lat=48.0, lon=11.0, city='s-home', country='s-land1')


def build(app_commit, variant):
    if variant not in VARIANTS:
        raise ValueError('unknown G1 world')
    f, _ = base.build(app_commit, 'trips')
    f['settings'].update(cities=True, main_areas=['trips', 'cities'])
    f['assets'] = []
    f['truth'].update(home_assets=[], confirmed_home_assets=[], episodes=[])
    lookup, events = {}, []
    def capture(d, hour, loc, physical, episode):
        key = 's-g1-%03d' % len(events)
        utc = d.isoformat()+'T%02d:00:00Z' % hour
        f['assets'].append(dict(id=key, kind='photo', subtypes=[], captured_at=utc,
                                offset_minutes=0, location=dict(loc), ignored=False, excluded=False))
        events.append(dict(id=key, capture_id='s-cap-'+key, physical_place=physical,
                           episode=episode, utc=utc))
        return key
    for i, start in enumerate(STARTS):
        for d in (start-timedelta(days=2), start+timedelta(days=4)):
            k = capture(d, 18, HOME, 's-home', None)
            f['truth']['home_assets'].append(k)
            f['truth']['confirmed_home_assets'].append(k)
        physical = 's-away' if variant == 'unnamed' else 's-away-%d' % i
        loc = dict(lat=41.0, lon=12.0+i*0.5 if variant == 'distinct-named' else 12.0,
                   city=None if variant == 'unnamed' else 's-city-%d' % i,
                   country=None if variant == 'unnamed' else 's-land2')
        lookup[physical] = loc
        eid = 's-e%d' % i
        members = [capture(start+timedelta(days=j//6), 9+j%6, loc, physical, eid)
                   for j in range(12)]
        f['truth']['episodes'].append(dict(id=eid, start=start.isoformat(),
            end=(start+timedelta(days=1)).isoformat(), destination=dict(loc),
            members=members, purpose='vacation', answer='none'))
    raw = base.canonical(f)
    side = dict(schema='a148-g1/1', data_class='synthetic', variant=variant,
                fixture_sha256=sha256(raw).hexdigest(), lookup=lookup, events=events)
    return raw, side


def verify(raw, side):
    f = ref.load(raw)
    if type(side) is not dict or side.get('variant') not in VARIANTS:
        raise ValueError('invalid witness')
    if (raw, side) != build(f['provenance']['app_commit'], side['variant']):
        raise ValueError('deviation from declared world')
    return [frozenset(e['members']) for e in f['truth']['episodes']]


def compare(raw, side, trips, city_groups, *, context_verified, complete):
    """Observed own trip proposals and city proposal memberships, not detections.

    Native harness must establish clean eligible independent shots, unchanged
    switches, fixed lookup responses and complete proposal inventory. No native
    matching or title string is inferred. Only the unnamed case has this oracle.
    """
    expected = verify(raw, side)
    if side['variant'] != 'unnamed' or context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if trips is None or city_groups is None:
        return 'UNMEASURED'
    ids = {a['id'] for a in ref.load(raw)['assets']}
    def groups(rows):
        if type(rows) is not list:
            raise ValueError('invalid proposal inventory')
        return [frozenset(ref.unique(r, ids)) for r in rows]
    actual = groups(trips)
    cities = groups(city_groups)
    away = set().union(*expected)
    return ('PASS' if len(actual) == len(expected) and set(actual) == set(expected)
            and not any(g & away for g in cities) else 'FINDING')
