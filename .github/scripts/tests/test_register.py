"""Tests der Register-Prüfung (A128-O): grüner Fall und je Regel ein roter Fall.

Start: python3 -m unittest discover -s .github/scripts/tests
"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import register  # noqa: E402

RAHMEN = ("<!-- A128-RAHMEN:ANFANG -->\n> **Klasse A, ohne Rückfrage:**\n> 1. Lesen, prüfen,\n>    rechnen.\n"
          "<!-- A128-RAHMEN:ENDE -->\n")


SHA = "a" * 40
ARCHIV = (f"[§2 bis zum Umzug @aaaaaaa](https://github.com/fuxinger/Albumist-Research/blob/{SHA}/GEMEINSAM.md"
          "#2-offene-anfragen-und-widersprüche)")
WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def basis(*zeilen):
    """Alte GEMEINSAM.md mit §2-Tabelle (Spalten wie vor dem Umzug)."""
    tabelle = "\n".join(f"| {' | '.join(z)} |" for z in zeilen)
    return ("# GEMEINSAM\n\n## 2 Offene Anfragen und Widersprüche\n\n| ID | Von → an | Inhalt | Stand | Verweis |\n"
            f"|---|---|---|---|---|\n{tabelle}\n\n## 3 Was läuft\n")


BASIS = basis(("A0", "ChatGPT → Claude", "Alt", "ERLEDIGT (Claude): fertig", "—"))


def anfrage(anfrage_id, von="ChatGPT", an="Claude", stand="OFFEN", weg=None, klasse="A", alt_stand=None):
    zeilen = {"ID": anfrage_id, "Revision": "r1; ersetzt: —", "Von → an": f"{von} → {an}; Lead: {von}",
              "Klasse": klasse,
              "Stand": stand, "Zeit und Basis": "15.12.2026 10:00, main", "Freigabe": "keine nötig (Klasse A)",
              "Frist": "—; Stopp: jederzeit", "Lieferung und Beleg": "—", "Abnahme": "—"}
    for k in (weg or ()):
        zeilen.pop(k)
    kopf = "\n".join(f"{k}: {v}" for k, v in zeilen.items())
    text = f"# {anfrage_id}: Kurzer Titel\n\n```text\n{kopf}\n```\n\nInhalt.\n"
    if alt_stand is not None:  # wie umzug.py (A128-O): Altstand im Wortlaut, dann der Verweis
        text += f"\n## Stand vor dem Umzug\n\n{alt_stand}\n\n## Verweis\n\n—\n"
    return text


def gemeinsam(index="", jetzt="Kurz.", extra="", archiv=ARCHIV):
    return ("# GEMEINSAM\n\n## 0 Jetzt\n\n## 1 Entscheidungen\n\n### 1b Im ChatGPT-Chat gesagt\n\n"
            f"## 2 Offene Anfragen und Widersprüche\n\nText. Alle Zeilen: {archiv}.\n\n"
            f"{register.INDEX_ANFANG}\n{index}\n{register.INDEX_ENDE}\n{extra}\n"
            f"## 3 Was läuft\n\n### 3a App und Claude\n\n**Jetzt:**\n- {jetzt}\n- Früherer Verlauf: x\n\n"
            "### 3b Research und ChatGPT\n\nKurz.\n\n## 4 Feste Fakten\n")


class Pruefung(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.schreibe("AGENTS.md", "# AGENTS\n\n" + RAHMEN)
        self.schreibe("CLAUDE.md", "# CLAUDE\n\n- Text:\n\n" + RAHMEN.replace("> 1. Lesen, prüfen,\n>    rechnen.",
                                                                                    "> 1. Lesen, prüfen, rechnen."))
        self.schreibe("anfragen/offen/A1.md", anfrage("A1"))
        self.schreibe("anfragen/erledigt/A0.md", anfrage("A0", stand="ERLEDIGT (Claude)"))
        self.schreibe("GEMEINSAM.md", gemeinsam())
        self.basis = BASIS
        self.index()

    def tearDown(self):
        self.tmp.cleanup()

    def schreibe(self, pfad, text):
        voll = os.path.join(self.d, pfad)
        os.makedirs(os.path.dirname(voll), exist_ok=True)
        with open(voll, "w", encoding="utf-8") as f:
            f.write(text)

    def lies(self, pfad):
        with open(os.path.join(self.d, pfad), encoding="utf-8") as f:
            return f.read()

    def index(self):
        self.assertEqual(register.main(["index", "--repo", self.d]), 0)

    def lade_basis(self, sha):
        if sha != SHA or self.basis is None:
            raise RuntimeError(f"fatal: invalid object name '{sha}'")
        return self.basis

    def pruefe(self, claude_md="CLAUDE.md"):
        return register.pruefe(self.d, claude_md and os.path.join(self.d, claude_md), lade_basis=self.lade_basis)

    def assertFehler(self, teil):
        fehler, _ = self.pruefe()
        self.assertTrue(any(teil in f for f in fehler), f"„{teil}“ nicht in {fehler}")

    def test_gruen(self):
        self.assertEqual(self.pruefe(), ([], []))
        self.assertIn("| A1 | ChatGPT → Claude | Kurzer Titel | OFFEN | [Datei](anfragen/offen/A1.md) |",
                      self.lies("GEMEINSAM.md"))
        self.assertNotIn("A0", self.lies("GEMEINSAM.md"))

    def test_index_bleibt_lesbar_fuer_den_waechter(self):
        # Der Takt-Wächter liest §2-Zeilen mit ' | ', „→ … Claude“ in Spalte 2 und dem Stand in Spalte 4.
        zeile = next(z for z in self.lies("GEMEINSAM.md").splitlines() if z.startswith("| A1 "))
        c = zeile.split(" | ")
        self.assertTrue(len(c) >= 5 and "→" in c[1] and "Claude" in c[1].split("→")[1] and c[3].startswith("OFFEN"))

    def test_zu_gross(self):
        self.schreibe("GEMEINSAM.md", gemeinsam(extra="x" * 25_000))
        self.index()
        self.assertFehler("höchstens 25.000")

    def test_zeile_in_2_zu_lang(self):
        self.schreibe("GEMEINSAM.md", gemeinsam(extra="| lang | " + "y" * 420 + " |"))
        self.index()
        self.assertFehler("Zeile in §2 hat")

    def test_link_ziele_zaehlen_nicht(self):
        self.schreibe("GEMEINSAM.md", gemeinsam(extra="| a | [b](" + "z" * 450 + ") |"))
        self.index()
        self.assertEqual(self.pruefe()[0], [])

    def test_jetzt_zu_lang(self):
        self.schreibe("GEMEINSAM.md", gemeinsam(jetzt="w" * 1_600))
        self.index()
        self.assertFehler("3a „Jetzt“")

    def test_kopf_unvollstaendig(self):
        self.schreibe("anfragen/offen/A2.md", anfrage("A2", weg=("Abnahme",)))
        self.index()
        self.assertFehler("Feld fehlt oder leer: Abnahme")

    def test_stand_ungueltig(self):
        self.schreibe("anfragen/offen/A2.md", anfrage("A2", stand="offen"))
        self.index()
        self.assertFehler("Stand ungültig")

    def test_erledigt_noch_offen(self):
        self.schreibe("anfragen/offen/A2.md", anfrage("A2", stand="ERLEDIGT (Claude)"))
        self.index()
        self.assertFehler("gehört nach anfragen/erledigt/")

    def test_offen_im_erledigt_ordner(self):
        self.schreibe("anfragen/erledigt/A3.md", anfrage("A3", stand="WIDERSPRUCH (ChatGPT)"))
        self.index()
        self.assertFehler("gehört nach anfragen/offen/")

    def test_id_doppelt_und_dateiname(self):
        self.schreibe("anfragen/offen/A1-kopie.md", anfrage("A1"))
        self.index()
        self.assertFehler("ID doppelt")
        self.assertFehler("Dateiname passt nicht")

    def test_seite_ungueltig(self):
        self.schreibe("anfragen/offen/A2.md", anfrage("A2", an="Gemini"))
        self.index()
        self.assertFehler("„Von → an“ ungültig")

    def test_uebersicht_veraltet(self):
        self.schreibe("anfragen/offen/A2.md", anfrage("A2"))
        self.assertFehler("Übersicht in §2 ist veraltet")

    def test_rahmen_verschieden(self):
        self.schreibe("CLAUDE.md", RAHMEN.replace("rechnen", "rechnen, starten"))
        self.assertFehler("Rahmen in AGENTS.md und docs/CHATGPT.md (App-Repo) verschieden")

    def test_rahmen_fehlt_in_claude_md(self):
        self.schreibe("CLAUDE.md", "# CLAUDE\n")
        self.assertFehler("docs/CHATGPT.md im App-Repo hat keinen Rahmen")

    def test_ohne_netz_nur_hinweis(self):
        fehler, hinweise = self.pruefe(claude_md=None)
        self.assertEqual(fehler, [])
        self.assertTrue(any("ohne Netz" in h for h in hinweise))

    def test_planungsgrenze_nur_hinweis(self):
        for n in range(2, 6):
            self.schreibe(f"anfragen/offen/A{n}.md", anfrage(f"A{n}"))
        self.index()
        fehler, hinweise = self.pruefe()
        self.assertEqual(fehler, [])
        self.assertTrue(any("5 Anfragen ChatGPT → Claude" in h for h in hinweise))

    def test_index_kurz_und_statuswort_vorn(self):
        self.schreibe("anfragen/offen/A2.md", anfrage("A2", stand="ÜBERNOMMEN (ChatGPT): " + "lang " * 40).replace(
            "Kurzer Titel", "Ein sehr langer Titel " * 5))
        self.index()
        zeile = next(z for z in self.lies("GEMEINSAM.md").splitlines() if z.startswith("| A2 "))
        c = zeile.split(" | ")
        self.assertTrue(c[3].startswith("ÜBERNOMMEN") and len(c[2]) <= register.INDEX_INHALT
                        and len(c[3]) <= register.INDEX_STAND, zeile)

    # Umzug A128-O (ChatGPT §16): jede damals nicht abgeschlossene Zeile der gepinnten Basis existiert als Datei
    def test_umzug_uebernommen_ohne_datei(self):
        self.basis = basis(("A5", "Claude → ChatGPT", "Takt", "ÜBERNOMMEN teilweise: 11/11", "—"))
        self.assertFehler("Anfrage A5 (Basis @aaaaaaa: ÜBERNOMMEN) fehlt als Datei")

    def test_umzug_vollstaendig_gruen(self):
        self.basis = basis(("A5", "Claude → ChatGPT", "Takt", "ÜBERNOMMEN teilweise: 11/11", "—"),
                           ("FF1 / Z190", "ChatGPT → Claude", "Fall", "von Claude bestätigt", "—"),
                           ("W9", "Widerspruch", "Zonen", "offen bei Fuchs", "—"),
                           ("A0", "ChatGPT → Claude", "Alt", "ERLEDIGT (Claude): fertig", "—"),
                           ("A4", "ChatGPT → Claude", "Alt", "ERSETZT (Claude): durch A5", "—"))
        self.schreibe("anfragen/offen/A5.md", anfrage("A5", von="Claude", an="ChatGPT",
                                                      stand="ÜBERNOMMEN teilweise: 11/11",
                                                      klasse="— (vor A128-R entstanden)",
                                                      alt_stand="ÜBERNOMMEN teilweise: 11/11"))
        self.schreibe("anfragen/erledigt/FF1.md", anfrage("FF1", stand="ERLEDIGT (Claude): #127",
                                                          alt_stand="von Claude bestätigt"))
        self.schreibe("anfragen/offen/W9.md", anfrage("W9", von="beide", an="Fuchs", stand="OFFEN: bei Fuchs",
                                                      alt_stand="offen bei Fuchs"))
        self.index()
        self.assertEqual(self.pruefe()[0], [])

    def test_umzug_altstand_veraendert(self):
        self.basis = basis(("A5", "Claude → ChatGPT", "Takt", "ÜBERNOMMEN teilweise: 11/11", "—"))
        self.schreibe("anfragen/offen/A5.md", anfrage("A5", von="Claude", an="ChatGPT", stand="ERLEDIGT (Claude)",
                                                      alt_stand="ERLEDIGT (Claude): geschönt"))
        self.index()
        self.assertFehler("weicht vom Wortlaut der Basis @aaaaaaa ab")

    def test_umzug_altstand_fehlt(self):
        self.basis = basis(("A1", "ChatGPT → Claude", "Neu", "REGISTRIERT (Claude)", "—"))
        self.assertFehler("anfragen/offen/A1.md: Abschnitt „Stand vor dem Umzug“ fehlt")

    def test_umzug_richtung_veraendert(self):
        self.basis = basis(("A5", "ChatGPT → Original-Claude", "Takt", "ÜBERNOMMEN (Claude)", "—"))
        self.schreibe("anfragen/offen/A5.md", anfrage("A5", von="ChatGPT", an="Claude", stand="ÜBERNOMMEN (Claude)",
                                                      alt_stand="ÜBERNOMMEN (Claude)"))
        self.index()
        self.assertFehler("„Von → an“ ist ChatGPT → Claude, in der Basis ChatGPT → Original-Claude")

    def test_umzug_ohne_archiv_link(self):
        self.schreibe("GEMEINSAM.md", gemeinsam(archiv="(Link fehlt)"))
        self.index()
        self.assertFehler("Archiv-Link „§2 bis zum Umzug @…“ fehlt")

    def test_umzug_basis_nicht_lesbar_ist_rot(self):
        self.basis = None
        self.assertFehler("Basis des Umzugs @aaaaaaa nicht lesbar (fatal: invalid object name")

    def test_altfelder_nur_bei_umgezogenen_anfragen(self):
        self.schreibe("anfragen/offen/A2.md", anfrage("A2", an="Original-Claude", klasse="— (vor A128-R entstanden)"))
        self.index()
        self.assertFehler("A2.md: „Von → an“ ungültig")
        self.assertFehler("A2.md: Klasse muss A oder B sein")
        self.schreibe("anfragen/offen/A2.md", anfrage("A2", an="Original-Claude", klasse="— (vor A128-R entstanden)",
                                                      alt_stand="ÜBERNOMMEN (Claude)"))
        fehler, _ = self.pruefe()
        self.assertFalse([f for f in fehler if "A2.md" in f], fehler)

    def test_index_ohne_markierungen(self):
        self.schreibe("GEMEINSAM.md", gemeinsam().replace(register.INDEX_ENDE, ""))
        self.assertEqual(register.main(["index", "--repo", self.d]), 1)
        self.assertFehler("Übersicht fehlt")


class EchterUmzug(unittest.TestCase):
    """Echtlauf gegen die gepinnte Basis im Git-Verlauf dieses Repos (Ablauf: fetch-depth 0)."""

    def test_alle_offenen_basis_zeilen_sind_dateien(self):
        r = subprocess.run(["git", "-C", WURZEL, "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "true", "kein Git-Verlauf: Echtlauf nicht möglich (fail-closed)")
        gemeinsam = register.lies(os.path.join(WURZEL, "GEMEINSAM.md"))
        anfragen = register.alle_anfragen(WURZEL)
        fehler = register.pruefe_umzug(gemeinsam, anfragen, lambda sha: register.basis_aus_git(WURZEL, sha))
        self.assertEqual(fehler, [])
        self.assertTrue(all(not a.fehler for a in anfragen), [(a.pfad, a.fehler) for a in anfragen if a.fehler])


if __name__ == "__main__":
    unittest.main()
