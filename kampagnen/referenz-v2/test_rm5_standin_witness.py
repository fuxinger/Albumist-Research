"""Controlled test doubles, not an actual matching or Swift execution."""
import unittest
import rm5_eligibility_witness as base
import rm5_standin_witness as w
from properties import rm5


class StandInTests(unittest.TestCase):
    def setUp(self):
        self.fixture, self.requirements, self.links = w.build('a'*40)
        self.inventory = {w.TRIP_ALBUM: list(base.TRIP),
                          w.DECOY_ALBUM: list(base.TRIP + base.HOME)}

    def compare(self, sorted_ids, *, complete=True):
        done = set(sorted_ids)
        memberships = w.project(self.fixture, self.requirements, self.links, self.inventory, complete=complete)
        return rm5(base.canonical(self.fixture), requirements=self.requirements,
                   memberships=memberships, counted=list(base.TRIP),
                   sorted_ids=sorted(done), not_sorted=sorted(set(base.TRIP)-done),
                   counts=dict(ring_total=10, ring_sorted=len(done),
                               ring_unsorted=10-len(done)))['status']

    def test_one_trip_album_fulfils_both_areas_once(self):
        self.assertEqual(self.compare(base.TRIP), 'PASS')
        self.assertEqual(self.compare([]), 'FINDING')

    def test_decoy_cannot_fulfil_either_area(self):
        del self.inventory[w.TRIP_ALBUM]
        self.assertEqual(self.compare([]), 'PASS')
        self.assertEqual(self.compare(base.TRIP), 'FINDING')

    def test_partial_actual_album(self):
        self.inventory[w.TRIP_ALBUM] = list(base.TRIP[:5])
        self.assertEqual(self.compare(base.TRIP[:5]), 'PASS')
        self.assertEqual(self.compare(base.TRIP), 'FINDING')

    def test_unmeasured_inventory_is_not_empty(self):
        self.assertEqual(self.compare([], complete=False), 'UNMEASURED')
        self.inventory = None
        self.assertEqual(self.compare([], complete=True), 'UNMEASURED')

    def test_invalid_membership_rejected(self):
        for members in ([base.TRIP[0]]*2, ['s-foreign'], None):
            with self.subTest(members=members):
                self.inventory[w.TRIP_ALBUM] = members
                with self.assertRaises(ValueError):
                    self.compare([])

    def test_r12_one_of_two_fitting_albums_is_enough(self):
        # E30-91 R12: a photo fits "city" and "country" and lies in one of them.
        f, req, links = w.build('a'*40)
        f['settings'].update(trips=False, main_areas=['cities'])
        req = {k: ['cities'] if k in base.TRIP else [] for k in req}
        links = {'cities': {k: ['s-city', 's-country'] for k in base.TRIP}}
        first = list(base.TRIP[:5])
        m = w.project(f, req, links, {'s-city': [], 's-country': first}, complete=True)
        def status(done):
            return rm5(base.canonical(f), requirements=req, memberships=m, counted=list(base.TRIP),
                       sorted_ids=list(done), not_sorted=sorted(set(base.TRIP)-set(done)),
                       counts=dict(ring_total=10, ring_sorted=len(done), ring_unsorted=10-len(done)))['status']
        self.assertEqual(status(first), 'PASS')
        self.assertEqual(status([]), 'FINDING')

    def test_no_missing_area_link(self):
        del self.links['cities'][base.TRIP[0]]
        with self.assertRaises(ValueError):
            self.compare([])
        del self.links['cities']
        with self.assertRaises(ValueError):
            self.compare([])


if __name__ == '__main__':
    unittest.main()
