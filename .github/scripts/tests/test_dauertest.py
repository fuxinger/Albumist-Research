"""Tests des Dauertests je App-Stand (E30-101): echte Swift-6.4.3-Ausgaben (grün, rot, verkleinert; von der roten sind die
Fotozeilen weggelassen) und nachgebaute Listen der GitHub-API.

Start: python3 -m unittest discover -s .github/scripts/tests
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import dauertest as d  # noqa: E402

DATEN = Path(__file__).parent / "daten"
REPO = Path(__file__).resolve().parents[3]
OFFEN = REPO / "kampagnen" / "linux" / "bekannt.json"
# fest: Fällt ein behobener Befund aus der echten Liste weg, prüfen die Tests hier weiter beide Arten von Einträgen
BEKANNT = DATEN / "dauertest-bekannt-20261222.json"
GRUEN, ROT, KLEIN = ((DATEN / f"dauertest-{n}-swift643.log").read_text(encoding="utf-8") for n in ("gruen", "rot", "klein"))
STAND = "0123456789ab/voll"


def lauf(titel, status="completed", conclusion="success", minuten=90):
    return {"display_title": titel, "status": status, "conclusion": conclusion, "run_started_at": "2026-12-22T00:00:00Z",
            "updated_at": f"2026-12-22T{minuten // 60:02d}:{minuten % 60:02d}:00Z"}


def eigener(stand=STAND, nr=1, **k):
    return lauf(f"Kampagne Linux (A137) · Stand {stand} · Lauf {nr} · App {'a' * 40}", **k)


class Stand(unittest.TestCase):
    QUELLEN = {"tree": [{"path": p, "sha": p[-3:] * 3} for p in ("AlbumistCore", "AlbumistEngine", "AlbumistStore", "AlbumistMap")]}
    WURZEL = {"tree": [{"path": "Package.resolved", "sha": "r1"}, {"path": "App", "sha": "a1"}, {"path": "Tests", "sha": "t1"}]}

    def geaendert(self, wo, pfad):
        neu = json.loads(json.dumps({"q": self.QUELLEN, "w": self.WURZEL}))
        next(e for e in neu[wo]["tree"] if e["path"] == pfad)["sha"] = "neu"
        return d.fingerabdruck(neu["w"], neu["q"])

    def test_nur_code_den_die_tests_ausfuehren(self):
        vorher = d.fingerabdruck(self.WURZEL, self.QUELLEN)
        self.assertRegex(vorher, r"^[0-9a-f]{12}$")
        for wo, pfad, anders in (("q", "AlbumistCore", True), ("q", "AlbumistEngine", True), ("q", "AlbumistStore", True),
                                 ("w", "Package.resolved", True), ("q", "AlbumistMap", False), ("w", "App", False), ("w", "Tests", False)):
            with self.subTest(pfad=pfad):
                self.assertEqual(self.geaendert(wo, pfad) != vorher, anders)

    def test_fehlender_ordner_bricht_ab(self):
        with self.assertRaises(SystemExit):
            d.fingerabdruck(self.WURZEL, {"tree": self.QUELLEN["tree"][1:]})


class Bestellen(unittest.TestCase):
    def test_neuer_stand(self):
        self.assertEqual(d.entscheiden([], STAND, "2026-12-22")["lauf_nr"], 1)
        e = d.entscheiden([eigener("ffffffffffff/voll", 4), lauf("Kampagne Linux (A137)"), eigener("eeeeeeeeeeee/voll", 3)], STAND, "2026-12-22")
        self.assertTrue(e["bestellen"])
        self.assertEqual(e["lauf_nr"], 5)

    def test_am_tag_haben_die_macs_vorfahrt(self):
        fenster = json.loads((REPO / "kampagnen/linux/dauertest.json").read_text(encoding="utf-8"))["bestellen_utc"]
        for stunde in range(24):
            with self.subTest(stunde=stunde):
                e = d.entscheiden([], STAND, "2026-12-31", stunde, fenster)
                self.assertEqual(e["bestellen"], stunde >= 19 or stunde < 2, e["grund"])
                self.assertTrue(d.entscheiden([], STAND, "2026-12-31", stunde, None)["bestellen"])
        self.assertTrue(d.im_fenster(9, [8, 10]))
        self.assertFalse(d.im_fenster(10, [8, 10]))
        # Ein schon gerechneter Stand bleibt es auch nachts.
        self.assertFalse(d.entscheiden([eigener()], STAND, "2026-12-31", 22, fenster)["bestellen"])

    def test_der_befehl_liest_uhr_und_fenster(self):
        gesehen = []
        with tempfile.TemporaryDirectory() as o:
            werte = {"laeufe": [], "wurzel": Stand.WURZEL, "quellen": Stand.QUELLEN, "umfang": {"name": "voll", "bestellen_utc": [19, 2]}}
            args = ["bestellen"]
            for name, wert in werte.items():
                (Path(o) / name).write_text(json.dumps(wert), encoding="utf-8")
                args += [f"--{name}", str(Path(o) / name)]
            with mock.patch.dict(os.environ, {"GITHUB_OUTPUT": str(Path(o) / "aus")}), mock.patch.object(
                    d, "entscheiden", side_effect=lambda *a: gesehen.append(a) or {"bestellen": False, "grund": "Test"}):
                d.main(args)
        self.assertIn(gesehen[0][3], range(24))
        self.assertEqual(gesehen[0][4], [19, 2])

    def test_nie_zweimal_derselbe_stand(self):
        for ende in ("success", "failure"):
            with self.subTest(ende=ende):
                self.assertFalse(d.entscheiden([eigener(conclusion=ende)], STAND, "2026-12-22")["bestellen"])

    def test_anderer_umfang_ist_ein_neuer_lauf(self):
        self.assertTrue(d.entscheiden([eigener("0123456789ab/vorab")], STAND, "2026-12-22")["bestellen"])

    def test_ein_abbruch_wird_einmal_nachbestellt(self):
        ab = eigener(conclusion="cancelled")
        self.assertTrue(d.entscheiden([ab], STAND, "2026-12-22")["bestellen"])
        self.assertFalse(d.entscheiden([ab, ab], STAND, "2026-12-22")["bestellen"])

    def test_nichts_solange_ein_lauf_wartet_oder_rechnet(self):
        for status in ("queued", "in_progress", "pending", "waiting", "requested"):
            with self.subTest(status=status):
                self.assertFalse(d.entscheiden([lauf("Kampagne Linux (A137)", status=status, conclusion=None)], STAND, "2026-12-22")["bestellen"])

    def test_ende_und_kaputter_stand(self):
        self.assertFalse(d.entscheiden([], STAND, "2027-01-07")["bestellen"])
        self.assertTrue(d.entscheiden([], STAND, "2027-01-06")["bestellen"])
        kurz = [eigener(f"{c * 12}/voll", conclusion="failure", minuten=9) for c in "ab"]
        self.assertFalse(d.entscheiden(kurz, STAND, "2026-12-22")["bestellen"])
        self.assertTrue(d.entscheiden([kurz[0], eigener("c" * 12 + "/voll")], STAND, "2026-12-22")["bestellen"])

    def test_befehl_schreibt_die_eingaben(self):
        with tempfile.TemporaryDirectory() as t:
            dateien = {"laeufe": [], "wurzel": Stand.WURZEL, "quellen": Stand.QUELLEN,
                       "umfang": json.loads((REPO / "kampagnen/linux/dauertest.json").read_text(encoding="utf-8"))}
            args = ["bestellen"]
            for name, inhalt in dateien.items():
                (Path(t) / name).write_text(json.dumps(inhalt), encoding="utf-8")
                args += [f"--{name}", str(Path(t) / name)]
            aus = Path(t) / "aus"
            with mock.patch.dict(os.environ, {"GITHUB_OUTPUT": str(aus)}), mock.patch.object(d, "entscheiden", return_value={
                    "bestellen": True, "grund": "neu", "lauf_nr": 3}):
                self.assertEqual(d.main(args), 0)
            werte = dict(z.split("=", 1) for z in aus.read_text(encoding="utf-8").splitlines())
        self.assertEqual(werte["bestellen"], "ja")
        self.assertEqual(int(werte["erster_seed"]), d.ERSTER_ALT + 2 * 8 * int(werte["seeds_je_job"]))
        self.assertRegex(f"Stand {werte['stand']} · Lauf 3", d.TITEL)


class Umfang(unittest.TestCase):
    def test_datei(self):
        u = json.loads((REPO / "kampagnen/linux/dauertest.json").read_text(encoding="utf-8"))
        self.assertRegex(u["name"], r"^[a-z]+$")
        matrix = d.plan(d.ERSTER_ALT, u["seeds_je_job"], u["jobs_je_architektur"], "beide", 1, u["arten_je_job"], u["a141_je_job"])
        je_art = sum(e["arten"] for e in matrix)
        self.assertEqual(je_art >= d.JE_STAND_JE_ART, u["name"] == "voll")
        self.assertEqual(je_art == 0, u["name"] == "alt")


class Plan(unittest.TestCase):
    def test_kein_seed_doppelt_auch_nicht_im_naechsten_lauf(self):
        laeufe = [d.plan(d.ERSTER_ALT, 1250, 4, "beide", nr, 105, 125) for nr in (1, 2)]
        for name, start in (("arten", d.ERSTER_ARTEN), ("a141", d.ERSTER_A141)):
            seeds = [s for m in laeufe for e in m for s in range(e[f"{name}_erster"], e[f"{name}_erster"] + e[name])]
            self.assertEqual(seeds, list(range(start, start + len(seeds))))
        je_art = sum(e["arten"] for e in laeufe[0])
        self.assertGreaterEqual(je_art, d.JE_STAND_JE_ART)
        self.assertGreaterEqual(je_art * len(d.ARTEN), 10_000)
        self.assertEqual(sum(e["a141"] for e in laeufe[0]), 1_000)
        self.assertEqual(sum(e["anzahl"] for e in laeufe[0]), 10_000)

    def test_grenzen(self):
        for nr, arten, a141 in ((0, 1, 1), (1, 201, 1), (1, 1, 301)):
            with self.subTest(nr=nr), self.assertRaises(SystemExit):
                d.plan(d.ERSTER_ALT, 1250, 4, "beide", nr, arten, a141)


class Lesen(unittest.TestCase):
    def test_gruen(self):
        b = d.lies_arten(GRUEN, 0, 4)
        self.assertEqual((b["status"], b["gerechnet"], b["rot"]), ("gruen", {"move": 2, "sparse": 2}, []))

    def test_nie_gruen_ohne_alle_faelle_oder_ohne_abschluss(self):
        self.assertEqual(d.lies_arten(GRUEN, 0, 5)["status"], "rechnerfehler")
        self.assertEqual(d.lies_arten(GRUEN.split("✔ Test run")[0], 0, 4)["status"], "rechnerfehler")
        self.assertEqual(d.lies_arten("", 0, 0)["status"], "rechnerfehler")
        self.assertEqual(d.lies_arten(GRUEN, 1, 4)["status"], "rechnerfehler")  # rot, aber kein Fall sagt es
        self.assertEqual(d.lies_arten(ROT, 0, 2)["status"], "rechnerfehler")  # Fall rot, aber der Lauf sagt grün
        # Ein App-Stand ohne die neuen Arten: Swift Testing findet keinen Test.
        self.assertEqual(d.lies_arten("✔ Test run with 0 tests in 0 suites passed after 0.001 seconds.\n", 0, 60)["status"], "rechnerfehler")

    def test_rot_mit_regel_und_text(self):
        b = d.lies_arten(ROT, 1, 2)
        self.assertEqual(b["status"], "rot")
        self.assertEqual([(r["art"], r["seed"], r["regel"]) for r in b["rot"]], [("weekends", 12, "F1"), ("clock", 12, "Nn")])
        self.assertIn("Westkap-Roadtrip", b["rot"][1]["text"])

    def test_haenger_und_absturz(self):
        self.assertEqual(d.lies_arten("TEST_HANG x running for 60 s", 124, 2)["status"], "haenger")
        self.assertEqual(d.lies_arten(ROT.split("KIND|")[0] + "Fatal error: Index out of range", 132, 2)["status"], "absturz")

    def test_kleinster_fall(self):
        klein = d.kleinster_fall(KLEIN)
        self.assertTrue(klein.startswith("Smallest library still red after 27 checks"))
        self.assertIn("24 photos, 1 trips, 0 albums", klein)
        self.assertNotIn("✘", klein)
        self.assertIsNone(d.kleinster_fall(GRUEN))


class Bekannt(unittest.TestCase):
    def setUp(self):
        self.liste = d.lade_bekannt(BEKANNT, "2026-12-22")
        self.rot = d.lies_arten(ROT, 1, 2)["rot"]

    def test_echte_faelle(self):
        self.assertEqual([d.befundnummer(r, self.liste) for r in self.rot], ["Z330", "Z348"])

    def test_nur_genau_dieser_fehler(self):
        wochenende, name = self.rot
        for fall in ({**wochenende, "art": "clock"}, {**wochenende, "regel": "F7"},
                     # kein Foto in einem Album, das für die Reise steht: ein anderer Fehler als Z330
                     {**wochenende, "text": wochenende["text"].replace("17 of them", "0 of them")},
                     {**name, "text": name["text"].replace("-Roadtrip", "")},
                     {**name, "text": name["text"].replace("is not named after", "is not in the folder of the country with most of its")}):
            with self.subTest(fall=fall):
                self.assertIsNone(d.befundnummer(fall, self.liste))

    def test_nur_in_der_genannten_mediathek(self):
        fall = d.lies_arten("KIND|backToBack|1113|F13a|0 s|home found|backToBack seed 1113: 1425 photos, 12 trips, home Salzburg, "
                            "2 days there and back by plane|turned 95° west: 11 trips before, 12 after", 1, 1)["rot"][0]
        eintrag = {"befund": "Z416", "regeln": ["F13a"], "text": "^turned ", "mediathek": ", home Salzburg,", "bis": "2027-01-06"}
        self.assertEqual(d.befundnummer(fall, [eintrag]), "Z416")
        self.assertIsNone(d.befundnummer({**fall, "mediathek": fall["mediathek"].replace("Salzburg", "Wien")}, [eintrag]))
        self.assertIsNone(d.befundnummer({k: v for k, v in fall.items() if k != "mediathek"}, [eintrag]))

    def test_z416_mit_und_ohne_flughafentag(self):
        # Lauf 51279711610: Ohne einen Tag am Flughafen endet die Beschreibung mit dem Zuhause; gespiegelt ist wie gedreht.
        zeile = ("KIND|backToBack|{}|F13a|0 s|home found|backToBack seed {}: 1941 photos, 12 trips, home {}|{}: 11 trips before, "
                 "12 after; with [134] photos only before, with [28, 106] only after")
        liste = d.lade_bekannt(OFFEN, "2026-12-23")
        for seed, ort, wie, nummer in ((1335, "San José", "mirrored at the equator", "Z416"), (1344, "Salzburg", "turned 95° west", "Z416"),
                                       (1335, "San José de Maipo", "mirrored at the equator", None), (1344, "Wien", "turned 95° west", None)):
            with self.subTest(ort=ort):
                rot = d.lies_arten(zeile.format(seed, seed, ort, wie), 1, 1)["rot"][0]
                self.assertEqual(d.befundnummer(rot, liste), nummer)

    def test_z466_die_reise_fehlt_direkt_nach_ihrem_ende(self):
        zeile = ("KIND|years|5004|{}|19 s|home found|years seed 5004: 5458 photos, 21 trips, home Nairobi|{} the trip from 2025-12-02 "
                 "(12 days, 70 photos away) only 0 of them are in a trip; days with photos in the four months before: 57 at home, 22 elsewhere")
        liste = d.lade_bekannt(OFFEN, "2026-12-23")
        for regel, anfang, nummer in (("K3", "right after", "Z466"), ("K1", "right after", None), ("K3", "long after", None)):
            with self.subTest(regel=regel, anfang=anfang):
                rot = d.lies_arten(zeile.format(regel, anfang), 1, 1)["rot"][0]
                self.assertEqual(d.befundnummer(rot, liste), nummer)

    def test_selten_zu_hause_fotografiert(self):
        """Z497 und Z498 nur bei `sparse`; ein Album, das auch Reisefotos hält, bleibt unerklärt, und Z375 ist behoben."""
        zeile = "KIND|{}|4978|{}|1 s|home found|{} seed 4978: 442 photos, 6 trips, home Perth|{}"
        uhr = "23 hours later: 5 trips before, 6 after; with [] photos only before, with [55] only after"
        zu_hause = "„Lima, Januar 2025“ holds 7 everyday photos from home among its {}"
        liste = d.lade_bekannt(OFFEN, "2026-12-23")
        for art, regel, text, nummer in (("sparse", "F2", uhr, "Z497"), ("clock", "F2", uhr, None), ("sparse", "F3", zu_hause.format(7), "Z498"),
                                         ("sparse", "F3", zu_hause.format(70), None), ("long", "F3", zu_hause.format(7), None),
                                         ("route", "N", "„Singapur & Singapur, Mai 2025“: names Singapur twice", None)):
            with self.subTest(art=art, regel=regel, text=text):
                rot = d.lies_arten(zeile.format(art, regel, art, text), 1, 1)["rot"][0]
                self.assertEqual(d.befundnummer(rot, liste), nummer)

    def test_nach_der_frist_wieder_unerklaert(self):
        self.assertEqual(d.lade_bekannt(BEKANNT, "2027-01-07"), [])

    def test_die_echte_liste_ist_vollstaendig(self):
        self.assertEqual(len(d.lade_bekannt(OFFEN, "2026-12-22")), len(json.loads(OFFEN.read_text(encoding="utf-8"))["bekannt"]))

    def test_unvollstaendiger_eintrag_bricht_ab(self):
        gut = {"befund": "Z1", "regeln": ["F1"], "text": "x", "bis": "2027-01-01"}
        for fehlt in ({"befund": "?"}, {"regeln": []}, {"text": ""}, {"bis": "bald"}, {"arten": ["gibtesnicht"]}):
            with self.subTest(fehlt=fehlt), tempfile.TemporaryDirectory() as t:
                (Path(t) / "b.json").write_text(json.dumps({"bekannt": [gut | fehlt]}), encoding="utf-8")
                with self.assertRaises(SystemExit):
                    d.lade_bekannt(Path(t) / "b.json")


class Befund(unittest.TestCase):
    def urteil(self, *ergebnisse, jobs=1):
        with tempfile.TemporaryDirectory() as t:
            for i, e in enumerate(ergebnisse):
                (Path(t) / f"job{i}").mkdir()
                (Path(t) / f"job{i}" / f"dauertest-x64-{i}.json").write_text(json.dumps(e), encoding="utf-8")
            aus = Path(t) / "gesamt.json"
            with mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""}), mock.patch("builtins.print"), \
                    mock.patch.object(d, "lade_bekannt", return_value=d.lade_bekannt(BEKANNT, "2026-12-22")):
                code = d.main(["befund", "--verzeichnis", t, "--aus", str(aus), "--bekannt", str(BEKANNT), "--jobs", str(jobs)])
            return code, json.loads(aus.read_text(encoding="utf-8"))

    def ergebnis(self, rot=(), status=None, a141=None, **anders):
        block = {"erster": 1001, "anzahl": 5, "status": status or ("rot" if rot else "gruen"), "gerechnet": {a: 5 for a in d.ARTEN}, "rot": list(rot)}
        return {"schema": d.SCHEMA, "arch": "x64", "app_commit": "a" * 40, "arten_verlangt": 5, "bloecke": [block], "nachgerechnet": [],
                "a141_verlangt": 2, "a141": a141 or {"seeds": "1000-1001", "exit": 0, "urteile": {"PASS": 4}, "funde": {}, "kontext": {},
                                                     "beispiele": {}}} | anders

    BEKANNTE = d.lies_arten(ROT, 1, 2)["rot"]
    NEU = {"art": "route", "seed": 1003, "regel": "K1", "text": "the trip from 2024-06-04 (5 days) is found with only 3 of them"}

    def test_gruen_und_bekannt(self):
        self.assertEqual(self.urteil(self.ergebnis())[0], 0)
        code, g = self.urteil(self.ergebnis(self.BEKANNTE))
        self.assertEqual((code, g["bekannt"], g["neu"]), (0, {"Z330": 1, "Z348": 1}, []))
        self.assertIn("Z330", g["urteil"])

    def test_unerklaert_rot(self):
        code, g = self.urteil(self.ergebnis([self.NEU], nachgerechnet=[{**self.NEU, "wieder_rot": True, "status": "rot", "klein": None}]))
        self.assertEqual((code, len(g["neu"]), g["je_art"]["route"]["neu"]), (1, 1, 1))
        self.assertTrue(g["neu"][0]["nachgerechnet"]["wieder_rot"])

    def test_a141_fund(self):
        fund = {"seeds": "1000-1001", "exit": 0, "urteile": {"PASS": 3, "FINDING": 1}, "funde": {"REISE_FEHLT": 1}, "kontext": {},
                "beispiele": {"REISE": [["family-1002 auto", "t1", {}]]}}
        self.assertEqual(self.urteil(self.ergebnis(a141=fund))[0], 1)

    def test_nie_gruen_mit_luecken(self):
        faelle = {
            "ein Job fehlt": ([self.ergebnis()], 2),
            "Block ohne Ergebnis": ([self.ergebnis(status="rechnerfehler")], 1),
            "zu wenige Blöcke (Zeitgrenze)": ([self.ergebnis(arten_verlangt=10)], 1),
            "A141 ohne Ergebnis": ([self.ergebnis(a141={"seeds": "1000-1001", "exit": 2, "urteile": {}, "funde": {}, "kontext": {}, "beispiele": {}})], 1),
            "A141 nicht gemessen": ([self.ergebnis(a141={"seeds": "1000-1001", "exit": 0, "urteile": {"PASS": 3, "UNMEASURED": 1}, "funde": {},
                                                         "kontext": {}, "beispiele": {}})], 1),
            "gar nichts": ([], 0),
            "gar nichts, auch nichts verlangt": ([self.ergebnis(arten_verlangt=0, bloecke=[], a141_verlangt=0, a141=None)], 2),
        }
        for name, (ergebnisse, jobs) in faelle.items():
            with self.subTest(name=name):
                code, g = self.urteil(*ergebnisse, jobs=jobs)
                self.assertEqual(code, 1)
                self.assertIn("UNVOLLSTÄNDIG", g["urteil"])

    def test_nur_a141_solange_die_app_die_arten_nicht_hat(self):
        self.assertEqual(self.urteil(self.ergebnis(arten_verlangt=0, bloecke=[]))[0], 0)

    def test_haenger_ist_ein_befund(self):
        code, g = self.urteil(self.ergebnis(status="haenger"))
        self.assertEqual(code, 1)
        self.assertIn("BEFUND", g["urteil"])


class Rechnen(unittest.TestCase):
    """Der ganze Job mit einem nachgebauten Wächter: er schreibt die gespeicherten Ausgaben, statt Swift zu starten."""

    def test_ein_job(self):
        unbekannt = ROT.replace("|weekends|12|F1|", "|weekends|12|F7|")
        with tempfile.TemporaryDirectory() as t:
            app = Path(t) / "app" / ".github" / "scripts"
            app.mkdir(parents=True)
            for name, text in (("rot", unbekannt), ("nach", unbekannt.replace("KIND|clock", "KEIN|clock"))):
                (Path(t) / name).write_text(text, encoding="utf-8")
            kinds = Path(t) / "app" / d.ARTEN_DATEI
            kinds.parent.mkdir(parents=True)
            kinds.write_text("    enum Kind: String, CaseIterable {\n        /// Weekends.\n        case weekends\n        case clock\n\n"
                             "        var testDescription: String { rawValue }\n    }\n    enum Other {\n        case nothing\n    }\n", encoding="utf-8")
            (app / "swift_test_watch.py").write_text(
                "import os, sys\n"
                f"einzeln = ',' not in os.environ['ALBUMIST_KINDS']\n"
                f"text = open({str(Path(t))!r} + ('/nach' if einzeln else '/rot'), encoding='utf-8').read()\n"
                "open(sys.argv[sys.argv.index('--log') + 1], 'w', encoding='utf-8').write(text)\n"
                "sys.exit(1)\n", encoding="utf-8")
            args = ["rechnen", "--app", str(Path(t) / "app"), "--aus", str(Path(t) / "aus"), "--arch", "x64", "--app-commit", "a" * 40,
                    "--research", str(REPO), "--generator", t, "--bekannt", str(BEKANNT), "--arten-erster", "12", "--arten", "1",
                    "--a141-erster", "1000", "--a141", "0", "--block", "1"]
            with mock.patch("builtins.print"), \
                    mock.patch.object(d, "lade_bekannt", return_value=d.lade_bekannt(BEKANNT, "2026-12-22")):
                self.assertEqual(d.main(args), 0)
            e = json.loads((Path(t) / "aus" / "dauertest-x64-12.json").read_text(encoding="utf-8"))
        self.assertEqual([b["status"] for b in e["bloecke"]], ["rot"])
        # Die Arten kommen aus dem App-Stand, der Befund verlangt genau diese.
        self.assertEqual(e["arten"], ["weekends", "clock"])
        self.assertEqual(list(d.zusammen([e], [])["je_art"]), ["weekends", "clock"])
        # Nur der unerklärte Fall wird noch einmal gerechnet, der bekannte Name (Z348) nicht.
        self.assertEqual([(n["art"], n["seed"], n["regel"], n["wieder_rot"]) for n in e["nachgerechnet"]], [("weekends", 12, "F7", True)])


if __name__ == "__main__":
    unittest.main()
