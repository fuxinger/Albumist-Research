import unittest

from lvis_negatives import coverage


class LvisNegatives(unittest.TestCase):
    def setUp(self):
        self.terms = {'a': ['cat', 'kitten'], 'b': ['train']}
        self.row = dict(id=1, neg_category_ids=[2], not_exhaustive_category_ids=[3])
        self.data = dict(categories=[dict(id=2, synonyms=['Cat', 'cat']),
                                     dict(id=3, synonyms=['kitten']),
                                     dict(id=4, synonyms=['train_(railroad_vehicle)'])],
                         images=[self.row])

    def test_partial_and_unmapped(self):
        result = coverage(self.data, self.terms)
        self.assertEqual(result['themes']['a'], dict(mapped_categories=2, any_negative=1,
                                                     all_mapped_negative=0))
        self.assertIsNone(result['themes']['b']['any_negative'])
        self.assertIsNone(result['themes']['b']['all_mapped_negative'])
        self.assertEqual(result['all_themes_any_match'], 0)

    def test_no_inference_from_missing_or_incomplete(self):
        self.row['neg_category_ids'] = []
        self.assertEqual(coverage(self.data, self.terms)['themes_with_any_match_histogram'], {0: 1})

    def test_count_each_theme_once(self):
        self.row.update(neg_category_ids=[2, 3], not_exhaustive_category_ids=[])
        result = coverage(self.data, self.terms)
        self.assertEqual(result['themes_with_any_match_histogram'], {1: 1})
        self.assertEqual(result['themes']['a']['all_mapped_negative'], 1)

    def test_conflict_or_unknown_id(self):
        for value in (3, 10):
            self.row['neg_category_ids'] = [value]
            with self.assertRaises(ValueError):
                coverage(self.data, self.terms)

    def test_duplicate_image(self):
        self.data['images'].append(self.row)
        with self.assertRaises(ValueError):
            coverage(self.data, self.terms)
