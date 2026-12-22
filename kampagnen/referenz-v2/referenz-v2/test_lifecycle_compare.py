import copy
import unittest
import lifecycle_compare as l

APP='a'*40
FIX='b'*64
COMP='c'*40


def album(i,title,folder,members):return dict(id=i,title=title,folder=folder,members=members)
def proposal(i,title,folder,members):return dict(album(i,title,folder,members),kind='trip')
def ring(fully):return dict(library=5,total=4,fully=len(fully),partial=0,unsorted=4-len(fully),open=0,outside=1,ignored=0,excluded=0,fully_ids=fully)


def sample():
    p=dict(schema='a148-lifecycle-plan/1',data_class='synthetic',app_commit=APP,fixture_sha256=FIX,asset_ids=['a','b','c','d','e'],actions=[dict(proposal_id='p1',op='create',album_id=None),dict(proposal_id='p2',op='extend',album_id='old')])
    before=dict(albums=[album('old','User title',['User'],['a']),album('untouched','Other',[],['e'])],folders=[dict(id='f0',path=['User'])],proposals=[proposal('p1','Trip',['Trips','Country'],['c','d']),proposal('p2','Different suggestion',['Trips'],['a','b'])],ring=ring(['a']),pending_safe_ids=['p1','p2'],remembered_album_ids=[])
    applied=copy.deepcopy(before);applied['albums'][0]['members'].append('b');applied['albums'].append(album('new','Trip',['Trips','Country'],['c','d']));applied['folders'] += [dict(id='f1',path=['Trips']),dict(id='f2',path=['Trips','Country'])];applied.update(ring=ring(['a','b','c','d']),proposals=[],pending_safe_ids=[],remembered_album_ids=['old','new'])
    snapshots=dict(before=before,applied=applied,reanalyzed=copy.deepcopy(applied),undone=copy.deepcopy(before),final=copy.deepcopy(before))
    return p,dict(schema='a148-lifecycle-trace/1',data_class='synthetic',app_commit=APP,fixture_sha256=FIX,plan_sha256=l.digest(l.canonical(p)),snapshots=snapshots)


def run(p,t,**overrides):
    plan,trace=l.canonical(p),l.canonical(t);c=dict(schema='a148-lifecycle-context/1',data_class='synthetic',app_commit=APP,fixture_sha256=FIX,plan_sha256=l.digest(plan),trace_sha256=l.digest(trace),evidence_kind='test_double',flags=dict.fromkeys(l.FLAGS,True));c.update(overrides)
    return l.compare(plan,trace,l.canonical(c),expected_plan_sha256=l.digest(plan),comparison_commit=COMP)


class Lifecycle(unittest.TestCase):
    def test_controlled_create_extend_undo(self):
        p,t=sample();r=run(p,t);self.assertEqual(r['status'],'PASS');self.assertEqual(r['checks'],30);self.assertTrue(r['not_a_gate'])

    def test_new_album_exact_members_title_folder(self):
        for field,value in [('members',['c','d','e']),('title','Wrong'),('folder',[])]:
            with self.subTest(field=field):
                p,t=sample();t['snapshots']['applied']['albums'][-1][field]=value
                self.assertIn('F6_EXACT_NEW_ALBUMS',run(p,t)['findings'])

    def test_existing_album_preserved(self):
        for mode in ('delete','rename','remove_member','move','extra_member'):
            with self.subTest(mode=mode):
                p,t=sample();a=t['snapshots']['applied']['albums'];old=a[0]
                if mode=='delete':a.pop(1)
                if mode=='rename':old['title']='New title'
                if mode=='remove_member':old['members']=['b']
                if mode=='move':old['folder']=[]
                if mode=='extra_member':old['members'].append('e')
                self.assertIn('F6_EXISTING_ALBUMS_PRESERVED',run(p,t)['findings'])

    def test_orphan_folder_after_undo(self):
        p,t=sample();t['snapshots']['undone']['folders'].append(dict(id='f1',path=['Trips']));self.assertIn('F6_UNDONE_FOLDERS',run(p,t)['findings'])

    def test_ring_arithmetic_and_list(self):
        p,t=sample();t['snapshots']['applied']['ring']['total']=3;t['snapshots']['applied']['ring']['fully_ids']=['a'];r=run(p,t);self.assertIn('F8_PARTITION_APPLIED',r['findings']);self.assertIn('F8_SORTED_LIST_APPLIED',r['findings'])

    def test_ring_drop_and_reanalysis_jump(self):
        p,t=sample();t['snapshots']['applied']['ring']=ring([]);r=run(p,t);self.assertIn('F8_APPLY_NOT_DECREASE',r['findings']);self.assertIn('F8_RING_REANALYZED',r['findings'])

    def test_after_undo_id_can_change_but_content_not(self):
        p,t=sample();t['snapshots']['final']['proposals'][0]['id']='new-p1';t['snapshots']['final']['pending_safe_ids']=['new-p1','p2'];self.assertEqual(run(p,t)['status'],'PASS');t['snapshots']['final']['proposals'][0]['members']=['c'];self.assertIn('F5_F9_FINAL_PROPOSAL_CONTENT',run(p,t)['findings'])

    def test_second_apply_and_remembered_state(self):
        p,t=sample();t['snapshots']['reanalyzed']['proposals']=[proposal('p1','Trip',['Trips','Country'],['c','d'])];t['snapshots']['reanalyzed']['pending_safe_ids']=['p1'];t['snapshots']['final']['remembered_album_ids']=['new'];r=run(p,t);self.assertIn('F6_NO_SECOND_SAFE_APPLY',r['findings']);self.assertIn('F6_REMEMBERED_STATE_RESTORED',r['findings'])

    def test_missing_stage_or_context_never_pass(self):
        p,t=sample();t['snapshots']['final']=None;self.assertEqual(run(p,t)['status'],'UNMEASURED');p,t=sample();flags=dict.fromkeys(l.FLAGS,True);flags['action_plan_executed']=False;r=run(p,t,flags=flags);self.assertEqual((r['status'],r['checks']),('UNMEASURED',0))

    def test_missing_list_not_measured_empty(self):
        p,t=sample();t['snapshots']['applied']['ring']['fully_ids']=None;self.assertIn('F8_SORTED_LIST_APPLIED_UNMEASURED',run(p,t)['unknown'])

    def test_reject_foreign_duplicate_or_unbound_trace(self):
        for members in (['foreign'],['c','c']):
            p,t=sample();t['snapshots']['applied']['albums'][-1]['members']=members
            with self.assertRaises(ValueError):run(p,t)
        p,t=sample();t['plan_sha256']='d'*64
        with self.assertRaises(ValueError):run(p,t)
        p,t=sample()
        with self.assertRaises(ValueError):run(p,t,trace_sha256='e'*64)

    def test_reject_malformed_folder_and_bool_count(self):
        p,t=sample();t['snapshots']['applied']['folders'].pop(1)
        with self.assertRaises(ValueError):run(p,t)
        p,t=sample();t['snapshots']['applied']['ring']['open']=False
        with self.assertRaises(ValueError):run(p,t)

if __name__=='__main__':unittest.main()
