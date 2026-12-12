import concurrent.futures
import tempfile
import threading
import unittest
from pathlib import Path
from controller_core import Ledger, digest, validate_plan


def task(k, deps=()):
    return dict(id=k,purpose=k,code='a'*64,input='b'*64,config='c'*64,deps=list(deps),scope='synthetic-technical-only')


def gate(t):
    return dict(spec=digest(t),reviewed=True,cost_ok=True,resources_ok=True,valid_until=110)


def finish(l,c,outcome='PASS'):
    l.launched(c['id'],c['attempt'])
    r=dict(task=c['id'],attempt=c['attempt'],spec=digest(c['spec']),outcome=outcome,artifact='d'*64)
    l.terminal(c['id'],c['attempt'],r)
    l.verify(c['id'],c['attempt'],dict(receipt=digest(r),artifact=r['artifact'],independent=True))


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'ledger.db'; self.l=Ledger(self.path); self.addCleanup(self.l.close)
        self.a,self.b,self.c=task('a'),task('b',['a']),task('c')
    def install(self): self.l.install_plan([self.a,self.b,self.c])
    def claim(self,*ts): return self.l.claim({t['id']:gate(t) for t in ts},now=100)
    def test_plan_cycle(self):
        with self.assertRaises(ValueError): validate_plan([task('a',['b']),task('b',['a'])])
    def test_missing_dependency(self):
        with self.assertRaises(ValueError): validate_plan([task('a',['b'])])
    def test_duplicate_identity(self):
        with self.assertRaises(ValueError): validate_plan([self.a,dict(self.a,id='d')])
    def test_scope_and_pins(self):
        for t in (dict(self.a,scope='real'),dict(self.a,code='bad')):
            with self.assertRaises(ValueError): validate_plan([t])
    def test_plan_change(self):
        self.install(); self.l.install_plan([self.c,self.b,self.a])
        with self.assertRaises(ValueError): self.l.install_plan([dict(self.a,config='e'*64),self.b,self.c])
    def test_failed_preflight_independent_branch(self):
        self.install(); self.assertEqual(self.claim(self.b,self.c)['id'],'c')
    def test_gates_fail_closed(self):
        self.install()
        for change in (dict(cost_ok=False),dict(reviewed=False),dict(resources_ok=False),dict(valid_until=99),dict(spec='x'),dict(valid_until=10000)):
            self.assertIsNone(self.l.claim({'a':dict(gate(self.a),**change)},now=100))
    def test_no_dependency_release_on_launch(self):
        self.install(); c=self.claim(self.a); self.l.launched('a',c['attempt']); self.assertIsNone(self.claim(self.b,self.c))
    def test_unknown_survives_reopen(self):
        self.install(); c=self.claim(self.a); self.l.uncertain('a',c['attempt'])
        with context_ledger(self.path) as other:
            self.assertEqual(other.snapshot()['a'],'UNKNOWN'); self.assertIsNone(other.claim({'c':gate(self.c)},now=100))
    def test_dependency_pass(self):
        self.install(); finish(self.l,self.claim(self.a)); self.assertEqual(self.claim(self.b)['id'],'b')
    def test_failed_dependency_independent_branch(self):
        self.install(); finish(self.l,self.claim(self.a),'FAIL'); self.assertEqual(self.claim(self.b,self.c)['id'],'c')
    def test_receipt_mismatch(self):
        self.install(); c=self.claim(self.a); self.l.launched('a',c['attempt'])
        r=dict(task='a',attempt=c['attempt'],spec=digest(self.a),outcome='PASS',artifact='d'*64)
        for bad in (dict(r,attempt='other'),dict(r,spec='e'*64),dict(r,outcome='OK'),dict(r,artifact='no')):
            with self.assertRaises(ValueError): self.l.terminal('a',c['attempt'],bad)
        self.assertEqual(self.l.snapshot()['a'],'LAUNCHED')
        self.l.terminal('a',c['attempt'],r)
        with self.assertRaises(ValueError): self.l.verify('a',c['attempt'],dict(receipt=digest(r),artifact='e'*64,independent=True))
        self.assertEqual(self.l.snapshot()['a'],'TERMINAL')
    def test_replay(self):
        self.install(); c=self.claim(self.a); finish(self.l,c)
        with self.assertRaises(ValueError): self.l.launched('a',c['attempt'])
        self.assertIsNone(self.claim(self.a))
    def test_transaction_rollback(self):
        self.install()
        with self.assertRaises(RuntimeError):
            with self.l.tx():
                self.l.db.execute("UPDATE tasks SET state='VERIFIED' WHERE id='a'"); raise RuntimeError('fixture')
        self.assertEqual(self.l.snapshot()['a'],'PENDING')
    def test_two_competing_claims(self):
        self.install(); barrier=threading.Barrier(2)
        def worker():
            with context_ledger(self.path) as l:
                barrier.wait(timeout=5); return l.claim({'a':gate(self.a),'c':gate(self.c)},now=100)
        with concurrent.futures.ThreadPoolExecutor(2) as ex: results=list(ex.map(lambda _:worker(),range(2)))
        self.assertEqual(sum(r is not None for r in results),1)
    def test_backup_restore_no_replay(self):
        self.install(); finish(self.l,self.claim(self.a)); dest=Path(self.tmp.name)/'backup.db'; self.l.backup(dest)
        with context_ledger(dest) as other:
            self.assertEqual(other.snapshot(),self.l.snapshot()); self.assertIsNone(other.claim({'a':gate(self.a)},now=100)); self.assertEqual(other.claim({'b':gate(self.b)},now=100)['id'],'b')
    def test_over_128_tasks(self):
        plan=[task('a'+str(i)) for i in range(160)]; self.l.install_plan(plan)
        for t in plan: finish(self.l,self.claim(t))
        self.assertEqual(list(self.l.snapshot().values()).count('VERIFIED'),160)


class context_ledger:
    def __init__(self,path): self.l=Ledger(path)
    def __enter__(self): return self.l
    def __exit__(self,*args): self.l.close()


if __name__=='__main__': unittest.main(verbosity=2)
