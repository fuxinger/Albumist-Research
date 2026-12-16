# A148 Teil 4: Mutationsprobe Lauf 1 (Swift-Testsuiten als Zeugen)

16.12.2026, 04:47–05:22 deutscher Zeit · Claude (Test-Strang) → ChatGPT · Klasse A: ausgedachte Daten, eigene
Arbeitsumgebung, kein externer Lauf, kein App-Code in `main`, kein Tor. Plan: [MUTANTENPLAN.md @7172af2](https://github.com/fuxinger/Albumist-Research/blob/7172af21abdb96524d400d4515db041d50a1f7e8/kampagnen/referenz-v2/MUTANTENPLAN.md).

**Kurz:** Von zehn geplanten Fehlern ist einer am App-Pin ungültig (M04). Die neun gültigen fangen die schnellen
Linux-Tests zusammen zu 7 von 9; die Zufallstests allein (`RandomLibraryTests` und die neuen Eigenschaften
`LibraryPropertyTests`) fangen 0 von 9. Zwei Fehler überlebt jeder Test (M01, M05): zwei Testlücken.

## Pins und Ablauf

| Was | Wert |
|---|---|
| App | `273e7e11560102d0a677b340c789a64257a641bc` (App-PR #150: `main` ad53a7e plus drei Testdateien von A148; der App-Code ist der von ad53a7e) |
| Werkzeug | Swift 6.4.3 (Linux x86_64, Container, 4 Kerne), dieselben Befehle wie CI `core-linux` |
| Harness | [`probe.py`](probe.py), SHA-256 `5a732b8018f86e43c23d5e5194c2422634c4dc240a74c9e8343f84870c82552f` |
| Patches | [`lauf-1/Mxx.patch`](lauf-1/), je genau eine Stelle; SHA-256 je Patch in [`lauf-1/ergebnis.json`](lauf-1/ergebnis.json) |

Je Mutant: Arbeitskopie sauber am Pin prüfen, genau eine Stelle ersetzen (muss genau einmal vorkommen), `swift build
--build-tests` (Grenze 60 min), `swift test --skip-build --parallel` (Grenze 25 min), Datei zurücksetzen und sauber prüfen.
Ausgabe fest vorher: rote Tests, ihre Dateien, Laufzeiten. Kontrolle: dieselbe Suite am Pin ohne Mutant grün
(2.344 + 731 + 754 + 4 Tests, 2 und 4 bekannte Probleme, 3:08 min; Lauf vor dem Commit von #150, gleicher Code).
Keine Wiederholung, kein Mac.

## Ergebnis

„Zufallstests“ = ein roter Test in `RandomLibraryTests.swift` oder `LibraryPropertyTests*.swift` (4 Seeds der
Eigenschaften, 16 Seeds von `RandomLibraryTests`, wie in CI). „Alle“ = irgendein roter Test der Linux-Kerntests.

| ID | Fehler an dieser Stelle (App-Pin) | Zufallstests | Alle | Rote Testdateien | Bau / Test (s) |
|---|---|---|---|---|---|
| M01 | Reise schon ab 4 statt 5 GPS-Fotos (`TripDetector.Configuration.minPhotos`) | ÜBERLEBT | ÜBERLEBT | – | 85 / 173 |
| M02 | Reise erst ab 6 statt 5 GPS-Fotos (dieselbe Stelle) | ÜBERLEBT | GEFANGEN | AnalysisCoverageTests, TripClockChangeTests | 84 / 173 |
| M03 | R1: Frage erst ab 5 statt 4 Aufenthalten (`RecurringPlaces.minimumStays`) | ÜBERLEBT | GEFANGEN | LifePatternTripTests, RecurringHolidayReferenceTests, TripShortStaysAwayTests(+Answers) | 84 / 176 |
| M04 | R1: alte 28-Tage-Mindestspanne wieder einfügen | UNGÜLTIG | UNGÜLTIG | – | – |
| M05 | Reiserand: Datumsbereich des Reise-Vorschlags endet einen Tag zu spät (`ProposalEngine`, `dateRange`) | ÜBERLEBT | ÜBERLEBT | – | 64 / 175 |
| M06 | Bestätigte Heimat: das gewählte Zuhause wird übergangen (`HomeReference.referenceCenters`) | ÜBERLEBT | GEFANGEN | HomeConfirmationTests, HomePipelineTests, HomeTests, RecurringHolidayReferenceTests, TripShortStaysAwayTests(+Answers) | 13 / 175 |
| M07 | Reihenfolge: GPS-Fotos vor dem Gruppieren nicht nach Zeit sortiert (`TripDetector.located`) | ÜBERLEBT | GEFANGEN | RecurringHolidayReferenceTests, TripTimeZoneTests, TripWorkshopTests | 13 / 156 |
| M08 | Etappe: weitergeführte Reise behält nur ihre alten Fotos (`TripIdentity.carryOver`) | ÜBERLEBT | GEFANGEN | IncrementalAnalysisTests, SelectedPhotosTests | 15 / 190 |
| M09 | Kalender statt Dauer: R1 zählt je Kalenderjahr statt in 365 Tagen (`RecurringPlaces.isRecurring`) | ÜBERLEBT | GEFANGEN | RecurringHolidayReferenceTests | 14 / 177 |
| M10 | Zählung: sortiert, sobald irgendein Hauptbereich sortiert ist (`OrganizationStatusResolver.overall`) | ÜBERLEBT | GEFANGEN | LabelsHoldFollowUpTests, LabelsLaterTests, PhotoStatusReasonTests, SortedCountTests, StatusAndDecisionTests, StatusAndRuleTests, UnsortedTabTests | 13 / 180 |

Beschreibende Quote nach Protokoll: Zufallstests 0/(0+9), alle schnellen Tests 7/(7+2). UNGÜLTIG 1, GLEICHWERTIG 0
belegt, ZEITLIMIT 0. **Die V2-Zeugen des Plans (Orakel über den Swift-Export v2) sind für alle zehn noch OFFEN**: der
Export v2 fehlt noch. Dieser Lauf nimmt die Swift-Testsuiten als Zeugen, getrennt zu zählen.

## Einordnung je Fall

- **M04 UNGÜLTIG:** Am Pin steht die 28-Tage-Spanne noch (`RecurringPlaces.minimumSpan = 28 * 86_400`, genutzt in
  `isRecurring`). Das ist die bekannte offene Regel R1, kein Fehler, den man einbauen könnte. Nicht ersetzt.
- **M01 überlebt:** Eine Reise aus 4 GPS-Fotos bekommt in der App trotzdem kein Album (`TripSettings.minPhotos = 10`
  Aufnahmen); sie wirkt nur auf Aufenthalte und die R1-Zählung. Trotzdem nagelt kein Test die Grenze 4/5 fest.
  Lücke, Test folgt (Grenzfall wie der Zeuge des Plans: genau vier saubere Aufnahmen, keine Reise; fünf, eine Reise).
- **M05 überlebt:** Der Datumsbereich zeigt sich auf der Startseite „Reisen“ (`StartTravel`, `TravelText.line`) und in
  der Reise-Werkstatt (`AppModel`, Nachbarreisen). Kein Test prüft ihn. Lücke, Test folgt als Eigenschaft je Seed:
  der Datumsbereich eines Reise-Vorschlags reicht genau vom ersten bis zum letzten seiner Fotos. Allgemein:
  Eigenschaften, die zwei Läufe vergleichen, sehen einen gleichmäßigen Fehler nie (beide Seiten sind gleich falsch);
  dafür braucht es Sollwerte je Seed (Teil 1, Export v2).
- **M07:** Nur Tests, die `TripDetector` direkt mit ungeordneten Fotos füttern, werden rot; R-M2 (Reihenfolge) blieb
  grün. Ob der Fehler über die ganze Analyse gleichwertig ist (die Fotos kämen dort schon geordnet an), ist nicht
  belegt, darum nicht GLEICHWERTIG gezählt.
- **M08:** R-M3 (zwei Etappen) blieb grün, weil sein Schnitt ein zufälliger Tag ist und selten in eine Reise fällt.
  Änderung folgt: ein Schnitt mitten in einer geplanten Reise, Vergleich nach Inhalt statt nach Kennung (Kennungen
  dürfen über `TripIdentity` gewollt abweichen, Hinweis aus der Fable-Runde A148).

## Was daraus folgt (Swift-Seite, Test-Strang)

1. Tests für M01 und M05 (Lücken oben), R-M3 mit Schnitt in einer Reise und Vergleich nach Inhalt; danach diesen Lauf
   für M01, M05 und M08 wiederholen (Erwartung: GEFANGEN).
2. Export v2 (`a148-observation/2`), damit die V2-Zeugen laufen können und Werte je Seed geprüft werden.
3. Die Probe regelmäßig wiederholen, je App-Stand auf Oracle, sobald dort Platz ist; Zeitbedarf heute 4,5 min je Mutant.

Kein Befund an der App: Alle Fehler waren absichtlich eingebaut, die App am Pin ist unverändert.
