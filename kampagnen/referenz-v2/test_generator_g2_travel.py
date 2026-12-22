"""G2 controlled travel witnesses using the existing r4 preflight.

The fixture's physical itinerary is independent of geocoder labels. Negative
worlds are generator checks, not App failures. No new product threshold.
"""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from math import ceil
import unittest
import generator_r4_checks as preflight
from contract_policy import minimum_hours
import rm5_eligibility_witness as base

PLACES = {
    's-a': dict(lat=41.0, lon=12.0, city='s-city-a', country='s-land2'),
    's-b': dict(lat=43.0, lon=25.0, city='s-city-b', country='s-land3'),
    's-home': dict(lat=48.0, lon=11.0, city='s-home', country='s-land1'),
}
START = datetime(2024, 6, 4, 8, tzinfo=timezone.utc)


def build(app_commit, gap, home='none'):
    if type(gap) is not int or gap not in range(5):
        raise ValueError('unsupported gap')
    if home not in ('none', 'possible', 'impossible', 'shared'):
        raise ValueError('unsupported home context')
    if home == 'possible' and gap < 1:
        raise ValueError('strict intervening home day required')
    f, _ = base.build(app_commit, 'trips')
    f['assets'] = []
    f['truth'].update(home_assets=[], confirmed_home_assets=[], episodes=[])
    assignment = {}

    def capture(when, place, actor='s-owner'):
        key = 's-g2-%03d' % len(f['assets'])
        f['assets'].append(dict(id=key, kind='photo', subtypes=[],
            captured_at=when.isoformat().replace('+00:00', 'Z'), offset_minutes=0,
            location=dict(PLACES[place]), ignored=False, excluded=False))
        assignment[key] = dict(actor=actor, place=place)
        return key

    for i, (place, start) in enumerate((('s-a', START),
                                       ('s-b', START+timedelta(days=2+gap)))):
        members = [capture(start+timedelta(days=j//6, hours=j%6), place)
                   for j in range(12)]
        f['truth']['episodes'].append(dict(id='s-e%d' % i,
            start=start.date().isoformat(), end=(start+timedelta(days=1)).date().isoformat(),
            destination=dict(PLACES[place]), members=members, purpose='vacation', answer='none'))
    if home != 'none':
        when = START+timedelta(days=2, hours=4) if home == 'possible' else START
        key = capture(when, 's-home', 's-shared' if home == 'shared' else 's-owner')
        if home == 'possible':
            f['truth']['home_assets'].append(key)
            f['truth']['confirmed_home_assets'].append(key)
    raw = base.canonical(f)
    # Only the clear E30-69 condition receives a grouping expectation.
    grouping = 'one-trip' if gap <= 3 and home in ('none', 'shared') else 'UNMEASURED'
    side = dict(schema='a148-g2/1', fixture_sha256=sha256(raw).hexdigest(),
                gap_days=gap, home_context=home, assignment=assignment,
                expected_grouping=grouping)
    return raw, side


def verify(raw, side):
    import json
    f = json.loads(raw)
    if (raw, side) != build(f['provenance']['app_commit'], side['gap_days'], side['home_context']):
        raise ValueError('deviation from declared itinerary')
    result = preflight.verify_travel(raw, side['assignment'])
    return result


class TravelWitnesses(unittest.TestCase):
    def test_zero_through_four_blank_days(self):
        for gap in range(5):
            with self.subTest(gap=gap):
                raw, side = build('a'*40, gap)
                self.assertEqual(verify(raw, side)['status'], 'PASS')
                self.assertEqual(side['expected_grouping'], 'one-trip' if gap < 4 else 'UNMEASURED')

    def test_home_and_shared(self):
        for home, expected in (('possible', 'PASS'), ('impossible', 'INVALID_GENERATOR'), ('shared', 'PASS')):
            raw, side = build('a'*40, 2, home)
            self.assertEqual(verify(raw, side)['status'], expected)
            self.assertEqual(side['expected_grouping'], 'one-trip' if home == 'shared' else 'UNMEASURED')

    def test_exact_reserve_bracket(self):
        import json
        raw, side = build('a'*40, 0)
        f = json.loads(raw)
        a, b = f['assets'][11:13]
        start = datetime.fromisoformat(a['captured_at'].replace('Z', '+00:00'))
        seconds = ceil(minimum_hours(a['location'], b['location'])*3600 + preflight.MARGIN_SECONDS)
        for delta, expected in ((seconds-1, 'INVALID_GENERATOR'), (seconds, 'PASS')):
            b['captured_at'] = (start+timedelta(seconds=delta)).isoformat().replace('+00:00', 'Z')
            self.assertEqual(preflight.verify_travel(base.canonical(f), side['assignment'])['status'], expected)

    def test_missing_metadata_and_assignment(self):
        import json
        raw, side = build('a'*40, 0)
        f = json.loads(raw)
        f['assets'][0]['location'] = None
        self.assertEqual(preflight.verify_travel(base.canonical(f), side['assignment'])['status'], 'UNMEASURED')
        side['assignment'].pop(f['assets'][0]['id'])
        with self.assertRaises(ValueError):
            preflight.verify_travel(base.canonical(f), side['assignment'])

    def test_alias_or_actor_relabel_rejected(self):
        raw, side = build('a'*40, 2, 'impossible')
        side['assignment'][next(reversed(side['assignment']))]['actor'] = 's-shared'
        with self.assertRaises(ValueError):
            verify(raw, side)
        raw, side = build('a'*40, 0)
        side['assignment']['s-g2-012']['place'] = 's-a'
        with self.assertRaises(ValueError):
            verify(raw, side)


if __name__ == '__main__':
    unittest.main()
