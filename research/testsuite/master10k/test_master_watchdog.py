import json, fcntl, unittest
from test_local_master import Controls
import local_master_30k as m
import master_watchdog as w

class Watchdog(unittest.TestCase):
    def setUp(self):
        self.fixture=Controls(); self.fixture.setUp(); self.root=self.fixture.root
        self.out=self.root/'master30k_local_master';self.out.mkdir()
        (self.out/'writer.lock').touch()
        self.db=m.open_db(self.out/'queue.sqlite')
    def tearDown(self): self.db.close();self.fixture.tearDown()
    def status(self,provider='success',age=0):return w.inspect(self.root,provider,age)['status']
    def job(self,terminal=True,added=1,screened=1,halt=None):
        e=m.evidence(self.root);rev=m.claim(self.db,e)
        s=self.fixture.advance(e,added,screened)
        if halt:s['acquisition']['value']['halt_reason']=halt
        s['overlap_seconds']=2.0
        p=self.root/'master30k_pipeline/summary.json';p.write_text(json.dumps(s))
        raw=p.read_bytes();(self.out/(rev+'.json')).write_bytes(raw)
        if terminal:m.finish(self.db,rev,'success',m.sha(raw))
        return rev
    def test_active(self):self.assertEqual(self.status('running'),'ACTIVE')
    def test_stale_active(self):self.assertEqual(self.status('pending',2500),'CHECK_ACTIVE')
    def test_unknown(self):self.assertEqual(self.status('unknown'),'UNKNOWN')
    def test_empty(self):self.assertEqual(self.status(),'NO_JOBS')
    def test_lock(self):
        with (self.out/'writer.lock').open('a') as f:
            fcntl.flock(f,fcntl.LOCK_EX);self.assertEqual(self.status(),'WRITER_LOCKED')
    def test_progress(self):self.job();self.assertEqual(self.status(),'PROGRESS')
    def test_progress_failed_provider(self):self.job();self.assertEqual(self.status('error'),'TERMINAL_WITH_PROGRESS')
    def test_tamper(self):
        r=self.job();(self.out/(r+'.json')).write_text('{}');self.assertEqual(self.status(),'EVIDENCE_ERROR')
    def test_mismatch_live(self):self.job();self.fixture.write_data(4);self.assertEqual(self.status(),'EVIDENCE_ERROR')
    def test_source_stop(self):self.job(halt='rate limit');self.assertEqual(self.status(),'SOURCE_HALT')
    def test_no_progress(self):
        self.fixture.write_audit(1);self.job(added=0,screened=1);self.assertEqual(self.status(),'NO_PROGRESS')
    def test_unresolved(self):m.claim(self.db,m.evidence(self.root));self.assertEqual(self.status(),'UNRESOLVED')
    def test_recoverable(self):self.job(terminal=False);self.assertEqual(self.status(),'RECEIPT_RECOVERABLE')
    def test_blocked(self):
        r=m.claim(self.db,m.evidence(self.root));m.finish(self.db,r,'blocked',error='fixture');self.assertEqual(self.status(),'BLOCKED')
if __name__=='__main__':unittest.main(verbosity=2)
