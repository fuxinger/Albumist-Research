"""Offline-Tests ohne Filmdateien im Repository."""

import tempfile, subprocess, unittest
from pathlib import Path
import cv2 as cv
import numpy as np
from film_pruefen import analyse, kamera, pruefen, eingaben, REGELN


def messen(seq, rate=30, **kwargs):
    return analyse(seq, np.arange(len(seq)) / rate, rate, **kwargs)


def wer(seq, **kwargs):
    return {e["messung"] for e in messen(seq, **kwargs)["funde"]}


class Tests(unittest.TestCase):
    def setUp(self):
        self.b = np.random.default_rng(59).integers(35, 181, (108, 192, 3), dtype="B")

    def test_takt(self):
        ts = np.arange(12) / 30
        ts[4:] += 1 / 30
        e = analyse([self.b] * 12, ts, 30)["funde"]
        self.assertEqual(next(x["bild"] for x in e if x["messung"] == "takt"), 4)
        self.assertIn("doppel", {x["messung"] for x in e})

    def test_ruck_und_schnitt(self):
        seq = [np.roll(self.b, i + (10 if i >= 4 else 0), axis=1) for i in range(10)]
        self.assertIn("ruck", wer(seq))
        self.assertNotIn("ruck", wer(seq, plan={"schnitte": [4 / 30]}))

    def test_objekt(self):
        b = self.b.copy()
        b[35:72, 73:108] = 230
        self.assertIn("auftauchen", wer([self.b] * 4 + [b] * 5))

    def test_flimmern(self):
        seq = []
        for i in range(15):
            b = self.b.copy()
            b[36:65, 40:79] += np.uint8(49 * (i % 2))
            seq.append(b)
        self.assertIn("flimmern", wer(seq))

    def test_leere(self):
        b = self.b.copy()
        b[48:88, 43:70] = [255, 0, 255]
        self.assertIn("loch", wer([b] * 3))
        self.assertIn("wand", wer([np.full_like(b, 88)] * 6))

    def test_muster(self):
        b = np.tile(self.b[:, :16], (1, 12, 1))
        self.assertIn("muster", wer([b] * 9))

    def test_licht(self):
        seq = [self.b] * 4 + [self.b + 35] * 4
        self.assertIn("farbe", wer(seq))
        b = self.b.copy()
        b[:36] = 255
        b[54:] = 0
        self.assertTrue({"weiss", "schwarz"} <= wer([b] * 10))

    def test_himmel_ueber_schnitt(self):
        b = dict(
            lat=40,
            lon=10,
            richtung_deg=30,
            neigung_deg=73,
            brennweite_mm=26,
            entfernung_m=500,
            himmel_anteil=0.039,
        )
        weg = [dict(b, einstellung=i // 90) for i in range(180)]
        self.assertIn("horizont", wer([self.b] * 90, weg=weg))
        self.assertNotIn("horizont", wer([self.b] * 89, weg=weg[:-2]))
        self.assertNotIn(
            "horizont", wer([self.b] * 90, weg=[dict(b, himmel_anteil=0.04)] * 180)
        )
        self.assertAlmostEqual(kamera(dict(tilt_deg=90, focal_length_mm=26))[0], 0.5)

    def test_foto_und_schrift(self):
        seq = [np.roll(self.b, i, 1) for i in range(30)]
        seq[4:26] = [np.zeros_like(self.b)] * 22
        result = messen(seq, plan=dict(ausblenden=[[4 / 30, 26 / 30]]))
        self.assertEqual(result["ausgeblendet"], 22)
        self.assertFalse(
            any(
                x["messung"] in {"farbe", "ruck", "doppel", "loch", "wand"}
                for x in result["funde"]
            )
        )

    def test_eingaben(self):
        b = dict(neigung_deg=70, brennweite_mm=24, himmel_anteil=0.1)
        eingaben(dict(schnitte=[0, 1.5]), [b])
        for w in (
            [],
            [{}],
            [dict(b, himmel_anteil=-1)],
            [dict(b, tilt_deg=40)],
            [dict(b, shot="S"), b],
        ):
            with self.assertRaises(ValueError):
                eingaben(None, w)
        for p in ([], dict(schnitte=[float("nan")]), dict(ausblenden=[[True, 2]])):
            with self.assertRaises(ValueError):
                eingaben(p, None)

    def test_himmel_ohne_weg(self):
        feld = np.full_like(self.b, [40, 119, 51])
        blau = feld.copy()
        blau[:30] = [203, 171, 120]
        self.assertIn("horizont", wer([feld] * 90))
        self.assertNotIn("horizont", wer([blau] * 90))
        self.assertNotIn("horizont", wer([feld] * 90, plan={"ausblenden": [[1, 2]]}))

    def test_fehler(self):
        with self.assertRaises(ValueError):
            messen([self.b] * 9, weg=[])
        with self.assertRaises(ValueError):
            messen([self.b] * 9, plan={"ausblenden": [[3, 1]]})
        with self.assertRaises(ValueError):
            analyse([self.b], np.arange(2), 30)

    def test_zeiten_und_dateien(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for rate, w, h in [(30, 160, 90), (60, 90, 160)]:
                p = root / f"{rate}.mkv"
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-f",
                        "lavfi",
                        "-i",
                        f"color=gray:s={w}x{h}:r={rate}:d=0.4",
                        "-c:v",
                        "ffv1",
                        "-threads",
                        "1",
                        str(p),
                    ],
                    check=True,
                )
                for k in ("a", "b"):
                    ziel = root / (k + str(rate))
                    t = pruefen(p, ziel)
                    self.assertEqual(t["bilder"], round(rate * 0.4))
                    self.assertEqual(t["messformat"], [w, h])
                    self.assertEqual(len(t["vergleich"]), len(REGELN))
                    self.assertIn(
                        "data:image/jpeg;base64,", (ziel / "pruefung.html").read_text()
                    )
                for name in ("pruefung.html", "pruefung.json"):
                    self.assertEqual(
                        (root / ("a" + str(rate)) / name).read_bytes(),
                        (ziel / name).read_bytes(),
                    )
                with self.assertRaises(ValueError):
                    pruefen(p, ziel)


if __name__ == "__main__":
    unittest.main()
