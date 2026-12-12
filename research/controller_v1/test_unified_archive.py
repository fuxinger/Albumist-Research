import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from controller_core import Ledger,digest
from evidence_outbox import EvidenceLedger
from legacy_import import bundle_pin,ArchiveLedger
from proof_ledger import ProofLedger
from test_controller_core import task,gate,finish
from test_legacy_import import documents
from test_verified_controls import KEYS,signed
from unified_archive import snapshot_bytes, UnifiedLedger,inspect_sources,inspect_source
from verified_controls import encode,pin,sha


class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.p=Path(tmp.name)
        self.docs=documents();self.lp=bundle_pin(self.docs)
        self.core=Ledger(self.p/'core.db');self.addCleanup(self.core.close)
        self.old=task('prior');self.core.install_plan([self.old]);finish(self.core,self.core.claim({'prior':gate(self.old)},now=100))
        self.sources=[snapshot_bytes(self.core.db)];self.sp=digest(inspect_sources(self.sources));self.new=task('new')
    def target(self,**kw):
        params=dict(legacy_pin=self.lp,sources_pin=self.sp);params.update(kw)
        l=UnifiedLedger(self.p/'unified.db',KEYS,**params);self.addCleanup(l.close);return l
    def load(self):
        l=self.target();l.import_archive(self.docs,self.lp,quiescent=True);l.import_sources(self.sources,quiescent=True);return l
    def test_exact_snapshot_and_no_promotion(self):
        l=self.load();self.assertEqual(l.snapshot(),{});self.assertEqual(l.db.execute('SELECT raw FROM historical_snapshots').fetchone()[0],self.sources[0]);self.assertEqual(self.core.snapshot(),{'prior':'VERIFIED'})
    def test_duplicate_import(self):
        l=self.load();self.assertEqual(l.import_sources(self.sources,quiescent=True),inspect_sources(self.sources));self.assertEqual(l.db.execute('SELECT COUNT(*) FROM historical_snapshots').fetchone()[0],1)
    def test_same_id_denied(self):
        l=self.load()
        with self.assertRaises(sqlite3.IntegrityError):l.install_plan([dict(self.old,purpose='changed')])
    def test_same_semantic_identity_denied(self):
        l=self.load()
        with self.assertRaises(sqlite3.IntegrityError):l.install_plan([dict(self.old,id='renamed')])
    def test_new_work_and_reopen(self):
        l=self.load();l.install_plan([self.new]);other=self.target();self.assertEqual(other.claim({'new':gate(self.new)},now=100)['id'],'new')
        self.assertFalse(other.rollback_status()['activation_authorized'])
    def test_wrong_external_pin(self):
        self.load()
        with self.assertRaises(ValueError):self.target(sources_pin='0'*64)
    def test_tampered_snapshot_blocks(self):
        l=self.load();l.install_plan([self.new]);l.db.execute('UPDATE historical_snapshots SET raw=?',(b'bad',))
        with self.assertRaises(ValueError):l.claim({'new':gate(self.new)},now=100)
    def test_missing_index_blocks(self):
        l=self.load();l.install_plan([self.new]);l.db.execute('DELETE FROM historical_index')
        with self.assertRaises(ValueError):l.claim({'new':gate(self.new)},now=100)
    def test_unknown_source_blocks(self):
        self.core.db.execute("UPDATE tasks SET state='UNKNOWN'")
        with self.assertRaises(ValueError):inspect_source(snapshot_bytes(self.core.db))
    def test_duplicate_sources_blocks(self):
        with self.assertRaises(ValueError):inspect_sources(self.sources*2)
    def test_unreconciled_import_blocks(self):
        l=self.target();l.import_archive(self.docs,self.lp,quiescent=True)
        with self.assertRaises(ValueError):l.import_sources(self.sources)
    def test_old_class_claim_denied(self):
        l=self.load();l.install_plan([self.new]);old=ArchiveLedger(self.p/'unified.db',KEYS);self.addCleanup(old.close)
        with self.assertRaises(sqlite3.OperationalError):old.claim({'new':gate(self.new)},now=100)
    def test_atomic_import_failure(self):
        l=self.target();l.import_archive(self.docs,self.lp,quiescent=True)
        l.db.execute("CREATE TRIGGER reject_index BEFORE INSERT ON historical_index BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.IntegrityError):l.import_sources(self.sources,quiescent=True)
        self.assertEqual(l.db.execute('SELECT COUNT(*) FROM historical_snapshots').fetchone()[0],0)
        self.assertIsNone(l.db.execute("SELECT value FROM meta WHERE key='sources_pin'").fetchone())
    def test_three_schema_migration(self):
        import os
        config=dict(schema='synthetic-controls-config-v1',expected_controls=1)
        e=EvidenceLedger(self.p/'outbox.db');self.addCleanup(e.close);t=dict(task('out'),config=digest(config));e.install_plan([t]);c=e.claim({'out':gate(t)},now=100);a=c['attempt'];e.launched('out',a)
        result=dict(schema='synthetic-controls-v1',task='out',attempt=a,spec=digest(t),outcome='PASS',controls_passed=1,controls_total=1);raw=encode(result);art=sha(raw);(self.p/(art+'.json')).write_bytes(raw)
        rec=dict(task='out',attempt=a,spec=digest(t),outcome='PASS',artifact=art);e.terminal('out',a,rec);fd=os.open(self.p,os.O_RDONLY|os.O_DIRECTORY)
        try:e.verify_artifact('out',a,dict(receipt=digest(rec),artifact=art,independent=True),fd,config)
        finally:os.close(fd)
        with self.assertRaises(ValueError):inspect_source(snapshot_bytes(e.db))
        [(key,payload)]=e.pending();e.acknowledge(key,payload)
        config=dict(schema='synthetic-control-ids-v1',controls=['first']);p=ProofLedger(self.p/'proof.db',KEYS);self.addCleanup(p.close);t=dict(task('proof'),config=pin(config));p.install_plan([t]);c=p.claim({'proof':gate(t)},now=100);a=c['attempt'];p.launched('proof',a)
        ident=dict(task='proof',attempt=a,spec=pin(t));raw=encode(dict(ident,schema='synthetic-control-results-v1',controls=[dict(id='first',outcome='PASS')]))
        w=signed('worker',dict(ident,artifact=sha(raw),outcome='PASS'));r=signed('reviewer',dict(ident,worker=pin(w),artifact=sha(raw),decision='ACCEPT'));pub=signed('publisher',dict(ident,worker=pin(w),reviewer=pin(r),artifact=sha(raw),status='READBACK_MATCH'))
        p.terminal('proof',a,w['body']);p.verify_bundle('proof',a,config,raw,w,r,pub)
        self.sources.extend([snapshot_bytes(e.db),snapshot_bytes(p.db)]);m=inspect_sources(self.sources);self.sp=digest(m);l=self.load();self.assertEqual({x['mode'] for x in m},{'core','outbox','proof'});self.assertEqual(l.db.execute('SELECT COUNT(*) FROM historical_index').fetchone()[0],3);self.assertEqual(l.snapshot(),{})
        self.assertEqual({r[0] for r in l.db.execute('SELECT raw FROM historical_snapshots')},set(self.sources))

if __name__=='__main__':unittest.main()
