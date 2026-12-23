import unittest
import rm5_repeated_city as w
import rm5_eligibility_witness as base
from properties import rm5


class RepeatedCity(unittest.TestCase):
    def setUp(self):
        self.plan = w.build('a'*40)
        self.ids = list(w.FIRST + w.SECOND)
        self.inv = {w.TRIPS[0]: list(w.FIRST), w.TRIPS[1]: list(w.SECOND), w.CITY: self.ids[:]}

    def compare(self, done, verified=True, complete=True):
        f, req, _ = self.plan
        m = w.memberships(self.plan, self.inv, context_verified=verified, inventory_complete=complete)
        return rm5(base.canonical(f), requirements=req, memberships=m, counted=self.ids,
                   sorted_ids=list(done), not_sorted=sorted(set(self.ids)-set(done)),
                   counts=dict(ring_total=20, ring_sorted=len(done), ring_unsorted=20-len(done)))['status']

    def test_both_areas(self):
        self.assertEqual(self.compare(self.ids), 'PASS')

    def test_trips_without_city(self):
        # E30-90 (5) and E30-116: a city whose photos all lie in trips gets no album, its
        # absence leaves no photo unsorted. Until A177 the expectation was the reverse.
        del self.inv[w.CITY]
        self.assertEqual(self.compare(self.ids), 'PASS')
        self.assertEqual(self.compare([]), 'FINDING')

    def test_city_without_second_trip(self):
        del self.inv[w.TRIPS[1]]
        self.assertEqual(self.compare(w.FIRST), 'PASS')
        self.assertEqual(self.compare(self.ids), 'FINDING')

    def test_partial_city(self):
        self.inv[w.CITY] = list(w.SECOND)
        self.assertEqual(self.compare(self.ids), 'PASS')
        self.assertEqual(self.compare(w.SECOND), 'FINDING')

    def test_context_and_inventory(self):
        self.assertEqual(self.compare(self.ids, verified=False), 'UNMEASURED')
        self.assertEqual(self.compare(self.ids, complete=False), 'UNMEASURED')

    def test_separate_visits_and_home_witness(self):
        f, _, _ = self.plan
        self.assertEqual(len(f['assets']), 26)
        a, b = f['truth']['episodes']
        self.assertEqual(a['destination'], b['destination'])
        self.assertLess(a['end'], '2024-06-08')
        self.assertLess('2024-06-08', b['start'])
        self.assertFalse(set(a['members']) & set(b['members']))


if __name__ == '__main__':
    unittest.main()
