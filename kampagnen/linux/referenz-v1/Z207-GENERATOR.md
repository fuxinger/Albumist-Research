# Z207 – gezieltes Generatorprofil (Vorschlag an Claude)

Ausgangslage: RandomLibraryTests am App-Pin c923e8e erzeugt höchstens sechs zunächst ausgewählte Reisemonate, teilweise eine zweite Reise an ein anderes Ziel. Ziele werden zufällig verteilt. Die Heimat hat über rund 1.035 Kalendertage gewöhnlich alle 1–4 Tage Fotos (vor Ausnahmen mindestens rund 259 Fototage), also kaum die konkurrierende Dichte bei sehr wenig Heimatfotos. Mehrfachbesuche desselben Orts mit schwacher Heimatbasis werden nicht garantiert. Die Entscheidung E30-53 nennt die fehlende Abdeckung explizit. Dies ist eine Diagnose der Fixture, keine Aussage aus dem TripDetector.

## Empfohlen: neues, separat benanntes Profil z207-stratified

Alte Seeds und Regressionen 230/582/967/1667/1830 unverändert lassen. Nicht nur mehr zufällige Seeds ausführen: das würde den seltenen Strukturfall nicht garantieren. Ein kontrolliertes Profil pro Stratum, danach deterministische Variation innerhalb des Stratums. Seed und Profil getrennt exportieren. Keine Privatgeodaten.

| Achse | Vorgegebene Fälle |
|---|---|
| Anzahl getrennter Ankünfte am selben Ziel X | 0,1,2,3,4,5,6,7,8,9,12; jeweils separat nachweisbar |
| Dauer | 4/7/9 Tage Urlaub; Gegenkontrolle 1/2/3 Tage; gemischte kurze und lange Besuche |
| Heimat H | dicht wie bisher vs. nur 2 bzw. 3 Fotoblöcke/Jahr, sonst keine Heimfotos; X viele Fotos/Tag; tatsächliche Heimkehr auch ohne Foto als Generatorwahrheit |
| Zeitfenster | eindeutige Innenfälle; letzter Start Tag 364/365/366 bei Eintagesfällen; bei langen Besuchen Dauer vollständig im Fenster als Kontrolle; Mehrjahresfälle |
| Ort | gleicher Zielcluster, z.B. <=1 km Jitter; 4.9/5/5.1 km, zwei getrennte Ziele, Verkettung X–Y–Z |
| Nutzerantwort | keine vs. explizit Heimat / Alltag; zwei gleichartige Fotomuster mit unterschiedlicher bezeugter Antwort; keine Antwort aus wahrem Zweck erfinden |

Minimaler Z207-Grenzfall: synthetische Heimat H, X >400 km entfernt, vier jeweils 4-tägige Urlaube ab Tag 5,85,165,245; je X-Tag 8 Fotos, zwei kurze Fotoblöcke an H pro Jahr, genügend Rückkehrzeit zwischen Besuchen. Alle X-Fotos innerhalb 1 km; keine bestätigte Heimatantwort für X. Erwartung: vier getrennte Urlaubsgruppen bleiben sichtbar; Rückfrage zu X erforderlich. Kontrollpaar: drei lange Urlaube; drei kurze Besuche an X (E30-50); vier lange mit dichter H-Basis; acht lange mit spärlicher H-Basis. Bei exakt 5 km/365 Tagen keine neue fachliche Konvention festlegen.

Keine Vollkartesische Explosion: zuerst Minimalfälle + einzelne Grenzvariation; danach paarweise Kombinationen für Zahl × Dichte × Dauer und explizite Mischfälle; Seed-Jitter nur innerhalb der geprüften Bedingungen. Orts- und Jahresfenster aus Generator-Truth vor dem App-Lauf ausrechnen; tatsächliche Heimkehr nicht als zusätzliche Aufnahme erfinden. Normale Swift-Analyse bekommt ausschließlich Assets, Alben, Settings und die wirklich simulierten Antworten, niemals Truth.

## Abnahme (erst nach Umsetzung durch Claude)

1. Pro Stratum Generatorbelege: Anzahl distinkter Ankünfte, max. Zielabstand, Zeitspanne, Urlaubs-/Kurzreise-Dauern, Home-Fototage/-Blöcke, Antwortstatus; Fixture-Hash und Profil. Nullabdeckung ist offen, nicht grün.
2. Test-only Beobachtung der tatsächlich erreichten Heimat-/Wiederkehrentscheidung und Rückfrage (erreicht/nicht erreicht, keine Produktänderung). Eingabe N=4 allein beweist keine Pfadabdeckung. Bei heutiger Implementierung, die Unterdrückungsregel nicht mehr enthält, stattdessen ihren fachlich entsprechenden Kandidaten-/Rückfragepfad nachweisen; keinen alten fehlerhaften Zweig reaktivieren.
3. Pro Stratum echte Urlaube ausgelassen / alle belegten Urlaube; falsche Heimreisen / Heim-Aufenthalte; fehlende Rückfrage / erwartete Rückfragen; Unterschiede Referenz/Swift; unbekannte Fälle separat. Keine feste Besuchszahl als neue Heimregel.
4. Später dieselben Fixture-Bytes auf Swift und Python und ggf. x64/ARM prüfen; keine neuen Jobs, App-Änderungen oder Kampagnen durch diesen Vorschlag.

Eigene Python-Fälle decken die genannten zentralen N-Strata und Nachbarschaftsgrenzen bereits ab. Swift-Generatorprofil und dessen tatsächliche Pfadabdeckung wurden hier nicht ausgeführt.
