# A137 Linux – Lauf 13, unabhängige Artefaktprüfung

16.12.2026, 08:36–09:16 MEZ. [Actions 49745214811, Versuch 1](https://github.com/fuxinger/Albumist-Research/actions/runs/49745214811/attempts/1). App `86bd43829728c919c314e236449fa11c931f01d0`, Workflow `cebfb8d3eff0bca6600409c5ae2cb12d3d140209`.

| Architektur | Neue Seeds geprüft | Grün | Rot | Rechensekunden | Neue Seeds/s | Max. Child-RSS (MB) |
|---|---:|---:|---:|---:|---:|---:|
| arm | 10.000 | 9.999 | 1 | 3470.9 | 2,8811 | 172 |
| x64 | 10.000 | 10.000 | 0 | 3014.8 | 3,317 | 181 |

**Z229, Seed 355647.** Regel 4 in `RandomLibraryTests.swift:213` schlug im ARM-Primärlauf und in der x64-Gegenprobe fehl. Die zweite Analyse lieferte neun Vorschläge, die erste acht. x64: Block 355.647, 7 Fälle, 4.1 s. arm: Block 355.001, 1.006 Fälle, 343.6 s. Die Gegenprobe zählt nicht zu den 20.000 neuen Seeds. Alle Regressions-Seeds waren in den Primärblöcken grün.

## Abnahme

Alle 6 ZIPs stimmen mit den von Actions gemeldeten SHA-256-Digests überein und bestehen die ZIP-CRC-Prüfung. Bei 21 Blocklogs stimmen gestartete Seedmenge, Fallzahl, Rotmenge und Abschlussstatus mit den Ergebnis-JSONs überein. Primärbereiche, Regressionsliste und `gesamt.json` sind abgeglichen. Der Befundjob meldete den bestätigten App-Fehler. Hänger, Abstürze und Rechnerfehler: jeweils 0. [Dashboard-Datensatz](49745214811-1.json)

| Artefakt | ID | SHA-256 |
|---|---:|---|
| gegenprobe-x64 | 16977141417 | f104e20866df91b71b20d287ac679356105fa7934e86314ba98844cc4b75a9b5 |
| kampagne-arm-350001 | 16974839846 | 285b8d3abfdbb61e53fcb334b73806b829d76bad4f341d8487e8de38249146cb |
| kampagne-arm-355001 | 16977130486 | 7cd4ba9485f7aea664a63855f3f8e6a5741a136d645470c175da1e9d272931cd |
| kampagne-gesamt | 16976244456 | 393f7bf222d433ef052e4ab5f3da32b3541a40470c0961daefe2637ccc6802f4 |
| kampagne-x64-340001 | 16975498362 | 7b02f1d48b363b6113f4c0e79f5b52f23be7b841a4fd42b65b6f808155a89776 |
| kampagne-x64-345001 | 16976525310 | df2695880bee74832151002f5018781b9ea6c307713507643f798a1a9c2bf8a6 |
