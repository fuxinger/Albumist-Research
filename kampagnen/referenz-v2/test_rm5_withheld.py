import unittest
import rm5_withheld as w
import rm5_eligibility_witness as base
from properties import rm5


class Withheld(unittest.TestCase):
    def compare(self, initial, inventory, counted, done, **flags):
        plan = w.build('a'*40, list(initial))
        f, req, _ = plan
        ctx = dict(context_verified=True, inventory_complete=True, unchanged=True)
        ctx.update(flags)
        m = w.memberships(plan, inventory, **ctx)
        return rm5(base.canonical(f), requirements=req, memberships=m,
                   counted=list(counted), sorted_ids=list(done),
                   not_sorted=sorted(set(counted)-set(done)),
                   counts=dict(ring_total=len(counted), ring_sorted=len(done),
                               ring_unsorted=len(counted)-len(done)))['status']

    def test_existing_matching_album(self):
        ids = base.TRIP
        self.assertEqual(self.compare(ids, {w.ALBUM: list(ids)}, ids, ids), 'PASS')

    def test_no_existing_members_no_requirement(self):
        self.assertEqual(self.compare([], {}, [], []), 'PASS')
        self.assertEqual(self.compare([], {}, base.TRIP, []), 'FINDING')

    def test_partial_existing_album(self):
        ids = base.TRIP[:4]
        inv = {w.ALBUM: list(ids), w.DECOY: list(base.TRIP)}
        self.assertEqual(self.compare(ids, inv, ids, ids), 'PASS')
        self.assertEqual(self.compare(ids, inv, base.TRIP, base.TRIP), 'FINDING')

    def test_decoy_no_matching_membership(self):
        ids = base.TRIP[:4]
        self.assertEqual(self.compare(ids, {w.DECOY: list(ids)}, ids, ids), 'FINDING')

    def test_missing_context_or_changed_inventory(self):
        ids = base.TRIP[:4]
        for flag in ('context_verified', 'inventory_complete', 'unchanged'):
            self.assertEqual(self.compare(ids, {}, ids, ids, **{flag: False}), 'UNMEASURED')

    def test_invalid_planned_ids(self):
        for invalid in ([base.TRIP[0]]*2, ['s-unknown']):
            with self.assertRaises(ValueError):
                w.build('a'*40, invalid)


if __name__ == '__main__':
    unittest.main()
