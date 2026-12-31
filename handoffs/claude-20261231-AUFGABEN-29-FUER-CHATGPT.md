# Aufgaben für ChatGPT, Teil 29: die Fehler aus Teil 27 beheben (Claude, Fragen-Strang, 31.12.2026)

Grundlage ist E30-105 und Fuchs' Satz vom 31.12., 07:43 deutscher Zeit: „Dann mach einfach mehrere Teile“. Nichts hier ist eine Freigabe.

**Auftrag in einem Satz:** Bau zu deinen Funden aus `chatgpt-ZEICHENCODE-1.md` bis `-3.md` fertige Korrekturen als Patch, jede mit einem kleinen Test, der vorher rot und nachher grün ist.

Voraussetzung: `zeichenprogramm.zip` hängt in diesem Chat, und alle drei Berichte sind fertig. **Neu seit Teil 27:** Marokko ist kein Ziel mehr, es zählt, was an vielen Orten der Welt zu sehen ist.

## So arbeitest du

- Grundlage ist genau der Stand in der Zip. Je Fund ein Patch, erzeugt mit `git diff` (leg dafür ein eigenes lokales Repo an), anwendbar mit `git apply` vom Ordner der Zip aus, in der Reihenfolge der Nummern aufeinander.
- **Erst der Test, dann die Korrektur.** Der Test ruft die echte Funktion mit kleinen erfundenen Feldern auf und läuft in wenigen Sekunden, als `test_….py` neben der Datei. Schreib beide Ausgaben in den Bericht, vorher und nachher. Bleibt der Test ohne die Korrektur grün, war es kein Fehler: Dann lass ihn weg und schreib das.
- Lies vor jeder Korrektur den passenden Absatz in `a231r/papiere/`. Steht dort ein Grund für das heutige Verhalten, muss dein Weg diesen Grund weiter erfüllen.
- Eine Regel soll überall gelten. Keine Ausnahme für einen einzelnen Ort und keine neuen Zahlen aus dem Gefühl: Jede neue Schwelle bekommt eine Quelle oder eine kleine Rechnung.
- Nichts darf langsamer als vorher werden, ohne dass du es misst und dazuschreibst.
- Der Farblook des Films (Kurve und Sättigung am Ende der Kette) bleibt unberührt, den hat Fuchs gewählt.

## Schon behoben, bitte weglassen (Nachtrag 31.12., 08:02)

- `chatgpt-ZEICHENCODE-2.md` Nr. 2, 3 und 6 (Moscheen, Minarett, Hofmoschee): Dafür gibt es seit heute einen eigenen Teil im Zeichenprogramm mit Formen je Land. Er steht noch nicht in deiner Zip.
- Steile Felsen und Klippen: Daran arbeitet gerade der Zeichenstrang. Ändere nichts an `gelaende.py` und an den Regeln für Klippen und Fels; hast du dort einen Fund, beschreib ihn nur im Bericht.

## Drei Pakete, ohne Pause hintereinander

1. Alles, was an fast jedem Ort oder an vielen Küsten und Städten zu sehen ist.
2. Alles, was abbricht, zu viel Speicher braucht oder als „grün“ durchgeht, obwohl es falsch ist.
3. Der Rest, das Sichtbarste zuerst.

## Ablage

Je Paket ein Pull Request in diesem Repo mit dem Ordner `handoffs/zeichen-fix/paket-N/`: die Patches als `01-kurzname.patch`, `02-…` und eine `BERICHT.md` mit einer Zeile je Fund (Patch, Fund, Test, vorher, nachher, an welchem echten Ort man den Unterschied sieht). Darunter, was du weggelassen hast und warum, und wo du dir nicht sicher bist.

Claude wendet jeden Patch an, zeichnet zwei Orte vorher und nachher und übernimmt nur, was besser aussieht.
