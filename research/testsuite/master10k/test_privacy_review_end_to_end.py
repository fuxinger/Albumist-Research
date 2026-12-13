"""End-to-end synthetic privacy import; no real decisions or private receipts."""
import hashlib
import hmac
import json
import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path

from privacy_review_authenticated import proof_message
from privacy_review_importer import SCHEMA, digest
from privacy_review_receipt_handoff import (
    RECEIPT_PATH, TERMINAL_REF, git_blob, import_from_readback
)


def raw(obj):
    return (json.dumps(obj, sort_keys=True) + "\n").encode()


class EndToEnd(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "ledger.sqlite"
        self.principals = {"A": "fixture-a", "B": "fixture-b"}
        self.keys = {"fixture-a": b"a" * 32, "fixture-b": b"b" * 32}
        self.maps = {s: {digest((s + str(i)).encode()): dict(
            media_sha256=digest(str(i).encode()), split="dev", group="shared",
            source="fixture", flags=[], prior=False) for i in range(3)}
            for s in ("A", "B")}
        self.mapping = raw(self.maps)
        self.packets = {s: raw(dict(schema=SCHEMA, reviewer_slot=s,
            status="PENDING_INDEPENDENT_REVIEW", decisions=None,
            items=[dict(review_id=t, kind="privacy",
                        question="Visual privacy for stated local research: clear; restricted; uncertain")
                   for t in self.maps[s]])) for s in self.maps}
        self.pins = {s: digest(p) for s, p in self.packets.items()}
        self.pins.update(mapping=digest(self.mapping), strata=digest(b"fixture"))
        self.receipt = raw(dict(schema="albumist-privacy-stratified-pilot-v2",
            status="PRIVACY_STRATIFIED_PILOT_VERIFIED", holdout_used=False,
            scientific_release=False, model_tests_authorized=False,
            admitted_images=0, independent_reviews_completed=0,
            reviewer_packets=2, review_items_per_reviewer=3,
            local_packet_digests=self.pins))
        self.anchor = dict(repository="fixture/private", ref=TERMINAL_REF,
            commit="a" * 40, blob=git_blob(self.receipt), path=RECEIPT_PATH)
        self.readback = dict(self.anchor, visibility="private")
        self.assignments = raw(dict(schema="albumist-local-privacy-review-assignments-v1",
            receipt_sha256=digest(self.receipt), slot_principals=self.principals))
        self.assignment_pin = digest(self.assignments)

    def answer(self, slot):
        values = ("clear", "restricted", "uncertain") if slot == "A" else (
            "restricted", "clear", "uncertain")
        return raw(dict(schema=SCHEMA, reviewer_slot=slot,
            packet_sha256=self.pins[slot], mapping_sha256=self.pins["mapping"],
            decisions=dict(zip(self.maps[slot], values))))

    def sign(self, slot, answer):
        principal = self.principals[slot]
        return hmac.new(self.keys[principal], proof_message(digest(self.receipt),
            principal, answer), hashlib.sha256).hexdigest()

    def submit(self, answer, proof):
        return import_from_readback(self.db, self.packets, self.mapping,
            self.anchor, self.readback, self.receipt, self.assignments,
            self.assignment_pin, self.keys, answer, proof)

    def rows(self):
        with closing(sqlite3.connect(self.db)) as db, db:
            return db.execute("SELECT * FROM privacy_v2_decisions ORDER BY media_sha256, principal").fetchall()

    def test_complete_chain_disagreement_and_restart(self):
        for slot in ("A", "B"):
            answer = self.answer(slot)
            self.assertEqual(self.submit(answer, self.sign(slot, answer)), digest(answer))
        rows = self.rows()
        self.assertEqual(len(rows), 6)
        for i in range(3):
            media = digest(str(i).encode())
            pair = {r[1]: r[3] for r in rows if r[0] == media}
            self.assertEqual(pair, {"fixture-a": ("clear", "restricted", "uncertain")[i],
                                    "fixture-b": ("restricted", "clear", "uncertain")[i]})
        with closing(sqlite3.connect(self.db)) as db, db:
            self.assertEqual([r[0] for r in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")], ["privacy_v2_decisions"])
        with self.assertRaises(sqlite3.IntegrityError):
            self.submit(answer, self.sign("B", answer))
        self.assertEqual(self.rows(), rows)

    def test_cross_identity_rejected_before_write(self):
        answer = self.answer("B")
        with self.assertRaises(ValueError):
            self.submit(answer, self.sign("A", answer))
        self.assertFalse(self.db.exists())

    def test_mapping_tamper_rejected_before_write(self):
        answer = self.answer("A")
        self.mapping += b" "
        with self.assertRaises(ValueError):
            self.submit(answer, self.sign("A", answer))
        self.assertFalse(self.db.exists())

    def test_public_readback_rejected_before_write(self):
        answer = self.answer("A")
        self.readback["visibility"] = "public"
        with self.assertRaises(ValueError):
            self.submit(answer, self.sign("A", answer))
        self.assertFalse(self.db.exists())

    def test_rollback_through_full_chain(self):
        answer = self.answer("A")
        self.submit(answer, self.sign("A", answer))
        before = self.rows()
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("CREATE TRIGGER reject_b BEFORE INSERT ON privacy_v2_decisions "
                       "WHEN NEW.slot='B' AND NEW.decision='clear' "
                       "BEGIN SELECT RAISE(ABORT, 'fixture failure'); END")
        answer = self.answer("B")
        with self.assertRaises(sqlite3.IntegrityError):
            self.submit(answer, self.sign("B", answer))
        self.assertEqual(self.rows(), before)


if __name__ == "__main__":
    unittest.main()
