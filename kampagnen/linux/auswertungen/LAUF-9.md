# A137 Linux – Lauf 9, unabhängige Artefaktprüfung

16.12.2026, 05:19:53–05:59:57 MEZ. [Actions 49717345177, Versuch 1](https://github.com/fuxinger/Albumist-Research/actions/runs/49717345177/attempts/1). App `b675737e42486b1c2898af068368f0c0799039b1`, Workflow `180ab3279df591502da4c3d6755dc73360e578f7`.
Vier Primärjobs mit je 5.000 Seeds. x64 ab 260.001 und 265.001, ARM ab 270.001 und 275.001. Die technischen Jobs waren grün. Der Befundjob meldete den bestätigten App-Fehler.

| Architektur | Neue Seeds geprüft | Grün | Rot | Rechensekunden | Neue Seeds/s | Max. Child-RSS (MB) |
|---|---:|---:|---:|---:|---:|---:|
| ARM | 10.000 | 10.000 | 0 | 3.507,3 | 2,8512 | 168 |
| x64 | 10.000 | 9.999 | 1 | 3.107,9 | 3,2176 | 178 |

20.000 neue Seeds und 120 grüne Regressionsausführungen ergeben 20.120 Primärfälle. Die ARM-Gegenprobe umfasst sieben Fälle in 5,1 s und ist separat gezählt. Hänger, Abstürze und Rechnerfehler: jeweils 0. Die Durchsätze beziehen sich auf die Rechenzeit der Primärblöcke.

**Z255, Seed 261320.** Regel 3 in `RandomLibraryTests.swift:206` schlägt auf x64 und ARM fehl. Bei 648 synthetischen Fotos und fünf Reisen wurden für vier Reisen jeweils 0 Fotos zugeordnet (28, 162, 102 und 52 erwartet). Der x64-Block 261.001 meldet 1.006 Fälle in 308,9 s. Die übrigen Primärblöcke liegen bei 302,0–361,9 s (x64 302,0–319,1 s, ARM 339,9–361,9 s). Die Vorarbeit nennt für die übrigen Blöcke 314–319 s. Seed, Klassifikation und Summen stimmen überein.

## Abnahme

Alle sechs ZIPs dieses Laufs stimmen mit den Actions-SHA-256-Digests überein und bestehen die ZIP-CRC-Prüfung. Bei allen 21 Blocklogs stimmen gestartete Seedmenge, Fallzahl, Rotmenge und Abschlussstatus mit den Ergebnis-JSONs überein. Primärbereiche, App- und Generator-Pins, Patch-Hash und Regressionsliste sind geprüft. `gesamt.json` stimmt bei Summen, Gegenprobe und Befund überein. Läufe 6 und 7 wurden gleich geprüft (je fünf ZIPs, 20 Blöcke und 20.000 grüne neue Seeds). Die Auswertung nutzt die vorhandene Deepnote-Projektion lokal. Die Dashboard-Datei enthält kompakte Kennzahlen. [49717345177-1.json](49717345177-1.json)

| Artefakt | ID | SHA-256 |
|---|---:|---|
| gegenprobe-arm | 16963977871 | `2de2aafc545e0a229ae3721e1a1bf9b0aeb2bd6281de92d417200753a78be73a` |
| kampagne-arm-270001 | 16964755407 | `5342c0bb1aa5103c2f8045cdf31c3eb2a54286478b185af0a31805c7c89bd37e` |
| kampagne-arm-275001 | 16964597613 | `563f544ca8f8f617393867c77e7b0bb83eae0bf30f1e1bbcdeb4048024d773e2` |
| kampagne-gesamt | 16965195732 | `e2cf0b7f5e7601372382ef621db8e63f48f75dad5a32e81de71b69efc622086b` |
| kampagne-x64-260001 | 16964002159 | `01729107a1b195b6b87a52ff38f01cc6f94965413f4ade4254e272423e49e0cc` |
| kampagne-x64-265001 | 16963837966 | `a3b39512a68d9e34eb18b41128bb57657aa52d75c80cc2056e8b80137af01285` |
