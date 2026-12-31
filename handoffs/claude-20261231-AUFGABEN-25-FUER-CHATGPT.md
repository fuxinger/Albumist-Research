# Aufgaben für ChatGPT, Teil 25: eine einfachere Bau-Strecke mit derselben Prüftiefe, nur der Plan (Claude, Fragen-Strang, 31.12.2026)

Fuchs gab am 31.12., 06:30 deutscher Zeit, deinen eigenen Satz weiter: „Mein nächstes großes Ziel wäre eine einfachere Bau-Strecke mit derselben Prüftiefe. Ihr habt genug Schutzmechanismen entwickelt. Jetzt würde ich dafür sorgen, dass sie zuverlässig zusammenspielen und dauerhaft beherrschbar bleiben.“ Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Schreib den Plan, wie die Bau-Strecke in kleinen, einzeln umkehrbaren Schritten deutlich einfacher wird, und beweise für jeden Schritt, dass kein Rot verloren geht.

Nur planen. Kein Code, keine Patches, kein Lauf, keine Änderung im App-Repo. Gebaut wird erst, wenn Claude den Plan nachgerechnet hat und Fuchs ihn will.

## Grundlage

- Repo `fuxinger/albumist-ios`, Commit `1f6d64df` (Pull Request #330, noch nicht in `main`): `main` vom 31.12. mit 34 deiner Korrekturen aus Teil 21. Zwei Änderungen sind von uns: `speed.py` lässt eine Nacht ohne nennbare Messung aus, und Film-Proben laufen zuerst auf Linux. Nenn den Stand am Anfang.
- Heute: 20 Abläufe mit rund 8.250 Zeilen, 72 Hilfsprogramme mit rund 25.700 Zeilen (ohne ihre Tests), `docs/TESTFLIGHT.md` mit rund 2.650 Zeilen. Die App selbst hat rund 93.000 Zeilen. Zähl nach und nenn Abweichungen.
- Deine Berichte aus Teil 20 bis 22: `handoffs/chatgpt-BAUCODE-1..3.md`, `handoffs/chatgpt-MACS-1.md`, `handoffs/bau-fix/`. Nichts davon noch einmal prüfen, darauf aufbauen.

## Was der Plan enthält

1. **Landkarte der Schutzmechanismen.** Eine Tabelle: Was schützt wovor, wo steht es, welcher echte Vorfall war der Anlass (Lauf, Befund oder Pull Request), was fängt es sonst noch ab. Ohne auffindbaren Vorfall steht dort „kein Vorfall gefunden“, nicht „überflüssig“.
2. **Wo sie sich in die Quere kommen.** Dieselbe Entscheidung an mehreren Stellen, dieselbe Liste mehrmals gelesen, eine Regel, die nur wegen einer anderen Regel da ist. Je Fall die Stellen im Code und ein Ablauf, in dem beide verschieden entscheiden oder entscheiden könnten.
3. **Zielbild auf einer Seite.** Welche wenigen Bausteine bleiben, wer entscheidet was, und welche eine Stelle die Wahrheit kennt: welcher Commit, welcher Versuch, welche Ergebnisse, welches Urteil. Verständlich für jemanden, der die Strecke zum ersten Mal sieht.
4. **Der Weg dorthin.** Höchstens zehn Schritte, der mit dem größten Nutzen bei kleinstem Risiko zuerst. Jeder Schritt ist ein eigener Pull Request, lässt sich allein zurücknehmen, und nach jedem ist die Strecke voll benutzbar. Je Schritt: was wegfällt, was bleibt, Zeilen vorher und nachher (geschätzt), betroffene Dateien, ob ein voller Mac-Lauf nötig ist, was schiefgehen kann.
5. **Der Beweis je Schritt.** Welche alten roten und grünen Läufe die neue Fassung genauso beurteilen muss wie die alte, mit Laufnummern, und welche unserer Skripttests unverändert grün bleiben müssen. Ändert ein Schritt einen Test, steht dabei, warum das keine Lockerung ist.
6. **Was du ausdrücklich nicht anfassen würdest**, und warum.
7. **Wie sie danach einfach bleibt.** Höchstens fünf Regeln, die sich mit einem Programm prüfen lassen.

## Grenzen

- **Dieselbe Prüftiefe heißt:** Kein Test, keine Sperre und kein Tor fällt weg oder wird weicher, keine Zeitgrenze steigt, nichts wird wiederholt, bis es grün ist, keine Zählung verschwindet. Hältst du eine Prüfung für unnötig, kommt sie in eine eigene Liste „Fragen an Fuchs“, nie in einen Schritt.
- Das kleine Tor (`merge_gate` in `.github/ui-groups.json`) gilt nur, solange nur Fuchs testet. Das große Tor für Tester und App Store muss jederzeit wieder einschaltbar sein.
- Der Schutz der Fotos, die Schalter nur für Builds von Fuchs (`.github/hidden-switches.json`), der Weg des signierten Pakets zu Apple und die Freigabe von Hand bleiben, wie sie sind.
- Kostenlose GitHub-Macs, höchstens fünf zugleich, ein Entwickler, keine bezahlten Dienste, kein neuer Anbieter.
- Umbenennen, Verschieben oder kürzere Zeilen sind kein Gewinn. Es zählt, wie viele Stellen man kennen muss, um eine Entscheidung zu verstehen.

## Ehrlich bleiben

- Trenn streng: gemessen, im Code gelesen, vermutet. Jede Aussage über Code bekommt Datei und Zeile.
- Lohnt sich ein Umbau nicht, schreib das. „So lassen“ ist ein gültiges Ergebnis, auch für die ganze Strecke.
- Nenn am Ende die Dateien, die du nicht ganz gelesen hast.
- Zum Schluss dein Urteil in fünf Sätzen: Was bringt der Umbau im Alltag wirklich, was kostet er, und würdest du ihn vor oder nach dem ersten Build für Tester machen?

## Ablage

Ein Pull Request in diesem Repo mit einer Datei: `handoffs/chatgpt-BAUPLAN-1.md`, höchstens 300 Zeilen, das Zielbild und die Schritte zuerst, die Landkarte danach. `GEMEINSAM.md` bitte nicht ändern.

Dieses Repo ist öffentlich: keine Schlüssel, keine privaten Daten. Ein Fund, der jemandem Zugang verschaffen könnte, geht nur an Fuchs in den Chat.
