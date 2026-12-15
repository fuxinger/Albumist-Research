# A137-Z231-URSACHE/r1 – Seed 188395, zwei Sydney-Reisen

Basis App 398df90a321d01e622640f4dcf0b2e09e34871c5. Lokale Rekonstruktion des Zufallsplans mit Swift-Standard-RNG und aus Git gelesenen Generator-Konstanten, keine App-Ausführung. 1.804 Fotos, 10 Reisen, 328 Heim-Fototage x3, 13 ohne Ort, 3 Screenshots, 0 Alben – alle beobachteten Kontrollzahlen exakt. Beide Nulltreffer reproduzieren ihre Daten/Anzahl. Die folgenden Zahlen sind aus synthetischem Generator, nicht aus privaten Daten.

| Start (UTC) | Tage | Ziel | Fotos |
|---|---:|---|---:|
| 13.01.24 | 5 | Athen | 40 |
| 20.01.24 | 4 | New York | 76 |
| 04.02.24 | 6 | Florenz | 60 |
| 12.02.24 | 5 | Sydney | 70 |
| 12.03.24 | 8 | Sydney | 48 |
| 11.05.24 | 8 | Sydney | 200 |
| 21.05.24 | 5 | Rom | 65 |
| 05.06.24 | 5 | Sydney | 50 |
| 12.06.24 | 5 | Neapel | 90 |
| 28.11.25 | 5 | Rom | 105 |

Quelle Tests/AlbumistEngineTests/RandomLibraryTests.swift:70–126 (nicht CoreTests); Sources/AlbumistTestSupport/Fixtures.swift:37–44,54–94; LoadTests.swift:15–24. Der Test :178,185–207 prüft nur finale .trip-Vorschläge, 80%-Schwelle, bei 8/5 Tagen keine Routine-Ausnahme. Null bedeutet nicht lediglich Teilung oder Zusammenlegung, sondern kein einziges Mitglied in finaler .trip.

## H1 – konkrete Hauptspur: makeLongStaysWhole kippt beide Reisen wegen Heimat-Ortszeit
Sources/AlbumistCore/Trips/TripDetector.swift:
- :620–629 21-Tage-Lücke/21 Tage Mindestspanne; :840–859 fasst Sydney 11.05.–09.06. zu einem Aufenthalt zusammen, trotz 5 Fototagen Rom und 5 Heim-Fototagen dazwischen.
- :640–676 ein Tagespunkt in Kalenderzone, 15-km-Cluster; :698–716, :766–785 Fenster +/-120 Tage, floor(25%) aller Fototage. 
- :886–897 Langaufenthalt-Korrektur verlangt Heimtage * 5 <= Aufenthaltstage. 5 * 5 =25 >24, daher keine Sojourn-Korrektur. :945ff Kurzaufenthalt-Korrektur nimmt nur Aufenthalte unter 21 Tagen, daher dieser zusammengefasste Zeitraum nicht.
- :722–736 makeLongStaysWhole zählt **alle Fototage im Intervall**, nicht nur Sydney-Tage, und setzt den ganzen Aufenthalt als habitual, wenn >= Hälfte der Tage den Sydney-Cluster in homesByDay haben. 
- :1051–1064 / :169–208: Distanz zu nächstem habitual center wird für GPS-Fotos verwendet. Sydney-Fotos gelten als zuhause, kommen nie in away-Segment.

Eigenständige Tageszählung aus Generator (Tagesort entspricht dem Ort mit meisten Fotos; 37 Minuten Abstand, Start 09:00 UTC, Heimfotos 18:00; keine relevante Tageskonkurrenz). Bei 25 Fotos endet Sydney-Tag 23:48 UTC, in Europe/Berlin drei Fotos auf Folgetag (22:34, 23:11, 23:48 UTC). 19.05. zusätzlicher Sydney-Fototag. Insgesamt 27 Sydney-Fototage statt 26. Im zusammengefassten Zeitraum:
| Kalender | Sydney-Tage | Rom | München | Gesamt | Sydney habitual in Fenster vor Ganzheitsregel |
|---|---:|---:|---:|---:|---:|
| UTC |13|5|5|23|4/23|
| Europe/Berlin |14|5|5|24|13/24|

Berlin: 11.–21.05. Schwelle 28–29, 27 Sydney-Tage unterschreiten; 22.05.–07.06. Schwelle 27 und 08.–09.06. 26, daher 13 der 24 Fototage habitual. 13*2>=24, Ganzheitsregel setzt Sydney auch 11.–19.05. habitual. UTC: 26 Sydney-Tage, erst 06.–09.06. habitual, 4*2<23; Ganzheitsregel entfernt Sydney. **Exakte Plausibilitätskette, noch kein echter App-Test.** Die Pipeline-Kalenderzone, Sojourn-Liste und homesByDay vor/nach makeLongStaysWhole am Originalseed prüfen; bei anderer Zone oder vorheriger Sojourn-Korrektur neu zählen. Zusatzprüfung mit lokalen Mitternachts-Zeitstempeln und dem exakten +/-120*86400-Sekundenfenster ergibt unverändert 4/23 bzw. 13/24. 

## H2 – alternative Stufenhypothesen, gezielte Gegenproben
- Fragmentierung: TripDetector.swift:169–228, 238–248; eine bloße Teilung erklärt bei 25/10 GPS-Fotos pro Tag nicht Null, außer alle Teile zu klein oder später unterdrückt. Prüfe IDs nach Rohsegmenten, TripDetector-Ausgabe, nach :1573–1577 und :1622–1630 AnalysisPipeline.swift (Speicherung), dann vor/nach ProposalEngine.swift:311–316. 
- Routine: ProposalEngine.swift:507–508, 535–557 nur kurze Trips (<=3 Tage), drei Wiederholungen in 365 Tagen/5 km; wäre bei künstlich fragmentierten Teilen möglich. Kontrollfall vier getrennte Sydney-Besuche mit originaler Länge und expliziter Heimat: alle langen Trips behalten; künstlich auf <=3 Tage segmentierte Version mit Routine-Flag getrennt prüfen. 
- Deduplizierung: ProposalCuration.swift:163–212 kann .trip gegen höher priorisierten .frequentPlace bei >=90% Überschneidung verwerfen; nur relevant wenn die Rohreisen vorhanden sind. Kontrollfall gleiche GPS-IDs als Reise und benannter FrequentPlace, dann ohne FrequentPlace. Kein geocoder-only Nulltreffer: unbekannter Ort wird laut ProposalEngine.swift:316–355 als Entwurf behandelt.

## Abnahmevorschlag
1. Seed 188395 mit exaktem Generator und Original-Pipeline ausführen, beide Ziel-ID-Sets über home/away, Segment, Trip, Vorschlag, Curation verfolgen.
2. Gleicher Bestand mit UTC versus Europe/Berlin nur als Diagnose, nicht globale Zeitzonenänderung als Fix. Eine einzige zusätzliche Heim-Fototagesbeobachtung im Mai/Juni und eine mit 22 statt 21 Tagen Abstand als Grenztests.
3. Regressionsinvarianten: die zwei langen Trips müssen je >=80% halten, vier Sydney-Aufenthalte nicht automatisch als Zuhause unterdrücken, tatsächliche Wohnortwechsel/echte lange Aufenthalte und E30-53 nicht brechen. Keine neue Modell-/App-Entscheidung; Claude entscheidet Fix nach Test.

Status ÜBERNOMMEN, konkrete Hypothese und reproduzierter Reiseplan, App-Gegenprüfung offen. Keine App-Änderung, keine externen Läufe.
