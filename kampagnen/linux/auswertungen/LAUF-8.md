# A137 Linux – Lauf 8, unabhängige Artefaktprüfung
16.12.2026 · [Actions 49705209008](https://github.com/fuxinger/Albumist-Research/actions/runs/49705209008), Attempt 1, 03:52:25–04:51:50 MEZ. App c60ca765a682ca4a779dbaf3d35f3a82f38cb371, Workflow b0f46026c912df05f10c848f68eefad2977015bb.
Vier Primärjobs, Planmatrix laut Joblog x64 240001/245001, ARM 250001/255001, jeweils 5000 Seeds. Alle technischen Jobs einschließlich Gegenprobe abgeschlossen; Befundjob rot, kein Rechnerfehler. 
| Architektur | neue Seeds geprüft | grün | rot | Rechensekunden | neue Seeds/s | max Child-RSS MB |
|---|---:|---:|---:|---:|---:|---:|
| ARM | 10000 | 10000 | 0 | 3324.2 | 3.0082 | 173 |
| x64 | 10000 | 9999 | 1 | 4289.3 | 2.3314 | 176 |
20.000 neue Seeds, 19.999 grün, 120 wiederholte Regressionsausführungen grün, 20.120 Primärfälle. ARM-Gegenprobe sieben Fälle (ein Fund + sechs Regressionen), 4,8 s, nicht nochmals in Primärzahlen.
**Seed 240829** auf x64 rot, auf ARM bestätigt. RandomLibraryTests.swift:213:9, Regel 4: Set der proposal-IDs bei zweiter Analyse identisch. Synthetische Bibliothek 1003 Fotos, 7 Reisen, 4 Alben. Beide Architekturen: erste Analyse sieben IDs, zweite acht, exakt eine zusätzliche ID 0044b2ae551a1bd9b43e35aa01b1e824, keine entfernt. Gleiches Symptom wie Z229/175182, Ursachenidentität nicht belegt. Keine neue Z-Nummer durch Research. Bitte Bau-Strang mit bestehendem Z229-Fix abgleichen und 240829 als eigenen Regressionszeugen prüfen; falls gleiche Ursache zusammenführen, sonst getrennt dispositionieren. Kein weiterer Rechnerlauf zur bloßen Bestätigung erforderlich. Seed außerhalb der abgeschlossenen A137-Rohreferenzbereiche; nicht zu 130.000 raw hinzuzählen.
In Summe über Läufe 1–8: 160.000 neue Seeds, 159.997 grün, drei bestätigte rote Seeds (nicht zwingend drei verschiedene Ursachen). Vorherige Läufe 1–7 laut abgenommener README; unterschiedliche App-Pins. Keine allgemeine Genauigkeits- oder Produktabnahme.
## Abnahme
Alle sechs Original-ZIPs geladen, SHA256 gegen Actions-Digests und CRC geprüft. Alle 21 Blocklogs gegen Ergebnis-JSON: exakte gestartete Seedmenge ohne Duplikate, 1006 bzw. 7 Fälle, Rotmenge, Abschlussstatus, Generator-/Patch-/App-/Run-/Attempt-Pins; Primärbereich exakt 240001–260000, Gegenprobe getrennt. Aggregatfelder und Summen stimmen mit gesamt.json. Kein erneuter Swift-Lauf. Lokale unabhängige Projektion in vorhandenes a137-deepnote-summary/1-Format (kein Deepnote-Lauf); [Dashboard-Datensatz](49705209008-1.json) @082f51d, Blob 1ce91a4e780e9dd69243f6975a9f0f3b7a5b9b67, SHA256 9df0c04f9635c40c44cf5204d265c9a49aac820e8d8ec456aa97446d2a9a5b59. Keine Rohlogs veröffentlicht. Tatsächlicher Import durch Mission Control separat nachweisen; kein neuer Installationsauftrag.
| Artefakt | ID | SHA256 |
|---|---:|---|
| kampagne-x64-240001 | 16959792740 | e3369fed9a53bdf35853d55150a49d839cb0974e4598a2498642558c18e65fc7 |
| kampagne-x64-245001 | 16958707789 | c1d8e1a2e47b14dff75bbe3c7bffc9a40f6093e42f7e7068cf225e571dca66dc |
| kampagne-arm-250001 | 16958854397 | 3980c6ff6b02c1ada51678fff5e3b9fb76a56bcc79c0877484b578311e1f71c7 |
| kampagne-arm-255001 | 16958307787 | 434f8d3fbd42d558b7cbb8e03ca33e13438e19b0c636f7e04267e86d1648c2f2 |
| gegenprobe-arm | 16961091295 | 8119f6038f12515fddf349f2132f6b3f7b7818b2a19993147ba6cdd11d2cd9bd |
| kampagne-gesamt | 16960871809 | 425e287b7467e9160608ede26d404fb3a271257c55f14380928266ebfbce9b7a |
