import json
import sys
import unittest
from shrink import encode, project, reduce_fixture, command_predicate


def fixture():
    assets = [dict(id=f's-a{i}', kind='photo', subtypes=[],
                   captured_at=f'2025-01-{i // 12 + 1:02d}T12:00:00Z', offset_minutes=0,
                   location=None, ignored=False, excluded=False) for i in range(120)]
    ids = [a['id'] for a in assets]
    return dict(schema='a137-library/1', data_class='synthetic', calendar='gregorian',
                provenance=dict(seed='1', app_commit='a'*40, generator_blob='b'*40,
                                fixture_blob='c'*40, profile='handwritten'),
                settings=dict(scope_year=None, trips=True, cities=True, months=False,
                              home_album=False, main_areas=['trips']), assets=assets,
                albums=[dict(id='s-album', owner='user', members=ids)],
                truth=dict(home_assets=ids[:12], confirmed_home_assets=ids[:3],
                           home_cities=[], home_country=None,
                           episodes=[dict(id=f's-e{j}', start=f'2025-01-{j+1:02d}',
                                          end=f'2025-01-{j+1:02d}',
                                          destination=dict(lat=1, lon=1, city='s-city', country='s-country'),
                                          members=ids[j*12:(j+1)*12], purpose='vacation', answer='none')
                                     for j in range(1, 10)]))


def validate(raw):
    # Full pinned reference.load is mandatory in CLI. This double checks reducer integrity.
    d = json.loads(raw)
    ids = {a['id'] for a in d['assets']}
    t = d['truth']
    assert set(t['confirmed_home_assets']) <= set(t['home_assets']) <= ids
    for a in d['albums']:
        assert set(a['members']) <= ids
    seen = set(t['home_assets'])
    for e in t['episodes']:
        members = set(e['members'])
        assert members and members <= ids and not members & seen
        seen |= members
    return d


TARGET = {'s-a1', 's-a15', 's-a44', 's-a79', 's-a119'}


def finding(raw):
    return TARGET <= {a['id'] for a in validate(raw)['assets']}


class ShrinkTests(unittest.TestCase):
    def test_external_shrinks(self):
        cmd = [sys.executable, '-S', '-c',
               'import json,sys; d=json.load(open(sys.argv[1])); '
               'sys.exit(0 if '+repr(TARGET)+' <= {a["id"] for a in d["assets"]} else 1)']
        raw = encode(fixture())
        final, report = reduce_fixture(raw, validate, command_predicate(cmd, 5))
        self.assertEqual(report['status'], 'LOCAL_MINIMUM')
        self.assertEqual(report['before'], 120)
        self.assertEqual(report['after'], 5)
        self.assertEqual({a['id'] for a in validate(final)['assets']}, TARGET)
        self.assertEqual(final, reduce_fixture(raw, validate, finding)[0])
        print('external reduction:', report)

    def test_projection(self):
        d = fixture()
        out = project(d, {a['id'] for a in d['assets'][:24]})
        validate(encode(out))
        self.assertEqual(len(d['assets']), 120)
        self.assertEqual(len(out['truth']['episodes']), 8)
        self.assertEqual(out['truth']['confirmed_home_assets'], [])

    def test_budget(self):
        final, report = reduce_fixture(encode(fixture()), validate, finding, 4)
        self.assertTrue(finding(final))
        self.assertEqual(report['status'], 'BUDGET_LIMIT')
        self.assertEqual(report['calls'], 4)

    def test_unstable(self):
        results = iter([True, False])
        with self.assertRaisesRegex(RuntimeError, 'unstable'):
            reduce_fixture(encode(fixture()), validate, lambda _: next(results))

    def test_absent(self):
        with self.assertRaisesRegex(ValueError, 'not reproduced'):
            reduce_fixture(encode(fixture()), validate, lambda _: False)

    def test_checker_failure(self):
        with self.assertRaisesRegex(RuntimeError, 'inconclusive'):
            command_predicate([sys.executable, '-c', 'raise SystemExit(2)'], 5)(b'{}')


if __name__ == '__main__':
    unittest.main()
