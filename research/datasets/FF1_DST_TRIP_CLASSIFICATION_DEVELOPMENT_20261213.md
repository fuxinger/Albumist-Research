# FF1 technical finding — local-day classification on autumn clock change

**Stand 14.12.2026:** Die unten stehenden historischen Fragmentbefunde bleiben erhalten; die damalige Kandidatenlösung und Übergabe sind durch die **korrigierte FF1-Spezifikation am Ende dieser Datei** ersetzt. Kein App-Fix oder neuer Test ausgeführt.
13.12.2026 · P1-FF1 / F1-K2 · technical development only, isolated Swift fragment; not full App or scientific validation.

## Result
A real discrepancy with the existing documented rule was reproduced in a local Swift 6.2.1 Linux harness. The pinned App function classifies a Saturday outing ending Sunday at 03:00 or 03:30 after the October clock change as weekendTrip rather than dayTrip. Replacing elapsed-hour subtraction with previous local calendar day resolves both cases in the isolated harness; seven control cases still pass. No App change or product approval.

Source: [TripDetector.swift:461–511](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Sources/AlbumistCore/Trips/TripDetector.swift#L461-L511), blob 80a945a34da2520e34e4ed042a3afcd30b4462f4. Lines 493–496 explicitly say photos before 4 a.m. on final day belong to previous evening; subtracting four elapsed hours from 03:30 CET on a 25-hour day gives 00:30 CEST, same calendar day. Existing [TripTimeZoneTests.swift:74–148](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripTimeZoneTests.swift#L74-L148) separately tests the clock change and ordinary after-midnight outings; the inspected autumn case ends 18:00 and ordinary midnight case ends 00:40. No claim that all other tests have been exhaustively checked.

## Actual execution
Environment Swift 6.2.1 release, x86_64-unknown-linux-gnu. Git clone unavailable (DNS failure for github.com); fetched pinned source through GitHub connector instead. Executed verbatim copied classify function and nightEndsHour (lines 461–511, matching FNV-1a 3ac05ea1), containsWeekend extension (547–557, matching FNV-1a 97cc5ad0), with minimal local GeoCoordinate/TripKind/GeoCell support using the same quantization formula as GeoMath.swift (blob eb252e7cbe95018ad6f59340095b05e5df0047a3). FNV here checks transcription consistency, not a cryptographic trust claim. Inputs fixed before execution: two sorted dates, same fictional coordinate 48.2/16.3, Gregorian calendar Europe/Berlin; stop count expected one. Function-level test only; not full detector, not production build or device evidence.

| Start (local Saturday 20:00) | End Sunday (local ISO offset) | Expected | Pinned function | Candidate |
|---|---|---|---|---|
| 2026-10-17 +02 | 2026-10-18 03:30 +02 | dayTrip | dayTrip | dayTrip |
| 2026-10-17 +02 | 2026-10-18 04:00 +02 | weekendTrip | weekendTrip | weekendTrip |
| 2026-03-28 +01 | 2026-03-29 03:30 +02 | dayTrip | dayTrip | dayTrip |
| 2026-03-28 +01 | 2026-03-29 04:00 +02 | weekendTrip | weekendTrip | weekendTrip |
| 2026-10-24 +02 | 2026-10-25 02:30 +02 | dayTrip | dayTrip | dayTrip |
| 2026-10-24 +02 | 2026-10-25 02:30 +01 | dayTrip | dayTrip | dayTrip |
| 2026-10-24 +02 | 2026-10-25 03:00 +01 | dayTrip | weekendTrip FAIL | dayTrip |
| 2026-10-24 +02 | 2026-10-25 03:30 +01 | dayTrip | weekendTrip FAIL | dayTrip |
| 2026-10-24 +02 | 2026-10-25 04:00 +01 | weekendTrip | weekendTrip | weekendTrip |

Baseline actual result: TOTAL 9, FAIL 2; candidate actual result: TOTAL 9, FAIL 0. Stops=1 in every case. These are targeted artificial regression cases, not statistical accuracy, scientific confirmation, or a full-suite result.

Candidate replacement for line 496 only (executed locally in copied fragment):

```swift
let calendarEndDay = calendar.startOfDay(for: end)
let adjustedEndDay = lateNight
    ? (calendar.date(byAdding: .day, value: -1, to: calendarEndDay) ?? calendarEndDay)
    : calendarEndDay
let endDay = max(startDay, adjustedEndDay)
```

Reproduction: extract pinned classify + containsWeekend, supply GeoCell/coordinate types (or run directly in existing App test target), parse dates in table with ISO8601DateFormatter, pass [start,end] and two identical coordinates to TripDetector.classify, assert kind and stops, compare before/after. Suggested direct regression in TripTimeZoneTests with 03:00/03:30 and 04:00 boundaries and controls; verify full existing detector path, other calendar transitions and required App gates before any merge. No new test engine.

## Handoff
New narrowly scoped technical finding for the original Claude development review (F1-K2); resolve via existing App authority/approval and test rules, not a ChatGPT App write. The local candidate is not committed to App. The existing pinned master handoff remains unchanged; add this finding as an explicit delta. No private inputs, no media downloads/viewing, no Oracle/Kaggle/Deepnote/CI starts, no cost, no scientific validation. P0 untouched. Actual full App regression and integration remain untested.


## FF1 follow-up — GPS-free inference and destination-zone selection

Actual local Swift 6.2.1 Linux fragment tests, same App-development pin cca53fa7dd995fa752735da4bbf5031a0b49564a (App not released). Source TripDetector.swift blob 80a945a34da2520e34e4ed042a3afcd30b4462f4:
- [425–443](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Sources/AlbumistCore/Trips/TripDetector.swift#L425-L443), exact copied inference block, FNV-1a 1a96073b.
- [536–544](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Sources/AlbumistCore/Trips/TripDetector.swift#L536-L544), exact copied destinationZone function/comment, FNV-1a 1380e166.
- Minimal stubs: AssetID String, Asset with id and creationDate, Trip with geotaggedAssetIDs, Configuration.inferenceTolerance=7200s; inference block wrapped with Date start/end, sorted breaks, sorted nonGeo and return inferred. No full App checkout, no changes to App or existing tests.

| Local checks | Passed | Failed |
|---|---:|---:|
| GPS-free inference: inclusive tolerance, empty list, all before/after, inclusive lower break, exclusive upper break (including exact tolerance boundary), split-left, split-right, disjoint split | 10 | 0 |
| Destination timezone: majority, two-way tie, reversed tie order, three-way tie, missing zones ignored, all unknown | 6 | 0 |
| Total new technical assertions | 16 | 0 |

Reproduction inputs in hours relative to Unix epoch: sorted synthetic assets with string indices 0..8 at [7.99,8,9,10,11,12,13,14,14.01]; start 10/end 12. Expected inclusive IDs 1..7; empty or wholly outside windows no IDs; lower break 9 gives 2..7, upper break 13 gives 1..5, upper break 14 gives 1..6. For split use assets at [9,10,11,12,13,14,15,16,17], segments 10–12 and 14–16, forced break 13: left IDs 0..3, right IDs 4..8, intersection empty. Timezone inputs a=Europe/Berlin, b/c=America/New_York, d=Asia/Tokyo, x/y unknown: [a,b,c,d], [a,b], [b,a], [d,b,a] each resolve America/New_York; [x,y,a] resolves Europe/Berlin; [x] resolves nil. Actual local results match each expected output. No numerical accuracy/generalization claim.

**Decision:** keep both functions unchanged for the tested contracts. The manually split GPS-free membership behavior is already covered by [TripWorkshopTests.swift:144–161](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripWorkshopTests.swift#L144-L161); do not duplicate that test. The destination-zone comparator correctly prefers the lexically first name on equal counts; no correction warranted.

One additional diagnostic, not counted as a pass or failure: with the same two supplied segments but no forced break, the two inference windows overlap on IDs 3,4,5. This is a conditional property of the isolated window logic, not a proven full-detector defect. Natural splits generally require a much longer gap, but movedOnBetween and findMovedOn (lines 146–148, 854–871; verify exact call locations when applying) are a possible separate cause. No actual reachable full-library case or unintended downstream user effect was demonstrated. Inferred members are proposals requiring confirmation per Trip contract (lines 14–15). Do not impose global exclusive membership or alter the existing user-correction behavior based on this diagnostic. Only investigate further if an actual reachable segmentation/consumer failure is shown; no separate mandatory test campaign or owner decision created.

Combined FF1 local evidence across both sessions: 9 baseline classification assertions (7 pass, 2 fail), 9 candidate classification assertions (9 pass), 16 new unchanged-code assertions (16 pass). Do not count candidate reruns as independent tests or summarize as full-App success. The only reproduced actionable defect remains autumn DST classification. Send that minimal correction through the existing App-development authority. No provider starts, data acquisition, private data, media viewing, scientific validation, additional costs, or P0 work. Full App build and regression suite were not run.


## Verbindliche korrigierte FF1-Spezifikation — A124-R K-6/K-7/K-8/K-9 (Dokumentenendfassung)
Quelle: [Original-Claude A124-R, Anhang A und F](https://github.com/fuxinger/Albumist-Research/blob/af92454330c0792d5e620737be1d78e7db2c9652/handoffs/claude-20261214-A124-R.md), insbesondere A §1–2 und F S2. Ersetzt die operative Spezifikation aus [ChatGPTs A124 §3](https://github.com/fuxinger/Albumist-Research/blob/9e80487d3e5ef49db7779fee2770b112918627ee/handoffs/chatgpt-20261214-A124.md). App-Referenz I = albumist-ios@cca53fa7dd995fa752735da4bbf5031a0b49564a. P2 nur auf direktes Eigentümerwort; nichts ausgeführt. Historischer 9/9-Fragmenttest beweist den neuen Fix nicht. Claude A berichtet Python-Nachbildung (498 Zonen, 1990–2040): ursprünglicher Code 33.730 Z190- und 2.721 Tagesbeginnfehler; alter FF1-Kandidat 80 bzw. 2.721; Wanduhr 0/0. Das sind Modellresultate, kein Swift-/Foundation-Beleg. Die vollständige Korrektur ist deshalb durch echte Swift-Tests zu belegen.

### FF1/Z190 – Ziel, Implementierungsentwurf, Abnahme
Der Wanduhr-Ansatz ersetzt den lokalen Kalendertag-Kandidaten, weil auch die Tagesdifferenz und Wochenend-Schleife bei Tagesbeginn 01:00 falsch werden können. An I:TripDetector.swift:492–497,503 und containsWeekend:547–556 ansetzen. Vorhandenes LocalTime nutzen (App-Quellenpin); Claudes Vorschlag, noch nicht ausgeführt:

```swift
let wall = LocalTime.wallCalendar(calendar)
let startDay = wall.startOfDay(for: LocalTime.wallClock(start, in: calendar.timeZone))
let endClock = LocalTime.wallClock(end, in: calendar.timeZone)
let lateNight = wall.component(.hour, from: endClock) < Self.nightEndsHour
let endDay = max(startDay, wall.startOfDay(for: lateNight
    ? endClock.addingTimeInterval(-Double(Self.nightEndsHour) * 3_600) : endClock))
let dayCount = (wall.dateComponents([.day], from: startDay, to: endDay).day ?? 0) + 1
// containsWeekend mit wall, nicht dem zonengebundenen calendar
```
nights unverändert; Klassifikation, UTC-Instants und rohe Anzeigetage getrennt. Das unabhängige Orakel arbeitet mit Ortsdatumsbestandteilen und 4-Uhr-Regel statt dem produktiven Code. Protokolliere Foundation/tzdata und Toolchain. Keine fehlende Ortszeit ungeprüft parsen. Tests zuerst auf Ausgangspin rot, Fix grün, bestehende Tests grün. Stufe A, Fable nur geänderte Logik, eine Runde max 30 min mit effort max; ggf. zweite nur schwerer Fund gemäß CLAUDE.md. Normales App-PR-Merge-Tor einschließlich Mac; **kein zusätzlicher Kampagnen-Mac**. Anzeigestellen TravelAtlas.swift:130,135; TripTimeline.swift:74; AnalysisDisplay.swift:240 als separate Befunde mit eigenem kleinen PR nach Auftrag, nicht Scope-Zuwachs von P2.

### F1-K1 — Zwischenstopp und Heimkehr (nicht K1-Signaturtest)
Unveränderte synthetische Fixture H=Fixture.Places.munichHome, täglich 1 Foto mittags 2025-01-01–2026-06-30 außer 12.–21.05.2026. A01…A16: Rome 12.05., Florence 13.05., Salzburg 14.–15.05., je 10/13/16/19 +02. H-Fotos 16./17.05. je 09/12/18. B01…B16 Rome 18.–21.05. gleiche Stunden. Soll 2 Trips je 16 IDs und 4 Tage .vacation, Heimfotos nicht zugeordnet, kein eigener Transittrip. Nur echte Lücke neben vorhandenen TripHomeInterludeTests/TripTests schließen. Detector minPhotos=5, 10 erst für Vorschläge; direkte classify-Fälle dürfen kleiner sein.

### F1-K2 — Herbstumstellung und Tagesbeginn 01:00
Heim-Baseline täglich 1 H-Foto 01.09.–30.11.2026 außer 24./25.10. G01…G11 Rome 24.10.18:00–23:00 je 30min +02, G12 25.10.03:30+01. C1 GPS-frei 22:30+02, C2 02:30+02, C3 02:30+01; Screenshot S1 02:45+01, Messenger M1 02:50+01 explizit excludeFromInference, X1 06:00+01, X2 ohne Datum. Drei Reihenfolgen, identische IDs. Soll ein Trip G01…G12 mit inferred C1–C3, nie S1/M1/X1/X2; 1 Klassifikationstag .dayTrip; Workshop Rohdatumsgruppen [11,1], UTC-Dauer 10h30 (nicht Klassifikationsmaß). 
Direkte Regressionen in TripTimeZoneTests:
- Rom/Berlin 24.10.20:00+02 → 25.10. beide 02:30-Instants, 03:00/03:30/03:59+01 .dayTrip; 04:00+01 .weekendTrip. Die drei Enden ab 03:00 sollen vor Fix rot sein.
- Lord Howe 04.04.20:00+11 → 05.04.03:29 bzw. 03:45+10:30 .dayTrip, 04:00 .weekendTrip; 03:45 vor Fix rot erwartet.
- Tagesbeginn um 01:00: Santiago 06.09.2026 10:00-03 → 07.09.12:00-03 .weekendTrip; → 09.09.12:00-03 .vacation. Azoren 29.03. → 30.03. als weiterer Tagesbeginnfall (explizite gültige Ortszeit/Offset aus tzdata). Kontrollen Santiago 05.09.20:00-04 → 06.09.03:30-03 .dayTrip (bereits grün laut Modell, kein alleiniger Regressionsnachweis); 06.09.10:00 → 07.09.03:30 muss gemäß unabhängiger 4-Uhr-Regel und gültigem Ortsdatum ausgewertet werden. Claudes A 2c nennt für diesen letzten Kontrollfall .weekendTrip, obwohl 4-Uhr-Regel den 07.09. dem 06.09. zuordnet: bei der konkreten Fixture Start/Ende und Soll gemäß Orakel vor Fix festlegen, nicht eine widersprüchliche Datumskombination als PASS erzwingen. Primäre 06.09.→07.09.12:00 und →09.09.12:00 bleiben verbindliche Rot/Grün-Fälle.
- Normale Oktobernacht sowie Frühjahr 03:30+02 .dayTrip, 04:00+02 .weekendTrip. Keine neue Produktregel.

### F1-K3 — Datumsgrenze und Gerätezone
Direkte 4-Input-Klassifikationskontrolle wie CG: Tokyo A 04.05.2026 20:00+09, Honolulu B 04.05.08:00-10, C 05.05.09:00-10, D 06.05.09:00-10. Mehrheit 3:1 Honolulu, drei Tage Mo–Mi .shortTrip; raw 2/1/1; D→07.05. .vacation. Für den Detector-Pfad (K-7) fünftes Foto B2 Honolulu 04.05.10:00-10 mit separater ID ergänzen (konkrete synthetische Ergänzung zur Prüferauflage): Mehrheit 4:1, raw 3/1/1; gleiche 3 bzw. 4 Klassifikationstage. Vier unterschiedliche Gerätezonen, explizite Destination, identische Klassifikation; geändertes Datum bei gleicher ID, Fallback bei fehlender Zone gemäß Vertrag. Keine echte Route. Bei detect tatsächliche Gruppierungsinvarianten und synthetische Heim-Baseline aus vorhandenen Tests verwenden, keine Zusammenführung entfernter Orte gegen Segmentierungsvertrag erzwingen. Zusatz Datumsgrenze ±179.997 bestehende Zelltests, kein neuer Stoppvertrag.

### F1-K4 — Nutzerkorrektur/Refresh
Rome 12.–19.05.2026 je 10/13/16/19+02, 32 IDs, H-Baseline täglich außerhalb. Split 16.05.00:00+02: 16+16 und 4/4 Tage .vacation; N1 15.05.20:00, N2 16.05.08:00 nach Refresh 17+17. Schnitt entfernen über TripCorrections.merging (TripWorkshop.swift:20–26), nicht mergeInterval. 34 IDs, 8 Tage .vacation; Ausschluss X bleibt, keine gemeinsame ID, keine unveränderte Trip-ID nach Split/Merge erzwingen. Alter Refresh darf nicht applied melden; aktuelle Ledger-Bestätigung. Ergänze nur fehlende Kombination in vorhandenen Tests.

### F1-K5 — Heimatwechsel und fehlende Metadaten
H=Fixture.Places.munichHome explizit mit confirmedFrom=2026-05-01 (Kalenderzone Europe/Berlin, Datum in korrekten UTC-Instant umwandeln). Zweiter rein synthetischer Fixture-Ort H_alt=(40.4168,-3.7038) in Europe/Madrid; historische Fotos nur 01.01.2025–30.04.2026, 2/Tag mittags und nachmittags. Ab 01.05.–31.07.2026 H 2/Tag außer 12.–15.05. Rome G01…G16 je 10/13/16/19+02; C GPS-frei 13.05.12:00, X ohne Datum mit GPS, Y ohne Datum/Ort, S Screenshot 13.05.12:30, O GPS-frei 22.05.10:00. Soll im bestätigten H-Zeitraum eine Reise G01…G16 + C inferred, vier Tage .vacation; keine H/X/Y/S/O-Mitglieder. Alte Heimat nicht pauschal rückwirkend als Reise interpretieren, historische Regeln der App berücksichtigen. Auto-Modus nur belegte Invarianten, keine erfundene Nutzerabsicht. Konkrete HomeSettings-API vor Umsetzung lesen.

### K1-Signaturtest (Claude-Kampagne), nicht F1-K1
Nach Z190 im normalen core-linux-Test endliche Umstellungssignaturen 1990–2040: Prüfer F berichtet 183 Signaturen, Raster 12×24 = 52.704 Aufrufe; Wochentag ergänzen, aktuelle tzdata und tatsächliche Anzahl ausgeben. Endlicher Test, kein Millionen-Seed-Lauf; sämtliche Einzelwechsel später nur eigener Schalter im Nachtlauf nach Freigabe. Unterschiedliche Prüfer-Raster liefern unterschiedliche Gesamtzahlen; kein fester Laufzeit-/Abdeckungsanspruch vor Swift-Beleg. Separate K2 Zufallsbibliotheken, Seed-Versatz und Generatorversion (Seed 230 unverändert), adaptive Stoppregel im Betriebsplan. Kein neuer Workflow vor gemessenem Bedarf.
Abnahme: echte Rot/Grün-Tests und exakte Quellen-/Runbelege, keine neuen App-Tests durch ChatGPT jetzt; Claude verantwortet Implementierung nach P2. Alle alten Fragmentresultate bleiben historisch, keine wissenschaftliche Validierung, kein Providerstart.
