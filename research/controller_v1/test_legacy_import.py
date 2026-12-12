import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from controller_core import digest
from legacy_import import ArchiveLedger, bundle_pin
from proof_ledger import ProofLedger
from test_controller_core import task, gate
from test_verified_controls import KEYS
from test_handover import record, evidence


def documents(n=1):
    h = {'old'+str(i): record() for i in range(n)}
    q = [dict(id=k,commit=r['commit'],blob=r['blob'],path='fixture.py') for k,r in h.items()]
    return {k:json.dumps(v,indent=2).encode() for k,v in dict(local=h,published=dict(schema='albumist-private-receipts-v1',tasks=h),queue=dict(schema='albumist-private-task-v1',tasks=q[:32]),reconciled={k:evidence(r) for k,r in h.items()}).items()}


class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.path=Path(tmp.name)/'archive.db'
        self.l=ArchiveLedger(self.path,KEYS);self.addCleanup(self.l.close);self.docs=documents();self.a=task('a')
    def load(self): return self.l.import_archive(self.docs,bundle_pin(self.docs),quiescent=True)
    def claim(self, ledger=None): return (ledger or self.l).claim({'a':gate(self.a)},now=100)
    def test_exact_bytes_and_idempotent(self):
        m=self.load();self.assertEqual(m,self.load());self.assertEqual(dict(self.l.db.execute('SELECT name,raw FROM legacy_bundle')),self.docs)
        self.assertEqual(self.l.snapshot(),{})
    def test_no_plan_before_archive(self):
        with self.assertRaises(sqlite3.IntegrityError): self.l.install_plan([self.a])
        self.assertEqual(self.l.snapshot(),{})
    def test_historical_id_blocked(self):
        self.load()
        with self.assertRaises(sqlite3.IntegrityError): self.l.install_plan([task('old0')])
        self.assertEqual(self.l.snapshot(),{})
    def test_unknown_quiescence(self):
        with self.assertRaises(ValueError): self.l.import_archive(self.docs,bundle_pin(self.docs))
        self.assertEqual(self.l.db.execute('SELECT COUNT(*) FROM legacy_bundle').fetchone()[0],0)
    def test_bad_pin(self):
        with self.assertRaises(ValueError): self.l.import_archive(self.docs,'0'*64,quiescent=True)
    def test_divergence(self):
        self.docs['local']=b'{}'
        with self.assertRaises(ValueError): self.load()
    def test_import_atomic_failure(self):
        self.l.db.execute("CREATE TRIGGER abort_import BEFORE INSERT ON legacy_ids BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.IntegrityError): self.load()
        self.assertEqual(self.l.db.execute('SELECT COUNT(*) FROM legacy_bundle').fetchone()[0],0)
    def test_frozen_archive(self):
        self.load();self.docs=documents(2)
        with self.assertRaises(ValueError): self.load()
    def test_reopen_and_claim(self):
        self.load();self.l.install_plan([self.a]);other=ArchiveLedger(self.path,KEYS);self.addCleanup(other.close)
        self.assertEqual(self.claim(other)['id'],'a')
    def test_corrupt_archive_bytes(self):
        self.load();self.l.install_plan([self.a]);self.l.db.execute("UPDATE legacy_bundle SET raw=? WHERE name='local'",(b'{}',))
        with self.assertRaises(ValueError): self.claim()
    def test_missing_index(self):
        self.load();self.l.install_plan([self.a]);self.l.db.execute('DELETE FROM legacy_ids')
        with self.assertRaises(ValueError): self.claim()
    def test_old_proof_class_claim_blocked(self):
        self.load();self.l.install_plan([self.a]);old=ProofLedger(self.path,KEYS);self.addCleanup(old.close)
        with self.assertRaises(sqlite3.OperationalError): self.claim(old)
        self.assertEqual(self.l.snapshot()['a'],'PENDING')
    def test_rollback_after_claim_denied(self):
        self.load();self.l.install_plan([self.a]);self.assertTrue(self.l.rollback_status()['old_history_representable']);self.claim()
        self.assertEqual(self.l.rollback_status(),dict(old_history_representable=False,activation_authorized=False))
    def test_over_legacy_capacity(self):
        self.docs=documents(129);self.load();self.assertFalse(self.l.rollback_status()['old_history_representable'])
    def test_existing_proof_plan_rejected(self):
        p=self.path.with_name('old.db');old=ProofLedger(p,KEYS);self.addCleanup(old.close);old.install_plan([self.a])
        with self.assertRaises(ValueError): ArchiveLedger(p,KEYS)
        self.assertEqual(old.snapshot(),{'a':'PENDING'})

if __name__=='__main__': unittest.main()
