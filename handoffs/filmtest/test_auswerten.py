import unittest
from auswerten import vorbereiten, pruefe


class Blind(unittest.TestCase):
    def setUp(self):
        self.p = vorbereiten(120, 115, 'Y')
        self.rows = []
        for i, los in enumerate(self.p['plan']):
            folge = 'YX' if int(los, 16) % 2 else 'XY'
            filme = [dict(dauer=d, zeit=d, gesehen=d, ende=True)
                     for d in (self.p['dauer'][k] for k in folge)]
            self.rows.append(dict(los=los, id=str(i), folge=folge, filme=filme,
                                  wahl=folge.index('Y')+1, warum='  Äh…  '))
        self.probe, self.rows = self.rows[:3], self.rows[3:]

    def test_schwelle(self):
        for n in (24, 18, 17):
            for r in self.rows[n:]:
                r.update(wahl=r['folge'].index('X')+1)
            a = pruefe(self.p, self.rows+self.probe)
            self.assertEqual(a['automatisch'], n)
            self.assertEqual(a['urteil'], 'bestanden' if n >= 18 else 'nicht bestanden')
            self.assertEqual(a['warum'][0]['text'], '  Äh…  ')
            self.assertEqual(len(a['vorprobe']), 3)

    def test_kopien(self):
        a = pruefe(self.p, self.rows*2)
        self.assertEqual((a['gueltig'], a['kopien']), (24, 24))
        for r in [dict(self.rows[0], id='extra'), dict(self.rows[0], wahl=3-self.rows[0]['wahl'])]:
            self.assertEqual(pruefe(self.p, self.rows+[r])['urteil'], 'kein Urteil')

    def test_abbruch(self):
        r = dict(self.rows[0], wahl=None, id='ab')
        a = pruefe(self.p, [r]+self.rows[1:])
        self.assertEqual(a['urteil'], 'kein Urteil')
        self.assertEqual(sum(a['abbrueche_nach_erstem_filmtyp'].values()), 1)
        self.assertEqual(pruefe(self.p, [r]+self.rows)['gueltig'], 24)

    def test_schief(self):
        r = self.rows[0]
        self.p['plan']['ffffffff12345'+('0' if r['folge']=='YX' else '1')] = self.p['plan'].pop(r['los'])
        r.update(los=list(self.p['plan'])[-1], folge=r['folge'][::-1], filme=r['filme'][::-1])
        a = pruefe(self.p, self.rows)
        self.assertEqual((a['gueltig'], a['urteil']), (24, 'kein Urteil'))

    def test_zeit(self):
        for f in [dict(zeit=10), dict(gesehen=10), dict(ende=False), dict(dauer=0)]:
            v = self.rows[0]['filme'][1]
            alt = v.copy()
            v.update(f)
            self.assertEqual(pruefe(self.p, self.rows)['urteil'], 'kein Urteil')
            v.update(alt)
