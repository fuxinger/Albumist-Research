"""Offline consolidation of completed prototype journals, never a live migration."""
import contextlib
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path
from controller_core import canonical, digest, require, validate_plan, HEX
from legacy_import import ArchiveLedger

MAX_SNAPSHOT = 8 * 1024 * 1024
BASE = {'meta', 'tasks', 'events'}


def identity(spec):
    return digest({k: spec[k] for k in ('purpose','code','input','config','scope')})


def snapshot_bytes(db):
    """Portable committed SQLite backup; bounded, no live-source modification."""
    require(not db.in_transaction, 'active transaction')
    with tempfile.TemporaryDirectory(prefix='albumist-snapshot-') as tmp:
        path = Path(tmp) / 'snapshot.db'
        with contextlib.closing(sqlite3.connect(path)) as target:
            page_size = db.execute('PRAGMA page_size').fetchone()[0]
            require(page_size * db.execute('PRAGMA page_count').fetchone()[0] <= MAX_SNAPSHOT, 'snapshot bounds')
            def progress(status, remaining, total):
                require(total * page_size <= MAX_SNAPSHOT, 'snapshot bounds')
                require(status not in (5, 6), 'snapshot busy')
            db.backup(target, pages=64, progress=progress)
            target.execute('PRAGMA journal_mode=DELETE').fetchone()
        require(0 < path.stat().st_size <= MAX_SNAPSHOT, 'snapshot bounds')
        return path.read_bytes()


@contextlib.contextmanager
def source_connection(raw):
    """Portable read-only SQLite snapshot, isolated from the live journal."""
    require(type(raw) is bytes and 100 <= len(raw) <= MAX_SNAPSHOT, 'snapshot bounds')
    require(raw[:16] == b'SQLite format 3\x00' and raw[18:20] == b'\x01\x01', 'standalone snapshot format')
    with tempfile.TemporaryDirectory(prefix='albumist-source-') as tmp:
        path = Path(tmp) / 'source.db'
        path.write_bytes(raw)
        with contextlib.closing(sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1', uri=True)) as db:
            db.execute('PRAGMA trusted_schema=OFF')
            require(db.execute('PRAGMA trusted_schema').fetchone() == (0,), 'trusted schema control unavailable')
            db.execute('PRAGMA query_only=ON')
            require(db.execute('PRAGMA query_only').fetchone() == (1,), 'read-only control unavailable')
            yield db


def inspect_source(raw):
    with source_connection(raw) as db:
        require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)], 'source integrity')
        require(not db.execute('PRAGMA foreign_key_check').fetchall(), 'source references')
        tables = {n for (n,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        require(not db.execute("SELECT 1 FROM sqlite_master WHERE type='view' OR (type='table' AND upper(sql) LIKE 'CREATE VIRTUAL TABLE%')").fetchone(), 'unsupported schema objects')
        modes = {frozenset(BASE):'core',frozenset(BASE|{'outbox'}):'outbox',frozenset(BASE|{'proof_bundles'}):'proof'}
        require(frozenset(tables) in modes, 'unsupported source schema')
        mode = modes[frozenset(tables)]
        rows = db.execute('SELECT id,spec,state,attempt,receipt,evidence FROM tasks ORDER BY id').fetchall()
        require(0 < len(rows) <= 10000, 'source task count')
        by = validate_plan([json.loads(r[1]) for r in rows])
        require([r[0] for r in rows]==sorted(by), 'source task identity')
        require(db.execute("SELECT value FROM meta WHERE key='plan'").fetchone()==(digest([by[k] for k in sorted(by)]),), 'source plan pin')
        if mode=='proof':
            require(db.execute("SELECT value FROM meta WHERE key='proof_mode'").fetchone()==('fixture-v1',), 'proof schema version')
        for k, _, state, attempt, receipt, evidence in rows:
            require(state in ('VERIFIED','FAILED') and type(attempt) is str and receipt and evidence, 'unresolved source task')
            rec = json.loads(receipt)
            require(rec['task']==k and rec['attempt']==attempt and rec['spec']==digest(by[k]), 'source receipt identity')
            require(rec['outcome']==('PASS' if state=='VERIFIED' else 'FAIL'), 'source outcome')
            if mode != 'core':
                table, col = ('outbox','artifact_bytes') if mode=='outbox' else ('proof_bundles','artifact')
                art = db.execute(f'SELECT {col} FROM {table} WHERE task=?',(k,)).fetchone()
                require(art is not None and type(art[0]) is bytes and hashlib.sha256(art[0]).hexdigest()==rec['artifact'], 'source artifact integrity')
            if mode=='outbox':
                publication=db.execute('SELECT id,payload,ack FROM outbox WHERE task=?',(k,)).fetchone()
                require(publication is not None and publication[0]==publication[2]==digest(json.loads(publication[1])), 'unacknowledged historical publication')
                payload=json.loads(publication[1])
                require(payload['task']==k and payload['attempt']==attempt and payload['artifact']==rec['artifact'] and payload['receipt']==digest(rec) and payload['state']==state, 'publication binding')
        return {'mode':mode,'ids':sorted(by),'identities':sorted(identity(t) for t in by.values()),'sha256':hashlib.sha256(raw).hexdigest()}


def inspect_sources(sources):
    require(type(sources) is list and 0 < len(sources) <= 3, 'source count')
    manifests = sorted([inspect_source(raw) for raw in sources],key=lambda m:m['sha256'])
    for key in ('sha256','ids','identities'):
        values = [m[key] for m in manifests] if key=='sha256' else [v for m in manifests for v in m[key]]
        require(len(values)==len(set(values)), 'duplicate historical '+key)
    return manifests


class UnifiedLedger(ArchiveLedger):
    """One fresh ledger, historical evidence retained but never promoted."""
    def __init__(self,path,keys,*,legacy_pin,sources_pin):
        require(all(type(p) is str and HEX.fullmatch(p) for p in (legacy_pin,sources_pin)), 'external pins')
        self.legacy_pin,self.sources_pin=legacy_pin,sources_pin
        super().__init__(path,keys)
        self.db.create_function('albumist_unified_mode',0,lambda:1)
        self.db.create_function('albumist_identity',1,lambda raw:identity(json.loads(raw)))
        try:
            with self.tx():
                mode=self.db.execute("SELECT value FROM meta WHERE key='unified_mode'").fetchone()
                if mode is None:
                    require(not self.db.execute('SELECT 1 FROM tasks LIMIT 1').fetchone(), 'populated target')
                    self.db.execute("INSERT INTO meta VALUES ('unified_mode','v1')")
                else: require(mode[0]=='v1', 'unified version')
                self.db.execute('CREATE TABLE IF NOT EXISTS historical_snapshots(pin TEXT PRIMARY KEY, raw BLOB NOT NULL)')
                self.db.execute('CREATE TABLE IF NOT EXISTS historical_index(id TEXT PRIMARY KEY, identity TEXT UNIQUE NOT NULL)')
                self.db.execute('''CREATE TRIGGER IF NOT EXISTS unified_insert_guard BEFORE INSERT ON tasks
                    BEGIN SELECT CASE WHEN albumist_unified_mode()!=1 OR NOT EXISTS
                    (SELECT 1 FROM meta WHERE key='sources_pin') OR EXISTS
                    (SELECT 1 FROM historical_index WHERE id=NEW.id OR identity=albumist_identity(NEW.spec))
                    THEN RAISE(ABORT,'historical replay guard') END; END''')
                self.db.execute('''CREATE TRIGGER IF NOT EXISTS unified_claim_guard BEFORE UPDATE OF state ON tasks
                    WHEN NEW.state='CLAIMED' BEGIN SELECT CASE WHEN albumist_unified_mode()!=1
                    THEN RAISE(ABORT,'unified mode required') END; END''')
                if self.db.execute("SELECT 1 FROM meta WHERE key='sources_pin'").fetchone(): self.check_history()
        except BaseException:
            self.close(); raise

    def import_archive(self,documents,expected_pin,*,quiescent=False):
        require(expected_pin==self.legacy_pin,'external legacy pin')
        return super().import_archive(documents,expected_pin,quiescent=quiescent)

    def import_sources(self,sources,*,quiescent=False):
        require(quiescent is True,'source quiescence required')
        manifests=inspect_sources(sources)
        require(digest(manifests)==self.sources_pin,'external source pin')
        with self.tx():
            require(super().check_archive()==self.legacy_pin,'external legacy pin')
            if self.db.execute("SELECT 1 FROM meta WHERE key='sources_pin'").fetchone():
                self.check_history(); return manifests
            require(not self.db.execute('SELECT 1 FROM tasks LIMIT 1').fetchone(),'target already populated')
            for raw in sources:
                m=inspect_source(raw)
                self.db.execute('INSERT INTO historical_snapshots VALUES (?,?)',(m['sha256'],raw))
                # Store IDs and semantic identities independently; never infer pairing from sorted lists.
                with source_connection(raw) as db:
                    pairs=[(k,identity(json.loads(s))) for k,s in db.execute('SELECT id,spec FROM tasks')]
                self.db.executemany('INSERT INTO historical_index VALUES (?,?)',pairs)
            self.db.execute("INSERT INTO meta VALUES ('sources_pin',?)",(self.sources_pin,))
            self.check_history()
        return manifests

    def check_history(self):
        require(self.db.in_transaction,'history check transaction')
        require(super().check_archive()==self.legacy_pin,'external legacy pin')
        require(self.db.execute("SELECT value FROM meta WHERE key='sources_pin'").fetchone()==(self.sources_pin,),'external source pin')
        rows=self.db.execute('SELECT pin,raw FROM historical_snapshots').fetchall()
        require(all(hashlib.sha256(raw).hexdigest()==p for p,raw in rows),'historical snapshot index')
        manifests=inspect_sources([raw for _,raw in rows])
        require(digest(manifests)==self.sources_pin,'historical snapshot pin')
        expected=[]
        for _,raw in rows:
            with source_connection(raw) as db:
                expected.extend((k,identity(json.loads(s))) for k,s in db.execute('SELECT id,spec FROM tasks'))
        require(self.db.execute('SELECT id,identity FROM historical_index ORDER BY id').fetchall()==sorted(expected),'historical replay index')
        require(not self.db.execute('SELECT 1 FROM historical_index JOIN legacy_ids USING(id) LIMIT 1').fetchone(),'legacy/prototype ID collision')
        for k,raw in self.db.execute('SELECT id,spec FROM tasks'):
            require(not self.db.execute('SELECT 1 FROM historical_index WHERE id=? OR identity=?',(k,identity(json.loads(raw)))).fetchone(),'historical task reused')
        return self.sources_pin

    def check_plan(self):
        self.check_history()
        return super().check_plan()

    def rollback_status(self):
        return {'old_history_representable':False,'activation_authorized':False}
