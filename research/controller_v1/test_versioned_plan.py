import sqlite3
import tempfile
import unittest
from pathlib import Path
from controller_core import Ledger, canonical, digest
from legacy_import import bundle_pin
from unified_archive import snapshot_bytes, UnifiedLedger, inspect_sources
from versioned_plan import VersionedLedger, plan_pin
from test_controller_core import task, gate, finish
from test_legacy_import import documents
from test_verified_controls import KEYS


class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.p=Path(tmp.name)
        self.docs=documents();self.lp=bundle_pin(self.docs)
        src=Ledger(self.p/'source.db');self.addCleanup(src.close);old=task('prior');src.install_plan([old]);finish(src,src.claim({'prior':gate(old)},now=100))
        self.sources=[snapshot_bytes(src.db)];self.sp=digest(inspect_sources(self.sources))
        self.a=task('a');self.b=task('b',['a']);self.plan=[self.a];self.next=[self.a,self.b];self.path=self.p/'target.db'
        self.l=self.open(plan_pin(self.plan));self.l.import_archive(self.docs,self.lp,quiescent=True);self.l.import_sources(self.sources,quiescent=True);self.l.install_plan(self.plan)
    def open(self,pin):
        l=VersionedLedger(self.path,KEYS,legacy_pin=self.lp,sources_pin=self.sp,expected_plan=pin);self.addCleanup(l.close);return l
    def extend(self,plan=None):
        plan=self.next if plan is None else plan
        return self.l.extend_plan(plan,approved_next_pin=plan_pin(plan))
    def test_append_and_reopen(self):
        pin=self.extend();self.assertEqual(self.l.snapshot(),{'a':'PENDING','b':'PENDING'});self.assertEqual(self.open(pin).snapshot(),self.l.snapshot())
    def test_old_external_pin_denied(self):
        self.extend()
        with self.assertRaises(ValueError):self.open(plan_pin(self.plan))
    def test_existing_connection_stale(self):
        other=self.open(plan_pin(self.plan));self.extend()
        with self.assertRaises(ValueError):other.claim({'a':gate(self.a)},now=100)
    def test_wrong_approved_pin(self):
        with self.assertRaises(ValueError):self.l.extend_plan(self.next,approved_next_pin='0'*64)
    def test_changed_task_denied(self):
        with self.assertRaises(ValueError):self.extend([dict(self.a,purpose='changed'),self.b])
    def test_active_claim_denied(self):
        self.l.claim({'a':gate(self.a)},now=100)
        with self.assertRaises(ValueError):self.extend()
    def test_legacy_replay_denied(self):
        with self.assertRaises(sqlite3.IntegrityError):self.extend([self.a,task('prior')])
        self.assertEqual(self.l.expected_plan,plan_pin(self.plan));self.assertEqual(self.l.snapshot(),{'a':'PENDING'})
    def test_joint_plan_and_digest_tamper(self):
        bad=dict(self.a,purpose='changed');self.l.db.execute('UPDATE tasks SET spec=? WHERE id=?',(canonical(bad),'a'));self.l.db.execute("UPDATE meta SET value=? WHERE key='plan'",(plan_pin([bad]),))
        with self.assertRaises(ValueError):self.l.claim({'a':gate(bad)},now=100)
    def test_history_tamper(self):
        self.extend();self.l.db.execute('UPDATE plan_versions SET parent=NULL WHERE seq=2')
        with self.assertRaises(ValueError):self.l.claim({'a':gate(self.a)},now=100)
    def test_old_class_claim_denied(self):
        old=UnifiedLedger(self.path,KEYS,legacy_pin=self.lp,sources_pin=self.sp);self.addCleanup(old.close)
        with self.assertRaises(sqlite3.OperationalError):old.claim({'a':gate(self.a)},now=100)
    def test_failed_version_insert_rolls_back(self):
        self.l.db.execute("CREATE TRIGGER reject_version BEFORE INSERT ON plan_versions BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.IntegrityError):self.extend()
        self.assertEqual(self.l.snapshot(),{'a':'PENDING'});self.assertEqual(self.l.expected_plan,plan_pin(self.plan))
    def test_dependency_remains_blocked(self):
        self.extend();self.assertIsNone(self.l.claim({'b':gate(self.b)},now=100))

if __name__=='__main__':unittest.main()
