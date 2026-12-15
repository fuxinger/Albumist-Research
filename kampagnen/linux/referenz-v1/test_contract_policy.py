import unittest
from datetime import date
from contract_policy import home_days, separated, aliased_home_keys


def episode(start='2024-01-01', end='2024-01-04', city='s-X', purpose='vacation', answer='none'):
    return dict(start=start, end=end, destination={'city': city}, purpose=purpose, answer=answer)


class ContractTests(unittest.TestCase):
    def test_strict_gap(self):
        a, b = episode(), episode('2024-01-07', '2024-01-10')
        for days, result in [(set(), False), ({date(2024,1,4)}, False), ({date(2024,1,7)}, False), ({date(2024,1,5)}, True)]:
            with self.subTest(days=days):
                self.assertEqual(separated(a,b,days),result)
                self.assertEqual(separated(b,a,days),result)
    def test_home_evidence(self):
        a = dict(id='s-p',kind='photo',subtypes=[],location={'lat':0,'lon':0})
        d = {'assets':[a], 'truth':{'home_assets':['s-p']}}
        dates={'s-p':date(2024,1,5)}
        self.assertEqual(home_days(d,dates,{'s-p'}),set(dates.values()))
        self.assertEqual(home_days(d,dates,set()),set())
        for mutation in ({'kind':'video'},{'subtypes':['screenshot']},{'location':None}):
            d['assets']=[a|mutation]
            self.assertEqual(home_days(d,dates,{'s-p'}),set())
    def test_alias_only_random_profile_and_away(self):
        d={'provenance':{'profile':'random-library'},'truth':{'home_cities':['s-X'], 'episodes':[episode()]}}
        self.assertEqual(aliased_home_keys(d),{'s-X'})
        for profile in ('handwritten','z207-stratified'):
            d['provenance']['profile']=profile
            self.assertEqual(aliased_home_keys(d),set())
        d['provenance']['profile']='random-library'
        d['truth']['episodes']=[episode(city='s-Y'),episode(purpose='everyday'),episode(answer='home')]
        self.assertEqual(aliased_home_keys(d),set())

if __name__ == '__main__': unittest.main()
