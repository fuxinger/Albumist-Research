import unittest

from dish_audit import BY2, split_counts, summarize
from recount_r1 import compare


def label(image, name, value='1'):
    return dict(ImageID=image, LabelName=name, Confidence=value)


def record(image, profile='author'):
    return dict(ImageID=image, AuthorProfileURL=profile, Author='credit', License=BY2,
                OriginalURL='source', OriginalLandingURL='landing', OriginalMD5=image,
                Subset='test')


class Recount(unittest.TestCase):
    def test_numeric_and_box(self):
        labels = [label('a', 'Food'), label('a', 'Food', '1.0'), label('b', 'Food', '1.0'),
                  label('c', 'Food'), label('d', 'Food', '0.0')]
        counts = compare(labels, [label('c', 'Person')], {'Food': 'Food', 'Person': 'Person'})
        self.assertEqual(counts['Food'], {'literal': [2, 1], 'numeric': [3, 2]})

    def test_overlap_unknown_negative_and_box(self):
        labels = [label('a', 'cake', '1.0'), label('a', 'dessert'), label('a', 'food', '0.0'),
                  label('b', 'soup'), label('b', 'person', '1.0'), label('c', 'pizza'),
                  label('d', 'sushi'), label('d', 'food', '1.0'), label('e', 'dish')]
        names = {r['LabelName']: r['LabelName'] for r in labels}
        rec, result = split_counts(labels, [label('c', 'person')], map(record, 'abd'), 'test', names)
        self.assertEqual(set(rec), set('abd'))
        for key in ('food_negative', 'also_food', 'food_unknown', 'person_label'):
            self.assertEqual(result[key], 1)
        self.assertEqual(result['unique'], 3)

    def test_provenance(self):
        for records in ([], [record('a')]*2, [dict(record('a'), License='other')],
                        [dict(record('a'), Subset='validation')], [dict(record('a'), Author='')]):
            with self.assertRaises(ValueError):
                split_counts([label('a', 'cake')], [], records, 'test', {'cake': 'cake'})

    def test_shared_profiles_and_fingerprints(self):
        left = {'a': ('p', 'one'), 'b': ('q', 'two')}
        result = summarize([left, {'c': ('p', 'two')}])
        self.assertEqual(result['profiles_in_both'], 1)
        self.assertEqual(result['candidates_on_shared_profiles'], 2)
        self.assertEqual(result['distinct_recorded_md5'], 2)
        self.assertIsNone(result['qualified_groups'])
        with self.assertRaises(ValueError):
            summarize([left, left])
