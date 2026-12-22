"""G4: physical residence histories, not an oracle for detecting moves."""
from datetime import date, timedelta
from hashlib import sha256
import rm5_eligibility_witness as base
import reference as ref

START = date(2022, 1, 1)
CHANGE = date(2022, 6, 1)
END = date(2024, 12, 31)
DAY = timedelta(days=1)
PLACES = {'s-old': dict(lat=48.0, lon=11.0, city='s-old', country='s-land1'),
          's-new': dict(lat=41.0, lon=12.0, city='s-new', country='s-land2')}
DURATIONS = {'temporary-364': 364, 'temporary-366': 366, 'move': None}


def build(app_commit, variant):
    if variant not in DURATIONS:
        raise ValueError('unknown residence world')
    duration = DURATIONS[variant]
    periods = [(START, CHANGE-DAY, 's-old', 'ordinary-home')]
    if duration is None:
        periods.append((CHANGE, END, 's-new', 'ordinary-home'))
    else:
        back = CHANGE+duration*DAY
        periods.extend([(CHANGE, back-DAY, 's-new', 'temporary-residence'),
                        (back, END, 's-old', 'ordinary-home')])
    f, _ = base.build(app_commit, 'trips')
    f['settings'].update(scope_year=None, cities=True, main_areas=['trips', 'cities'])
    f['assets'] = []
    f['truth'].update(home_assets=[], confirmed_home_assets=[], home_cities=[],
                      home_country=None, episodes=[])
    intervals, events = [], []
    for i, (start, end, place, role) in enumerate(periods):
        sid = 's-stay-%d' % i
        intervals.append(dict(id=sid, start=start.isoformat(), end=end.isoformat(),
                              physical_place=place, role=role, actor='s-owner'))
        # Sample the interval endpoints and every 28th day, not the residence itself.
        dates = sorted({end} | {start+j*DAY for j in range(0, (end-start).days+1, 28)})
        for d in dates:
            key = 's-res-%03d' % len(events)
            utc = d.isoformat()+'T18:00:00Z'
            f['assets'].append(dict(id=key, kind='photo', subtypes=[], captured_at=utc,
                                    offset_minutes=0, location=dict(PLACES[place]),
                                    ignored=False, excluded=False))
            events.append(dict(id=key, capture_id='s-cap-'+key, interval=sid,
                               actor='s-owner', physical_place=place, utc=utc))
            if role == 'ordinary-home':
                f['truth']['home_assets'].append(key)
    # No time-independent home city/country or user answer is invented.
    raw = base.canonical(f)
    side = dict(schema='a148-g4-residence/1', data_class='synthetic', variant=variant,
                fixture_sha256=sha256(raw).hexdigest(), intervals=intervals, events=events,
                app_expectation='UNMEASURED', reason='temporal residence not represented by v1')
    return raw, side


def verify(raw, side):
    f = ref.load(raw)
    if type(side) is not dict or side.get('variant') not in DURATIONS:
        raise ValueError('invalid residence witness')
    expected_raw, expected = build(f['provenance']['app_commit'], side['variant'])
    if (raw, side) != (expected_raw, expected):
        raise ValueError('deviation from declared residence history')
    cursor = START
    intervals = {}
    for i in side['intervals']:
        a, b = date.fromisoformat(i['start']), date.fromisoformat(i['end'])
        if a != cursor or b < a or i['id'] in intervals:
            raise ValueError('invalid residence partition')
        intervals[i['id']] = (a, b, i)
        cursor = b+DAY
    if cursor != END+DAY:
        raise ValueError('incomplete residence timeline')
    assets = {a['id']: a for a in f['assets']}
    seen, captures, homes = set(), set(), set()
    for e in side['events']:
        a = assets[e['id']]
        start, end, i = intervals[e['interval']]
        if (e['id'] in seen or e['capture_id'] in captures or e['actor'] != i['actor']
                or e['physical_place'] != i['physical_place'] or e['utc'] != a['captured_at']
                or a['location'] != PLACES[i['physical_place']]
                or not start <= ref.local_day(a) <= end):
            raise ValueError('invalid capture assignment')
        seen.add(e['id']); captures.add(e['capture_id'])
        if i['role'] == 'ordinary-home':
            homes.add(e['id'])
    if seen != set(assets) or homes != set(f['truth']['home_assets']):
        raise ValueError('incomplete capture partition')
    return dict(residence_days=(END-START).days+1, captures=len(seen),
                temporary_days=sum((b-a).days+1 for a,b,i in intervals.values()
                                   if i['role']=='temporary-residence'),
                app_expectation='UNMEASURED')
