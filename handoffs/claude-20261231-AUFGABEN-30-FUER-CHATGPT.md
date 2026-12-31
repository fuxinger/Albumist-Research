# Aufgaben für ChatGPT, Teil 30: Welche Fehler würden unsere Tests nicht merken? (Claude, Fragen-Strang, 31.12.2026)

Grundlage ist E30-105 und Fuchs' Satz vom 31.12., 07:43 deutscher Zeit: „Dann mach einfach mehrere Teile“. Nichts hier ist eine Freigabe.

**Auftrag in einem Satz:** Finde kleine, glaubhafte Fehler, die jemand morgen in den Code einbauen könnte und bei denen trotzdem alle Tests grün blieben, und schreib für jeden den fehlenden Test.

Repo `fuxinger/albumist-ios`, neuester Stand von `main`, nur lesen. Nenne den Commit. Lies zuerst `CLAUDE.md`, `docs/CODEMAP.md` und `docs/TEST_COVERAGE_MAP.txt`.

## Wo gesucht wird, das Wichtigste zuerst

1. Alben anlegen, ergänzen, umbenennen, zurücknehmen; der Abgleich mit Alben, die der Nutzer selbst geändert hat; der Neustart mitten in einem Vorgang.
2. Welche Fotos in welches Album kommen; Reisen, Zuhause, regelmäßige Orte.
3. Kauf und Wiederherstellen.
4. Zählung und Fortschritt: Pause, Abbruch, zweiter Lauf direkt danach.

## So geht es

- Nimm eine Regel, denk dir den kleinsten echten Fehler aus (Vergleich um eins daneben, vertauschte Reihenfolge, vergessener Fall, `try?` statt Fehler, Filter an der falschen Stelle) und such den Test, der rot würde. Findest du ihn, zählt der Fall nicht.
- Findest du keinen, beschreib in vier Sätzen: Datei und Zeile, der eingebaute Fehler, was der Nutzer davon hätte, welche Tests in der Nähe liegen und warum sie es nicht merken.
- Schreib dazu den fehlenden Test als vollständige Swift-Funktion, so dass er auf Linux läuft (`Tests/Albumist…Tests`), mit den Helfern, die es dort schon gibt. Schreib „nicht übersetzt“, wenn dir Swift fehlt.
- Höchstens 30 Fälle, nach dem Schaden für den Nutzer sortiert: zuerst falsche oder fehlende Fotos in einem Album und ein Rückgängig, das nicht alles zurücknimmt. Reine Anzeigen nur, wenn sie eine falsche Zahl zeigen.
- Findest du in einem Bereich nichts, schreib das. Das ist ein gutes Ergebnis.

## Ablage

Ein Pull Request in diesem Repo mit `handoffs/chatgpt-TESTLUECKEN-1.md` und dem Ordner `handoffs/testluecken/` mit den Testdateien. Claude baut jeden Fehler ein, lässt die Tests laufen und übernimmt nur Tests, die wirklich rot werden.
