import hashlib
import unittest

from abgleich import queries
from commons_metadata import EXPECTED, audit
from dish_audit import separation, split_counts
from test_dish_audit import label, record


def fixture():
    lists = {k: [] for k in queries()}
    lists['construction.cc0.all'] = [1, 2]
    lists['renovation.by.all'] = [2]
    pins = {}
    for key, q in queries().items():
        data = ''.join(f'{v}\n' for v in lists[key]).encode()
        pins[key] = dict(total=len(lists[key]), query=q, sha256=hashlib.sha256(data).hexdigest())
    meta = dict(Artist=dict(value='a'), LicenseShortName=dict(value='CC0'),
                LicenseUrl=dict(value=EXPECTED['cc0'][1]))
    files = {str(i): [dict(sha1='a'*40, extmetadata=meta)] for i in [1, 2]}
    return lists, pins, files


class Metadata(unittest.TestCase):
    def test_overlap_artist_and_different_licence(self):
        lists, pins, files = fixture()
        lists['construction.cc0.all'].reverse()
        data = audit(lists, pins, files)
        a = data['construction']
        self.assertEqual(a['distinct_reported_sha1'], 1)
        self.assertEqual(a['largest_artist_field_count'], 2)
        self.assertEqual(a['missing_date_field'], 2)
        self.assertEqual(a['matching_license_fields'], 2)
        self.assertEqual(data['renovation']['matching_license_fields'], 0)
        self.assertIsNone(a['qualified_groups'])

    def test_mismatch_and_duplicate_rejected(self):
        for values in ([1, 3], [1, 1], [True, 2], [1]):
            lists, pins, files = fixture()
            lists['construction.cc0.all'] = values
            with self.assertRaises(ValueError):
                audit(lists, pins, files)

    def test_missing_extra_and_ambiguous_metadata(self):
        lists, pins, files = fixture()
        for bad in ({'1': files['1']}, dict(files, extra=[]), {**files, '2': files['2']*2}):
            with self.assertRaises(ValueError):
                audit(lists, pins, bad)

    def test_bad_url(self):
        lists, pins, files = fixture()
        files['1'][0]['extmetadata']['LicenseUrl']['value'] = 'wrong'
        self.assertEqual(audit(lists, pins, files)['construction']['matching_license_fields'], 0)


class Profiles(unittest.TestCase):
    def test_union_and_profile_outside_selected(self):
        groups, flags = [], []
        names = {n: n for n in ('cake', 'food', 'person')}
        labels = [label('a', 'cake'), label('a', 'person'), label('a', 'food', '0.0'),
                  label('b', 'cake'), label('c', 'cake')]
        for split, rows, info in [
            ('validation', labels, [record('a'), record('b', 'p'), record('c', 'q')]),
            ('test', [label('d', 'cake')], [record('d', 'r'), record('e', 'p')]),
        ]:
            flags.append({})
            result, _ = split_counts(rows, [], [dict(v, Subset=split) for v in info],
                                     split, names, diagnostic=flags[-1])
            groups.append(result)
        data = separation(groups, flags)
        self.assertEqual(data['validation']['flagged'], 1)
        self.assertEqual(data['validation']['both_flags'], 1)
        self.assertEqual(data['validation']['remaining'], 2)
        self.assertEqual(data['validation']['exclusive_profiles'], 1)
        self.assertEqual(data['shared_profiles_full_source'], 1)
        self.assertEqual(data['after_flags']['profiles_in_both'], 0)

    def test_missing_profile_outside_dishes(self):
        with self.assertRaises(ValueError):
            split_counts([], [], [record('a', '')], 'test', {}, diagnostic={})
