# Aufgaben für ChatGPT, Teil 20: die Bau-Strecke prüfen (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 03:19 deutscher Zeit, im Claude-Kanal: „Die baustrecken könnte ich noch prüfen lassen auf master Niveau“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Finde die Stellen, an denen die Bau-Strecke von Albumist ein Rot als Grün durchlässt, Mac-Zeit verschwendet oder einen Build unnötig aufhält, und belege jede an einem durchgespielten Ablauf.

Nur lesen. Im App-Repo nichts ändern, keinen Lauf starten, abbrechen oder wiederholen.

## Grundlage

- Repo `fuxinger/albumist-ios`, Commit `b7052d9c` (main, 31.12.2026, 02:00). Bleib in allen drei Teilen auf diesem Stand und nenne ihn am Anfang.
- Zuerst lesen: `CLAUDE.md`, dann in `docs/TESTFLIGHT.md` die Abschnitte „Kleines Tor, solange nur Fuchs testet“, „Erlaubte Wiederholungen“, „Nur melden, gezählt“, „Ein Mac reicht“ und „Wie GitHub die Macs vergibt“. Vieles, was seltsam aussieht, ist dort begründet.
- Die Skripte haben eigene Tests: `python3 .github/scripts/script_tests.py`, einzeln `python3 -m unittest discover -s .github/scripts/tests -p test_NAME.py`. Sie laufen auf Linux ohne Mac. Kannst du Code ausführen, stell einen Fund damit nach; dann zählt er doppelt.
- Zeiten echter Läufe stehen öffentlich bei GitHub (`/repos/fuxinger/albumist-ios/actions/runs`, darin `jobs`). Protokolle brauchen eine Anmeldung. Kommst du nicht hin, schreib das und rate nicht.

## Drei Teile, nach jedem anhalten

**Teil 1: Was entscheidet, ob etwas nach main darf?** Rund 12.500 Zeilen.
Abläufe `ui.yml`, `ci.yml`, `changes.yml`, `code-checks.yml`. Skripte `ui_tests`, `ui_evidence`, `ui_groups`, `ci_gate`, `linux_gate`, `changes`, `app_right`, `test_summary`, `tests_ran`, `mac_needed`, `only_testing`, `flaky_history`, `earlier_attempts`, `time_limit_rule`. Dazu die Listen `.github/ui-groups.json`, `ui-report-only.json`, `ui-evidence-unreadable.json`, `hang-gate.json`.
Leitfrage: Gibt es einen Weg, auf dem „UI verdict (full)“ grün wird, obwohl ein Test rot war, nie lief, abgebrochen wurde oder zu einem anderen Stand gehört?

**Teil 2: Bauen, Signieren, Hochladen.** Rund 6.700 Zeilen.
Abläufe `testflight.yml`, `linux-upload.yml`, `daily-build.yml`, `build-after-merge.yml`, `release.yml`. Skripte `linux_upload`, `owner_gate`, `owner_build`, `fast_gate`, `archive_source`, `archive_early`, `archive_check`, `unsigned_archive`, `ios_signature`, `hidden_switches`, `upload_approval`, `upload_mac`, `wait_build`, `keychain_proof`, `daily_build`, `toolchain`, `testflight_notes`.
Leitfragen: Kann etwas anderes bei Apple landen als das, was geprüft wurde? Kann ein Build für Tester einen Schalter enthalten, der nur in den Build von Fuchs gehört? Kann ein Upload als gelungen gelten, ohne dass Apple ihn hat, oder doppelt laufen?

**Teil 3: Nacht, Warteschlange, Wiederholungen und Tempo.** Rund 7.600 Zeilen.
Abläufe `nightly.yml`, `conductor.yml`, `ui-requeue.yml`, `ui-supersede.yml`, `sanitize.yml`, `ui-stress.yml`, `kennzahl.yml`, `codeql.yml`, `mac-proof.yml`. Skripte `conductor`, `mac_queue`, `mac_waits`, `mac_keep`, `mac_places`, `requeue_no_runner`, `ui_replace`, `ui_supersede`, `core_cache`, `core_parts`, `kennzahl`, `standstill`, `speed`, `swift_test_watch`.
Leitfragen: Was hängt, wenn GitHub keinen Mac gibt, einen Lauf doppelt meldet oder eine Antwort verliert? Wo verdeckt eine Wiederholung einen echten Fehler? Wo geht Zeit verloren, die niemand braucht?

## Wonach du suchst, in dieser Reihenfolge

1. **Falsches Grün.** Übersprungene Jobs, `continue-on-error`, `|| true`, verschluckte Fehlercodes in Pipes, leere Listen, die als „alles gut“ zählen, ein Ergebnis eines anderen Commits, null gelaufene Tests.
2. **Falscher Build.** Verwechseltes Paket, falsche Nummer, falscher Schalter, falsches Ziel.
3. **Rennen.** Zwei Läufe zugleich, neuer Commit mitten im Lauf, Abbruch zwischen zwei Schritten, zweiter Versuch mit Resten vom ersten.
4. **Hänger und unnötiges Rot.** Zeitgrenzen, die sich gegenseitig reißen, Warten ohne Ende, ein Netzfehler, der alles stoppt.
5. **Verschwendete Mac-Zeit.** Ein Mac, der baut oder wartet, obwohl das Ergebnis schon feststeht.
6. **Schneller ohne Verlust.** Höchstens fünf Vorschläge über alle Teile, jeder mit geschätzter Ersparnis je Lauf und der Prüfung, die beweist, dass nichts verloren geht. „Weniger testen“ zählt nicht.

## So wird aus einer Vermutung ein Fund

- Datei und Zeile, dann der Ablauf Schritt für Schritt: welches Ereignis, welcher Job, welcher Wert, welches Ergebnis. Dazu, was herauskommen müsste.
- **Wie kommt es im echten Leben dazu?** Schreib „jede Woche“, „ein paarmal im Jahr“ oder „nur, wenn drei seltene Dinge zusammentreffen“, mit Begründung. Das ist wichtiger als die Schwere.
- Prüfe jeden Fund noch einmal gegen die Stelle, die ihn auffangen könnte: ein späterer Job, ein Test unter `.github/scripts/tests`, ein Absatz in `docs/TESTFLIGHT.md`. Ordne ihn dann ein: **bestätigt**, **schon abgefangen**, **so gewollt** oder **unklar**. Abgefangenes und Gewolltes kommt nur als eine Zeile ans Ende.
- Höchstens zwölf bestätigte Funde je Teil, die schwersten zuerst. Findest du nichts Schweres, schreib das genau so. Kein Stil, keine Umbenennungen; Umbauten ohne Fehler gehören in „Dein Urteil“ am Ende von Teil 3.
- Nenne am Ende die Dateien, die du nicht ganz gelesen hast.

**Vergleich mit den Besten** (nur in Teil 3, höchstens eine Seite): Nenne bis zu fünf Dinge, die sehr gute, öffentlich beschriebene Bau-Strecken für iPhone-Apps oder große Projekte anders machen, jedes mit Link zur Quelle, und ob es sich für uns lohnt. Unsere Grenzen: kostenlose GitHub-Macs, höchstens fünf zugleich, ein Entwickler, keine bezahlten Dienste.

**Dein Urteil** (am Ende von Teil 3; Fuchs, 31.12., 03:26: er soll auch sagen, was er davon hält und was er verbessern würde). Ehrlich, ohne Höflichkeit:

1. Dein Urteil in fünf Sätzen, mit Schulnote und dem, woran du sie festmachst.
2. Was ist richtig gut und soll genau so bleiben?
3. Was ist zu kompliziert oder überflüssig? Was würdest du weglassen, und welche Prüfung geht dabei verloren?
4. Was würdest du verbessern? Höchstens zehn Punkte, der größte Nutzen zuerst, je mit Aufwand (Stunden, Tage) und Risiko. Hier darfst du auch Umbauten vorschlagen.
5. Wie würdest du sie bauen, wenn du heute neu anfangen würdest, mit denselben Grenzen?

Trenne dabei Belegtes von Meinung.

## Schon bekannt, bitte nicht noch einmal melden

- Scheitert das App-Paket, während der Bedienungslauf noch läuft, wartet TestFlight bis zu 30 Minuten darauf.
- Ein übernommener voller Lauf bestellt trotzdem einen Mac, nur um zu bauen.
- Nach einem roten Bau auf einem Mac kommt das Urteil einige Minuten zu spät.
- Kann der letzte Job den Commit des fertigen Pakets einmal nicht holen, stoppt er, als gäbe es kein Paket.
- Der Mac des Builds packt die App nicht selbst, wenn das Paket fehlt.
- Die nächtliche Sicherheitsprüfung mit CodeQL baut dreimal so lange wie ein normaler Bau.
- Manche Wiederholungen werden nicht gezählt; sie stehen in der Tabelle mit „nein, Ziel: gezählt“.
- Es gibt keine Warnung, wenn ein Job nahe an seiner Zeitgrenze liegt.

## Sicherheit

Dieses Repo ist öffentlich. Findest du einen Weg, an einen Schlüssel zu kommen oder einen fremden Build einzuschleusen, schreib ihn **nicht** in den Pull Request, sondern nur Fuchs in den Chat. Im Bericht steht dann „ein Fund direkt an Fuchs“. Keine Schlüssel, keine privaten Daten.

## Ablage

Je Teil ein Pull Request in diesem Repo mit genau einer Datei: `handoffs/chatgpt-BAUCODE-1.md`, dann `-2`, `-3`. Danach wartest du auf Fuchs' „weiter“. `GEMEINSAM.md` bitte nicht ändern. Claude stellt jeden Fund nach, bevor sich etwas ändert.
