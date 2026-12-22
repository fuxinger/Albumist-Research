import unittest
import prepare_panel as p
from test_panel_r4 import PINS
from collections import Counter
import reference as ref

class Prepare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.files,cls.manifest=p.build(**PINS)

    def test_hashes_and_no_truth_in_input(self):
        for row in self.manifest['cases']:
            case=row['case']
            for dir,key in [('reference','fixture_sha256'),('truth','truth_sha256'),('input','input_sha256'),('actions','actions_sha256')]:
                self.assertEqual(p.digest(self.files[dir+'/'+case+'.json']),row[key])
            i=ref.strict_json(self.files['input/'+case+'.json']);ref.obj(i,'schema data_class test_clock assets albums settings burst_ids')
            self.assertEqual(set(i['burst_ids']),{x['id'] for x in i['assets']})
        self.assertEqual(len(self.files),len(self.manifest['cases'])*4)

    def test_confirmed_home_is_action_not_oracle(self):
        for case,n in [('sparse-home',0),('sparse-home-confirmed',1)]:
            actions=ref.strict_json(self.files['actions/'+case+'.json'])
            self.assertEqual(len(actions['confirmed_home_locations']),n)
            self.assertNotIn('expected_trip_proposals',actions)

    def test_burst_observation(self):
        i=ref.strict_json(self.files['input/media.json']);c=Counter(x for x in i['burst_ids'].values() if x is not None)
        self.assertEqual(c,{'s-burst':3})

if __name__=='__main__':unittest.main()
