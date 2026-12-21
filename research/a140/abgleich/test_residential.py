import json
import unittest

from residential import EXPECTED, audit, context, unique_pairs


def row(title='File:Kitchen.jpg', text='|description=Kitchen renovation project\n{{self|cc-zero}}'):
    name, url = EXPECTED['cc0']
    meta = dict(Artist=dict(value='private credit'), LicenseShortName=dict(value=name),
                LicenseUrl=dict(value=url))
    return dict(title=title, text=text, rev=1, pool='titles',
                info=dict(sha1='f'*40, extmetadata=meta))


class Residential(unittest.TestCase):
    def test_credit_across_pools_and_privacy(self):
        r = audit({'1': row(), '2': dict(row(title='File:Room'), pool='initial')})
        self.assertEqual((r['pending_review'], r['pending_artist_fields']), (2, 1))
        self.assertEqual((r['kitchen_project_mentions'], r['largest_pending_field']), (1, 2))
        self.assertNotIn('private credit', json.dumps(r))
        self.assertIsNone(r['qualified_groups'])

    def test_both_flags_only_once(self):
        r = audit({'1': row('Government_House', 'government house {{cc-zero}} review needed')})
        self.assertEqual((r['flags_both'], r['pending_review']), (1, 0))

    def test_title_alone_is_insufficient(self):
        self.assertIsNone(context('Government House', 'other'))
        self.assertIsNone(context('Mount Carmel', 'Mount Carmel'))
        self.assertEqual(context('Mount Carmel', 'Mount Carmel parish'), 'shrine')

    def test_mismatch_and_missing_credit(self):
        a = row()
        del a['info']['extmetadata']['Artist']
        r = audit({'1': a, '2': row(text='{{cc-by-4.0}}')})
        self.assertEqual((r['pending_unknown_artist'], r['pending_artist_fields']), (1, 0))
        self.assertEqual(r['license_hints']['unresolved'], 1)

    def test_duplicate_keys_and_invalid_revision(self):
        with self.assertRaises(ValueError):
            json.loads('{"1":1,"1":2}', object_pairs_hook=unique_pairs)
        with self.assertRaises(ValueError):
            audit({'1': dict(row(), rev=False)})
