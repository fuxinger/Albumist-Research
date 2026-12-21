import unittest
from abgleich import queries, screen


def snapshot(**groups):
    rows = {}
    for key, query in queries().items():
        ids = list(groups.get(key, ()))
        rows[key] = dict(snapshot='fixture', query=query, total=len(ids), pageids=ids, complete=True)
    return dict(snapshot='fixture', sets=rows)


class Screening(unittest.TestCase):
    def test_limit(self):
        for common in (5, 6, 231):
            data = snapshot(**{'construction.cc0.all': range(1,375),
                               'construction.by.all': range(375-common,606-common)})
            r = screen(data)
            self.assertEqual(r['motifs']['construction']['overlap'], common)
            self.assertEqual(r['construction_screening_gap'], common-5)
            self.assertIsNone(r['qualified_groups'])

    def test_unique_and_q5(self):
        data = snapshot(**{'renovation.cc0.all':[1,2], 'interior.by.all':[1,3,4],
                           'interior.by.q5':[4], 'flooring.by.all':[3,5], 'painting.cc0.all':[5]})
        r = screen(data)
        self.assertEqual(r['additional_renovation_candidates'], 2)
        self.assertEqual(r['renovation_screening_gap'], 596)

    def test_shared_across_labels(self):
        r = screen(snapshot(**{'construction.cc0.all': [1, 2, 3], 'construction.cc0.q5': [3],
                               'renovation.cc0.all': [1, 3], 'renovation.cc0.q5': [3],
                               'interior.cc0.all': [1, 2]}))
        self.assertEqual(r['construction_and_direct_renovation'], 1)
        self.assertEqual(r['construction_and_any_renovation'], 2)
        self.assertEqual(r['additional_renovation_candidates'], 1)

    def test_incomplete(self):
        data = snapshot()
        del data['sets']['flooring.cc0.all']
        with self.assertRaises(ValueError):
            screen(data)

    def test_bad_rows(self):
        for bad in [dict(total=1), dict(total=2,pageids=[1,1]), dict(complete=False),
                    dict(query='changed'), dict(snapshot='other'), dict(total=1,pageids=[True])]:
            data = snapshot()
            data['sets']['construction.by.all'].update(bad)
            with self.assertRaises(ValueError):
                screen(data)

    def test_conflicting_q5(self):
        with self.assertRaises(ValueError):
            screen(snapshot(**{'construction.by.all':[1], 'construction.by.q5':[1],
                               'construction.cc0.all':[1]}))
