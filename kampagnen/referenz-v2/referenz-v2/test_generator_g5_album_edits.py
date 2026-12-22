"""G5: external edits to an applied album, independent trace witnesses."""
import copy
import unittest
import generator_g4_years as g4
import reference as ref

ACTIONS = ('rename', 'empty', 'delete')
STEPS = ('before', 'external-edit', 'edited', 'settled', 'restart', 'settled')
ALBUM = 's-applied'


def build(app_commit, action):
    if action not in ACTIONS:
        raise ValueError('unknown action')
    raw, world = g4.build(app_commit, 'within')
    f = ref.load(raw)
    e, other = f['truth']['episodes'][:2]
    before = {ALBUM: dict(title='Original', members=e['members'][:]),
              's-user': dict(title='Other', members=other['members'][:])}
    edited = copy.deepcopy(before)
    if action == 'rename':
        edited[ALBUM]['title'] = 'My title'
    elif action == 'empty':
        edited[ALBUM]['members'] = []
    else:
        del edited[ALBUM]
    return raw, dict(schema='a148-g5-album-edits/1', world=world, action=action,
                     target=e['id'], album=ALBUM, before=before, edited=edited,
                     steps=list(STEPS))


def compare(raw, plan, trace, *, context_verified, complete):
    """Complete actual inventories and logical proposal observations.

    Adapter must bind a proven applied album, actual external edit (not a failed
    creation or deleted media), successful restart and settled reanalysis, with
    no intervening user changes, plan execution, or other album operations.
    Only net inventory preservation is checked, not transient writes.
    """
    f = ref.load(raw)
    if (raw, plan) != build(f['provenance']['app_commit'], plan['action']):
        raise ValueError('invalid plan')
    g4.verify(raw, plan['world'])
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if type(trace) is not list or len(trace) != len(STEPS):
        return 'UNMEASURED'
    if any(type(o) is not dict or o.get('step') != step for o, step in zip(trace, STEPS)):
        return 'UNMEASURED'
    before, action, edited, first, restart, again = trace
    if (before.get('applied_album') != ALBUM or before.get('target') != plan['target']
            or action.get('executed') is not True or action.get('action') != plan['action']
            or action.get('album') != ALBUM or restart.get('executed') is not True):
        return 'UNMEASURED'
    ids = {a['id'] for a in f['assets']}
    def inventory(rows):
        if type(rows) is not dict:
            raise ValueError('invalid album inventory')
        result = {}
        for key, row in rows.items():
            ref.key(key)
            if type(row) is not dict or type(row.get('title')) is not str:
                raise ValueError('invalid album')
            result[key] = (row['title'], frozenset(ref.unique(row['members'], ids)))
        return result
    if any('albums' not in o for o in (before, edited, first, again)):
        return 'UNMEASURED'
    if (inventory(before['albums']) != inventory(plan['before'])
            or inventory(edited['albums']) != inventory(plan['edited'])):
        return 'UNMEASURED'
    failures = []
    for o in (first, again):
        if o.get('target') != plan['target']:
            return 'UNMEASURED'
        failures.append(inventory(o['albums']) != inventory(plan['edited']))
        if plan['action'] == 'delete':
            if type(o.get('target_open')) is not bool:
                return 'UNMEASURED'
            failures.append(o['target_open'])
        else:
            if 'matched_album' not in o or type(o.get('target_additions')) is not list:
                return 'UNMEASURED'
            additions = set(ref.unique(o['target_additions'], ids))
            failures.append(o['matched_album'] != ALBUM)
            if plan['action'] == 'empty':
                failures.append(bool(additions & set(plan['before'][ALBUM]['members'])))
    return 'FINDING' if any(failures) else 'PASS'


class AlbumEdits(unittest.TestCase):
    def make(self, action):
        raw, plan = build('a'*40, action)
        t = [dict(step=s) for s in STEPS]
        t[0].update(applied_album=ALBUM, target=plan['target'], albums=copy.deepcopy(plan['before']))
        t[1].update(executed=True, action=action, album=ALBUM)
        t[2]['albums'] = copy.deepcopy(plan['edited'])
        t[4]['executed'] = True
        for i in (3, 5):
            t[i].update(target=plan['target'], albums=copy.deepcopy(plan['edited']))
            if action == 'delete':
                t[i]['target_open'] = False
            else:
                t[i].update(matched_album=ALBUM, target_additions=[])
        return raw, plan, t

    def check(self, data, expected, **kw):
        flags = dict(context_verified=True, complete=True)
        flags.update(kw)
        self.assertEqual(compare(*data, **flags), expected)

    def test_literal_traces(self):
        for action in ACTIONS:
            data = self.make(action)
            self.check(data, 'PASS')
            self.assertEqual(len(data[1]['before'][ALBUM]['members']), 12)
            self.assertEqual(data[:2], build('a'*40, action))

    def test_rename_reverted_or_duplicate(self):
        for i in (3, 5):
            data = self.make('rename')
            data[2][i]['albums'][ALBUM]['title'] = 'Original'
            self.check(data, 'FINDING')
            data = self.make('rename')
            data[2][i]['albums']['s-duplicate'] = copy.deepcopy(data[1]['before'][ALBUM])
            self.check(data, 'FINDING')

    def test_emptied_album_refilled_or_planned(self):
        for i in (3, 5):
            data = self.make('empty')
            data[2][i]['albums'][ALBUM]['members'] = data[1]['before'][ALBUM]['members'][:]
            self.check(data, 'FINDING')
            data = self.make('empty')
            data[2][i]['target_additions'] = data[1]['before'][ALBUM]['members'][:1]
            self.check(data, 'FINDING')

    def test_deleted_album_recreated_or_proposed(self):
        for i in (3, 5):
            data = self.make('delete')
            data[2][i]['albums']['s-new'] = copy.deepcopy(data[1]['before'][ALBUM])
            self.check(data, 'FINDING')
            data = self.make('delete')
            data[2][i]['target_open'] = True
            self.check(data, 'FINDING')

    def test_unrelated_album_and_lost_match(self):
        for action in ACTIONS:
            data = self.make(action)
            data[2][5]['albums']['s-user']['members'].pop()
            self.check(data, 'FINDING')
        data = self.make('empty')
        data[2][5]['matched_album'] = None
        self.check(data, 'FINDING')

    def test_unbound_edit_or_inventory(self):
        for action in ACTIONS:
            data = self.make(action)
            self.check(data, 'UNMEASURED', complete=False)
            self.check(data, 'UNMEASURED', context_verified=False)
            for i, key in ((0, 'applied_album'), (1, 'executed'), (2, 'albums'), (4, 'executed'), (5, 'albums')):
                changed = copy.deepcopy(data)
                changed[2][i].pop(key)
                self.check(changed, 'UNMEASURED')
            data[2][2]['albums'] = copy.deepcopy(data[1]['before'])
            self.check(data, 'UNMEASURED')

    def test_wrong_plan_or_unknown_asset(self):
        data = self.make('rename')
        data[1]['album'] = 's-other'
        with self.assertRaises(ValueError):
            self.check(data, 'PASS')
        data = self.make('empty')
        data[2][5]['albums'][ALBUM]['members'] = ['s-unknown']
        with self.assertRaises(ValueError):
            self.check(data, 'PASS')
