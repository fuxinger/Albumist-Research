import json
import unittest
from oracle_receipt_adapter import blob, reconcile, classify_legacy_worker, check_proposed_worker

NOW='2026-12-12T10:00:00Z'
REV='a'*40

def raw(obj): return json.dumps(obj).encode()

class Tests(unittest.TestCase):
    def setUp(self):
        self.t=dict(id='fixture',path='research/provider/oci_trial_master_v1/tasks/fixture.py',commit='b'*40,blob='c'*40)
        self.q=dict(schema='albumist-private-task-v1',tasks=[self.t])
        self.rec=dict(commit='b'*40,blob='c'*40,utc='2026-12-12T09:00:00Z',finished_utc='2026-12-12T09:01:00Z',status='SUCCEEDED',exit_code=0)
        self.r=dict(schema='albumist-private-receipts-v1',tasks={'fixture':self.rec})
    def run_adapter(self, **kw):
        q,r=raw(self.q),raw(self.r)
        args=dict(queue_revision=REV,receipt_revision=REV,now=NOW);args.update(kw)
        return reconcile(q,r,blob(q),blob(r),**args)
    def state(self,s):
        x=self.run_adapter()['fixture'];self.assertEqual(x,dict(state=s,dependency_release=False,retry_authorized=False))
    def test_success_outer_only(self): self.state('LAUNCHER_SUCCEEDED_ONLY')
    def test_absent(self): self.r['tasks']={};self.state('NO_RECEIPT_UNKNOWN')
    def test_started(self):
        self.rec.update(status='STARTED');del self.rec['finished_utc'];del self.rec['exit_code'];self.state('LAUNCH_UNKNOWN')
    def test_failed(self): self.rec.update(status='FAILED',exit_code=1);self.state('LAUNCHER_FAILED')
    def test_timeout(self): self.rec.update(status='TIMED_OUT',exit_code=124);self.state('LAUNCHER_TIMEOUT_UNKNOWN')
    def test_wrong_blob(self): self.rec['blob']='d'*40;self.state('RECEIPT_CONFLICT')
    def test_wrong_commit(self): self.rec['commit']='d'*40;self.state('RECEIPT_CONFLICT')
    def test_future(self): self.rec['finished_utc']='2026-12-12T11:00:00Z';self.state('RECEIPT_CONFLICT')
    def test_reverse_time(self): self.rec['finished_utc']='2026-12-12T08:00:00Z';self.state('RECEIPT_CONFLICT')
    def test_exit_mismatch(self): self.rec['exit_code']=1;self.state('RECEIPT_CONFLICT')
    def test_bool_exit(self): self.rec['exit_code']=False;self.state('RECEIPT_CONFLICT')
    def test_revision_mismatch(self):
        with self.assertRaises(ValueError): self.run_adapter(receipt_revision='d'*40)
    def test_duplicate_queue(self):
        self.q['tasks'].append(self.t)
        with self.assertRaises(ValueError): self.run_adapter()
    def test_bad_path(self):
        self.t['path']='../fixture.py'
        with self.assertRaises(ValueError): self.run_adapter()
    def test_bad_blob_pin(self):
        q,r=raw(self.q),raw(self.r)
        with self.assertRaises(ValueError): reconcile(q,r,'d'*40,blob(r),queue_revision=REV,receipt_revision=REV,now=NOW)
    def test_duplicate_json_key(self):
        q=b'{"schema":"a","schema":"b","tasks":[]}';r=raw(self.r)
        with self.assertRaises(ValueError): reconcile(q,r,blob(q),blob(r),queue_revision=REV,receipt_revision=REV,now=NOW)
    def test_independent_task(self):
        self.rec['blob']='d'*40;self.q['tasks'].append(dict(self.t,id='other'));self.r['tasks']['other']=dict(self.rec,blob='c'*40)
        self.assertEqual(self.run_adapter()['other']['state'],'LAUNCHER_SUCCEEDED_ONLY')
    def legacy(self): return dict(schema='albumist-privacy-stratified-pilot-v2',status='PRIVACY_STRATIFIED_PILOT_VERIFIED',utc=NOW,scientific_release=False,model_tests_authorized=False,holdout_used=False,admitted_images=0)
    def test_legacy_unbound(self): self.assertEqual(classify_legacy_worker(raw(self.legacy())),'LEGACY_TERMINAL_UNBOUND')
    def test_legacy_scope_conflict(self):
        with self.assertRaises(ValueError): classify_legacy_worker(raw(dict(self.legacy(),scientific_release=True)))
    def test_legacy_running(self): self.assertEqual(classify_legacy_worker(raw(dict(self.legacy(),status='RUNNING'))),'LEGACY_NON_SUCCESS_UNBOUND')
    def proposed(self):
        e=dict(task='fixture',attempt='a'*32,commit='b'*40,blob='c'*40,input='a'*64,config='b'*64,artifact='c'*64)
        return e,dict(e,schema='albumist-worker-terminal-v2',outcome='PASS',scope='synthetic-technical-only',scientific_release=False)
    def test_bound_not_verified(self):
        e,p=self.proposed();self.assertEqual(check_proposed_worker(raw(p),e),dict(state='BOUND_TERMINAL_UNVERIFIED',outcome='PASS',dependency_release=False))
    def test_replay_attempt(self):
        e,p=self.proposed();p['attempt']='b'*32
        with self.assertRaises(ValueError): check_proposed_worker(raw(p),e)
    def test_wrong_input(self):
        e,p=self.proposed();p['input']='d'*64
        with self.assertRaises(ValueError): check_proposed_worker(raw(p),e)
    def test_wrong_artifact(self):
        e,p=self.proposed();p['artifact']='d'*64
        with self.assertRaises(ValueError): check_proposed_worker(raw(p),e)
    def test_fail_bound(self):
        e,p=self.proposed();p['outcome']='FAIL';self.assertFalse(check_proposed_worker(raw(p),e)['dependency_release'])

if __name__=='__main__': unittest.main()
