"""G7 controlled data; date/coordinate validity policy deliberately not invented."""
import copy
import hashlib
import unittest

import generator_g4_years as g4
import reference as ref
from rm5_eligibility_witness import canonical

MODES = ('epoch', 'future', 'zero-coordinate', 'gps-screenshot', 'duplicates',
         'island', 'home-near-border')
NOW = '2026-12-17T00:00:00Z'


def build(app_commit, mode):
    if mode not in MODES:
        raise ValueError('unknown G7 mode')
    raw, side = g4.build(app_commit, 'eight-years')
    g4.verify(raw, side)
    f = ref.load(raw)
    baseline = copy.deepcopy(f)
    clean = [a['id'] for a in f['assets']]
    groups = [e['members'][:] for e in f['truth']['episodes']]
    added = []
    geo = None
    if mode in ('epoch', 'future', 'zero-coordinate', 'gps-screenshot'):
        sample = next(a for a in f['assets'] if a['id']==groups[0][0])
        a = copy.deepcopy(sample)
        a['id'] = 's-anomaly'
        if mode == 'epoch':
            a['captured_at'] = '1970-01-01T00:00:00Z'
        elif mode == 'future':
            a['captured_at'] = '2099-01-01T00:00:00Z'
        elif mode == 'zero-coordinate':
            a['location'] = dict(lat=0,lon=0,city=None,country=None)
        else:
            a['subtypes'] = ['screenshot']
        f['assets'].append(a)
        added.append(a['id'])
    elif mode == 'duplicates':
        mapping = {}
        for a in baseline['assets']:
            b = copy.deepcopy(a)
            b['id'] += '-copy'
            mapping[a['id']] = b['id']
            added.append(b['id'])
            f['assets'].append(b)
        for k in ('home_assets','confirmed_home_assets'):
            f['truth'][k].extend(mapping[x] for x in baseline['truth'][k])
        for e, orig in zip(f['truth']['episodes'], groups):
            e['members'].extend(mapping[x] for x in orig)
    else:
        # Artificial geography; no claim about any real map or coastline.
        home = dict(g4.HOME)
        away = dict(g4.AWAY)
        if mode == 'island':
            home.update(lat=10,lon=150)
            away.update(lat=20,lon=160)
            geo = dict(home_island=True, away_island=True)
        else:
            home.update(lat=48,lon=10)
            away.update(lat=41,lon=12)
            geo = dict(boundary_meridian=10.1, map_country_west=home['country'],
                       map_country_east=away['country'])
            if not ref.km(home,dict(lat=48,lon=10.1)) < 30:
                raise ValueError('border not near home')
        for a in f['assets']:
            a['location'] = dict(home if a['id'] in f['truth']['home_assets'] else away)
        for e in f['truth']['episodes']:
            e['destination'] = dict(away)
    result = canonical(f)
    ref.load(result)
    return raw,result,dict(mode=mode,baseline_sha=hashlib.sha256(raw).hexdigest(),
        fixture_sha=hashlib.sha256(result).hexdigest(),groups=groups,clean=clean,added=added,
        evaluation_clock=NOW,geography=geo)


def compare(raw, variant, plan, observation, *, context_verified, complete):
    """Core trip membership, plus complete originals inventory and optional
    screenshot exclusion. The adapter binds fixed clock, controlled geography,
    independent eligible trips and complete core observations before comparing.
    Epoch/future/zero-coordinate classifications remain unspecified.
    """
    f = ref.load(variant)
    if (raw,variant,plan)!=build(f['provenance']['app_commit'],plan['mode']):
        raise ValueError('invalid plan')
    if context_verified is not True or complete is not True or type(observation) is not dict:
        return 'UNMEASURED'
    if (observation.get('baseline_sha')!=plan['baseline_sha'] or
        observation.get('fixture_sha')!=plan['fixture_sha'] or
        observation.get('evaluation_clock')!=plan['evaluation_clock']):
        return 'UNMEASURED'
    if any(type(observation.get(k)) is not list for k in ('baseline_trips','trips','all_ids','optional_ids')):
        return 'UNMEASURED'
    clean=set(plan['clean'])
    ids={a['id'] for a in f['assets']}
    def membership(rows,allowed,projection=None):
        groups=[ref.unique(row,allowed) for row in rows]
        if projection is not None:
            groups=[g&projection for g in groups]
        return sorted(tuple(sorted(g)) for g in groups if g)
    want=membership(plan['groups'],clean)
    if membership(observation['baseline_trips'],clean)!=want:
        return 'UNMEASURED'
    if plan['mode']=='duplicates':
        expected=membership([e['members'] for e in f['truth']['episodes']],ids)
        measured=membership(observation['trips'],ids)
    else:
        expected=want
        measured=membership(observation['trips'],ids,clean)
    optional=ref.unique(observation['optional_ids'],ids)
    changed=(measured!=expected or ref.unique(observation['all_ids'],ids)!=ids)
    if plan['mode']=='gps-screenshot':
        changed |= 's-anomaly' in optional
    return 'FINDING' if changed else 'PASS'


class Metadata(unittest.TestCase):
    def make(self,mode):
        raw,variant,p=build('a'*40,mode)
        f=ref.load(variant)
        o=dict(baseline_sha=p['baseline_sha'],fixture_sha=p['fixture_sha'],
               evaluation_clock=p['evaluation_clock'],baseline_trips=copy.deepcopy(p['groups']),
               trips=[e['members'][:] for e in f['truth']['episodes']],
               all_ids=[a['id'] for a in f['assets']],optional_ids=[])
        return raw,variant,p,o

    def check(self,d,want):
        self.assertEqual(compare(*d,context_verified=True,complete=True),want)

    def test_seven_worlds(self):
        for mode in MODES:
            with self.subTest(mode=mode): self.check(self.make(mode),'PASS')

    def test_malformed_dates_and_zero_location_do_not_set_policy(self):
        for mode in ('epoch','future','zero-coordinate'):
            d=self.make(mode)
            d[3]['trips'].append(['s-anomaly'])
            self.check(d,'PASS')
            d[3]['trips'][0].pop()
            self.check(d,'FINDING')

    def test_duplicates_both_copies_and_no_home_in_trip(self):
        d=self.make('duplicates')
        d[3]['trips'][0].pop()
        self.check(d,'FINDING')
        d=self.make('duplicates')
        d[3]['trips'][0].append(ref.load(d[1])['truth']['home_assets'][0])
        self.check(d,'FINDING')

    def test_gps_screenshot_not_optional(self):
        d=self.make('gps-screenshot')
        d[3]['optional_ids']=['s-anomaly']
        self.check(d,'FINDING')

    def test_all_originals_and_clean_trip_groups(self):
        for mode in MODES:
            d=self.make(mode)
            d[3]['all_ids'].pop()
            self.check(d,'FINDING')
            d=self.make(mode)
            d[3]['trips'][0][0],d[3]['trips'][1][0]=d[3]['trips'][1][0],d[3]['trips'][0][0]
            self.check(d,'FINDING')

    def test_unmeasured_context_or_wrong_clock(self):
        d=self.make('future')
        self.assertEqual(compare(*d,context_verified=False,complete=True),'UNMEASURED')
        for key in ('baseline_trips','trips','fixture_sha','evaluation_clock','optional_ids'):
            d=self.make('future')
            d[3].pop(key)
            self.check(d,'UNMEASURED')
        d=self.make('epoch')
        d[3]['baseline_trips'][0].pop()
        self.check(d,'UNMEASURED')
