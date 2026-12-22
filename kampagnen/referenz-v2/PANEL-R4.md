# A141 r4 / A148 — ausführbares Grenzfallpanel und Offline-Blockvergleich

> Stand 22.12.2026 (A177): Sollwerte, die durch die Regeln vom 17. bis 22.12.2026 anders sind, stehen in
> [REGELN-A177.md](REGELN-A177.md). Wo dieser Text abweicht, gilt jene Tabelle. Pins und Testzahlen unten sind der alte Stand.
16.12.2026 · Research-Deltalieferung · synthetische Metadaten, keine Fotos, keine externen Jobs, keine App- oder Toränderung. Aufbau auf [GENERATOR-R4-PLAN.md](GENERATOR-R4-PLAN.md), nicht Ersatz der bestehenden r3-Pins und 130k Rohreferenz.

## Tatsächlich implementiert
- panel_r4.py @9f03d7b, Blob 03a094aa86c1442cefae047e9e50a480789158e0; test_panel_r4.py @6d56be7, Blob 0b386def6f38f4dee543bd3a3a157911de30fe7e.
- prepare_panel.py @896cbe4, Blob ef4dd8d764345da82d6206c1553137d0802a2839; test_prepare_panel.py @c12086c, Blob cd28985be3e3ce15022f29864848cbccdc6cf3eb.
- block_compare.py @caac2d9, Blob a04fada8306e60ed2c2c55e0fe338a7bdc548b63; test_block_compare.py @fc51546, Blob c92e0117b1c592b1c266850f1f92289bd82b8e5a.
Alle sechs Git-Blobs exakt lokal bestätigt. Unabhängige v1-Module @4ebb3d9 (reference.py 764244dd..., contract_policy.py 94d891ab...), contract_v2 und aggregate aus A148-Branch. Keine App-Ausführung.

## Panel und Scope
18 fest definierte Fälle, separate Seed-Namespace 0–17 **nicht** mit r3 oder A137 summieren. 10.746 synthetische Assets, 44 geplante Episoden, 52 beobachtbare Ortswechselchecks, 14 geplante Aktionsschritte (nicht ausgeführt); 16 Reisezeit-PASS, 2 UNMEASURED (media: fehlende Ortszeit/GPS; empty: kein Ortswechsel). 10 Szenarien enthalten eine explizite Kern- oder Vorschlags-Gruppenerwartung. Nicht alle 10 G-Lücken sind vollständig implementiert, r4-Stressgenerator und Swift-Port bleiben offen.
| Lücke | Tatsächlicher erster Zeuge | Was noch fehlt |
|---|---|---|
| G10 | sparse-home (unbestätigt/ bestätigt): 6 Heimtage in 2 Blöcken vs 36 Urlaubstage; dst-spring/fall mit UTC-Übergang und beiden Offsets | weitere Distanzen/Heimphasen, echte native Zeitzonen/Geocoder-Grenzsaum |
| G4 | 8 Kalenderjahre, 3 zeitlich weit getrennte Besuche | 3-/5-/10-Jahresvarianten, Umzüge/365-Tage-Grenzen als Panel (Jahreswechsel-Zeuge separat vorhanden) |
| G1 | drei namelose Besuche mit unabhängiger physischer Place-ID und null City/Country; unterschiedliche benannte Ziele | native Geocoder-/Ortsalbum-Export |
| G2 | Lücken mit 3/4 fotofreien Tagen, Heimfoto; separater Actor beim geteilten Heimfoto; Reisezeitprüfung + 30-min-Puffer | breitere Distanzen/Zeiten, native Semantik |
| G5 | vier wiederkehrende Urlaube; konditionales Nein/Widerruf/Reanalyse | Ja/Umzug, echte Frage-/History-Traces, Ablehnung, Split/Merge etc. |
| G3 | mehrere Ziele, geteiltes Heimfoto | Pendeln, Rundreise-/Grenz- und weitere Shared-Varianten |
| G6 | exaktes Nutzeralbum, leeres Album, geplanter Preview/Apply/Undo | Ordner/Name/Kollisionen und echte Lifecycle-Exporte |
| G7 | fehlende Zeit/GPS, 1970, Zukunft bei Uhr 2025, Screenshot, Burst, Live, Video | restliche Ort-/Uhr-/Medienvarianten |
| G8 | leer, 4/5 unabhängige Core-Aufnahmen, 10.100 Assets | 1/9/10, 3k/50k und weitere Zusammensetzungen |
| G9 | Teilimport, Pause, Resume, Vollimport, Neustart, Cooldown | tatsächliche Ausführung und Fehler-/Zugriffsvarianten |

## Verwendung (reproduzierbar ausgeführt)
```sh
# from kampagnen/referenz-v2, pinned reference modules on PYTHONPATH
python prepare_panel.py /tmp/new-panel \
  --app-commit f6bd54cedfbbf99be76a5fbd20c204a5a9acdcc3 \
  --generator-blob 03a094aa86c1442cefae047e9e50a480789158e0 \
  --spec-blob 7ffb2e41639e2e4a27e54d13004f8d15358cf12a
```
Tatsächliche lokale Erzeugung: 73 Dateien inkl. manifest.json, 5.896.530 Bytes; manifest.json SHA256 05387a72e78acc9a5918b725e90d0222bf5c3e2311b201f221861a4fb5d46c48; alle 72 einzelnen Datei-Hashes nachgelesen und stimmen. App-Pin ist der gelesene Head von #150, **keine Attestation einer ausgeführten App**; die Pins sind vom Harness vor Start unabhängig zu prüfen. Spec-Blob ist GENERATOR-R4-PLAN.md in der vorliegenden Fassung. Ausgabe-Verzeichnis muss neu sein.
- reference/ (vollständige a137-library/1 inkl. Wahrheit) und truth/ (a141-boundary-truth/1) bleiben nur beim Oracle. Niemals an App-Analyse geben.
- input/ enthält nur synthetische Assets, Alben, Settings, beobachtbare Burst-IDs und kontrollierte Testuhr. actions/ enthält unabhängig geplante Testaktionen/Heimatbestätigung (keine erwarteten Ergebnisse). Beide sind **Adaptervertrag, kein vorhandenes Swift-Importformat**. Native Ausführung/Beobachtung separat attestieren. Keine Nutzeraktion an nicht vorhandener Frage vortäuschen.
- Sidecar expected_core_trips und expected_trip_proposals sind getrennt. null bedeutet keine exakte Erwartung. Vier/Fünf prüft den Kern, nicht den älteren 10er-Proposalfilter. Vorschlags-Sollwerte erst bei tatsächlich umgesetztem R2 und kontrolliertem Modus/Scope; bei multi-target Shared-Foto nur erforderliche Reisemitglieder, keine ungeklärte Zusatzmitgliedschaft als Fehler werten. Die alten v1-Routine-Regeln können mit E30-69 kollidieren: **dieses neue Panel nicht ungeprüft durch den alten v1-Oracle als Gesamtabnahme laufen lassen.** Feste DST-Testwelt mit offsets 60/120, keine echte IANA-Zeitzonen-Attestation.

## Offline-Blockvergleich für bestehende v2-/r3-Kampagnen
```sh
python block_compare.py /tmp/inputs /tmp/new-results --comparison-commit <independently-verified-comparison-commit>
```
inputs/plan.json a148-block-plan/1, fixtures/<seed>.json, exports/<seed>.json a148-observation/2, bei r3 mit Truth-Pin truth/<seed>.json a141-truth/4. **Nicht a141-boundary-truth/1**. Vollständiger Eingabe-/App-/Truth-Pin-Preflight; vor Auswertung nochmals File-Pins. Fehlender Export MISSING_EXPORT, invalid INVALID_EXPORT, Größenlimit RESOURCE_LIMIT; ungeklärte interne Fehler brechen ab statt PASS. Keine Auto-Ausführung von Swift, keine synthetische Ersatzbeobachtung. --default-tree nur bei unabhängig belegtem Standardmodus aller Fälle. records.jsonl und summary.json in neuem Verzeichnis; fehlende summary bedeutet keine komplette Publikation. Vollständiger Transport ist keine fachliche Freigabe. Zusätzliche fremde Dateien werden nicht ausgewertet; die geplante Seedmenge ist maßgeblich. Timeout-/Build-Fehler müssen vom nativen Harness separat belegt werden; dieses Tool kann sie nicht aus fehlendem Export rekonstruieren. r3-Zweig des neuen Wrappers benötigt noch den gepinnten vollständigen A141-r3-Stack in der nativen Integration; hier nicht ausgeführt.

## Tests
```sh
A148_ORIGINAL_LIBRARY="$examples/z207-stratified-2.library.json" \
A148_ORIGINAL_RESULT="$examples/z207-stratified-2.result.json" \
python -m unittest -q test_panel_r4 test_prepare_panel test_block_compare
```
17/17 tatsächlich lokal bestanden (5,210 s, 9 + 3 + 5), zusätzlich zur vorigen 34er-Lieferung, keine Wiederholung alter unveränderter Tests. Generator-Fälle deterministisch, falsche Truth/Offsets/Actor/Hash abgewiesen, getrennte Eingabe/Truth-Dateien; echte historische Swift-Exportbytes (Fixture/Result-Blobs wie FORMAT §7) im Offline-Blockvergleich 18 Checks, genau drei historische E30-50-Funde, kein neuer App-Lauf. Fehlende/ungültige Exporte und veränderte Fixture/Mixed-Pin gezielt rot. 
Nächste Abnahme: Claude nur neue Deltas, dann native Panel-/Exportadapter, echte Kontext-/Lifecycle-Belege und gezielte Mutanten. A148 gesamt weiterhin offen. Kein neuer Compute-Job, keine neue Automation, keine Kosten.
