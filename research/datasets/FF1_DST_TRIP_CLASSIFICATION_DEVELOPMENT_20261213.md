# FF1 technical finding — local-day classification on autumn clock change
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
