"""Offline, non-destructive legacy archive into a fresh proof ledger.
No live migration, provider calls, execution or scientific acceptance.
"""
import hashlib
import json
from controller_core import canonical, digest, require
from handover import prepare
from proof_ledger import ProofLedger
from oracle_receipt_adapter import decode

NAMES = ('local', 'published', 'queue', 'reconciled')


def bundle_pin(documents):
    require(type(documents) is dict and set(documents) == set(NAMES), 'archive documents')
    return digest({k: hashlib.sha256(documents[k]).hexdigest() for k in NAMES})


def inspect_bundle(documents, expected_pin, *, quiescent=False):
    require(type(documents) is dict and set(documents) == set(NAMES), 'archive documents')
    values = {k: decode(documents[k]) for k in NAMES}
    require(bundle_pin(documents) == expected_pin, 'archive pin mismatch')
    published, queue = values['published'], values['queue']
    require(type(published) is dict and set(published) == {'schema','tasks'} and published['schema'] == 'albumist-private-receipts-v1', 'published schema')
    require(type(queue) is dict and set(queue) == {'schema','tasks'} and queue['schema'] == 'albumist-private-task-v1', 'queue schema')
    manifest = prepare(values['local'], published['tasks'], queue['tasks'], values['reconciled'], quiescent=quiescent)
    return manifest


class ArchiveLedger(ProofLedger):
    """Fresh schema only. All historical IDs reserved; no old success promoted."""
    def __init__(self, path, keys):
        super().__init__(path, keys)
        self.db.create_function('albumist_archive_mode', 0, lambda: 1)
        try:
            with self.tx():
                mode = self.db.execute("SELECT value FROM meta WHERE key='archive_mode'").fetchone()
                if mode is None:
                    require(not self.db.execute('SELECT 1 FROM tasks LIMIT 1').fetchone(), 'existing proof ledger migration required')
                    self.db.execute("INSERT INTO meta VALUES ('archive_mode','legacy-v1')")
                else:
                    require(mode[0] == 'legacy-v1', 'archive version')
                self.db.execute('CREATE TABLE IF NOT EXISTS legacy_bundle(name TEXT PRIMARY KEY, raw BLOB NOT NULL)')
                self.db.execute('CREATE TABLE IF NOT EXISTS legacy_ids(id TEXT PRIMARY KEY)')
                self.db.execute('''CREATE TRIGGER IF NOT EXISTS archive_insert_guard BEFORE INSERT ON tasks
                    BEGIN SELECT CASE WHEN albumist_archive_mode()!=1 OR NOT EXISTS
                    (SELECT 1 FROM meta WHERE key='legacy_pin') OR EXISTS
                    (SELECT 1 FROM legacy_ids WHERE id=NEW.id) THEN RAISE(ABORT,'legacy archive guard') END; END''')
                self.db.execute('''CREATE TRIGGER IF NOT EXISTS archive_claim_guard BEFORE UPDATE OF state ON tasks
                    WHEN NEW.state='CLAIMED' BEGIN SELECT CASE WHEN albumist_archive_mode()!=1
                    THEN RAISE(ABORT,'archive mode required') END; END''')
        except BaseException:
            self.close()
            raise

    def import_archive(self, documents, expected_pin, *, quiescent=False):
        manifest = inspect_bundle(documents, expected_pin, quiescent=quiescent)
        with self.tx():
            previous = self.db.execute("SELECT value FROM meta WHERE key='legacy_pin'").fetchone()
            if previous:
                require(previous[0] == expected_pin, 'archive already frozen')
                self.check_archive()
                return manifest
            require(not self.db.execute('SELECT 1 FROM tasks LIMIT 1').fetchone(), 'archive before plan')
            for k in NAMES:
                self.db.execute('INSERT INTO legacy_bundle VALUES (?,?)', (k, documents[k]))
            self.db.executemany('INSERT INTO legacy_ids VALUES (?)', [(k,) for k in manifest['legacy_ids']])
            self.db.execute("INSERT INTO meta VALUES ('legacy_pin',?)", (expected_pin,))
            self.db.execute("INSERT INTO meta VALUES ('legacy_manifest',?)", (canonical(manifest),))
            self.check_archive()
        return manifest

    def check_archive(self):
        require(self.db.in_transaction, 'archive check requires transaction')
        row = self.db.execute("SELECT value FROM meta WHERE key='legacy_pin'").fetchone()
        require(row is not None, 'archive not imported')
        docs = dict(self.db.execute('SELECT name,raw FROM legacy_bundle'))
        manifest = inspect_bundle(docs, row[0], quiescent=True)
        saved = self.db.execute("SELECT value FROM meta WHERE key='legacy_manifest'").fetchone()
        require(saved is not None and json.loads(saved[0]) == manifest, 'archive manifest mismatch')
        require([r[0] for r in self.db.execute('SELECT id FROM legacy_ids ORDER BY id')] == manifest['legacy_ids'], 'archive index mismatch')
        require(not self.db.execute('SELECT 1 FROM tasks JOIN legacy_ids USING(id) LIMIT 1').fetchone(), 'historical ID reused')
        return row[0]

    def check_plan(self):
        self.check_archive()
        return super().check_plan()

    def rollback_status(self):
        """Conservative advisory only; never restores the old runner."""
        with self.tx():
            self.check_archive()
            progressed = self.db.execute("SELECT 1 FROM tasks WHERE state!='PENDING' OR attempt IS NOT NULL LIMIT 1").fetchone()
            count = self.db.execute('SELECT COUNT(*) FROM legacy_ids').fetchone()[0]
            return {'old_history_representable': not progressed and count <= 128,
                    'activation_authorized': False}
