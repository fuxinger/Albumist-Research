"""Zusätzliche Offline-Prüfungen zur Rückmeldung für Teil 54."""

from collections import Counter
import json
from pathlib import Path
import tempfile
import subprocess
import unittest
import cv2 as cv
import numpy as np
from bildfluss import fenster
from film_pruefen import analyse, pruefen, trennen, ROOT, info
from gegenprobe import auswerten
from kalibrieren import grenzen
from parallaxe import bewegung


class Probe(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(5401)
        self.a = self.rng.integers(50, 150, (240, 420, 3), dtype="B")

    def test_zeitmarken_nach_profil(self):
        from film_pruefen import zeitmarken

        h = zeitmarken([
            dict(klasse=4, von_s=3.0, profile=["3", "10"]),
            dict(klasse=4, von_s=1.5, profile=["1", "3", "10"]),
            dict(klasse=6, von_s=6.0, profile=[]),
        ])
        self.assertIn("Flimmern · 2 Stellen", h)
        self.assertIn("Lernziel 1 (1)</strong> · 1.500</p>", h)
        self.assertIn("Lernziel 3 (2)</strong> · 1.500 · 3.000</p>", h)
        self.assertIn("Alle (1)</strong> · 6.000</p>", h)

    def test_schnitt(self):
        b = self.rng.integers(50, 150, self.a.shape, dtype="B")
        r = analyse([self.a] * 3 + [b] * 4, np.arange(7) / 30, 30)
        self.assertEqual(
            [(x["art"], x["bild"]) for x in r["wechsel"]], [("Schnitt", 3)]
        )
        self.assertFalse(any(x["klasse"] in (2, 3, 7) for x in r["funde"]))

    def test_blende_und_lichtsprung(self):
        q = analyse([self.a + 3 * i for i in range(12)], np.arange(12) / 30, 30)
        self.assertEqual(q["wechsel"][0]["art"], "Blende")
        self.assertFalse(q["funde"])
        z = analyse([self.a, self.a + 26], np.arange(2) / 30, 30)
        self.assertIn("farbe", [e["messung"] for e in z["funde"]])

    def test_mitwandernde_unschaerfe(self):
        seq = [np.roll(self.a, i, 1) for i in range(10)]
        seq[4:] = [cv.GaussianBlur(x, (15, 15), 3) for x in seq[4:]]
        r = analyse(seq, np.arange(10) / 30, 30)
        e = next(x for x in r["funde"] if x["messung"] == "matsch")
        self.assertEqual(e["bild"], 5)
        self.assertTrue(all(0 < u < 1 for u in e["ort"]))

    def test_lokale_kachel(self):
        y = self.a[:, :, 0].copy()
        self.assertLess(fenster(y), 0.86)
        y[76:165, 158:262] = np.tile(y[76:165, 158:171], (1, 8))
        self.assertGreater(fenster(y), 0.95)

    def test_zwei_tiefen(self):
        r = analyse(bewegung(), np.arange(180) / 60, 60)
        self.assertFalse([x for x in r["funde"] if x["klasse"] in (2, 3)])

    def test_identische_kontrolle_zaehlt_nicht(self):
        r = dict(
            unveraendert=[dict(sekunden=60, hinweise=[])],
            faelle=[
                dict(
                    klasse=2,
                    stufe=1,
                    alt=[["ruck", 2.0, 0.15]],
                    neu=[["ruck", 2.0, 0.1]],
                ),
                dict(klasse=2, stufe=2, alt=[], neu=[["ruck", 2.0, 0.1]]),
            ],
        )
        a = auswerten(r, {"gesamt": [1.0] * 8})
        self.assertEqual(a["profile"]["gesamt"][1]["treffer"], [0, 0, 1])
        self.assertEqual(a["aktiv"], [])

    def test_gleichstand_und_unsicher(self):
        q = grenzen([dict(sekunden=60, werte=[[2, 2.0], [2, 2.0]])])
        self.assertGreater(q["1"][1], 2.0)
        r = dict(
            funde=[
                dict(klasse=1, messung="doppel", wert=1.0),
                dict(klasse=2, messung="ruck", wert=0.03),
            ],
            vergleich={},
        )
        trennen(r, dict(grenzen=q), dict(aktiv=[1]))
        self.assertEqual([x["klasse"] for x in r["funde"]], [1])
        self.assertEqual([x["klasse"] for x in r["unsicher"]], [2])

    def test_originalausschnitt_und_zeitliste(self):
        with tempfile.TemporaryDirectory() as d:
            clip = Path(d) / "probe.mkv"
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=gray:s=1080x608:r=30:d=0.6",
                    "-vf",
                    "drawbox=420:260:210:190:black:fill:enable='gte(n,5)'",
                    "-c:v",
                    "ffv1",
                    "-threads",
                    "1",
                    str(clip),
                ],
                check=True,
            )
            self.assertEqual(max(info(clip)[2]), 720)
            ergebnis = pruefen(clip, Path(d) / "A")
            loch = next(
                e
                for e in ergebnis["funde"] + ergebnis["unsicher"]
                if e["messung"] == "loch"
            )
            self.assertEqual(loch["original"]["rechteck_xywh"], [428, 192, 224, 224])
            self.assertIn("nachher", loch["original"])
            maskiert = pruefen(clip, Path(d) / "B", dict(ausblenden=[[0.15, 0.61]]))
            self.assertNotIn(
                "loch", [x["messung"] for x in maskiert["funde"] + maskiert["unsicher"]]
            )

    def test_auswertung_aus_einzelfaellen(self):
        roh = json.loads((ROOT / "messung.json").read_text())
        kal = json.loads((ROOT / "kalibrierung.json").read_text())
        erg = json.loads((ROOT / "ergebnis.json").read_text())
        self.assertEqual(kal["grenzen"], grenzen(kal["lernen"]))
        self.assertEqual(erg, auswerten(roh, kal["grenzen"]))
        self.assertFalse(
            {x["id"] for x in roh["unveraendert"]} & {x["id"] for x in kal["lernen"]}
        )
        self.assertEqual(
            len({(x["klasse"], x["stufe"], x["versuch"]) for x in roh["faelle"]}), 240
        )
        self.assertEqual(
            set(Counter((x["klasse"], x["stufe"]) for x in roh["faelle"]).values()),
            {10},
        )
        for x in roh["faelle"]:
            for _, _, t in x["alt"] + x["neu"]:
                self.assertTrue(-1e-8 <= t <= 0.5)


if __name__ == "__main__":
    unittest.main()
