import unittest
from xml.etree import ElementTree
import numpy as np
from messen import ROOT, H, KENN, lesen, gruppe, foto, radius, auswerten, tafel
from tabelle import patch


class TestProfile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arten = lesen('profile.json')
        cls.ds = lesen('messungen.json')
        cls.vorgaben = lesen('baeume.json')['arten']

    def test_nummern(self):
        self.assertEqual(len(self.arten),20)
        nr = {a['nummer']:a['name'] for a in self.arten}
        self.assertEqual(sorted(nr),[1,2,3,4,5]+list(range(12,27)))
        self.assertEqual([nr[i] for i in range(1,6)],['Lärche','Fichte','Waldkiefer','Buche','Eiche'])

    def test_quellen(self):
        self.assertEqual(len(self.ds),len(set(x['id'] for x in self.ds)))
        self.assertEqual(len(self.ds),len(set(x['url'] for x in self.ds)))
        for d in self.ds:
            self.assertRegex(d['lizenz'],r'^(Public domain|CC0|CC BY [234]\.\d)$')
            self.assertTrue(d['urheber'] and d['recht'])
            self.assertTrue(d['url'].startswith('https://commons.wikimedia.org/wiki/File:'))
            self.assertTrue(0<=d['oben']<d['ansatz']<=d['boden'])
            self.assertEqual(len(d['breiten']),10)
            self.assertTrue(0<min(d['breiten'])<=max(d['breiten'])<=200)
            v = foto(d)
            self.assertEqual(max(v[:32]),1)
            self.assertLess(v[33],v[34])

    def test_trennung(self):
        ids = []
        for a,b in zip(self.arten,self.vorgaben):
            for stand in ['wald','frei']:
                g = a[stand]
                self.assertEqual(g,gruppe(b,self.ds[::-1],stand))
                ids.extend(g['lernen']+g['pruefen'])
                self.assertIn(len(g['lernen'])-len(g['pruefen']),[0,1])
                # Testwerte ändern, ohne die Zuordnung zu ändern.
                andere = [dict(d,breiten=[1]*10) if d['id'] in g['pruefen'] else d for d in self.ds]
                self.assertEqual(g,gruppe(b,andere,stand))
        self.assertCountEqual(ids,[d['id'] for d in self.ds])

    def test_quantile(self):
        for a in self.arten:
            for stand in ['wald','frei']:
                g = a[stand]
                r = radius(g)
                self.assertEqual(len(r),32)
                self.assertTrue(((0<=r)&(r<=1)).all())
                self.assertEqual((r[0],r[-1]),(0,0))
                if g['n']<10:
                    self.assertIsNone(g['p10'])
                    self.assertIsNone(g['p90'])
                    self.assertNotIn('median',g)
                    continue
                self.assertTrue(np.all((g['p10']<=r)&(r<=g['p90'])))
                v = [foto(d) for d in self.ds if d['id'] in g['lernen']]
                self.assertTrue(np.allclose(np.median(v,axis=0),np.r_[r,[g[k] for k in KENN]],atol=5.1e-7))

    def test_tafel(self):
        bild = tafel(self.arten)
        self.assertEqual(bild,(ROOT/'umrisse.svg').read_text())
        self.assertEqual(len(ElementTree.fromstring(bild).findall('.//{*}polyline')),20)
        self.assertEqual(bild.count('<polygon '),2*sum(a['frei']['n']>=10 for a in self.arten))

    def test_auswertung(self):
        self.assertEqual(auswerten(self.arten,self.ds),lesen('werte.json'))
        for e in lesen('werte.json'):
            self.assertEqual(e['n'],len(e['prognosen']))
            self.assertTrue(0<=e['treffer']<=e['n'])

    def test_patch(self):
        self.assertEqual(patch(self.arten),(ROOT/'umriss.patch').read_text())
        for a in self.arten:
            r = radius(a['frei'])
            start = H[np.flatnonzero(r)[0]-1]
            mitte = (1+start)/2
            halb = max((1-start)/2,max(abs(H[H>=start]-mitte)/
                       (1.16*np.sqrt(1-(r[H>=start]/1.22)**2)))+.002)
            x = np.linspace(start,1,1001)
            d = (np.interp(x,H,r)/1.22)**2+((x-mitte)/(1.16*halb))**2
            self.assertLessEqual(max(d),1)


if __name__=='__main__':
    unittest.main()
