import json, unittest

import numpy as np

from albumregel import punkte, punkte_einzeln
from daten import MOTIVE, Tabelle
from lernen import grenze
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


def satz(ja, unklar, nein, alle_ja, alle_nein):
    """Zahlen im Album und Zahl aller richtigen und falschen Fotos → wie vergleich()."""
    v = lambda a, b: {"wert": a / b, "von": b} if b else None
    return {"gefunden": v(ja, alle_ja), "falsch": v(nein, alle_nein), "richtig_im_album": v(ja, ja + nein), "klar_im_album": v(ja, ja + unklar + nein), "ja_unklar_nein": [ja, unklar, nein]}


def paar(neu, heute=(0, 0, 0), alle=(100, 1900), fremd=0):
    return {"neu": satz(*neu, *alle), "heute": satz(*heute, *alle), "fremd": {"hund": fremd}}


def gewinn(wert, unten):
    return {"wert": wert, "intervall": [unten, 1]}


class Urteil(unittest.TestCase):
    def pruefe(self, erwartet, *a, **k):
        name, dagegen = urteil(*a, **k)
        self.assertEqual((name, dagegen), ("bleibt wie heute" if erwartet else "umstellen", erwartet))

    def test_haeufige_motive(self):
        gut = gewinn(.4, .2)
        self.pruefe([], False, gut, paar((60, 10, 4)))
        self.pruefe(["findet nicht sicher mehr"], False, gewinn(.4, -.01), paar((60, 10, 4)))
        self.pruefe(["findet nicht sicher mehr"], False, gewinn(.09, .05), paar((60, 10, 4)))
        self.pruefe(["findet nicht sicher mehr"], False, None, paar((60, 10, 4)))
        self.pruefe(["zu viele falsche Fotos"], False, gut, paar((90, 0, 8)))
        self.pruefe(["zu wenige richtige im Album"], False, gut, paar((30, 0, 7)))

    def test_so_gut_wie_heute_reicht_nur_bei_grossem_album(self):
        self.pruefe([], False, gewinn(.4, .2), paar((30, 0, 7), heute=(16, 0, 6)))
        self.pruefe(["zu wenige richtige im Album"], False, gewinn(.4, .2), paar((30, 0, 7), heute=(5, 0, 5)))

    def test_unklare_fotos_fuellen_kein_album(self):
        self.pruefe(["Motiv oft nur klein oder im Hintergrund"], False, gewinn(.4, .2), paar((48, 64, 5)))
        self.pruefe([], False, gewinn(.4, .2), paar((48, 40, 5)))

    def test_seltene_motive_brauchen_ein_stimmiges_album(self):
        gut, sauber, rar = gewinn(.6, .4), paar((40, 5, 3), alle=(50, 490)), (5, 1985)
        self.pruefe([], True, gut, paar((4, 0, 3), alle=rar), sauber)
        # die Fälle der Zweitprüfung: vier richtige Pferde neben neun falschen; Hunde im Katzen-Album
        self.pruefe(["zu viele falsche Fotos", "nicht mehr richtige als falsche Fotos"], True, gut, paar((4, 0, 9), alle=rar), sauber)
        self.pruefe(["nicht mehr richtige als falsche Fotos"], True, gut, paar((4, 0, 4), alle=rar), sauber)
        self.pruefe(["fremde Motive im Album"], True, gut, paar((4, 0, 1), alle=rar), paar((40, 5, 10), alle=(50, 490)))
        self.pruefe(["fremde Motive im Album"], True, gut, paar((4, 0, 1), alle=rar), paar((40, 5, 8), alle=(50, 490), fremd=8))  # 8 von 51 Hunden
        self.pruefe([], True, gut, paar((4, 0, 1), alle=rar), paar((40, 5, 8), alle=(50, 490), fremd=3))
        self.pruefe(["fremde Motive im Album"], True, gut, paar((4, 0, 1), alle=rar), None)
        self.pruefe([], True, gut, paar((0, 0, 0), alle=rar), sauber)

    def test_stoerer(self):
        k = lambda unten, heute, neu, mehr: urteil_stoerer(gewinn(.03, unten), heute, neu, {"wert": mehr})[1]
        self.assertEqual(k(.02, 20, 18, .05), [])
        self.assertEqual(k(.02, 20, 17, .05), ["erkennt weniger Dokumente"])
        self.assertEqual(k(.02, 20, 20, -.01), ["erkennt weniger Störer"])
        self.assertEqual(k(0., 20, 20, .05), ["verliert nicht sicher weniger gute Fotos"])


def tafel(quelle, wahr, kuh=0):
    """Tabelle mit den Überkreuz-Punkten n, n-1, …, 1: das erste Foto passt am besten. Die Fotos vor `kuh` haben das Label cow."""
    n = len(quelle)
    w = np.zeros((n, len(MOTIVE)), np.int8)
    for t, v in wahr.items():
        w[:, MOTIVE.index(t)] = v
    return Tabelle(namen=["cow"], id=np.arange(n), quelle=np.array(quelle), wahr=w, gespeichert=(np.arange(n)[:, None] < kuh).astype("f4")), np.arange(n, 0, -1.)


class Grenze(unittest.TestCase):
    def test_falsche_reisefotos(self):
        d, p = tafel(["reise"] * 3000, {"meer": [1] * 50 + [0] * 2950, "pferd": [1] * 50 + [0] * 2950})
        r = np.ones(3000, bool)
        self.assertEqual(int((p > grenze(d, "meer", p, r)).sum()), 50 + 5)  # höchstens 2 je 1.000
        self.assertEqual(int((p > grenze(d, "pferd", p, r)).sum()), 50 + 2)  # selten: höchstens 1 je 1.000

    def test_hunde_nicht_ins_katzen_album(self):
        hund = [0] * 100 + [1] * 200 + [0] * 29700
        d, p = tafel(["coco"] * 30000 + ["reise"] * 3000, {"katze": [1] * 100 + [0] * 32900, "hund": hund + [0] * 3000})
        drin = p > grenze(d, "katze", p, d.quelle == "reise")
        self.assertEqual(int(drin[100:300].sum()), 4)  # 2 von 100 Hunden, nicht 2 von 1.000 aller Bilder
        self.assertTrue(drin[:100].all())

    def test_kuehe_nicht_ins_pferde_album(self):
        d, p = tafel(["coco"] * 30000 + ["reise"] * 3000, {"pferd": [0] * 33000}, kuh=200)
        self.assertEqual(int((p > grenze(d, "pferd", p, d.quelle == "reise")).sum()), 4)

    def test_nirgends_klar_genug(self):
        d, p = tafel(["reise"] * 2000, {"seen": [1] * 4 + [-1] * 40 + [0] * 1956})
        self.assertEqual(int((p > grenze(d, "seen", p, np.ones(2000, bool))).sum()), 9)
        d, p = tafel(["reise"] * 2000, {"seen": [-1] * 5 + [0] * 1995})  # kleines Album: bleibt bei der Grenze für falsche Fotos
        self.assertEqual(int((p > grenze(d, "seen", p, np.ones(2000, bool))).sum()), 5 + 1)

    def test_unklare_heben_die_schwelle(self):
        d, p = tafel(["reise"] * 2000, {"auto": [1] * 30 + [-1] * 60 + [1] * 5 + [0] * 1905})
        self.assertEqual(int((p > grenze(d, "auto", p, np.ones(2000, bool))).sum()), 50)  # 30 von 50 klar


if __name__ == "__main__":
    unittest.main()
