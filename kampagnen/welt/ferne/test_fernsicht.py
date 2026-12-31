import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

from fernsicht import build, blend, colour_match, coordinates, sample, seam_jump, trip_window, validate_places
from kamera import metrics, rayleigh_column


class FernsichtTests(unittest.TestCase):
    def test_dateline_and_greenwich(self):
        tile = trip_window((1, 179.5), (1, -179.5))
        lat, lon = coordinates(tile.center)
        self.assertAlmostEqual(abs(lon), 180)
        self.assertTrue(1 < lat < 1.01)
        self.assertTrue(110_000 < tile.distance_m < 112_000)
        _, local_lon = tile.grid(16, 8, 0, 8)
        self.assertTrue(np.all(np.abs(local_lon) > 176))
        source = np.tile([5, 0, 0, 5], (2, 1))
        self.assertAlmostEqual(float(sample(source, 1, 179.9)), float(sample(source, 1, -179.9)))
        middle = trip_window((50, -0.5), (50, 0.5))
        self.assertAlmostEqual(coordinates(middle.center)[1], 0)
        self.assertTrue(np.max(np.abs(middle.grid(16, 8, 0, 8)[1])) < 6)

    def test_near_pole(self):
        tile = trip_window((89.9, 0), (89.9, 180))
        lat, lon = tile.grid(16, 8, 0, 8)
        self.assertTrue(np.isfinite(lon).all())
        self.assertTrue(np.all((lat > 86) & (lat <= 90)))
        self.assertTrue(np.isfinite(sample(np.ones((8, 16)), lat, lon)).all())

    def test_5km_and_jump_and_duplicate_stops(self):
        tile = trip_window((0, 0), (0, 0.045))
        self.assertTrue(4_990 < tile.distance_m < 5_020)
        self.assertGreater(tile.half_length_m, tile.distance_m / 2)
        self.assertIsNone(trip_window((0, 0), (0, 3)))
        same = trip_window((42, 70), (42, 70))
        self.assertEqual(same.distance_m, 0)
        self.assertTrue(np.isfinite(same.grid(16, 8, 0, 8)[0]).all())
        for bad in ([], [[0, 181]], [[1, float("nan")]]):
            with self.assertRaises(ValueError):
                validate_places(bad)

    def test_sea_binary_encoding_and_package(self):
        rgb = np.broadcast_to(np.array([23, 50, 100], dtype=np.uint8), (16, 32, 3))
        seabed = np.full((16, 32), -2300, dtype=np.float32)
        with TemporaryDirectory() as work:
            target = Path(work) / "pack"
            m = build([[0, -0.02], [0, 0.03], [0, 80]], rgb, seabed, target)
            self.assertEqual(json.loads((target / "manifest.json").read_text()), m)
            self.assertEqual([x["mode"] for x in m["legs"]], ["cruise", "jump"])
            with Image.open(target / "leg-000-height.png") as elevation:
                self.assertEqual(np.unique(np.asarray(elevation)).tolist(), [32768 - 2300])
            self.assertLess(m["world_bytes"], 15_000_000)
            self.assertLess(m["trip_bytes"] + (target / "manifest.json").stat().st_size, 5_000_000)
            with self.assertRaises(FileExistsError):
                build([[0, 0]], rgb, seabed, target)

    def test_nodata_is_not_zero_water(self):
        seabed = np.full((4, 8), -500, dtype=float)
        seabed[2, 4] = np.nan
        self.assertTrue(np.isnan(sample(seabed, -22.5, 22.5)))
        # A hole with weight zero does not invalidate this exact neighbor.
        self.assertEqual(float(sample(seabed, -22.5, -22.5)), -500)

    def test_colour_seam_and_detector(self):
        far = np.full((12, 24, 3), 0.45)
        near = np.full_like(far, 0.55)
        broken = far.copy()
        broken[:, 12:] = near[:, 12:]
        self.assertGreater(seam_jump(broken, 12), 0.02)
        gain, bias = colour_match(far, near, np.ones(far.shape[:2], dtype=bool))
        image = blend(far, near, np.linspace(0, 1, far.shape[1])[None, :], gain, bias)
        self.assertLess(seam_jump(image, 12), 0.01)
        np.testing.assert_allclose(image, near, atol=1e-6)
        with self.assertRaises(ValueError):
            colour_match(far, near, np.zeros(far.shape[:2], dtype=bool))

    def test_camera_and_atmosphere(self):
        low = metrics(80_000, 0)
        high = metrics(5_000_000, 0)
        self.assertGreater(high[0], low[0])
        self.assertAlmostEqual(low[3], False)
        self.assertTrue(metrics(5_000_000, 33)[3])
        self.assertGreater(float(rayleigh_column(0, 1)), 7900)
        self.assertLess(float(rayleigh_column(0, 1)), 8100)
        self.assertEqual(float(rayleigh_column(5_000_000, 1)), 0)
        self.assertAlmostEqual(float(rayleigh_column(5_000_000, -1)), float(rayleigh_column(0, 1)), places=5)


if __name__ == "__main__":
    unittest.main()
