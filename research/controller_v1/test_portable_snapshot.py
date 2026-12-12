import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path
from controller_core import Ledger
from release_policy import file_digest
from unified_archive import snapshot_bytes, source_connection, inspect_source, MAX_SNAPSHOT
from test_controller_core import task, gate, finish


class PortableTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.l = Ledger(self.path / 'source.db')
        self.addCleanup(self.l.close)
        t = task('a')
        self.l.install_plan([t])
        finish(self.l, self.l.claim({'a': gate(t)}, now=100))

    def test_digest_multiple_chunks(self):
        p = self.path / 'digest'
        data = b'x' * (2 * 1024 * 1024 + 17)
        p.write_bytes(data)
        self.assertEqual(file_digest(p), hashlib.sha256(data).hexdigest())

    def test_snapshot_read_only(self):
        raw = snapshot_bytes(self.l.db)
        with source_connection(raw) as db:
            self.assertEqual(db.execute('SELECT state FROM tasks').fetchone(), ('VERIFIED',))
            with self.assertRaises(sqlite3.OperationalError):
                db.execute('DELETE FROM tasks')
        self.assertEqual(inspect_source(raw)['sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(self.l.snapshot(), {'a': 'VERIFIED'})

    def test_active_transaction(self):
        with self.l.tx():
            with self.assertRaises(ValueError):
                snapshot_bytes(self.l.db)

    def test_wal_source(self):
        self.assertEqual(self.l.db.execute('PRAGMA journal_mode=WAL').fetchone(), ('wal',))
        self.l.db.execute("UPDATE tasks SET state='UNKNOWN'")
        raw = snapshot_bytes(self.l.db)
        self.assertEqual(raw[18:20], b'\x01\x01')
        with source_connection(raw) as db:
            self.assertEqual(db.execute('SELECT state FROM tasks').fetchone(), ('UNKNOWN',))
        self.assertEqual(self.l.db.execute('PRAGMA journal_mode').fetchone(), ('wal',))

    def test_bad_header(self):
        for raw in (b'x' * 100, b'x', b'x' * (MAX_SNAPSHOT + 1)):
            with self.assertRaises(ValueError):
                with source_connection(raw):
                    self.fail('unexpected open')

    def test_wal_header_denied(self):
        raw = bytearray(snapshot_bytes(self.l.db))
        raw[18:20] = b'\x02\x02'
        with self.assertRaises(ValueError):
            with source_connection(bytes(raw)):
                self.fail('unexpected open')


if __name__ == '__main__':
    unittest.main()
