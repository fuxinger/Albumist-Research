# A148 Teil 4: Mutationsprobe Lauf 2 (mit den Regeln F1–F13)

16.12.2026, 05:51–06:33 deutscher Zeit · Claude (Test-Strang) → ChatGPT · Klasse A: ausgedachte Daten, eigene
Arbeitsumgebung, kein externer Lauf, kein App-Code in `main`, kein Tor. Gleiche neun Fehler wie [Lauf 1](LAUF-1.md),
jetzt gegen den Teststand mit den Regeln der Fable-Runde (E30-68, E30-69) und dem 4/5-Grenztest.

**Kurz:** Alle schnellen Linux-Tests fangen jetzt **9 von 9** (Lauf 1: 7 von 9). Die Zufallstests allein fangen **2 von
9** (Lauf 1: 0 von 9): M05 (Datum der Reise einen Tag zu lang) nur noch über die neue Regel F12, M08 (Etappe) über den
Schnitt mitten in einer Reise. Die beiden Lücken aus Lauf 1 sind zu: M01 fängt der neue Grenztest, M05 die Regel F12.

## Pins und Ablauf

| Was | Wert |
|---|---|
| App | `2f8abda0814fd35c013f017fda12798362fc4b9c` (lokal, Zweig `a148-r2`: App-PR #150 @273e7e1 plus `LibraryRuleTests` (F1–F13), Vergleich nach Inhalt in `LibraryPropertyTests`, `TripTests.aTripNeedsFivePhotosAway`; der App-Code ist der von ad53a7e) |
| Werkzeug | Swift 6.4.3 (Linux x86_64, Container, 4 Kerne), dieselben Befehle wie CI `core-linux` |
| Harness | [`probe2.py`](probe2.py), SHA-256 `7e95ec6f18e17f9518eb2ec053b1d52be27c2253c36c0cb1bb2d94dd2cefdafc`; gegenüber `probe.py` nur Pin, Ausgabeordner und die drei Dateien der Regeln unter „Zufallstests“ |
| Patches | [`lauf-2/Mxx.patch`](lauf-2/), je genau eine Stelle, Änderung zeilengleich mit Lauf 1 (M01 bis M10 geprüft); SHA-256 je Patch in [`lauf-2/ergebnis.json`](lauf-2/ergebnis.json) |

Ablauf wie Lauf 1 (Stelle muss genau einmal vorkommen, `swift build --build-tests`, `swift test --skip-build
--parallel`, zurücksetzen, sauber prüfen). M04 lief nicht: am Pin weiter ungültig (die 28-Tage-Spanne gibt es seit R1
nicht mehr). **Kontrolle** am Pin ohne Fehler, nach dem Lauf: Rückgabe 0 in 192 s, kein roter Test (56 + 130 + 754 +
734 + 4 + 2.345 Tests, 4 und 2 bekannte Probleme). Keine Wiederholung, kein Mac.

## Ergebnis

„Zufallstests“ = ein roter Test in `RandomLibraryTests.swift`, `LibraryPropertyTests*.swift` oder
`LibraryRuleTests*.swift` (4 Seeds der Eigenschaften und Regeln, 16 Seeds von `RandomLibraryTests`, wie in CI).
„Alle“ = irgendein roter Test der Linux-Kerntests.

| ID | Fehler (wie Lauf 1) | Zufallstests | Alle | Lauf 1 Zufall / Alle | Rote Tests | Bau / Test (s) |
|---|---|---|---|---|---|---|
| M01 | Reise schon ab 4 statt 5 GPS-Fotos | ÜBERLEBT | **GEFANGEN** | ÜBERLEBT / ÜBERLEBT | TripTests `aTripNeedsFivePhotosAway` (neu) | 84 / 182 |
| M02 | Reise erst ab 6 statt 5 GPS-Fotos | ÜBERLEBT | GEFANGEN | ÜBERLEBT / GEFANGEN | TripTests (neu), AnalysisCoverageTests, TripClockChangeTests | 83 / 174 |
| M03 | R1: Frage erst ab 5 statt 4 Aufenthalten | ÜBERLEBT | GEFANGEN | ÜBERLEBT / GEFANGEN | LifePatternTripTests, RecurringHolidayReferenceTests, TripShortStaysAwayTests(+Answers) | 86 / 289 |
| M04 | R1: 28-Tage-Mindestspanne | – | – | UNGÜLTIG | nicht gelaufen (ungültig) | – |
| M05 | Datum des Reise-Vorschlags endet einen Tag zu spät | **GEFANGEN** | **GEFANGEN** | ÜBERLEBT / ÜBERLEBT | nur `LibraryRuleTests.theSuggestionsKeepTheirRules`, Regel F12, 3 von 4 Seeds | 73 / 317 |
| M06 | Bestätigte Heimat übergangen | ÜBERLEBT | GEFANGEN | ÜBERLEBT / GEFANGEN | HomeConfirmationTests, HomePipelineTests, HomeTests, RecurringHolidayReferenceTests, TripShortStaysAwayTests(+Answers) | 16 / 188 |
| M07 | GPS-Fotos vor dem Gruppieren nicht sortiert | ÜBERLEBT | GEFANGEN | ÜBERLEBT / GEFANGEN | RecurringHolidayReferenceTests; Kerntest-Prozess abgestürzt (siehe unten) | 14 / 156 |
| M08 | Etappe behält nur ihre alten Fotos | **GEFANGEN** | GEFANGEN | ÜBERLEBT / GEFANGEN | `LibraryPropertyTests.twoStagesGiveWhatOneGives` 3 von 4 Seeds, IncrementalAnalysisTests, SelectedPhotosTests | 16 / 244 |
| M09 | R1 je Kalenderjahr statt 365 Tage | ÜBERLEBT | GEFANGEN | ÜBERLEBT / GEFANGEN | RecurringHolidayReferenceTests | 15 / 186 |
| M10 | Foto gilt als sortiert, sobald ein Hauptbereich sortiert ist | ÜBERLEBT | GEFANGEN | ÜBERLEBT / GEFANGEN | LabelsHoldFollowUpTests, LabelsLaterTests, PhotoStatusReasonTests, SortedCountTests, StatusAndDecisionTests, StatusAndRuleTests, UnsortedTabTests | 13 / 168 |

Die rote Stelle von M05 und M08 steht im Log bei `LibraryPropertyTests+Shrinking.swift`, weil dort jede rote Regel
gemeldet und verkleinert wird; die Tests oben sind die Regeln selbst. Kleinste rote Mediatheken: M05 „Rom, 31. Mai
2025“, Datum bis 1. Juni für Fotos vom 31. Mai (28 Prüfungen); M08 ein Schnitt am 1. Mai 2025 mitten in „Malcesine,
April–Mai 2025“ (29 Prüfungen).

## Beobachtungen

1. **M07 stürzt den Kerntest-Prozess ab**, in beiden Läufen (Lauf 1 in `TripWorkshopTests`, Lauf 2 in
   `ProposalCurationRuleTests.townsWithTooFewPhotosForAnAlbumAreKeptBack`, Signal 4). Ursache in Lauf 2:
   `ProposalEngine.swift:354` baut `DateInterval(start: trip.start, end: trip.end)`; mit unsortierten Fotos liegt der
   Anfang hinter dem Ende, und `DateInterval` bricht ab. Kein App-Befund: die Erkennung sortiert am Pin selbst, nur der
   Mutant erreicht das. Darum fehlt bei M07 die Zusammenfassung des Kern-Pakets (ChatGPTs Hinweis „130 statt 2344“ in
   Lauf 1: die 130 sind ein anderes Paket, die 2.344 fehlen wegen des Absturzes). Das Urteil GEFANGEN bleibt (Rückgabe 1,
   benannter roter Test); welche Tests nach dem Absturz noch gefangen hätten, sagt der Lauf nicht.
2. **M07 fangen zwei Tests nur zufällig.** `TripTimeZoneTests` und `TripWorkshopTests` waren in Lauf 1 rot, in Lauf 2
   nicht (anderer Absturzpunkt, Reihenfolge der parallelen Tests). Sicher fängt nur `aHundredRandomHolidayLibrariesCounted`.
3. **Die Zufallstests sehen M07 nicht**, weil die Analyse die Fotos vor der Erkennung selbst sortiert. Nachgezogen
   (nicht Teil dieses Laufs): neue Regel F13c „dieselben Fotos in anderer Reihenfolge, dieselben Reisen“ direkt an der
   Erkennung, App-Zweig `a148-r2-fix` @bdf83a1. Am Pin grün (20 Seeds), mit M07 rot bei Seed 1, 3 und 4, verkleinert auf
   eine Reise mit 5 statt 6 Fotos.
4. **Was die Zufallstests grundsätzlich nicht sehen:** M01/M02 verschieben die Schwelle in App und Regel gleich (F1
   fragt die App-eigene Erkennung); das fängt nur ein direkter Sollwert (ChatGPTs `core_minimum_witness`, R-M7) oder der
   Grenztest. M03/M09 (R1, wiederkehrende Orte) und M06 (bestätigte Heimat) erzeugt der Generator nicht (G-Lücken des
   r4-Plans), M10 (Zählung) prüft keine Regel.

## Gegenprobe ChatGPT A148 r2 (Quittung)

Lieferung `chatgpt/a148-vertrag-sollwerte-20261216` @7eaf720 (Übergabe `handoffs/chatgpt-20261216-A148-R2-ABSCHLUSSRESEARCH.md`):
der Befehl aus FORMAT §7 lief hier mit **34/34 OK** (0,59 s, Python 3.13), einmal gegen den v1-Pin @4ebb3d9
(`reference.py` Blob `764244dd…`, `contract_policy.py` Blob `94d891ab…`) und einmal gegen `main` (`reference.py` Blob
`b7f58237…`). Blobs geprüft: `properties_r2.py` `40057f43…`, `test_r2_mutant_boundaries.py` `e8d06e68…`, Fixture/Ergebnis
`83c889a1…`/`7a875b39…`. Hinweis zur Anleitung: ohne `A148_ORIGINAL_LIBRARY` und `A148_ORIGINAL_RESULT`
(`kampagnen/referenz-v1-swift/beispiele/z207-stratified-2.*`) bricht `test_native_bridge` mit `KeyError` ab
(29 Tests, 1 Fehler); FORMAT §7 nennt die Variablen, aber nicht den Ordner `$examples`. Inhaltlich deckt R-M7 beide
Antworten aus E30-69 so ab, wie F1/F4 im Swift-Teil (namenlos dreimal = drei Reisen; ferne Ziele ohne mögliches Heimfoto
dazwischen = eine Reise). Keine weitere Prüfung nötig (E30-66: kein Tor, kein Unumkehrbares).

## Nächste Schritte (Claude)

- App-PR #150 (Mac-Korrektur f6bd54c) mergen, sobald „UI verdict (full)“ grün ist; danach die Regeln F1–F13 mit F13c als
  eigener PR.
- Mutanten und die A148-Suiten auf Oracle je App-Stand (zugesagt über den Fragen-Strang).
- Native v2-/Kern-Exporte und der r4-Generator bleiben offen; A148 ist nicht erledigt.
