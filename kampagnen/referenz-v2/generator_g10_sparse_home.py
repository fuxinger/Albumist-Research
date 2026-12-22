"""Controlled G10 residence/visits witness; not a home-detection oracle.

Physical residence intervals are authored independently of photo density.
This is a candidate stratum, not the frozen r4 generator or an App result.
"""
from datetime import date, timedelta
from hashlib import sha256
import rm5_eligibility_witness as base
import reference as ref

HOME = dict(lat=48.0, lon=11.0, city='s-home', country='s-land1')
AWAY = dict(lat=41.0, lon=12.0, city='s-away', country='s-land2')
START = date(2024, 1, 1)
END = date(2024, 4, 30)
FIRST = date(2024, 1, 15)


def build(app_commit, recurrence, blocks):
    if type(recurrence) is not int or recurrence not in (14, 30):
        raise ValueError('unsupported visit-start spacing')
    if type(blocks) is not int or blocks not in (2, 3):
        raise ValueError('unsupported home capture blocks')
    second = FIRST + timedelta(days=recurrence)
    day = timedelta(days=1)
    intervals = [(START, FIRST-day, 'home'), (FIRST, FIRST+5*day, 'away'),
                 (FIRST+6*day, second-day, 'home'), (second, second+5*day, 'away'),
                 (second+6*day, END, 'home')]
    f, _ = base.build(app_commit, 'trips')
    f['assets'] = []
    f['truth'].update(home_assets=[], confirmed_home_assets=[], episodes=[])
    events = []
    def capture(when, place, episode, serial):
        key = 's-g10-%02d' % serial
        utc = when.isoformat()+'T12:00:00Z'
        f['assets'].append(dict(id=key, kind='photo', subtypes=[], captured_at=utc,
                                offset_minutes=60, location=dict(HOME if place=='home' else AWAY),
                                ignored=False, excluded=False))
        events.append(dict(id=key, actor='s-owner', physical_place='s-'+place,
                           capture_id='s-capture-'+key, utc=utc, interval=episode))
        return key
    for i, (start, end, place) in enumerate(intervals):
        episode = 's-stay-%d' % i
        # First and last residence blocks always photographed; the middle
        # block may contain no capture at all, even though home is occupied.
        if place == 'home':
            if i != 2 or blocks == 3:
                key = capture(start, place, episode, len(events))
                f['truth']['home_assets'].append(key)
                f['truth']['confirmed_home_assets'].append(key)
        else:
            members = [capture(start+j*day, place, episode, len(events)) for j in range(6)]
            f['truth']['episodes'].append(dict(id=episode, start=start.isoformat(), end=end.isoformat(),
                                                destination=dict(AWAY), members=members,
                                                purpose='vacation', answer='none'))
    raw = base.canonical(f)
    side = dict(schema='a148-g10-sparse-home/1', data_class='synthetic',
                recurrence_days=recurrence, home_capture_blocks=blocks,
                fixture_sha256=sha256(raw).hexdigest(),
                intervals=[dict(id='s-stay-%d'%i, actor='s-owner', physical_place='s-'+p,
                                start=a.isoformat(), end=b.isoformat())
                           for i,(a,b,p) in enumerate(intervals)], events=events)
    return raw, side


def verify(raw, side):
    """Strictly compare to predeclared world, plus independently check partition."""
    f = ref.load(raw)
    if type(side) is not dict:
        raise ValueError('invalid sidecar')
    expected_raw, expected = build(f['provenance']['app_commit'],
                                   side.get('recurrence_days'), side.get('home_capture_blocks'))
    if raw != expected_raw or side != expected:
        raise ValueError('deviation from predeclared world')
    intervals = side['intervals']
    by_interval = {i['id']: i for i in intervals}
    cursor = START
    for i in intervals:
        a, b = date.fromisoformat(i['start']), date.fromisoformat(i['end'])
        if a != cursor or b < a:
            raise ValueError('gap or overlap')
        cursor = b+timedelta(days=1)
    if cursor != END+timedelta(days=1):
        raise ValueError('incomplete residence timeline')
    homes, away = set(), set()
    seen, captures = set(), set()
    assets = {a['id']: a for a in f['assets']}
    for e in side['events']:
        a = assets[e['id']]
        i = by_interval[e['interval']]
        d = ref.local_day(a)
        if (e['id'] in seen or e['capture_id'] in captures or e['actor'] != i['actor']
                or e['physical_place'] != i['physical_place'] or e['utc'] != a['captured_at']
                or not date.fromisoformat(i['start']) <= d <= date.fromisoformat(i['end'])):
            raise ValueError('invalid event assignment')
        (homes if i['physical_place']=='s-home' else away).add(e['id'])
        seen.add(e['id']); captures.add(e['capture_id'])
    if seen != set(assets) or homes != set(f['truth']['home_assets']):
        raise ValueError('incomplete capture partition')
    if away != {k for e in f['truth']['episodes'] for k in e['members']}:
        raise ValueError('invalid away partition')
    home_days = {ref.local_day(assets[k]) for k in homes}
    away_days = {ref.local_day(assets[k]) for k in away}
    if len(away_days) <= len(home_days):
        raise ValueError('missing sparse-home contrast')
    return dict(home_photo_days=len(home_days), away_photo_days=len(away_days),
                residence_days=sum((date.fromisoformat(i['end'])-date.fromisoformat(i['start'])).days+1
                                   for i in intervals if i['physical_place']=='s-home'),
                visits=len(f['truth']['episodes']))
