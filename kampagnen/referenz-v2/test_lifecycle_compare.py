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
        p,t=sample();r=run(p,t);self.assertEqual(r['status'],'PASS');self.assertEqual(r['checks'],35);self.assertTrue(r['not_a_gate'])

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


def named(existing,new_title='Trip',op='create',folder=('Other',),remembered=()):
    """One proposal "Trip" with c and d beside an album of the same name."""
    p,t=sample();p['actions']=[dict(proposal_id='p1',op=op,album_id='own' if op=='extend' else None)]
    b=t['snapshots']['before'];b['folders'].append(dict(id='f9',path=['Other']));b['albums'].append(album('own',existing[0],list(folder),existing[1]))
    b.update(proposals=b['proposals'][:1],pending_safe_ids=['p1'],remembered_album_ids=list(remembered));a=copy.deepcopy(b)
    if op=='extend':a['albums'][-1]['members']=sorted({*existing[1],'c','d'})
    else:
        a['albums'].append(album('new',new_title,['Trips','Country'],['c','d']));a['folders']+=[dict(id='f1',path=['Trips']),dict(id='f2',path=['Trips','Country'])]
    a.update(ring=ring(['a','c','d']),proposals=[],pending_safe_ids=[],remembered_album_ids=[*remembered,'new'])
    t['snapshots']=dict(before=b,applied=a,reanalyzed=copy.deepcopy(a),undone=copy.deepcopy(b),final=copy.deepcopy(b));t['plan_sha256']=l.digest(l.canonical(p))
    return p,t


class RulesOfDecember(unittest.TestCase):
    """A177: E30-90 (5) and (16), E30-116, E30-92 T2-F2 and T3; correct and wrong case each."""
    def codes(self,*args,**kw):
        r=run(*named(*args,**kw));return r['status'],r['findings']

    def test_foreign_album_gets_a_neighbour_with_the_period(self):
        for members in (['a'],[]):                              # T3-F1: an empty album does not count
            with self.subTest(members=members):
                self.assertEqual(self.codes(('Trip',members),'Trip, 10.–12. Mai 2024'),('PASS',[]))
                self.assertEqual(self.codes(('Trip',members),'Trip 2024–2025'),('PASS',[]))
                self.assertEqual(self.codes(('Trip',members),'Trip')[1],['P16_NEW_ALBUM_HAS_A_TAKEN_NAME'])
                self.assertEqual(self.codes(('Trip',members),op='extend')[1],['P16_ALBUM_WITHOUT_TRIP_PHOTO_FILLED'])

    def test_album_with_one_trip_photo_is_used(self):
        self.assertEqual(self.codes(('Trip',['a','c']),op='extend'),('PASS',[]))
        self.assertEqual(self.codes(('Trip',['a','c']),'Trip, 10.–12. Mai 2024')[1],['P16_ALBUM_WITH_TRIP_PHOTO_NOT_USED'])

    def test_same_name_in_every_folder_and_spelling(self):
        for folder in ((),('Other',)):                          # T3-F4
            self.assertIn('P16_NEW_ALBUM_HAS_A_TAKEN_NAME',self.codes(('Trip',['a']),'Trip',folder=folder)[1])
        for title in ('TRIP',' trip ','Tríp'):                  # T3-F6
            self.assertIn('P16_NEW_ALBUM_HAS_A_TAKEN_NAME',self.codes((title,['a']),'Trip')[1])
        self.assertEqual(self.codes(('Trips',['a']),'Trip'),('PASS',[]))
        self.assertEqual(l.name_key('Málaga  Süd '),l.name_key('malaga sud'))

    def test_period_only_where_the_name_is_taken(self):
        self.assertEqual(self.codes(('Else',['a']),'Trip, 10.–12. Mai 2024')[1],['F6_EXACT_NEW_ALBUMS'])
        for title in ('Trip (2)','Trip Mai','Trip2024','Other 2024'):
            self.assertIn('F6_EXACT_NEW_ALBUMS',self.codes(('Trip',['a']),title)[1])

    def test_the_days_take_the_place_of_the_month(self):
        ok=lambda title,new:self.assertTrue(l.with_period(title,new),(title,new))
        no=lambda title,new:self.assertFalse(l.with_period(title,new),(title,new))
        ok('Lissabon, Mai 2024','Lissabon, 10.–12. Mai 2024');ok('Lisbon, May 2024','Lisbon, May 10–12, 2024')
        ok('Rom','Rom, Mai–August 2024');ok('Rom','Rom 2024–2025')
        ok('Rom, 4. Mai 2024','Rom, 4. Mai 2024 (2)');ok('2024','2024 (2)')      # nothing finer to say
        ok('Rom','Rom 2024–2025 (2)')                                            # the name with its years is taken too
        no('Lissabon, Mai 2024','Lissabon, Mai 2024');no('Lissabon, Mai 2024','Porto, 10.–12. Mai 2024')
        no('Lissabon, Mai 2024','Lissabon');no('Lissabon, Mai 2024','Lissabonner, 10. Mai 2024');no('Rom','Rom (2)')

    def test_album_of_another_proposal_is_no_own_album(self):
        # T3-F5: it is not taken, and the new one still needs a name of its own.
        self.assertEqual(self.codes(('Trip',['a','c']),'Trip 2024',remembered=['own']),('PASS',[]))
        self.assertEqual(self.codes(('Trip',['a','c']),'Trip',remembered=['own'])[1],['P16_NEW_ALBUM_HAS_A_TAKEN_NAME'])

    def test_trip_album_photo_is_sorted(self):
        p,t=named(('Else',['a']));s=t['snapshots']
        for k in ('applied','reanalyzed'):s[k]['ring']=dict(ring(['a','c']),outside=0,total=5,unsorted=2,partial=1)
        self.assertEqual(run(p,t)['findings'],['P5_TRIP_ALBUM_PHOTOS_SORTED','F8_TOTAL_APPLIED','F8_TOTAL_REANALYZED'])
        # One photo is outside the scope and the trace does not say which: no finding.
        for k in ('applied','reanalyzed'):s[k]['ring']=ring(['a','c'])
        self.assertEqual(run(p,t)['findings'],[])
        for k in ('applied','reanalyzed'):s[k]['ring']=ring(['a'])
        self.assertEqual(run(p,t)['findings'],['P5_TRIP_ALBUM_PHOTOS_SORTED'])

    def place(self,trips,members,kind='placeCollection(locality(s-rom))'):
        p,t=named(('Else',['a']));b=t['snapshots']['before']
        b['proposals']=[proposal('t%d'%i,'T%d'%i,['Trips'],m) for i,m in enumerate(trips)]+[dict(proposal('p1','Trip',['Trips','Country'],members),kind=kind)]
        t['snapshots']['final']=copy.deepcopy(b);return run(p,t)

    def test_place_of_trips_is_not_in_the_selection(self):
        wrong=['E116_PLACE_OF_TRIPS_IN_SELECTION']
        for trips in ([['c'],['d']],[['c','d']],[['c'],['d'],['c','d']],[['b','c'],['d']]):
            r=self.place(trips,['c','d']);self.assertEqual((r['findings'],r['witnessed']['place_of_trips']),(wrong,1),trips)
        self.assertEqual(self.place([['c'],['b']],['c','d'])['findings'],[])          # d comes from no trip
        self.assertEqual(self.place([['c'],['d']],['c','d'],'placeCollection(administrativeArea(s-latium))')['findings'],wrong)
        self.assertEqual(self.place([['c'],['d']],['c','d'],'placeCollection(country(s-locality))')['findings'],[])


if __name__=='__main__':unittest.main()
