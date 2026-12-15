"""Tests des Referenz-Lesers (A137): das echte Beispiel aus Swift passt, kaputte Kopien fallen auf.

Start: python3 -m unittest discover -s .github/scripts/tests
"""
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WURZEL / "kampagnen" / "referenz"))
import lesen  # noqa: E402

BEISPIEL = WURZEL / "kampagnen" / "referenz" / "beispiel" / "seed-7.json"


class ReferenzLesenTests(unittest.TestCase):
    def setUp(self):
        self.d = lesen.lade(BEISPIEL)

    def test_beispiel_passt(self):
        self.assertEqual(lesen.pruefe(self.d), [])
        self.assertEqual(self.d["seed"], 7)
        self.assertIn("trip 7", lesen.zusammenfassung(self.d))

    def test_falsches_schema(self):
        d = copy.deepcopy(self.d)
        d["schema"] = "albumist-referenz/0"
        self.assertEqual(lesen.pruefe(d), ["schema ist nicht albumist-referenz/1"])

    def test_fehlendes_feld_statt_null(self):
        d = copy.deepcopy(self.d)
        del d["eingabe"]["fotos"][3]["ort"]
        self.assertIn("eingabe.fotos[3]: Feld ort fehlt", lesen.pruefe(d))

    def test_fremdes_foto_im_vorschlag(self):
        d = copy.deepcopy(self.d)
        d["app"]["vorschlaege"][0]["fotos"].append("asset-999999")
        self.assertTrue(any("unbekannte Foto-Kennung" in f for f in lesen.pruefe(d)))

    def test_doppelte_kennung(self):
        d = copy.deepcopy(self.d)
        d["eingabe"]["fotos"].append(dict(d["eingabe"]["fotos"][0]))
        self.assertIn("eingabe.fotos: Kennungen doppelt", lesen.pruefe(d))

    def test_art_als_text(self):
        self.assertEqual(lesen.art({"art": {"trip": {}}}), "trip")
        self.assertEqual(lesen.art({"art": {"placeCollection": {"_0": 4}}}), "placeCollection:4")

    def test_main_exitcode(self):
        with tempfile.TemporaryDirectory() as t:
            gut = Path(t) / "seed-7.json"
            gut.write_text(json.dumps(self.d), encoding="utf-8")
            self.assertEqual(lesen.main([t]), 0)
            schlecht = Path(t) / "seed-8.json"
            schlecht.write_text("{", encoding="utf-8")
            self.assertEqual(lesen.main([t]), 1)


if __name__ == "__main__":
    unittest.main()
