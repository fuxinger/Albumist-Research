"""Synthetic trust-boundary checks, no real reviewer data."""
import hashlib
import hmac
import json
import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path

from privacy_review_authenticated import authenticated_import, proof_message
from privacy_review_importer import SCHEMA, digest


def raw(value):
    return (json.dumps(value, sort_keys=True) + "\n").encode()


class AuthenticatedPrivacyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "ledger.sqlite"
        self.principals = {"A": "fixture-a", "B": "fixture-b"}
        self.keys = {"fixture-a": b"a" * 32, "fixture-b": b"b" * 32}
        self.maps = {s: {digest((s + str(i)).encode()): {
            "media_sha256": digest(str(i).encode()), "split": "dev",
            "source": "fixture", "flags": [], "prior": False, "group": "g"
        } for i in range(2)} for s in ("A", "B")}
        self.mapping = raw(self.maps)
        self.packets = {s: raw(dict(schema=SCHEMA, reviewer_slot=s,
            status="PENDING_INDEPENDENT_REVIEW", decisions=None,
            items=[dict(review_id=t, kind="privacy",
                        question="Visual privacy for stated local research: clear; restricted; uncertain")
                   for t in self.maps[s]])) for s in self.maps}
        self.pins = {s: digest(p) for s, p in self.packets.items()}
        self.pins.update(mapping=digest(self.mapping), strata=digest(b"fixture"))
        self.receipt = dict(schema="albumist-privacy-stratified-pilot-v2",
            status="PRIVACY_STRATIFIED_PILOT_VERIFIED", holdout_used=False,
            scientific_release=False, model_tests_authorized=False,
            admitted_images=0, independent_reviews_completed=0,
            reviewer_packets=2, review_items_per_reviewer=2,
            local_packet_digests=self.pins)
        self.receipt_raw = raw(self.receipt)
        self.pin = digest(self.receipt_raw)

    def answer(self, slot):
        return raw(dict(schema=SCHEMA, reviewer_slot=slot,
            packet_sha256=self.pins[slot], mapping_sha256=self.pins["mapping"],
            decisions=dict(zip(self.maps[slot], ("clear", "restricted")))))

    def sign(self, slot, answer):
        principal = self.principals[slot]
        return hmac.new(self.keys[principal], proof_message(self.pin, principal, answer),
                        hashlib.sha256).hexdigest()

    def submit(self, answer, proof):
        return authenticated_import(self.db, self.packets, self.mapping,
            self.receipt_raw, self.pin, self.principals, self.keys, answer, proof)

    def reject(self, answer, proof):
        with self.assertRaises(ValueError):
            self.submit(answer, proof)
        self.assertFalse(self.db.exists())

    def test_two_authenticated_reviewers_and_replay(self):
        for slot in ("A", "B"):
            answer = self.answer(slot)
            self.assertEqual(self.submit(answer, self.sign(slot, answer)), digest(answer))
        with self.assertRaises(sqlite3.IntegrityError):
            self.submit(answer, self.sign("B", answer))
        with closing(sqlite3.connect(self.db)) as db, db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM privacy_v2_decisions").fetchone()[0], 4)

    def test_wrong_signer(self):
        answer = self.answer("B")
        self.reject(answer, self.sign("A", answer))

    def test_modified_answer(self):
        answer = self.answer("A")
        self.reject(answer.replace(b"clear", b"uncertain"), self.sign("A", answer))

    def test_changed_receipt_bytes(self):
        answer = self.answer("A")
        self.receipt_raw += b" "
        self.reject(answer, self.sign("A", answer))

    def test_proof_bound_to_receipt(self):
        answer = self.answer("A")
        proof = self.sign("A", answer)
        self.receipt_raw += b" "
        self.pin = digest(self.receipt_raw)
        self.reject(answer, proof)

    def test_blocked_terminal_even_when_pinned(self):
        self.receipt["status"] = "PRIVACY_STRATIFIED_PILOT_BLOCKED"
        self.receipt_raw = raw(self.receipt)
        self.pin = digest(self.receipt_raw)
        answer = self.answer("A")
        self.reject(answer, self.sign("A", answer))

    def test_shared_key(self):
        self.keys["fixture-b"] = self.keys["fixture-a"]
        answer = self.answer("A")
        self.reject(answer, self.sign("A", answer))

    def test_inconsistent_count(self):
        self.receipt["review_items_per_reviewer"] = 3
        self.receipt_raw = raw(self.receipt)
        self.pin = digest(self.receipt_raw)
        answer = self.answer("A")
        self.reject(answer, self.sign("A", answer))


if __name__ == "__main__":
    unittest.main()
