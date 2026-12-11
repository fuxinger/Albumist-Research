"""Pure byte-budget calculation for quarantined archive continuation."""
from dataclasses import dataclass

GIB = 1024**3
MIB = 1024**2
MIN_RESERVE = 2 * GIB  # Existing downloader floor, not a measured OS requirement.
CHECKPOINT_HEADROOM = MIB
MAX_BATCH = 256 * MIB  # Keep the existing initial task's bounded transfer size.


@dataclass(frozen=True)
class Plan:
    remaining_bytes: int
    budget_bytes: int
    reserve_bytes: int
    free_after_budget: int
    status: str


def plan(free_bytes, archive_bytes, committed_bytes, reserve_bytes, other_bytes):
    """Use fresh filesystem bytes; reserve and other commitments must be explicit.

    This is a planning bound, not a filesystem reservation or dispatch approval.
    No expansion/extraction capacity is assumed.
    """
    values = (free_bytes, archive_bytes, committed_bytes, reserve_bytes, other_bytes)
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("nonnegative integer bytes required")
    if not 0 <= committed_bytes <= archive_bytes or archive_bytes == 0:
        raise ValueError("invalid archive checkpoint")
    if reserve_bytes < MIN_RESERVE:
        raise ValueError("reserve below downloader minimum")
    remaining = archive_bytes - committed_bytes
    available = max(0, free_bytes - reserve_bytes - other_bytes - CHECKPOINT_HEADROOM)
    budget = min(MAX_BATCH, remaining, available)
    # The downloader checks a two-byte gzip signature at offset zero.
    if committed_bytes == 0 and budget < 2:
        budget = 0
    status = "COMPLETE" if remaining == 0 else ("BOUNDED" if budget else "BLOCKED_SPACE")
    return Plan(remaining, budget, reserve_bytes, free_bytes - budget, status)


def _self_test():
    import unittest

    class PlanTests(unittest.TestCase):
        def test_caps_batch_and_remaining(self):
            self.assertEqual(plan(15*GIB, 6*GIB, 256*MIB, 8*GIB, 0).budget_bytes, MAX_BATCH)
            self.assertEqual(plan(15*GIB, 100, 95, 8*GIB, 0).budget_bytes, 5)

        def test_accounts_for_other_commitments(self):
            result = plan(8*GIB + 5*MIB, GIB, MIB, 8*GIB, 3*MIB)
            self.assertEqual(result.budget_bytes, MIB)
            self.assertEqual(result.free_after_budget, 8*GIB + 4*MIB)

        def test_blocks_when_reserve_exhausted(self):
            self.assertEqual(plan(8*GIB, GIB, 0, 8*GIB, 0).status, "BLOCKED_SPACE")
            self.assertEqual(plan(8*GIB + MIB + 1, GIB, 0, 8*GIB, 0).budget_bytes, 0)

        def test_complete(self):
            self.assertEqual(plan(8*GIB, GIB, GIB, 8*GIB, 0).status, "COMPLETE")

        def test_invalid_inputs(self):
            for args in [(1, 0, 0, MIN_RESERVE, 0), (1, 2, 3, MIN_RESERVE, 0),
                         (1, 2, 0, MIN_RESERVE-1, 0), (True, 2, 0, MIN_RESERVE, 0),
                         (1, 2, 0, MIN_RESERVE, -1)]:
                with self.subTest(args=args), self.assertRaises(ValueError):
                    plan(*args)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PlanTests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    raise SystemExit(0 if _self_test() else 1)
