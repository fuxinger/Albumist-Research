"""E30-74/A154. Synthetic, explicitly confirmed permanent move with two visits."""
import copy
import hashlib
import unittest
from datetime import date, timedelta

import generator_g4_residence as residence
import reference as ref
from rm5_eligibility_witness import canonical


VISITS = (('before', '2022-03-10', 's-new'), ('after', '2022-10-10', 's-old'))
STEPS = ('offer', 'confirm', 'settled', 'reanalyze', 'settled', 'restart', 'settled')


def member_ids(label):
    return [f's-{label}-{i:02}' for i in range(12)]


def build(app_commit):
    original, history = residence.build(app_commit, 'move')
    residence.verify(original, history)
    world = ref.load(original)
    # Residence is the ordinary base. Only the added four-day visits are away.
    occupied = {a['captured_at'][:10] for a in world['assets']}
    for label, start, place in VISITS:
        begin = date.fromisoformat(start)
        destination = residence.PLACES[place]
        members = member_ids(label)
        for i, key in enumerate(members):
            day = (begin + timedelta(days=i // 3)).isoformat()
            if day in occupied:
                raise ValueError('visit overlaps a sampled ordinary-home day')
            world['assets'].append(dict(id=key, kind='photo', subtypes=[], location=destination.copy(),
                captured_at=f'{day}T{9 + 3 * (i % 3):02}:00:00Z', offset_minutes=0,
                ignored=False, excluded=False))
        world['truth']['episodes'].append(dict(id='s-'+label, start=start,
            end=(begin + timedelta(days=3)).isoformat(), purpose='vacation', answer='none',
            members=members, destination=destination.copy()))
    raw = canonical(world)
    ref.load(raw)
    return raw


def compare(raw, trace, *, complete, context_verified):
    """Requires verified old-home history, eligible independent visits, mapped
    places, full net trip memberships and inventory, stable input/actor, no competing
    edits, and completed reanalysis/restart. Reads use normalized semantic roles.
    """
    world = ref.load(raw)
    if raw != build(world['provenance']['app_commit']):
        raise ValueError('input differs from the declared permanent-move world')
    if complete is not True or context_verified is not True:
        return 'UNMEASURED'
    if (type(trace) is not list or len(trace) != len(STEPS)
            or any(type(o) is not dict or o.get('step') != step for o, step in zip(trace, STEPS))):
        return 'UNMEASURED'
    digest = hashlib.sha256(raw).hexdigest()
    if any(o.get('fixture_sha256') != digest for o in trace):
        return 'UNMEASURED'
    if any(trace[i].get('executed') is not True for i in (1, 3, 5)):
        return 'UNMEASURED'
    if trace[1].get('confirmed') != ['s-new', '2022-06']:
        return 'UNMEASURED'
    offer = trace[0].get('offer')
    if type(offer) is not list or len(offer) != 2 or not all(type(v) is str for v in offer):
        return 'UNMEASURED'
    findings = offer != ['s-new', '2022-06']
    allowed = {a['id'] for a in world['assets']}
    required = sorted(tuple(sorted(member_ids(label))) for label, _, _ in VISITS)
    for i in (2, 4, 6):
        o = trace[i]
        if (o.get('settled') is not True or type(o.get('trips')) is not list
                or type(o.get('all_ids')) is not list or type(o.get('home_ids')) is not list
                or type(o.get('effective_from')) is not list):
            return 'UNMEASURED'
        groups = sorted(tuple(sorted(ref.unique(group, allowed))) for group in o['trips'])
        findings |= (groups != required or ref.unique(o['all_ids'], allowed) != allowed
                     or ref.unique(o['home_ids'], allowed) != set(world['truth']['home_assets'])
                     or o['effective_from'] != ['s-new', '2022-06'])
    return 'FINDING' if findings else 'PASS'


class PermanentMove(unittest.TestCase):
    def setUp(self):
        self.raw = build('a'*40)
        world = ref.load(self.raw)
        self.trace = [dict(step=s, fixture_sha256=hashlib.sha256(self.raw).hexdigest()) for s in STEPS]
        self.trace[0]['offer'] = ['s-new', '2022-06']
        self.trace[1]['confirmed'] = ['s-new', '2022-06']
        for i in (1, 3, 5):
            self.trace[i]['executed'] = True
        for i in (2, 4, 6):
            self.trace[i].update(settled=True, effective_from=['s-new', '2022-06'],
                trips=[member_ids('before'), member_ids('after')],
                home_ids=list(world['truth']['home_assets']), all_ids=[a['id'] for a in world['assets']])

    def check(self, trace, expected):
        self.assertEqual(compare(self.raw, trace, complete=True, context_verified=True), expected)

    def test_confirm_reanalyze_restart(self):
        self.check(self.trace, 'PASS')
        self.assertEqual([len(g) for g in self.trace[6]['trips']], [12, 12])

    def test_bad_offer_or_effective_month(self):
        for i, key in ((0, 'offer'), (2, 'effective_from'), (6, 'effective_from')):
            t = copy.deepcopy(self.trace)
            t[i][key][1] = '2022-03'
            self.check(t, 'FINDING')

    def test_current_or_former_home_applied_to_all_years(self):
        for i in (2, 4, 6):
            for visit in (0, 1):
                t = copy.deepcopy(self.trace)
                t[i]['home_ids'].extend(t[i]['trips'].pop(visit))
                self.check(t, 'FINDING')

    def test_equal_counts_wrong_members_and_missing_original(self):
        t = copy.deepcopy(self.trace)
        a,b = t[4]['trips']
        a[0], b[0] = b[0], a[0]
        self.check(t, 'FINDING')
        t = copy.deepcopy(self.trace)
        t[6]['all_ids'].pop()
        self.check(t, 'FINDING')

    def test_incomplete_replay(self):
        for i, key in ((0,'offer'), (1,'confirmed'), (3,'executed'), (5,'executed'),
                       (4,'fixture_sha256'), (6,'settled'), (6,'home_ids')):
            t = copy.deepcopy(self.trace)
            del t[i][key]
            self.check(t, 'UNMEASURED')
        self.assertEqual(compare(self.raw, self.trace, complete=True, context_verified=False), 'UNMEASURED')
