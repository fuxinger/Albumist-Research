import json
import tempfile
import unittest
from pathlib import Path
from controller_core import Ledger,canonical,digest
from proof_ledger import ProofLedger
from test_controller_core import task,gate
from test_verified_controls import KEYS,signed
from verified_controls import encode,pin,sha


class PlanTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.path=Path(tmp.name)/'ledger.db'
        self.config=dict(schema='synthetic-control-ids-v1',controls=['first'])
        self.tasks=[dict(task(k,deps),config=pin(self.config)) for k,deps in [('a',[]),('b',['a']),('c',['b']),('d',[])]]
        self.l=ProofLedger(self.path,KEYS);self.addCleanup(self.l.close);self.l.install_plan(self.tasks)
    def reserve(self,*ids):
        return self.l.claim({t['id']:gate(t) for t in self.tasks if t['id'] in ids},now=100)
    def finish(self,k):
        c=self.reserve(k);self.assertEqual(c['id'],k);a=c['attempt'];self.l.launched(k,a)
        i=dict(task=k,attempt=a,spec=pin(c['spec']))
        raw=encode(dict(i,schema='synthetic-control-results-v1',controls=[dict(id='first',outcome='PASS')]))
        w=signed('worker',dict(i,artifact=sha(raw),outcome='PASS'));r=signed('reviewer',dict(i,worker=pin(w),artifact=sha(raw),decision='ACCEPT'));p=signed('publisher',dict(i,worker=pin(w),reviewer=pin(r),artifact=sha(raw),status='READBACK_MATCH'))
        self.l.terminal(k,a,w['body']);self.l.verify_bundle(k,a,self.config,raw,w,r,p)
    def test_transitive_valid(self):
        self.finish('a');self.finish('b');self.assertEqual(self.reserve('c')['id'],'c')
    def test_transitive_corruption(self):
        self.finish('a');self.finish('b');self.l.db.execute("UPDATE proof_bundles SET artifact=? WHERE task='a'",(b'bad',));self.assertIsNone(self.reserve('c'));self.assertEqual(self.reserve('c','d')['id'],'d')
    def test_transitive_state_corruption(self):
        self.finish('a');self.finish('b');self.l.db.execute("UPDATE tasks SET state='PENDING' WHERE id='a'");self.assertIsNone(self.reserve('c'))
    def test_removed_dependency(self):
        bad=dict(self.tasks[2],deps=[]);self.l.db.execute('UPDATE tasks SET spec=? WHERE id=?',(canonical(bad),'c'))
        with self.assertRaises(ValueError):self.l.claim({'c':gate(bad)},now=100)
    def test_removed_task(self):
        self.l.db.execute("DELETE FROM events WHERE task='d'");self.l.db.execute("DELETE FROM tasks WHERE id='d'")
        with self.assertRaises(ValueError):self.reserve('a')
    def test_corrupt_plan_pin(self):
        self.l.db.execute("UPDATE meta SET value='invalid' WHERE key='plan'")
        with self.assertRaises(ValueError):self.reserve('a')
    def test_malformed_preflight_does_not_starve(self):
        self.assertEqual(self.l.claim({'a':None,'d':gate(self.tasks[3])},now=100)['id'],'d')

if __name__=='__main__':unittest.main()
