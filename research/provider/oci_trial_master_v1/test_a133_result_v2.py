import copy
import unittest
import a133_result_v2 as a


def fixture():
    q={'schema':'albumist-private-task-v1','tasks':[{'id':a.TASK,'commit':a.COMMIT,'blob':a.BLOB,'path':a.TASK_PATH}]}
    r={'schema':'albumist-private-receipts-v1','tasks':{a.TASK:{'status':'SUCCEEDED','commit':a.COMMIT,'blob':a.BLOB,'exit_code':0}}}
    t={'schema':'albumist-a133-lean-work-v1','source_blob':a.BLOB,'app_commit':a.APP,'status':'K0_PASSED','group_empty':True,'worker_exit':0,'stopped':False,'full_isolation':False,'swift_signature_verified':True,'swift_smoke_passed':True,'rpm_prefix_ready':True,'swift_archive_sha256':'a'*64,'generator_blobs':dict(a.GEN),'brakes':{'oom_score_adj':1000,'scheduler':'SCHED_IDLE','nproc_uid_total':300,'wall_seconds':2700},'steps':{name:{'exit':0,'log_sha256':'b'*64,'seconds':81} for name in ('signature','version','smoke','git_pin','build','k0')},'k0':{'summary_passed':True,'seed_count_proven':True,'expected_cases':304,'observed_case_starts':304,'failed_markers':0}}
    return q,r,t

class TestProjection(unittest.TestCase):
    def test_pass(self):
        p=a.project(*fixture());self.assertTrue(p['passed']);self.assertFalse(p['ci_gate']);self.assertEqual(p['observed_cases'],304)
    def test_launch_is_not_finish(self):
        q,r,t=fixture();self.assertEqual(a.project(q,r)['status'],'LAUNCH_CONFIRMED_TERMINAL_PENDING');self.assertFalse(a.project(q,r)['passed'])
    def test_queue_and_unbound(self):
        q,r,t=fixture();r['tasks'].clear();self.assertEqual(a.project(q,r)['status'],'QUEUED');self.assertEqual(a.project(q,r,t)['status'],'UNBOUND_TERMINAL');q['tasks'].clear();self.assertEqual(a.project(q,r)['status'],'NOT_QUEUED')
    def test_pin_mismatch(self):
        for target in ('queue','receipt','terminal','generator'):
            q,r,t=fixture()
            if target=='queue':q['tasks'][0]['blob']='x'
            elif target=='receipt':r['tasks'][a.TASK]['blob']='x'
            elif target=='terminal':t['app_commit']='x'
            else:t['generator_blobs'].clear()
            with self.subTest(target=target):self.assertFalse(a.project(q,r,t)['passed'])
    def test_incomplete(self):
        for key,value in [('group_empty',False),('stopped',True),('swift_smoke_passed',False),('swift_signature_verified',False),('worker_exit',True),('status','UNKNOWN')]:
            q,r,t=fixture();t[key]=value
            with self.subTest(key=key):self.assertFalse(a.project(q,r,t)['passed'])
    def test_k0_counts(self):
        for key,value in [('observed_case_starts',303),('failed_markers',1),('seed_count_proven',False),('summary_passed',1)]:
            q,r,t=fixture();t['k0'][key]=value
            with self.subTest(key=key):self.assertFalse(a.project(q,r,t)['passed'])
    def test_timing_and_step(self):
        for value in (float('nan'),float('inf'),0,601,True):
            q,r,t=fixture();t['steps']['k0']['seconds']=value;self.assertFalse(a.project(q,r,t)['passed'])
        q,r,t=fixture();del t['steps']['build'];self.assertFalse(a.project(q,r,t)['passed'])
    def test_failed_or_started_launch(self):
        q,r,t=fixture();r['tasks'][a.TASK]['status']='STARTED';self.assertFalse(a.project(q,r,t)['passed']);r['tasks'][a.TASK]['status']='FAILED';self.assertFalse(a.project(q,r,t)['passed'])
    def test_no_raw_output(self):
        q,r,t=fixture();t['raw']='secret marker';t['reason']='secret marker';self.assertNotIn('secret marker',str(a.project(q,r,t)))
    def test_invalid_shapes(self):
        for q,r,t in [(None,{},None),({},None,None),({'schema':'albumist-private-task-v1','tasks':[None]}, {'schema':'albumist-private-receipts-v1','tasks':{}},None)]:
            self.assertFalse(a.project(q,r,t)['passed'])

if __name__=='__main__':unittest.main()
