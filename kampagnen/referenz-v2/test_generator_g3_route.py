"""G3 synthetic round trip. No native observation, no product gate."""
from datetime import datetime, timezone
import unittest

import generator_r4_checks as travel
import proposal_facts as facts
import properties_r2 as rules
from rm5_eligibility_witness import build as library
from test_properties_r2 import APP, EXACT, obs
from test_proposal_facts import codes, run

# Two visits to A, with B between them. The largest single stop is B.
COUNTS = {'outer': (6, 10, 6), 'inner': (6, 13, 6), 'tie': (6, 12, 6)}
COUNTRY = 'F12_TRIP_COUNTRY_FOLDER'


def build(app_commit, case):
    d, _ = library(app_commit, 'trips')
    d['assets'] = []
    d['settings']['scope_year'] = None
    truth = d['truth']
    truth.update(episodes=[], home_assets=[], confirmed_home_assets=[])
    assignment = {}

    def add(place, day, hour):
        key = 's-route-%02d' % len(d['assets'])
        where = dict(lat=(48, 41, 43)[place], lon=(11, 12, 25)[place],
                     city=('s-home', 's-a', 's-b')[place], country='s-land%d' % (place+1))
        assignment[key] = dict(actor='s-owner', place=where['city'])
        d['assets'].append(dict(id=key, kind='photo', subtypes=[], ignored=False,
            excluded=False, location=where, offset_minutes=0,
            captured_at=f'2024-06-{day:02d}T{hour:02d}:00:00Z'))
        if not place:
            truth['home_assets'].append(key)
            truth['confirmed_home_assets'].append(key)
        return key

    add(0, 1, 8)
    for i, (place, day, n) in enumerate(zip((1, 2, 1), (4, 9, 13), COUNTS[case])):
        width = (n+1)//2
        members = [add(place, day+j//width, 8+j%width) for j in range(n)]
        truth['episodes'].append(dict(id='s-leg%d' % i, members=members,
            start=f'2024-06-{day:02d}', end=f'2024-06-{day+1:02d}',
            destination=d['assets'][-1]['location'], purpose='vacation', answer='none'))
    add(0, 18, 8)
    raw = rules.canonical(d)
    if travel.verify_travel(raw, assignment)['status'] != 'PASS':
        raise ValueError('infeasible route')
    return raw, assignment


def folder_check(raw, country):
    d = rules.ref.load(raw)
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    assets = [dict(id=a['id'], country=a['location']['country'], gps=True,
                   screenshot=False, utc_us=int((rules.ref.timestamp(a['captured_at'])-epoch).total_seconds())*1000000)
              for a in d['assets']]
    plan = dict(schema='a148-proposal-facts-plan/1', data_class='synthetic',
                app_commit=d['provenance']['app_commit'], fixture_sha256=facts.digest(raw),
                trip_root='Trips', assets=assets, city_truth={})
    members = [a['id'] for a in assets[1:-1]]
    times = [a['utc_us'] for a in assets[1:-1]]
    row = dict(id='s-trip', kind='trip', title='Route', folder=['Trips', country],
               members=members, optional=[], city_key=None, date_range=[min(times), max(times)],
               cover=members[0], primary_count=len(members), inferred_count=0)
    return run(plan, dict(schema='a148-proposal-facts-observation/1', data_class='synthetic',
               app_commit=plan['app_commit'], fixture_sha256=plan['fixture_sha256'],
               plan_sha256=facts.digest(facts.canonical(plan)), proposals=[row]))


class RoundTrip(unittest.TestCase):
    def test_preflight(self):
        for case in COUNTS:
            raw, assignment = build(APP, case)
            self.assertEqual((raw, assignment), build(APP, case))
            self.assertEqual(travel.verify_travel(raw, assignment)['checks'], 4)

    def test_one_proposal(self):
        for case in COUNTS:
            raw, _ = build(APP, case)
            groups = obs(raw)['trip_proposals']
            merged = [sum(groups, [])]
            for observed, expected in [(merged, 'PASS'), (groups, 'FINDING'),
                                       ([merged[0][1:]], 'FINDING'), (None, 'UNMEASURED')]:
                report = rules.rm7(raw, obs(raw, trip_proposals=observed), app=APP, context=EXACT)
                self.assertEqual(report['status'], expected, report)

    def test_majority_changes(self):
        for case, right, wrong in [('outer', 's-land2', 's-land3'), ('inner', 's-land3', 's-land2')]:
            raw, _ = build(APP, case)
            ok = folder_check(raw, right)
            self.assertEqual(ok['findings'], [])
            self.assertEqual(codes(ok, 'unknown'), {'F12_NO_CITY_WITNESS'})
            self.assertEqual(codes(folder_check(raw, wrong)), {COUNTRY})

    def test_tie_uses_first_country(self):
        raw, _ = build(APP, 'tie')
        ok = folder_check(raw, 's-land2')
        self.assertNotIn(COUNTRY, codes(ok, 'unknown'))
        self.assertEqual(ok['findings'], [])
        self.assertEqual(codes(folder_check(raw, 's-land3')), {COUNTRY})
