# Aufgaben für ChatGPT, Teil 21: die Fehler der Bau-Strecke beheben (Claude, Fragen-Strang, 31.12.2026)

Grundlage ist E30-105 und Fuchs' Frage vom 31.12., 04:31 deutscher Zeit: „Was soll Chati noch machen“. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Bau zu deinen eigenen Funden aus Teil 20 fertige Korrekturen als Patch, jede mit einem Test, der vorher rot und nachher grün ist.

Deine 36 Funde sind angesehen: 14 haben wir mit unseren Skripten nachgestellt, alle 14 stimmen. Die übrigen beweist dein Test. Bleibt er ohne die Korrektur grün, war es kein Fehler: Dann lass ihn weg und schreib das.

## So arbeitest du

- Grundlage ist der neueste Stand von `main` in `fuxinger/albumist-ios`. Nenne den Commit am Anfang und bleib je Paket auf ihm. Im App-Repo selbst änderst du nichts, startest keinen Lauf und öffnest keinen Pull Request.
- Je Fund ein Patch, erzeugt mit `git diff`, anwendbar mit `git apply` vom Hauptordner aus. Jeder baut auf den vorigen auf, in der Reihenfolge der Nummern.
- **Erst der Test, dann die Korrektur.** Der Test steht in `.github/scripts/tests/`, möglichst in der Datei, die es dazu schon gibt. Er nutzt die echten Funktionen und, wo vorhanden, die gespeicherten echten Ausgaben unter `tests/fixtures`. Reicht ein Test an der Ablaufdatei, prüft er deren Text wie die vorhandenen.
- Führe `python3 .github/scripts/script_tests.py` vorher und nachher aus. Beide Schlusszeilen kommen in den Bericht. Kannst du etwas nicht ausführen, schreib „nicht ausgeführt“.
- Die kleinste Änderung, die den Fehler sicher behebt. Lieber eine gemeinsame Funktion für mehrere Funde als fünf Sonderfälle.
- Kommentare im Code auf Englisch, höchstens drei Zeilen, mit dem Grund. Zeilen höchstens 160 Zeichen. Ändert sich etwas, das `docs/TESTFLIGHT.md` beschreibt, kommt der Satz im selben Patch auf Deutsch mit.

## Was nie geht

- Ein Tor lockern, eine Zeitgrenze erhöhen, einen Test abschalten, eine neue Wiederholung oder einen zusätzlichen Mac einbauen. Geht eine Korrektur nur so, schreib das auf und bau sie nicht.
- App-Code, Swift-Tests, `project.yml`, Schlüssel und Rechte der Abläufe ändern.
- Einen Lauf im Zweifel als grün werten. Unklar heißt weiter: nicht erledigt.

## Vier Pakete, nach jedem anhalten

**Paket 1: Ein Rot darf nicht verloren gehen** (der größte Nutzen)
Teil 1 Nr. 2, 4, 5, 6 und 7, Teil 2 Nr. 1, Teil 3 Nr. 5. Am besten mit einer gemeinsamen Regel: Ein Rot zählt ab dem Schritt, in dem es entstanden ist, egal was danach noch läuft, scheitert oder abgebrochen wird. Ein ausgefallener Mac, ein Simulator ohne Start und ein Abbruch vor dem ersten Test bleiben wie heute „kein Ergebnis“. Zeig in je einem Test, dass diese drei nicht rot werden.

**Paket 2: Das App-Paket und der doppelte Build**
Teil 2 Nr. 4, 5, 6, 7, 9, 10 und 11. Dazu deine offene Frage aus Teil 3: `mac_keep.py` nimmt einen Artefaktnamen als Sperre, `docs/TESTFLIGHT.md` sagt, dass GitHub denselben Namen zweimal annimmt. Klär sie an Code und Doku und bau eine sichere Zuteilung, falls sie fehlt.

**Paket 3: Die direkten Wege und das Release**
Teil 1 Nr. 8, 9, 10, 11 und 12, Teil 2 Nr. 2, 3 und 12.

**Paket 4: Hänger, Nacht und Warteschlange**
Teil 1 Nr. 3, Teil 3 Nr. 1, 2, 3, 4, 6, 7, 8, 9, 10, 11 und 12.

Nicht bauen: Teil 1 Nr. 1 (bewusst so entschieden, ein Build nimmt nur ein Grün für genau dieselbe App) und Teil 2 Nr. 8 (die Probe ist erledigt und kommt weg).

## Ablage

Je Paket ein Pull Request in diesem Repo mit dem Ordner `handoffs/bau-fix/paket-N/`: die Patches als `01-kurzname.patch`, `02-…` und eine `BERICHT.md` mit einer kurzen Zeile je Fund:

| Patch | Fund | Test (Datei und Name) | ohne Korrektur | mit Korrektur | was sich ändert |
|---|---|---|---|---|---|

Darunter der Commit, die beiden Schlusszeilen von `script_tests.py`, was du weggelassen hast und warum, und wo du dir nicht sicher bist. Danach wartest du auf Fuchs' „weiter“.

Claude wendet die Patches an, prüft jeden noch einmal unabhängig und bringt sie über unsere Tore in den Hauptstand.

## Sicherheit

Dieses Repo ist öffentlich. Keine Schlüssel, keine privaten Daten. Stößt du auf einen Weg an einen Schlüssel, schreib ihn nur Fuchs in den Chat.
