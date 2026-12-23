import unittest
import generator_r4_checks as g
from test_properties_r2 import fixture
from contract_v2 import canonical
import reference as ref


def assignments(d):
    # Stable synthetic physical place identifiers independent of geocoder labels.
    return {a['id']:dict(actor='s-owner',place='s-home' if a['id'].startswith('s-h') else 's-place-'+a['id'].split('-')[1]) for a in d['assets']}


class Travel(unittest.TestCase):
    def test_feasible(self):
        d=ref.load(fixture());self.assertEqual(g.verify_travel(canonical(d),assignments(d))['status'],'PASS')

    def test_impossible_and_shared(self):
        d=ref.load(fixture());h=next(a for a in d['assets'] if a['id']=='s-h1');a=next(a for a in d['assets'] if a['id']=='s-e1-0');h['captured_at']=a['captured_at'];x=assignments(d)
        self.assertEqual(g.verify_travel(canonical(d),x)['status'],'INVALID_GENERATOR')
        x['s-h1']['actor']='s-shared';self.assertEqual(g.verify_travel(canonical(d),x)['status'],'PASS')

    def test_unmeasured_and_incomplete(self):
        d=ref.load(fixture());d['assets'][0]['captured_at']=None;x=assignments(d)
        self.assertEqual(g.verify_travel(canonical(d),x)['status'],'UNMEASURED')
        x.pop(d['assets'][0]['id'])
        with self.assertRaises(ValueError):g.verify_travel(canonical(d),x)


if __name__=='__main__':unittest.main()
