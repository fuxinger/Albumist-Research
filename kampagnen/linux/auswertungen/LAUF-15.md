# A137 Linux – Lauf 15, unabhängige Artefaktprüfung

16.12.2026, 10:26–11:06 MEZ. [Actions 49763796007, Versuch 1](https://github.com/fuxinger/Albumist-Research/actions/runs/49763796007/attempts/1). App `750b6739cf8b17153f84e0d844ed75db2703927f`, Workflow `0687a22d20535459551f81d38ba71567d97d68c6`.

| Architektur | Neue Seeds geprüft | Grün | Rot | Rechensekunden | Neue Seeds/s | Max. Child-RSS (MB) |
|---|---:|---:|---:|---:|---:|---:|
| arm | 10.000 | 9.999 | 1 | 3420.5 | 2,9235 | 167 |
| x64 | 10.000 | 10.000 | 0 | 3198.7 | 3,1263 | 176 |

**Z255, Seed 396745.** Regel 3 in `RandomLibraryTests.swift:209` schlug im ARM-Primärlauf und in der x64-Gegenprobe fehl. Für zwei der sechs synthetischen Reisen wurden null Fotos zugeordnet (126 bzw. 144 erwartet). x64: Block 396.745, 9 Fälle, 4.6 s. arm: Block 396.001, 1.008 Fälle, 336.7 s. Die Gegenprobe zählt nicht zu den 20.000 neuen Seeds. Alle Regressions-Seeds waren in den Primärblöcken grün.

## Abnahme

Alle 6 ZIPs stimmen mit den von Actions gemeldeten SHA-256-Digests überein und bestehen die ZIP-CRC-Prüfung. Bei 21 Blocklogs stimmen gestartete Seedmenge, Fallzahl, Rotmenge und Abschlussstatus mit den Ergebnis-JSONs überein. Primärbereiche, Regressionsliste und `gesamt.json` sind abgeglichen. Der Befundjob meldete den bestätigten App-Fehler. Hänger, Abstürze und Rechnerfehler: jeweils 0. [Dashboard-Datensatz](49763796007-1.json)

| Artefakt | ID | SHA-256 |
|---|---:|---|
| gegenprobe-x64 | 16985097579 | 84a805e2fa7251bd0eeac00aaf358c41a1ff1e7c8dcda1b73b287091f457adc1 |
| kampagne-arm-390001 | 16983414110 | 6b2c0257d295779ab177c514c914c3f467abd429a70858d6b64dadf62895b6ff |
| kampagne-arm-395001 | 16984877960 | 09f8ecff0e5cd163f49f4c1d3f479ebddb2b76a07ed3f5b779ef8939c6d1ea75 |
| kampagne-gesamt | 16986121062 | 98ce3cdc0ea29bb985c0fce505f1c58c34c1b07c4ba843e3587d9789f380b591 |
| kampagne-x64-380001 | 16983179830 | 472d9a0b958004f35e4c9a99926a8286910a6836bf541674d1535566707b97b3 |
| kampagne-x64-385001 | 16984577160 | 5d6065999a819518bd05f1d923a98742e1b8686ce88f21564a39a250b0930dd7 |
