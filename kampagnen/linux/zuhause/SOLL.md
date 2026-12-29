# A249 · Home and holidays: expected values before the app's result

29.12.2026, 23:36 German time. **I did not see the app's code (`Sources/`, `Tests/`) or any result of the app; these values come only from the rules and the invented lives.** Sources: `docs/DECISIONS.md` and `docs/KNOWN_LIMITATIONS.md` of the app, [umzug](../umzug/SOLL.md), [lebenslaeufe](../lebenslaeufe/SOLL.md), [H5](../referenz-v1/H5-Z223-Z228.md). All lives are invented, towns are public city points.

[faelle.json](faelle.json): 91 cases, 541 stays, about 79,000 photos. Check: `python3 pruefe.py`, with planted errors `python3 pruefe.py --probe`.

## Rules in my own words

1. A holiday is always a trip, with no, few or many photos at home; without a reliable home none is assumed, never the holiday town (E30-172, replaces E30-91 R10). Until the answer a day at home may then stand as a trip.
2. Coming back to the same place again and again does not make it a home; the app asks, it does not hide (E30-52, 53, 58, 72, 73).
3. Up to a year away with a return is time away, a trip; longer is living there (E30-77, 83). Leaving without a return is a move. A Christmas visit is no return (my reading, question 2).
4. After a move everyday life there is home, visits to the old home are trips; everyday life before the move stays everyday life. After the answer the place is not home before the move-in day (E30-91 R9).
5. From 30 km it is a trip (E30-91 R1), under five photos it is none (E30-110 no. 6). Life without a home is one single trip (E30-106 no. 1).

**Reading "reise":** away from home. Three short stays (up to three days) in one town within a year may go to a place album instead (E30-50). That counts as "reise" here; these cases carry `E30-50` in `regeln` (V08, Z08, and Z06, which is open). If the comparison looks at finished albums, accept the place album there. How stays are grouped into trips is not compared.
**`art`:** alltag, urlaub, besuch (visit), auszeit (up to a year away with a return), zweitwohnung, unterwegs (on the road), fehler (wrong clock). Only for the check, never feed it to the app. With `"ort":"keins"` the block `mit` has `zeiten` but no `seit`.

## Groups

| Group | Cases | Expected | "offen" and why |
|---|---|---|---|
| no-home | N01–N11 | home "keins", every stay a trip, also the newest | none |
| rare-home | R01–R12 | holidays always trips; five or more spread days at home (R05, R07, R10–R12) are a sure home | home days in R01–R04, R06, R08, R09: one to three days, one bunch, or only Christmas also fit a visit |
| short-library | K01–K09 | 90 days (K05) or 40 days with two returns (K07) are home; the stay elsewhere is a trip | K01–K04, K06, K09 home days: one block in one town looks the same as K08, which is a holiday |
| move | M01–M17 | both everyday lives "daheim", all visits and holidays trips, new home every 3 to 90 days | M06, M07, M09: too little seen after the move; M13: exactly one year, open also after the answer |
| before-move | V01–V11 | the earlier visit is a trip, before and after the answer | V09 before the answer: no photo at the old home between visit and move |
| second-home | Z01–Z08 | 3 to 12 visits a year and three winters are trips, one home | Z06, every weekend for seven months: second everyday life or short trips; open also after the answer |
| long-stay | L01–L07 | one to eleven months with return: trip; fourteen months: living there | L02 no return yet; L07 only three weeks back: return or visit |
| clock | U01–U07 | the wrong date changes no other value and no home | only the single misdated photo away from the present home (U02–U04) |
| sizes | G01–G03 | same as M01 and R10 with 3,282, 10,008 and 9,880 photos | none |
| ten-towns | T01–T06 | before the answer no home, after "Kein Zuhause" all of it a trip; three years of everyday life before it stay "daheim" (T04) | T03 before the answer: three months per town; T06: five of nine months in one town (question 3) |

Near places on purpose: M17 (57 km) and V11 (55 km), marked "near" in `titel`. All others are more than 150 km from every home.

## Older cases A01 to D04 after E30-172

- **A01–A10, B01–B04:** hold unchanged (biography = expected). A10, first months in Vienna: see question 1.
- **C01–C06:** `immerReise` counts, `r10` is out. Its "Alltag" for the one to three days in Konstanz (C02–C04) holds after the answer; before it I would not compare those days.
- **D01–D04:** `korrigiert` counts already before the answer, `r10` is out. The same caveat for the one to three days in Konstanz. The month suggested by E30-89 is untouched.

## The check

`pruefe.py` builds the homes of every time from the everyday stays plus the answer and tests format, dates, distances, photos left per stay, returns, the one-year limit and visible proof for each sure value. It is green on this file. The probe plants one wrong value at a time (single values, both blocks at once, a holiday town as home, a shifted move-in day): 1544 wrong values planted, 1544 caught. Seven other errors planted by hand in copies (town 56 km away, a stay of 14 months, a missing rule, wrong photo number and others) all turned it red. It cannot judge whether an "offen" is justified; that is my judgement.

## Questions for Fuchs

1. **Lived there, moved away for years, came back (M14, L05, umzug A10):** taken literally, E30-91 R9 makes the first years there a trip after the answer. Recommendation: long everyday life there stays everyday life, only short stays before the day are trips. Expected so here.
2. **Does a visit at Christmas restart the year of E30-83 (M14, three years in London)?** Recommendation: no, only a real return counts. Expected so here.
3. **"Kein Zuhause", but five of nine months in one town (T06):** E30-106 no. 1 says one single trip, KNOWN_LIMITATIONS treats two months and half of the time as home. Recommendation: keep the limitation as it is and write it into the rule. Open here.
4. **New phone, only one town so far (K01–K05): from when is it home without an answer?** Recommendation: from two months, the same limit as in question 3; the home question comes anyway. 40 days are open here, 90 days sure.
5. **Every weekend in a second flat (Z06), no answer yet:** E30-50 says place album, E30-72 trips with the question, KNOWN_LIMITATIONS (Z260) everyday life without a question. Recommendation: place album plus the one question of E30-106 no. 6. Open here.
