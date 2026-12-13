"""Offline synthetic review controls; not a deployed access-control system."""
import hashlib
import hmac
import json
import unittest


def group_coverage(positive, negative):
    p, n = set(positive), set(negative)
    return {"positive_groups": len(p), "negative_groups": len(n),
            "shared_groups": len(p & n), "independent_group_union": len(p | n)}


def scoped_id(key, reviewer, item):
    if reviewer not in ("A", "B") or not key or not item:
        raise ValueError("invalid scope")
    payload = json.dumps(["review-v2", reviewer, item], separators=(",", ":"))
    return hmac.new(key, payload.encode(), hashlib.sha256).hexdigest()


def validate_submission(reviewer, expected, submitted):
    """Validate token scope and completeness; reviewer identity must be authenticated externally."""
    if reviewer not in ("A", "B") or not expected or set(submitted) != set(expected):
        raise ValueError("wrong packet or incomplete submission")
    if any(v not in ("present", "absent", "uncertain") for v in submitted.values()):
        raise ValueError("invalid decision")
    return hashlib.sha256(json.dumps([reviewer, submitted], sort_keys=True).encode()).hexdigest()


def disposition(a, b):
    if a == b and a in ("present", "absent"):
        return "agreement_not_admission"
    return "needs_adjudication"


class Controls(unittest.TestCase):
    def test_shared_groups(self):
        self.assertEqual(group_coverage(range(5), range(5)),
                         {"positive_groups": 5, "negative_groups": 5,
                          "shared_groups": 5, "independent_group_union": 5})

    def test_disjoint_groups(self):
        self.assertEqual(group_coverage(range(5), range(5, 10))["independent_group_union"], 10)

    def test_repeated_groups(self):
        self.assertEqual(group_coverage([1, 1, 2], [2, 3, 3])["independent_group_union"], 3)

    def test_scoped_tokens(self):
        key = b"synthetic-fixture-only"
        a, b = (scoped_id(key, r, "item-1") for r in ("A", "B"))
        self.assertNotEqual(a, b)
        self.assertEqual(a, scoped_id(key, "A", "item-1"))
        self.assertNotEqual(a, scoped_id(key, "A", "item-2"))
        with self.assertRaises(ValueError):
            validate_submission("A", {a}, {b: "present"})

    def test_incomplete_or_invalid_submission(self):
        for submitted in ({}, {"a": "present"}, {"a": "present", "b": "guess"}):
            with self.subTest(submitted=submitted), self.assertRaises(ValueError):
                validate_submission("A", {"a", "b"}, submitted)

    def test_receipt_binds_answers(self):
        a = validate_submission("A", {"a"}, {"a": "present"})
        b = validate_submission("A", {"a"}, {"a": "absent"})
        self.assertNotEqual(a, b)

    def test_uncertainty_never_admits(self):
        for a, b in (("uncertain", "uncertain"), ("present", "absent"), ("present", "uncertain")):
            self.assertEqual(disposition(a, b), "needs_adjudication")
        self.assertEqual(disposition("present", "present"), "agreement_not_admission")


if __name__ == "__main__":
    unittest.main(verbosity=2)
