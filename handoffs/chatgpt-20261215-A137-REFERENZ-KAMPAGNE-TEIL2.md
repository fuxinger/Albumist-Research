# A137-REFERENZ-KAMPAGNE/r1 — Teillieferung 2: 130.000 Seed-Pläne, Referenzabgleich und Nachtestliste

15.12.2026 · Klasse A · nur synthetisch · Fuchs im Chat „Go“. Basis Research-main 41a5074ca46a698d3f5aa6643fcabdc52b9c5290, [Teillieferung 1 @0ecb139](https://github.com/fuxinger/Albumist-Research/blob/0ecb13975294f347d0a847a6da144c383b63e783/handoffs/chatgpt-20261215-A137-REFERENZ-KAMPAGNE-r1.md). Status: **ALL_130K_PLAN_PROJECTIONS_CHECKED; FULL_V1_SAMPLE_916_CHECKED; FULL_V1_RAW_SWEEP_AND_SWIFT_OBSERVATIONS_PENDING**. Keine App-/externen Läufe, keine neuen App-Fehler aus bloßer Referenz, keine Kosten.

## Methode und Nachweis

Anfrage 2.001–32.000 sowie 100.001–200.000 (jeweils inklusiv): 30.000 + 100.000 = 130.000 verschiedene Seeds. Linux-README am Basis-Pin belegt 100.001–120.000 c923e8e, 120.001–140.000 48ebb12, 140.001–160.000 4aaf984, 160.001–200.000 398df90; historische Kampagnenmeldungen bleiben unverändert. Generatorabschnitt RandomLibraryTests.swift (homes bis pipeline, 5780 Zeichen) bei allen vier Pins gleicher diagnostischer FNV64 5d2a2395a570543e; alte drei Blob 7b09db51a3e38a856431bc15dea4af33b54b3dfc, letzter 7d0a97b61b8c4b35c7fb3d5204f425da44807ca0. Oracle-Bereich auf aktuellem gepinnten Generator rekonstruiert, nicht jeder historische Oracle-Pin belegt. Linux-Läufe Swift 6.4.3; standalone-Gegenprobe zuvor Swift 6.2.1, Originalexport der zehn angefragten Seeds bleibt bei Claude. Keine ungeprüfte Behauptung identischer Standardbibliothek über alle Versionen/Architekturen.

[scan.py @dc763c9](https://github.com/fuxinger/Albumist-Research/blob/dc763c98edf52422ef7407741a08e123ab44c772/kampagnen/linux/referenz-v1/scan.py), Blob 66025ce651b167e4e574f5e037cbbf1a3c39c9f8, SHA256 b14341c1d05334379e57a8cfe5327e3b57c8d2317938ace2ffb397a305cdd74e. Pro Seed exakte RNG-Reihenfolge bis einschließlich Home-Dichte; komprimierte Reisepläne, Fotoanzahl und jittered Endpunkte, tatsächliche v1 group_candidates für alle 130.000, daneben unabhängige vollständige Kombinationensuche und Graphsuche. Gleiche konservative Innenbereichsregel (5-km-Toleranzband und Jahresgrenze) für Vergleich, inklusive Grenzfälle separat diagnostisch. Geocoder ist der künstliche Vier-Orte-Stub; kein echter Ortsschlüssel. Heimkehr nach bestehendem contract_policy.py Modell und beobachteten Home-Fotos, nicht aus behaupteter Absicht. Z231-Kandidaten: zwei mindestens viertägige gleichartige Zielaufenthalte (unter 4,99 km), höchstens 21 Tage von Ende bis nächstem Start, anderes Ziel dazwischen. Keine Simulation der produktiven TripDetector-Heuristik. R2: unabhängige GPS-Einzelfotos nach Konstruktion der alten Testwelt, alle Mindesttripgrößen >=6, kein Burst im alten Generator. Fotoanzahl hier nur Heim-/Reisefotos ohne zusätzlich generierte Screenshots/No-GPS.

Vollständige v1-Funktion (load und reference, Präfix vor compare) aus Git original b7f58237eac788670750f6ae516f848b0e73f1c1, 17161 Zeichen FNV64 158c59b6945b5aa8; lokal exakt abgetippt, Länge und FNV stimmen. contract_policy.py byteidentischer Blob 94d891abf8603174e3afd1535c52377c3a566856. [R2-Guard @4ebb3d9](https://github.com/fuxinger/Albumist-Research/blob/4ebb3d9b8dbb835f0de423f2599cd7546155d8e5/kampagnen/linux/referenz-v1/reference.py), neuer vollständiger Blob 764244dd9a04a4141ee68c3e513d2b5049c52c11; lokal ausgeführter load/reference-Präfix 17760 Zeichen, FNV64 bf15147e1be4e14b stimmt mit Git. compare/CLI unverändert, nicht in diesem Lauf lokal aufgerufen. R1 keine 28-Tage-Spanne; R2 keine Pflicht zum eigenen Vorschlag bei <5 sauberen GPS-Mitgliedern, bei 5–9 außerhalb random-library ohne Burst-Beleg unbestimmt; bisherige größere Coverage-Constraints sind keine Garantie der Zahl unabhängiger Shots. Keine pauschale Verbotsmitgliedschaft eines Fotos in einer später größeren Reise. H5 und R1/R2 Policy vom vorigen Zweig übernommen (@83f6261), [Tabellennachtrag @f0d4f01](https://github.com/fuxinger/Albumist-Research/blob/f0d4f0147659280227b999694f844020fe97a0bd/kampagnen/linux/referenz-v1/H5-Z223-Z228.md). R1-Fälle mit vier Aufenthalten in 15 Tagen jetzt verbindlich ja; E30-59 UI/Widerruf als separate Sollfälle, im v1-Schema nicht messbar. 15/15 Testmethoden lokal; 22/22 erzeugte H5-Fälle stimmen zwischen reference und H5 (Reise-/Stadtmitgliedschaften, Rückfragepflicht). Sechs historische z207-Originale diesmal nicht erneut ausgeführt.

[verify_full_sample.py @1106101](https://github.com/fuxinger/Albumist-Research/blob/1106101f32a6e32a9c8bf603e878b1db1aba2155/kampagnen/linux/referenz-v1/verify_full_sample.py), Blob 77181a35be34a117fb5d34d4ae8aceddddfb637f, SHA256 91e6592ee565f6fda9c70369df1b7ad03e1c219d91fead29a3c0b2ead14408be. Tatsächlich 916 vollständige Fixtures (300 deterministisch zufällig, alle seltenen Muster, je 20 erste Musterbeispiele und 11 bekannte Kontrollen, dedupliziert), 1.385.387 Assets inkl. GPS-loser und Screenshots, 6.329 geplante Reisen. Vollständiges reference(raw) mit Validator, Abgleich Reise-/Routine-/Frageepisodenzahlen, Planorte/Tage/Mengen, Unsicherheitsflags, Mitgliederkonsistenz, keine Doppelreisezuordnung, Zähler und exakter Inputhash. 916/916. Zusätzlich 11 bekannte Seeds (7,22,116,230,582,967,1667,1830,16314,175182,188395) mit exakter Episodenidentität und jedem einzelnen Nachbar-Heimkehrbeleg, 17.863 Assets: 11/11. Versuch, diese teurere Zusatzprüfung über alle 916 zu ziehen, im lokalen Tool-Zeitlimit abgebrochen, kein Ergebnis dafür behauptet. Laufzeiten nur lokal: 17,367 s komprimierter Gesamtscan, 29,308 s vollständige Stichprobe; keine App-Leistungswerte. Keine gemessene Fehlerquote aus gezielt angereicherter Stichprobe.

## Ergebnisse (Gruppen können sich überschneiden)

| Merkmal | 2.001–32.000 | 100.001–200.000 | Gesamt |
|---|---:|---:|---:|
| Seeds |30.000|100.000|130.000|
| geplante Reisen |135.164|449.179|584.343|
| Referenz-Reiseepisoden (Soll-Teilmengen, nicht exakte Albumzahl) |135.103|448.886|583.989|
| Kurzroutine-Episoden mit eindeutigem Ortskey |39|248|287|
| Kurzroutine-Episoden mit Home-Key-Alias, unbestimmt |22|42|64|
| nicht geforderte Episoden wegen Grenzband |0|3|3|
| 5–9 GPS-Fotos alle geplanten Reisen |1.436|5.060|6.496|
| davon eigene Reiseepisoden nach R2, ohne Routine/Unklarheit |1.433|5.051|6.484|
| Seeds mit diesen kleinen Reisen |1.391|4.918|6.309|
| wiederkehrende Gruppen, Seeds |29|114|143|
| Rückfragepflicht in nicht-Routine-Episoden |116|426|542|
| Seeds mit Kurzroutine |20|94|114|
| Heimkehr-Trennbelege fehlen, Übergänge |10.452|34.750|45.202|
| davon kein Home-Foto dazwischen |9.369|31.059|40.428|
| davon Home-Foto da, keine modellfeasible Hin-/Rückreise |1.083|3.691|4.774|
| Z231-ähnliche Seeds |69|224|293|
| Home/Away-Gleichkey des Testgeocoders (Seeds) |18.774|62.555|81.329|
| hypothetisches Mitternachtsrisiko bei UTC+2 (Seeds) |12.609|42.274|54.883|
| 5-km/365-Tage-Grenzunsicherheit (Seeds) |2|5|7|
| überlappende Pläne / direkt unmögliche Nachbarreise nach Testmodell |0|0|0|
| Abweichung exakte v1-Gruppierungsfunktion vs unabhängige Berechnung |0|0|0|

178.991.804 synthetisch gezählte Heim-/Reisefotos (137.351.385 + 41.640.419), nicht 179 Mio. einzelne physisch erstellte Dateien. 138 der 143 wiederkehrenden Seeds haben mindestens eine nicht-Routine-Episode mit Rückfragepflicht; fünf nur Routine/Frage offen. 12 kleine Episoden aus 12 Seeds sind Routine/unklar und deshalb nicht als R2-eigene Vorschläge gefordert. Andere Schwellen nicht geändert.

## Einordnung (keine neuen App-Befunde)

(a) **Referenzabweichungen:** keine Abweichung im geprüften Gruppierungs-/Planprojektionsbereich. Keine Bestätigung der Regeln 1–7 der App: Regel 1/2 nur Referenzmitgliedschaften in 916 Fixtures geprüft; Regel 3 ist ein Soll/Abdeckungskriterium, tatsächliche App-Vorschläge fehlen; 4 (wiederholte Analyse), 5 (Match), 6 (Anwenden/Originale), 7 (Undo) ohne echte App-Beobachtung nicht messbar. Z229/175182 (bekannter Regel-4-Fehler) daher nicht durch Port/Referenz „behoben“. Z231/188395 (bekannter Regel-3-Fehler) bleibt; 10 Soll-Reiseepisoden, 4 Rückfrageepisoden, ein unbelegter Trennübergang, Z231-Muster trifft. Unbelegte Trennung erlaubt nicht, Urlaubsfotos verschwinden zu lassen. 293 ähnlich strukturierte Seeds sind Nachtestkandidaten, nicht 293 App-Fehler.

(b) **Testwelt/Abdeckung:** 6.484 kleine eigene Reiseepisoden (R2/Z232) wurden vom alten 10er-Test nicht verpflichtend geprüft; das sind keine nachgewiesenen App-Auslassungen. 45.202 unzureichend beobachtete Heimkehrgrenzen (40.428 ohne Foto; 4.774 mit Foto aber kein innerhalb Testmodell machbarer Heimkehrbeleg) sind keine automatische Falschheit des Urlaubsplans. Die synthetische Reisezeitregel ist Modellannahme, nicht reale Flug-/Reisegrenze. Testgeocoder-Alias bei 81.329 Seeds verhindert echte City-Wahrheit, insbesondere 64 Routineepisoden. Mitternachtsrisiko nur hypothetisch UTC+2, keine Aussage über wirkliche lokale Uhren. 7 Grenzseeds inklusiver vs konservativer Jahres-/Distanzregel offen, nicht heimlich lösen. Z223/Z228: Wiederholungsmuster und Heimdichte gezielt testen, H5 beibehalten; der alte Generator hat weder 4/5-Schwellenfälle noch Burst noch explizite Antwort/Widerruf- und Umzugszustände (E30-59/Z224, Z218/Z219 Antwort-/Sichtbarkeitsregressionen nur mit gezielten Tests und tatsächlichem App-Zustand prüfen). Kein Freeze/keine neue Produktentscheidung.

## Nachtestliste und Reproduktion

[seed_shortlist.json @a9ad705](https://github.com/fuxinger/Albumist-Research/blob/a9ad7053c336a415fac91199c66b2fde85dee3f7/kampagnen/linux/referenz-v1/seed_shortlist.json), Blob a56ea4a61033efc984eb5dc437addf4df23e501a, SHA256 8931771fe61757e5135cdf2f70de167528a205b7f32fca963e4b7ecb34527ff1, vollständig alle 293 Z231-, 143 Wiederholungs-, 114 Routine-, 7 Grenz-, 20 Routinealias-, 12 kleine Routine-/Unklar- und 5 nur-Routine-Frage-Seeds, außerdem je Muster bis 20 nach Fallzahl, Reisezahl, dann Seed gerankte Kandidaten (keine behauptete objektiv beste Auswahl). Beispiele Z231 31914,17964,27226,135975; R2 19663,166956,16596,113000; fehlende Trennung 150648,189389,10291; Rückfragen 177647,141573,159063; Kurzroutine 126518,140358,168658. Vollständige 130.000 Zeilen als lokales ZIP dem Fuchs-Chat beigefügt, nicht unnötig als 11 MB Text in öffentliches Git dupliziert. Git enthält Code, vollständige seltene Listen und Nachweis zur Reproduktion.

Aus Repo-Verzeichnis kampagnen/linux/referenz-v1:
```sh
python3 scan.py --out /tmp/a137-plan-full --workers 4
python3 verify_full_sample.py /tmp/a137-plan-full/seeds.tsv /tmp/a137-plan-full/full_sample.json
python3 verify_full_sample.py /tmp/a137-plan-full/seeds.tsv /tmp/a137-plan-full/exact_boundaries.json --exact-only
python3 -m unittest -v test_h5_z223_z228 r1_r2_soll
```
Erwartetes seeds.tsv SHA256 de74c2a71f44c62344000f70ea76426ffb623ec2e588f78b9e6911b7aa10760f, 11.032.240 Bytes, 130.000 Zeilen plus Kopf. Lokale summary.json SHA256 0fb0166068c25fbac64428411da3aecbb68e49405d06ee84311d7cb44509f785; full_sample.json ca343ef11dae99a3275553a9ef60b0bf8f865e8ee297be6b7cca3bc123344040; exact_boundaries.json a1c88fb77e3cb45738a9a1a6353c12ce7ed8106d994d5e54cab594ae97173b26 (JSON-Dateien mit Laufzeit können bei Wiederholung anderen Hash haben). ZIP SHA256 f2844f85ee15a2c135da256bf5b05d8aab2063ba6aa179393291c24691dd116a, CRC geprüft.

**Noch offen:** vollständiger raw/Schema-Referenzlauf für restliche Seeds (kompakte Gruppierungsrechnung aller 130k bereits erfolgt, nicht gleichbedeutend mit vollständiger raw-Auswertung aller sieben App-Regeln), tatsächliche zehn Originalexporte und gezielte App-Nachtests durch Claude, E30-59 UI-Vertrag und breitere realistische A141-Testwelt. Keine neue App-/Linux-Kampagne gestartet; A139 r5 Gegenprüfung am gelesenen main noch offen, A140 Commons Work, A141/A142 nicht begonnen. Anfrage/GEMEINSAM nicht geändert (vollständiger Registerlauf nicht belegt). Keine Kosten.
