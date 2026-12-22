"""G8 synthetic size boundaries. No inference of ownership from missing GPS."""
from datetime import datetime, timedelta
import unittest

import reference as ref
import rm5_eligibility_witness as base


def build(app_commit, n, mode):
    if mode not in ('mixed', 'travel', 'travel-gps', 'bare', 'screens'):
        raise ValueError(mode)
    if type(n) is not int or n < (12 if mode in ('mixed', 'travel-gps') else 10 if mode == 'travel' else 0):
        raise ValueError(n)
    f, _ = base.build(app_commit, 'trips')
    t = f['truth']
    travel = mode in ('mixed', 'travel', 'travel-gps')
    assets = f['assets'][:10] if travel else []
    home = f['assets'][10]
    ids = []
    for i in range(n - len(assets)):
        if mode == 'travel':
            key = 's-extra%05d' % i
            assets.append(dict(assets[i % 10], id=key))
            t['episodes'][0]['members'].append(key)
            continue
        stamp = datetime(2024, 6, 1 if i % 2 == 0 else 8) + timedelta(seconds=i // 2)
        key = 's-pad%05d' % i
        ids.append(key)
        assets.append(dict(home, id=key, captured_at=stamp.isoformat()+'Z',
                           location=home['location'] if mode == 'mixed' else None,
                           subtypes=['screenshot'] if mode == 'screens' else []))
    if not travel:
        t['episodes'] = []
    t.update(home_assets=ids if mode in ('mixed', 'travel-gps') else [],
             confirmed_home_assets=ids if mode == 'mixed' else [])
    if mode != 'mixed':
        t.update(home_cities=[], home_country=None)
    f['assets'] = assets
    return base.canonical(f)


class Size(unittest.TestCase):
    def measure(self, n, mode):
        raw = build('a'*40, n, mode)
        self.assertLessEqual(len(raw), ref.MAX_BYTES)
        assets = ref.load(raw)['assets']
        self.assertEqual(len({a['id'] for a in assets}), n)
        self.assertEqual(sum(a['location'] is not None for a in assets),
                         n if mode in ('mixed','travel') else 10 if mode == 'travel-gps' else 0)
        self.assertEqual(sum('screenshot' in a['subtypes'] for a in assets),
                         n if mode == 'screens' else 0)
        out = ref.reference(raw)
        for k in ('photos','assets','scoped_assets'):
            self.assertEqual(out['counts'][k], n)
        for k in ('videos','excluded','ignored','original_changes'):
            self.assertEqual(out['counts'][k], 0)
        return out

    def test_empty(self):
        out = self.measure(0, 'bare')
        for k in ('trip_count','city_album_count','month_album_count','ring_total','ring_sorted','ring_unsorted'):
            self.assertEqual(out['counts'][k], 0)

    def test_clean_trip_preserved(self):
        for n in (12, 259, 260, 3000, 3001, 6001, 10000, 10001, 50000):
            with self.subTest(n=n):
                out = self.measure(n, 'mixed')
                self.assertEqual(out['counts']['trip_count'], 1)
                self.assertEqual([x['members'] for x in out['trips']], [list(base.TRIP)])

    def test_only_travel(self):
        self.measure(35, 'travel')

    def test_gps_only_on_trip(self):
        self.measure(35, 'travel-gps')

    def test_no_location(self):
        for n in (1, 259):
            self.assertFalse(self.measure(n, 'bare')['trips'])

    def test_screenshots(self):
        self.assertFalse(self.measure(259, 'screens')['trips'])
