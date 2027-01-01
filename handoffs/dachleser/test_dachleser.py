"""Deterministische künstliche Referenzen. Keine Messung realer Güte."""

import unittest, tempfile
from pathlib import Path
import cv2, numpy as np
from messen import (
    dach,
    vergleich,
    referenz,
    raster,
    winkel,
    schreibe,
    messen,
    tor,
    bericht,
    FELDER,
    METRIK,
    PFLICHT,
)
from paare import getrennt, merkmal, bildstufe, bereite, tafel
from lesen import lesen, sicher
from lernen import lernen

P = np.array([[12.0, 16.0], [32.0, 16.0], [32.0, 28.0], [12.0, 28.0]])
Y, X = np.mgrid[0:44:0.5, 0:44:0.5] + 0.25


def flaeche(f):
    a = abs(X - 22)
    b = abs(Y - 22)
    h = {
        "sattel": 6 - b,
        "walm": np.minimum(6 - b, 10 - a),
        "zelt": np.minimum(6 - b, 6 - 0.6 * a),
        "pult": (Y - 16) / 2,
        "flach": np.zeros_like(X),
        "zusammengesetzt": np.maximum(6 - b, 4 - a),
    }[f]
    return np.where((a < 10) & (b < 6), 8 + 0.5 * h, 0)


def bild(dx=15):
    im = np.full((220, 220, 3), 45, np.uint8)
    im[80:140, 60 + dx : 160 + dx] = 190
    im[80:110, 60 + dx : 160 + dx] = 130
    im[80:140, 60 + dx : 74 + dx] //= 2
    return im


def kachel(n, split):
    t = dict(
        id=str(n),
        stadt="stadt" + str(n),
        gebiet="region" + str(n),
        split=split,
        flug=str(n),
        bild=f"{n}.png",
        bild_m=0.2,
        quelle="synthetisch",
        datum="2023-06-27",
        rechte=True,
        bezug_ok=True,
        lizenzen=["MIT"],
        box=[n * 6000, 0, n * 6000 + 44, 44],
        anker=[n * 6000, 44],
        dsm=f"{n}.npy",
        dtm="boden.npy",
        ausschluss="aus.npy",
        z_m=0.5,
        z_unsicherheit=0.1,
        hoehen_datum="2023-06-27",
        hoehenart="laser",
        blind_abgenommen=True,
        haeuser=[
            dict(
                id=str(n),
                gruppe=str(n),
                polygon=P.tolist(),
                bestand="gleich",
                kanten_ok=True,
                sichtbar=True,
                alt=dict(form="flach", traufe=9, hub=0),
            )
        ],
    )
    if split == "test":
        t.update(
            stadt="Firenze",
            gebiet="IT-Toscana",
            feld="firenze-centro",
            mitte=FELDER["firenze-centro"][1],
        )
    return t


def punkte(f):
    return raster(P, flaeche(f), X * 0, X * 0, 0.5)


class Test(unittest.TestCase):
    def test_daecher(self):
        for f in ("sattel", "walm", "pult", "zelt", "flach"):
            x, y, z = punkte(f)
            r = referenz(P, x, y, z)
            self.assertEqual(r["form"], f)
            self.assertAlmostEqual(r["traufe"], 8)
            self.assertAlmostEqual(r["hub"], 0 if f == "flach" else 3)
            q = vergleich(P, r, r, x, y, z)["werte"]
            self.assertTrue(all(v in (1, None) for v in q))
            self.assertEqual(q[2] is None, f not in ("sattel", "walm"))

    def test_fehler(self):
        x, y, z = punkte("sattel")
        r = referenz(P, x, y, z)
        falsch = vergleich(P, r | dict(achse=90), r, x, y, z)
        self.assertEqual(falsch["werte"][2], 0)
        self.assertLess(falsch["werte"][5], 0.8)
        self.assertEqual(winkel(179, 1), 2)
        for f in ("sattel", "walm", "pult", "zelt", "flach"):
            x, y, z = punkte(f)
            r = referenz(P, x, y, z)
            v = vergleich(P, r | dict(traufe=10), r, x, y, z)
            self.assertEqual(v["werte"][4:6], [0, 0])
            self.assertAlmostEqual(v["fehler_m"]["median"], 2)
            self.assertEqual(
                vergleich(P, r, r, x, y, z, False)["werte"][3:], [None] * 4
            )

    def test_mischform(self):
        x, y, z = punkte("zusammengesetzt")
        a = dach(P, "sattel", 0, 8, 3)
        r = a | dict(form="zusammengesetzt")
        v = vergleich(P, a, r, x, y, z)
        self.assertEqual(v["werte"][1], 0)
        self.assertLess(v["werte"][5], 1)

    def test_maske(self):
        o = flaeche("sattel")
        m = (X - 20) ** 2 + (Y - 22) ** 2 < 4
        o[m] += 20
        x, y, z = raster(P, o, X * 0, m, 0.5)
        self.assertLess(max(z), 12)
        self.assertEqual(referenz(P, x, y, z)["form"], "sattel")
        with self.assertRaises(ValueError):
            raster(P, o, X * 0, X > 20, 0.5)

    def test_versatz_schatten(self):
        for dx in (-15, 0, 15):
            a, v = merkmal(bildstufe(bild(dx), 0.2), P, 0.42)
            self.assertEqual(a.shape, (64, 64, 5))
            self.assertAlmostEqual(v["versatz_m"][0], dx * 0.2, delta=0.45)
            self.assertAlmostEqual(v["versatz_m"][1], 0, delta=0.45)
        with self.assertRaises(ValueError):
            merkmal(cv2.GaussianBlur(bild(), (81, 81), 16), P, 0.2)
        with self.assertRaises(ValueError):
            bildstufe(bild(), 1.8)

    def test_split(self):
        a = kachel(0, "train")
        b = kachel(1, "test")
        getrennt([a, b])
        for k in ["stadt", "flug", "gebiet", "box", "bild"]:
            with self.assertRaises(ValueError):
                getrennt([a | {k: b[k]}, b])
        with self.assertRaises(ValueError):
            getrennt([b | dict(hoehenart="fotogrammetrie")])
        with self.assertRaises(ValueError):
            getrennt([a | dict(rechte=False)])

    def test_tor(self):
        d = dach(P, "sattel", 0, 8, 3)

        def score(x):
            return dict(dach=d, werte=[x] * 7, pixel=100)

        rows = [
            dict(
                feld=f,
                stadt="firenze" if f.startswith("firenze") else f,
                klasse="sattel",
                strata=PFLICHT,
                ref=d,
                alt=score(0),
                mit=score(1),
                neu=True,
                block=[i // 25, 0],
            )
            for f in FELDER
            for i in range(100)
        ]
        v = tor(rows)
        self.assertEqual(len(v["staedte"]), 6)
        self.assertTrue(v["freigabe"])
        self.assertFalse(tor(rows[:500])["freigabe"])
        for r in rows[:51]:
            r.update(neu=False, mit=r["alt"])
        self.assertFalse(tor(rows)["freigabe"])
        self.assertEqual(bericht(rows[:100])["mit"]["pct"][5], 49)
        self.assertFalse(sicher(d, {k: dict(n=29, rate=1) for k in METRIK}))

    def test_ablauf(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "quelle.json"
            path = root / "netz.pt"
            out = root / "paare"
            np.save(root / "boden.npy", X * 0)
            np.save(root / "aus.npy", X * 0)
            ts = [kachel(i, s) for i, s in enumerate(["train", "val", "test"])]
            for i, t in enumerate(ts):
                cv2.imwrite(str(root / t["bild"]), bild(15 - i))
                np.save(root / t["dsm"], flaeche("sattel") + i)
            h = ts[-1]["haeuser"][0]
            ts[-1]["haeuser"] += [
                h | dict(id="abriss", bestand="offen"),
                h | dict(id="baum", sichtbar=False),
            ]
            schreibe(src, ts)
            m = bereite(src, out)
            tafel(out, m["rows"])
            self.assertTrue((out / "tafeln/0000.png").exists())
            self.assertIn("referenzfehler", m["rows"][3])
            self.assertIn("bildfehler", m["rows"][4])
            self.assertIsNone(lernen(out, path, 1, 1, 1e-10, "cpu")["kalibrierung"])
            self.assertEqual(lernen(out, path, 1, 1, device="cpu")["epoch"], 1)
            pr = root / "test.json"
            z = root / "ergebnis.json"
            p = lesen(out, path, pr, True)
            v = messen(out, pr, z)
            self.assertEqual(len(v["haeuser"]), 2)
            self.assertEqual(
                v["felder"]["firenze-centro"]["alt"],
                v["felder"]["firenze-centro"]["mit"],
            )
            self.assertFalse(v["freigabe"])
            p["rows"].pop()
            schreibe(pr, p)
            with self.assertRaises(ValueError):
                messen(out, pr, z)
            schreibe(src, [ts[0] | dict(split="lesen", gebiet="IT-77")])
            x = bereite(src, root / "neu", produktion=True)
            self.assertEqual(x["rows"][0]["bildfehler"], "Basilikata")
            self.assertFalse(lesen(root / "neu", path, pr, bericht=z)["rows"][0]["neu"])


if __name__ == "__main__":
    unittest.main()
