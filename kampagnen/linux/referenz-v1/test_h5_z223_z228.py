import unittest
from h5_z223_z228 import grid, make_case, expectation, response_effect

class H5Tests(unittest.TestCase):
    def test_grid(self):
        cases=list(grid());self.assertEqual(len(cases),22)
        for name,d in cases[:18]:
            with self.subTest(name=name):
                result=expectation(d);n=int(name.rsplit('-',1)[1])
                self.assertEqual(len(result['trips']),n)
                self.assertEqual(result['question'],'REQUIRED_BY_E30_53')
                self.assertEqual(sum(map(len,result['trips'])),n*64)
                self.assertIsNone(result['city'])
                self.assertLess(result['home_days'],n*8)
    def test_short(self):
        for n in (2,3):
            with self.subTest(n=n):
                e=expectation(make_case([10,130,250][:n],2,30))
                self.assertEqual(len(e['trips']),2 if n==2 else 0)
                self.assertEqual(len(e['city_members']),48 if n==3 else 0)
                self.assertEqual(e['question'],'NOT_REQUIRED_BY_H5')
    def test_home_answer(self):
        e=expectation(make_case([10,80,150,220],8,30,response='home'))
        self.assertEqual(len(e['trips']),0);self.assertEqual(len(e['forbidden']),4)
        self.assertEqual(response_effect('home')['ordinary_home_trip'],False)
        self.assertIsNone(response_effect('home')['vacation_trip'])
    def test_travel_answer(self):
        e=response_effect('travel');self.assertTrue(e['vacation_trip']);self.assertIsNone(e['repeat_question'])
    def test_close_arrivals(self):
        e=expectation(make_case([10,15,20,25],4,1))
        self.assertEqual(len(e['trips']),4);self.assertEqual(e['question'],'R1_PENDING_LT28_DAY_SPAN')
    def test_no_home_photos_no_disappearance(self):
        d=make_case([10,80,150,220],8,30);home=set(d['truth']['home_assets']);d['assets']=[a for a in d['assets'] if a['id'] not in home];d['truth']['home_assets']=[]
        e=expectation(d);self.assertEqual(len(e['trips']),4);self.assertEqual(e['separators'],0)
    def test_reject_out_of_domain(self):
        d=make_case([10,11,12],4,30)
        with self.assertRaises(ValueError):expectation(d)
    def test_deterministic(self):
        self.assertEqual(list(grid()),list(grid()));self.assertEqual(len({d['provenance']['seed'] for _,d in grid()}),22)

if __name__=='__main__':unittest.main()
