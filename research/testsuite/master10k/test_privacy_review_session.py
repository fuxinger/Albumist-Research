"""Synthetic session through real resolver, corpus reader and SQLite importer."""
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
from privacy_review_receipt_handoff import TERMINAL_REF, RECEIPT_PATH, git_blob
from privacy_review_session import ReviewSession


def raw(obj):
    return (json.dumps(obj, sort_keys=True) + "\n").encode()


class SessionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.db = root / "ledger.sqlite"
        self.keys = {"fixture-a": b"a" * 32, "fixture-b": b"b" * 32}
        self.principals = {"A": "fixture-a", "B": "fixture-b"}
        media = [b"fixture image one", b"fixture image two"]
        hashes = [digest(m) for m in media]
        for h, data in zip(hashes, media):
            path = root / "archive-extract-v1" / "objects" / h[:2] / h
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        retained = b"".join(raw(dict(sha256=h, proposed_split="dev",
                                     admitted=False, group="g")) for h in hashes)
        maps = {s: {digest((s + h).encode()): dict(media_sha256=h, split="dev", group="g")
                    for h in hashes} for s in ("A", "B")}
        self.tokens = {s: tuple(maps[s]) for s in maps}
        packets = {s: raw(dict(schema=SCHEMA, reviewer_slot=s,
            status="PENDING_INDEPENDENT_REVIEW", decisions=None,
            items=[dict(review_id=t, kind="privacy") for t in maps[s]])) for s in maps}
        mapping = raw(maps)
        pins = {s: digest(p) for s, p in packets.items()}
        pins.update(mapping=digest(mapping), strata=digest(b"fixture"))
        receipt = raw(dict(schema="albumist-privacy-stratified-pilot-v2",
            status="PRIVACY_STRATIFIED_PILOT_VERIFIED", holdout_used=False,
            scientific_release=False, model_tests_authorized=False,
            admitted_images=0, independent_reviews_completed=0, reviewer_packets=2,
            review_items_per_reviewer=2, local_packet_digests=pins))
        anchor = dict(repository="fixture/private", ref=TERMINAL_REF,
                      commit="a" * 40, blob=git_blob(receipt), path=RECEIPT_PATH)
        assignments = raw(dict(schema="albumist-local-privacy-review-assignments-v1",
            receipt_sha256=digest(receipt), slot_principals=self.principals))
        self.views = []
        self.args = dict(anchor=anchor, readback=dict(anchor, visibility="private"),
            receipt_raw=receipt, assignments_raw=assignments, assignments_pin=digest(assignments),
            packets=packets, mapping=mapping, retained_raw=retained, retained_pin=digest(retained),
            corpus_root=root, display_local=self.views.append, db_path=self.db,
            trusted_principal_keys=self.keys)

    def session(self, slot="A"):
        return ReviewSession(principal=self.principals[slot], **self.args)

    def finish(self, s):
        for token, value in zip(s.tokens(), ("clear", "uncertain")):
            s.view(token)
            s.decide(token, value)

    def proof(self, s, key=None):
        pin, principal = s.signing_context()
        return hmac.new(key or self.keys[principal], proof_message(pin, principal, s.submission()),
                        hashlib.sha256).hexdigest()

    def test_two_sessions_to_ledger(self):
        for slot in ("A", "B"):
            s = self.session(slot)
            self.assertEqual(s.tokens(), self.tokens[slot])
            self.finish(s)
            answer = s.submission()
            self.assertEqual(s.commit(self.proof(s)), digest(answer))
            with self.assertRaises(ValueError):
                s.tokens()
        with closing(sqlite3.connect(self.db)) as db, db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM privacy_v2_decisions").fetchone()[0], 4)
        self.assertEqual(len(self.views), 4)

    def test_other_slot_and_no_view(self):
        s = self.session()
        with self.assertRaises(ValueError):
            s.view(self.tokens["B"][0])
        with self.assertRaises(ValueError):
            s.decide(self.tokens["A"][0], "clear")
        self.assertEqual(self.views, [])

    def test_incomplete_and_cancel(self):
        s = self.session()
        s.view(s.tokens()[0])
        s.decide(s.tokens()[0], "restricted")
        with self.assertRaises(ValueError):
            s.submission()
        s.cancel()
        with self.assertRaises(ValueError):
            s.view(self.tokens["A"][0])
        self.assertFalse(self.db.exists())

    def test_failed_display_cannot_decide(self):
        def fail(_):
            raise RuntimeError("fixture display failure")
        self.args["display_local"] = fail
        s = self.session()
        with self.assertRaises(RuntimeError):
            s.view(s.tokens()[0])
        with self.assertRaises(ValueError):
            s.decide(s.tokens()[0], "clear")
        self.assertFalse(self.db.exists())

    def test_wrong_signer_and_retry(self):
        s = self.session()
        self.finish(s)
        with self.assertRaises(ValueError):
            s.commit(self.proof(s, self.keys["fixture-b"]))
        self.assertFalse(self.db.exists())
        s.commit(self.proof(s))

    def test_draft_reopen_and_submit(self):
        self.args.update(draft_path=self.db.with_name("draft.sqlite"), draft_key=b"d" * 32)
        s = self.session()
        a, b = s.tokens()
        s.view(a)
        s.decide(a, "restricted")
        s.cancel()
        self.assertFalse(self.db.exists())
        s = self.session()
        self.assertEqual(s.progress(), (1, 2))
        self.assertEqual(s.pending_tokens(), (b,))
        with self.assertRaises(ValueError):
            s.view(a)
        s.view(b)
        s.decide(b, "uncertain")
        self.assertEqual(s.pending_tokens(), ())
        s.commit(self.proof(s))
        with closing(sqlite3.connect(self.db)) as db, db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM privacy_v2_decisions").fetchone()[0], 2)

    def test_draft_concurrent_stale_writer_rejected(self):
        self.args.update(draft_path=self.db.with_name("draft.sqlite"), draft_key=b"d" * 32)
        a, b = self.tokens["A"]
        first, stale = self.session(), self.session()
        first.view(a)
        first.decide(a, "clear")
        stale.view(b)
        with self.assertRaises(ValueError):
            stale.decide(b, "restricted")
        self.assertEqual(self.session().pending_tokens(), (b,))
        self.assertFalse(self.db.exists())

    def test_draft_scope_and_missing_key(self):
        self.args.update(draft_path=self.db.with_name("draft.sqlite"))
        with self.assertRaises(ValueError):
            self.session()
        self.args.update(draft_key=b"d" * 32)
        s = self.session()
        s.view(s.tokens()[0])
        s.decide(s.tokens()[0], "clear")
        self.assertEqual(self.session("B").progress(), (0, 2))
        self.args["draft_key"] = b"x" * 32
        with self.assertRaises(ValueError):
            self.session()

    def test_unknown_principal(self):
        with self.assertRaises(ValueError):
            ReviewSession(principal="unknown", **self.args)

    def test_only_active_token_and_valid_decision(self):
        s = self.session()
        a, b = s.tokens()
        s.view(a)
        with self.assertRaises(ValueError):
            s.decide(b, "clear")
        with self.assertRaises(ValueError):
            s.decide(a, "admitted")
        s.decide(a, "uncertain")
        with self.assertRaises(ValueError):
            s.decide(a, "clear")


if __name__ == "__main__":
    unittest.main()
