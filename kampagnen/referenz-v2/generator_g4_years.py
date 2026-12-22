"""G4 controlled multi-year strata; no App result or title oracle."""
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import rm5_eligibility_witness as base
import reference as ref

# Dates and literal policy expectations are authored, not inferred from App output.
# 364/366 avoid the exact 365-day boundary in the general v1 oracle.
PLANS = {
    'within': (2022, 2024, ('2022-12-30', '2023-04-15', '2023-08-15', '2023-12-29'), 4, True),
    'outside': (2022, 2024, ('2022-12-30', '2023-04-15', '2023-08-15', '2023-12-31'), 4, False),
    'eight-years': (2015, 2024, ('2016-05-07', '2020-05-07', '2024-05-07'), 2, False),
}
HOME = dict(lat=48.0, lon=11.0, city='s-home', country='s-land1')
AWAY = dict(lat=41.0, lon=12.0, city='s-away', country='s-land2')


def build(app_commit, variant):
    if variant not in PLANS:
        raise ValueError('unknown G4 world')
    first, last, starts, duration, question = PLANS[variant]
    f, _ = base.build(app_commit, 'trips')
    f['settings'].update(scope_year=None, cities=True, main_areas=['trips', 'cities'])
    f['assets'] = []
    f['truth'].update(home_assets=[], confirmed_home_assets=[], episodes=[])
    code = Path(__file__).read_bytes()
    import hashlib
    f['provenance']['generator_blob'] = hashlib.sha1(b'blob '+str(len(code)).encode()+b'\0'+code).hexdigest()
    events = []
    def capture(d, hour, loc, episode):
        key = 's-g4-%03d' % len(events)
        utc = d.isoformat()+'T%02d:00:00Z' % hour
        f['assets'].append(dict(id=key, kind='photo', subtypes=[], captured_at=utc,
                                offset_minutes=0, location=dict(loc), ignored=False, excluded=False))
        events.append(dict(id=key, capture_id='s-cap-'+key, actor='s-owner',
                           physical_place=loc['city'], local_day=d.isoformat(), episode=episode))
        return key
    for year in range(first, last+1):
        for month, day in ((1, 10), (6, 15), (12, 20)):
            k = capture(date(year, month, day), 12, HOME, None)
            f['truth']['home_assets'].append(k)
            f['truth']['confirmed_home_assets'].append(k)
    for i, start in enumerate(starts):
        begin = date.fromisoformat(start)
        end = begin+timedelta(days=duration-1)
        eid = 's-e%d' % i
        members = [capture(begin+timedelta(days=j%duration), 8+j, AWAY, eid) for j in range(12)]
        f['truth']['episodes'].append(dict(id=eid, start=start, end=end.isoformat(),
                                          destination=dict(AWAY), members=members,
                                          purpose='vacation', answer='none'))
    raw = base.canonical(f)
    side = dict(schema='a148-g4-years/1', variant=variant, data_class='synthetic',
                fixture_sha256=sha256(raw).hexdigest(), calendar_years=[first, last], events=events,
                expected=dict(travel_episodes=len(starts), routine_episodes=0,
                              question_required=question, trip_photos=12*len(starts)))
    return raw, side


def verify(raw, side):
    f = ref.load(raw)
    expected_raw, expected = build(f['provenance']['app_commit'], side['variant'])
    if raw != expected_raw or side != expected:
        raise ValueError('deviation from declared G4 world')
    assets = {a['id']: a for a in f['assets']}
    episodes = {e['id']: e for e in f['truth']['episodes']}
    seen, captures = set(), set()
    for e in side['events']:
        a = assets[e['id']]
        d = ref.local_day(a)
        if (e['id'] in seen or e['capture_id'] in captures or d.isoformat() != e['local_day']
                or a['location']['city'] != e['physical_place']):
            raise ValueError('invalid capture assignment')
        if e['episode'] is None:
            if e['id'] not in f['truth']['home_assets']:
                raise ValueError('invalid home assignment')
        else:
            trip = episodes[e['episode']]
            if e['id'] not in trip['members'] or not trip['start'] <= e['local_day'] <= trip['end']:
                raise ValueError('invalid trip assignment')
        seen.add(e['id']); captures.add(e['capture_id'])
    if seen != set(assets):
        raise ValueError('incomplete capture partition')
    return side['expected'].copy()
