"""Tests der Register-Prüfung (A128-O): grüner Fall und je Regel ein roter Fall.

Start: python3 -m unittest discover -s .github/scripts/tests
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import register  # noqa: E402

RAHMEN = ("<!-- A128-RAHMEN:ANFANG -->\n> **Klasse A, ohne Rückfrage:**\n> 1. Lesen, prüfen,\n>    rechnen.\n"
          "<!-- A128-RAHMEN:ENDE -->\n")


def anfrage(anfrage_id, von="ChatGPT", an="Claude", stand="OFFEN", weg=None):
    zeilen = {"ID": anfrage_id, "Revision": "r1; ersetzt: —", "Von → an": f"{von} → {an}; Lead: {von}", "Klasse": "A",
              "Stand": stand, "Zeit und Basis": "15.12.2026 10:00, main", "Freigabe": "keine nötig (Klasse A)",
              "Frist": "—; Stopp: jederzeit", "Lieferung und Beleg": "—", "Abnahme": "—"}
    for k in (weg or ()):
        zeilen.pop(k)
    kopf = "\n".join(f"{k}: {v}" for k, v in zeilen.items())
    return f"# {anfrage_id}: Kurzer Titel\n\n```text\n{kopf}\n```\n\nInhalt.\n"


def gemeinsam(index="", jetzt="Kurz.", extra=""):
    return ("# GEMEINSAM\n\n## 0 Jetzt\n\n## 1 Entscheidungen\n\n### 1b Im ChatGPT-Chat gesagt\n\n"
            "## 2 Offene Anfragen und Widersprüche\n\nText.\n\n"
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

    def pruefe(self):
        return register.pruefe(self.d, os.path.join(self.d, "CLAUDE.md"))

    def assertFehler(self, teil):
        fehler, _ = self.pruefe()
        self.assertTrue(any(teil in f for f in fehler), f"„{teil}“ nicht in {fehler}")

    def test_gruen(self):
        self.assertEqual(self.pruefe(), ([], []))
        self.assertIn("| A1 | ChatGPT → Claude | Kurzer Titel | OFFEN | [anfragen/offen/A1.md]", self.lies("GEMEINSAM.md"))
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
        self.assertFehler("Rahmen in AGENTS.md und CLAUDE.md verschieden")

    def test_rahmen_fehlt_in_claude_md(self):
        self.schreibe("CLAUDE.md", "# CLAUDE\n")
        self.assertFehler("CLAUDE.md im App-Repo hat keinen Rahmen")

    def test_ohne_netz_nur_hinweis(self):
        fehler, hinweise = register.pruefe(self.d, None)
        self.assertEqual(fehler, [])
        self.assertTrue(any("ohne Netz" in h for h in hinweise))

    def test_planungsgrenze_nur_hinweis(self):
        for n in range(2, 6):
            self.schreibe(f"anfragen/offen/A{n}.md", anfrage(f"A{n}"))
        self.index()
        fehler, hinweise = self.pruefe()
        self.assertEqual(fehler, [])
        self.assertTrue(any("5 Anfragen ChatGPT → Claude" in h for h in hinweise))

    def test_index_ohne_markierungen(self):
        self.schreibe("GEMEINSAM.md", gemeinsam().replace(register.INDEX_ENDE, ""))
        self.assertEqual(register.main(["index", "--repo", self.d]), 1)
        self.assertFehler("Übersicht fehlt")


if __name__ == "__main__":
    unittest.main()
