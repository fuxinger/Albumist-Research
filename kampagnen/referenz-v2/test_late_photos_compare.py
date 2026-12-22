import copy
import unittest
import late_photos_compare as l

APP='a'*40;COMP='b'*40;BEFORE='c'*64;AFTER='d'*64

def sample():
    p=dict(schema='a148-late-photo-plan/1',data_class='synthetic',app_commit=APP,before_fixture_sha256=BEFORE,after_fixture_sha256=AFTER,baseline_asset_ids=['a','b','home'],original_times={'a':10,'b':30},late_times={'early':0,'mid':20,'late':40},album_id='old')
    trip=dict(id='p1',title='Trip',members=['a','b']);more=dict(trip,members=['a','b','early','mid','late'])
    before=dict(albums=[dict(id='old',title='Trip',folder=['Trips'],members=['a','b']),dict(id='user',title='User',folder=[],members=['home'])],folders=[dict(id='f1',path=['Trips'])]);after=copy.deepcopy(before);after['albums'][0]['members']+=['early','mid','late']
    t=dict(schema='a148-late-photo-trace/1',data_class='synthetic',app_commit=APP,plan_sha256=l.digest(l.canonical(p)),before_fixture_sha256=BEFORE,after_fixture_sha256=AFTER,baseline_proposals=[trip],reanalyzed_proposals=[more],recommendation=dict(proposal_id='p1',action='extendExisting',album_id='old'),before_inventory=before,after_inventory=after)
    return p,t

def run(p,t,**overrides):
    plan,trace=l.canonical(p),l.canonical(t);c=dict(schema='a148-late-photo-context/1',data_class='synthetic',plan_sha256=l.digest(plan),trace_sha256=l.digest(trace),evidence_kind='test_double',flags=dict.fromkeys(l.FLAGS,True));c.update(overrides)
    return l.compare(plan,trace,l.canonical(c),expected_plan_sha256=l.digest(plan),comparison_commit=COMP)

class LatePhotos(unittest.TestCase):
    def test_exact_extension(self):
        p,t=sample();r=run(p,t);self.assertEqual((r['status'],r['checks']),('PASS',8))

    def test_split_or_missing_photos(self):
        p,t=sample();t['reanalyzed_proposals'][0]['members'].remove('early');self.assertIn('F11_ONE_COMPLETE_TRIP',run(p,t)['findings'])
        p,t=sample();t['reanalyzed_proposals'].append(dict(id='p2',title='Extra',members=['early']));self.assertIn('F11_ONE_COMPLETE_TRIP',run(p,t)['findings'])

    def test_stable_identity_and_title(self):
        p,t=sample();t['reanalyzed_proposals'][0].update(id='p2',title='Another trip');r=run(p,t);self.assertIn('F11_STABLE_ID',r['findings']);self.assertIn('F11_STABLE_TITLE',r['findings'])

    def test_wrong_recommended_action_or_target(self):
        for action,target in [('createNew',None),('extendExisting','user')]:
            p,t=sample();t['recommendation'].update(action=action,album_id=target);self.assertIn('F11_EXTEND_RECOMMENDATION',run(p,t)['findings'])

    def test_exact_inventory_not_just_count(self):
        for mode in ('new','drop','rename','lose'):
            p,t=sample();a=t['after_inventory']['albums']
            if mode=='new':a.append(dict(id='new',title='Trip copy',folder=['Trips'],members=['early']))
            if mode=='drop':a.pop(1)
            if mode=='rename':a[1]['title']='Changed'
            if mode=='lose':a[0]['members'].remove('late')
            self.assertIn('F11_EXACT_INVENTORY_AFTER_EXTEND',run(p,t)['findings'])

    def test_missing_and_unexecuted(self):
        p,t=sample();t['recommendation']=None;self.assertEqual(run(p,t)['status'],'UNMEASURED')
        p,t=sample();flags=dict.fromkeys(l.FLAGS,True);flags['extend_applied']=False;r=run(p,t,flags=flags);self.assertEqual(r['status'],'UNMEASURED');self.assertEqual(r['checks'],6)
        flags['quiescent']=False;self.assertEqual(run(p,t,flags=flags)['checks'],0)

    def test_plan_and_trace_binding(self):
        p,t=sample();p['late_times']['mid']=31;t['plan_sha256']=l.digest(l.canonical(p))
        with self.assertRaises(ValueError):run(p,t)
        p,t=sample();t['after_fixture_sha256']=BEFORE
        with self.assertRaises(ValueError):run(p,t)

if __name__=='__main__':unittest.main()
