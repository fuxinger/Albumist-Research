"""Synthetic SQLite receipt lifecycle controls; not a deployed review service."""
import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path


SCHEMA = """CREATE TABLE IF NOT EXISTS receipts (
    reviewer TEXT NOT NULL, packet TEXT NOT NULL, protocol TEXT NOT NULL,
    digest TEXT NOT NULL, payload TEXT NOT NULL,
    PRIMARY KEY (reviewer, packet, protocol))"""


def open_ledger(path):
    db = sqlite3.connect(path, timeout=5)
    db.execute(SCHEMA)
    db.commit()
    return db


def record(db, reviewer, packet, protocol, answers):
    # Inputs are assumed already authenticated and validated upstream.
    payload = json.dumps([reviewer, packet, protocol, answers],
                         sort_keys=True, separators=(",", ":"), allow_nan=False)
    digest = hashlib.sha256(payload.encode()).hexdigest()
    with db:
        db.execute("INSERT INTO receipts VALUES (?, ?, ?, ?, ?)",
                   (reviewer, packet, protocol, digest, payload))
    return digest


def verified_receipt(db, reviewer, packet, protocol):
    row = db.execute("SELECT digest, payload FROM receipts WHERE reviewer=? AND packet=? AND protocol=?",
                     (reviewer, packet, protocol)).fetchone()
    if row is None:
        raise ValueError("missing receipt")
    digest, payload = row
    if hashlib.sha256(payload.encode()).hexdigest() != digest:
        raise ValueError("receipt digest mismatch")
    if json.loads(payload)[:3] != [reviewer, packet, protocol]:
        raise ValueError("receipt scope mismatch")
    return digest


class RestartControls(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "fixture.db"

    def test_restart_preserves_first_receipt(self):
        db = open_ledger(self.path)
        first = record(db, "A", "packet", "v2", {"item": "present"})
        db.close()
        db = open_ledger(self.path)
        self.addCleanup(db.close)
        for answer in ("present", "absent"):
            with self.assertRaises(sqlite3.IntegrityError):
                record(db, "A", "packet", "v2", {"item": answer})
        self.assertEqual(verified_receipt(db, "A", "packet", "v2"), first)

    def test_two_connections_share_unique_constraint(self):
        a, b = open_ledger(self.path), open_ledger(self.path)
        self.addCleanup(a.close)
        self.addCleanup(b.close)
        record(a, "A", "packet", "v2", {"item": "present"})
        with self.assertRaises(sqlite3.IntegrityError):
            record(b, "A", "packet", "v2", {"item": "absent"})
        record(b, "B", "packet", "v2", {"item": "absent"})
        self.assertEqual(a.execute("SELECT COUNT(*) FROM receipts").fetchone()[0], 2)

    def test_payload_tamper_detected(self):
        db = open_ledger(self.path)
        self.addCleanup(db.close)
        record(db, "A", "packet", "v2", {"item": "present"})
        with db:
            db.execute("UPDATE receipts SET payload='tampered'")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            verified_receipt(db, "A", "packet", "v2")

    def test_valid_hash_wrong_scope_detected(self):
        db = open_ledger(self.path)
        self.addCleanup(db.close)
        record(db, "A", "packet", "v2", {"item": "present"})
        payload = '["B","packet","v2",{}]'
        with db:
            db.execute("UPDATE receipts SET payload=?, digest=?",
                       (payload, hashlib.sha256(payload.encode()).hexdigest()))
        with self.assertRaisesRegex(ValueError, "scope mismatch"):
            verified_receipt(db, "A", "packet", "v2")


if __name__ == "__main__":
    unittest.main(verbosity=2)
