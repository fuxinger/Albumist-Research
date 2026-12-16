"""E30-72 regression witnesses for the existing independent H5 oracle.

The literal expectations come from E30-52/53/58/59/72, not Swift output.
Only clean, named, >=4-day holiday episodes are used for the new cases.
The ordinary R1 four-visit threshold and R2 minimum-shot policy are separate.
"""
import json
import unittest
import h5_z223_z228 as h5

# name, start days, duration, home capture period, answer, trip count,
# distinct trip photo count, question required, observed separators.
CASES = (
    ('two-starts-17-days', (10, 27), 9, 4, 'none', 2, 144, False, 1),
    ('two-nine-day-18-home-days', (10, 37), 9, 4, 'none', 2, 144, False, 1),
    ('four-six-day-6-home-days', (10, 22, 34, 46), 6, 4, 'none', 4, 192, True, 3),
    ('four-six-day-8-home-days', (10, 24, 38, 52), 6, 4, 'none', 4, 192, True, 3),
    ('four-six-day-10-home-days', (10, 26, 42, 58), 6, 4, 'none', 4, 192, True, 3),
    ('four-close-confirmed-home', (10, 22, 34, 46), 6, 4, 'home', 0, 0, False, 3),
)


def cases():
    for i, row in enumerate(CASES):
        name, starts, duration, period, answer, *_ = row
        yield name, h5.make_case(starts, duration, period, response=answer, seed=7200+i)


def raw(fixture):
    return json.dumps(fixture, sort_keys=True, separators=(',', ':')).encode()


class H5E3072(unittest.TestCase):
    def test_close_holiday_expectations(self):
        for row, (name, fixture) in zip(CASES, cases()):
            with self.subTest(case=name):
                _, _, _, _, answer, count, photos, question, separators = row
                e = h5.expectation(fixture)
                self.assertEqual(len(e['trips']), count)
                self.assertEqual(len({k for m in e['trips'] for k in m}), photos)
                self.assertEqual(e['separators'], separators)
                self.assertEqual(e['question'] == 'REQUIRED_BY_E30_53', question)
                self.assertIsNone(e['city'])
                planned = {frozenset(x['members']) for x in fixture['truth']['episodes']}
                actual = {frozenset(m) for m in e['trips']}
                self.assertEqual(actual, planned if answer == 'none' else set())
                self.assertEqual({frozenset(m) for m in e['forbidden']},
                                 planned if answer == 'home' else set())

    def test_projection_preserves_every_episode_requirement(self):
        for row, (name, fixture) in zip(CASES, cases()):
            with self.subTest(case=name):
                r = h5.result(fixture, raw(fixture))
                _, _, _, _, answer, count, _, question, _ = row
                cs = r['constraints']
                required = {frozenset(c['members']) for c in cs if c['kind'] == 'trip_contains'}
                forbidden = {frozenset(c['members']) for c in cs if c['kind'] == 'trip_forbidden'}
                planned = {frozenset(e['members']) for e in fixture['truth']['episodes']}
                self.assertEqual(len(required), count)
                self.assertEqual(required, planned if answer == 'none' else set())
                self.assertEqual(forbidden, planned if answer == 'home' else set())
                self.assertEqual(sum(c['kind'] == 'question_required' for c in cs), int(question))
                # The H5 contract still does not assert an exact global trip count.
                self.assertIsNone(r['counts']['trip_count'])

    def test_existing_grid_and_controls(self):
        old = list(h5.grid())
        self.assertEqual(len(old), 22)
        for name, f in old:
            with self.subTest(case=name):
                e = h5.expectation(f)
                if name.startswith('h5-grid-'):
                    n = int(name.split('-')[-1])
                    self.assertEqual((len(e['trips']), sum(map(len, e['trips'])), e['question']),
                                     (n, 64*n, 'REQUIRED_BY_E30_53'))
                else:
                    expected = {'h5-two-short': (2, 32, 0, False),
                                'h5-three-short': (0, 0, 48, False),
                                'h5-home-response': (0, 0, 0, False),
                                'h5-four-close': (4, 128, 0, True)}[name]
                    self.assertEqual((len(e['trips']), sum(map(len, e['trips'])),
                                      len(e['city_members']), e['question'] == 'REQUIRED_BY_E30_53'), expected)

    def test_missing_home_evidence_is_not_permission_to_hide(self):
        _, f = next(cases())
        home = set(f['truth']['home_assets'])
        f['assets'] = [a for a in f['assets'] if a['id'] not in home]
        f['truth']['home_assets'] = []
        e = h5.expectation(f)
        self.assertEqual(e['separators'], 0)
        self.assertEqual(sum(map(len, e['trips'])), 144)
        r = h5.result(f, raw(f))
        self.assertIn('R3_TRIP_SEPARATION_NOT_OBSERVED', r['unknowns'])
        self.assertIsNone(r['counts']['trip_count'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
