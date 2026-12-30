# A274 · Home recognised by what the photos show: expected values before any result

30.12.2026, 13:21 to 13:40 German time. **I did not read the app's code (`Sources/`, `Tests/`), nor a249 or a227 on the project drive, nor any measurement of this feature.** Read: `docs/DECISIONS.md`, `docs/KNOWN_LIMITATIONS.md` (it quotes a few older counts, none about pictures) and the older case set A249 (`kampagnen/linux/zuhause/` in the research repo) for the format. E30-226 and E30-229 are not in `DECISIONS.md` yet; I used the wording of the order. All lives are invented, towns are public city points.

[faelle.json](faelle.json): 93 cases in 21 groups, 1,268 stays, about 50,600 photos; 53 cases name a twin, every group has at least one. Check: `python3 pruefe.py`, with planted errors `python3 pruefe.py --probe`.

## The finding in three sentences

1. **The calendar says whose home it is, the pictures say only which dwelling it is.** The parents' living room, the partner's kitchen and an own second flat all come back in the same way; no picture shows who lives there.
2. So the commuter of E30-226 needs no pictures at all: every week for more than two months is enough, also when the flat was never photographed inside.
3. Pictures change a value in 12 of 93 cases. If Fuchs says yes to all four parts below, they still decide four things: a library too short for the calendar, a fresh move, a van or boat, and regular stays with changing rooms.

## The rule, to be applied by hand

**Step 0, clean up.** Strike out photos other people sent; rooms from a stay with mostly sent photos do not count. Places within 30 km are one place (E30-91 R1). A room or pet seen at three places, or at two places in turn, *travels* (van, boat, dog, hotel chain): strike it. What is left is a **sign of a dwelling**: one room, or one pet that is only ever seen there, in at least three separate stays. One long stay proves nothing. Office and shop are no dwelling.

**Step 1, main home.** It is where everyday life is by time and place, as in A249: five photo days over more than two months, or five with two returns. After a move the old one ends with its last everyday day (E30-83). Where that is not enough yet, pictures may settle two things, both only after a month:
- the same room before and after being away: home (U01);
- furniture of the old home stands at the new place and the old home was not seen since: moved (J03).

Everything else stays open until the answer. A strange or a missing room never takes a home away.

**Step 2, a second place.** Count arrivals; holidays elsewhere in between do not count.

| | How often there | Pictures | Value |
|---|---|---|---|
| a | at least three arrivals in four weeks, for more than two months | not asked | second home from the first week to the last (E30-226); only by day, without a night: everyday life, but no home (E30-91 R7) |
| b | less often, but at least a third of the time for more than half a year | sign of a dwelling **and** at least half of the time | second home |
| | | anything else | `offen`, question part 2 |
| c | about every second week, for more than two months | sign of a dwelling | `offen`, question part 3 |
| | | none | trips |
| d | everything rarer or shorter | not asked | trips, however well the rooms are known (E30-50, 52, 53, 72) |

**Step 3, no home known.** Everything is a trip (E30-172). Only a town with more than two months in one go and half of the whole time is `offen` (E30-106 no. 2), and a trip if its rooms travel (E30-106 no. 1).

**What pictures may never do:** turn a sure day at home into a trip; turn a sure trip into a day at home; make the first home of a library with fewer than five days at home. `pruefe.py` works out every case a second time without pictures and checks the first two.

My readings, not Fuchs' words: "every week" = three arrivals in four weeks; two months = 61 days; the third, the half, the half year and the month.

## How to read the file

- `daheim` = everyday life, no trip. `reise` = away from home; three stays of up to three days within a year may go to a place album instead (E30-50, then named in `regeln`). `offen` = do not compare. How stays are grouped into trips is not compared.
- `soll.ohne` = home question not answered, `soll.mit` = answered (`ort`, `seit`). `zuhause` lists every home with `von` and `bis` (`null` = still); `"offen": true` = may be missing.
- **`bei_ja`** = the values after a yes to all four recommendations. It is there only where they differ from `zeiten`.
- `zwilling`: `gleich` says what is equal (`zeiten` or `bilder`), `wert` whether the values must be equal or differ.
- `bilder.raeume` and `tiere`: only "same or not the same" may be fed to the app. The names (`klinik-1`, `buero-1`), `art`, `titel` and `grund` are for the reader. The check uses `art` only for "alltag", and wants to see that home too.

## Groups

| Group | Cases | Expected and why | `offen` |
|---|---|---|---|
| one-home | A01–A05 | home stays home with and without pictures; five scattered days are enough | A04, A05: three single days could be visits, the same sofa does not tell |
| two-weekly | B01–B06 | 8 weeks trips, 11 weeks home; three weeks of four home; a new hotel every week changes nothing | B06, two weeks of three: part 2 |
| other-weekends | C01–C05 | every weekend home, every third trips, changing rooms trips | C02, every second in one flat: part 3 |
| shifts | D01–D06 | 14/7 and 7/7 for ten months in one room home; four months, or three holidays in a row, trips (E30-72) | D02 nothing seen, D03 changing rooms: part 2 |
| student | E01–E03 | weekly at the parents: both home; monthly, or ten weeks in summer: trips (E30-83) | none |
| partner | F01–F04 | weekly home, later monthly visits to the same flat trips again | F02: part 3 |
| parents | G01–G04 | monthly trips; the only room in the library is the parents': still no home | G02: part 3 |
| holiday-house | H01–H04 | six stays a year trips, own house or not; every weekend of one winter: home, read literally | H03: part 3 |
| favourite-town | I01–I04 | same room five summers: trips, also without one photo at home; a hotel chain is no dwelling | none |
| move | J01–J07 | both everyday lives stay; furniture proves a move after a month; the sofa given to the parents moves nobody; ten days beside a look-alike sofa stay a holiday | J04, J05: five weeks, unknown rooms; the dog proves nothing |
| redecorated | K01–K03 | all rooms new: home stays home | none |
| no-indoor | L01–L04 | the best photographed flat is not therefore the home | none |
| sent | M01–M05 | sent rooms never make a home and do not end a holiday | M01: no rule how sent photos of a place one never was at are shown |
| pets | N01–N04 | a pet that travels says nothing, one that lives there counts like a room | N04: part 2 |
| van-boat | O01–O05 | the van is one trip, even five months in one town; the boat does not speak for its harbour | O03: five of nine months in one flat, needs the answer; O05: part 3 |
| clinic | P01–P04 | ten weeks in one room: time away, no home; twelve weeks with weekends at home: no trips, read literally | none |
| work-flat | Q01–Q03 | weekly, never photographed inside: home | Q03, every second week: part 2 |
| two-flats | R01–R04 | one town, one home; 32 km away the rules for a second place count | none |
| friends | S01–S03 | grandparents every summer trips; friend's flat weekly home, every five weeks trips | none |
| office | T01–T04 | commuting by the day: no trip, no home; every second Wednesday: a day out | none |
| new-phone | U01–U06 | back in the same kitchen after a holiday: home; the first town is not home because it is first | U02 one return, nothing seen; U03, U04 one block of five weeks |

Hard readings, correct by the rules but worth knowing: ten weeks in a clinic are a "trip" (P01), a student's summer at the parents' too (E03), and twelve weekends in the own ski hut are not (H04).

## Question for Fuchs (one card, four parts)

**Wann ist ein zweiter Ort für Albumist ein Zuhause?** Albumist erkennt eine Wohnung wieder, aber nicht, wem sie gehört. Darum zählt, wie oft du dort bist.

1. **Jede Woche dort, länger als zwei Monate, egal bei wem** (eigene Wohnung, Partner, Eltern, Hütte).
   Empfehlung: zweites Zuhause. Für dich: Diese Tage sind keine Reisen mehr, und Albumist fragt nicht. Urlaube woanders bleiben Reisen.
2. **Nicht jede Woche, aber mindestens ein Drittel der Zeit und länger als ein halbes Jahr** (zum Beispiel 14 Tage Schicht, 7 Tage daheim).
   Empfehlung: auch ein zweites Zuhause, außer du schläfst jedes Mal in einem anderen Zimmer. Für dich: Nicht jede Schicht wird eine Reise.
3. **Seltener** (jedes zweite Wochenende beim Partner oder den Eltern, das eigene Ferienhaus).
   Empfehlung: Das bleiben Reisen, auch wenn Albumist die Wohnung wiedererkennt. Für dich: Es verschwindet kein Urlaub; „Bist du hier öfter?“ kommt dort wie bisher.
4. **Tage, die schon vorbei sind.**
   Empfehlung: Die Regel gilt auch für sie, ab der ersten Woche an dem Ort. Für dich: Vorgeschlagene Reisen aus dieser Zeit fallen weg, Albumist zeigt dir vorher, welche. Alben, die du schon angelegt hast, bleiben, und kein Foto geht verloren.

If he answers part 3 the other way ("zählt als Zuhause, wenn es dieselbe Wohnung ist"), C02, F02, G02, H03 and O05 become `daheim` and pictures decide every such life; C03, F03, M05 and O04 stay trips.

### What a yes means for days already lived

- A second home counts from the first day of the first of these stays to the last day of the last one. It still lasts if it was seen in the last five weeks (my reading).
- Days there and up to 30 km around it in that time are everyday life. Visits before and after stay trips (F04).
- The first two months show trips with the old question (E30-72). When the two months are over, these change too, not only the days from then on.
- A trip that starts from the second home counts from there: 30 km from **both** homes.
- Trips somewhere else keep their days. Albums already made, played films and an earlier "Nein, das sind Reisen" stay as they are.

## What must never happen

1. Worse than today where the pictures say nothing: no indoor photos, no permission, analysis not finished. Then the calendar alone gives the value (A02, G04, L01, Q01, T03).
2. A holiday disappears because its room is well known (I01, I03, D05, H01) or its furniture looks like the own (J07, I04).
3. A home disappears because its rooms are new, strange or never seen (K01, L03).
4. A silent change: every change to a suggestion already shown is visible beforehand and can be undone; albums change only on a tap. A second home found by itself is listed under "Dein Zuhause" and can be removed there.
5. A photo without a place: every photo of a day that is no trip any more is still in the place album or "nicht sortiert".
6. The result depends on the order or number of analysed photos: half an analysis decides nothing about homes.
7. A room, a pet or a fingerprint of one leaves the iPhone, or appears in the diagnosis.

## Where Fuchs' rules contradict each other

1. **E30-106 no. 6** (many weekends in one flat: only ask) against **E30-226/229** (weekly = two homes, no question). For every weekend I took the younger one; for every second weekend nothing decides: part 3.
2. **E30-72** (who commutes by the week sees trips with "Bist du hier öfter?") against **E30-229** (no question about commuting). Open for shifts (part 2) and for the first two months, where I kept E30-72.
3. **E30-53** ("Nie ausblenden, nachfragen") against **E30-226**: twelve ski weekends in the own hut look exactly like commuting, so they are hidden without a question. Part 1 says it openly.
4. **E30-50** (three short stays a year go to a place album) against **E30-53/72** (always trips). Already question 5 of A249, still open; both accepted here.
5. **E30-106 no. 2** (months in a confirmed flat elsewhere are everyday life) against **E30-83** (up to a year away with a return is time away). No clash without an answer, therefore P01 and E03 are trips.

## The check

`pruefe.py` works out every value and every home from times, places and pictures and compares. I set the values by hand per kind of stay before the rule was coded. The first comparison showed no differing value, only one end date in three cases (a counting slip of a day) and one reason that was too short; I03 and M03 later turned red because a new check was too strict, and I corrected the check. Rule and values have the same author: agreement shows that the file is consistent, not that the rule is right.

- Result: **GREEN, 93 cases: 666 `daheim`, 368 `reise`, 234 `offen`** (93 of them part 2, 102 part 3, 39 undecidable). After four yes: 744, 485, 39.
- Probe: **4,411 wrong values planted, 4,411 caught**: 3,346 single values, 568 changes to homes, 63 holiday towns as home, 368 trips labelled as everyday life, 53 wrong twin claims, 13 times the pictures of the twin.
- Every limit has cases near it: moving one limit turns B03/B04 (two months), B05/B06 (weekly), D04 (half a year), J03 (a month), C02 (fortnight) or K03/R03 (30 km) red.

It cannot judge whether a reading is right or an `offen` justified; that is my judgement. It also cannot say how well a program recognises a room: the file assumes "same room" is known without error, except for look-alikes (I04, J07).
