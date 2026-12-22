"""R3/R4: observation limits, not Albumist product thresholds."""
from datetime import datetime
from math import asin, cos, radians, sin, sqrt


def home_observations(library, dates, eligible):
    assets = {a['id']: a for a in library['assets']}
    return [(dates[k], assets[k]) for k in sorted(set(library['truth']['home_assets']) & eligible)
            if dates[k] is not None and assets[k]['location'] is not None
            and assets[k]['kind'] == 'photo' and not assets[k]['subtypes']]


def home_days(library, dates, eligible):
    return {d for d, _ in home_observations(library, dates, eligible)}


def minimum_hours(a, b):
    """Explicit synthetic test-world travel model; NOT a real-world speed limit."""
    x, y = radians(a['lat']), radians(b['lat'])
    h = sin((y-x)/2)**2 + cos(x)*cos(y)*sin(radians(b['lon']-a['lon'])/2)**2
    km = 6371 * 2 * asin(sqrt(max(0, min(1, h))))
    return min(km / 250, 0.5 + km / 900)


def instant(a):
    return datetime.fromisoformat(a['captured_at'].replace('Z', '+00:00'))


def leg_possible(a, b):
    if any(x['location'] is None or x['captured_at'] is None for x in (a, b)):
        return False
    hours = (instant(b)-instant(a)).total_seconds()/3600
    return hours >= minimum_hours(a['location'], b['location'])


def separated(left, right, observed_home, assets):
    """Sufficient evidence: strict intervening home day and both model-feasible legs.

    If tied last/first timestamps have different positions, require every tied
    endpoint to be feasible. No witness means unknown, not permission to hide a trip.
    Caller supplies validated, eligible episode members and home observations.
    """
    left, right = sorted((left, right), key=lambda x: (x['start'], x['end']))
    if left['end'] >= right['start']:
        return False
    a, b = ([assets[k] for k in e['members']] for e in (left, right))
    if not a or not b or any(x['captured_at'] is None or x['location'] is None for x in a+b):
        return False
    last, first = max(map(instant, a)), min(map(instant, b))
    a = [x for x in a if instant(x) == last]
    b = [x for x in b if instant(x) == first]
    return any(left['end'] < d.isoformat() < right['start']
               and all(leg_possible(x, h) for x in a)
               and all(leg_possible(h, x) for x in b)
               for d, h in observed_home)


def aliased_home_keys(library):
    """Only the four-place random-generator geocoder: home and planned away share a key.

    This cannot establish that an observed town album is the actual home town.
    No distance cutoff or exemption for genuine home albums is introduced.
    """
    if library['provenance']['profile'] != 'random-library':
        return set()
    return set(library['truth']['home_cities']) & {
        e['destination']['city'] for e in library['truth']['episodes']
        if e['purpose'] == 'vacation' and e['answer'] == 'none'}
