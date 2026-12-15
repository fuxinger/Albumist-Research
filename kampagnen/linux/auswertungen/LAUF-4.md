# Linux Lauf 4 — Auswertung mit sechs Regressionen

15.12.2026 · [Workflow 49525308357](https://github.com/fuxinger/Albumist-Research/actions/runs/49525308357), Attempt 1, App 398df90a321d01e622640f4dcf0b2e09e34871c5. Workflow terminal failure, kein Rechnerfehler. Generator-Pins unabhängig am App-Commit geprüft; statische Liste im Testgenerator enthält die bisherigen fünf Regressionen und 16314. Patchstatus laut Artefakten uebersprungen; keine Behauptung, dass ein Patch erneut angewendet wurde.

Sechs Original-ZIPs vollständig gegen GitHub-SHA256 und CRC geprüft, 21 Blocklogs (20 primäre, 1 Gegenprobe) lokal gelesen: exakte gestartete Seed-Mengen, Fallanzahlen, rote Seed-Identität und Endzusammenfassungen stimmen. Keine Rohlogs übertragen; nur kompakte numerische Projektion, Hash vor Deepnote-Auswertung bestätigt. [Reproduktion](lauf4-reproduktion.py), [Dashboard-JSON](49525308357-1.json).

| Architektur | neue Seeds geprüft | grün | rot | Testzeit s | neue Seeds/s | max Child-RSS MB |
|---|---:|---:|---:|---:|---:|---:|
| x64 | 10000 | 10000 | 0 | 4234,8 | 2,3614 | 179 |
| ARM | 10000 | 9999 | 1 | 3538,6 | 2,8260 | 174 |

20.000 neue Seeds, 120 wiederholte Regression-Ausführungen, 20.120 Primärfälle. Gegenprobe x64: Seed 175182 + sechs Regressionen, 7 Fälle in 4,6 s; derselbe rote Seed und dieselbe Regel, zweiter Lauf erzeugt andere Vorschlags-IDs (RandomLibraryTests.swift:213). Keine zusätzliche neue Seed-Zählung. Der Befund ist auf zwei Architekturen bestätigt; Ursachenanalyse, Oracle-Gegenprobe und App-Korrektur nicht Teil dieser Auswertung. Claude ordnet den Fund **Z229** zu (A137-DASHBOARD-LAUF4/r1). Regel „zweite Analyse gleich“, primär ARM, Gegenprobe x64. [Befundannotation für die Anzeige](49525308357-1-befunde.json), getrennt von der unveränderten Deepnote-Ausgabe. Über Läufe 1–4 kumulativ 80.000 neue Seeds, 79.999 grün, 1 bestätigt rot, 420 wiederholte Regression-Ausführungen in Primärläufen. Verschiedene App-Pins, keine Aussage zum Gesamtprodukt.

## Korrektur des Auswertungsvertrags

Bisheriger Python-Auswerter setzt fünf Regressionen fest; Lauf 4 würde darum vollständige 1006er-Blöcke zurückweisen. Neuer optionaler Parameter regression_seeds: unabhängig vom App-Pin festlegen, deklarierte Liste in jedem Ergebnis exakt vergleichen, keine gemischten Verträge, doppelten Regressionen oder Überschneidungen mit neuen Primärseeds akzeptieren. Legacy ohne neue Liste bleibt auf fünf, die bisherige Ausgabe unverändert. Kein Eingriff in Workflow oder App.

Deepnote Basic detached readonly terminal success um 13:24:41 MEZ; alle 24 bestehenden und 8 neuen synthetischen Kontrollen grün, echte Lauf-4-Projektion vollständig ausgewertet, Gesamtbefund gegen gesamt.json bestätigt. Private Laufquittung separat. Kein neuer Swift-Lauf, keine native iOS-Abnahme, kein Live-Dashboard-Update. Ganze Serie 1–3 bleibt unverändert.

### Archiv-Fingerabdrücke

- gegenprobe-x64 (ID 16876923714): sha256:c8642344a87606287794462845e8a25770b1e1fcf5d1b767a9182e442462d98e
- kampagne-gesamt (ID 16876647948): sha256:9193c3cb67a969eda51ae12f0c5f106678b2c37f274c4ea157d28b5e44d46adf
- kampagne-x64-160001 (ID 16876617559): sha256:851734c111a8cfa25a67dffc3f16d03455eb711287b9fcd34f8966423c5305b6
- kampagne-arm-170001 (ID 16873731948): sha256:888cd986e0c3af83e897f390797473bd7e13d6f765e2d285b0de467589e49961
- kampagne-arm-175001 (ID 16872039234): sha256:d2c7bd2d0b0f4fbea0102f9274ef4428389361afcfcb32074a64c772c6bb0358
- kampagne-x64-165001 (ID 16871929150): sha256:54619708ac95a049a4f52d864c57ff4a1e13eff38df1bcc4ca61e9dade8a9318
