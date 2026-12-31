# Aufgaben für ChatGPT, Teil 28: die Fehler aus Teil 24 beheben (Claude, Fragen-Strang, 31.12.2026)

Grundlage ist E30-105 und Fuchs' Satz vom 31.12., 07:43 deutscher Zeit: „Dann mach einfach mehrere Teile“. Nichts hier ist eine Freigabe.

**Auftrag in einem Satz:** Bau zu deinen Funden aus `chatgpt-APPCODE-1.md` bis `-3.md` fertige Korrekturen als Patch, jede mit einem Test, der ohne sie rot wäre.

Teil 1 und 2 sind angesehen: 20 von 23 Funden stimmen sicher. Nr. 9, 10 und 11 aus Teil 2 haben wir nur gelesen, dort entscheidet der Test. Bleibt er ohne die Korrektur grün, war es kein Fehler: Dann lass ihn weg und schreib das.

## So arbeitest du

- Grundlage ist der Kopf von PR 329 in `fuxinger/albumist-ios` (Commit `bfcb97e2`, die Alltags-Fehler sind dort schon behoben), er kommt heute in den Hauptstand. Ist er schon zusammengeführt, nimm den neuesten Stand von `main`. Nenne den Commit am Anfang und bleib je Paket auf ihm. Im App-Repo änderst du nichts, öffnest dort nichts und startest keinen Lauf. Lies zuerst dessen `CLAUDE.md` und `docs/CODEMAP.md`.
- Ist ein Fund auf diesem Stand schon behoben, schreib nur eine Zeile dazu. Teil 24.1 Nr. 12 ist in Arbeit, den lässt du weg.
- Je Fund ein Patch, erzeugt mit `git diff`, anwendbar mit `git apply` vom Hauptordner aus, in der Reihenfolge der Nummern aufeinander.
- **Erst der Test, dann die Korrektur.** Der Test steht dort, wo er auf Linux läuft (`Tests/AlbumistCoreTests`, `Tests/AlbumistStoreTests`, `Tests/AlbumistEngineTests`), möglichst in einer vorhandenen Datei, und nutzt die echten Funktionen. Steckt die Entscheidung im App-Teil (`App/`), zieh sie als kleine Funktion nach `Sources/` und teste sie dort.
- Swift fehlt dir vielleicht. Dann schreib „nicht übersetzt“ dazu und lies die benutzten Schnittstellen besonders genau nach: Namen, Parameter, `async`, `throws`, Sichtbarkeit. Claude übersetzt und führt aus.
- Die kleinste Änderung, die den Fehler sicher behebt. Kommentare auf Englisch, höchstens drei Zeilen, mit dem Grund. Zeilen höchstens 160 Zeichen.
- Neue oder geänderte Sätze der App: Deutsch und Englisch, kurz und ohne Fachwort. Nenn sie alle in der `BERICHT.md`, Fuchs sieht sie vorher.

## Was nie geht

- Originalfotos löschen oder ändern, Alben ohne Tipp des Nutzers ändern, einen Schritt als erledigt zählen, bei dem unklar ist, ob er geklappt hat.
- Etwas senden, das heute nicht gesendet wird. Im Zweifel bleibt eine Datenschutz-Wahl auf „aus“.
- Einen Test abschalten oder lockern, eine Wartezeit erhöhen, das Format der Datenbank oder der Sicherung ändern. Geht eine Korrektur nur so, schreib das auf und bau sie nicht.

## Drei Pakete, ohne Pause hintereinander

1. **Was im Alltag vorkommt und die Datenschutz-Wahl:** Teil 1 Nr. 1 bis 4, Teil 2 Nr. 1 bis 6.
2. **Alben und Verlauf:** Teil 2 Nr. 7 bis 11. Hier zusätzlich je Fund ein Test, dass ein fremdes Album mit gleichem Namen unberührt bleibt.
3. **Kauf und der Rest:** alle bestätigten Funde aus Teil 3, dann Teil 1 Nr. 5 bis 11. Funde, die jemandem Zugang verschaffen könnten, gehören nicht hierher, sondern zu Fuchs in den Chat.

## Ablage

Je Paket ein Pull Request in diesem Repo mit dem Ordner `handoffs/app-fix/paket-N/`: die Patches als `01-kurzname.patch`, `02-…` und eine `BERICHT.md` mit einer Zeile je Fund (Patch, Fund, Test mit Datei und Name, was sich für den Nutzer ändert, übersetzt ja oder nein), darunter der Commit, was du weggelassen hast und warum, und wo du dir nicht sicher bist.

Claude wendet jeden Patch an, prüft ihn und bringt ihn über unsere Tore in den Hauptstand, nach dem Film.
