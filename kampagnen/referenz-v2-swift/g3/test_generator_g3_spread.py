import copy
import json
from hashlib import sha256
import unittest
import generator_g3_spread as g
import rm5_eligibility_witness as base
import reference as ref
from generator_r4_checks import verify_travel

APP = 'a' * 40
CTX = dict(context_verified=True, complete=True)


def world(v):
    return g.build(APP, v)


def repin(f, side):
    raw = base.canonical(f)
    side['fixture_sha256'] = sha256(raw).hexdigest()
    return raw, side


def mutable(v):
    raw, side = world(v)
    return json.loads(raw), copy.deepcopy(side)


class Worlds(unittest.TestCase):
    def test_all_worlds_load_verify_and_rebuild(self):
        for v in g.VARIANTS:
            with self.subTest(v=v):
                raw, side = world(v)
                f = ref.load(raw)
                self.assertEqual((f['data_class'], side['data_class']), ('synthetic', 'synthetic'))
                summary = g.verify(raw, side)
                self.assertLessEqual(summary['assets'], 400)
                self.assertEqual((raw, side), world(v))
                self.assertEqual(side['fixture_sha256'], sha256(raw).hexdigest())

    def test_every_photo_assigned_once_and_members_disjoint(self):
        for v in g.VARIANTS:
            with self.subTest(v=v):
                raw, side = world(v)
                f = json.loads(raw)
                ids = [a['id'] for a in f['assets']]
                self.assertEqual(sorted(e['id'] for e in side['events']), sorted(ids))
                self.assertEqual(sorted(k for s in side['stays'] for k in s['members']), sorted(ids))
                truth = [k for e in f['truth']['episodes'] for k in e['members']] + f['truth']['home_assets']
                self.assertEqual(len(truth), len(set(truth)))
                self.assertEqual(f['truth']['home_assets'], f['truth']['confirmed_home_assets'])

    def test_travel_possible_per_actor(self):
        for v in g.VARIANTS:
            with self.subTest(v=v):
                raw, side = world(v)
                r = verify_travel(raw, {e['id']: dict(actor=e['actor'], place='s-p-' + e['place'])
                                        for e in side['events']})
                self.assertEqual(r['status'], 'PASS')
                self.assertGreater(r['checks'], 0)

    def test_distances_and_bands(self):
        P = g.PLACES
        for name, km, b in (('work22', 22, 'near'), ('work55', 55, 'region'), ('edge29', 29, 'edge-30km'),
                            ('edge31', 31, 'edge-30km'), ('day80', 80, 'region'), ('day148', 148, 'region'),
                            ('airport1', 24, 'near'), ('far1', 700, 'far'), ('far2', 1500, 'far')):
            with self.subTest(place=name):
                self.assertAlmostEqual(ref.km(P['home'], P[name]), km, delta=0.01)
                self.assertEqual(P[name]['band'], b)
        self.assertLess(P['edge29']['km_from_home'], 30)
        self.assertGreater(P['edge31']['km_from_home'], 30)
        self.assertLessEqual(P['day148']['km_from_home'], 150)
        for a, b, km in (('lake-a', 'lake-b', 14), ('stop-a', 'stop-b', 160), ('stop-b', 'stop-c', 180),
                         ('resort', 'excursion', 110), ('far1', 'airport2', 18)):
            self.assertAlmostEqual(ref.km(P[a], P[b]), km, delta=0.01)
        self.assertNotEqual(P['lake-a']['country'], P['lake-b']['country'])
        self.assertNotEqual(P['stop-b']['country'], P['stop-c']['country'])
        self.assertEqual(len({p['city'] for p in P.values()}), len(P))

    def test_photo_free_days_and_long_trips(self):
        for n in (1, 2, 3, 4):
            _, side = world('gap-%d' % n)
            trip = [s for s in side['stays'] if s['kind'] == 'trip']
            self.assertEqual([s['photo_free_days'] for s in trip], [n])
        for v, n in (('long-14d', 14), ('long-21d', 21)):
            _, side = world(v)
            trip = [s for s in side['stays'] if s['kind'] == 'trip'][0]
            span = (g.date.fromisoformat(trip['end']) - g.date.fromisoformat(trip['start'])).days + 1
            self.assertEqual((span, trip['photo_free_days']), (n, 0))
        _, side = world('shared-home-full-day')
        trip = [s for s in side['stays'] if s['kind'] == 'trip'][0]
        self.assertEqual(trip['photo_free_days'], 1)  # the owner's day without photos

    def test_country_per_photo(self):
        def count(v, g_='main'):
            _, side = world(v)
            ev = {e['id']: e for e in side['events']}
            c = {}
            for k in side['groups'][g_]:
                c[ev[k]['country']] = c.get(ev[k]['country'], 0) + 1
            return c, side['expected']['country_folders'][0]
        c, folder = count('roundtrip-two-countries')
        self.assertEqual(c, {'s-land2': 48, 's-land3': 32})
        self.assertEqual((folder['status'], folder['candidate_most_photos']), ('unknown', 's-land2'))
        c, folder = count('border-majority')
        self.assertEqual(c, {'s-land2': 33, 's-land3': 8})
        c, folder = count('border-tie')
        self.assertEqual((c, folder['candidate_most_photos']), ({'s-land2': 18, 's-land3': 18}, None))
        c, folder = count('daytrip-from-vacation')
        self.assertEqual((c, folder['status'], folder['value']), ({'s-land2': 67}, 'decided', 's-land2'))

    def test_v1_projection_never_claims_more_than_g3(self):
        for v in g.VARIANTS:
            with self.subTest(v=v):
                raw, side = world(v)
                x, G = side['expected'], side['groups']
                allowed = [set(G[r['group']]) for r in x['required']]
                allowed += [set().union(*(G[k] for k in u['groups'])) for u in x['exact_union'] if u['one_trip']]
                forbidden = set().union(*(set(G[k]) for k in x['forbidden']['groups']))
                cities = set(x['no_city_album']['cities']) | {'s-c-home'}
                for c in ref.reference(raw)['constraints']:
                    if c['kind'] == 'trip_contains':
                        self.assertIn(set(c['members']), allowed)
                    elif c['kind'] == 'trip_forbidden':
                        self.assertLessEqual(set(c['members']), forbidden)
                    elif c['kind'] == 'city_forbidden':
                        self.assertIn(c['key'], cities)
                    else:
                        self.assertEqual(c['kind'], 'month_forbidden')

    def test_rules_and_questions_are_cited(self):
        for v in g.VARIANTS:
            _, side = world(v)
            self.assertTrue(side['rules'])
            for r in side['expected']['required']:
                self.assertTrue(set(r['rule']) <= set(side['rules']))
            for u in side['expected']['unknown']:
                self.assertTrue(u['question'] is None or u['question'] in side['questions'])


class Compare(unittest.TestCase):
    def cmp(self, v, trips, **kw):
        raw, side = world(v)
        ctx = dict(CTX)
        ctx.update(kw)
        return g.compare(raw, side, trips, **ctx)

    def G(self, v):
        return world(v)[1]['groups']

    def test_ideal_observation_passes_everywhere(self):
        for v in g.VARIANTS:
            with self.subTest(v=v):
                _, side = world(v)
                self.assertEqual(self.cmp(v, g.ideal_observation(side))['status'], 'PASS')

    def test_unmeasured_without_context(self):
        self.assertEqual(self.cmp('gap-1', [], complete=False)['status'], 'UNMEASURED')
        self.assertEqual(self.cmp('gap-1', [], context_verified=False)['status'], 'UNMEASURED')
        self.assertEqual(self.cmp('gap-1', None)['status'], 'UNMEASURED')

    def test_outing_at_the_30km_edge_both_readings(self):
        for v in ('outing-29km', 'outing-31km'):
            G = self.G(v)
            self.assertEqual(self.cmp(v, [])['status'], 'PASS')
            self.assertEqual(self.cmp(v, [G['outing']])['status'], 'PASS')
            self.assertIn('HOME_RADIUS_UNDECIDED', self.cmp(v, [])['unknown'])
            self.assertEqual(self.cmp(v, [G['outing'][:6]])['findings'], ['G3_PARTIAL_OR_MIXED:outing'])
            self.assertIn('G3_FORBIDDEN_IN_TRIP', self.cmp(v, [G['outing'] + G['home'][:1]])['findings'])

    def test_day_trips_never_merged(self):
        G = self.G('daytrips-80-148km')
        self.assertEqual(self.cmp('daytrips-80-148km', [G['daytrip80'], G['daytrip148']])['status'], 'PASS')
        r = self.cmp('daytrips-80-148km', [G['daytrip80'] + G['daytrip148']])
        self.assertIn('G3_MERGED:daytrip80+daytrip148', r['findings'])

    def test_work_never_a_trip(self):
        for v in ('work-22km', 'work-55km'):
            G = self.G(v)
            self.assertEqual(self.cmp(v, [])['status'], 'PASS')
            self.assertEqual(self.cmp(v, [G['work'][:10]])['findings'], ['G3_FORBIDDEN_IN_TRIP'])

    def test_required_trip_missing_split_or_padded(self):
        for v in ('roundtrip-two-countries', 'daytrip-from-vacation', 'long-21d', 'border-majority'):
            with self.subTest(v=v):
                main = self.G(v)['main']
                self.assertIn('G3_REQUIRED_SPLIT_OR_MISSING:main', self.cmp(v, [main[1:]])['findings'])
                self.assertIn('G3_REQUIRED_SPLIT_OR_MISSING:main', self.cmp(v, [main[:20], main[20:]])['findings'])
                self.assertIn('G3_FORBIDDEN_IN_TRIP', self.cmp(v, [main + self.G(v)['home'][:1]])['findings'])

    def test_gaps(self):
        for n in (1, 2, 3):
            G = self.G('gap-%d' % n)
            r = self.cmp('gap-%d' % n, [G['part-a'], G['part-b']])
            self.assertEqual(r['findings'], ['G3_TRIP_SPLIT:part-a+part-b'])
        G = self.G('gap-4')
        self.assertEqual(self.cmp('gap-4', [G['part-a'], G['part-b']])['status'], 'PASS')
        self.assertEqual(self.cmp('gap-4', [G['part-a'] + G['part-b']])['status'], 'PASS')
        self.assertIn('GAP_OVER_THREE_DAYS_UNDECIDED', self.cmp('gap-4', [])['unknown'])
        self.assertEqual(self.cmp('gap-4', [G['part-a']])['findings'], ['G3_REQUIRED_SPLIT_OR_MISSING:part-b'])

    def test_airport_photos_only_with_their_trip(self):
        G = self.G('airport-legs')
        self.assertEqual(self.cmp('airport-legs', [G['main'] + G['airport-home']])['status'], 'PASS')
        r = self.cmp('airport-legs', [G['main'], G['airport-home']])
        self.assertEqual(r['findings'], ['G3_OPTIONAL_ELSEWHERE:airport-home'])

    def test_shared_home_photos(self):
        G = self.G('shared-home-same-day')
        self.assertEqual(self.cmp('shared-home-same-day', [G['main'] + G['shared']])['status'], 'PASS')
        self.assertIn('G3_REQUIRED_SPLIT_OR_MISSING:main',
                      self.cmp('shared-home-same-day', [G['main'][:30], G['main'][30:]])['findings'])
        G = self.G('shared-home-full-day')
        self.assertEqual(self.cmp('shared-home-full-day', [G['part-a'], G['part-b'] + G['shared']])['status'], 'PASS')
        r = self.cmp('shared-home-full-day', [G['part-a'] + G['part-b']])
        self.assertIn('G3_MERGED:part-a+part-b', r['findings'])
        self.assertIn('G3_OPTIONAL_ELSEWHERE:shared', self.cmp('shared-home-full-day',
                                                               [G['part-a'], G['part-b'], G['shared']])['findings'])

    def test_country_folders_and_city_albums(self):
        G = self.G('long-14d')
        ok = self.cmp('long-14d', [G['main']], country_folders=[dict(country='s-land4', members=G['main'])])
        self.assertEqual(ok['status'], 'PASS')
        bad = self.cmp('long-14d', [G['main']], country_folders=[dict(country='s-land1', members=G['main'])])
        self.assertEqual(bad['findings'], ['G3_COUNTRY_FOLDER:main'])
        G = self.G('airport-legs')
        trip = G['main'] + G['airport-home']
        r = self.cmp('airport-legs', [trip], country_folders=[dict(country='s-land1', members=trip)])
        self.assertEqual(r['status'], 'PASS')
        self.assertIn('MIXED_COUNTRY_TRIP_FOLDER_UNDECIDED', r['unknown'])
        G = self.G('roundtrip-two-countries')
        r = self.cmp('roundtrip-two-countries', [G['main']], country_folders=[dict(country='s-land3', members=G['main'])])
        self.assertEqual(r['status'], 'PASS')  # undecided: never a finding
        self.assertEqual(self.cmp('roundtrip-two-countries', [G['main']], city_groups=[G['main'][:10]])['findings'],
                         ['G3_SINGLE_VISIT_CITY_ALBUM'])


class WrongTruth(unittest.TestCase):
    """A wrong truth must fail check_world itself, not only the strict rebuild."""

    def assertRejected(self, raw, side):
        with self.assertRaises(ValueError):
            g.check_world(raw, side)

    def test_each_world_rejects_reassigned_photo(self):
        for v in g.VARIANTS:
            with self.subTest(v=v):
                f, side = mutable(v)
                away = [e for e in side['events'] if e['stay'] != 's-home']
                away[0]['stay'] = 's-home'
                self.assertRejected(*repin(f, side))

    def test_each_world_rejects_moved_place(self):
        for v in g.VARIANTS:
            with self.subTest(v=v):
                f, side = mutable(v)
                name = sorted(p for p in side['places'] if p != 'home')[0]
                side['places'][name]['lat'] = round(side['places'][name]['lat'] + 0.05, 6)
                self.assertRejected(*repin(f, side))

    def test_each_world_rejects_wrong_home_truth(self):
        for v in g.VARIANTS:
            with self.subTest(v=v):
                f, side = mutable(v)
                k = f['truth']['home_assets'].pop()
                f['truth']['confirmed_home_assets'].remove(k)
                self.assertRejected(*repin(f, side))

    def test_each_world_rejects_missing_or_duplicate_event(self):
        for v in g.VARIANTS:
            for m in ('missing', 'duplicate'):
                with self.subTest(v=v, m=m):
                    f, side = mutable(v)
                    if m == 'missing':
                        side['events'].pop()
                    else:
                        side['events'][1] = dict(side['events'][0])
                    self.assertRejected(*repin(f, side))

    def test_wrong_band_label(self):
        f, side = mutable('outing-29km')
        side['places']['edge29']['band'] = 'near'
        self.assertRejected(*repin(f, side))

    def test_gap4_claimed_as_one_trip(self):
        f, side = mutable('gap-4')
        side['expected']['exact_union'][0]['one_trip'] = True
        self.assertRejected(*repin(f, side))
        f, side = mutable('gap-3')
        side['expected']['exact_union'][0]['one_trip'] = None
        self.assertRejected(*repin(f, side))

    def test_full_home_day_claimed_as_one_trip(self):
        f, side = mutable('shared-home-full-day')
        x = side['expected']
        x['separate'] = []
        x['exact_union'] = [dict(groups=['part-a', 'part-b'], one_trip=True, rule=['E30-69-2'])]
        self.assertRejected(*repin(f, side))

    def test_separation_claim_without_night_at_home(self):
        f, side = mutable('gap-2')
        side['expected']['separate'] = [dict(groups=['part-a', 'part-b'], rule=['D67'])]
        self.assertRejected(*repin(f, side))

    def test_country_claims(self):
        f, side = mutable('roundtrip-two-countries')
        side['expected']['country_folders'][0].update(status='decided', value='s-land2', unknown=None)
        self.assertRejected(*repin(f, side))
        f, side = mutable('border-tie')
        side['expected']['country_folders'][0]['candidate_most_photos'] = 's-land2'
        self.assertRejected(*repin(f, side))

    def test_outing_claimed_as_no_trip(self):
        f, side = mutable('outing-31km')
        side['expected']['forbidden']['groups'] = ['home', 'outing']
        side['expected']['all_or_none'] = []
        self.assertRejected(*repin(f, side))

    def test_city_album_claim_for_repeated_city(self):
        f, side = mutable('work-55km')
        side['expected']['no_city_album']['cities'] = ['s-c-work55']
        self.assertRejected(*repin(f, side))

    def test_shared_photo_relabelled_as_owner_home(self):
        f, side = mutable('shared-home-same-day')
        k = side['groups']['shared'][0]
        f['truth']['home_assets'].append(k)
        f['truth']['confirmed_home_assets'].append(k)
        self.assertRejected(*repin(f, side))

    def test_impossible_travel(self):
        f, side = mutable('long-14d')
        first = min((e for e in side['events'] if e['stay'] == 's-trip'), key=lambda e: e['utc'])
        eve = max((e for e in side['events'] if e['stay'] == 's-home' and e['utc'] < first['utc']),
                  key=lambda e: e['utc'])
        when = ref.timestamp(eve['utc']) + g.timedelta(hours=1)
        utc = when.strftime('%Y-%m-%dT%H:%M:%SZ')
        local = when + g.timedelta(minutes=side['places'][first['place']]['offset_minutes'])
        first.update(utc=utc, local_day=local.date().isoformat(), local_time=local.strftime('%H:%M'))
        next(a for a in f['assets'] if a['id'] == first['id'])['captured_at'] = utc
        self.assertRejected(*repin(f, side))

    def test_vacation_member_moved_out_of_v1_episode(self):
        f, side = mutable('long-21d')
        f['truth']['episodes'][0]['members'].pop()
        self.assertRejected(*repin(f, side))

    def test_rebuild_rejects_relabelled_expectation(self):
        raw, side = world('airport-legs')
        side = copy.deepcopy(side)
        side['expected']['optional'][0]['question'] = 'Q1-RADIUS'
        with self.assertRaises(ValueError):
            g.verify(raw, side)


if __name__ == '__main__':
    unittest.main()
