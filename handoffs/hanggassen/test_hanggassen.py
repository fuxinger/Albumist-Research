"""Mit welt/ und regeln/ auf PYTHONPATH. Keine Ortsdaten für die Regression nötig."""

import io, sys, unittest
from contextlib import redirect_stdout
from types import SimpleNamespace as NS
from unittest.mock import patch
import cv2
import numpy as np
import shapely
import gelaende as geo

cv2.setNumThreads(1)


def richten(z, g, polys, mess=False, linien=()):
    def lies(r, art, felder):
        if art == "building":
            return polys, {}
        if art == "segment" and linien:
            return [shapely.LineString(l) for l, c, b in linien], {
                "class": [c for l, c, b in linien],
                "subtype": ["road"] * len(linien),
                "width_rules": [[dict(value=b)] for l, c, b in linien],
            }
        return None, {}

    with patch.object(geo.bauplan, "lies", lies), redirect_stdout(io.StringIO()):
        return geo.richten(NS(name="probe"), z, 0.0, len(z) * g, g, gemessen=mess)[0]


def szene(b=4.0, s=0.3, winkel=0, g=0.5):
    n = round(160 / g)
    a = (np.arange(n) + 0.5) * g - 80
    x, y = np.meshgrid(a, -a)
    z = 100 + s * (x * np.cos(np.deg2rad(winkel)) + y * np.sin(np.deg2rad(winkel)))
    haeuser = [
        shapely.box(80 + b / 2, 58, 92 + b / 2, 102),
        shapely.box(68 - b / 2, 58, 80 - b / 2, 102),
    ]
    return z.astype("f"), haeuser, x, y


def reihe():
    fehler = []
    quer = []
    for b in (1.5, 2.0, 3.0, 4.0, 6.0, 8.0):
        for s in (0.05, 0.15, 0.3, 0.45):
            for winkel in (0, 45, 90):
                z, p, x, y = szene(b, s, winkel)
                h = richten(z, 0.5, p)
                # Referenz ist die längs geneigte Mittellinie.
                soll = 100 + s * y * np.sin(np.deg2rad(winkel))
                q = (abs(x) < b / 2) & (abs(y) < 15)
                e = (h - soll)[q].reshape(60, -1)
                fehler.extend(abs(e).ravel())
                quer.extend(abs(e[:, -1] - e[:, 0]) * 4 / (b - 0.5))
    return np.mean(fehler), np.percentile(quer, 95)


class Probe(unittest.TestCase):
    def test_querschnitt(self):
        mae, q = reihe()
        self.assertLessEqual(q, 0.5)
        self.assertLess(mae, 0.1)

    def test_ebene(self):
        z, p, x, y = szene(s=0)
        np.testing.assert_allclose(richten(z, 0.5, p), z, atol=0.01, rtol=0)

    def test_kreuzung_platz(self):
        for b in (2, 9):
            z, _, x, y = szene(winkel=45)
            p = [
                shapely.box(
                    80 + i * b, 80 + j * b, 80 + i * (b + 12), 80 + j * (b + 12)
                )
                for i in (-1, 1)
                for j in (-1, 1)
            ]
            q = ((abs(x) < b) | (abs(y) < b)) & (np.maximum(abs(x), abs(y)) < 14)
            # Vermessene Platzfläche und querende Gassen.
            np.testing.assert_allclose(richten(z, 0.5, p, True)[q], z[q], atol=0.01)

    def test_kanten(self):
        z, p, x, y = szene()
        for name, profil in {
            "Mauer": 100 + 4 * (x > 0),
            "Fluss": 100 - 5 * (abs(x) < 1.5),
            "Meer": 20.0 * (x > 0),
            "Terrassen": 100 + 2 * np.floor(x / 4),
            "Brückenkopf": 100 + 3 * ((x > 0) & (y > 0)),
        }.items():
            with self.subTest(name=name):
                profil = profil.astype("f")
                h = richten(profil.astype("f"), 0.5, p)
                q = (abs(x) < 6) & (abs(y) < 10)
                # Jeder Punkt direkt an einer vorhandenen Sprungkante bleibt erhalten.
                rand = cv2.dilate(profil, np.ones((3, 3), "B")) != cv2.erode(
                    profil, np.ones((3, 3), "B")
                )
                np.testing.assert_allclose(h[q & rand], profil[q & rand], atol=0.01)
                r = abs(np.diff(profil, axis=1)) > 1
                t = abs(np.diff(h, axis=1)) > 1
                self.assertTrue(np.all(t[r & q[:, 1:]]))

    def test_treppe(self):
        z, p, x, y = szene()
        z = (100 + 0.16 * np.floor(y / 1.0)).astype("f")
        h = richten(z, 0.5, p, False, [([(80, 50), (80, 110)], "steps", 4)])
        q = (abs(x) < 2) & (abs(y) < 15)
        np.testing.assert_allclose(h[q], z[q], atol=0.01)

    def test_strasse(self):
        z, p, x, y = szene()
        h = richten(z, 0.5, p, False, [([(80, 50), (80, 110)], "service", 4)])
        self.assertLess(abs(h[(abs(x) < 2) & (abs(y) < 15)] - 100).max(), 0.01)

    def test_traufe(self):
        import test_hangdach as th

        haus = [
            (shapely.box(i - 8, -4, i + 8, 4), dict(height=5.0, roof_shape="flat"))
            for i in (0, 4000)
        ]
        amt = NS(
            lesen=lambda *args: None,
            BETON=(9.0, 9.0, 9.0),
            wandzeilen=th.quelle("amtlich.py", {"wandzeilen"})["wandzeilen"],
        )
        bauen, w, r = th.zeichner(haus, amt)

        def profil(x, y):
            return 100 + np.where(
                x > 2000,
                np.where(
                    abs(x - 4000) < 2, 8.0, np.where(abs(x - 4004) < 1, -3.0, 0.0)
                ),
                0.0,
            )

        with patch.dict(sys.modules, haeuser=NS(REGEL={w.name: r})), redirect_stdout(
            io.StringIO()
        ):
            a = bauen(w, profil)
        # Eine lokale, 8 m hohe Stufe darf das gemessene 5-m-Dach
        # nicht verschieben. Am Konflikt ist keine ganze Reihe möglich.
        self.assertAlmostEqual(float(a["haus"][1, :2].sum()), 105.0, places=3)
        dach = (a["tatt"] >> 24 == 2) & ((a["tatt"] & 0xFFFFFF) == 1)
        np.testing.assert_allclose(a["tri"][dach, 2], 105.0, atol=0.001)
        self.assertTrue((a["haus"][6:, 9] == 5).any())
        self.assertLessEqual(a["tri"][:, 2].min(), 97.0)


if __name__ == "__main__":
    unittest.main()
