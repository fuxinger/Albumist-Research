import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from controller_core import Ledger, digest
from handover import prepare, old_runner_rollback_allowed
from test_controller_core import task, gate, context_ledger


def record():
    return dict(status='SUCCEEDED',commit='a'*40,blob='b'*40,finished_utc='fixture')


def evidence(row):
    return dict(record=digest(row),worker_terminal=True,evidence='c'*64)


class HandoverTests(unittest.TestCase):
    def setUp(self):
        self.history={'a':record()}; self.queue=[dict(id='a',commit='a'*40,blob='b'*40,path='fixture.py')]
        self.e={'a':evidence(self.history['a'])}
    def prepare(self): return prepare(self.history,self.history,self.queue,self.e,quiescent=True)
    def test_quiescence(self):
        with self.assertRaises(ValueError): prepare(self.history,self.history,self.queue,self.e)
    def test_divergence(self):
        with self.assertRaises(ValueError): prepare(self.history,{},self.queue,self.e,quiescent=True)
    def test_pending_queue(self):
        self.queue.append(dict(self.queue[0],id='b'))
        with self.assertRaises(ValueError): self.prepare()
    def test_conflicting_pin(self):
        self.queue[0]['blob']='c'*40
        with self.assertRaises(ValueError): self.prepare()
    def test_launcher_not_terminal(self):
        self.e['a']['worker_terminal']=False
        with self.assertRaises(ValueError): self.prepare()
    def test_unknown(self):
        self.history['a']['status']='STARTED'; self.e['a']=evidence(self.history['a'])
        with self.assertRaises(ValueError): self.prepare()
    def test_rollback_new_work(self):
        frozen=self.prepare(); self.assertTrue(old_runner_rollback_allowed(frozen,self.history,quiescent=True))
        self.history['b']=record(); self.assertFalse(old_runner_rollback_allowed(frozen,self.history,quiescent=True))
    def test_rollback_changed_record(self):
        frozen=self.prepare(); self.history['a']['finished_utc']='changed'
        self.assertFalse(old_runner_rollback_allowed(frozen,self.history,quiescent=True))
    def test_rollback_capacity(self):
        history={'a'+str(i):record() for i in range(129)}
        frozen=prepare(history,history,[],{k:evidence(v) for k,v in history.items()},quiescent=True)
        self.assertFalse(old_runner_rollback_allowed(frozen,history,quiescent=True))
    def test_hard_exit_after_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'ledger.db'
            with context_ledger(path) as l: l.install_plan([task('a')])
            program="import os,sys; from controller_core import Ledger; from test_controller_core import task,gate; l=Ledger(sys.argv[1]); assert l.claim({'a':gate(task('a'))},now=100); os._exit(47)"
            p=subprocess.run([sys.executable,'-c',program,str(path)],timeout=10)
            self.assertEqual(p.returncode,47)
            with context_ledger(path) as l:
                self.assertEqual(l.snapshot()['a'],'CLAIMED'); self.assertIsNone(l.claim({'a':gate(task('a'))},now=100))
    def test_hard_exit_before_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'ledger.db'
            with context_ledger(path) as l: l.install_plan([task('a')])
            program="import os,sys; from controller_core import Ledger; l=Ledger(sys.argv[1]); l.db.execute('BEGIN IMMEDIATE'); l.db.execute(\"UPDATE tasks SET state='CLAIMED' WHERE id='a'\"); os._exit(48)"
            p=subprocess.run([sys.executable,'-c',program,str(path)],timeout=10)
            self.assertEqual(p.returncode,48)
            with context_ledger(path) as l:
                self.assertEqual(l.snapshot()['a'],'PENDING'); self.assertIsNotNone(l.claim({'a':gate(task('a'))},now=100))


if __name__=='__main__': unittest.main(verbosity=2)
