"""Synthetic eligibility and exact R-M5 negative controls, no native evidence."""
import unittest
import rm5_eligibility_witness as w
from properties import rm5


class EligibilityWitnessTests(unittest.TestCase):
    def case(self, mode="trips-months"):
        fixture, requirements = w.build("a"*40, mode)
        return fixture, dict(requirements=requirements, **w.controls(mode))

    def compare(self, fixture, kwargs):
        return rm5(w.canonical(fixture), **kwargs)["status"]

    def test_three_predeclared_modes(self):
        for mode, counts in (("trips", (10, 10, 0)),
                             ("trips-months", (12, 7, 5)), ("none", (0, 0, 0))):
            with self.subTest(mode=mode):
                f, k = self.case(mode)
                self.assertEqual(len(f["assets"]), 16)
                self.assertEqual(tuple(k["counts"][x] for x in
                                       ("ring_total", "ring_sorted", "ring_unsorted")), counts)
                self.assertEqual(self.compare(f, k), "PASS")

    def test_scope_and_overrides_even_with_required_area(self):
        f, k = self.case()
        for key in w.OTHER:
            k["requirements"][key] = ["months"]
            k["memberships"]["months"].append(key)
        self.assertEqual(self.compare(f, k), "PASS")
        for key in w.OTHER:
            f, k = self.case()
            k["counted"].append(key)
            k["not_sorted"].append(key)
            k["counts"].update(ring_total=13, ring_unsorted=6)
            self.assertEqual(self.compare(f, k), "FINDING")

    def test_same_total_wrong_ids(self):
        f, k = self.case()
        k["counted"].remove(w.TRIP[-1])
        k["counted"].append(w.OTHER[-1])
        k["not_sorted"].remove(w.TRIP[-1])
        k["not_sorted"].append(w.OTHER[-1])
        self.assertEqual(self.compare(f, k), "FINDING")

    def test_one_area_is_not_all_areas(self):
        f, k = self.case()
        k["sorted_ids"] = list(k["counted"])
        k["not_sorted"] = []
        k["counts"].update(ring_sorted=12, ring_unsorted=0)
        self.assertEqual(self.compare(f, k), "FINDING")

    def test_sum_of_area_memberships_is_not_count(self):
        f, k = self.case()
        k["counts"].update(ring_sorted=17, ring_total=22)
        self.assertEqual(self.compare(f, k), "FINDING")

    def test_no_matching_album_means_not_yet_sorted(self):
        f, k = self.case("trips")
        k["memberships"]["trips"] = []
        k["sorted_ids"] = []
        k["not_sorted"] = list(w.TRIP)
        k["counts"].update(ring_sorted=0, ring_unsorted=10)
        self.assertEqual(self.compare(f, k), "PASS")

    def test_missing_evidence(self):
        for field in ("requirements", "memberships"):
            f, k = self.case()
            k[field] = None
            self.assertEqual(self.compare(f, k), "UNMEASURED")
        f, k = self.case()
        k["counts"]["ring_total"] = None
        self.assertEqual(self.compare(f, k), "UNMEASURED")
        f, k = self.case()
        f["assets"][-1]["captured_at"] = None
        self.assertEqual(self.compare(f, k), "UNMEASURED")

    def test_invalid_duplicate_and_incomplete_plan(self):
        f, k = self.case()
        k["counted"].append(w.TRIP[0])
        with self.assertRaises(ValueError):
            self.compare(f, k)
        f, k = self.case()
        del k["requirements"][w.TRIP[0]]
        with self.assertRaises(ValueError):
            self.compare(f, k)


if __name__ == "__main__":
    unittest.main()
