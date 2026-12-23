import json, unittest

import numpy as np

from albumregel import punkte, punkte_einzeln
from daten import Tabelle
from pruefen import urteil, urteil_stoerer


def tabelle(zeilen, namen, utility=None, aesthetik=None):
    n = len(zeilen)
    return Tabelle(namen=namen, id=np.arange(n), gespeichert=np.array([[z.get(k, 0) for k in namen] for z in zeilen], "f4"),
                   utility=np.array(utility or [False] * n), aesthetik=np.array(aesthetik or [0.] * n, "f4"))


class Regel(unittest.TestCase):
    def test_tabelle_und_einzelfoto_rechnen_gleich(self):
        z = np.random.default_rng(3)
        namen = [f"l{k}" for k in range(30)]
        regel = {"achse": -2.5, "gewichte": {n: float(z.normal()) for n in namen[:12]}, "hoechstes_von": namen[10:15], "hoechstes_gewicht": 3.}
        stoerer = {"achse": .3, "gewichte": {n: float(z.normal()) for n in namen[5:9]}, "utility": 1.7, "aesthetik": -2.}
        zeilen = [{n: float(z.uniform(.02, 1)) for n in namen if z.random() < .3} for _ in range(200)] + [{}]
        u, a = [bool(z.random() < .2) for _ in zeilen], [float(z.uniform(-1, 1)) for _ in zeilen]
        d = tabelle(zeilen, namen, u, a)
        np.testing.assert_allclose(punkte(regel, d), [punkte_einzeln(regel, x) for x in zeilen], atol=1e-6)
        np.testing.assert_allclose(punkte(stoerer, d), [punkte_einzeln(stoerer, x, i, j) for x, i, j in zip(zeilen, u, a)], atol=1e-6)

    def test_ohne_labels_bleibt_die_achse(self):
        self.assertEqual(punkte_einzeln({"achse": -4., "gewichte": {"beach": 2.}, "hoechstes_von": ["beach"], "hoechstes_gewicht": 1.}, {}), -4.)


def teil(ja, gewinn, unten, falsch=.001, richtig=.95, vorher=1.):
    k = lambda w: {"wert": w}
    return {"ja": ja, "gewinn": {"wert": gewinn, "intervall": [unten, 1]}, "fest": {"falsch": k(falsch), "richtig_im_album": k(richtig)}, "heute": {"richtig_im_album": k(vorher)}}


class Urteil(unittest.TestCase):
    def test_umstellen_nur_mit_allen_bedingungen(self):
        self.assertEqual(urteil(teil(100, .4, .2), None)[0], "umstellen")
        self.assertEqual(urteil(teil(100, .4, -.01), None)[1], "findet nicht sicher mehr")
        self.assertEqual(urteil(teil(100, .09, .05), None)[1], "findet nicht sicher mehr")
        self.assertEqual(urteil(teil(100, .4, .2, falsch=.0055), None)[1], "zu viele falsche Fotos")
        self.assertEqual(urteil(teil(100, .4, .2, richtig=.8), None)[1], "zu wenige richtige im Album")
        self.assertEqual(urteil(teil(100, .4, .2, richtig=.8, vorher=.7), None)[0], "umstellen")

    def test_seltene_motive_brauchen_ihren_eigenen_satz(self):
        self.assertEqual(urteil(teil(10, .4, .2), None)[1], "zu wenige Fotos für ein Urteil")
        self.assertEqual(urteil(teil(10, .4, .2), teil(20, .4, .2))[1], "zu wenige Fotos für ein Urteil")
        self.assertEqual(urteil(teil(10, .0, .0), teil(50, .4, .2)), ("umstellen", "Satz seltener Motive"))
        # falsche Fotos zählen auch dann im Reise-Satz
        self.assertEqual(urteil(teil(10, .4, .2, falsch=.006), teil(50, .4, .2))[1], "zu viele falsche Fotos")

    def test_stoerer(self):
        k = lambda weniger, unten, mehr: urteil_stoerer({"weniger_gute_verloren": {"wert": weniger, "intervall": [unten, .1]}, "mehr_erkannt": {"wert": mehr}})
        self.assertEqual(k(.04, .02, .05), "umstellen")
        self.assertEqual(k(.04, .02, -.04), "umstellen")
        self.assertEqual(k(.04, .02, -.06), "bleibt wie heute")
        self.assertEqual(k(.04, -.01, .2), "bleibt wie heute")


if __name__ == "__main__":
    unittest.main()
