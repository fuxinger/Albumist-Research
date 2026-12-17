import hashlib
from pathlib import Path
import tempfile
import unittest

from gaps import bounds, recount


class Gaps(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.words=['pizza','cake','sushi','soup']
        self.files={
            'oidv7-class-descriptions.csv':'p,Person\nf,Food\nx,Pizza\ny,Cake\ns,Soup\n',
            'validation-annotations-bbox.csv':'ImageID,LabelName\nb,p\n',
            'test-annotations-bbox.csv':'ImageID,LabelName\n',
            'oidv7-val-annotations-human-imagelabels.csv':
                'ImageID,LabelName,Confidence\na,x,1\na,x,1\na,y,1\na,f,1\nb,y,1\nc,f,1\nd,x,0\n',
            'oidv7-test-annotations-human-imagelabels.csv':'ImageID,LabelName,Confidence\ne,y,1\n'}
        self.write()

    def write(self):
        self.pins={}
        for name,value in self.files.items():
            (self.root/name).write_bytes(value.encode())
            self.pins[name]=hashlib.sha256(value.encode()).hexdigest()

    def count(self):
        return recount(self.root,self.pins,['Person'],self.words)

    def test_duplicates_people_and_food(self):
        r=self.count()
        self.assertEqual(r['unique_candidates'],2)
        self.assertEqual(r['validation']['also_food'],1)
        self.assertEqual(r['test']['outside_food'],1)
        self.assertEqual(r['validation']['by_name'],dict(cake=1,pizza=1,soup=0))
        self.assertEqual(r['unmapped'],['sushi'])

    def test_split_overlap(self):
        self.files['oidv7-test-annotations-human-imagelabels.csv']+='a,x,1\n'
        self.write()
        with self.assertRaisesRegex(ValueError,'both splits'):
            self.count()

    def test_changed_input(self):
        (self.root/'test-annotations-bbox.csv').write_text('')
        with self.assertRaisesRegex(ValueError,'SHA mismatch'):
            self.count()

    def test_person_map_absent(self):
        self.files['oidv7-class-descriptions.csv']='x,Pizza\n'
        self.write()
        with self.assertRaisesRegex(ValueError,'person categories'):
            self.count()

    def test_optimism_is_not_qualification(self):
        a=bounds([38,24],{'Brick':381,'Toolbox':1},600)
        self.assertEqual((a['direct_raw_gap'],a['missing_even_at_ceiling']),(538,156))
        b=bounds([374,231],{'Tractor':100,'Bulldozer':32},600)
        self.assertEqual((b['commons_min_distinct'],b['commons_max_distinct']),(374,605))
        self.assertIsNone(b['qualified_groups'])
