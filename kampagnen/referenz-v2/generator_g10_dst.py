"""G10 deterministic synthetic clock witnesses; not an IANA zone claim."""
from datetime import datetime, timedelta
from hashlib import sha256
import rm5_eligibility_witness as base
import reference as ref

# Explicit, versioned test-world schedules and independent wall-clock truth.
# Spring jumps over 02:xx; fall repeats 02:xx with two distinct UTC instants.
WORLDS = {
    'spring': ('2024-03-31', 60, 120, (
        ('00:00', '01:00', 0), ('00:15', '01:15', 0),
        ('00:30', '01:30', 0), ('00:45', '01:45', 0),
        ('00:59', '01:59', 0), ('01:00', '03:00', 0),
        ('01:15', '03:15', 0), ('01:30', '03:30', 0),
        ('01:45', '03:45', 0), ('02:00', '04:00', 0))),
    'fall': ('2024-10-27', 120, 60, (
        ('00:00', '02:00', 0), ('00:15', '02:15', 0),
        ('00:30', '02:30', 0), ('00:45', '02:45', 0),
        ('00:59', '02:59', 0), ('01:00', '02:00', 1),
        ('01:15', '02:15', 1), ('01:30', '02:30', 1),
        ('01:45', '02:45', 1), ('02:00', '03:00', 0))),
}


def build(app_commit, variant):
    day, before, after, rows = WORLDS[variant]
    f, _ = base.build(app_commit, 'trips')
    # No GPS/clock ambiguity in this controlled world; home witnesses lie on either side.
    home_days = ('2024-03-28', '2024-04-03') if variant == 'spring' else ('2024-10-24', '2024-10-30')
    assets = {a['id']: a for a in f['assets']}
    for i, key in enumerate(base.HOME):
        assets[key].update(captured_at=home_days[i]+'T09:00:00Z', offset_minutes=(before, after)[i])
    events = []
    for key, (utc, wall, fold) in zip(base.TRIP, rows):
        instant = day+'T'+utc+':00Z'
        offset = before if utc < '01:00' else after
        assets[key].update(captured_at=instant, offset_minutes=offset)
        events.append(dict(id=key, capture_id='s-capture-'+key, utc=instant,
                           offset=offset, wall=day+'T'+wall+':00', fold=fold))
    f['truth']['episodes'][0].update(start=day, end=day)
    raw = base.canonical(f)
    side = dict(schema='a148-g10-dst-witness/1', data_class='synthetic', variant=variant,
                clock_source='synthetic-transition-table/1', fixture_sha256=sha256(raw).hexdigest(),
                transition=day+'T01:00:00Z', offsets=[before, after], events=events)
    return raw, side


def verify(raw, side):
    """Reject incorrect fixture or witness; no App result used or produced."""
    f = ref.load(raw)
    if type(side) is not dict or set(side) != {'schema','data_class','variant','clock_source','fixture_sha256','transition','offsets','events'}:
        raise ValueError('invalid witness')
    if side['variant'] not in WORLDS:
        raise ValueError('unknown variant')
    expected_raw, expected = build(f['provenance']['app_commit'], side['variant'])
    if raw != expected_raw or side != expected:
        raise ValueError('deviation from fixed synthetic plan')
    by_id = {a['id']: a for a in f['assets']}
    seen, seen_capture = set(), set()
    prev = None
    for e in side['events']:
        a = by_id[e['id']]
        utc = datetime.fromisoformat(e['utc'].replace('Z', '+00:00'))
        wall = (utc + timedelta(minutes=e['offset'])).replace(tzinfo=None).isoformat()
        if (e['id'] in seen or e['capture_id'] in seen_capture or
                (prev is not None and utc <= prev) or wall != e['wall'] or
                a['captured_at'] != e['utc'] or a['offset_minutes'] != e['offset']):
            raise ValueError('inconsistent clock event')
        seen.add(e['id']); seen_capture.add(e['capture_id']); prev = utc
    if seen != set(base.TRIP):
        raise ValueError('incomplete capture partition')
    return len(seen)
