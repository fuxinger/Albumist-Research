# Teil 58 · Gassen am Hang

**Die Hausplatten erzeugen die Stufe.** In der 4 m breiten Modellgasse am 30-%-Hang steigt der Boden zwischen den zwei mittleren Messpunkten um 4,75 m. Nach der Korrektur liegt die ganze Querlinie auf 100 m. Auf echten Höhen sinkt der mittlere Fehler um 84 %. Das Ziel fürs Quergefälle ist im 2,5-m-Raster noch verfehlt.

## Ursache und Eingriff

Die Höhe des nächsten Hauses (40. Perzentil) gilt auch vor der Fassade. Bis 1,9 m Abstand lässt die Böschung keine Abweichung zu. Beim Wechsel zum Nachbarhaus wechselt der Bezug abrupt. Die zweite Fahrbahnkorrektur hilft nur an erfassten breiten Straßen. Der Versuch ohne Straße reproduziert den Sprung allein durch die Häuser.

Querprofil in Metern von der unteren zur oberen Fassade, Abstand 0,5 m, erste Probe 0,25 m vor der Wand.

| Stand | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Vorher | 97,225 | 97,225 | 97,225 | 97,250 | 102,000 | 102,025 | 102,025 | 102,025 |
| Nachher | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |

Bei Relief bleibt der Abstand zum Haus erhalten. Vermessene Höhen haben dort Vorrang. Auf grobem Boden sucht der Patch zwischen gegenüberliegenden Wänden das kürzeste von vier Querprofilen bis 8 m. Er liest die Höhe in der Gassenmitte ab und folgt ihr längs. An der Fahrbahn gilt deren Höhe, bei scharfen Sprüngen der Ausgangsboden. Kartierte Treppen gehen nicht in das Straßenbett ein.

Bei gewöhnlichen Häusern folgt der Wandfuß dem tiefsten Rand, der Geschossbeginn mindestens dem höchsten. Proben im Abstand von höchstens 1 m und nahe den Ecken erfassen auch Wellen zwischen den Eckpunkten. Das kann Dächer anheben. Brückenhäuser und Sonderteile sind ausgenommen.

## Prüfergebnis vom 2. Januar 2027

72 Fälle mit 5, 15, 30 und 45 % Gefälle, sechs Breiten von 1,5 bis 8 m und drei Hangrichtungen, Raster 0,5 m. Mittlerer absoluter Fehler gegen die längs geneigte Mittellinie 1,784 → unter 0,001 m. Das 95. Perzentil des auf 4 m umgerechneten Querfehlers sank von 16,20 auf 0,00 m. Schmale Profile verstärken bei der Umrechnung den alten Sprung.

In 144 Modellhäusern nach dem Patch kein schwebender Fuß, keine verdeckte Traufe und kein Boden über dem Geschossbeginn bei Proben alle 25 cm. Ebene innerhalb 1 cm. Die geprüften Sprungkanten an Mauer, Terrassen, Fluss, Meeresklippe und Brückenkopf blieben am selben Rasterpunkt. Auch Kreuzung, Platz, Treppe und Fahrbahn geprüft. Vorher scheiterten vier neue Tests und fünf Teilfälle, danach bestanden 13 Tests und fünf Teilfälle einschließlich sechs bestehender Tests.

### Amtliche Höhen als Gegenprobe

Je 1 km². DGM1 auf 2,5 m flächengemittelt, nach dem Richten linear auf 1 m zurückgerechnet und mit dem ursprünglichen DGM1 verglichen. 22 064 achsenparallele Profile zwischen Gebäudegrundflächen, 2–8 freie Rasterpunkte. Keine Straßenliste. Auch Höfe und schräge Zwischenräume können mitzählen. Die Mitte liefert den Höhenfehler, die Enden über höchstens 4 m den auf 4 m normierten absoluten Fehler der Höhendifferenz.

| Ort | Profile | Mittlerer Fehler vorher → nachher | Querfehler P95 vorher → nachher | Bis 0,5 m danach |
|---|---:|---:|---:|---:|
| Monschau | 1 754 | 0,893 → 0,137 m | 5,01 → 1,15 m | 81,6 % |
| Wuppertal | 9 758 | 0,500 → 0,081 m | 3,05 → 0,70 m | 91,2 % |
| Siegen | 10 552 | 0,671 → 0,107 m | 3,98 → 1,09 m | 84,0 % |

Zusammen 0,613 → 0,098 m und 44,4 → **87,0 % statt 95 %**. Auf dem nativen 1-m-Gitter bleiben die Messwerte unverändert. Das ist eine Erhaltungsprobe. Beim Vergröbern verschwinden schmale Kanten bereits vor der Korrektur. Echte Fenster und die Ansicht von Siena wurden nicht geprüft.

Zeitprobe mit 1 408 Häusern und 22 Straßen, Median aus neun warmen Durchgängen für Boden und Hausgeometrie ohne Filmrendering. 0,663 → 0,592 s, RSS-Spitze 323 308 → 325 416 KiB (+0,65 %, Gleichstand nicht belegt). Einzelne reine Bodenmessungen überschritten +10 %. Keine Garantie für ganze Orte.

Basis `a231r/programm/` bei `7b1f1e649ce7a9556d9b84e8f991a83e5635a460`. [Nachstellen, Quellen und Lizenz](PRUEFUNG.md) · [Einzelmessungen](messwerte.json).
