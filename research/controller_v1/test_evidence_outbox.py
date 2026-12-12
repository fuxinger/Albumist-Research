import hashlib
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from controller_core import Ledger, digest
from evidence_outbox import EvidenceLedger, read_artifact, MAX_BYTES


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name); self.path = self.root/'ledger.db'
        self.fd = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY); self.addCleanup(os.close,self.fd)
        self.l = EvidenceLedger(self.path); self.addCleanup(self.l.close)
        self.config = dict(schema='synthetic-controls-config-v1',expected_controls=3)
        self.t = dict(id='a',purpose='fixture',code='a'*64,input='b'*64,config=digest(self.config),deps=[],scope='synthetic-technical-only')
        self.l.install_plan([self.t]); self.c = self.l.claim({'a':dict(spec=digest(self.t),reviewed=True,cost_ok=True,resources_ok=True,valid_until=110)},now=100)
        self.a = self.c['attempt']; self.l.launched('a',self.a)
        self.result = dict(schema='synthetic-controls-v1',task='a',attempt=self.a,spec=digest(self.t),outcome='PASS',controls_passed=3,controls_total=3)

    def store(self,data):
        pin=hashlib.sha256(data).hexdigest(); (self.root/(pin+'.json')).write_bytes(data); return pin

    def terminal(self, data=None, **changes):
        r=dict(self.result,**changes); pin=self.store(json.dumps(r).encode() if data is None else data)
        rec=dict(task='a',attempt=self.a,spec=digest(self.t),outcome=r['outcome'],artifact=pin)
        self.l.terminal('a',self.a,rec); self.ev=dict(receipt=digest(rec),artifact=pin,independent=True); return pin

    def verify(self): return self.l.verify_artifact('a',self.a,self.ev,self.fd,self.config)
    def unchanged(self):
        self.assertEqual(self.l.snapshot()['a'],'TERMINAL'); self.assertEqual(self.l.pending(),[])
    def test_exact_bytes_and_readback(self):
        self.terminal(); key=self.verify(); self.assertEqual(self.l.snapshot()['a'],'VERIFIED')
        [(k,p)] = self.l.pending(); self.assertEqual(k,key)
        self.l.acknowledge(k,p); self.l.acknowledge(k,p); self.assertEqual(self.l.pending(),[])
    def test_missing(self):
        pin=self.terminal(); (self.root/(pin+'.json')).unlink()
        with self.assertRaises(OSError): self.verify()
        self.unchanged()
    def test_tampered(self):
        pin=self.terminal(); (self.root/(pin+'.json')).write_text('{}')
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_symlink(self):
        pin=self.terminal(); p=self.root/(pin+'.json'); p.rename(self.root/'other'); p.symlink_to(self.root/'other')
        with self.assertRaises(OSError): self.verify()
        self.unchanged()
    def test_fifo(self):
        pin=self.terminal(); p=self.root/(pin+'.json'); p.unlink(); os.mkfifo(p)
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_oversize(self):
        self.terminal(b'x'*(MAX_BYTES+1))
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_duplicate_keys(self):
        self.terminal(b'{"schema":"a","schema":"b"}')
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_wrong_attempt(self):
        self.terminal(attempt='foreign')
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_false_pass(self):
        self.terminal(controls_passed=2)
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_boolean_counts(self):
        self.terminal(controls_passed=True)
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_failure_retained(self):
        self.terminal(outcome='FAIL',controls_passed=2); self.verify()
        self.assertEqual(self.l.snapshot()['a'],'FAILED'); self.assertEqual(self.l.pending()[0][1]['state'],'FAILED')
    def test_metadata_only_denied(self):
        self.terminal()
        with self.assertRaises(ValueError): self.l.verify('a',self.a,self.ev)
        self.unchanged()
    def test_atomic_outbox_failure(self):
        self.terminal(); self.l.db.execute("CREATE TRIGGER reject_outbox BEFORE INSERT ON outbox BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.IntegrityError): self.verify()
        self.unchanged()
    def test_restart_and_wrong_ack(self):
        self.terminal(); key=self.verify(); other=EvidenceLedger(self.path); self.addCleanup(other.close)
        [(k,p)]=other.pending(); self.assertEqual(k,key)
        with self.assertRaises(ValueError): other.acknowledge(k,dict(p,state='FAILED'))
        self.assertEqual(other.pending(),[(k,p)]); other.acknowledge(k,p); self.assertEqual(other.pending(),[])
    def test_shortened_suite_denied(self):
        self.terminal(controls_passed=1,controls_total=1)
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_config_swap_denied(self):
        self.terminal(); self.config['expected_controls']=2
        with self.assertRaises(ValueError): self.verify()
        self.unchanged()
    def test_retained_after_source_removed(self):
        pin=self.terminal(); key=self.verify(); (self.root/(pin+'.json')).unlink()
        other=EvidenceLedger(self.path); self.addCleanup(other.close)
        self.assertEqual(hashlib.sha256(other.retained_artifact(key)).hexdigest(),pin)
    def test_legacy_api_denied(self):
        self.terminal(); old=Ledger(self.path); self.addCleanup(old.close)
        with self.assertRaises(sqlite3.IntegrityError): old.verify('a',self.a,self.ev)
        self.unchanged()
    def test_retained_tamper_denied(self):
        self.terminal(); key=self.verify(); self.l.db.execute("UPDATE outbox SET artifact_bytes=? WHERE id=?",(b'bad',key))
        with self.assertRaises(ValueError): self.l.acknowledge(key,self.l.pending()[0][1])
        self.assertEqual(len(self.l.pending()),1)
    def test_replay(self):
        self.terminal(); self.verify()
        with self.assertRaises(ValueError): self.verify()
        self.assertEqual(len(self.l.pending()),1)


if __name__=='__main__': unittest.main(verbosity=2)
