import copy
import unittest
from detail_pairs import measured_details


def observation():
    return dict(trip_details=[dict(trip_key='a',city='c',country='x',title_kind='default',title_country='x',title_year=2025)],
                question_details=[dict(question_key='q',city='c',country='x')],
                country_folders=[dict(key='x',trip_keys=['a'])],
                ring_ids=dict(counted=['1','2'],sorted=['1'],not_sorted=['2']))


class Details(unittest.TestCase):
    def test_equal_measured(self):
        a=observation();r=measured_details(a,copy.deepcopy(a))
        self.assertEqual(r['status'],'PASS');self.assertEqual(r['checks'],11)

    def test_measured_difference(self):
        a=observation();b=copy.deepcopy(a)
        b['trip_details'][0]['title_year']=2026;b['question_details'][0]['city']='other'
        b['ring_ids']['sorted']=[]
        r=measured_details(a,b)
        self.assertEqual(r['status'],'FINDING')
        self.assertEqual(r['findings'],{'TITLE_YEAR':1,'QUESTION_DETAILS_CITY':1,'RING_IDS_SORTED':1})

    def test_absence_not_empty(self):
        a=observation();b=copy.deepcopy(a);a['country_folders']=None;b['country_folders']=[]
        r=measured_details(a,b)
        self.assertEqual(r['status'],'UNMEASURED');self.assertEqual(r['unknown'],{'COUNTRY_FOLDERS':1})
        self.assertEqual(r['findings'],{})

    def test_partial_detail(self):
        a=observation();b=copy.deepcopy(a);b['trip_details'][0]['city']=None
        r=measured_details(a,b)
        self.assertEqual(r['status'],'UNMEASURED');self.assertEqual(r['unknown'],{'TRIP_DETAILS_CITY':1})

    def test_custom_title_not_assumed(self):
        a=observation();b=copy.deepcopy(a);a['trip_details'][0]['title_kind']=b['trip_details'][0]['title_kind']='custom'
        self.assertEqual(measured_details(a,b)['unknown'],{'TITLE_TEXT_NOT_EXPORTED':1})

    def test_order_irrelevant(self):
        a=observation();b=copy.deepcopy(a);b['ring_ids']['counted'].reverse()
        self.assertEqual(measured_details(a,b)['status'],'PASS')

    def test_missing_group_not_matched(self):
        a=observation();b=copy.deepcopy(a);b['question_details']=[]
        self.assertEqual(measured_details(a,b)['unknown'],{'QUESTION_DETAILS_UNMATCHED_GROUPS':1})

    def test_all_unmeasured(self):
        a={k:None for k in observation()};r=measured_details(a,a)
        self.assertEqual(r['status'],'UNMEASURED');self.assertEqual(r['checks'],0)


if __name__=='__main__':unittest.main()
