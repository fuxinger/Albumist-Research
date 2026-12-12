import json
import tempfile
import unittest
from pathlib import Path
from host_readiness import inspect, journal_summary


class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.p=Path(tmp.name)
        self.row=dict(commit='a'*40,blob='b'*40,status='SUCCEEDED')
        self.state=self.p/'private-task-state.json';self.state.write_text(json.dumps({'fixture':self.row}))
        self.runner=self.p/'private_task_runner.py';self.runner.write_text('# fixture')
    def test_summary_no_release(self):
        r=inspect(self.p);self.assertEqual(r['journal']['records'],1);self.assertFalse(r['runner_blob_matches']);self.assertFalse(r['dispatch_authorized']);self.assertFalse(r['worker_quiescence_verified'])
    def test_canonical(self):
        a=journal_summary(self.state.read_bytes());b=journal_summary(json.dumps({'fixture':self.row},sort_keys=True,indent=2).encode());self.assertEqual(a,b)
    def test_duplicate(self):
        self.state.write_text('{"a":{},"a":{}}');self.assertIsNone(inspect(self.p)['journal'])
    def test_symlink(self):
        self.state.rename(self.p/'other');self.state.symlink_to(self.p/'other');self.assertIsNone(inspect(self.p)['journal'])
    def test_unsafe_permissions(self):
        self.state.chmod(0o666);self.assertIsNone(inspect(self.p)['journal'])
    def test_started_not_quiescent(self):
        self.row['status']='STARTED';self.state.write_text(json.dumps({'fixture':self.row}));r=inspect(self.p);self.assertEqual(r['journal']['states'],{'STARTED':1});self.assertFalse(r['worker_quiescence_verified'])
    def test_missing(self):
        self.state.unlink();self.assertIsNone(inspect(self.p)['journal'])
    def test_unknown_status(self):
        self.row['status']='VERIFIED';self.state.write_text(json.dumps({'fixture':self.row}));self.assertIsNone(inspect(self.p)['journal'])
    def test_directory_permissions(self):
        self.p.chmod(0o777);self.assertIn('runner_directory_unsafe',inspect(self.p)['errors'])

if __name__=='__main__': unittest.main()
