"""Lokale Tests ohne amtliche Daten oder Netzzugriff."""

import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import cv2 as cv
import rasterio as rio
from rasterio.transform import from_origin
from shapely.geometry import box
from gaerten import garten, FAELLE
from lesen import lesen, aus_dateien
from messen import werte


class Tests(unittest.TestCase):
    def setUp(self):
        self.d = np.zeros((100, 200), "f")
        self.d[47:53, 20:180] = 1.7
        self.g = np.zeros((20, 40), "f")
        self.r = np.full((100, 200, 3), [50, 96, 44], "B")

    def test_form(self):
        (q,) = lesen(self.d, self.g, y1=20)
        self.assertEqual(set(q), {"P", "h", "b", "sicher"})
        self.assertTrue(0 <= q["sicher"] <= 1)
        self.assertAlmostEqual(q["b"], 1.2, delta=0.1)
        self.assertAlmostEqual(q["h"], 1.7, delta=0.1)
        self.assertTrue(np.allclose(q["P"][:, 1], 10))
        self.assertLessEqual(
            np.linalg.norm(np.diff(q["P"], axis=0), axis=1).max(), 2.00001
        )
        self.assertGreater(np.ptp(q["P"][:, 0]), 31)

    def test_tor(self):
        self.d[:, 95:105] = 0
        parts = lesen(self.d, self.g)
        self.assertEqual(len(parts), 2)
        for q in parts:
            self.assertGreater(np.min(abs(q["P"][:, 0] - 20)), 0.8)

    def test_loch(self):
        self.d[49:51, 95:97] = np.nan
        self.assertEqual(len(lesen(self.d, self.g)), 1)
        self.d[:] = np.nan
        self.assertFalse(lesen(self.d, self.g))

    def test_ausschluss(self):
        self.assertFalse(lesen(self.d, self.g, [box(3, 8, 37, 12)], y1=20))
        self.assertFalse(lesen(self.d, self.g, luft=np.full_like(self.r, 125)))

    def test_wiederholung(self):
        for i, f in enumerate(FAELLE):
            d, g, a, r, _ = garten(f, 325 + i * 6)
            d0, g0, r0 = d.copy(), g.copy(), r.copy()
            for img in (None, r, cv.resize(r, (100, 100), interpolation=cv.INTER_AREA)):
                ab = lesen(d, g, a, img, y1=40)
                self.gleich(ab, lesen(d, g, a, img, y1=40))
                if f in FAELLE[:4] and img is None:
                    self.assertEqual(len(ab), 1 if i == 0 else 2)
            for x, y in [(d, d0), (g, g0), (r, r0)]:
                np.testing.assert_array_equal(x, y)

    def gleich(self, a, b):
        self.assertEqual(len(a), len(b))
        for x, y in zip(a, b):
            for key in x:
                np.testing.assert_array_equal(x[key], y[key])

    def test_raster(self):
        with self.assertRaises(ValueError):
            lesen(self.d, self.g[1:])
        with self.assertRaises(ValueError):
            lesen(self.d, self.g, luft=self.r[:, ::2])

    def test_naht(self):
        with TemporaryDirectory() as work:

            def files(data, step, name, k, offset=0):
                out = []
                for i, arr in enumerate(np.split(data, k, axis=1)):
                    file = Path(work) / f"{name}{k}-{i}.tif"
                    transform = from_origin(
                        600000 + offset + i * arr.shape[1] * step, 5300020, step, step
                    )
                    with rio.open(
                        file,
                        "w",
                        driver="GTiff",
                        width=arr.shape[1],
                        height=arr.shape[0],
                        count=arr.shape[2],
                        dtype=arr.dtype,
                        crs="EPSG:25832",
                        transform=transform,
                    ) as dst:
                        dst.write(arr.transpose(2, 0, 1))
                    out.append(file)
                return out

            def tile(k):
                return aus_dateien(
                    files(self.d[:, :, None], 0.2, "dom", k),
                    files(self.g[:, :, None], 1, "dgm", k),
                    [],
                    files(self.r[::2, ::2], 0.4, "rgb", k),
                )

            single = tile(1)
            self.assertEqual(len(single), 1)
            self.gleich(single, tile(2))
            self.gleich(single, lesen(self.d, self.g, [], self.r, 600000, 5300020))
            with self.assertRaises(ValueError):
                aus_dateien(
                    files(self.d[:, :, None], 0.2, "a", 1),
                    files(self.g[:, :, None], 1, "b", 1, 0.1),
                )

    def test_paarung(self):
        q = lesen(self.d, self.g)
        a, b, m, *e = werte(q, q + q)
        self.assertAlmostEqual(a, m)
        self.assertAlmostEqual(b, 2 * m)
        np.testing.assert_allclose(e, 0)
        self.assertEqual(werte([], q)[2], 0)
        self.assertEqual(werte(q, [])[2], 0)

    def test_verbund(self):
        from gaerten import VERBUND
        from messen import knoten
        from shapely import LineString, Point

        for f in VERBUND:
            with self.subTest(fall=f):
                d, g, a, r, t = garten(f, 6230 + 100 * FAELLE.index(f))
                pred = lesen(d, g, a, r, y1=40)
                echt, gemeldet, treffer, *_ = werte(t, pred)
                self.assertGreater(treffer, 0.85 * echt)
                self.assertGreater(treffer, 0.9 * gemeldet)
                self.assertEqual(list(knoten(t, pred)[1:]), [0, 0])
                if f == "Ring mit Tor":
                    mitte = Point((t[0]["P"][0] + t[-1]["P"][-1]) / 2)
                    self.assertGreater(
                        min(mitte.distance(LineString(q["P"])) for q in pred), 0.5
                    )

    def test_anschluss(self):
        from messen import knoten

        def ecke(start):
            return [
                dict(P=np.array([[start, 0], [8, 0]])),
                dict(P=np.array([[0, start], [0, 8]])),
            ]

        t = ecke(0)
        np.testing.assert_array_equal(knoten(t, ecke(0.3)), [1, 0, 0])
        np.testing.assert_array_equal(knoten(t, ecke(0.65)), [1, 0, 1])
        np.testing.assert_array_equal(knoten(t, t[:1]), [1, 1, 0])

    def test_kronenrand(self):
        ergaenzt = 0
        for j in range(6):
            for ende in (False, True):
                d, g, a, r, _ = garten("Baum", 1620 + j, endet=ende)
                for img in (None, r):
                    zusatz = any(
                        q["sicher"] == 0.30 for q in lesen(d, g, a, img, y1=40)
                    )
                    if ende or img is None:
                        self.assertFalse(zusatz)
                    ergaenzt += zusatz
        self.assertGreater(ergaenzt, 0)


if __name__ == "__main__":
    cv.setNumThreads(1)
    unittest.main()
