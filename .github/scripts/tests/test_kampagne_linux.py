"""Tests der Kampagne Linux (A137): echte Swift-6.4.3-Ausgaben (grün und rot) und ein nachgebauter Wächter.

Start: python3 -m unittest discover -s .github/scripts/tests
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import kampagne_linux as k  # noqa: E402

DATEN = Path(__file__).parent / "daten"
GRUEN = (DATEN / "kampagne-gruen-swift643.log").read_text(encoding="utf-8")
ROT = (DATEN / "kampagne-rot-swift643.log").read_text(encoding="utf-8")


def block(erster, anzahl, status, rote=(), sekunden=10.0):
    return {"erster": erster, "anzahl": anzahl, "sekunden": sekunden, "max_rss_mb_bisher": 100, "status": status,
            "exit": 0, "faelle": anzahl, "rote_seeds": list(rote), "haenger": [], "zeilen": []}


def ergebnis(verzeichnis, arch, art, bloecke, name):
    e = {"schema": k.SCHEMA, "art": art, "arch": arch, "bloecke": bloecke}
    p = Path(verzeichnis) / name / f"ergebnis-{arch}-{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(e), encoding="utf-8")


class Plan(unittest.TestCase):
    def test_disjunkt_und_ab_100001(self):
        m = k.plan(100_001, 5000, 2, "beide")
        self.assertEqual([(e["arch"], e["erster"]) for e in m],
                         [("x64", 100_001), ("x64", 105_001), ("arm", 110_001), ("arm", 115_001)])
        self.assertEqual({e["runner"] for e in m}, {"ubuntu-24.04", "ubuntu-24.04-arm"})
        seeds = [s for e in m for s in range(e["erster"], e["erster"] + e["anzahl"])]
        self.assertEqual(len(seeds), len(set(seeds)))

    def test_oracle_bereich_und_grenzen_abgelehnt(self):
        for args in ((2001, 1000, 1, "x64"), (100_001, 0, 1, "x64"), (100_001, 10_001, 1, "x64"),
                     (100_001, 1000, 5, "x64"), (100_001, 1000, 1, "mips")):
            with self.subTest(args=args), self.assertRaises(SystemExit):
                k.plan(*args)

    def test_bloecke(self):
        self.assertEqual(k.bloecke(100_001, 2500, 1000, []), [(100_001, 1000), (101_001, 1000), (102_001, 500)])
        self.assertEqual(k.bloecke(0, 0, 1000, [582, 100_005]), [(582, 1), (100_005, 1)])


class LiesBlock(unittest.TestCase):
    def test_echt_gruen(self):
        r = k.lies_block(GRUEN, 0)
        self.assertEqual((r["status"], r["faelle"], r["rote_seeds"]), ("gruen", 25, []))

    def test_echt_rot(self):
        r = k.lies_block(ROT, 1)
        self.assertEqual((r["status"], r["faelle"], r["rote_seeds"]), ("rot", 15, [582, 100_005]))
        self.assertTrue(any("Expectation failed" in z for z in r["zeilen"]))

    def test_nie_gruen_ohne_abschlusszeile(self):
        abgeschnitten = "\n".join(z for z in GRUEN.splitlines() if "Test run with" not in z)
        self.assertEqual(k.lies_block(abgeschnitten, 0)["status"], "rechnerfehler")
        self.assertEqual(k.lies_block(GRUEN, 1)["status"], "rechnerfehler")
        self.assertEqual(k.lies_block("", 0)["status"], "rechnerfehler")

    def test_haenger_und_absturz(self):
        haenger = GRUEN + "\nTEST_HANG everyRuleHoldsForARandomLibrary(seed:) running for 1500 s\n"
        self.assertEqual(k.lies_block(haenger, 124)["status"], "haenger")
        self.assertEqual(k.lies_block(GRUEN.split("✔")[0] + "\nFatal error: Index out of range\n", 132)["status"],
                         "absturz")


class Rechnen(unittest.TestCase):
    def test_nachgebauter_waechter(self):
        """rechnen ruft den Wächter der App je Block mit Seed-Bereich und Breite auf und liest sein Log."""
        with tempfile.TemporaryDirectory() as tmp:
            app, aus = Path(tmp) / "app", Path(tmp) / "aus"
            (app / ".github" / "scripts").mkdir(parents=True)
            subprocess.run(["git", "init", "-q", str(app)], check=True)
            (app / ".github" / "scripts" / "swift_test_watch.py").write_text(textwrap.dedent(f"""
                import os, sys
                log = sys.argv[sys.argv.index("--log") + 1]
                erster = int(os.environ["ALBUMIST_STRESS_FIRST_SEED"])
                assert os.environ["SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH"] == "4"
                rot = erster == 100006
                quelle = {str(DATEN / "kampagne-rot-swift643.log")!r} if rot else {str(DATEN / "kampagne-gruen-swift643.log")!r}
                open(log, "w").write(open(quelle).read())
                sys.exit(1 if rot else 0)
            """), encoding="utf-8")
            argv = ["rechnen", "--app", str(app), "--aus", str(aus), "--arch", "x64", "--app-commit", "c" * 40,
                    "--patch-sha256", "d" * 64, "--erster", "100001", "--anzahl", "12", "--block", "5"]
            with mock.patch("sys.stdout"):
                self.assertEqual(k.main(argv), 0)
            e = json.loads((aus / "ergebnis-x64-100001.json").read_text(encoding="utf-8"))
            self.assertEqual([(b["erster"], b["anzahl"], b["status"]) for b in e["bloecke"]],
                             [(100_001, 5, "gruen"), (100_006, 5, "rot"), (100_011, 2, "gruen")])
            self.assertEqual(e["schema"], k.SCHEMA)
            self.assertEqual(set(e["generator"]), set(k.GENERATOR))

    def test_unter_100001_abgelehnt(self):
        with self.assertRaises(SystemExit):
            k.main(["rechnen", "--app", ".", "--aus", ".", "--arch", "x64", "--app-commit", "c", "--patch-sha256",
                    "d", "--erster", "2001", "--anzahl", "10"])


class Einstufen(unittest.TestCase):
    def befund(self, verzeichnis):
        aus = Path(verzeichnis) / "gesamt.json"
        with mock.patch("sys.stdout"), mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""}):
            code = k.main(["befund", "--verzeichnis", str(verzeichnis), "--aus", str(aus)])
        return code, json.loads(aus.read_text(encoding="utf-8"))

    def test_gruen(self):
        with tempfile.TemporaryDirectory() as tmp:
            ergebnis(tmp, "x64", "bereich", [block(100_001, 1000, "gruen")], "a")
            ergebnis(tmp, "arm", "bereich", [block(101_001, 1000, "gruen")], "b")
            code, g = self.befund(tmp)
            self.assertEqual((code, g["funde"], g["app_befund"], g["rechnerfehler"]), (0, [], False, False))
            self.assertEqual(g["je_arch"]["x64"]["neue_seeds_gruen_geprueft"], 1000)

    def test_bestaetigt_nur_arch_unbestaetigt(self):
        with tempfile.TemporaryDirectory() as tmp:
            ergebnis(tmp, "x64", "bereich", [block(100_001, 1000, "rot", [100_005, 100_007, 100_009])], "a")
            ergebnis(tmp, "arm", "gegenprobe", [block(100_005, 1, "rot", [100_005]), block(100_007, 1, "gruen"),
                                                block(100_009, 1, "rechnerfehler")], "g")
            code, g = self.befund(tmp)
            stufen = {f["seed"]: f["stufe"] for f in g["funde"]}
            self.assertEqual(stufen, {100_005: "bestätigt", 100_007: "nur x64", 100_009: "unbestätigt"})
            self.assertEqual(code, 1)
            self.assertEqual(g["je_arch"]["x64"]["neue_seeds_gruen_geprueft"], 997)

    def test_regression_zaehlt_einmal_und_macht_seeds_nicht_ungeprueft(self):
        with tempfile.TemporaryDirectory() as tmp:
            ergebnis(tmp, "x64", "bereich", [block(100_001, 1000, "rot", [582]), block(101_001, 1000, "rot", [582])],
                     "a")
            code, g = self.befund(tmp)
            a = g["je_arch"]["x64"]
            self.assertEqual((a["rot"], a["regression_rot"], a["neue_seeds_gruen_geprueft"]), ([], [582], 2000))
            self.assertEqual([f["seed"] for f in g["funde"]], [582])

    def test_rechnerfehler_ist_kein_app_urteil(self):
        with tempfile.TemporaryDirectory() as tmp:
            ergebnis(tmp, "x64", "bereich", [block(100_001, 1000, "rechnerfehler")], "a")
            code, g = self.befund(tmp)
            self.assertEqual((code, g["app_befund"], g["rechnerfehler"]), (1, False, True))
            self.assertEqual(g["je_arch"]["x64"]["neue_seeds_gruen_geprueft"], 0)

    def test_kein_ergebnis_ist_rechnerfehler(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, g = self.befund(tmp)
            self.assertEqual((code, g["rechnerfehler"]), (1, True))

    def test_gegenprobe_geplant_auf_der_anderen_architektur(self):
        with tempfile.TemporaryDirectory() as tmp:
            ergebnis(tmp, "arm", "bereich", [block(110_001, 1000, "rot", [110_500])], "b")
            out = Path(tmp) / "out.txt"
            with mock.patch("sys.stdout"), mock.patch.dict(os.environ, {"GITHUB_OUTPUT": str(out)}):
                k.main(["auswerten", "--verzeichnis", tmp])
            zeilen = dict(z.split("=", 1) for z in out.read_text(encoding="utf-8").splitlines())
            self.assertEqual(zeilen["hat_gegenprobe"], "ja")
            self.assertEqual(json.loads(zeilen["gegenprobe"]),
                             [{"arch": "x64", "runner": "ubuntu-24.04", "erster": 0, "anzahl": 0, "liste": "110500"}])


class Ablauf(unittest.TestCase):
    def test_grenzen_im_ablauf(self):
        repo = Path(__file__).resolve().parents[3]
        text = (repo / ".github" / "workflows" / "kampagne-linux.yml").read_text(encoding="utf-8")
        self.assertIn("max-parallel: 4", text)
        self.assertIn("group: kampagne-linux", text)
        self.assertIn("contents: read", text)
        self.assertNotIn("macos", text)
        self.assertNotIn("schedule", text)
        aktion = (repo / ".github" / "actions" / "kampagne-lauf" / "action.yml").read_text(encoding="utf-8")
        patch = (repo / "kampagnen" / "linux" / "k2-erster-seed.patch").read_bytes()
        import hashlib
        sha = hashlib.sha256(patch).hexdigest()
        self.assertEqual(aktion.count(sha), 2)
        self.assertIn("persist-credentials: false", aktion)


if __name__ == "__main__":
    unittest.main()
