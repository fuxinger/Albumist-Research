"""Synthetic receipt handoff controls; no real identities or worker records."""
import json
import sys
import types
import unittest
from unittest.mock import patch

from privacy_review_receipt_handoff import (
    RECEIPT_PATH, TERMINAL_REF, git_blob, sha256, verify_handoff, import_from_readback
)


def raw(obj):
    return (json.dumps(obj, sort_keys=True) + "\n").encode()


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.receipt = dict(schema="albumist-privacy-stratified-pilot-v2",
            status="PRIVACY_STRATIFIED_PILOT_VERIFIED", holdout_used=False,
            scientific_release=False, model_tests_authorized=False,
            admitted_images=0, independent_reviews_completed=0,
            reviewer_packets=2, review_items_per_reviewer=2,
            local_packet_digests={k: sha256(k.encode()) for k in ("A", "B", "mapping", "strata")})
        self.anchor = dict(repository="fixture/private", ref=TERMINAL_REF,
                           commit="a" * 40, path=RECEIPT_PATH)
        self.seal()

    def seal(self):
        self.receipt_raw = raw(self.receipt)
        self.anchor["blob"] = git_blob(self.receipt_raw)
        self.readback = dict(self.anchor, visibility="private")
        self.assignments = dict(schema="albumist-local-privacy-review-assignments-v1",
            receipt_sha256=sha256(self.receipt_raw),
            slot_principals={"A": "fixture-a", "B": "fixture-b"})
        self.seal_assignments()

    def seal_assignments(self):
        self.assignments_raw = raw(self.assignments)
        self.assignment_pin = sha256(self.assignments_raw)

    def verify(self):
        return verify_handoff(self.anchor, self.readback, self.receipt_raw,
                              self.assignments_raw, self.assignment_pin)

    def test_valid(self):
        self.assertEqual(self.verify(), (sha256(self.receipt_raw),
                         {"A": "fixture-a", "B": "fixture-b"}))

    def test_public_repository(self):
        self.readback["visibility"] = "public"
        with self.assertRaisesRegex(ValueError, "private repository"):
            self.verify()

    def test_wrong_commit(self):
        self.readback["commit"] = "b" * 40
        with self.assertRaisesRegex(ValueError, "readback mismatch"):
            self.verify()

    def test_wrong_terminal_ref(self):
        self.anchor["ref"] = self.readback["ref"] = "main"
        with self.assertRaisesRegex(ValueError, "terminal anchor"):
            self.verify()

    def test_modified_receipt(self):
        self.receipt_raw += b" "
        with self.assertRaisesRegex(ValueError, "blob mismatch"):
            self.verify()

    def test_blocked_receipt(self):
        self.receipt["status"] = "PRIVACY_STRATIFIED_PILOT_BLOCKED"
        self.seal()
        with self.assertRaisesRegex(ValueError, "receipt scope"):
            self.verify()

    def test_modified_assignments(self):
        self.assignments_raw += b" "
        with self.assertRaisesRegex(ValueError, "assignment pin"):
            self.verify()

    def test_assignment_bound_to_other_receipt(self):
        self.assignments["receipt_sha256"] = "0" * 64
        self.seal_assignments()
        with self.assertRaisesRegex(ValueError, "assignment scope"):
            self.verify()

    def test_same_principal(self):
        self.assignments["slot_principals"]["B"] = "fixture-a"
        self.seal_assignments()
        with self.assertRaisesRegex(ValueError, "independent slot principals"):
            self.verify()

    def test_forwarding_and_reject_before_import(self):
        calls = []
        module = types.ModuleType("privacy_review_authenticated")
        module.authenticated_import = lambda *args: calls.append(args) or "fixture"
        def run():
            return import_from_readback("db", {}, b"mapping", self.anchor,
                self.readback, self.receipt_raw, self.assignments_raw,
                self.assignment_pin, {}, b"submission", "proof")
        with patch.dict(sys.modules, {"privacy_review_authenticated": module}):
            self.assertEqual(run(), "fixture")
            self.assertEqual(calls[0][4:6], (sha256(self.receipt_raw),
                             {"A": "fixture-a", "B": "fixture-b"}))
            self.readback["visibility"] = "public"
            with self.assertRaises(ValueError):
                run()
            self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
