"""A148 K3: extra oracle witnesses, not native Swift mutation executions."""
import copy
import unittest
from datetime import timedelta

from shrink import encode, reduce_fixture
from test_shrink import fixture as shrink_fixture, finding


class Witnesses(unittest.TestCase):
    def test_pinned_shrink_validator(self):
        import reference as ref
        raw = encode(shrink_fixture())
        final, report = reduce_fixture(raw, ref.load, finding)
        self.assertEqual(report['after'], 5)
        self.assertTrue(finding(final))
        self.assertEqual(len(ref.load(final)['assets']), 5)

    def test_r2_exact_four_upper_bound(self):
        import reference as ref
        import verify_r3
        from contract_v2 import compare_a141
        from test_a148 import PIN
        d, truth = verify_r3.g.generate(0, verify_r3.SPEC)
        raw = verify_r3.g.canonical(d)
        bursts = verify_r3.g.observations(d, truth)['burst_ids']
        shots = {}
        for a in d['assets']:
            k = a['id']
            if (a['location'] is not None and not a['ignored'] and not a['excluded']
                    and a['kind'] == 'photo' and not a['subtypes']
                    and (d['settings']['scope_year'] is None
                         or ref.local_day(a) is not None
                         and ref.local_day(a).year == d['settings']['scope_year'])):
                shots.setdefault(('burst', bursts[k]) if bursts[k] is not None else ('asset', k), k)
        self.assertGreaterEqual(len(shots), 4)
        ids = list(shots.values())[:4]
        b = ref.reference(raw)
        b.update(producer='swift', constraints=[], unknowns=[], trips=[])
        b['counts']['trip_count'] = 0
        o = dict(schema='a148-observation/2', data_class='synthetic', app_commit=PIN,
                 base=b, trip_details=None, question_details=None, country_folders=None, ring_ids=None)
        before = compare_a141(raw, o, truth, expected_app_commit=PIN)
        self.assertNotIn('V2_R2_BELOW_FIVE_UPPER_BOUND', before['findings'])
        b['trips'].append(dict(members=ids, start=None, end=None))
        b['counts']['trip_count'] = 1
        after = compare_a141(raw, o, truth, expected_app_commit=PIN)
        self.assertEqual(after['findings']['V2_R2_BELOW_FIVE_UPPER_BOUND'], 1)

    def test_r1_four_long_visits_compact_and_wide(self):
        import reference as ref
        from test_a148 import fixture
        for spacing in (7, 12):
            with self.subTest(spacing=spacing):
                d = fixture()
                home, away = d['assets'][0], d['assets'][2:]
                original = d['truth']['episodes'][0]
                d['assets'] = d['assets'][:2]
                d['truth']['episodes'] = []
                for i in range(4):
                    e = copy.deepcopy(original)
                    e['id'] = f's-visit{i}'
                    start = ref.day(original['start']) + timedelta(days=spacing*i)
                    end = start + timedelta(days=3)
                    e.update(start=start.isoformat(), end=end.isoformat(), members=[])
                    for j, a in enumerate(away):
                        x = copy.deepcopy(a)
                        day = start if j < 5 else end
                        x.update(id=f's-visit{i}-a{j}', captured_at=day.isoformat()+'T09:00:00Z')
                        d['assets'].append(x)
                        e['members'].append(x['id'])
                    d['truth']['episodes'].append(e)
                    if i < 3:
                        h = copy.deepcopy(home)
                        h.update(id=f's-home{i}', captured_at=(end+timedelta(days=2)).isoformat()+'T12:00:00Z')
                        d['assets'].append(h)
                        d['truth']['home_assets'].append(h['id'])
                        d['truth']['confirmed_home_assets'].append(h['id'])
                self.assertEqual((end-ref.day(original['start'])).days, spacing*3+3)
                raw = encode(d)
                b = ref.reference(raw)
                self.assertTrue(b['questions'])
                b.update(producer='swift', constraints=[], unknowns=[])
                self.assertFalse(ref.compare(raw, encode(b))['findings'])
                b['questions'] = []
                codes = {f['rule'] for f in ref.compare(raw, encode(b))['findings']}
                self.assertIn('E30-53', codes)

    def test_rm5_trip_album_or_all_required(self):
        # E30-90 (5): the trip album alone is enough, any other single area is not.
        from test_a148 import fixture
        from properties import rm5
        d = fixture()
        raw = encode(d)
        req = {a['id']: [] for a in d['assets']}
        req['s-a2'] = ['trips', 'cities']
        kw = dict(requirements=req, memberships={'trips': [], 'cities': ['s-a2']},
                  counted=['s-a2'], sorted_ids=[], not_sorted=['s-a2'],
                  counts=dict(ring_total=1, ring_sorted=0, ring_unsorted=1))
        self.assertEqual(rm5(raw, **kw)['status'], 'PASS')
        kw.update(sorted_ids=['s-a2'], not_sorted=[],
                  counts=dict(ring_total=1, ring_sorted=1, ring_unsorted=0))
        self.assertEqual(rm5(raw, **kw)['status'], 'FINDING')
        kw['memberships'].update(trips=['s-a2'], cities=[])
        self.assertEqual(rm5(raw, **kw)['status'], 'PASS')


if __name__ == '__main__':
    unittest.main()
