import json
import unittest

from housing import EXPECTED, TERMS, inspect, query


def fixture():
    lists = {t: dict(query=query(t), pageids=[], total=0, complete=True) for t in TERMS}
    lists[TERMS[0]].update(pageids=[1, 2, 3], total=3)
    lists[TERMS[1]].update(pageids=[2, 4], total=2)
    prior = {'1': 'a'*40}
    pages = {}
    for i, license_key in [(2, 'cc0'), (3, 'by'), (4, 'cc0')]:
        name, url = EXPECTED[license_key]
        meta = dict(Artist=dict(value='private name'), LicenseShortName=dict(value=name),
                    LicenseUrl=dict(value=url))
        pages[str(i)] = dict(rev=i, imageinfo=[dict(sha1='a'*40, mime='image/jpeg', extmetadata=meta)])
    return lists, prior, pages


class Housing(unittest.TestCase):
    def test_duplicates_and_privacy(self):
        r = inspect(*fixture())
        self.assertEqual((r['unique_pages'], r['additional_pages'], r['additional_matching_fields']),
                         (4, 3, 3))
        self.assertEqual((r['distinct_hashes'], r['hashes_seen_before']), (1, 1))
        self.assertEqual(r['largest_artist_field_count'], 3)
        self.assertEqual(r['searches'][TERMS[0]]['largest_field'], 2)
        self.assertNotIn('private name', json.dumps(r))
        self.assertIsNone(r['qualified_groups'])

    def test_short_name_alone_does_not_count(self):
        lists, prior, pages = fixture()
        del pages['2']['imageinfo'][0]['extmetadata']['LicenseUrl']
        self.assertEqual(inspect(lists, prior, pages)['additional_matching_fields'], 2)

    def test_incomplete(self):
        for changes in (dict(pageids=[1, 2, 2]), dict(total=2), dict(complete=False), dict(query='other')):
            lists, prior, pages = fixture()
            lists[TERMS[0]].update(changes)
            with self.assertRaises(ValueError):
                inspect(lists, prior, pages)

    def test_missing_metadata(self):
        lists, prior, pages = fixture()
        del pages['4']
        with self.assertRaises(ValueError):
            inspect(lists, prior, pages)

    def test_revision_and_original_required(self):
        lists, prior, pages = fixture()
        pages['2']['rev'] = None
        with self.assertRaises(ValueError):
            inspect(lists, prior, pages)
        pages['2']['rev'] = 1
        prior['1'] = ''
        with self.assertRaises(ValueError):
            inspect(lists, prior, pages)
