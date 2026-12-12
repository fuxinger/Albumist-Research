import sqlite3
import tempfile
import unittest
from pathlib import Path
from controller_core import Ledger, digest
from proof_ledger import ProofLedger
from test_verified_controls import KEYS, signed
from verified_controls import encode, pin, sha


class LedgerTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'ledger.db'; self.l=ProofLedger(self.path,KEYS); self.addCleanup(self.l.close)
        self.config=dict(schema='synthetic-control-ids-v1',controls=['first','second'])
        self.a=dict(id='a',purpose='fixture-a',code='a'*64,input='b'*64,config=pin(self.config),deps=[],scope='synthetic-technical-only')
        self.b=dict(self.a,id='b',purpose='fixture-b',deps=['a'])
        self.c=dict(self.a,id='c',purpose='fixture-c')
        self.l.install_plan([self.a,self.b,self.c])
    def claim(self,*tasks,ledger=None):
        return (ledger or self.l).claim({t['id']:dict(spec=digest(t),reviewed=True,cost_ok=True,resources_ok=True,valid_until=110) for t in tasks},now=100)
    def terminal(self, outcome='PASS'):
        c=self.claim(self.a); self.attempt=c['attempt']; self.l.launched('a',self.attempt)
        ident=dict(task='a',attempt=self.attempt,spec=pin(self.a))
        raw=encode(dict(ident,schema='synthetic-control-results-v1',controls=[dict(id='first',outcome='PASS'),dict(id='second',outcome=outcome)]))
        w=signed('worker',dict(ident,artifact=sha(raw),outcome=outcome)); r=signed('reviewer',dict(ident,worker=pin(w),artifact=sha(raw),decision='ACCEPT'))
        p=signed('publisher',dict(ident,worker=pin(w),reviewer=pin(r),artifact=sha(raw),status='READBACK_MATCH'))
        self.l.terminal('a',self.attempt,w['body']); self.bundle=[self.config,raw,w,r,p]
    def complete(self,outcome='PASS'):
        self.terminal(outcome); self.l.verify_bundle('a',self.attempt,*self.bundle)
    def test_release_after_full_proof(self):
        self.terminal(); self.assertIsNone(self.claim(self.b)); self.l.verify_bundle('a',self.attempt,*self.bundle); self.assertEqual(self.claim(self.b)['id'],'b')
    def test_bad_publication_blocks(self):
        self.terminal(); self.bundle[-1]['mac']='0'*64
        with self.assertRaises(ValueError): self.l.verify_bundle('a',self.attempt,*self.bundle)
        self.assertEqual(self.l.snapshot()['a'],'TERMINAL'); self.assertIsNone(self.claim(self.b))
    def test_reopen_and_tamper(self):
        self.complete(); other=ProofLedger(self.path,KEYS); self.addCleanup(other.close)
        other.db.execute("UPDATE proof_bundles SET artifact=? WHERE task='a'",(b'bad',))
        self.assertIsNone(self.claim(self.b,ledger=other)); self.assertEqual(self.claim(self.b,self.c,ledger=other)['id'],'c')
    def test_reopen_valid(self):
        self.complete(); other=ProofLedger(self.path,KEYS); self.addCleanup(other.close)
        self.assertEqual(self.claim(self.b,ledger=other)['id'],'b')
    def test_failure_does_not_release(self):
        self.complete('FAIL'); self.assertEqual(self.l.snapshot()['a'],'FAILED'); self.assertEqual(self.claim(self.b,self.c)['id'],'c')
    def test_old_class_claim_denied(self):
        self.complete(); old=Ledger(self.path); self.addCleanup(old.close)
        with self.assertRaises(sqlite3.OperationalError): self.claim(self.b,ledger=old)
        self.assertEqual(self.l.snapshot()['b'],'PENDING')
    def test_legacy_migration_denied(self):
        path=self.path.with_name('legacy.db'); old=Ledger(path); self.addCleanup(old.close); old.install_plan([self.a])
        with self.assertRaises(ValueError): ProofLedger(path,KEYS)
    def test_bundle_failure_atomic(self):
        self.terminal(); self.l.db.execute("CREATE TRIGGER fail_proof BEFORE INSERT ON proof_bundles BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.IntegrityError): self.l.verify_bundle('a',self.attempt,*self.bundle)
        self.assertEqual(self.l.snapshot()['a'],'TERMINAL'); self.assertEqual(self.l.db.execute('SELECT COUNT(*) FROM proof_bundles').fetchone()[0],0)


if __name__=='__main__': unittest.main()
