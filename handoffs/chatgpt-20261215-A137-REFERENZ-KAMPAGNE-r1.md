# A137-REFERENZ-KAMPAGNE/r1 — Teillieferung 1: Generator-Port und Paritätsnachweis

15.12.2026 · Klasse A · nur synthetische Daten, kein App-Lauf, keine externen Jobs. Fuchs im Chat „Go“. Anfrage und Rang am Research-Pin [89cf96e](https://github.com/fuxinger/Albumist-Research/blob/89cf96e8425d451c299ceb6cf688a819d41b829b/anfragen/offen/A137-REFERENZ-KAMPAGNE-r1.md). Status: PORT_TESTED; ORIGINAL_SWIFT_EXPORT_AND_FULL_REFERENCE_SCAN_PENDING. A139 r5 noch keine Gegenprüfung am gelesenen main, A140 Commons bleibt bei Work.

## 1. Port und Belege

- [campaign_generator.py @598d3f4](https://github.com/fuxinger/Albumist-Research/blob/598d3f432d98a7b67092e1e9c10d8a24be078347/kampagnen/linux/referenz-v1/campaign_generator.py), Git-Blob da508224b0f042e9c8db98db7c84f397b8d42fdc, SHA256 a7678cb9032d66639c2e20e03165206fbcfca8aad039eb45c1f13ba75ba1eaec.
- [standalone_swift_probe.swift @4ec0ef2](https://github.com/fuxinger/Albumist-Research/blob/4ec0ef2414967f353c51d7c7a9a7b7467d9ce4bb/kampagnen/linux/referenz-v1/standalone_swift_probe.swift), Git-Blob fd49fe0c1b97521d27a62099e4d1e89d2c63e678, SHA256 804cd6e66bc6f6f0e46835d35e014dd04f6b4b4fdb68413b2aa98614067e533c.
- [test_campaign_generator.py @4a284d8](https://github.com/fuxinger/Albumist-Research/blob/4a284d8e3bceb19f38a8876b75f1f3ffbc59f47a/kampagnen/linux/referenz-v1/test_campaign_generator.py), Git-Blob 15f050e64542431064417c19bc4b4f287a2d9480, SHA256 f851c3459eb99d5d408fd0f697e3079a2373da6f2a4f70e33784ff99219e1005.
Alle drei Git-Blobs nach Rücklesung exakt mit den lokal ausgeführten Dateien abgeglichen. Der Python-Port übernimmt nur den synthetischen Generator und Export-Rahmen, nicht die produktive App-Logik. a137-library/1, UTC, synthetische s-IDs, Wahrheit direkt aus den erzeugten Reisen und Home-Aufnahmen; bestehende Alben einschließlich vollständiger Mitglieds-IDs. Keine wirklichen Reisen oder Fotos. Quelle App @398df90, RandomLibraryTests.swift:22–126 (Blob 7d0a97b61b8c4b35c7fb3d5204f425da44807ca0, am App-Pin e1522fa identisch), Fixtures.swift (920f7ee239e1a90404411409f08f933f2ddf47c4), GeoMath.swift (eb252e7cbe95018ad6f59340095b05e5df0047a3), LoadTests.swift:15–24, FakeGeocoder.defaultAnswers (vier künstliche Antworten), ExportV1-Patch (Fixture-Pin bezeichnet ReferenceExportV1Tests.swift, nicht Fixtures.swift). Der vier-Orte-Geocoder ist absichtlich derselbe Teststub, keine Geografie-Wahrheit.
Swift-Standardbibliothek [swift-6.2.1-RELEASE](https://github.com/swiftlang/swift/tree/swift-6.2.1-RELEASE/stdlib/public/core): Random.swift (Lemire Multiply-high und Rejection), Bool.swift (Bit 17), FloatingPointRandom.swift (offenes 53-Bit-Maskieren, geschlossenes 2^53+1-Intervall), CollectionAlgorithms.swift (vorwärts Fisher–Yates), Collection.swift (randomElement). SplitMix64 und Short-Circuit-Reihenfolge wie App; keine Python-random-Ersatzfolge.

## 2. Ausgeführte Kontrollen

Lokal Swift 6.2.1 x86_64 Linux, Python 3.13, `python -m unittest -v test_campaign_generator.py` aus dem Verzeichnis mit den drei Dateien: 7/7 Testmethoden in 8,4 s, darunter 11 vollständige synthetische Bibliotheken in einem unabhängig ausgeführten standalone Swift-Programm, Vergleich jedes Feldes einschließlich aller Mitgliedschaften/Zeiten. Koordinaten-Toleranz im Vergleich 1e-12 Grad, tatsächlich 35.322 Koordinatenfelder, 0 numerisch abweichend, max Differenz 0. Standalone-Probe benutzt echte Swift-Stdlib, aber nicht die App-Module oder den originalen App-Exporter. Kein Beleg für plattformübergreifende Float-/JSON-Bytegleichheit.
Zusätzlich drei vorhandene **tatsächliche Swift-App-Exportdateien** unter kampagnen/referenz-v1-swift/beispiele am Research-Pin 89cf96e gelesen. Alle Felder normalisiert (nur Provenance-Pins ausgenommen; Koordinaten auf 1e-8 Grad gerundet); diagnostischer FNV1a-64-Fingerabdruck stimmt in allen drei Fällen. FNV kein kryptografischer Identitätsbeweis. Originale unverändert; App-Pin der Exporte 4aaf9847f964f9c07fed11130d91f83a61e4b55f, Generator-Blob 7b09db51a3e38a856431bc15dea4af33b54b3dfc, Fixture-Pin 1757408fe5b371283720d2483d988cae54657941.
| Seed | Originalexport-Git-Blob | Normalisiert FNV64 |
|---:|---|---|
| 7 | 626bff4f146f8d14bd89dfa61e5db6d38adb3272 | f5a8a8c401af4462 |
| 22 | 0787cc7dce517ec37df54f830d60f5a8ac928a59 | afa1baaeaddbd90b |
| 116 | 421ca146fc552052aa8af9c86484b8a355756864 | 15a914d29a34242b |

| Seed | Assets | Home-Fotos | geplante Reisen | Album-Mitgliedszahlen | ohne GPS inkl. Screenshots | Screenshots |
|---:|---:|---:|---:|---|---:|---:|
| 7 |794|252|7|11,9,104|18|4|
| 22 |1127|1028|2|14,15,9|31|4|
| 116 |1053|328|11|—|36|18|
| 175182 (Z229) |2440|2016|6|737,10|25|2|
| 188395 (Z231) |1804|984|10|—|16|3|
| 230 |1432|999|7|—|44|14|
| 582 |2402|2014|9|729|17|8|
| 967 |1434|1005|8|14|15|4|
| 1667 |2420|2016|9|596,24,7,302|43|20|
| 1830 |1524|747|7|377,21,6,13|29|18|
| 16314 |1433|744|9|339,279,26|13|10|

**Bitte Claude für die Originalexport-Abnahme:** zehn Seeds 230, 582, 967, 1667, 1830, 16314, 175182, 188395, 7, 22. Am App-Stand 398df90 die echte bestehende Exportstrecke (nur synthetisch und nach bestehender Ausführungsfreigabe). Nicht ChatGPT startet den App-/Linux-Lauf. Separate exakte Bytes/SHA256 der originalen Swift-Dateien erhalten. Python-JSON ist kanonisch sortiert, kann von JSONEncoder bei Float-Schreibweise abweichen; daher tatsächliche Swift-Bytes als gemeinsame Vergleichsfixture, nicht heimlich neu serialisieren. Der Standalone-Vergleich ist bereits vollständig, Originalexport-Vergleich für diese zehn ist noch offen.

## 3. E30-58/E30-59: Regelstand für zweite Teillieferung

- E30-58 R1: vier separate Aufenthalte im 365-Tage-Fenster, keine 28-Tage-Mindestspanne. H5-Erweiterung auf Zweig chatgpt/a137-r1-r2-sollwerte-20261215 (Bericht @a0c677f) berücksichtigt R1; lokal test_h5_z223_z228.py erneut 12/12 grün. Unveränderte E30-50-Kurzbesuche und E30-53 Urlaubsschutz. Die 5-km/365-Tage-Grenzfälle im v1-Orakel bleiben konservativ offen, kein neues Produktlimit.
- E30-58 R2: eigene Reisealbumvorschläge >=5 unabhängige georeferenzierte Aufnahmen, Serien einmal; Orte/Routine/recurring weiterhin 10. Der bisherige Zufallsgenerator erzeugt keine Serien und alle geplanten Reisen haben mindestens 6 georeferenzierte Einzelaufnahmen; damit prüft dieser Bestand die neue 4/5-Grenze nicht. H5/Sollwert-Grenzfälle getrennt bewahren, keine Qualitätsbehauptung aus Kampagnenmenge. 10er-Altschwelle im historischen Swift-Test nicht als aktuelle Produktanforderung verwenden.
- E30-59 (App docs/DECISIONS.md, 15.12. 20:16): jedes „Nein, das sind Reisen“ unter Dein Zuhause sichtbar und widerrufbar; kein stilles Entscheiden nach Widerruf, automatische Umzugsfrage erst später. v1-Format kennt nur answer none/home/routine und keine Historie/Widerruf/Anzeige. Das ist mit dem alten Generator nicht messbar. Ergänzende, separat versionierte Zustands-/UI-Sollfälle erforderlich: Nein gespeichert und sichtbar; Neustart/Analyse ohne stilles Löschen; expliziter Widerruf mit verbleibender Entscheidung offen; Umzug ohne automatische neue Funktion. Exakten Effekt des Widerrufs nicht erfinden, Bau definiert und testet ihn gemäß Entscheidung. Keine Abnahme von E30-59 aus Seed-Scan.
- Vollständige v1-Referenzanpassung und Integration der H5-Branch-Änderungen in diesen Zweig noch offen (nicht mit erfolgreichem Port verwechseln).

## 4. Weitere Auswertung

Auftrag nennt zwei disjunkte Bereiche 2.001–32.000 (30.000) und 100.001–200.000 (100.000), also **130.000** Seeds, nicht bloß 100.000. Erst Seed-Inventar mit tatsächlichem App-Pin pro Kampagnenblock prüfen, dann in Blöcken reproduzierbar auswerten. Separat (a) widersprüchliche Referenzausgabe bzw. mögliche App-Befunde, (b) widersprüchliche oder nicht beobachtbare Generator-Wahrheit (Überlappung, Ortssprung, Kalender-/Zeitzonen-Alias, E30-50-Routine statt eigenem Reisealbum); unbekannte Beweislage nicht als PASS oder App-Fehler. Historische Kampagnenmeldungen bleiben unverändert. Kein App-Ergebnis für einen Seed behaupten, solange keine tatsächliche App-Beobachtung vorliegt. Regeln 1/2/4–7 mit App-Ausführung/Undo sind aus reinem Generator-/Referenzvergleich nicht als App-eingehalten nachweisbar.
Noch keine 130k-Referenzrechnung, keine Seed-Fehlerlisten, keine externe Ausführung. A141/A142 neue offene Aufgaben nach A137, nicht bearbeitet. Register/GEMEINSAM nicht verändert, vollständiger Registerlauf wegen lokaler Git-DNS nicht belegt. Keine Kosten, keine App-Änderung.
