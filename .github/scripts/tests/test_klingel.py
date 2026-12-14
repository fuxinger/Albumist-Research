"""Tests der Klingel (A128-K): echte Commits dieses Repos (grüner und roter Fall) und ein nachgebautes Repo.

Start: python3 -m unittest discover -s .github/scripts/tests
"""
import datetime as dt
import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import klingel  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHATGPT = {"GIT_AUTHOR_NAME": "fuxinger", "GIT_AUTHOR_EMAIL": "111130082+fuxinger@users.noreply.github.com"}
CLAUDE = {"GIT_AUTHOR_NAME": "Claude", "GIT_AUTHOR_EMAIL": "noreply@anthropic.com"}
JETZT = dt.datetime(2026, 12, 15, 10, 0, tzinfo=dt.timezone.utc)

SKRIPT = "print('klingel')\n"
ABLAUF = "name: klingel\n"


def freigabe_text(status="FREIGEGEBEN", skript=SKRIPT, ablauf=ABLAUF, p1="Ruleset 1 geprüft 15.12. 09:00"):
    h = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()  # noqa: E731
    return (f"# Freigabe-Block Klingel-Probe A128-K\n\n```text\nStatus: {status}\nEnde: 2026-12-21T16:23:00+01:00\n"
            f"SHA-256 klingel.py: {h(skript)}\nSHA-256 klingel.yml: {h(ablauf)}\nUmfang: Probe\n"
            f"Wortlaut Claude-Strang: „Ja“\nWortlaut ChatGPT-Chat: „Ja“\nP1: {p1}\nPilot-Ja: „Ja zu A128-K“\n"
            f"Gespeichert von: ChatGPT\n```\n")


def hat_commit(sha):
    return subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=REPO, capture_output=True).returncode == 0


def anfrage(anfrage_id, von, an, stand="OFFEN"):
    return (f"# {anfrage_id}: Test\n\n```text\nID: {anfrage_id}\nRevision: r1; ersetzt: —\nVon → an: {von} → {an}; "
            f"Lead: {von}\nKlasse: A\nStand: {stand}\nZeit und Basis: 15.12.2026 10:00, main\nFreigabe: keine nötig "
            f"(Klasse A)\nFrist: —; Stopp: jederzeit\nLieferung und Beleg: —\nAbnahme: —\n```\n")


class EchteCommits(unittest.TestCase):
    """Gespeicherte echte Commits von Research-main (CLAUDE.md, Immer 9: grüner und roter Fall)."""

    GRUEN = "9898f6b"   # ChatGPT, 14.12. 15:04: neue Zeile in 1b (Fuchs' Start-Text Chat 3)
    ROT = "c709eb8"     # Claude, 14.12. 15:20: 0a, 0b, §2, 3a, aber nichts in 1b und kein STOPP

    @unittest.skipUnless(hat_commit("9898f6b"), "volle Git-Geschichte nötig (fetch-depth: 0)")
    def test_neue_zeile_in_1b_weckt(self):
        funde = klingel.lieferungen(f"{self.GRUEN}^", self.GRUEN, cwd=REPO)
        self.assertEqual([f["art"] for f in funde], ["1b"])
        self.assertGreaterEqual(funde[0]["anzahl"], 1)

    @unittest.skipUnless(hat_commit("c709eb8"), "volle Git-Geschichte nötig (fetch-depth: 0)")
    def test_claudes_eigene_aenderung_weckt_nicht(self):
        self.assertEqual(klingel.lieferungen(f"{self.ROT}^", self.ROT, cwd=REPO), [])


class RepoBasis(unittest.TestCase):
    """Nachgebautes Repo mit Freigabe-Block; nur Hilfen, keine Tests."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.git("init", "-q", "-b", "main")
        self.schreibe("GEMEINSAM.md", "# G\n\n### 1b Im ChatGPT-Chat gesagt\n\n| Datum | Wortlaut |\n|---|---|\n"
                                      "| 14.12. | „alt“ |\n\n## 2 Offene Anfragen\n")
        self.schreibe(klingel.FREIGABE_DATEI, freigabe_text())
        self.schreibe(".github/scripts/klingel.py", SKRIPT)
        self.schreibe(".github/workflows/klingel.yml", ABLAUF)
        self.start = self.commit("Start", CLAUDE)

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args, env=None, datum=None):
        e = dict(os.environ, GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid", **(env or {}))
        if datum:
            e["GIT_COMMITTER_DATE"] = e["GIT_AUTHOR_DATE"] = datum
        return subprocess.run(["git", *args], cwd=self.d, env=e, capture_output=True, text=True, check=True).stdout

    def schreibe(self, pfad, text):
        voll = os.path.join(self.d, pfad)
        os.makedirs(os.path.dirname(voll), exist_ok=True)
        with open(voll, "w", encoding="utf-8") as f:
            f.write(text)

    def commit(self, nachricht, wer, datum="2026-12-15T09:00:00+01:00"):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", nachricht, env=wer, datum=datum)
        return self.git("rev-parse", "HEAD").strip()

    def funde(self, von):
        return klingel.lieferungen(von, "HEAD", cwd=self.d)


class NachgebautesRepo(RepoBasis):
    def test_anfrage_an_claude_von_chatgpt_weckt(self):
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude"))
        self.commit("neu", CHATGPT)
        f = self.funde(self.start)
        self.assertEqual([(x["art"], x["id"], x["pfad"]) for x in f], [("Anfrage", "A200", "anfragen/offen/A200.md")])

    def test_claudes_eigene_anfrage_weckt_nicht(self):
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT"))
        self.commit("neu", CLAUDE)
        self.assertEqual(self.funde(self.start), [])

    def test_chatgpt_setzt_stand_an_claudes_anfrage(self):
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT"))
        punkt = self.commit("neu", CLAUDE)
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT", "WIDERSPRUCH (ChatGPT): Grund"))
        self.commit("stand", CHATGPT)
        self.assertEqual([x["id"] for x in self.funde(punkt)], ["A201"])

    def test_chatgpt_aendert_nur_text_an_claudes_anfrage_weckt_nicht(self):
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT"))
        punkt = self.commit("neu", CLAUDE)
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT") + "\nTippfehler\n")
        self.commit("text", CHATGPT)
        self.assertEqual(self.funde(punkt), [])

    def test_claude_setzt_stand_an_anfrage_an_claude_weckt_nicht(self):
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude"))
        punkt = self.commit("neu", CHATGPT)
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude", "REGISTRIERT (Claude)"))
        self.commit("stand", CLAUDE)
        self.assertEqual(self.funde(punkt), [])

    def test_verschieben_nach_erledigt_wird_erkannt(self):
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "Claude", "ChatGPT"))
        punkt = self.commit("neu", CLAUDE)
        os.remove(os.path.join(self.d, "anfragen/offen/A200.md"))
        self.schreibe("anfragen/erledigt/A200.md", anfrage("A200", "Claude", "ChatGPT", "ERLEDIGT (ChatGPT)"))
        self.commit("erledigt", CHATGPT)
        self.assertEqual([x["pfad"] for x in self.funde(punkt)], ["anfragen/erledigt/A200.md"])

    def test_stopp_weckt_auch_aus_claudes_commit(self):
        with open(os.path.join(self.d, "GEMEINSAM.md"), "a", encoding="utf-8") as f:
            f.write("\nSTOPP: Fuchs bremst alles\n")
        self.commit("stopp", CLAUDE)
        self.assertEqual([x["art"] for x in self.funde(self.start)], ["STOPP"])

    def test_kleingeschriebenes_takt_stopp_weckt_nicht(self):
        with open(os.path.join(self.d, "GEMEINSAM.md"), "a", encoding="utf-8") as f:
            f.write("\nNot-Aus „Takt stopp“\n")
        self.commit("text", CLAUDE)
        self.assertEqual(self.funde(self.start), [])

    def test_neue_zeile_in_1b(self):
        with open(os.path.join(self.d, "GEMEINSAM.md"), encoding="utf-8") as f:
            gemeinsam = f.read()
        self.schreibe("GEMEINSAM.md", gemeinsam.replace("| 14.12. | „alt“ |", "| 14.12. | „alt“ |\n| 15.12. | „neu“ |"))
        self.commit("1b", CHATGPT)
        f = self.funde(self.start)
        self.assertEqual([(x["art"], x["anzahl"]) for x in f], [("1b", 1)])

    def test_unbekannte_id_wird_nicht_weitergegeben(self):
        self.schreibe("anfragen/offen/A202.md", anfrage("A202", "ChatGPT", "Claude").replace(
            "ID: A202", "ID: rm -rf /"))
        self.commit("neu", CHATGPT)
        self.assertEqual([x["id"] for x in self.funde(self.start)], ["?"])


class Entscheidungen(unittest.TestCase):
    def k(self, body, zeit="2026-12-15T08:00:00Z", login=klingel.BOT):
        return {"body": body, "created_at": zeit, "user": {"login": login}}

    def test_merkpunkt(self):
        a, b = "a" * 40, "b" * 40
        self.assertIsNone(klingel.merkpunkt([], ""))
        self.assertEqual(klingel.merkpunkt([], f"Text\nklingel-start: {a}\n"), a)
        self.assertEqual(klingel.merkpunkt([self.k(f"x\nklingel-stand: {a}"), self.k(f"y\nklingel-stand: {b}")], ""), b)
        self.assertEqual(klingel.merkpunkt([self.k(f"klingel-stand: {b}", login="jemand")], f"klingel-start: {a}"), a)
        with self.assertRaises(klingel.Stoerung):
            klingel.merkpunkt([self.k("klingel-stand: kaputt")], f"klingel-start: {a}")
        with self.assertRaises(klingel.Stoerung):
            klingel.merkpunkt([self.k("Klingel-Störung: x\nklingel-stoerung: 2026-12-15")], "")

    def test_budget_zaehlt_nach_deutscher_zeit(self):
        kommentare = [self.k("klingel-stand: " + "a" * 40, "2026-12-14T22:59:00Z"),   # 14.12. 23:59 in Berlin
                      self.k("klingel-stand: " + "b" * 40, "2026-12-14T23:01:00Z"),   # 15.12. 00:01 in Berlin
                      self.k("Klingel-Störung\nklingel-stoerung: 2026-12-15", "2026-12-15T07:00:00Z")]
        self.assertEqual(klingel.weckrufe_heute(kommentare, JETZT), 1)


class FakeGitHub:
    def __init__(self, pr_text="", kommentare=None, fehler=None, speichert_trotz_fehler=False, cwd=None):
        self.pr_text, self.liste = pr_text, list(kommentare or [])
        self.fehler, self.speichert = fehler, speichert_trotz_fehler
        self.gesendet = []
        self.cwd, self.bewegt = cwd, False

    def main_kopf(self):
        if self.bewegt:
            return "e" * 40
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.cwd, capture_output=True, text=True).stdout.strip()

    def pr(self, nummer):
        return {"body": self.pr_text}

    def kommentare(self, nummer):
        return list(self.liste)

    def kommentieren(self, nummer, text):
        k = {"body": text, "created_at": "2026-12-15T09:59:00Z", "user": {"login": klingel.BOT}}
        if self.fehler and not self.speichert:
            raise self.fehler
        self.liste.append(k)
        self.gesendet.append(text)
        if self.fehler:
            raise self.fehler
        return k


class Lauf(RepoBasis):
    def fake(self, *args, **kwargs):
        return FakeGitHub(*args, cwd=self.d, **kwargs)

    def liefere(self):
        self.schreibe("anfragen/offen/A300.md", anfrage("A300", "ChatGPT", "Claude"))
        return self.commit("neu", CHATGPT)

    def test_ohne_freigabe_nichts(self):
        self.schreibe(klingel.FREIGABE_DATEI, freigabe_text("ENTWURF"))
        self.commit("entwurf", CHATGPT)
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("nicht freigegeben", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_freigabe_ohne_p1_nachweis_nichts(self):
        self.liefere()
        self.schreibe(klingel.FREIGABE_DATEI, freigabe_text(p1="(Nachweis eintragen)"))
        self.commit("ohne P1", CHATGPT)
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("unvollständig", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_geaenderte_klingel_ohne_neue_freigabe_nichts(self):
        self.liefere()
        self.schreibe(".github/scripts/klingel.py", SKRIPT + "# geändert\n")
        self.commit("still geändert", CHATGPT)
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("Freigabe gilt nicht für diese Fassung", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_nach_pilotende_nichts(self):
        gh = self.fake(f"klingel-start: {self.start}")
        spaeter = dt.datetime(2026, 12, 21, 15, 30, tzinfo=dt.timezone.utc)
        self.assertIn("Pilot beendet", klingel.lauf(gh, 1, cwd=self.d, jetzt=spaeter))

    def test_stoppdatei_bremst(self):
        self.liefere()
        self.schreibe(klingel.STOPP_DATEI, "bremsen\n")
        self.commit("bremse", CHATGPT)
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn(klingel.STOPP_DATEI, klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_noch_nicht_gestartet(self):
        self.liefere()
        self.assertIn("noch kein Startpunkt", klingel.lauf(self.fake(), 1, cwd=self.d, jetzt=JETZT))

    def test_weckruf_einmal_und_danach_ruhe(self):
        kopf = self.liefere()
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("gesendet", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(len(gh.gesendet), 1)
        self.assertIn("A300", gh.gesendet[0])
        self.assertTrue(gh.gesendet[0].endswith(f"klingel-stand: {kopf}"))
        self.assertIn("nichts für Claude", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(len(gh.gesendet), 1)

    def test_trocken_sendet_nicht(self):
        self.liefere()
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("TROCKEN", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT, trocken=True))
        self.assertEqual(gh.gesendet, [])

    def test_budget_erschoepft(self):
        self.liefere()
        voll = [{"body": f"klingel-stand: {self.start}", "created_at": "2026-12-15T07:00:00Z",
                 "user": {"login": klingel.BOT}}] * klingel.BUDGET_JE_TAG
        gh = self.fake(kommentare=voll)
        self.assertIn("Budget", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_schluessel_verhindert_doppelten_weckruf(self):
        kopf = self.liefere()
        alt = [{"body": f"klingel-stand: {kopf}", "created_at": "2026-12-15T07:00:00Z", "user": {"login": klingel.BOT}},
               {"body": f"klingel-stand: {self.start}", "created_at": "2026-12-15T07:01:00Z",
                "user": {"login": klingel.BOT}}]
        gh = self.fake(kommentare=alt)
        self.assertIn("gibt es schon", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_unklarer_versand_wird_zurueckgelesen_nicht_wiederholt(self):
        self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", fehler=urllib.error.URLError("Zeitüberschreitung"),
                        speichert_trotz_fehler=True)
        self.assertIn("zurückgelesen: da", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(len(gh.gesendet), 1)
        gh2 = self.fake(f"klingel-start: {self.start}", fehler=urllib.error.URLError("weg"))
        with self.assertRaises(RuntimeError):
            klingel.lauf(gh2, 1, cwd=self.d, jetzt=JETZT)
        self.assertEqual(gh2.gesendet, [])

    def test_stoerung_bei_unterbrochener_geschichte_einmal_am_tag(self):
        self.liefere()
        fremd = "f" * 40
        gh = self.fake(kommentare=[{"body": f"klingel-stand: {fremd}", "created_at": "2026-12-15T07:00:00Z",
                                     "user": {"login": klingel.BOT}}])
        self.assertTrue(klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT).startswith("STÖRUNG gemeldet"))
        self.assertNotIn("klingel-stand", gh.gesendet[0])
        self.assertTrue(klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT).startswith("STÖRUNG (heute schon gemeldet)"))
        self.assertEqual(len(gh.gesendet), 1)

    def test_stoerung_bei_rueckstand_ueber_24_stunden(self):
        self.schreibe("anfragen/offen/A301.md", anfrage("A301", "ChatGPT", "Claude"))
        self.commit("alt", CHATGPT, datum="2026-12-13T09:00:00+01:00")
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("Rückstand", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))

    def test_neustart_von_hand(self):
        gh = self.fake()
        self.assertIn("Neustart gesetzt", klingel.neustart_setzen(gh, 1, self.start, cwd=self.d, jetzt=JETZT))
        self.assertTrue(gh.gesendet[0].endswith(f"klingel-stand: {self.start}"))
        self.assertTrue(klingel.neustart_setzen(gh, 1, "f" * 40, cwd=self.d, jetzt=JETZT).startswith("STÖRUNG"))


    def test_pilot_ende_aus_dem_ablauf_bremst(self):
        self.liefere()
        gh = self.fake(f"klingel-start: {self.start}")
        ende = dt.datetime(2026, 12, 15, 9, 0, tzinfo=dt.timezone.utc)
        self.assertIn("PILOT_ENDE", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT, pilot_ende=ende))
        self.assertEqual(gh.gesendet, [])

    def test_main_bewegt_sich_kein_weckruf(self):
        self.liefere()
        gh = self.fake(f"klingel-start: {self.start}")
        gh.bewegt = True
        self.assertIn("main hat sich bewegt", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_neustart_nur_mit_freigabe(self):
        self.schreibe(klingel.FREIGABE_DATEI, freigabe_text("ENTWURF"))
        self.commit("entwurf", CHATGPT)
        gh = self.fake()
        self.assertIn("nicht freigegeben", klingel.neustart_setzen(gh, 1, self.start, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_ohne_festes_pilot_ende_rot_und_still(self):
        umgebung = {"GITHUB_REPOSITORY": "x/y", "KLINGEL_PR": "5", "KLINGEL_TROCKEN": "1"}
        for ende in (None, "morgen", "2026-12-21T16:23:00"):
            werte = dict(umgebung) if ende is None else dict(umgebung, PILOT_ENDE=ende)
            with mock.patch.dict(os.environ, werte, clear=True), mock.patch("builtins.print"):
                self.assertEqual(klingel.main(), 1)


if __name__ == "__main__":
    unittest.main()
