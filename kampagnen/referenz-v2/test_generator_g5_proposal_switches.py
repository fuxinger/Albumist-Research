"""G5: independent proposal-switch witnesses, not a native detector or UI test."""
import copy
import hashlib
import unittest
from datetime import date, timedelta
import rm5_eligibility_witness as base
import reference as ref

MODES = ('cities', 'countries', 'day_trips')
STEPS = ('before', 'switch-off', 'settled-off', 'switch-on', 'settled-on',
         'restart', 'settled-restart')
HOME = dict(lat=48.0, lon=11.0, city='s-home', country='s-land-home')
AWAY = dict(lat=41.0, lon=12.0, city='s-city-a', country='s-land-a')
DAY = dict(lat=48.3, lon=11.7, city='s-city-b', country='s-land-home')
A = tuple('s-a%02d' % i for i in range(12))
B = tuple('s-b%02d' % i for i in range(12))
H = ('s-h0', 's-h1', 's-h2')


def build(app_commit, mode):
    if mode not in MODES:
        raise ValueError('unknown switch')
    f, _ = base.build(app_commit, 'trips')
    f['settings'].update(scope_year=None, cities=mode == 'cities', months=False,
                         home_album=False, main_areas=['trips'])
    f['assets'] = []
    f['truth'].update(home_assets=list(H), confirmed_home_assets=list(H),
                      home_cities=[HOME['city']], home_country=HOME['country'], episodes=[])
    f['albums'] = [dict(id='s-user', owner='user', members=[H[0]])]
    def capture(key, d, hour, loc):
        f['assets'].append(dict(id=key, kind='photo', subtypes=[],
            captured_at=d.isoformat()+'T%02d:00:00Z' % hour, offset_minutes=0,
            location=dict(loc), ignored=False, excluded=False))
    for key, d in zip(H, ('2024-06-01', '2024-07-01', '2024-09-10')):
        capture(key, date.fromisoformat(d), 12, HOME)
    # Distinct captures, at least ten, clear home return between episodes.
    # Day world has one multi-day vacation and one independent day trip.
    for n, (keys, start, days, loc) in enumerate(((A, '2024-06-04', 4, AWAY),
            (B, '2024-09-04', 1 if mode == 'day_trips' else 4,
             DAY if mode == 'day_trips' else AWAY))):
        begin = date.fromisoformat(start)
        for i, key in enumerate(keys):
            capture(key, begin+timedelta(days=i % days), 7+i, loc)
        f['truth']['episodes'].append(dict(id='s-e%d' % n, start=start,
            end=(begin+timedelta(days=days-1)).isoformat(), destination=dict(loc),
            members=list(keys), purpose='vacation', answer='none'))
    on = base.canonical(f)
    if mode == 'cities':
        f['settings']['cities'] = False
    off = base.canonical(f)
    for raw in (on, off):
        ref.load(raw)
    # Country/day switches are explicitly carried in a sidecar, not invented v1 fields.
    switches = dict(cities=mode == 'cities', countries=mode == 'countries', day_trips=True)
    away = dict(switches); away[mode] = False
    plan = dict(schema='a148-g5-proposal-switches/1', mode=mode,
        data_class='synthetic', app_commit=app_commit, steps=list(STEPS),
        hashes=[hashlib.sha256(raw).hexdigest() for raw in (on, off)],
        settings=[switches, away])
    return (on, off), plan


def target(mode, enabled):
    """Independent expected memberships; category keys are normalized roles."""
    return dict(trip=[list(A)] + ([] if mode == 'day_trips' and not enabled else [list(B)]),
                city=[list(A+B)] if mode == 'cities' and enabled else [],
                country=[list(A+B)] if mode == 'countries' and enabled else [])


def compare(fixtures, plan, trace, *, context_verified, complete):
    """Native adapter must separately bind world, eligible destinations, actual
    switch readback (incl. restart), independent day-trip qualification, full
    open NEW proposal categories, stable roles, and settled reanalysis with
    no plan application or competing action. Existing media/album inventory
    is compared separately. No promise about raw detection or ring counts.
    """
    f = ref.load(fixtures[0])
    if (fixtures, plan) != build(f['provenance']['app_commit'], plan['mode']):
        raise ValueError('invalid plan')
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if type(trace) is not list or len(trace) != len(STEPS):
        return 'UNMEASURED'
    if any(type(o) is not dict or o.get('step') != s for o, s in zip(trace, STEPS)):
        return 'UNMEASURED'
    for i, action in ((1, 'switch-off'), (3, 'switch-on'), (5, 'restart')):
        if trace[i].get('executed') is not True or trace[i].get('action') != action:
            return 'UNMEASURED'
        if i != 5 and trace[i].get('switch') != plan['mode']:
            return 'UNMEASURED'
    ids = {a['id'] for a in f['assets']}
    def membership(rows):
        if type(rows) is not dict or set(rows) != {'trip', 'city', 'country'}:
            return None
        if any(type(x) is not list for x in rows.values()):
            return None
        # A sorted list (not set) catches duplicate proposals with equal members.
        return {k: sorted(tuple(sorted(ref.unique(p, ids))) for p in v) for k, v in rows.items()}
    def albums(rows):
        if type(rows) is not dict:
            return None
        vals = {}
        for key, row in rows.items():
            ref.key(key)
            if type(row) is not dict or set(row) != {'title', 'owner', 'members'}:
                return None
            if type(row['title']) is not str or row['owner'] not in ('user', 'albumist'):
                return None
            vals[key] = (row['title'], row['owner'], frozenset(ref.unique(row['members'], ids)))
        return vals
    baseline = {'s-user': ('Keep', 'user', frozenset([H[0]]))}
    failures = []
    for i, state in ((0, 0), (2, 1), (4, 0), (6, 0)):
        o = trace[i]
        if (o.get('fixture_sha256') != plan['hashes'][state] or
                o.get('settings') != plan['settings'][state] or o.get('settled') is not True):
            return 'UNMEASURED'
        props = membership(o.get('proposals'))
        inv = albums(o.get('albums'))
        if props is None or inv is None or type(o.get('all_members')) is not list:
            return 'UNMEASURED'
        mismatch = (props != membership(target(plan['mode'], state == 0)) or
                    inv != baseline or ref.unique(o['all_members'], ids) != ids)
        if i == 0 and mismatch:
            return 'UNMEASURED'
        if i > 0:
            failures.append(mismatch)
    return 'FINDING' if any(failures) else 'PASS'


class ProposalSwitches(unittest.TestCase):
    def make(self, mode):
        fixtures, plan = build('a'*40, mode)
        t = [dict(step=s) for s in STEPS]
        for i in (1, 3, 5):
            t[i].update(executed=True, action=STEPS[i], switch=mode)
        for i, state in ((0, 0), (2, 1), (4, 0), (6, 0)):
            t[i].update(fixture_sha256=plan['hashes'][state], settled=True,
                settings=copy.deepcopy(plan['settings'][state]),
                proposals=target(mode, state == 0), all_members=list(A+B+H),
                albums={'s-user': dict(title='Keep', owner='user', members=[H[0]])})
        return fixtures, plan, t

    def check(self, data, expected, **kw):
        flags = dict(context_verified=True, complete=True); flags.update(kw)
        self.assertEqual(compare(*data, **flags), expected)

    def test_roundtrip(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                self.check(self.make(mode), 'PASS')
                self.assertEqual(len(ref.load(build('a'*40, mode)[0][0])['assets']), 27)

    def test_off_leak(self):
        for mode, category in zip(MODES, ('city', 'country', 'trip')):
            data = self.make(mode)
            data[2][2]['proposals'][category].append(list(B if mode == 'day_trips' else A+B))
            self.check(data, 'FINDING')

    def test_restoration_exact_membership(self):
        for mode, category in zip(MODES, ('city', 'country', 'trip')):
            for i in (4, 6):
                data = self.make(mode)
                data[2][i]['proposals'][category][-1].pop()
                self.check(data, 'FINDING')

    def test_unrelated_long_trips_preserved_and_no_duplicates(self):
        for mode in MODES:
            data = self.make(mode); data[2][2]['proposals']['trip'].pop(0)
            self.check(data, 'FINDING')
            data = self.make(mode); data[2][4]['proposals']['trip'].append(list(A))
            self.check(data, 'FINDING')

    def test_existing_album_and_assets_unchanged(self):
        for i in (2, 4, 6):
            data = self.make('countries'); data[2][i]['albums']['s-user']['members'].append(A[0])
            self.check(data, 'FINDING')
            data = self.make('cities'); data[2][i]['all_members'].remove(H[0])
            self.check(data, 'FINDING')

    def test_unknown_when_context_or_readback_missing(self):
        for mode in MODES:
            data = self.make(mode); self.check(data, 'UNMEASURED', complete=False)
            self.check(data, 'UNMEASURED', context_verified=False)
            for i, k in ((1, 'executed'), (2, 'settings'), (4, 'settled'), (5, 'action'),
                         (6, 'fixture_sha256'), (6, 'proposals')):
                data = self.make(mode); data[2][i].pop(k)
                self.check(data, 'UNMEASURED')
            data = self.make(mode); data[2][2]['settings'][mode] = True
            self.check(data, 'UNMEASURED')

    def test_wrong_baseline_and_invalid_plan(self):
        data = self.make('cities'); data[2][0]['proposals']['city'] = []
        self.check(data, 'UNMEASURED')
        data = self.make('countries'); data[1]['settings'][0]['countries'] = False
        with self.assertRaises(ValueError):
            self.check(data, 'PASS')
        data = self.make('day_trips'); data[2][6]['proposals']['trip'][0].append('s-foreign')
        with self.assertRaises(ValueError):
            self.check(data, 'PASS')
