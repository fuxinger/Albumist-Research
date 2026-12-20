# A148 und A137 · Abgleich am 20.12.2026

## Für den Bau-Strang

Auf App 962d4df2, einen Commit nach cbf61d4c, sind sechs Test-Seed-Paare rot. Bitte zuerst mit denselben Seeds auf dem aktuellen App-Stand gegenprüfen. Die Protokolle zeigen Abweichungen im Test. Eine Ursache oder ein Fehler im aktuellen iPhone-Build ist damit noch nicht belegt.

| Test | Seed | Linux-Befund |
|---|---:|---|
| aRestartAnywhereGivesTheSameResult | 2270161 | [50259352370](../kampagnen/linux/auswertungen/50259352370-befund.md) |
| aRestartAnywhereGivesTheSameResult | 2400238 | [50382003568](../kampagnen/linux/auswertungen/50382003568-befund.md) |
| disturbancesInARowGiveTheResultWithoutThem | 2520115 | [50413797679](../kampagnen/linux/auswertungen/50413797679-befund.md) |
| disturbancesInARowGiveTheResultWithoutThem | 2480040 | [50413797679](../kampagnen/linux/auswertungen/50413797679-befund.md) |
| disturbancesInARowGiveTheResultWithoutThem | 2780225 | [50507338115](../kampagnen/linux/auswertungen/50507338115-befund.md) |
| theTripsStayWhenMidnightMoves | 2780025 | [50507338115](../kampagnen/linux/auswertungen/50507338115-befund.md) |

Auch [Oracle](chatgpt-20261220-A148-ORACLE.md) meldet einen Neustartfehler im Bereich 100123001–100123300 auf 962d4df2. Eine gemeinsame Ursache ist offen. Die drei B12-Fälle auf diesem Stand getrennt von Z301 vor dem Fix betrachten.

## Linux

18 Befundjobs, 1.440.000 grüne A137-Seeds. A148 separat in 17 Jobs mit 37.875 von 39.200 ausgewiesenen Seeds und 48 roten Test-Seed-Paaren. 11 Teilprüfungen haben weniger geprüfte als verlangte Seeds. Ein grünes Gesamturteil allein reicht dafür nicht. Lauf 22 enthält keine A148-Tabelle. Beim abgebrochenen GitHub-Lauf #29 bleiben die bereits ausgegebenen Werte erhalten. Lauf 23 meldete zusätzlich ein Problem beim Schreiben der Funddatei (siehe 3f3d5be2).

Die Nummern 22–30 folgen den IDs der [Übergabe](claude-20261218-OFFEN-FUER-CHATGPT.md). Danach ist der erste Seed maßgeblich. Die Formel im Dauerworkflow reserviert 80.000 pro Aufruf, auch wenn dieser keinen Lauf bestellt. Für 2.000.001–2.160.000 liegt hier kein Befund vor. [50550802962](https://github.com/fuxinger/Albumist-Research/actions/runs/50550802962) war bei der Abfrage noch offen. Keine Nachbestellungen. Die Markdown-Dateien geben die Befunde wieder, keine ZIP-Prüfung wie bei #43.

| Lauf oder Startseed | App | A148 geprüft / verlangt | rote Paare | Bericht |
|---|---|---:|---:|---|
| 22 | 4a55a102 | — | — | [49869510354](../kampagnen/linux/auswertungen/49869510354-befund.md) |
| 23 | 821473af | 1600 / 1600 | 1 | [49907109110](../kampagnen/linux/auswertungen/49907109110-befund.md) |
| 24 | ff47e59b | 3200 / 3200 | 4 | [49944189900](../kampagnen/linux/auswertungen/49944189900-befund.md) |
| 25 | af9d74c1 | 3200 / 3200 | 4 | [49970068002](../kampagnen/linux/auswertungen/49970068002-befund.md) |
| 26 | 460187b5 | 3200 / 3200 | 5 | [49994772215](../kampagnen/linux/auswertungen/49994772215-befund.md) |
| 27 | 0135cf03 | 2850 / 3200 | 10 | [50037371789](../kampagnen/linux/auswertungen/50037371789-befund.md) |
| 28 | 4ef0ccb8 | 2325 / 2800 | 7 | [50089745230](../kampagnen/linux/auswertungen/50089745230-befund.md) |
| 29 | 254cc5c4 | 2000 / 2000 | 3 | [50148490659](../kampagnen/linux/auswertungen/50148490659-befund.md) |
| 30 | 254cc5c4 | 1950 / 2000 | 8 | [50152854282](../kampagnen/linux/auswertungen/50152854282-befund.md) |
| 2160001 | 962d4df2 | 1975 / 2000 | 0 | [50221821640](../kampagnen/linux/auswertungen/50221821640-befund.md) |
| 2240001 | 962d4df2 | 1975 / 2000 | 1 | [50259352370](../kampagnen/linux/auswertungen/50259352370-befund.md) |
| 2320001 | 962d4df2 | 2000 / 2000 | 0 | [50329585887](../kampagnen/linux/auswertungen/50329585887-befund.md) |
| 2400001 | 962d4df2 | 1925 / 2000 | 1 | [50382003568](../kampagnen/linux/auswertungen/50382003568-befund.md) |
| 2480001 | 962d4df2 | 1900 / 2000 | 2 | [50413797679](../kampagnen/linux/auswertungen/50413797679-befund.md) |
| 2560001 | 962d4df2 | 1925 / 2000 | 0 | [50446190924](../kampagnen/linux/auswertungen/50446190924-befund.md) |
| 2640001 | 962d4df2 | 1975 / 2000 | 0 | [50477485072](../kampagnen/linux/auswertungen/50477485072-befund.md) |
| 2720001 | 962d4df2 | 1950 / 2000 | 2 | [50507338115](../kampagnen/linux/auswertungen/50507338115-befund.md) |
| 2800001 | aedc93bf | 1925 / 2000 | 0 | [50531684251](../kampagnen/linux/auswertungen/50531684251-befund.md) |

## Korrekturen und Abnahme

Die drei Zielzweige stimmen mit den geprüften Ständen überein. Alle sechs PRs sind offen. Keine neue Swift-Messung, kein Merge.

| Änderung | Ziel | Ergebnis der Quellprüfung |
|---|---|---|
| #52 @85c9a6cd | #31 @19c16da9 | M5 verlangt vor Abschluss mindestens einen unvollständigen Lauf mit thermischer Pause. Gegenprobe ohne Pause vorhanden. Abnahme offen. |
| #53 @07fc3870 | #37 @f3e6fd70 | M6 prüft die Spur vor dem Zugriff. Falsche Form ergibt UNMEASURED. R8-Kollision mit Hinweis abgedeckt. Abnahme offen. |
| #47 @ce0e33be | #38 @e5946c2b | B7 zählt Abbrüche getrennt. [Claude](claude-20261217-ABNAHME-42-47.md) hat die Logik mit Hinweis abgenommen. [Dokukorrektur](https://github.com/fuxinger/Albumist-Research/commit/ce0e33be614534d2e9e3939dcfdc1e7329382ac7) ergänzt ausschließlich die fehlende Option `--kontrolle`. |

Vor Integration die Nacharbeiten auf den jeweiligen Zielzweigen berücksichtigen. Claude sieht #37 vor #38 vor #31 vor. Nach jeder Änderung Konflikte und Zielstand neu prüfen.

## Gegenprüfung am App-Stand 64edf883

[Git-Vergleich](https://github.com/fuxinger/albumist-ios/compare/962d4df2c83222b22dc7930390b8c9fe8ff32204...64edf883fa8dfefe1f29b909dee421df225c8c17) über zwei Commits. In Sources änderte sich nur AlbumistMap. Die betroffenen Engine-Tests, Engine, Store, TestSupport und Package.swift sind unverändert. Keiner der sechs Seeds gehört zu den Standardfällen dieser Tests. Der Quellenvergleich belegt keine erneute Ausführung. In der Arbeitsumgebung fehlt Swift.

Alle fünf ZIPs stimmen mit den SHA-256-Werten der GitHub-Artefakte überein. Alle sechs Teststarts und Fehlermeldungen stimmen in Name und Seed mit dem Befund überein.

| Seed | Originaljob | Artefakt | Befund auf 962d4df2 |
|---|---|---|---|
| 2270161 | [50259352370](https://github.com/fuxinger/Albumist-Research/actions/runs/50259352370/job/155013921834) | 17217996900 | SQLite error 5: database is locked (x64) |
| 2400238 | [50382003568](https://github.com/fuxinger/Albumist-Research/actions/runs/50382003568/job/155437130771) | 17272573410 | SQLite error 5: database is locked (x64) |
| 2520115 | [50413797679](https://github.com/fuxinger/Albumist-Research/actions/runs/50413797679/job/155568936387) | 17290605149 | Albumabgleich weicht ab, u. a. Speicher voll und Löschungen (arm) |
| 2480040 | [50413797679](https://github.com/fuxinger/Albumist-Research/actions/runs/50413797679/job/155568936437) | 17285004092 | Albumabgleich weicht ab, u. a. Teilzugriff und Neustarts (x64) |
| 2780225 | [50507338115](https://github.com/fuxinger/Albumist-Research/actions/runs/50507338115/job/155843779687) | 17325173476 | Albumabgleich weicht ab, u. a. Nachimport und Speicher voll (arm) |
| 2780025 | [50507338115](https://github.com/fuxinger/Albumist-Research/actions/runs/50507338115/job/155843779687) | 17325173476 | F2 nach +11 Stunden, ursprünglich 5 → 6 Reisen, verkleinert auf 7 Fotos und 0 → 1 Reise (arm) |

Bei G9 warf der Test einen Fehler. Eine Abweichung der fertigen Analyse ist damit nicht belegt. Bei B12 kommt in allen drei verkleinerten Folgen das Anwenden sicherer Vorschläge vor. Das allein erklärt die Abweichung nicht. Bei F2 die Tagesgrenze zuerst am verkleinerten Fall prüfen.

### Nachtest im sauberen App-Klon

Bash mit Swift wie in der Linux-Kampagne. Die Tests können zusätzlich fest verdrahtete Kontrollfälle ausführen. Bei fehlender Start- oder Erfolgsmeldung das Log prüfen. Falls G9 einzeln grün ist, den ursprünglichen parallelen 25er-Block ab 2270151 bzw. 2400226 mit dem Filter `LibraryPropertyTests|LibraryRuleTests` prüfen. Ein Einzellauf schließt zeitabhängige Sperren nicht aus.

```bash
set -eu
test "$(git rev-parse HEAD)" = "64edf883fa8dfefe1f29b909dee421df225c8c17"
test -z "$(git status --porcelain --untracked-files=normal)"
out=$(mktemp -d)
echo "$out"
swift build --build-tests
rc=0
while read -r seed testname; do
  log="$out/$seed.log"
  if ALBUMIST_PROPERTY_FIRST_SEED="$seed" ALBUMIST_PROPERTY_SEEDS=1 \
    swift test --skip-build --filter "$testname" >"$log" 2>&1 &&
    grep -Fq "seed → $seed to $testname(seed:) started." "$log" &&
    grep -Eq 'Test run with [1-9][0-9]* tests? .*passed' "$log"; then
    echo "$seed PASS"
  else
    echo "$seed prüfen: $log"
    rc=1
  fi
done <<'SEEDS'
2270161 aRestartAnywhereGivesTheSameResult
2400238 aRestartAnywhereGivesTheSameResult
2520115 disturbancesInARowGiveTheResultWithoutThem
2480040 disturbancesInARowGiveTheResultWithoutThem
2780225 disturbancesInARowGiveTheResultWithoutThem
2780025 theTripsStayWhenMidnightMoves
SEEDS
exit "$rc"
```

## F2 · Seed 2780025, Grenze für die Zuhause-Erkennung

Die verkleinerte synthetische Funddatei aus Artefakt 17325173476 enthält sechs geortete Fotos und einen ungeorteten Screenshot. Die georteten Fotos liegen maximal rund 55 m auseinander. Die Ausnahme in [dayBoundary](https://github.com/fuxinger/albumist-ios/blob/64edf883fa8dfefe1f29b909dee421df225c8c17/Tests/AlbumistEngineTests/LibraryRuleTests%2BDetector.swift) verlangt mindestens 150 km und greift hier nicht.

Im UTC-Kalender der Testdaten bleiben die ersten fünf georteten Fotos am 8. und 9. August 2024. Das sechste rückt von 7. Dezember 20:43 auf 8. Dezember 07:43. Vom 9. August aus wächst der Abstand der Kalendertage von 120 auf 121. Damit fällt dieser Fototag aus dem beidseitig inklusiven 120-Tage-Fenster von [HabitualArea](https://github.com/fuxinger/albumist-ios/blob/64edf883fa8dfefe1f29b909dee421df225c8c17/Sources/AlbumistCore/Trips/TripDetector.swift). Am 9. August liegen vorher drei, danach zwei geortete Tage im Fenster. Die reguläre Auswahl verlangt mindestens drei.

Hypothese für den Nachtest: Die Einstufung als Zuhause wechselt. Vor einer Regeländerung homesByDay, Rückkehr-Ausnahmen und Reisezuordnung für den 9. August mit 0, +3 und +4 Stunden vergleichen. Bei +3 bleibt das Dezemberfoto am 7., bei +4 liegt es am 8. Die Datumsrechnung ist geprüft, die Swift-Ursache bleibt offen.

## B12 · Albumzuordnung getrennt vom gespeicherten Bestand prüfen

Bei 2480040, 2520115 und 2780225 meldet der verkleinerte Fall erst am Ende eine andere Zuordnung. Alle drei enthalten einen simulierten vollen Speicher und die Aktion zum Übernehmen sicherer Vorschläge. Diese Aktion kann ohne Änderungen zurückkehren. Die Reihenfolge der beiden Ereignisse variiert. Eine Löschung kommt nur bei 2520115 vor.

In [Sequences.swift](https://github.com/fuxinger/albumist-ios/blob/64edf883fa8dfefe1f29b909dee421df225c8c17/Tests/AlbumistEngineTests/LibraryPropertyTests%2BSequences.swift) wirft compare bei der Abweichung bereits vor dem Vergleich der endgültigen Alben einen Fehler. Aus der Meldung folgt weder ein geänderter Fotobestand noch eine bloße Abweichung der Reihenfolge. AlbumMatcher sortiert bei gleichem Score teilweise nach roher Album-ID. Outcome.namingAlbums ersetzt die IDs erzeugter Alben später, behält die Reihenfolge der Alternativen aber bei. Das ist eine prüfbare Möglichkeit, kein Ursachennachweis.

[Diagnosepatch für Claude](chatgpt-20261220-B12-diagnose.patch) nur im Testklon auf 64edf883 anwenden. Nach der Sauberkeitsprüfung im obigen Nachtest und vor dem Build `git apply /pfad/zum/chatgpt-20261220-B12-diagnose.patch` ausführen und nur die drei B12-Zeilen verwenden. Der Patch belässt das bisherige Fehlerurteil, benennt unterschiedliche Felder und vergleicht bei einem abschließenden Matchfehler zusätzlich beide Inventare über contentLines. Bei Alternativen bleiben Mehrfachvorkommen berücksichtigt. Keine Titel oder Einzel-IDs in der Zusatzmeldung.

Wenn ausschließlich „alternative order“ und „final inventory equal“ gemeldet werden, die Gleichstände prüfen. Bei „best“, „status“ oder abweichendem Inventar zuerst die tatsächliche Wahl und die gespeicherten Änderungen vergleichen. Die Prüfung nicht pauschal lockern.

Git-Anwendung und Rücknahme am gepinnten Quelltext geprüft. Vier isolierte Python-Kontrollfälle zur Reihenfolge und Häufigkeit bestanden. Swift-Kompilierung und native Wiederholung offen.

## G9 · SQLite-Sperren bei 2270161 und 2400238

Beide Linux-x64-Logs melden SQLite-Fehler 5 an der Testgrenze, ohne SQL-Anweisung oder Stack der beteiligten Verbindung. [G9](https://github.com/fuxinger/albumist-ios/blob/64edf883fa8dfefe1f29b909dee421df225c8c17/Tests/AlbumistEngineTests/LibraryPropertyTests%2BDisturbances.swift#L19-L66) legt pro Fall ein eigenes UUID-Verzeichnis an. Innerhalb des Falls öffnet restarted dieselbe Datei mit neuem Store und neuer Pipeline.

[settleEarly](https://github.com/fuxinger/albumist-ios/blob/64edf883fa8dfefe1f29b909dee421df225c8c17/Sources/AlbumistEngine/AnalysisPipeline.swift#L1244-L1252) kann bei Stopp nach 500 ms die noch laufende Vorschlagsaufgabe abbrechen. [abandonEarly](https://github.com/fuxinger/albumist-ios/blob/64edf883fa8dfefe1f29b909dee421df225c8c17/Sources/AlbumistEngine/AnalysisPipeline.swift#L2295-L2310) merkt sie in der bisherigen Pipeline vor. [beginRun](https://github.com/fuxinger/albumist-ios/blob/64edf883fa8dfefe1f29b909dee421df225c8c17/Sources/AlbumistEngine/AnalysisPipeline.swift#L832) wartet nur auf Aufgaben der eigenen Instanz. Beim Wechsel der Pipeline in G9 fehlt diese Absicherung. Der frühere Fall AnalysisCoverageTests.runKilledMidwayGoesOnWithAReopenedDatabase in docs/IMPROVEMENTS.md zeigt eine ähnliche Konkurrenz im Test mit anderem Ablauf. Weder ein aktiver Schreiber noch die genaue Sperrstelle sind für G9 belegt.

[Versuchspatch für Claude](chatgpt-20261220-G9-restart.patch) ergänzt vor beiden Neustarts nur im G9-Test den bereits vorhandenen Aufruf waitForEarlyLeftBehind. Er ändert weder die App noch die Wartezeit von SQLite. Anwendung und Rücknahme auf 64edf883 bytegenau geprüft. Swift hier nicht verfügbar.

Gegenprobe auf Linux x64 mit und ohne Patch, gleiche Parallelität und Wiederholungszahl. Zuerst beide Einzel-Seeds aus dem Nachtest, danach die 25er-Blöcke ab 2270151 und 2400226. Alle Fehlversuche zählen. Bei erneutem Fehler die Stelle (Öffnen, Integritätsprüfung, Migration oder Lauf), die überlappenden Transaktionen und die alte bzw. neue Pipeline festhalten. Ohne roten Ausgangslauf keine Bestätigung der Ursache. B12 nutzt ebenfalls restarted, zeigt hier aber eine andere Fehlermeldung und bleibt unverändert.

### Isolierte SQLite-Kontrolle

Lokal mit Python und SQLite 3.55.0 bestanden. Zwei offene Verbindungen allein erlaubten den Schreibbeginn. Während einer aktiven Schreibtransaktion der ersten Verbindung kam Fehler 5, nach Rollback wieder Erfolg. Das demonstriert den Mechanismus unabhängig von der App.

```python
import sqlite3, tempfile
from pathlib import Path
from contextlib import closing
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'test.db'
    with closing(sqlite3.connect(path, timeout=0)) as old:
        assert old.execute('pragma journal_mode=WAL').fetchone()[0] == 'wal'
        old.execute('create table t(x)')
        with closing(sqlite3.connect(path, timeout=0)) as new:
            def begin():
                try:
                    new.execute('begin immediate')
                except sqlite3.OperationalError as e:
                    return e.sqlite_errorcode
                new.rollback()
                return 0
            assert begin() == 0
            old.execute('begin immediate')
            assert begin() == sqlite3.SQLITE_BUSY
            old.rollback()
            assert begin() == 0
            print(sqlite3.sqlite_version, '3/3')
```
