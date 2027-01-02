import base64
import json
import unittest
from pathlib import Path
import numpy as np
from baum import ARTEN,baum,stufen,zuordnung
from ansehen import gltf
from wald import SATZ,blende
from fotoprobe import masse


class Wald(unittest.TestCase):
    def test_geometrie(self):
        for i in range(20):
            for alter in range(3):
                formen = set()
                for seed in range(100,106):
                    for s,limit in enumerate((4000,600,60,2)):
                        b = baum(i,alter,seed,s)
                        p,f,w = b['punkte'],b['flaechen'],b['wind']
                        self.assertTrue(np.all(np.isfinite(p)))
                        self.assertEqual(p.shape,b['farben'].shape)
                        self.assertTrue(0<len(f)<=limit and f.max()<len(p))
                        self.assertEqual(len(w),len(p))
                        self.assertTrue(0<=w.min()<=w.max()<=1 and w.min()==0)
                        self.assertAlmostEqual(float(np.ptp(p[:,0])),2*b['radius'],places=4)
                        self.assertAlmostEqual(float(p[:,2].max()),b['hoehe'],places=4)
                        if s==0:
                            formen.add(p.tobytes())
                        if s==3:
                            self.assertTrue(0<b['maske'].sum()<4096)
                self.assertEqual(len(formen),6)

    def test_jahreszeit(self):
        for i,a in enumerate(ARTEN):
            kalt,warm = baum(i,monat=1),baum(i,monat=7)
            if a['laub']!='immer':
                self.assertGreater(kalt['sonne'],warm['sonne'])
            self.assertTrue(0<=warm['innen_dunkel']<=1)
            for s in range(4):
                self.assertEqual(gltf(baum(i,stufe=s)),gltf(baum(i,stufe=s)))

    def test_gltf(self):
        for s in range(4):
            b = baum(1,1,100,s)
            doc = json.loads(gltf(b))
            buf = base64.b64decode(doc['buffers'][0]['uri'].split(',')[1],validate=True)
            self.assertEqual(len(buf),doc['buffers'][0]['byteLength'])
            for a in doc['accessors']:
                v = doc['bufferViews'][a['bufferView']]
                self.assertEqual(v['byteOffset']%4,0)
                self.assertLessEqual(v['byteOffset']+v['byteLength'],len(buf))
                self.assertEqual(v['byteLength'],a['count']*(2 if a['componentType']==5123 else 4)*
                                 dict(VEC2=2,VEC3=3,SCALAR=1)[a['type']])
            if s==1:
                self.assertEqual(gltf(b),Path('baum.gltf').read_text())

    def test_blende(self):
        self.assertEqual(SATZ.itemsize,32)
        for h in range(240):
            self.assertAlmostEqual(sum(w for _,w in stufen(h)),1.)
        for i,h in enumerate((160,48,16)):
            self.assertEqual(stufen(h),[(i,.5),(i+1,.5)])
            ma = [np.ones((2,2))*j for j in range(4)]
            self.assertAlmostEqual(blende(h,ma)[0,0],i+.5)
            self.assertLess(abs(blende(h-.001,ma)[0,0]-blende(h+.001,ma)[0,0]),.001)

    def test_anschluss(self):
        for form,ton,art in [(0,4.2,10),(0,5.9,7),(1,9.3,5),(1,2.4,3),
                             (1,3.8,2),(0,7.2,None),(2,0,0),(6,0,16)]:
            i,werte = zuordnung([0,0,10,2,12,form,.1,ton])
            self.assertEqual(i,art)
            if i is not None:
                self.assertEqual(baum(i,**werte)['radius'],2)

    def test_maske(self):
        np.testing.assert_allclose(masse(np.ones((10,5)),.2),[.5,.2,.5])
        with self.assertRaises(ValueError):
            masse(np.zeros((10,10)),.3)
