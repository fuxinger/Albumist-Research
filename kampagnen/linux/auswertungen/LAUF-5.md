# Linux Lauf 5 – Ergebnis und Dashboard-Zeile

15.12.2026 · [GitHub Actions 49571679742](https://github.com/fuxinger/Albumist-Research/actions/runs/49571679742), Versuch 1. App `398df90a321d01e622640f4dcf0b2e09e34871c5`; Seeds 180.001–200.000. Der Lauf ist abgeschlossen und GitHub meldet `failure`. Die vier Rechenjobs, die Auswertung und die Gegenprobe wurden technisch abgeschlossen. `gesamt.json` meldet einen bestätigten App-Testbefund und keinen Rechnerfehler. Der Job `befund` ist rot.

| Architektur | neue Seeds geprüft | grün | rot | Sekunden Rechenzeit | neue Seeds/s | max Child-RSS MB |
|---|---:|---:|---:|---:|---:|---:|
| arm | 10000 | 10000 | 0 | 3538.9 | 2.8257 | 172 |
| x64 | 10000 | 9999 | 1 | 4484.8 | 2.2298 | 178 |

**Seed 188395:** Primärlauf x64, Block 188.001; auf ARM bestätigt. Auf beiden Architekturen zwei Assertion-Verletzungen für dieselbe Regel am selben Seed, daher **ein** neuer roter Seed. [RandomLibraryTests.swift:206](https://github.com/fuxinger/albumist-ios/blob/398df90a321d01e622640f4dcf0b2e09e34871c5/Tests/AlbumistEngineTests/RandomLibraryTests.swift#L202-L207) verlangt, dass mindestens 80 % der Fotos einer Generator-Reise in einem passenden Vorschlag vertreten sind. Die ARM-Gegenprobe enthält diesen Seed und sechs Regressionen, sieben Fälle in 5,0 s, außerhalb der Primärzahlen. Claude hat **Z231** vergeben. Laut [Claudes Befund](https://github.com/fuxinger/Albumist-Research/blob/39449596cf5953d2e5efac42e50e3d523c79f6ac/anfragen/offen/A137-DASHBOARD-LAUF5-r1.md) erreichten zwei Reisen im Mai und Juni 2024 keine Fotoabdeckung. Z229/175182 gehört zu Lauf 4 und betrifft eine andere Regel.

20.000 neue Seeds, davon 19.999 grün. In 20 Primärblöcken wurden zusätzlich 120 Regressionen ausgeführt, kein roter Regressionsseed. Zusammen mit den getrennten Läufen 1–4 ergeben sich 100.000 neue Seeds, 99.998 grün, zwei bestätigte rote Seeds und 540 wiederholte Regressions-Ausführungen in Primärblöcken. Die App-Pins der fünf Läufe sind verschieden. Die [Dashboard-Zeile](49571679742-1.json) entspricht byteunabhängig dem überprüften Deepnote-Ergebnis. Die getrennte [Befundannotation Z231](49571679742-1-befunde.json) ist an den exakten Blob der Dashboard-Zeile gebunden.

## Abnahme und Reproduktion

- Sechs ZIPs gegen die GitHub-Artefakt-Digests und CRC geprüft. In allen 21 Blocklogs stimmten exakte gestartete Seedmenge, Fallzahl, Rotmenge und Abschlussstatus mit den Ergebnis-JSONs überein. Lauf, Attempt, App-Commit, drei Generator-Blobs und sechs Regressionen separat geprüft. Patchstatus laut Artefakten `uebersprungen`; der SHA ist der im Ergebnis aufgezeichnete Patch-Pin, kein Anwendungsbeleg.
- Der [Auswerter aus PR #19](https://github.com/fuxinger/Albumist-Research/blob/9215525212ded11ebca0fc3d17d77f8c727428a3/kampagnen/linux/deepnote-auswertung.py) und sein [Vertragstest](https://github.com/fuxinger/Albumist-Research/blob/9215525212ded11ebca0fc3d17d77f8c727428a3/kampagnen/linux/deepnote-auswertung-vertragstest.py) wurden bytegenau gepinnt. Lokal und in einer schreibgeschützten, getrennten Deepnote-Basic-CPU-Ausführung: **32/32** Vertragsprüfungen und `RUN5_VERIFIED`; Ausgabe gegen den lokalen JSON-Wert zurückgelesen. In die Auswertung ging nur die [numerische Projektion](lauf5-reproduktion.py), keine Rohlogs.
- Zur Reproduktion zuerst den gepinnten Auswerter und Vertragstest, danach `lauf5-reproduktion.py` in demselben Python-Namensraum ausführen. Die Projektion prüft ihren SHA-256 und die erwartete Matrix; die Ausgabe enthält `primary_cases=20120` und `counter_cases=7`. Kein Swift-Neustart und keine Live-Dashboard-Installation.

| Artefakt | ID | GitHub-Digest |
|---|---:|---|
| kampagne-x64-185001 | 16902186545 | `sha256:a638fa52fecd10129540316a052bb524cccb6e9e6a24e2798e0ac49775bbc2f7` |
| kampagne-gesamt | 16902073029 | `sha256:f8b4fd4a77b64115a29427531b3b8903eabd8edf1d43ccbb5c4f634c0f8ee93b` |
| gegenprobe-arm | 16901627308 | `sha256:1f317c96bb3618d1d928e50bb18e8f85c47acf89dea57843a9e97cc08dad4279` |
| kampagne-arm-190001 | 16899717146 | `sha256:d05c97e62d77ea512e1cde5b5d1ea2fc8189e96d177fdc9ba8a360f2a84b5233` |
| kampagne-x64-180001 | 16898264699 | `sha256:82f3dcc8a0930522483899e854bf361c86015e6a5023f74583aa6d7b5513e137` |
| kampagne-arm-195001 | 16897559015 | `sha256:b7e665f9148bec4c2177eda3d8b3bc583add6dbcc7ed9795cce420d95e5a0994` |
