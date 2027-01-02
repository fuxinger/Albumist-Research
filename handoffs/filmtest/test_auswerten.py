import unittest
from auswerten import lesen, pruefe


def basis(n):
    z = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    return z[n//1296]+z[n//36%36]+z[n%36]


def zeile(i, gewinner='X', xzuerst=True, typ='T', sek=None, maske=3, grund='  Äh…  '):
    folge = 'XY' if xzuerst else 'YX'
    wahl = folge.index(gewinner)+1 if gewinner else 0
    werte = sek if sek is not None else [1200 if f=='X' else 1150 for f in folge]
    teile = [typ, f'{i:012X}', f'{folge[0]}{wahl}{maske}', *map(basis,werte)]
    pruef = int(''.join(teile),36)%97
    return '-'.join(teile)+f'-{pruef:02d} '+grund


def reihe(ja=18, zuerst=12):
    return [zeile(i,'X' if i<ja else 'Y',i<zuerst) for i in range(24)]


def wert(rows,ziel='X'):
    return pruefe(rows,120,115,ziel)


class Blind(unittest.TestCase):
    def test_schwelle(self):
        for ja in (17,18,24):
            a = wert(reihe(ja))
            self.assertEqual(a['automatisch'],ja)
            self.assertEqual(a['urteil'],'bestanden' if ja>=18 else 'nicht bestanden')
            self.assertEqual(a['warum'][0]['text'],'  Äh…  ')
            self.assertEqual(wert(reihe(ja),'Y')['automatisch'],24-ja)

    def test_keine_zwischenstaende(self):
        a = wert(reihe()[:-1])
        self.assertEqual(a['noch_noetig'],1)
        for k in ('automatisch','warum','reihenfolge','automatisch_zuerst'):
            self.assertNotIn(k,a)

    def test_erste_24(self):
        a = wert([zeile(91,typ='P'), 'kaputt']+reihe(17)+[zeile(93)])
        self.assertEqual(a['urteil'],'nicht bestanden')
        self.assertEqual((a['vorprobenzeilen'],a['weitere_stimmen']),(1,1))
        self.assertEqual(a['ausgeschlossen'],[[2,'Format']])

    def test_doppelt(self):
        a = wert(reihe()*2)
        self.assertEqual((a['gueltig'],a['kopien']),(24,24))
        self.assertEqual(wert(reihe()+[zeile(0,'Y')])['urteil'],'kein Urteil')

    def test_abbruch(self):
        a = wert([zeile(80,None,sek=[0,0],maske=0),zeile(81,None,sek=[1200,0],maske=1),
                  zeile(82,None)]+reihe())
        self.assertEqual(a['abbruchbelege']['X'],3)
        self.assertEqual(a['gueltig'],24)

    def test_schief(self):
        for n in (0,7,8,12,16,17,24):
            a = wert(reihe(18,n)+[zeile(55)])
            self.assertEqual(a['urteil'],'bestanden' if 8<=n<=16 else 'kein Urteil')

    def test_zeiten(self):
        for r in [zeile(1,sek=[1180,1150]),zeile(1,sek=[1200,1152]),
                  zeile(1,sek=[1200,0],maske=1),zeile(1,maske=2)]:
            self.assertEqual(wert([r])['gueltig'],0)

    def test_tippfehler(self):
        original = zeile(5)
        for i,k in enumerate(original.split(' ')[0]):
            if k!='-':
                with self.assertRaises(ValueError):
                    lesen(original[:i]+('1' if k=='0' else '0')+original[i+1:],dict(X=120,Y=115))
