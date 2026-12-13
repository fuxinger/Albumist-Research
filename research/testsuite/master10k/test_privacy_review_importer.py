"""Synthetic regression fixtures only; no real reviewer decisions."""
import json
import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from privacy_review_importer import import_review, digest, SCHEMA

def raw(obj):
    return json.dumps(obj, sort_keys=True).encode()

class PrivacyImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "ledger.sqlite"
        self.principals = {"A": "synthetic-a", "B": "synthetic-b"}
        self.maps = {}
        self.packets = {}
        for slot in ("A", "B"):
            self.maps[slot] = {
                digest((slot + str(i)).encode()): {
                    "media_sha256": digest(str(i).encode()),
                    "split": "dev", "group": "same-group"
                } for i in range(3)
            }
            self.packets[slot] = raw(dict(schema=SCHEMA, reviewer_slot=slot,
                status="PENDING_INDEPENDENT_REVIEW", decisions=None,
                items=[dict(review_id=t, kind="privacy") for t in self.maps[slot]]))
        self.mapping = raw(self.maps)
        self.pins = {s: digest(p) for s,p in self.packets.items()}
        self.pins["mapping"] = digest(self.mapping)

    def answer(self, slot):
        return dict(schema=SCHEMA, reviewer_slot=slot,
            packet_sha256=self.pins[slot], mapping_sha256=self.pins["mapping"],
            decisions=dict(zip(self.maps[slot], ("clear","restricted","uncertain"))))

    def submit(self, answer, principal="synthetic-a"):
        return import_review(self.db, self.packets, self.mapping, self.pins,
            raw(answer) if isinstance(answer, dict) else answer,
            principal, self.principals)

    def rows(self):
        with closing(sqlite3.connect(self.db)) as db, db:
            return db.execute("SELECT * FROM privacy_v2_decisions ORDER BY media_sha256, principal").fetchall()

    def test_independent_media_decisions(self):
        self.submit(self.answer("A"))
        self.submit(self.answer("B"), "synthetic-b")
        rows = self.rows()
        self.assertEqual(len(rows), 6)
        self.assertEqual({r[3] for r in rows}, {"clear","restricted","uncertain"})
        self.assertEqual(len({(r[0],r[1]) for r in rows}), 6)

    def test_wrong_identity(self):
        with self.assertRaises(ValueError):
            self.submit(self.answer("B"))

    def test_tampered_packet(self):
        self.packets["B"] += b" "
        with self.assertRaises(ValueError):
            self.submit(self.answer("A"))

    def test_tampered_mapping(self):
        self.mapping += b" "
        with self.assertRaises(ValueError):
            self.submit(self.answer("A"))

    def test_missing_token(self):
        a = self.answer("A")
        a["decisions"].pop(next(iter(a["decisions"])))
        with self.assertRaises(ValueError):
            self.submit(a)

    def test_duplicate_json_key(self):
        a = raw(self.answer("A"))
        with self.assertRaises(ValueError):
            self.submit(b'{"schema":"duplicate",' + a[1:])

    def test_replay(self):
        self.submit(self.answer("A"))
        before = self.rows()
        with self.assertRaises(sqlite3.IntegrityError):
            self.submit(self.answer("A"))
        self.assertEqual(before, self.rows())

    def test_partial_insert_rollback(self):
        self.submit(self.answer("A"))
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("CREATE TRIGGER reject_restricted BEFORE INSERT ON privacy_v2_decisions WHEN NEW.slot='B' AND NEW.decision='restricted' BEGIN SELECT RAISE(ABORT, 'synthetic failure'); END")
        before = self.rows()
        with self.assertRaises(sqlite3.IntegrityError):
            self.submit(self.answer("B"), "synthetic-b")
        self.assertEqual(before, self.rows())

if __name__ == "__main__":
    unittest.main()
