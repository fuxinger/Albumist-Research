from collections import defaultdict
import unittest

from panels import load_terms, measure, negative_coverage


class Panels(unittest.TestCase):
    def setUp(self):
        self.pos = defaultdict(set, cake={1, 2, 3}, soup={2, 4, 5}, person={3})
        self.neg = defaultdict(set, food={4}, cake={6, 7}, soup={7})
        self.data = ({1: 'p', 2: 'p', 3: 'q', 4: 'r', 5: 's'}, {5}, self.pos, self.neg)

    def test_duplicates_and_warnings(self):
        pooled = {'p', 'prior'}
        r = measure({'cake', 'soup'}, self.data, {'p'}, True, pooled)
        self.assertEqual(r, dict(no_box=4, remaining=2, profiles=1, exclusive=0,
                                 negative_all_terms=1))
        self.assertEqual(pooled, {'p', 'prior'})
        self.assertEqual(measure({'cake', 'soup'}, self.data, set())['remaining'], 3)

    def test_missing_is_unknown(self):
        self.assertIsNone(measure(set(), self.data, set()))
        self.assertEqual(measure({'soup', 'other'}, self.data, set())['negative_all_terms'], 0)

    def test_negative_coverage_counts_categories_once(self):
        terms = {'a': {'cake', 'soup'}, 'b': {'fish'}}
        self.assertEqual(negative_coverage(terms, self.neg, {}), dict(max_labels=1, all_labels=0))
        self.assertEqual(negative_coverage(terms, self.neg, {'b': ['food']})['all_labels'], 0)
        self.neg['fish'] = {7}
        self.assertEqual(negative_coverage(terms, self.neg, {}), dict(max_labels=2, all_labels=1))

    def test_pinned_taxonomy(self):
        terms = load_terms()
        self.assertEqual(len(terms), 23)
        self.assertEqual(len(terms['food.dish']), 10)
