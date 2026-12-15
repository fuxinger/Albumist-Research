# A137-DEEPNOTE-ECHT/r1 – drei echte Linux-Kampagnen

15.12.2026 · 15 ZIP-SHA256 gegen GitHub geprüft; alle 60 Blocklogs lokal exakt 1.000 neue Seeds + fünf Regressionen je Block, keine Duplikate im jeweiligen Block, disjunkte neue Seeds über alle drei Läufe; erfolgreiche Swift-Endzeilen. 60.000 neue Seeds, 300 wiederholte Regressionen, 60.300 Fälle, 0 rot. Lauf 1 hat keine expliziten Felder patch/regressionen; Regressionen aus Logs belegt, Patch-SHA und Generatorpin aus Ergebnisdateien, kein nachträgliches Metadatenfeld erfunden. Läufe 2/3 explizit angewendet. Keine Rohlogs an Deepnote übertragen.

Basic CPU, detached readonly, tatsächlicher Abschluss 13:08:51 MEZ: 51/51 Prüfgruppen, alle drei Summaries aus gepinntem deepnote-auswertung.py @b07ef3b (Quellblob). Projektionen aus geprüften JSON-Dateien, Transport-Hashes vor Auswertung geprüft. Frühere zwei Summaries byteinhaltlich unverändert. [Dashboard-JSON](kampagnen-1-3.json), [Lauf 3 Einzel-JSON](49507086533-1.json). Privater Providerbeleg separat, keine privaten Run-IDs hier.

| Lauf | App | x64 neue / s | ARM neue / s | RSS x64 / ARM (MB) |
|---|---|---:|---:|---:|
| [1](https://github.com/fuxinger/Albumist-Research/actions/runs/49471774879) | c923e8e | 2.1656 | 2.8707 | 181 / 165 |
| [2](https://github.com/fuxinger/Albumist-Research/actions/runs/49499969520) | 48ebb12 | 3.4158 | 3.0265 | 179 / 166 |
| [3](https://github.com/fuxinger/Albumist-Research/actions/runs/49507086533) | 4aaf984 | 2.2225 | 2.8384 | 179 / 173 |

### Einzeljobs (5.000 neue Seeds, 25 Regression-Ausführungen je Job)

| Lauf | Architektur | Start | Testsekunden | neue Seeds/s | max. RSS MB |
|---|---|---:|---:|---:|---:|
| 49471774879 | x64 | 100001 | 1865 | 2.681 | 176 |
| 49471774879 | x64 | 105001 | 2752.6 | 1.8165 | 181 |
| 49471774879 | arm | 110001 | 1746.8 | 2.8624 | 165 |
| 49471774879 | arm | 115001 | 1736.7 | 2.879 | 165 |
| 49499969520 | x64 | 120001 | 1585 | 3.1546 | 179 |
| 49499969520 | x64 | 125001 | 1342.6 | 3.7241 | 175 |
| 49499969520 | arm | 130001 | 1546.5 | 3.2331 | 163 |
| 49499969520 | arm | 135001 | 1757.7 | 2.8446 | 166 |
| 49507086533 | x64 | 140001 | 2627.9 | 1.9027 | 178 |
| 49507086533 | x64 | 145001 | 1871.5 | 2.6717 | 179 |
| 49507086533 | arm | 150001 | 1763.9 | 2.8346 | 171 |
| 49507086533 | arm | 155001 | 1759.2 | 2.8422 | 173 |

Lauf 1 langsamerer x64-Job benötigt rund 47 % mehr Zeit als der andere, Lauf 3 rund 40 %. Das ist nicht gleichbedeutend mit 40 % weniger Durchsatz (rund 32 % bzw. 29 % niedriger). Keine belastbare Identifikation des Läufertyps, keine faire ARM/x64-Rangfolge: Seeds, App-Pins und Hostlast unterscheiden sich. Keine Regelhäufung ableitbar (keine roten Fälle; Schema ohne strukturierte Regel-IDs), Wartezeit unbekannt. Kein natives iOS-Tor, kein Produkt-PASS. PR #16: Formulierung „5 Regressionen je Architektur“ präzisieren: fünf eindeutige Regression-Seeds, wiederholt je Block, 50 Ausführungen je Architektur/Lauf. Keine neue Kampagne. Dashboard-JSON ist ein datierter Import, keine Live-Installation.
