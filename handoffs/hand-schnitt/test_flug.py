"""Fachliche und technische Abnahme. Keine Downloads und keine externen Pakete."""
from copy import deepcopy
from datetime import date, datetime, timedelta
from hashlib import sha256
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from flug import (FELDER, HZ, SCHNITT, bild, faden, flug, licht, regie, sonnenstand, spline)
from sicht import bildpunkt, hoehe, schnitt

BASIS = Path(__file__).resolve().parents[1]
LISTE = json.loads(SCHNITT.read_text(encoding="utf-8"))
FOTOS = (BASIS / "reise-toskana/fotos.json").read_bytes()


def beispiel():
    return [{"einstellung": "A", "beginn_s": 0, "ende_s": 1,
             "stuetzpunkte": [dict(sekunde=t, lat=43., lon=lon, entfernung_m=200,
                                   neigung_deg=65, richtung_deg=r, brennweite_mm=28,
                                   einstellung="A")
                              for t, lon, r in [(0, 179.9, 359), (.5, 180, 0), (1, -179.9, 1)]]}]


class Interpolation(unittest.TestCase):
    def test_kuerzester_weg_ueber_nord_und_datumsgrenze(self):
        frames = flug(beispiel())
        self.assertEqual(len(frames), 60)
        self.assertAlmostEqual(frames[15]["richtung_deg"], 359.5)
        self.assertAlmostEqual(frames[45]["richtung_deg"], .5)
        self.assertAlmostEqual(frames[45]["lon"], -179.95)

    def test_kubisch_mit_unregelmaessigen_abstaenden(self):
        f = spline([0, 1, 3], [0, 2, 1])
        self.assertAlmostEqual(f(.5), 1.15625)
        self.assertEqual(f(3), 1)
        eps = 1e-4
        links = (f(1) - 2*f(1-eps) + f(1-2*eps))/eps**2
        rechts = (f(1) - 2*f(1+eps) + f(1+2*eps))/eps**2
        self.assertAlmostEqual(links, -2.5, places=3)
        self.assertAlmostEqual(rechts, -2.5, places=3)
        with self.assertRaises(ValueError):
            f(3.1)

    def test_kein_ueberblenden_am_schnitt(self):
        a, b = beispiel()[0], beispiel()[0]
        b.update(einstellung="B", beginn_s=1, ende_s=2)
        for p in b["stuetzpunkte"]:
            p.update(einstellung="B", sekunde=1+p["sekunde"], lat=40)
        frames = flug([a, b])
        self.assertEqual([frames[j]["lat"] for j in (59, 60)], [43., 40])

    def test_ungueltige_zeitachse(self):
        for key, wert in (("beginn_s", .5), ("ende_s", .5), ("ende_s", 120.5)):
            probe = beispiel()
            probe[0][key] = wert
            with self.assertRaises(ValueError):
                flug(probe)
        for t in (0, .6, .5001, 1):
            probe = beispiel()
            probe[0]["stuetzpunkte"][1]["sekunde"] = t
            with self.assertRaises(ValueError):
                flug(probe)
        with self.assertRaises(ValueError):
            flug([])

    def test_fehlerhafte_kamera(self):
        for k, v in (("lat", 99), ("lon", -182), ("neigung_deg", 90), ("richtung_deg", math.inf),
                     ("entfernung_m", 0), ("brennweite_mm", math.nan), ("lat", True),
                     ("einstellung", "B")):
            probe = beispiel()
            probe[0]["stuetzpunkte"][1][k] = v
            with self.assertRaises(ValueError, msg=k):
                flug(probe)

    def test_ueberschwinger_zwischen_gueltigen_punkten(self):
        probe = beispiel()
        for p, d in zip(probe[0]["stuetzpunkte"], (1, 1, 1000)):
            p["entfernung_m"] = d
        with self.assertRaises(ValueError):
            flug(probe)


class Reise(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames = flug(LISTE)
        cls.regie = regie(LISTE, deepcopy(cls.frames))

    def test_zahl_der_bilder_und_alle_halben_sekunden(self):
        self.assertEqual(HZ, 60)
        self.assertEqual(len(self.frames), 7020)
        self.assertEqual(len(LISTE), 11)
        for s in LISTE:
            punkte = s["stuetzpunkte"]
            self.assertTrue(all(b["sekunde"]-a["sekunde"] == .5 for a, b in zip(punkte, punkte[1:])))
            for p in punkte[:-1]:
                f = self.frames[bild(p["sekunde"])]
                self.assertEqual(f["einstellung"], s["einstellung"])
                for k in FELDER:
                    self.assertAlmostEqual(f[k], p[k], places=9)

    def test_titel_ton_und_tage(self):
        film = LISTE[0]["film"]
        self.assertFalse(film["ton"])
        self.assertEqual(film["format_pt"], [1206, 2622])
        self.assertEqual(film["fps"], HZ)
        self.assertEqual([s["titel"] for s in LISTE if s["titel"]], ["Toskana"])
        self.assertEqual(sorted(set(s["tag"] for s in LISTE)), list(range(1, 10)))
        self.assertTrue(all(p["titel"] is None for p in self.regie[180:]))

    def test_fototermine_und_licht(self):
        self.assertEqual(sha256(FOTOS).hexdigest(), LISTE[0]["film"]["fotoquelle_sha256"])
        fotos = {f["nr"]: f for f in json.loads(FOTOS)}
        self.assertEqual(len(fotos), 60)
        nummern = []
        for s in LISTE:
            self.assertEqual(s["sonne"], s["fotos"][0]["sonne"])
            self.assertEqual(s["uhrzeit"], s["sonne"]["uhrzeit"])
            zuletzt = s["beginn_s"]
            for f in s["fotos"]:
                nr = f["nr"]
                nummern.append(nr)
                alt, q = fotos[nr], f["sonne"]
                for k in ("nr", "lat", "lon", "tag", "uhrzeit"):
                    self.assertEqual(q[k], alt[k])
                zeit = datetime.fromisoformat(q["lokal"])
                self.assertEqual(zeit.utcoffset(), timedelta(hours=2))
                self.assertEqual(zeit.date(), date(2026, 6, 17) + timedelta(days=s["tag"]))
                self.assertEqual(zeit.strftime("%H:%M"), alt["uhrzeit"])
                self.assertEqual(q["datum"], s["datum"])
                self.assertEqual(q["tag"], s["tag"])
                for k, v in sonnenstand(q["lokal"], alt["lat"], alt["lon"]).items():
                    self.assertEqual(q[k], v)
                self.assertTrue(zuletzt <= f["sekunde"] < f["ende_s"] <= s["ende_s"])
                self.assertGreater(bild(f["ende_s"])-bild(f["sekunde"]), bild(f["ein_s"])+bild(f["aus_s"]))
                zuletzt = f["ende_s"]
                for p in self.regie[bild(f["sekunde"]):bild(f["ende_s"])]:
                    self.assertEqual(p["foto"]["nr"], nr)
                    self.assertEqual(p["sonne"], {k: q[k] for k in p["sonne"]})
        self.assertEqual(nummern, [7, 8, 13, 16, 21, 25, 31, 32, 37, 38, 41, 44, 51, 53, 58, 60])
        self.assertEqual(self.regie[-1]["sonne"]["direkt_faktor"], 0)

    def test_sonnenstand_zeitbasis_und_richtung(self):
        ost = sonnenstand("2026-06-21T08:35:00+02:00", 43.619925, 11.250605)
        self.assertEqual(ost, sonnenstand("2026-06-21T06:35:00+00:00", 43.619925, 11.250605))
        self.assertAlmostEqual(ost["azimut_deg"], 85, delta=.2)
        self.assertAlmostEqual(ost["hoehe_deg"], 30, delta=.3)
        with self.assertRaises(ValueError):
            sonnenstand("2026-06-21T08:35", 43.6, 11.25)
        for s in (LISTE[3], LISTE[6]):
            a, b = s["fotos"]
            mitte = (a["ende_s"] + b["sekunde"]) / 2
            self.assertEqual(licht(s["fotos"], mitte)["direkt_faktor"], 0)

    def test_beschnitt_seitenverhaeltnis_und_schriftraum(self):
        orig = {f["nr"]: f for f in json.loads(FOTOS)}
        for s in LISTE:
            for f in s["fotos"]:
                p = orig[f["nr"]]
                x, y, w, h = f["ausschnitt_xywh"]
                self.assertTrue(0 <= x < x+w <= 1 and 0 <= y < y+h <= 1)
                self.assertAlmostEqual(w*p["breite_px"]/(h*p["hoehe_px"]),
                                       f["breite"]*1206/(f["hoehe"]*2622), places=6)
                self.assertTrue(f["breite"]/2 <= f["x"] <= 1-f["breite"]/2)
                self.assertTrue(f["hoehe"]/2 <= f["y"] <= .87-f["hoehe"]/2)

    def test_weg_ohne_luecke_und_freier_fadenkopf_ueber_land(self):
        for a, b in zip(LISTE, LISTE[1:]):
            self.assertEqual(a["faden"][-1], b["faden"][0])
        for s in (LISTE[3], LISTE[6]):
            fn = faden(s)
            for k in s["faden"]:
                self.assertEqual(fn(k["sekunde"]), {"lat": k["lat"], "lon": k["lon"]})
            for p in self.regie[bild(s["beginn_s"]):bild(s["ende_s"])]:
                kopf = p["fadenkopf"]
                x, y = bildpunkt(p, s["bezug_m"], (kopf["lat"], kopf["lon"], s["bezug_m"]))
                self.assertTrue(.47 < x < .53 and .47 < y < .53)
                f = p["foto"]
                if f:
                    self.assertGreater(abs(y-f["y"]), f["hoehe"]/2)

    def test_teil_50_im_original(self):
        pfad = BASIS / "filmkamera/kamera_pruefen.py"
        spec = importlib.util.spec_from_file_location("teil50", pfad)
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
        bericht = modul.pruefen(self.frames)
        self.assertEqual([(v["regel"], v["von_bild"], v["bis_bild_exklusiv"])
                          for v in bericht["verstoesse"]], [("HORIZONT", 6275, 6690)])
        self.assertEqual([s["note"] for s in bericht["einstellungen"]], [1]*9+[2, 1])

    def test_cli_und_unveraenderte_eingabe(self):
        with tempfile.TemporaryDirectory() as ort:
            datei = Path(ort)/"probe.json"
            datei.write_text(json.dumps(beispiel()), encoding="utf-8")
            cmd = [sys.executable, str(SCHNITT.with_name("flug.py")), str(datei)]
            r = subprocess.run(cmd, capture_output=True, check=True)
            self.assertEqual(json.loads(r.stdout), flug(beispiel()))
            r = subprocess.run(cmd + ["-o", str(datei)], capture_output=True)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(json.loads(datei.read_bytes()), beispiel())


class Sicht(unittest.TestCase):
    def test_letzter_durchtritt_ist_der_kritische(self):
        ring = [(1, 1), (1, 3), (3, 3), (3, 1), (1, 1)]
        self.assertAlmostEqual(schnitt((2, 0), (2, 4), ring), .75)
        self.assertEqual(schnitt((2, 0), (2, 2), ring), 1.)
        self.assertIsNone(schnitt((0, 0), (0, 4), ring))

    def test_hoehen_und_schaetzungen(self):
        self.assertEqual(hoehe({"id": "w182529612", "tags": {"height": "54"}}), 56.25)
        self.assertEqual(hoehe({"id": "x", "tags": {"height": "90 m"}}), 90)
        self.assertEqual(hoehe({"id": "y", "tags": {"building:levels": "6"}}), 30)
        self.assertEqual(hoehe({"id": "z", "tags": {"man_made": "tower"}}), 60)


if __name__ == "__main__":
    unittest.main()
