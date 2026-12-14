"""Tests der Klingel (A128-K): echte Commits dieses Repos (grüner und roter Fall) und ein nachgebautes Repo.

Start: python3 -m unittest discover -s .github/scripts/tests
"""
import datetime as dt
import hashlib
import os
import re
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


def freigabe_text(status="FREIGEGEBEN", skript=SKRIPT, ablauf=ABLAUF, p1="Ruleset 1 geprüft 15.12. 09:00",
                  pilot_chatgpt="„Ja zu A128-K Pilot“, 15.12. 09:30"):
    h = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()  # noqa: E731
    return (f"# Freigabe-Block Klingel-Probe A128-K\n\n```text\nStatus: {status}\nEnde: 2026-12-21T16:23:00+01:00\n"
            f"SHA-256 klingel.py: {h(skript)}\nSHA-256 klingel.yml: {h(ablauf)}\nUmfang: Probe\n"
            f"Wortlaut Claude-Strang: „Ja“\nWortlaut ChatGPT-Chat: „Ja“\nP1: {p1}\n"
            f"Pilot-Ja Claude-Strang: „Klingel ist freigegeben“\nPilot-Ja ChatGPT-Chat: {pilot_chatgpt}\n"
            f"Nach dem Pilot: Ablauf entfernen\nGespeichert von: ChatGPT\n```\n")


def hat_commit(sha):
    return subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=REPO, capture_output=True).returncode == 0


def anfrage(anfrage_id, von, an, stand="OFFEN", inhalt="Bitte prüfen."):
    return (f"# {anfrage_id}: Test\n\n```text\nID: {anfrage_id}\nRevision: r1; ersetzt: —\nVon → an: {von} → {an}; "
            f"Lead: {von}\nKlasse: A\nStand: {stand}\nZeit und Basis: 15.12.2026 10:00, main\nFreigabe: keine nötig "
            f"(Klasse A)\nFrist: —; Stopp: jederzeit\nLieferung und Beleg: —\nAbnahme: —\n```\n\n## Inhalt\n\n{inhalt}\n")


class Uhr:
    """Stellbare Uhr für Tests: senden() muss sie direkt vor dem Senden neu lesen."""

    def __init__(self, jetzt):
        self.jetzt = jetzt

    def __call__(self):
        return self.jetzt


class EchteCommits(unittest.TestCase):
    """Gespeicherte echte Commits von Research-main (CLAUDE.md, Immer 9: grüner und roter Fall)."""

    GRUEN = "9898f6b"   # ChatGPT, 14.12. 15:04: neue Zeile in 1b (Fuchs' Start-Text Chat 3)
    ROT = "c709eb8"     # Claude, 14.12. 15:20: nur 0a, 0b, §2, 3a; nichts in 1b, kein STOPP, keine Anfrage-Datei

    @unittest.skipUnless(hat_commit("9898f6b"), "volle Git-Geschichte nötig (fetch-depth: 0)")
    def test_neue_zeile_in_1b_weckt(self):
        funde = klingel.lieferungen(f"{self.GRUEN}^", self.GRUEN, cwd=REPO)
        self.assertEqual([f["art"] for f in funde], ["1b"])
        self.assertGreaterEqual(funde[0]["anzahl"], 1)

    @unittest.skipUnless(hat_commit("c709eb8"), "volle Git-Geschichte nötig (fetch-depth: 0)")
    def test_aenderung_ausserhalb_der_beobachteten_teile_weckt_nicht(self):
        self.assertEqual(klingel.lieferungen(f"{self.ROT}^", self.ROT, cwd=REPO), [])


class EchteDateien(unittest.TestCase):
    """Ablauf, Freigabe-Block und Skript dieses Zweigs passen zueinander (K1: Zeitplan nur im Pilot-Fenster)."""

    def lies(self, pfad):
        with open(os.path.join(REPO, pfad), encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def cron_passt(ausdruck, t):
        minute, stunde, tag, monat, wochentag = ausdruck.split()
        if wochentag != "*":
            raise AssertionError(f"Wochentag im cron nicht vorgesehen: {ausdruck}")

        def feld(spec, wert):
            for teil in spec.split(","):
                if teil == "*":
                    return True
                if "-" in teil:
                    a, b = (int(x) for x in teil.split("-"))
                    if a <= wert <= b:
                        return True
                elif int(teil) == wert:
                    return True
            return False
        return feld(minute, t.minute) and feld(stunde, t.hour) and feld(tag, t.day) and feld(monat, t.month)

    def test_zeitplan_nur_im_pilot_fenster(self):
        ablauf = self.lies(".github/workflows/klingel.yml")
        crons = re.findall(r"^\s*- cron: '([^']+)'", ablauf, flags=re.M)
        self.assertEqual(len(crons), 3)
        ende = dt.datetime.fromisoformat(re.search(r"PILOT_ENDE: '([^']+)'", ablauf).group(1))
        beginn = dt.datetime(2026, 12, 14, tzinfo=dt.timezone.utc)
        t, laeufe = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc), []
        while t < dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc):    # cron läuft in UTC
            treffer = sum(1 for c in crons if self.cron_passt(c, t))
            self.assertLessEqual(treffer, 1, f"zwei cron-Zeilen treffen {t}")
            if treffer:
                laeufe.append(t)
            t += dt.timedelta(minutes=1)
        self.assertTrue(laeufe)
        self.assertTrue(all(beginn <= x < ende for x in laeufe), "geplanter Lauf außerhalb des Pilot-Fensters")
        self.assertGreaterEqual(laeufe[-1], ende - dt.timedelta(minutes=15))
        self.assertEqual({x.day for x in laeufe}, set(range(14, 22)))

    def test_nur_zeitplan_und_start_von_hand(self):
        ablauf = self.lies(".github/workflows/klingel.yml")
        kopf = ablauf.split("\npermissions:")[0]
        self.assertNotIn("push:", kopf)
        self.assertNotIn("pull_request", kopf)
        self.assertIn("default: true", kopf)        # Start von Hand ist trocken, wenn niemand es ändert

    def test_block_ende_gleich_pilot_ende_und_hashes_passen(self):
        ablauf = self.lies(".github/workflows/klingel.yml")
        felder = klingel.kopf_felder(self.lies(klingel.FREIGABE_DATEI))
        self.assertEqual(felder["Ende"], re.search(r"PILOT_ENDE: '([^']+)'", ablauf).group(1))
        for feld, pfad in klingel.GEPRUEFTE_DATEIEN.items():
            self.assertEqual(felder[feld], hashlib.sha256(self.lies(pfad).encode("utf-8")).hexdigest(), feld)
        for feld in klingel.PFLICHT_FELDER:
            self.assertIn(feld, felder)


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

    def test_gleicher_autor_mit_relevanter_aenderung_weckt(self):
        # K3: Herkunft nach Inhalt. Ein Commit mit Claudes Mail (geteiltes Konto, fremder Autor) wird nicht übersprungen.
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude"))
        self.commit("neu, aber mit Claudes Mail", CLAUDE)
        self.assertEqual([x["id"] for x in self.funde(self.start)], ["A200"])

    def test_neue_anfrage_von_claude_weckt_auch(self):
        # Fehlalarm in Kauf genommen: lieber einmal zu oft wecken als eine Lieferung verschlucken.
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT"))
        self.commit("neu", CLAUDE)
        self.assertEqual([x["id"] for x in self.funde(self.start)], ["A201"])

    def test_chatgpt_setzt_stand_an_claudes_anfrage(self):
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT"))
        punkt = self.commit("neu", CLAUDE)
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT", "WIDERSPRUCH (ChatGPT): Grund"))
        self.commit("stand", CHATGPT)
        self.assertEqual([x["id"] for x in self.funde(punkt)], ["A201"])

    def test_textaenderung_an_claudes_anfrage_weckt(self):
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT"))
        punkt = self.commit("neu", CLAUDE)
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT", inhalt="Bitte prüfen, korrigiert."))
        self.commit("text", CHATGPT)
        self.assertEqual([x["id"] for x in self.funde(punkt)], ["A201"])

    def test_merge_mit_korrektur_einer_fremden_anfrage_weckt(self):
        # K3: Merge-Commit, Seitenzweig und Merge mit Claudes Mail; der alte Autorenfilter hätte beides verschluckt.
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT"))
        punkt = self.commit("neu", CLAUDE)
        self.git("checkout", "-q", "-b", "seite")
        self.schreibe("anfragen/offen/A201.md", anfrage("A201", "Claude", "ChatGPT", inhalt="Korrigierte Frage."))
        self.commit("korrektur", CLAUDE)
        self.git("checkout", "-q", "main")
        self.schreibe("GEMEINSAM.md", "# G\n\n### 1b Im ChatGPT-Chat gesagt\n\n| Datum | Wortlaut |\n|---|---|\n"
                                      "| 14.12. | „alt“ |\n\n## 2 Offene Anfragen\n\nNotiz\n")
        self.commit("anderes auf main", CHATGPT)
        self.git("merge", "-q", "--no-ff", "-m", "merge seite", "seite", env=CLAUDE)
        f = self.funde(punkt)
        self.assertEqual([(x["art"], x["id"]) for x in f], [("Anfrage", "A201")])

    def test_claude_setzt_stand_an_anfrage_an_claude_weckt_nicht(self):
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude"))
        punkt = self.commit("neu", CHATGPT)
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude", "REGISTRIERT (Claude)"))
        self.commit("stand", CLAUDE)
        self.assertEqual(self.funde(punkt), [])

    def test_reine_stand_aenderung_an_claude_weckt_nicht_egal_welcher_autor(self):
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude"))
        punkt = self.commit("neu", CHATGPT)
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude", "ÜBERNOMMEN (Claude)"))
        self.commit("stand", CHATGPT)
        self.assertEqual(self.funde(punkt), [])

    def test_abschluss_durch_claude_als_empfaenger_weckt_nicht(self):
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude"))
        punkt = self.commit("neu", CHATGPT)
        os.remove(os.path.join(self.d, "anfragen/offen/A200.md"))
        self.schreibe("anfragen/erledigt/A200.md", anfrage("A200", "ChatGPT", "Claude", "ERLEDIGT (Claude): fertig"))
        self.commit("erledigt", CLAUDE)
        self.assertEqual(self.funde(punkt), [])

    def test_verschieben_nach_erledigt_wird_erkannt(self):
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "Claude", "ChatGPT"))
        punkt = self.commit("neu", CLAUDE)
        os.remove(os.path.join(self.d, "anfragen/offen/A200.md"))
        self.schreibe("anfragen/erledigt/A200.md", anfrage("A200", "Claude", "ChatGPT", "ERLEDIGT (ChatGPT)"))
        self.commit("erledigt", CHATGPT)
        self.assertEqual([x["pfad"] for x in self.funde(punkt)], ["anfragen/erledigt/A200.md"])

    def test_geloeschte_anfrage_weckt(self):
        self.schreibe("anfragen/offen/A200.md", anfrage("A200", "ChatGPT", "Claude"))
        punkt = self.commit("neu", CHATGPT)
        os.remove(os.path.join(self.d, "anfragen/offen/A200.md"))
        self.commit("weg", CHATGPT)
        self.assertEqual([x["pfad"] for x in self.funde(punkt)], ["anfragen/offen/A200.md"])

    def test_dateiname_mit_umlaut(self):
        self.schreibe("anfragen/offen/A125-KONTINUITÄT-r3.md", anfrage("A125-KONTINUITÄT/r3", "ChatGPT", "Claude"))
        self.commit("neu", CHATGPT)
        self.assertEqual([x["id"] for x in self.funde(self.start)], ["A125-KONTINUITÄT/r3"])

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
        self.commit("1b", CLAUDE)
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

    def test_still_bis_zum_neustart(self):
        a, b = "a" * 40, "b" * 40
        self.assertIsNone(klingel.still([self.k(f"klingel-stand: {a}")]))
        self.assertEqual(klingel.still([self.k(f"klingel-stand: {a}"), self.k(f"x\nklingel-unklar: {a}")]), a)
        self.assertIsNone(klingel.still([self.k(f"klingel-unklar: {a}"), self.k(f"Neustart\nklingel-stand: {b}")]))
        self.assertIsNone(klingel.still([self.k(f"klingel-unklar: {a}", login="jemand")]))

    def test_budget_zaehlt_nach_deutscher_zeit(self):
        kommentare = [self.k("klingel-stand: " + "a" * 40, "2026-12-14T22:59:00Z"),   # 14.12. 23:59 in Berlin
                      self.k("klingel-stand: " + "b" * 40, "2026-12-14T23:01:00Z"),   # 15.12. 00:01 in Berlin
                      self.k("Klingel-Störung\nklingel-stoerung: 2026-12-15", "2026-12-15T07:00:00Z")]
        self.assertEqual(klingel.weckrufe_heute(kommentare, JETZT), 1)
        self.assertEqual(klingel.kommentare_heute(kommentare, JETZT), 2)


class Paginierung(unittest.TestCase):
    def test_kommentare_liest_alle_seiten(self):
        gh = klingel.GitHub("x/y", "t")
        seiten = {1: [{"id": i} for i in range(100)], 2: [{"id": 100 + i} for i in range(3)]}
        aufrufe = []

        def anfrage(methode, pfad, daten=None):
            aufrufe.append(pfad)
            return seiten.get(int(pfad.rsplit("page=", 1)[1]), [])
        with mock.patch.object(gh, "_anfrage", side_effect=anfrage):
            self.assertEqual(len(gh.kommentare(5)), 103)
        self.assertEqual(len(aufrufe), 2)


class FakeGitHub:
    """Nachgebauter Klingel-PR. fehler: jeder POST scheitert; fehler_folge: je POST ein Fehler oder None;
    beim_lesen(n): läuft beim n-ten Lesen der Kommentare (Zeit, main, STOPP ändern sich „während der Paginierung“);
    falsch_zurueck: IDs, deren Rücklesen einen anderen Text liefert."""

    def __init__(self, pr_text="", kommentare=None, fehler=None, speichert_trotz_fehler=False, cwd=None,
                 fehler_folge=None, beim_lesen=None, falsch_zurueck=()):
        self.pr_text, self.liste = pr_text, list(kommentare or [])
        self.fehler, self.speichert = fehler, speichert_trotz_fehler
        self.fehler_folge = list(fehler_folge) if fehler_folge is not None else None
        self.beim_lesen, self.falsch_zurueck = beim_lesen, set(falsch_zurueck)
        self.gesendet, self.lesungen, self.naechste_id = [], 0, 1
        self.cwd, self.bewegt = cwd, False

    def main_kopf(self):
        if self.bewegt:
            return "e" * 40
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.cwd, capture_output=True, text=True).stdout.strip()

    def pr(self, nummer):
        return {"body": self.pr_text}

    def kommentare(self, nummer):
        self.lesungen += 1
        if self.beim_lesen:
            self.beim_lesen(self.lesungen)
        return list(self.liste)

    def kommentar(self, kommentar_id):
        for k in self.liste:
            if k.get("id") == kommentar_id:
                return dict(k, body=k["body"] + "\n(verändert)") if kommentar_id in self.falsch_zurueck else k
        raise urllib.error.HTTPError("https://example.invalid", 404, "nicht da", None, None)

    def kommentieren(self, nummer, text):
        fehler = self.fehler
        if self.fehler_folge is not None:
            fehler = self.fehler_folge.pop(0) if self.fehler_folge else None
        k = {"id": self.naechste_id, "body": text, "created_at": "2026-12-15T09:59:00Z",
             "user": {"login": klingel.BOT}}
        self.naechste_id += 1
        if fehler and not self.speichert:
            raise fehler
        self.liste.append(k)
        self.gesendet.append(text)
        if fehler:
            raise fehler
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

    def test_freigabe_ohne_pilot_ja_im_chatgpt_chat_nichts(self):
        self.liefere()
        self.schreibe(klingel.FREIGABE_DATEI, freigabe_text(pilot_chatgpt="(fehlt)"))
        self.commit("ohne Pilot-Ja ChatGPT", CHATGPT)
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("„Pilot-Ja ChatGPT-Chat“ fehlt", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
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
        with self.assertRaises(RuntimeError):         # Weckruf und Vermerk unklar: rot, nichts als Erfolg gemeldet
            klingel.lauf(gh2, 1, cwd=self.d, jetzt=JETZT)
        self.assertEqual(gh2.gesendet, [])

    def test_stoerung_bei_unterbrochener_geschichte_einmal_am_tag(self):
        self.liefere()
        fremd = "f" * 40
        gh = self.fake(kommentare=[{"body": f"klingel-stand: {fremd}", "created_at": "2026-12-15T07:00:00Z",
                                    "user": {"login": klingel.BOT}}])
        self.assertTrue(klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT).startswith("STÖRUNG gemeldet"))
        self.assertNotIn("klingel-stand", gh.gesendet[0])
        # schon gemeldet: grün und still, damit GitHub nicht alle 15 Minuten eine Fehler-Mail schickt
        self.assertTrue(klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT).startswith("Ende: Störung heute schon gemeldet"))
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
        self.assertIn("steht schon", klingel.neustart_setzen(gh, 1, self.start, cwd=self.d, jetzt=JETZT))
        self.assertTrue(klingel.neustart_setzen(gh, 1, "f" * 40, cwd=self.d, jetzt=JETZT).startswith("STÖRUNG"))
        self.assertEqual(len(gh.gesendet), 1)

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


class EinSendeweg(RepoBasis):
    """K2: Jeder POST (Weckruf, Störung, Neustart, Vermerk) prüft direkt vorher mit frischer Uhr, frischem main-Kopf,
    Freigabe und Stopp aus genau diesem Stand, Budget und Schlüssel aus frisch gelesenen Kommentaren, und liest zurück."""

    def fake(self, *args, **kwargs):
        return FakeGitHub(*args, cwd=self.d, **kwargs)

    def liefere(self):
        self.schreibe("anfragen/offen/A300.md", anfrage("A300", "ChatGPT", "Claude"))
        return self.commit("neu", CHATGPT)

    def stoerung_vorbereiten(self):
        self.liefere()
        return [{"body": f"klingel-stand: {'f' * 40}", "created_at": "2026-12-15T07:00:00Z",
                 "user": {"login": klingel.BOT}}]

    def test_zeit_laeuft_beim_lesen_ueber_das_ende(self):
        self.liefere()
        uhr, ende = Uhr(JETZT), JETZT + dt.timedelta(minutes=5)
        gh = self.fake(f"klingel-start: {self.start}",
                       beim_lesen=lambda n: setattr(uhr, "jetzt", ende) if n == 2 else None)
        self.assertIn("PILOT_ENDE", klingel.lauf(gh, 1, cwd=self.d, uhr=uhr, pilot_ende=ende))
        self.assertEqual(gh.gesendet, [])

    def test_zeit_laeuft_waehrend_der_paginierung_ueber_das_ende_echte_api_klasse(self):
        # Echte GitHub-Klasse, nur die HTTP-Schicht nachgebaut: Seite 2 der Kommentare kommt nach dem Pilot-Ende an.
        self.liefere()
        kopf = self.git("rev-parse", "HEAD").strip()
        uhr, ende = Uhr(JETZT), JETZT + dt.timedelta(minutes=5)
        fremde = [{"id": i, "body": "Hinweis", "created_at": "2026-12-15T06:00:00Z", "user": {"login": "jemand"}}
                  for i in range(100)]
        gesendet, listen = [], [0]

        def anfrage(methode, pfad, daten=None):
            if methode == "POST":
                gesendet.append(daten)
                return {"id": 999, "body": daten["body"], "user": {"login": klingel.BOT}}
            if pfad == "/pulls/1":
                return {"body": f"klingel-start: {self.start}"}
            if pfad == "/git/ref/heads/main":
                return {"object": {"sha": kopf}}
            seite = int(pfad.rsplit("page=", 1)[1])
            if seite == 1:
                listen[0] += 1
                return fremde
            if listen[0] == 2:                       # zweites vollständiges Lesen, in senden(): Uhr springt
                uhr.jetzt = ende
            return []
        gh = klingel.GitHub("x/y", "t")
        with mock.patch.object(gh, "_anfrage", side_effect=anfrage):
            self.assertIn("PILOT_ENDE", klingel.lauf(gh, 1, cwd=self.d, uhr=uhr, pilot_ende=ende))
        self.assertEqual(gesendet, [])

    def test_main_wechselt_beim_lesen(self):
        self.liefere()

        def neuer_commit(n):
            if n == 2:
                self.schreibe("NOTIZ.md", "neu\n")
                self.commit("anderes", CHATGPT)
        gh = self.fake(f"klingel-start: {self.start}", beim_lesen=neuer_commit)
        self.assertIn("main hat sich bewegt", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_stopp_zwischen_erstem_lesen_und_senden(self):
        self.liefere()
        checkout = self.git("rev-parse", "HEAD").strip()

        def bremse(n):
            if n == 2:
                self.schreibe(klingel.STOPP_DATEI, "bremsen\n")
                self.commit("STOPP-Datei", CHATGPT)
        gh = self.fake(f"klingel-start: {self.start}", beim_lesen=bremse)
        ablage = tempfile.TemporaryDirectory()
        self.addCleanup(ablage.cleanup)
        lauf_dir = os.path.join(ablage.name, "lauf")  # Checkout des Laufs bleibt auf dem alten Stand wie im Runner
        self.git("worktree", "add", "-q", "--detach", lauf_dir, checkout)
        self.assertIn("main hat sich bewegt", klingel.lauf(gh, 1, cwd=lauf_dir, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])
        self.assertIn(klingel.STOPP_DATEI, klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))   # nächster Lauf: still
        self.assertEqual(gh.gesendet, [])

    def test_stoerung_mit_denselben_pruefungen(self):
        alt = self.stoerung_vorbereiten()
        uhr, ende = Uhr(JETZT), JETZT + dt.timedelta(minutes=5)
        gh = self.fake(kommentare=alt, beim_lesen=lambda n: setattr(uhr, "jetzt", ende) if n == 2 else None)
        self.assertIn("PILOT_ENDE", klingel.lauf(gh, 1, cwd=self.d, uhr=uhr, pilot_ende=ende))
        gh2 = self.fake(kommentare=alt)
        gh2.bewegt = True
        self.assertIn("main hat sich bewegt", klingel.lauf(gh2, 1, cwd=self.d, jetzt=JETZT))
        gh3 = self.fake(kommentare=alt)
        self.assertIn("TROCKEN", klingel.lauf(gh3, 1, cwd=self.d, jetzt=JETZT, trocken=True))
        self.assertEqual(gh.gesendet + gh2.gesendet + gh3.gesendet, [])

    def test_neustart_mit_denselben_pruefungen(self):
        gh = self.fake()
        gh.bewegt = True
        self.assertIn("main hat sich bewegt", klingel.neustart_setzen(gh, 1, self.start, cwd=self.d, jetzt=JETZT))
        voll = [{"body": "Hinweis", "created_at": "2026-12-15T07:00:00Z", "user": {"login": klingel.BOT}}] * 10
        gh2 = self.fake(kommentare=voll)
        self.assertIn("Budget", klingel.neustart_setzen(gh2, 1, self.start, cwd=self.d, jetzt=JETZT))
        uhr, ende = Uhr(JETZT), JETZT + dt.timedelta(minutes=5)
        gh3 = self.fake(beim_lesen=lambda n: setattr(uhr, "jetzt", ende))
        self.assertIn("PILOT_ENDE", klingel.neustart_setzen(gh3, 1, self.start, cwd=self.d, uhr=uhr, pilot_ende=ende))
        gh4 = self.fake()
        self.assertIn("TROCKEN", klingel.neustart_setzen(gh4, 1, self.start, cwd=self.d, jetzt=JETZT, trocken=True))
        self.assertEqual(gh.gesendet + gh2.gesendet + gh3.gesendet + gh4.gesendet, [])

    def test_ruecklesen_scheitert_kein_erfolg_keine_wiederholung(self):
        kopf = self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", falsch_zurueck={1})
        ergebnis = klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT)
        self.assertTrue(ergebnis.startswith("STÖRUNG"), ergebnis)
        self.assertNotIn("gesendet", ergebnis)
        self.assertEqual(len(gh.gesendet), 2)                    # Weckruf (unbestätigt) und Vermerk
        self.assertIn(f"klingel-unklar: {kopf}", gh.gesendet[1])
        self.assertIn("still bis zum Neustart", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(len(gh.gesendet), 2)                    # nächster Lauf: nichts wiederholt
        self.assertIn("Neustart gesetzt", klingel.neustart_setzen(gh, 1, kopf, cwd=self.d, jetzt=JETZT))
        self.assertIn("nichts für Claude", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(len(gh.gesendet), 3)

    def test_versand_scheitert_vermerk_klappt_keine_wiederholung(self):
        kopf = self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", fehler_folge=[urllib.error.URLError("weg"), None])
        self.assertTrue(klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT).startswith("STÖRUNG"))
        self.assertEqual(len(gh.gesendet), 1)
        self.assertIn(f"klingel-unklar: {kopf}", gh.gesendet[0])
        for _ in range(2):
            self.assertIn("still bis zum Neustart", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(len(gh.gesendet), 1)

    def test_stoerungsmeldung_unklar_wird_vermerkt(self):
        alt = self.stoerung_vorbereiten()
        gh = self.fake(kommentare=alt, falsch_zurueck={1})
        self.assertTrue(klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT).startswith("STÖRUNG"))
        self.assertIn("still bis zum Neustart", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(len(gh.gesendet), 2)


if __name__ == "__main__":
    unittest.main()
