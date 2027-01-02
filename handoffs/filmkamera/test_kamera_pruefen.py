"""Aus dem Ordner mit den beiden Python- und JSON-Dateien mit python3 -m unittest -v starten."""
import json
import math
import subprocess
import sys
import unittest
from pathlib import Path
from itertools import product

if __package__:
    from .kamera_pruefen import GRENZEN, HZ, SENSOR_B, pruefen
else:
    from kamera_pruefen import GRENZEN, HZ, SENSOR_B, pruefen


def flug(n=600, tempo=.06, **felder):
    """Seitwärts am Äquator. 6 % Bildbreite/s bei 200 m Abstand sind ca. 7,64 m/s."""
    schritt = math.degrees(tempo * 200 * SENSOR_B / 26 / 6378137 / HZ)
    return [dict({"lat": 0, "lon": i*schritt, "brennweite_mm": 26, "entfernung_m": 200,
                  "neigung_deg": 70, "richtung_deg": 0}, **felder) for i in range(n)]


def regeln(bilder, **optionen):
    return {t["regel"] for t in pruefen(bilder, **optionen)["verstoesse"]}


class Kameratest(unittest.TestCase):
    def test_guter_flug(self):
        bilder = flug(himmel_anteil=.22, verdeckt_anteil=0, nah_anteil=.10, wandabstand_m=80)
        for ruhig in (False, True):
            ergebnis = pruefen(bilder, ruhig)
            self.assertEqual(ergebnis["verstoesse"], [])
            einstellung = ergebnis["einstellungen"][0]
            self.assertEqual(einstellung["note"], 1)
            self.assertEqual(set(einstellung["messanteile"].values()), {1})

    def test_von_oben(self):
        for neigung in (0, 10, 33, 50):
            ergebnis = pruefen(flug(neigung_deg=neigung))
            self.assertEqual([e["regel"] for e in ergebnis["verstoesse"]], ["HORIZONT"])
            self.assertEqual(ergebnis["einstellungen"][0]["note"], 5)
            self.assertEqual(ergebnis["verstoesse"][0]["von_s"], 0)
            self.assertEqual(ergebnis["verstoesse"][0]["bis_s_exklusiv"], 10)

    def test_stillstand_und_minimaldauer(self):
        self.assertEqual(regeln(flug(75, 0)), set())  # nur 74 Intervalle
        self.assertEqual(regeln(flug(76, 0)), {"STILLSTAND"})
        ergebnis = pruefen(flug(600, 0))
        self.assertEqual(ergebnis["verstoesse"][0]["erkannt_s"], 1.25)
        self.assertEqual(ergebnis["einstellungen"][0]["note"], 5)
        self.assertEqual(set(ergebnis["einstellungen"][0]["messanteile"].values()), {0})

    def test_einzelner_ruck(self):
        bilder = flug()
        bilder[120]["lon"] += .00001
        ergebnis = pruefen(bilder)
        self.assertEqual(len(ergebnis["verstoesse"]), 1)
        ruck = ergebnis["verstoesse"][0]
        self.assertEqual(ruck["regel"], "RUCK")
        self.assertEqual(ruck["von_s"], 2)
        self.assertEqual(ruck["bis_s_exklusiv"], 2.05)
        self.assertEqual(ergebnis["einstellungen"][0]["note"], 4)

    def test_symmetrische_rucke(self):
        for feld, sprung in (("brennweite_mm", 35), ("richtung_deg", 10)):
            bilder = flug(60, 0, neigung_deg=0)
            for b in bilder[30:]:
                b[feld] = sprung
            self.assertEqual(regeln(bilder), {"RUCK"})
            self.assertEqual(pruefen(bilder)["verstoesse"][0]["von_s"], .5)

    def test_leerer_flug_und_einzelbild(self):
        self.assertEqual(regeln([]), {"LEER"})
        self.assertEqual(pruefen([])["note"], 6)
        self.assertEqual(pruefen([])["einstellungen"], [])
        self.assertEqual(regeln(flug(1)), {"ZU_KURZ"})
        self.assertEqual(pruefen(flug(1))["einstellungen"][0]["note"], 6)

    def test_drei_bilder_fuer_zwei_intervalle(self):
        for n in (1, 2):
            self.assertEqual(regeln(flug(n)), {"ZU_KURZ"})
        self.assertEqual(regeln(flug(3)), set())

    def test_horizont_grenzwerte(self):
        for y in (.04, .48, .03999, .48001):
            winkel = math.degrees(math.atan2(24, 36*(.5-y)))
            bilder = flug(180, neigung_deg=winkel, brennweite_mm=24)
            self.assertEqual(regeln(bilder), set() if .04 <= y <= .48 else {"HORIZONT"})

    def test_schnitt_mit_sprung_und_neuem_objektiv(self):
        erster = flug(240, einstellung="Bucht")
        zweiter = flug(300, einstellung="Turm", brennweite_mm=35, richtung_deg=180)
        for b in zweiter:
            b["lon"] += 12
            b["lat"] += 40
        ausgabe = pruefen(erster + zweiter)
        self.assertEqual(ausgabe["verstoesse"], [])
        self.assertEqual([e["note"] for e in ausgabe["einstellungen"]], [1, 1])
        self.assertEqual(ausgabe["einstellungen"][1]["von_s"], 4)
        for b in zweiter:
            b["einstellung"] = "Bucht"
        self.assertIn("RUCK", regeln(erster + zweiter))

    def test_horizont_ueber_schnitt(self):
        bilder = flug(91, neigung_deg=33, einstellung=1) + flug(89, himmel_anteil=.03, einstellung=2)
        self.assertEqual(regeln(bilder[:-1]), set())
        ausgabe = pruefen(bilder)
        self.assertEqual(len(ausgabe["verstoesse"]), 1)
        self.assertEqual(ausgabe["verstoesse"][0]["bis_s_exklusiv"], 3)
        self.assertEqual([e["note"] for e in ausgabe["einstellungen"]], [5, 5])

    def test_normal_und_ruhig(self):
        self.assertEqual(regeln(flug(120, .18)), set())
        self.assertEqual(regeln(flug(120, .18), ruhig=True), {"TEMPO"})
        self.assertEqual(regeln(flug(120, .008)), {"STILLSTAND"})
        self.assertEqual(regeln(flug(120, .008), ruhig=True), set())
        self.assertEqual(regeln(flug(120, .012)), set())
        self.assertEqual(regeln(flug(120, .30)), set())
        self.assertEqual(regeln(flug(12, .31)), set())
        self.assertEqual(regeln(flug(13, .31)), {"TEMPO"})

    def test_norddurchgang_und_datumsgrenze(self):
        bilder = flug(90)
        for i, b in enumerate(bilder):
            b["lon"] = (b["lon"] + 359.99995) % 360 - 180
            b["richtung_deg"] = (359 + 3*i/HZ) % 360
        self.assertEqual(regeln(bilder), set())

    def test_schwenk_ist_kein_stillstand(self):
        bilder = flug(120, 0)
        for i, b in enumerate(bilder):
            b["richtung_deg"] = 3*i/HZ
        self.assertEqual(regeln(bilder), set())
        for i, b in enumerate(bilder):
            b["richtung_deg"] = 14*i/HZ
        self.assertIn("DREHUNG", regeln(bilder))
        self.assertNotIn("RUCK", regeln(bilder))
        for i, b in enumerate(bilder):
            b.update(richtung_deg=0, neigung_deg=62 + i*10/HZ)
        self.assertIn("DREHUNG", regeln(bilder))

    def test_wechsel_der_brennweite(self):
        bilder = flug(60)
        for i, b in enumerate(bilder):
            b["brennweite_mm"] *= math.exp(.25*i/HZ)
        self.assertIn("ZOOM", regeln(bilder))

    def test_optionale_messdaten(self):
        bilder = flug(240, nah_anteil=.35, verdeckt_anteil=.20, wandabstand_m=2, himmel_anteil=.04)
        self.assertEqual(regeln(bilder), set())
        for i in range(60, 72):
            bilder[i]["verdeckt_anteil"] = .21
        for i in range(61, 67):
            bilder[i]["nah_anteil"] = .36
        bilder[63]["wandabstand_m"] = 1.9
        self.assertEqual(regeln(bilder), {"WAND", "VERDECKT", "KOLLISION"})
        self.assertEqual(pruefen(bilder)["einstellungen"][0]["note"], 5)
        del bilder[63]["verdeckt_anteil"]
        self.assertNotIn("VERDECKT", regeln(bilder))
        self.assertAlmostEqual(pruefen(bilder)["einstellungen"][0]["messanteile"]["verdeckt_anteil"], 239/240)

    def test_kurzformen(self):
        bilder = flug(60)
        for b in bilder:
            for feld, kurz in zip(tuple(b), ("breite", "laenge", "brennweite", "entfernung", "neigung", "richtung")):
                b[kurz] = b.pop(feld)
        self.assertEqual(regeln(bilder), set())

    def test_fehlerhafte_eingabe(self):
        for bilder in ({}, [None], [{}], flug(1, breite=0), flug(1, lat=True), flug(1, lon=181),
                       flug(1, neigung_deg=91), flug(1, brennweite_mm=0), flug(1, entfernung_m=-1),
                       flug(1, richtung_deg=math.nan), flug(1, himmel_anteil=1.1),
                       flug(1, nah_anteil=None), flug(1, einstellung=2, shot=1),
                       flug(1, einstellung=2) + flug(2)):
            with self.subTest(bilder=bilder), self.assertRaises(ValueError):
                pruefen(bilder)

    def test_kommandozeile(self):
        skript = Path(__file__).with_name("kamera_pruefen.py")
        for daten, code in ((flug(60), 0), (flug(60, .21), 1), ([], 1), ([{}], 2)):
            p = subprocess.run([sys.executable, str(skript), "--ruhig"],
                               input=json.dumps(daten), capture_output=True, text=True, check=False)
            self.assertEqual(p.returncode, code)
            self.assertIsInstance(json.loads(p.stderr if code == 2 else p.stdout), dict)


class Profiltest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def lesen(name):
            return json.loads(Path(__file__).with_name(name).read_text(encoding="utf-8"))
        cls.regel = lesen("regeln.json")
        cls.filme = lesen("vorbilder.json")

    def test_tabellen_und_grenzen(self):
        r = self.regel
        self.assertEqual(r["verbote"], GRENZEN)
        self.assertAlmostEqual(r["bild"]["sensor_breit_mm"], SENSOR_B)
        self.assertEqual(r["bild"]["hz"], HZ)
        self.assertEqual(len(r["faelle"]), 56)
        self.assertEqual({(p["ort"], p["phase"]) for p in r["faelle"]},
                         {(o, a) for o in r["ortswahl"]["profile"] for a in r["phasen"]})
        self.assertEqual(sum(w for w, *_ in r["richtungssuche"]["terme"]), 100)
        for p in r["faelle"]:
            for name, werte in p.items():
                if isinstance(werte, list):
                    self.assertLess(werte[0], werte[1], name)
            self.assertEqual([x / 2 for x in p["tempo_B_s"]], p["ruhig_B_s"])

    def test_alle_ecken_der_geometrie(self):
        for p in self.regel["faelle"]:
            for t, d, f, b in product(*(p[k] for k in (
                    "neigung_grad", "entfernung_m", "brennweite_mm", "tempo_B_s"))):
                rad = math.radians(t)
                for k, wert in (("hoehe_ueber_bezug_m", d * math.cos(rad)),
                                ("horizont_von_oben", .5 - f / 36 / math.tan(rad)),
                                ("quer_m_s", d * b * SENSOR_B / f)):
                    lo, hi = p[k]
                    self.assertTrue(lo - 1e-10 <= wert <= hi + 1e-10, (p, k, wert))

    def test_beide_tempi_in_allen_56_faellen(self):
        # Kontrollierter Querflug. Keine Aussage über die Sichtbarkeit im Gelände.
        for p in self.regel["faelle"]:
            d, f, t, b = [sum(p[k]) / 2 for k in (
                "entfernung_m", "brennweite_mm", "neigung_grad", "tempo_B_s")]
            for ruhig in (False, True):
                v = b * d * SENSOR_B / f * (.5 if ruhig else 1)
                dl = math.degrees(v / HZ / 6378137)
                bilder = [dict(lat=0, lon=i*dl, neigung_deg=t, richtung_deg=0,
                               entfernung_m=d, brennweite_mm=f) for i in range(3*HZ)]
                self.assertEqual(regeln(bilder, ruhig=ruhig), set(), (p, ruhig))

    def test_ortsbeispiele(self):
        for z in self.regel["beispiele"]:
            lat, lon = z["ziel_lat_lon"]
            a, t = map(math.radians, (z["richtung_deg"], z["neigung_grad"]))
            d, f = z["entfernung_m"], z["brennweite_mm"]
            self.assertAlmostEqual(d * math.cos(t), z["hoehe_ueber_bezug_m"], 2)
            self.assertAlmostEqual(.5 - f / 36 / math.tan(t), z["horizont_von_oben"], 5)
            for p in self.regel["faelle"]:
                if p["ort"] == z["ort"] and p["phase"] in ("ankunft", "halt", "abflug"):
                    for k in ("entfernung_m", "neigung_grad", "brennweite_mm", "tempo_B_s"):
                        self.assertTrue(p[k][0] <= z[k] <= p[k][1], (z, p, k))
            # Lokale Näherung um den Anker. t = 10 s ist die Endgrenze von 600 Bildern.
            grund = d * math.sin(t)
            q = 1 - 6.6943799901413165e-3 * math.sin(math.radians(lat))**2
            m = 6378137 * (1 - 6.6943799901413165e-3) / q**1.5
            n = 6378137 * math.cos(math.radians(lat)) / math.sqrt(q)
            for ruhig in (False, True):
                v = z["quer_rechts_m_s"] * (.5 if ruhig else 1)
                bilder = []
                for i in range(10 * HZ):
                    quer = (i/HZ - 5) * v
                    ost = -grund * math.sin(a) + quer * math.cos(a)
                    nord = -grund * math.cos(a) - quer * math.sin(a)
                    bilder.append(dict(lat=lat+math.degrees(nord/m), lon=lon+math.degrees(ost/n),
                                       richtung_deg=z["richtung_deg"], neigung_deg=z["neigung_grad"],
                                       entfernung_m=d, brennweite_mm=f))
                self.assertEqual(regeln(bilder, ruhig=ruhig), set(), (z, ruhig))
                xs = z["ruhig_ziel_x" if ruhig else "ziel_x"]
                for sekunde, x in zip(z["zeit_s"], xs):
                    self.assertAlmostEqual(.5 - (sekunde-5)*v*f/(d*SENSOR_B), x, 5)

    def test_messreihe(self):
        eintraege = self.filme["einstellungen"]
        self.assertEqual(len(eintraege), self.filme["anzahl"])
        self.assertGreaterEqual(len(eintraege), 20)
        self.assertEqual(len({(e["sha256_film"], e["von_s"]) for e in eintraege}), len(eintraege))
        gesperrt = {x["url"] for x in self.filme["nicht_angesehen_ohne_messwerte"]}
        for e in eintraege:
            self.assertNotIn(e["url"], gesperrt)
            self.assertGreater(e["messpaare"], 0)
            self.assertAlmostEqual(e["bis_s"] - e["von_s"], e["dauer_s"], 5)
            self.assertIn(e["methode"], self.filme["methoden"])


if __name__ == "__main__":
    unittest.main()
