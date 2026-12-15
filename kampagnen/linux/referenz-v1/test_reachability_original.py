"""End-to-end comparison of the two immutable synthetic exports; no new Swift run."""
import unittest
from pathlib import Path
from reference import compare


class ReachabilityOriginalTests(unittest.TestCase):
    def test_original_two(self):
        root=Path(__file__).resolve().parents[2]/'referenz-v1-swift'/'beispiele'
        for seed in (22,116):
            with self.subTest(seed=seed):
                raw=(root/f'random-library-{seed}.library.json').read_bytes()
                observed=(root/f'random-library-{seed}.result.json').read_bytes()
                r=compare(raw,observed)
                self.assertFalse(any(x['rule']=='TRIP_SEPARATION' for x in r['findings']))
                self.assertIn('R3_TRIP_SEPARATION_NOT_OBSERVED',r['unknowns'])
                self.assertTrue(r['not_a_gate'])


if __name__ == '__main__': unittest.main()
