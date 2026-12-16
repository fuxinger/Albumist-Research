"""G10 synthetic boundary witness: fixed lookup map, two input orders.

No real jurisdiction, cache precision, or App outcome is asserted.
"""
from hashlib import sha256
import rm5_eligibility_witness as base
import reference as ref

# Integer microdegrees: nearby points across an invented boundary.
POINTS = {'s-west': (41000000, 11999900),
          's-east': (41000000, 12000100),
          's-edge': (41000000, 12000000)}
GROUPS = ('s-west', 's-east', 's-edge', 's-west', 's-east',
          's-west', 's-east', 's-edge', 's-west', 's-east')


def build(app_commit, variant, order):
    if variant not in ('resolved', 'unknown') or order not in ('forward', 'reverse'):
        raise ValueError('unsupported boundary witness')
    f, _ = base.build(app_commit, 'trips')
    lookup = {}
    for key, (lat, lon) in POINTS.items():
        city, country = {'s-west': ('s-west-city', 's-west-land'),
                         's-east': ('s-east-city', 's-east-land'),
                         's-edge': (None, None) if variant == 'unknown' else
                                   ('s-west-city', 's-west-land')}[key]
        lookup[key] = dict(lat=lat / 1000000, lon=lon / 1000000,
                           city=city, country=country)
    by_id = {a['id']: a for a in f['assets']}
    events = []
    for key, physical in zip(base.TRIP, GROUPS):
        by_id[key]['location'] = dict(lookup[physical])
        events.append(dict(id=key, actor='s-owner', capture_id='s-cap-'+key,
                           physical_place=physical, utc=by_id[key]['captured_at']))
    # The trip spans the artificial boundary; do not invent a single country.
    f['truth']['episodes'][0]['destination'] = dict(lat=41.0, lon=12.0, city=None, country=None)
    if order == 'reverse':
        f['assets'].reverse()
    raw = base.canonical(f)
    side = dict(schema='a148-g10-boundary/1', data_class='synthetic', variant=variant,
                order=order, fixture_sha256=sha256(raw).hexdigest(),
                point_microdegrees={k:list(v) for k,v in POINTS.items()},
                lookup=lookup, events=events)
    return raw, side


def verify(raw, side):
    f = ref.load(raw)
    if type(side) is not dict:
        raise ValueError('invalid sidecar')
    expected_raw, expected = build(f['provenance']['app_commit'], side.get('variant'), side.get('order'))
    if raw != expected_raw or base.canonical(side) != base.canonical(expected):
        raise ValueError('deviation from declared boundary world')
    assets = {a['id']: a for a in f['assets']}
    seen, captures = set(), set()
    for e in side['events']:
        a = assets[e['id']]
        point = e['physical_place']
        response = side['lookup'][point]
        if (e['id'] in seen or e['capture_id'] in captures or a['location'] != response
                or e['utc'] != a['captured_at'] or e['actor'] != 's-owner'
                or (round(response['lat']*1000000), round(response['lon']*1000000)) != POINTS[point]):
            raise ValueError('inconsistent boundary assignment')
        seen.add(e['id']); captures.add(e['capture_id'])
    if seen != set(base.TRIP):
        raise ValueError('incomplete trip capture partition')
    return dict(trip_assets=len(seen), physical_points=len(POINTS),
                unknown=sum(assets[k]['location']['country'] is None for k in seen))


def verify_pair(left, right):
    """Only compare orders under the same fixed lookup map and input facts."""
    a, sa = left; b, sb = right
    verify(a, sa); verify(b, sb)
    if sa['variant'] != sb['variant'] or sa['order'] == sb['order']:
        raise ValueError('not a comparable order pair')
    fa, fb = ref.load(a), ref.load(b)
    for f in (fa, fb):
        f['assets'].sort(key=lambda x:x['id'])
    if base.canonical(fa) != base.canonical(fb) or sa['lookup'] != sb['lookup'] or sa['events'] != sb['events']:
        raise ValueError('different inputs or lookup context')
    return True
