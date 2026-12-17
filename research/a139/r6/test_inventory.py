import os
import json
import unittest
from inventory import BASE, PINS, read, reconcile


class Counts(unittest.TestCase):
    def setUp(self):
        self.c = json.loads(read(BASE/'research/a139/r6/contract.json', PINS[0]))
        self.table = read(BASE/'handoffs/chatgpt-20261216-A139-DATENREIFE.md', PINS[1])
        self.extra = json.loads(read(os.environ.get('A140_COMMONS', BASE/'handoffs/A140-ZAEHLUNG-ALBEN-r2/commons.json'), PINS[2]))['commons']

    def run_counts(self):
        return reconcile(self.c, self.table, self.extra)['labels']

    def test_inventory(self):
        rows = self.run_counts()
        self.assertEqual(len(rows),23)
        self.assertEqual([rows[k]['commons'] for k in ('animal.wildlife','home.renovation',
            'misc.architecture','misc.art','misc.landmark','nature.sunset',
            'vehicle.motorcycle','work.construction')],[9,62,904,1170,5530,2196,676,605])
        self.assertTrue(all(r['qualified_groups'] is None for r in rows.values()))

    def test_proxies(self):
        rows = self.run_counts()
        self.assertEqual(rows['food.dish']['oi_broad_food'],7865)
        self.assertIsNone(rows['food.dish']['oi_direct'])
        self.assertEqual({k:r['raw_gap_in_counted_direct_pools'] for k,r in rows.items()
                          if r['raw_gap_in_counted_direct_pools']},
                         {'food.dish':275,'home.renovation':538})

    def test_missing_label(self):
        del self.extra['misc.art']
        with self.assertRaises((KeyError,ValueError)):
            self.run_counts()

    def test_impossible_intersection(self):
        self.extra['animal.wildlife']['by_q5']['count']=3
        with self.assertRaises(ValueError):
            self.run_counts()

    def test_duplicate(self):
        self.table+='\n'+next(x for x in self.table.splitlines() if x.startswith('|animal.cat|'))
        with self.assertRaises(ValueError):
            self.run_counts()

    def test_pin(self):
        with self.assertRaises(ValueError):
            read(BASE/'research/a139/r6/contract.json',PINS[1])
