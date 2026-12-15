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


def lauf_eintrag(nr, ergebnis="success", status="completed", lauf_id=None, begann=True):
    """Ein Lauf, wie ihn die API in workflow_runs liefert (nur die Felder, die die Klingel liest). begann=False: GitHub
    brach ihn in der Warteschlange ab, seine Jobs haben keine Schritte (r2; die Attrappe liest das Feld „_begann“)."""
    return {"id": lauf_id or 5000 + nr, "run_number": nr, "status": status, "event": "schedule",
            "conclusion": ergebnis if status == "completed" else None, "created_at": "2026-12-15T09:00:00Z",
            "_begann": begann}


def neustart_kommentar(lauf_id, sha="a" * 40):
    return {"body": f"{klingel.NEUSTART_TEXT}, Merkpunkt neu gesetzt. Kein Weckinhalt.\n"
                    f"klingel-lauf: {lauf_id}.1 2026-12-15T09:00:00+00:00\nklingel-stand: {sha}",
            "created_at": "2026-12-15T09:00:30Z", "user": {"login": klingel.BOT}}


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

    def test_ausloeser_push_auf_main_zeitplan_und_start_von_hand(self):
        # r3: Push auf main und auf die Zweige chatgpt/** und codex/**, ohne Pfadfilter (eine Lieferung auf einem Zweig
        # kann jede Datei betreffen); kein PR-Auslöser (fremder Code). Der Lauf holt immer main und rechnet mit dessen Code.
        ablauf = self.lies(".github/workflows/klingel.yml")
        kopf = ablauf.split("\npermissions:")[0]
        push = re.search(r"^  push:.*\n((?:    .*\n|      .*\n)+)", kopf, flags=re.M).group(1)
        self.assertIn("branches: [main, 'chatgpt/**', 'codex/**']", push)
        self.assertNotIn("paths", push)
        self.assertNotIn("pull_request", kopf)
        self.assertNotIn("issue_comment", kopf)
        self.assertIn("default: true", kopf)        # Start von Hand ist trocken, wenn niemand es ändert
        self.assertIn("if: github.ref == 'refs/heads/main' || startsWith(github.ref, 'refs/heads/chatgpt/') || "
                      "startsWith(github.ref, 'refs/heads/codex/')", ablauf)
        checkout = ablauf.split("actions/checkout@")[1].split("- name:")[0]
        self.assertIn("ref: main", checkout)
        self.assertIn("fetch-depth: 0", checkout)    # bringt alle Zweige als origin/* mit
        warten = ablauf.index("sleep 60")
        self.assertLess(warten, ablauf.index("python3 .github/scripts/klingel.py"))
        self.assertIn("if: github.event_name == 'push'", ablauf[:warten])

    def test_rechte_nur_kommentare_und_eigene_laeufe_lesen(self):
        # §17: einziges neues Recht ist das Lesen der eigenen Läufe (actions: read); kein weiteres Schreibrecht
        ablauf = self.lies(".github/workflows/klingel.yml")
        block = re.search(r"^permissions:\n((?:  .*\n)+)", ablauf, flags=re.M).group(1)
        rechte = dict(re.findall(r"^  ([a-z-]+): ([a-z]+)", block, flags=re.M))
        self.assertEqual(rechte, {"contents": "read", "pull-requests": "write", "actions": "read"})
        self.assertEqual(ablauf.count("permissions:"), 1)    # keine Rechte auf Job-Ebene

    def test_budget_r2_zwanzig_weckrufe_wie_a130(self):
        # r2: Push-Läufe wecken öfter als der Zeitplan; 20 Weckrufe am Tag wie A130 in der Gegenrichtung, 2 für Störungen.
        self.assertEqual((klingel.BUDGET_JE_TAG, klingel.RESERVE_STOERUNG), (22, 2))
        self.assertEqual(klingel.NACHZIEHEN_MAX, 3)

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
        umgebung = mock.patch.dict(os.environ)      # Tests laufen auch in GitHub Actions: dessen Lauf-Kennungen raus
        umgebung.start()
        self.addCleanup(umgebung.stop)
        for name in ("GITHUB_RUN_ID", "GITHUB_RUN_NUMBER", "GITHUB_RUN_ATTEMPT"):
            os.environ.pop(name, None)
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

    def laufen(self, gh, uhr=None, neustart="", pilot_ende=None, wiederhole=None):
        """Ein ganzer Lauf wie auf GitHub (eigene Lauf-ID, -Nummer und Versuch, Rückgabewert wie main); danach steht er
        mit seinem Ergebnis in der Historie der Attrappe. wiederhole=n: Re-run von Lauf n (gleiche ID, Versuch 2)."""
        if wiederhole is None:
            gh.lauf_nr += 1
        nr, versuch = (gh.lauf_nr, "1") if wiederhole is None else (wiederhole, "2")
        lauf_id = 5000 + nr
        werte = {"GITHUB_RUN_ID": str(lauf_id), "GITHUB_RUN_NUMBER": str(nr), "GITHUB_RUN_ATTEMPT": versuch}
        with mock.patch.dict(os.environ, werte):
            try:
                rueckgabe, zeile = klingel.ausfuehren(gh, 1, neustart, cwd=self.d, uhr=uhr or Uhr(JETZT),
                                                      pilot_ende=pilot_ende)
            except Exception as e:            # Unerwartetes endet im Runner rot
                rueckgabe, zeile = 1, f"Ausnahme: {e!r}"
        gh.laeufe_liste = [r for r in gh.laeufe_liste if r["id"] != lauf_id]
        gh.laeufe_liste.append(lauf_eintrag(nr, "success" if rueckgabe == 0 else "failure"))
        return rueckgabe, zeile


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

    def historie(self, laeufe, kommentare=(), fehler_auf_seite=None, eigener=("9999", "251")):
        """sperre() mit der echten GitHub-Klasse; nur die HTTP-Schicht ist nachgebaut. Gibt (Ergebnis, Aufrufe) zurück."""
        gh, aufrufe = klingel.GitHub("x/y", "t"), []

        def anfrage(methode, pfad, daten=None):
            self.assertEqual(methode, "GET")
            jobs = re.fullmatch(r"/actions/runs/(\d+)/jobs\?per_page=100", pfad)
            if jobs:                                  # r2: Schritte der Jobs eines abgebrochenen Laufs
                aufrufe.append(f"jobs {jobs.group(1)}")
                lauf = next(r for r in laeufe if str(r["id"]) == jobs.group(1))
                return {"total_count": 1, "jobs": [{"steps": [{"name": "Set up job"}] if lauf["_begann"] else []}]}
            self.assertTrue(pfad.startswith(f"/actions/workflows/{klingel.ABLAUF_DATEI}/runs?per_page=100&page="), pfad)
            seite = int(pfad.rsplit("page=", 1)[1])
            aufrufe.append(seite)
            if seite == fehler_auf_seite:
                raise urllib.error.HTTPError("https://example.invalid", 502, "Bad Gateway", None, None)
            return {"total_count": len(laeufe), "workflow_runs": laeufe[(seite - 1) * 100: seite * 100]}
        werte = {"GITHUB_RUN_ID": eigener[0], "GITHUB_RUN_NUMBER": eigener[1]}
        with mock.patch.object(gh, "_anfrage", side_effect=anfrage), mock.patch.dict(os.environ, werte):
            return klingel.sperre(gh, list(kommentare)), aufrufe

    def test_lauf_historie_liest_alle_seiten(self):
        laeufe = [lauf_eintrag(250 - i) for i in range(250)]            # neueste zuerst, drei Seiten
        self.assertEqual(self.historie(laeufe), (None, [1, 2, 3]))
        laeufe[230] = lauf_eintrag(20, "failure")                        # ältester Teil, Seite 3
        ergebnis, aufrufe = self.historie(laeufe)
        self.assertIn("gesperrt: Lauf #20 endete mit „failure“", ergebnis)
        self.assertEqual(aufrufe, [1, 2, 3])
        ergebnis, aufrufe = self.historie(laeufe, fehler_auf_seite=2)    # Seite 2 nicht lesbar: kein Versand
        self.assertIn("Lauf-Historie nicht lesbar (HTTPError)", ergebnis)

    def test_bestaetigter_neustart_beendet_das_lesen(self):
        laeufe = [lauf_eintrag(250 - i) for i in range(250)]
        laeufe[230] = lauf_eintrag(20, "failure")                        # vor dem Neustart: zählt nicht mehr
        neustart = [neustart_kommentar(5000 + 240)]                      # Lauf #240 steht auf Seite 1
        self.assertEqual(self.historie(laeufe, neustart), (None, [1]))
        laeufe[5] = lauf_eintrag(245, "cancelled")                       # nach dem Neustart: sperrt
        self.assertIn("Lauf #245 endete mit „cancelled“", self.historie(laeufe, neustart)[0])
        laeufe[5] = lauf_eintrag(245, "cancelled", begann=False)         # r2: in der Warteschlange ersetzt
        self.assertEqual(self.historie(laeufe, neustart), (None, [1, "jobs 5245"]))
        laeufe[5], laeufe[10] = lauf_eintrag(245), lauf_eintrag(240, "failure")   # Neustart-Lauf selbst rot
        self.assertIn("Neustart aus Lauf #240 nicht bestätigt (failure)", self.historie(laeufe, neustart)[0])
        alle_gruen = [lauf_eintrag(250 - i) for i in range(250)]
        ergebnis, aufrufe = self.historie(alle_gruen, [neustart_kommentar(4)])
        self.assertIn("Lauf 4 des letzten Neustarts nicht in der Historie", ergebnis)
        self.assertEqual(aufrufe, [1, 2, 3])


class FakeGitHub:
    """Nachgebauter Klingel-PR. fehler: jeder POST scheitert; fehler_folge: je POST ein Fehler oder None;
    beim_lesen(n): läuft beim n-ten Lesen der Kommentare (Zeit, main, STOPP ändern sich „während der Paginierung“);
    falsch_zurueck: IDs, deren Rücklesen einen anderen Text liefert. Lauf-Historie: laeufe (Einträge wie die API),
    laeufe_fehler (Lesen scheitert), beim_laeufe(n) (läuft beim n-ten Lesen der Historie)."""

    def __init__(self, pr_text="", kommentare=None, fehler=None, speichert_trotz_fehler=False, cwd=None,
                 fehler_folge=None, beim_lesen=None, falsch_zurueck=(), laeufe=None, laeufe_fehler=None,
                 beim_laeufe=None):
        self.pr_text, self.liste = pr_text, list(kommentare or [])
        self.fehler, self.speichert = fehler, speichert_trotz_fehler
        self.fehler_folge = list(fehler_folge) if fehler_folge is not None else None
        self.beim_lesen, self.falsch_zurueck = beim_lesen, set(falsch_zurueck)
        self.gesendet, self.lesungen, self.naechste_id = [], 0, 1
        self.cwd, self.bewegt = cwd, False
        self.laeufe_liste = list(laeufe or [])
        self.lauf_nr = max((r["run_number"] for r in self.laeufe_liste), default=0)
        self.laeufe_fehler, self.beim_laeufe, self.laeufe_lesungen = laeufe_fehler, beim_laeufe, 0
        self.jobs_fehler = None

    def laeufe(self):
        self.laeufe_lesungen += 1
        if self.beim_laeufe:
            self.beim_laeufe(self.laeufe_lesungen)
        if self.laeufe_fehler:
            raise self.laeufe_fehler
        return sorted(self.laeufe_liste, key=lambda r: r["run_number"], reverse=True)

    def lauf_begann(self, lauf_id):
        if self.jobs_fehler:
            raise self.jobs_fehler
        return next(r for r in self.laeufe_liste if str(r["id"]) == str(lauf_id))["_begann"]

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
        # Ganze Läufe mit Lauf-Kennung: „steht schon“ gilt nur, wenn der vorige Neustart-Lauf grün in der Historie steht
        gh = self.fake()
        self.assertEqual(self.laufen(gh, neustart=self.start)[0], 0)
        self.assertTrue(gh.gesendet[0].startswith(klingel.NEUSTART_TEXT))
        self.assertTrue(gh.gesendet[0].endswith(f"klingel-stand: {self.start}"))
        self.assertEqual(self.laufen(gh, neustart=self.start), (0, f"Ende: Merkpunkt steht schon auf {self.start[:7]}, "
                                                                   "nichts gesperrt"))
        rueckgabe, zeile = self.laufen(gh, neustart="f" * 40)
        self.assertEqual(rueckgabe, 1)
        self.assertTrue(zeile.startswith("STÖRUNG"))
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


class Zweige(RepoBasis):
    """r3 (Fuchs 15.12.2026 10:27): neue Commits auf ChatGPT-Zweigen wecken Claude, auch ohne Änderung auf main."""

    def fake(self, *args, **kwargs):
        return FakeGitHub(*args, cwd=self.d, **kwargs)

    def zweig(self, name, datum="2026-12-15T10:30:00+01:00", basis="main", datei="research/x.md"):
        """Commit auf einem Zweig, dann als origin/<name> sichtbar wie nach dem Checkout mit voller Geschichte."""
        self.git("checkout", "-q", "-B", name, basis)
        self.schreibe(datei, f"{name} {datum}\n")
        sha = self.commit(f"Lieferung auf {name}", CHATGPT, datum=datum)
        self.git("update-ref", f"refs/remotes/origin/{name}", sha)
        self.git("checkout", "-q", "main")
        return sha

    def test_neuer_zweig_weckt_und_traegt_die_koepfe(self):
        sha = self.zweig("chatgpt/a137-ref")
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("gesendet", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        text = gh.gesendet[0]
        self.assertIn(f"- Zweig chatgpt/a137-ref: 1 Commit(s) nicht auf main, Kopf @{sha[:7]}", text)
        self.assertIn(f"klingel-zweige: chatgpt/a137-ref={sha}", text)
        self.assertTrue(text.endswith(f"klingel-stand: {self.start}"))
        self.assertEqual(klingel.merkpunkt(gh.liste, ""), self.start)       # Merkpunkt von main bleibt lesbar
        self.assertIn("nichts für Claude", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(len(gh.gesendet), 1)

    def test_bewegter_zweig_weckt_wieder_aber_nicht_sofort(self):
        self.zweig("codex/a136")
        gh = self.fake(f"klingel-start: {self.start}")
        klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT)
        neu = self.zweig("codex/a136", datum="2026-12-15T10:45:00+01:00", basis="codex/a136", datei="research/y.md")
        self.assertIn("nur Zweige neu", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        spaeter = JETZT + dt.timedelta(minutes=11)
        self.assertIn("gesendet", klingel.lauf(gh, 1, cwd=self.d, jetzt=spaeter))
        self.assertIn(f"- Zweig codex/a136: 1 Commit(s) nicht auf main, Kopf @{neu[:7]}", gh.gesendet[-1])
        self.assertEqual(len(gh.gesendet), 2)

    def test_erster_lauf_nach_r3_meldet_keine_alten_zweige(self):
        self.zweig("chatgpt/alt", datum="2026-12-15T08:30:00+01:00")       # älter als der Merkpunkt (09:00)
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("nichts für Claude", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_zweig_schon_auf_main_und_fremde_zweige_wecken_nicht(self):
        sha = self.zweig("chatgpt/fertig")
        self.git("merge", "-q", "--ff-only", sha)
        self.zweig("feature/fremd")
        gh = self.fake(f"klingel-start: {sha}")
        self.assertIn("nichts für Claude", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(klingel.zweig_koepfe(self.d), {"chatgpt/fertig": sha})

    def test_main_und_zweig_in_einem_weckruf(self):
        self.schreibe("anfragen/offen/A301.md", anfrage("A301", "ChatGPT", "Claude"))
        kopf = self.commit("Anfrage", CHATGPT, datum="2026-12-15T10:10:00+01:00")
        sha = self.zweig("chatgpt/teil", datum="2026-12-15T10:20:00+01:00")
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("gesendet", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        text = gh.gesendet[0]
        self.assertIn("Klingel: 2 Lieferung(en)", text)
        self.assertLess(text.index("A301"), text.index("chatgpt/teil"))     # älteste zuerst
        self.assertIn(f"klingel-zweige: chatgpt/teil={sha}", text)
        self.assertTrue(text.endswith(f"klingel-stand: {kopf}"))

    def test_gleicher_main_kopf_aber_neuer_zweig_ist_kein_doppel(self):
        sha = self.zweig("chatgpt/neu")
        alt = [{"body": f"Klingel: 1 Lieferung(en)\nklingel-zweige: -\nklingel-stand: {self.start}",
                "created_at": "2026-12-15T07:00:00Z", "user": {"login": klingel.BOT}}]
        gh = self.fake(kommentare=alt)
        self.assertIn("gesendet", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertIn(f"chatgpt/neu={sha}", gh.gesendet[0])

    def test_zeilen_lesen(self):
        k = [{"body": "klingel-zweige: chatgpt/a=" + "1" * 40 + " codex/b=" + "2" * 40 + " kaputt=3",
              "created_at": "2026-12-15T07:00:00Z", "user": {"login": klingel.BOT}},
             {"body": "klingel-zweige: chatgpt/x=" + "4" * 40, "created_at": "2026-12-15T07:00:00Z",
              "user": {"login": "fuxinger"}}]
        self.assertEqual(klingel.zweige_bekannt(k), {"chatgpt/a": "1" * 40, "codex/b": "2" * 40})
        self.assertIsNone(klingel.zweige_bekannt([]))
        self.assertEqual(klingel.zweige_zeile({}), "klingel-zweige: -")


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
        voll = [{"body": "Hinweis", "created_at": "2026-12-15T07:00:00Z", "user": {"login": klingel.BOT}}] * (
            klingel.BUDGET_JE_TAG - klingel.RESERVE_STOERUNG)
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


class DauerhafteSperre(RepoBasis):
    """K2-Rest nach ChatGPTs §17: Sind Kommentar und Vermerk beide unbestätigt, sperrt der rote Lauf selbst, weil GitHub
    sein Ergebnis speichert. laufen() spielt ganze Läufe mit Lauf-ID durch und trägt ihr Ergebnis in die Historie ein."""

    def fake(self, *args, **kwargs):
        return FakeGitHub(*args, cwd=self.d, **kwargs)

    def liefere(self, name="A300"):
        self.schreibe(f"anfragen/offen/{name}.md", anfrage(name, "ChatGPT", "Claude"))
        return self.commit(f"neu {name}", CHATGPT)

    def test_kommentar_und_vermerk_unbestaetigt_sperrt_dauerhaft(self):
        self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", fehler=urllib.error.URLError("weg"))
        rueckgabe, zeile = self.laufen(gh)
        self.assertEqual(rueckgabe, 1, zeile)
        self.assertIn("Vermerk nicht bestätigt", zeile)
        self.assertEqual(gh.liste, [])                           # weder Weckruf noch Vermerk gespeichert
        gh.fehler = None                                         # GitHub nimmt wieder an
        for _ in range(2):
            rueckgabe, zeile = self.laufen(gh)
            self.assertEqual(rueckgabe, 0, zeile)
            self.assertIn("gesperrt: Lauf #1 endete mit „failure“; nur ein Neustart von Hand (Klasse B)", zeile)
        self.assertEqual(gh.gesendet, [])
        # Gegenprobe: dieselben Kommentare ohne die Historie hätten erneut geweckt (die Lücke aus §17)
        ohne = self.fake(f"klingel-start: {self.start}", kommentare=gh.liste)
        self.assertIn("gesendet", self.laufen(ohne)[1])

    def test_unklarer_versand_endet_rot_auch_wenn_der_vermerk_klappt(self):
        kopf = self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", fehler_folge=[urllib.error.URLError("weg"), None])
        rueckgabe, zeile = self.laufen(gh)
        self.assertEqual(rueckgabe, 1, zeile)
        self.assertIn(f"klingel-unklar: {kopf}", gh.gesendet[0])
        self.assertEqual(self.laufen(gh)[0], 0)
        self.assertEqual(len(gh.gesendet), 1)
        self.assertEqual(self.laufen(gh, neustart=kopf)[0], 0)  # hebt Vermerk und Historie auf
        self.liefere("A301")
        self.assertIn("gesendet", self.laufen(gh)[1])
        self.assertEqual(len(gh.gesendet), 3)

    def test_auch_nach_kopfwechsel_gesperrt(self):
        # Der Weckruf scheitert, dann bewegt sich main, bevor der Vermerk geht: kein Vermerk, und der nächste Lauf
        # hätte für den neuen Kopf einen neuen Schlüssel.
        self.liefere()

        def main_bewegt(n):
            if n == 3:                                           # Rücklesen nach dem gescheiterten Weckruf
                self.liefere("A301")
        gh = self.fake(f"klingel-start: {self.start}", fehler_folge=[urllib.error.URLError("weg")],
                       beim_lesen=main_bewegt)
        rueckgabe, zeile = self.laufen(gh)
        self.assertEqual(rueckgabe, 1, zeile)
        self.assertIn("main hat sich bewegt", zeile)
        self.assertEqual(gh.liste, [])
        rueckgabe, zeile = self.laufen(gh)                       # neuer Kopf; ein POST ginge jetzt durch
        self.assertEqual((rueckgabe, gh.gesendet), (0, []))
        self.assertIn("gesperrt: Lauf #1", zeile)

    def test_auch_bei_erschoepftem_budget_gesperrt(self):
        # Störungsmeldung als letzter eigener Kommentar des Tages (BUDGET_JE_TAG), Rücklesen passt nicht; für den
        # Vermerk reicht das Budget nicht mehr. Am nächsten Tag ist Budget da, die Störung besteht weiter: gesperrt.
        alt = [{"body": f"klingel-stand: {'f' * 40}", "created_at": "2026-12-15T07:00:00Z",
                "user": {"login": klingel.BOT}}]
        alt += [{"body": "Hinweis", "created_at": "2026-12-15T07:01:00Z", "user": {"login": klingel.BOT}}] * (
            klingel.BUDGET_JE_TAG - 2)
        gh = self.fake(kommentare=alt, falsch_zurueck={1})
        rueckgabe, zeile = self.laufen(gh)
        self.assertEqual(rueckgabe, 1, zeile)
        self.assertIn("Budget erschöpft", zeile)
        self.assertEqual(len(gh.gesendet), 1)                    # nur die Störungsmeldung, kein Vermerk
        rueckgabe, zeile = self.laufen(gh, uhr=Uhr(JETZT + dt.timedelta(days=1)))
        self.assertEqual((rueckgabe, len(gh.gesendet)), (0, 1))
        self.assertIn("gesperrt: Lauf #1", zeile)

    def test_historie_nicht_lesbar_kein_versand(self):
        self.liefere()
        verboten = urllib.error.HTTPError("https://example.invalid", 403, "Resource not accessible", None, None)
        gh = self.fake(f"klingel-start: {self.start}", laeufe_fehler=verboten)
        rueckgabe, zeile = self.laufen(gh)
        self.assertEqual((rueckgabe, gh.gesendet), (0, []))
        self.assertIn("Lauf-Historie nicht lesbar (HTTPError): kein Versand in diesem Lauf", zeile)
        gh.laeufe_fehler = None                                  # nicht klebrig: wieder lesbar → normaler Weckruf
        self.assertIn("gesendet", self.laufen(gh)[1])

    def test_bestaetigter_neustart_hebt_die_sperre_auf(self):
        kopf = self.liefere()
        weg = urllib.error.URLError("weg")
        gh = self.fake(f"klingel-start: {self.start}", fehler_folge=[weg, weg])
        self.assertEqual(self.laufen(gh)[0], 1)                  # Lauf #1: Weckruf und Vermerk unbestätigt
        self.assertIn("gesperrt", self.laufen(gh)[1])            # Lauf #2
        rueckgabe, zeile = self.laufen(gh, neustart=kopf)         # Lauf #3: Neustart von Hand, grün
        self.assertEqual(rueckgabe, 0, zeile)
        self.assertTrue(zeile.startswith("Neustart gesetzt"), zeile)
        self.liefere("A301")
        rueckgabe, zeile = self.laufen(gh)                       # Lauf #4: weckt nur für das Neue
        self.assertEqual(rueckgabe, 0, zeile)
        self.assertIn("gesendet", zeile)
        self.assertIn("A301", gh.gesendet[-1])
        self.assertNotIn("A300", gh.gesendet[-1])
        self.assertEqual(len(gh.gesendet), 2)

    def test_unklarer_neustart_sperre_bleibt(self):
        kopf = self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", laeufe=[lauf_eintrag(1, "failure")], falsch_zurueck={1})
        rueckgabe, zeile = self.laufen(gh, neustart=kopf)         # Lauf #2: Neustart gespeichert, Rücklesen passt nicht
        self.assertEqual(rueckgabe, 1, zeile)
        self.assertIn("Vermerk nicht bestätigt", zeile)
        self.assertEqual(len(gh.gesendet), 1)
        gh.falsch_zurueck = set()
        self.liefere("A301")
        rueckgabe, zeile = self.laufen(gh)
        self.assertEqual((rueckgabe, len(gh.gesendet)), (0, 1))
        self.assertIn("Neustart aus Lauf #2 nicht bestätigt (failure)", zeile)

    def test_jedes_nicht_gruene_ergebnis_sperrt(self):
        self.liefere()
        for ergebnis in ("failure", "cancelled", "timed_out", "startup_failure", "action_required", "neutral", "stale",
                         None):
            gh = self.fake(f"klingel-start: {self.start}",
                           laeufe=[lauf_eintrag(1), lauf_eintrag(2, ergebnis), lauf_eintrag(3, "skipped")])
            rueckgabe, zeile = self.laufen(gh)
            self.assertEqual((rueckgabe, gh.gesendet), (0, []), ergebnis)
            self.assertIn(f"gesperrt: Lauf #2 endete mit „{ergebnis}“", zeile)
        gh = self.fake(f"klingel-start: {self.start}", laeufe=[lauf_eintrag(1), lauf_eintrag(2, "skipped")])
        self.assertIn("gesendet", self.laufen(gh)[1])           # grün und übersprungen sperren nicht

    def test_ersetzter_wartender_lauf_sperrt_nicht(self):
        # r2: Ein jüngerer Push ersetzt einen wartenden Lauf derselben concurrency-Gruppe; GitHub meldet ihn als
        # „cancelled“, aber seine Jobs haben keinen Schritt begonnen. Er hat nichts getan und sperrt nicht. Hat er
        # begonnen, sperrt er wie bisher; sind seine Jobs nicht lesbar, geht in diesem Lauf nichts.
        self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", laeufe=[lauf_eintrag(1), lauf_eintrag(2, "cancelled", begann=True)])
        self.assertIn("gesperrt: Lauf #2 endete mit „cancelled“", self.laufen(gh)[1])
        gh = self.fake(f"klingel-start: {self.start}", laeufe=[lauf_eintrag(1), lauf_eintrag(2, "cancelled", begann=False)])
        gh.jobs_fehler = urllib.error.HTTPError("https://example.invalid", 502, "Bad Gateway", None, None)
        rueckgabe, zeile = self.laufen(gh)
        self.assertEqual((rueckgabe, gh.gesendet), (0, []))
        self.assertIn("Lauf-Historie nicht lesbar (HTTPError): kein Versand in diesem Lauf", zeile)
        gh.jobs_fehler = None
        self.assertIn("gesendet", self.laufen(gh)[1])
        for ergebnis in ("failure", "timed_out"):                # nur „cancelled“ ohne Schritte ist ausgenommen
            gh = self.fake(f"klingel-start: {self.start}", laeufe=[lauf_eintrag(1), lauf_eintrag(2, ergebnis, begann=False)])
            self.assertIn(f"gesperrt: Lauf #2 endete mit „{ergebnis}“", self.laufen(gh)[1])

    def test_aelterer_lauf_laut_github_noch_nicht_fertig(self):
        # Die API führt den vorigen Lauf noch als laufend: in diesem Lauf nichts senden, ohne dauerhafte Sperre. Der
        # eigene Lauf (laufend) und ein Lauf, der hinter ihm wartet, halten nichts auf.
        self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", laeufe=[lauf_eintrag(1, status="in_progress"),
                       lauf_eintrag(2, status="in_progress"), lauf_eintrag(9, status="queued")])
        gh.lauf_nr = 1                                           # dieser Lauf ist #2
        rueckgabe, zeile = self.laufen(gh)
        self.assertEqual((rueckgabe, gh.gesendet), (0, []))
        self.assertIn("Lauf #1 ist laut GitHub noch nicht fertig (in_progress): kein Versand in diesem Lauf", zeile)
        gh.laeufe_liste[0] = lauf_eintrag(1)                     # jetzt fertig und grün
        self.assertIn("gesendet", self.laufen(gh)[1])

    def test_uhr_springt_zwischen_main_abfrage_und_senden(self):
        self.liefere()
        uhr, ende = Uhr(JETZT), JETZT + dt.timedelta(minutes=5)
        gh = self.fake(f"klingel-start: {self.start}", beim_laeufe=lambda n: setattr(uhr, "jetzt", ende))
        rueckgabe, zeile = self.laufen(gh, uhr=uhr, pilot_ende=ende)
        self.assertEqual((rueckgabe, gh.gesendet), (0, []))
        self.assertIn("PILOT_ENDE", zeile)
        uhr2, block_ende = Uhr(JETZT), dt.datetime(2026, 12, 21, 15, 23, tzinfo=dt.timezone.utc)   # Ende im Block
        gh2 = self.fake(f"klingel-start: {self.start}", beim_laeufe=lambda n: setattr(uhr2, "jetzt", block_ende))
        rueckgabe, zeile = self.laufen(gh2, uhr=uhr2)
        self.assertEqual((rueckgabe, gh2.gesendet), (0, []))
        self.assertIn("Pilot beendet (2026-12-21T16:23:00+01:00)", zeile)

    def test_budget_mit_der_uhr_direkt_vor_dem_senden(self):
        # Runner-Uhr knapp vor Mitternacht (deutsche Zeit), GitHubs Zeitstempel schon im neuen Tag: gezählt wird für
        # den Tag, an dem tatsächlich gesendet würde.
        self.liefere()
        vorher = dt.datetime(2026, 12, 15, 22, 59, 55, tzinfo=dt.timezone.utc)       # 15.12. 23:59:55
        uhr = Uhr(vorher)
        grenze = klingel.BUDGET_JE_TAG - klingel.RESERVE_STOERUNG
        neuer_tag = [{"body": "Hinweis", "created_at": "2026-12-15T23:00:01Z", "user": {"login": klingel.BOT}}] * grenze
        gh = self.fake(f"klingel-start: {self.start}", kommentare=neuer_tag,
                       beim_laeufe=lambda n: setattr(uhr, "jetzt", vorher + dt.timedelta(seconds=10)))
        rueckgabe, zeile = self.laufen(gh, uhr=uhr)
        self.assertEqual((rueckgabe, gh.gesendet), (0, []))
        self.assertIn(f"Budget erschöpft ({grenze} eigene Kommentare heute, Grenze {grenze} für weckruf)", zeile)

    def test_wiederholter_lauf_sendet_nicht_und_bleibt_rot(self):
        self.liefere()
        gh = self.fake(f"klingel-start: {self.start}", fehler=urllib.error.URLError("weg"))
        self.assertEqual(self.laufen(gh)[0], 1)
        gh.fehler = None
        # Re-run von Lauf #1: Er sieht seinen eigenen Fehlschlag nicht (er läuft ja); grün überschriebe er ihn.
        rueckgabe, zeile = self.laufen(gh, wiederhole=1)
        self.assertEqual((rueckgabe, gh.gesendet), (1, []))
        self.assertIn("wiederholter Lauf (Versuch 2) sendet nichts", zeile)
        self.assertIn("gesperrt: Lauf #1", self.laufen(gh)[1])
        self.assertEqual(gh.gesendet, [])

    def test_neustart_auf_denselben_stand_hebt_eine_sperre_auf(self):
        # Ein abgebrochener Lauf sperrt, obwohl der Merkpunkt schon auf main steht: Der Neustart darf ihn trotzdem
        # setzen, sonst bliebe die Sperre, bis sich main bewegt.
        kopf = self.liefere()
        gh = self.fake(f"klingel-start: {self.start}")
        self.assertIn("gesendet", self.laufen(gh)[1])                    # Lauf #1: Weckruf, Merkpunkt = kopf
        gh.laeufe_liste.append(lauf_eintrag(2, "cancelled"))
        gh.lauf_nr = 2
        rueckgabe, zeile = self.laufen(gh, neustart=kopf)                 # Lauf #3
        self.assertEqual(rueckgabe, 0, zeile)
        self.assertTrue(zeile.startswith("Neustart gesetzt"), zeile)
        self.assertEqual(self.laufen(gh, neustart=kopf), (0, f"Ende: Merkpunkt steht schon auf {kopf[:7]}, "
                                                              "nichts gesperrt"))
        self.assertEqual(len(gh.gesendet), 2)



class KopfNachHistorie(RepoBasis):
    """K2b nach ChatGPTs §19: Die Lauf-Historie kann lange dauern. Bewegt sich main währenddessen (KLINGEL_STOPP,
    widerrufener Block oder nur ein neuer Commit), geht kein Kommentar; der nächste Lauf entscheidet am neuen Stand."""

    def fake(self, *args, **kwargs):
        return FakeGitHub(*args, cwd=self.d, **kwargs)

    def liefere(self):
        self.schreibe("anfragen/offen/A300.md", anfrage("A300", "ChatGPT", "Claude"))
        return self.commit("neu", CHATGPT)

    def alter_checkout(self):
        checkout = self.git("rev-parse", "HEAD").strip()
        ablage = tempfile.TemporaryDirectory()
        self.addCleanup(ablage.cleanup)
        lauf_dir = os.path.join(ablage.name, "lauf")  # Checkout des Laufs bleibt auf dem alten Stand wie im Runner
        self.git("worktree", "add", "-q", "--detach", lauf_dir, checkout)
        return lauf_dir

    def waehrend_der_historie(self, aenderung):
        self.liefere()
        lauf_dir = self.alter_checkout()
        gh = self.fake(f"klingel-start: {self.start}", beim_laeufe=lambda n: aenderung() if n == 1 else None)
        return gh, klingel.lauf(gh, 1, cwd=lauf_dir, jetzt=JETZT)

    def test_stopp_waehrend_der_historie(self):
        def bremse():
            self.schreibe(klingel.STOPP_DATEI, "bremsen\n")
            self.commit("STOPP-Datei", CHATGPT)
        gh, zeile = self.waehrend_der_historie(bremse)
        self.assertIn("main hat sich bewegt", zeile)
        self.assertEqual(gh.gesendet, [])
        self.assertIn(klingel.STOPP_DATEI, klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))   # nächster Lauf: still
        self.assertEqual(gh.gesendet, [])

    def test_block_widerrufen_waehrend_der_historie(self):
        def widerruf():
            self.schreibe(klingel.FREIGABE_DATEI, freigabe_text("ENTWURF"))
            self.commit("Block zurück auf ENTWURF", CHATGPT)
        gh, zeile = self.waehrend_der_historie(widerruf)
        self.assertIn("main hat sich bewegt", zeile)
        self.assertEqual(gh.gesendet, [])
        self.assertIn("nicht freigegeben", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_neuer_commit_ohne_stopp_waehrend_der_historie(self):
        def anderes():
            self.schreibe("NOTIZ.md", "neu\n")
            self.commit("anderes", CHATGPT)
        gh, zeile = self.waehrend_der_historie(anderes)
        self.assertIn("main hat sich bewegt", zeile)
        self.assertEqual(gh.gesendet, [])

    def test_stoerung_fragt_main_nach_der_historie(self):
        # Gemeinsamer Sendepfad: auch die Störungsmeldung liest main nach der Historie noch einmal.
        alt = [{"body": f"klingel-stand: {'f' * 40}", "created_at": "2026-12-15T07:00:00Z",
                "user": {"login": klingel.BOT}}]
        self.liefere()
        gh = self.fake(kommentare=alt)
        gh.beim_laeufe = lambda n: setattr(gh, "bewegt", True)
        self.assertIn("main hat sich bewegt", klingel.lauf(gh, 1, cwd=self.d, jetzt=JETZT))
        self.assertEqual(gh.gesendet, [])

    def test_uhr_nach_der_letzten_kopfabfrage(self):
        # Läuft das Ende ab, während main zum letzten Mal gelesen wird, geht nichts: die Uhr kommt danach.
        self.liefere()
        uhr, ende = Uhr(JETZT), JETZT + dt.timedelta(minutes=5)
        gh = self.fake(f"klingel-start: {self.start}")
        echt, nach_historie = gh.main_kopf, []
        gh.beim_laeufe = lambda n: nach_historie.append(n)

        def kopf():
            if nach_historie:
                uhr.jetzt = ende
            return echt()
        gh.main_kopf = kopf
        self.assertIn("PILOT_ENDE", klingel.lauf(gh, 1, cwd=self.d, uhr=uhr, pilot_ende=ende))
        self.assertEqual(gh.gesendet, [])

if __name__ == "__main__":
    unittest.main()


class Nachziehen(RepoBasis):
    """r2, Schritt 8: Claude und Work schreiben mit „[skip ci]“, ihre Commits starten keinen eigenen Lauf. Kommt so ein
    Commit, während der Lauf einer Lieferung des ChatGPT-Chats noch prüft, entscheidet dieser Lauf am neuen main neu,
    statt die Lieferung liegen zu lassen; nie mit geändertem klingel.py oder klingel.yml."""

    def lauf_im_klon(self, nachher, lauf_nr=1):
        """Der Runner hat den Push-Commit ausgecheckt (Klon mit origin = Testrepo); danach kommt `nachher()` auf main."""
        ablage = tempfile.TemporaryDirectory()
        self.addCleanup(ablage.cleanup)
        klon = os.path.join(ablage.name, "lauf")
        subprocess.run(["git", "clone", "-q", self.d, klon], check=True, capture_output=True)
        subprocess.run(["git", "checkout", "-q", "--detach", "HEAD"], cwd=klon, check=True, capture_output=True)
        nachher()
        gh = FakeGitHub(f"klingel-start: {self.start}", cwd=self.d)
        werte = {"GITHUB_RUN_ID": str(5000 + lauf_nr), "GITHUB_RUN_NUMBER": str(lauf_nr), "GITHUB_RUN_ATTEMPT": "1"}
        with mock.patch.dict(os.environ, werte):
            rueckgabe, zeile = klingel.ausfuehren(gh, 1, cwd=klon, uhr=Uhr(JETZT))
        return gh, rueckgabe, zeile, klon

    def liefere(self):
        self.schreibe("anfragen/offen/A400.md", anfrage("A400", "ChatGPT", "Claude"))
        return self.commit("Lieferung aus dem ChatGPT-Chat", CHATGPT)

    def test_claudes_commit_waehrend_des_laufs_wird_nachgezogen(self):
        self.liefere()

        def claude_schreibt():
            self.schreibe("anfragen/offen/A401.md", anfrage("A401", "Claude", "ChatGPT"))
            self.commit("[skip ci] eigene Anfrage", CLAUDE)
        gh, rueckgabe, zeile, klon = self.lauf_im_klon(claude_schreibt)
        neu = self.git("rev-parse", "HEAD").strip()
        self.assertEqual(rueckgabe, 0, zeile)
        self.assertEqual(zeile, f"Weckruf für {neu[:7]} gesendet (zurückgelesen)")
        self.assertEqual(len(gh.gesendet), 1)
        self.assertIn(f"klingel-stand: {neu}", gh.gesendet[0])
        self.assertIn("A400", gh.gesendet[0])
        self.assertEqual(subprocess.run(["git", "rev-parse", "HEAD"], cwd=klon, capture_output=True,
                                        text=True).stdout.strip(), neu)

    def test_kein_nachziehen_bei_geaendertem_skript(self):
        self.liefere()

        def skript_aendert_sich():
            self.schreibe(".github/scripts/klingel.py", SKRIPT + "# anders\n")
            self.commit("Skript geändert", CHATGPT)
        gh, rueckgabe, zeile, _ = self.lauf_im_klon(skript_aendert_sich)
        self.assertEqual((rueckgabe, gh.gesendet), (0, []))
        self.assertIn(klingel.BEWEGT, zeile)
        self.assertIn("nicht nachgezogen: .github/scripts/klingel.py ist auf dem neuen main anders", zeile)

    def test_ohne_origin_kein_nachziehen(self):
        self.liefere()
        lauf_dir = os.path.join(self.d, "..", os.path.basename(self.d) + "-ohne")
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", lauf_dir]))
        self.git("worktree", "add", "-q", "--detach", lauf_dir, "HEAD")
        self.schreibe("NOTIZ.md", "neu\n")
        self.commit("[skip ci] Notiz", CLAUDE)
        gh = FakeGitHub(f"klingel-start: {self.start}", cwd=self.d)
        rueckgabe, zeile = klingel.ausfuehren(gh, 1, cwd=lauf_dir, uhr=Uhr(JETZT))
        self.assertEqual((rueckgabe, gh.gesendet), (0, []))
        self.assertIn("nicht nachgezogen: main ließ sich nicht holen", zeile)

    def test_hoechstens_nachziehen_max(self):
        # main bewegt sich bei jeder Abfrage: nach NACHZIEHEN_MAX neuen Entscheidungen ist Schluss, nichts geht raus.
        self.liefere()
        zaehler = []

        def immer_neu(n):
            self.schreibe("NOTIZ.md", f"{n}\n")
            self.commit(f"[skip ci] Notiz {n}", CLAUDE)
            zaehler.append(n)
        ablage = tempfile.TemporaryDirectory()
        self.addCleanup(ablage.cleanup)
        klon = os.path.join(ablage.name, "lauf2")
        subprocess.run(["git", "clone", "-q", self.d, klon], check=True, capture_output=True)
        self.schreibe("anfragen/offen/A402.md", anfrage("A402", "ChatGPT", "Claude"))
        self.commit("zweite Lieferung", CHATGPT)
        subprocess.run(["git", "pull", "-q", "--ff-only"], cwd=klon, check=True, capture_output=True)
        gh2 = FakeGitHub(f"klingel-start: {self.start}", cwd=self.d, beim_laeufe=immer_neu)
        with mock.patch.dict(os.environ, {"GITHUB_RUN_ID": "5009", "GITHUB_RUN_NUMBER": "9", "GITHUB_RUN_ATTEMPT": "1"}):
            rueckgabe, zeile = klingel.ausfuehren(gh2, 1, cwd=klon, uhr=Uhr(JETZT))
        self.assertEqual((rueckgabe, gh2.gesendet), (0, []))
        self.assertIn(klingel.BEWEGT, zeile)
        self.assertEqual(len(zaehler), klingel.NACHZIEHEN_MAX + 1)

