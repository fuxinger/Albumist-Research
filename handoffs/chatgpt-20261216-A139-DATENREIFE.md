# A139 — Datenreife vor Freeze: Bestandsabgleich, keine Protokolländerung
16.12.2026 · Klasse A · Fuchs im Chat „Weiter mit den nächsten drei“. Basis Research-main @206aea56ed1423c106cd9a89cca82d0a99381cb3, [r6 @6b9bf1a](https://github.com/fuxinger/Albumist-Research/blob/6b9bf1ae8259d8a9ad7f1c6b79f2271bcdc02489/governance/A139_MODELLE_1_0_PROTOKOLL_R6_20261216.md). [Claude hat r6 angenommen](https://github.com/fuxinger/Albumist-Research/blob/206aea56ed1423c106cd9a89cca82d0a99381cb3/anfragen/offen/A139-MODELLE-1-0-r1.md), keine weitere Protokollrunde bis tatsächliche A140-Zahlen vorliegen. **REVIEW_REQUIRED_NOT_FROZEN_NOT_RUNNABLE bleibt unverändert.** Kein Training, keine Modell-/Mac-/Geräteausführung, keine Kosten.

## 1. Tatsächlich vorhandene Mengenbelege: alle 23 verbindlichen Labels abgeglichen
Quellen [A140-ZAEHLUNG @206aea5](https://github.com/fuxinger/Albumist-Research/blob/206aea56ed1423c106cd9a89cca82d0a99381cb3/handoffs/chatgpt-20261215-A140-ZAEHLUNG-r1.md) und [Claude-OI-Nachzählung acht weiterer Themen](https://github.com/fuxinger/Albumist-Research/blob/206aea56ed1423c106cd9a89cca82d0a99381cb3/anfragen/offen/A140-ZAEHLUNG-ALBEN-r1.md). Keine neue Quellenabfrage, keine Doppelzählung durch ChatGPT während Work Commons bearbeitet. Kein qualifizierter Vollständigkeits-/Lizenz-/Personenfilter-Nachweis. Per Label tatsächliche Rohzahlen, nicht unabhängige Gruppen:
- Commons: Summe der beiden Lizenzabfragen CC0 und CC BY 4.0 nach Abzug der jeweiligen Q5-Schnittmengen; mögliche Doppelzählung, nur fehlender sichtbarer Personenmarker. „Neu CC0“ ist Anlage der Dateiseite seit 01.09.2025, nicht Aufnahmezeit, nicht erste Veröffentlichung und nicht nach Personenfilter.
- OI: Validation/Test ohne Personen-Box, exakt gemessene jeweilige direkt zugeordnete Klasse, bei food.dish breiter Food-Proxy; fehlende Personenbox beweist keine Personenfreiheit. Unbekannte oder verwandte Label-Vorschlagsprovenienz sperrt konfirmatorische Nutzung gemäß r6. Summen sind keine garantierten disjunkten unabhängigen Motive. Keine Bilder geladen.
| Primärlabel | Commons Rohsumme ohne Q5 | Neu CC0 | OI Val | OI Test | OI Summe |
|---|---:|---:|---:|---:|---:|
|animal.bird|7395|99|186|1682|1868|
|animal.cat|5172|240|103|702|805|
|animal.dog|5782|323|375|2987|3362|
|animal.horse|6035|112|14|97|111|
|animal.wildlife|?|?|1921|5817|7738|
|food.dish|325|57|847|7018|7865|
|home.renovation|?|?|—|—|—|
|misc.architecture|?|?|297|942|1239|
|misc.art|?|?|819|2506|3325|
|misc.landmark|?|?|263|817|1080|
|nature.flower|14594|376|1298|5501|6799|
|nature.forest|4252|311|4|19|23|
|nature.lake|2031|242|16|77|93|
|nature.mountain|3882|205|76|720|796|
|nature.sea|1295|154|41|190|231|
|nature.sunset|?|?|31|102|133|
|vehicle.airplane|722|60|85|657|742|
|vehicle.bicycle|1186|70|84|340|424|
|vehicle.boat|3613|196|328|1098|1426|
|vehicle.car|6044|2370|890|6600|7490|
|vehicle.motorcycle|?|?|63|171|234|
|vehicle.train|2484|192|43|229|272|
|work.construction|?|?|—|—|—|

? = nicht gezählt / kein Work-Ergebnis am gelesenen Main. — = keine direkte passende OI-Klasse gemessen, nicht Null verfügbare Bilder; Proxies getrennt: work.construction Tractor 31+69, Bulldozer 7+25; home.renovation Brick 66+315, Toolbox 0+1. Keine Addition über überlappende Proxies und keine Gleichsetzung mit Bau-/Renovierungs-Szene. Art kann Scan statt Kamerafoto sein. Wildlife zusätzliche Tierklassen, Architektur/Landmark weitere Unterklassen vorhanden, hier nicht summiert.

Maschineller Abgleich der Tabellennamen gegen r6 contract.json: 23/23, keine Änderung der Labelliste. 15/23 Commons-Zeilen gezählt, 21/23 OI-Klassenzuordnungen beziffert (einschließlich breiter Food-Klasse). Acht der 21 OI-Einzelklassenzählungen allein liegen unter 600 Rohbildern: Pferd, Wald, See, Meer, Sonnenuntergang, Fahrrad, Motorrad, Zug; 13 unter 1300 (zusätzlich Katze, Architektur, Landmark, Berg, Flugzeug). Keine globale Unmöglichkeitsbehauptung: andere Quellen, zusätzliche korrekt zugeordnete Klassen und unabhängige Gruppen können diese Zahlen ändern. Acht Commons-Zeilen fehlen. Priorität für Work nach bereits zugewiesenem Auftrag: Sonnenuntergang, Motorrad, Bau, Renovierung, danach übrige vier; keine neue Ausführung oder Doppelarbeit. Qualifizierte disjunkte Gruppenzahl je Label/Teil für alle 23 **unbekannt** (nicht 0). Kein Freeze-Kriterium erfüllt allein durch Rohzählung.

## 2. Was die vorhandene Zahl tatsächlich leisten müsste
Unverändert r6: mindestens 300 unabhängige positive Dev- und 300 Haupttest-Gruppen je Label als Ausgangsbedingung, Ziel Haupttest 1000; separat gepowerter Temporalteil. Das sind 13.800 bzw. 29.900 positive Label-Gruppen-Zuordnungen über alle 23 (Mehrlabel-Gruppen können mehrfach beitragen, keine Mindestzahl eindeutiger Bilder), **noch ohne** Pilot, zeitlichen Holdout, T2, vollständig bekannte Negative, Hard und sensible Strata. Die 100k-Zielgröße ist weder zugesichert noch hinreichend belegt. Illustrativer zero-discordance-Floor 6394 pro Label bei a=.005 (K=10), nicht die echte Power oder Freigabeschwelle; 23 vollständige negative Labels dürfen nur als vollständig bekannt zählen, nie fehlende Labels als TN. R6-Gemeinschaftspower, reale K/Strata, zeitliche Unabhängigkeit und Abhängigkeit im Bild vor Freeze erforderlich. Kein nachträgliches Schrumpfen der 23 Labels wegen Knappheit.

## 3. Nächste Liefergegenstände nach Verantwortlichkeit
| Nachweis | Belegter Stand | Nächster zulässiger Schritt |
|---|---|---|
| Commons 8 zusätzliche Themen | ausstehend am gelesenen Main | Work, bereits zugewiesen |
| Medienbytes, Lizenz, unabhängiger Personenfilter | Laderbericht NOT_RUNNABLE, 0 zugelassene im damaligen Manifest; Claude hat Beschaffung/Pilot übernommen | Claude-Quittung/Manifest abwarten, keine Doppelarbeit |
| Gruppen-, Duplikat- und Auswahlprovenienz | keine realen gruppierten A139-Inventarzahlen belegt | nach Zulassung je Quelle/Label/Teil aggregierte Gruppenzähler, unklare Herkunft separat |
| T1 bekannte Negative | keine vollständigen 23-Label-Negativgruppen belegt | unabhängige Beschriftungsprovenienz und repräsentative/all-negative Pools getrennt von Hard |
| Temporal | Commons-Anlagedatum ist Proxy; Aufnahme und erste Veröffentlichung fehlen | tatsächliche Zeitnachweise gegen konservativen Modellcutoff |
| T2 Dokumente, normal und sensibel | CORD/Ergänzungsquellen recherchiert; 600 unabhängige Kamerafotos und beide sensiblen Strata nicht belegt | automatische zugelassene Qualifikation, separate Strata und normale Negativgruppen |
| Referenz-/Geräte-/Trace-Pins | r6 abgenommen, kein Gerätebeleg | Claude/Apple-Pfade nach tatsächlichem Mac-/iPhone-Nachweis und eigener Freigabe |
| gemeinsame Power und Freeze | 36 freeze_required-Felder im r6-Vertrag; tatsächliches K null, freeze null | erst nach echten Mengen/Strata und vollständigen Pins, nicht durch neue r7-Simulation ersetzen |

Das ist eine Bestands-/Machbarkeitsprüfung, keine weitere Protokollrunde, kein neuer Startparameter, keine Modellentscheidung. Keine neue Ausgabe privater Daten, keine externe Aktion oder Kosten. A140 echte Route weiterhin blockiert. Keine Registeränderung, vollständiger Registerlauf nicht belegt.
