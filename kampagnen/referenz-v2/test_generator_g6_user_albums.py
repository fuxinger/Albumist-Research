"""G6/F6: complete inventory transitions for explicitly selected album operations."""
import copy
import hashlib
import unittest
from datetime import datetime, timedelta, timezone

import generator_g4_years as g4
import reference as ref
from lifecycle_compare import with_period
from rm5_eligibility_witness import canonical

MODES = ('complete', 'partial', 'collision', 'nested', 'empty', 'large')
STEPS = ('before', 'preview', 'approved', 'applied', 'reanalyzed', 'undone')
TITLE = 'Travel'


def build(app_commit, mode):
    if mode not in MODES:
        raise ValueError('unknown G6 mode')
    raw, world = g4.build(app_commit, 'within')
    g4.verify(raw, world)
    f = ref.load(raw)
    trip = f['truth']['episodes'][0]
    members = trip['members']
    homes = f['truth']['home_assets']
    folders = {'s-travel': ['Reisen', None], 's-country': ['Land', 's-travel'],
               's-other-folder': ['Other', None]}
    # Names and folder topology are sidecar inputs, missing from v1.
    def album(title, folder, keys):
        return dict(title=title, folder=folder, members=sorted(keys))
    albums = {'s-unrelated': album('Other', 's-other-folder', homes[:2]),
              's-empty': album('Empty', 's-travel', [])}
    if mode == 'large':
        template = next(a for a in f['assets'] if a['id']==homes[0])
        extra = []
        start = datetime(2022, 1, 11, tzinfo=timezone.utc)
        for i in range(6001):
            key = 's-large-%05d' % i
            a = dict(template, id=key, captured_at=(start+timedelta(seconds=i)).isoformat().replace('+00:00','Z'))
            f['assets'].append(a)
            extra.append(key)
        homes.extend(extra)
        f['truth']['confirmed_home_assets'].extend(extra)
        albums['s-large'] = album('Large', 's-country', extra)
    if mode in ('complete', 'partial', 'collision', 'nested', 'empty'):
        keys = {'complete': members, 'partial': members[:4]+homes[:1],
                'collision': homes[:2], 'nested': homes[:2], 'empty': []}[mode]
        albums['s-existing'] = album(TITLE, 's-other-folder' if mode=='nested' else 's-country', keys)
    f['albums'] = [dict(id=k, owner='user', members=v['members']) for k,v in albums.items()]
    raw = canonical(f)
    ref.load(raw)
    return raw, dict(mode=mode, folders=folders, albums=albums, target=list(members),
                     target_folder='s-country', target_album='s-existing' if mode in ('complete','partial','empty') else None,
                     steps=list(STEPS))


def recommendation(plan):
    """What Albumist itself must offer for a proposal named like the existing album.

    E30-90 (16) with E30-92 T3-F1 and T3-F4: only an album that already holds a photo of
    the trip is filled, in whatever folder it lies; an empty or foreign one gets a new
    neighbour with the period in its name. This is not the user's own choice: that one
    is `target_album`, and E30-91 R8 lets the user keep a name that is taken.
    """
    own = plan['albums'].get('s-existing')
    if own is None:
        return dict(kind='create', album=None, period=False)
    if set(own['members']) & set(plan['target']):
        return dict(kind='extend', album='s-existing', period=False)
    return dict(kind='create', album=None, period=True)


def compare_recommendation(raw, plan, offer, *, complete, context_verified):
    """offer: kind, album, title and proposal_title as shown before the user chooses.

    proposal_title is the name without any period; only with proposal_title equal to
    the name of the existing album does the rule speak about this world.
    """
    f = ref.load(raw)
    if (raw,plan) != build(f['provenance']['app_commit'],plan['mode']):
        raise ValueError('invalid plan')
    if complete is not True or context_verified is not True or type(offer) is not dict:
        return 'UNMEASURED'
    if not {'kind','album','title','proposal_title'} <= set(offer) or offer['proposal_title'] != TITLE:
        return 'UNMEASURED'
    want = recommendation(plan)
    if (offer['kind'],offer['album']) != (want['kind'],want['album']):
        return 'FINDING'
    if want['kind'] == 'extend':
        return 'PASS'
    right = with_period(TITLE,offer['title']) if want['period'] else offer['title'] == TITLE
    return 'PASS' if right else 'FINDING'


def compare(raw, plan, trace, *, complete, context_verified):
    """Requires verified logical trip and chosen destination; complete inventories.
    Preview is the authorized operation; collision suffix or album-reuse UX is
    not inferred from the app. A new-name path is tested only when selected.
    """
    f = ref.load(raw)
    if (raw,plan) != build(f['provenance']['app_commit'],plan['mode']):
        raise ValueError('invalid plan')
    if complete is not True or context_verified is not True:
        return 'UNMEASURED'
    if (type(trace) is not list or len(trace)!=len(STEPS) or
        any(type(o) is not dict or o.get('step')!=s for o,s in zip(trace,STEPS))):
        return 'UNMEASURED'
    digest = hashlib.sha256(raw).hexdigest()
    if any(o.get('fixture_sha256')!=digest for o in trace):
        return 'UNMEASURED'
    before, preview, approval, applied, again, undone = trace
    if approval.get('executed') is not True or any(o.get('settled') is not True for o in (applied,again,undone)):
        return 'UNMEASURED'
    fields = ('albums','folders','all_ids')
    if any(any(k not in o for k in fields) for o in (before,preview,applied,again,undone)):
        return 'UNMEASURED'
    ids = {a['id'] for a in f['assets']}
    def inventory(o):
        return ({k:(v['title'],v['folder'],frozenset(ref.unique(v['members'],ids)))
                 for k,v in o['albums'].items()},o['folders'],ref.unique(o['all_ids'],ids))
    base = dict(albums=plan['albums'],folders=plan['folders'],all_ids=list(ids))
    if inventory(before)!=inventory(base):
        return 'UNMEASURED'
    op = preview.get('operation')
    if type(op) is not dict or approval.get('operation')!=op:
        return 'UNMEASURED'
    if not {'kind','album','title','folder','members'} <= set(op):
        return 'UNMEASURED'
    target = set(plan['target'])
    members = ref.unique(op['members'],ids)
    expected = copy.deepcopy(base)
    chosen = plan['target_album']
    mismatch = inventory(preview)!=inventory(base)
    if chosen:
        old = plan['albums'][chosen]
        delta = target-set(old['members'])
        if (op['kind']!=('add' if delta else 'none') or op['album']!=chosen or
            op['title']!=old['title'] or op['folder']!=old['folder'] or members!=delta):
            return 'FINDING'
        expected['albums'][chosen]['members'] = sorted(set(old['members'])|delta)
    else:
        if (op['kind']!='create' or op['album'] in plan['albums'] or op['folder']!=plan['target_folder']
                or type(op['title']) is not str or not op['title'] or members!=target):
            return 'FINDING'
        # E30-91 R8: a distinct album may reuse the title after a preview warning.
        siblings = [key for key,v in plan['albums'].items()
                    if v['title']==op['title'] and v['folder']==op['folder']]
        if siblings:
            warnings = preview.get('conflicts')
            if not isinstance(warnings,list) or any(type(w) is not str for w in warnings):
                return 'UNMEASURED'
            if not any(f'titleExistsInFolder(title: "{op["title"]}", existing: {key})'
                       in warnings for key in siblings):
                return 'FINDING'
        expected['albums'][op['album']] = dict(title=op['title'],folder=op['folder'],members=sorted(target))
    mismatch |= inventory(applied)!=inventory(expected) or inventory(again)!=inventory(expected)
    if again.get('repeat_operations') is None:
        return 'UNMEASURED'
    mismatch |= again['repeat_operations']!=[] or inventory(undone)!=inventory(base)
    return 'FINDING' if mismatch else 'PASS'


class UserAlbums(unittest.TestCase):
    def make(self,mode):
        raw,p=build('a'*40,mode)
        ids=[a['id'] for a in ref.load(raw)['assets']]
        base=dict(albums=p['albums'],folders=p['folders'],all_ids=ids)
        t=[dict(step=s,fixture_sha256=hashlib.sha256(raw).hexdigest()) for s in STEPS]
        for i in (0,1,3,4,5):
            t[i].update(copy.deepcopy(base))
        chosen=p['target_album']
        if chosen:
            old=p['albums'][chosen]
            delta=sorted(set(p['target'])-set(old['members']))
            op=dict(kind='add' if delta else 'none',album=chosen,title=old['title'],folder=old['folder'],members=delta)
            t[3]['albums'][chosen]['members']=sorted(set(old['members'])|set(delta))
        else:
            title='Travel resolved' if mode=='collision' else TITLE
            op=dict(kind='create',album='s-created',title=title,folder=p['target_folder'],members=p['target'])
            t[3]['albums']['s-created']=dict(title=title,folder=op['folder'],members=list(op['members']))
        t[1]['operation']=copy.deepcopy(op)
        t[2].update(operation=copy.deepcopy(op),executed=True)
        t[4]['albums']=copy.deepcopy(t[3]['albums'])
        t[4]['repeat_operations']=[]
        for i in (3,4,5): t[i]['settled']=True
        return raw,p,t

    def check(self,data,want):
        self.assertEqual(compare(*data,complete=True,context_verified=True),want)

    def test_six_worlds(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                data=self.make(mode)
                self.check(data,'PASS')
                if mode=='large': self.assertEqual(len(data[1]['albums']['s-large']['members']),6001)

    def test_silent_mutation_and_wrong_preview(self):
        d=self.make('partial'); d[2][1]['albums']['s-existing']['members'].pop()
        self.check(d,'FINDING')
        d=self.make('partial'); d[2][3]['albums']['s-existing']['members'].remove(d[1]['albums']['s-existing']['members'][0])
        self.check(d,'FINDING')

    def test_wrong_folder(self):
        d=self.make('collision')
        for i in (1,2): d[2][i]['operation']['folder']='s-other-folder'
        self.check(d,'FINDING')

    def test_same_title_requires_bound_warning_and_approval(self):
        d=self.make('collision')
        t=d[2]
        for i in (1,2): t[i]['operation']['title']=TITLE
        for i in (3,4): t[i]['albums']['s-created']['title']=TITLE
        self.check(d,'UNMEASURED')
        for warnings in ([], ['titleExistsInFolder(title: "Travel", existing: s-wrong)']):
            t[1]['conflicts']=warnings
            self.check(d,'FINDING')
        t[1]['conflicts']=['titleExistsInFolder(title: "Travel", existing: s-existing)']
        self.check(d,'PASS')
        t[2]['executed']=False
        self.check(d,'UNMEASURED')

    def test_no_extra_members_or_other_changes(self):
        d=self.make('nested'); d[2][3]['albums']['s-created']['members'].append(d[1]['albums']['s-existing']['members'][0])
        self.check(d,'FINDING')
        d=self.make('large'); d[2][4]['albums']['s-large']['members'].pop()
        self.check(d,'FINDING')
        d=self.make('empty'); d[2][3]['folders']['s-country'][0]='Renamed'
        self.check(d,'FINDING')

    def test_repeat_and_undo(self):
        d=self.make('collision'); d[2][4]['repeat_operations']=[d[2][1]['operation']]
        self.check(d,'FINDING')
        d=self.make('partial'); d[2][5]['albums']=copy.deepcopy(d[2][3]['albums'])
        self.check(d,'FINDING')
        d=self.make('nested'); d[2][5]['folders']['s-leftover']=['Unused',None]
        self.check(d,'FINDING')

    def offer(self, mode, **changes):
        raw, plan = build('a'*40, mode)
        new = dict(kind='create', album=None, title='Travel, 10.–12. Mai 2024')
        first = dict(complete=dict(kind='extend', album='s-existing', title=TITLE),
                     large=dict(kind='create', album=None, title=TITLE))
        first['partial'] = first['complete']
        o = dict(first.get(mode, new), proposal_title=TITLE)
        o.update(changes)
        return compare_recommendation(raw, plan, o, complete=True, context_verified=True)

    def test_own_recommendation_per_world(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                self.assertEqual(self.offer(mode), 'PASS')
        # Until E30-90 (16) the same name alone won: exactly that is the wrong answer now.
        for mode in ('collision', 'nested', 'empty'):
            self.assertEqual(self.offer(mode, kind='extend', album='s-existing', title=TITLE), 'FINDING')
            self.assertEqual(self.offer(mode, title=TITLE), 'FINDING')
        self.assertEqual(self.offer('partial', kind='create', album=None, title='Travel 2024'), 'FINDING')
        self.assertEqual(self.offer('large', title='Travel 2024'), 'FINDING')
        self.assertEqual(self.offer('empty', proposal_title='Other name'), 'UNMEASURED')

    def test_missing_approval_and_inventory(self):
        for i,key in ((2,'executed'),(3,'albums'),(4,'repeat_operations'),(5,'fixture_sha256')):
            d=self.make('partial'); d[2][i].pop(key)
            self.check(d,'UNMEASURED')
