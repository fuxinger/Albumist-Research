"""Vergleichspunkte aus GDAL 3.10.3. Aufruf: python3 pruefe_glo30.py DATENORDNER"""
from pathlib import Path
import sys
import unittest

from glo30 import DSM


class RasterTest(unittest.TestCase):
    ordner = Path(".")
    @classmethod
    def setUpClass(cls):
        cls.dsm = DSM(cls.ordner)

    def test_punkt_und_100m_fenster(self):
        for lat, lon, punkt, maximum in (
            (43.77314, 11.25698, 51.539715, 67.718628),
            (43.46780, 11.04295, 334.667969, 343.705688),
            (43.31842, 11.33160, 328.077240, 357.603668),
            # Zentrum östlich der Dateigrenze, höchster Punkt westlich.
            (43.54400, 11.00001, 168.979553, 191.687469),
            # Fenster überquert den Rand zweier TIFF-Blöcke.
            (43.43000, 11.28450, 373.840271, 387.156921),
        ):
            with self.subTest(lat=lat, lon=lon):
                self.assertAlmostEqual(self.dsm.hoehe(lat, lon), punkt, places=5)
                self.assertAlmostEqual(self.dsm.maximum(lat, lon, 100), maximum, places=5)

    def test_keine_stillen_ersatzwerte(self):
        with self.assertRaises(ValueError):
            self.dsm.hoehe(43.2, 9.99)
        for args in ((43.3, 11.0, -1), (43.3, 11.0, float("nan")), (43.3, 11.999, 300)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.dsm.maximum(*args)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("python3 pruefe_glo30.py DATENORDNER")
    RasterTest.ordner = Path(sys.argv.pop())
    unittest.main()
