# App-Testkampagnen auf GitHub-Linux (A137-VERBUND/r1)

Freigabe: Fuchs 15.12.2026, ChatGPT-Chat 05:07 (@4103826) und Claude-Strang 05:11/05:15, gilt bis 06.01.2027, 23:59 Uhr.
Lead: Claude (Fragen-Strang). Externe Läufe erst nach der A136-Probe (Bedingung der Anfrage).

**Was:** `RandomLibraryTests` der App (sieben Regeln über Zufallsmediatheken: nur echte Fotos, Reisen ohne geteilte
Fotos, jede Reise gefunden, zweite Analyse gleich, Treffer nur auf bestehende Alben, Anwenden fasst kein Foto an,
Rückgängig stellt die Alben wieder her) für neue Seeds auf `ubuntu-24.04` (x64) und `ubuntu-24.04-arm`.
Nur künstliche Daten, öffentliche Logs mit Seeds, Zahlen und Fehlertexten. Nie ein Tor.

**Wie:** Ablauf `.github/workflows/kampagne-linux.yml` (Start von Hand), Job-Schritte in
`.github/actions/kampagne-lauf/action.yml`, Logik und Einstufung in `.github/scripts/kampagne_linux.py` (Tests:
`.github/scripts/tests/test_kampagne_linux.py`, mit echten Swift-6.4.3-Ausgaben grün und rot).
Der Test-Patch `k2-erster-seed.patch` (SHA-256 `d8a1852763a78533406a26c8b5971f1892ba02b864c43f18130cf443a4b93f2e`,
vom Bau-Strang für A133 gebaut, @3042f24) gibt `RandomLibraryTests` den Schalter `ALBUMIST_STRESS_FIRST_SEED`; er wird
nur im Lauf angewendet, nie committet. Ab dem Bau-PR Z218/Z219 hat die App den Schalter selbst (und 16314 als sechsten
Regressions-Seed); dann überspringt der Lauf den Patch, sobald `RandomLibraryTests.swift` `"ALBUMIST_STRESS_FIRST_SEED"`
in Anführungszeichen enthält (gleiche Regel wie Oracle A136). Passt der Patch nicht und fehlt der Schalter, bricht der
Job ab. Jedes Ergebnis vermerkt `patch` (angewendet oder uebersprungen) und die `regressionen` des geprüften App-Stands.

**Einstufung (ChatGPT-Gegenprüfung F1, @0b30249):** Jeder rote Seed wird auf der anderen Architektur nachgerechnet.
Rot auf beiden = „bestätigt“, nur auf einer = „nur x64“ oder „nur arm“ (Architektur-Befund, nie verworfen), keine
verwertbare Gegenprobe = „unbestätigt“. Hänger und Abstürze sind App-Befunde; Rechnerfehler (Bau, Maschine, kein
Ergebnis) sind getrennt und sagen nichts über die App. Die Regressions-Seeds der App laufen in jedem Block mit und zählen je
Architektur einmal. Ein Fund geht an den Bau-Strang (Befunde-Liste), der ihn mit dem kleinsten Test nachstellt.

**Seeds:** GitHub-Linux ab 100.001, nie überlappend; Oracle rechnet K2 ab 2.001 (bis ~32.000), der A136-Pilot 2.001 bis
2.300.

## Läufe

| Datum | Lauf | App-Commit | Seeds | Jobs | Ergebnis |
|---|---|---|---|---|---|
| 15.12.2026, 06:32–07:27 | [49471774879](https://github.com/fuxinger/Albumist-Research/actions/runs/49471774879) | c923e8e | 100.001–120.000 (x64 100.001–110.000, ARM 110.001–120.000) + in jedem 1.000er-Block die 5 Regressions-Seeds (50 Ausführungen je Architektur) | 2 × x64, 2 × ARM | grün: 20.000 neue Seeds, 0 rot, 0 Hänger, 0 Abstürze, 0 Rechnerfehler, keine Gegenprobe nötig. Blöcke zu 1.000: ARM 339–354 s (2,87 Fälle/s, max. 165 MB), x64 368–378 s auf dem einen und 545–556 s auf dem anderen Läufer (Läufer verschieden schnell, kein App-Befund; 2,17 Fälle/s, max. 181 MB). Gesamtdauer 55 min, längster Job 54 min. |
| 15.12.2026, 09:42–10:17 | [49499969520](https://github.com/fuxinger/Albumist-Research/actions/runs/49499969520) | 48ebb12 (#137) | 120.001–140.000 (x64 120.001–130.000, ARM 130.001–140.000) + in jedem 1.000er-Block die 5 Regressions-Seeds (50 Ausführungen je Architektur) | 2 × x64, 2 × ARM | grün: 20.000 neue Seeds, 0 rot, 0 Hänger, 0 Abstürze, 0 Rechnerfehler, keine Gegenprobe nötig; Patch angewendet. Blöcke zu 1.000: ARM 302–362 s (3,03 Fälle/s, max. 166 MB), x64 264–321 s (3,42 Fälle/s, max. 179 MB). Gesamtdauer 35 min. |
| 15.12.2026, 10:23–11:16 | [49507086533](https://github.com/fuxinger/Albumist-Research/actions/runs/49507086533) | 4aaf984 (#139, Z207) | 140.001–160.000 (x64 140.001–150.000, ARM 150.001–160.000) + in jedem 1.000er-Block die 5 Regressions-Seeds (50 Ausführungen je Architektur) | 2 × x64, 2 × ARM | grün: 20.000 neue Seeds, 0 rot, 0 Hänger, 0 Abstürze, 0 Rechnerfehler, keine Gegenprobe nötig; Patch angewendet. Blöcke zu 1.000: ARM 342–359 s (2,84 Fälle/s, max. 173 MB), x64 372–379 s auf dem einen und 522–530 s auf dem anderen Läufer (rund 40 % mehr Testzeit, also rund 29 % weniger Durchsatz; Läufertyp nicht sicher bestimmt, kein App-Befund; 2,22 Fälle/s, max. 179 MB). Gesamtdauer 53 min, längster Job 52 min. |
| 15.12.2026, 12:04–13:04 | [49525308357](https://github.com/fuxinger/Albumist-Research/actions/runs/49525308357) | 398df90 (#140, Z218/Z219) | 160.001–180.000 (x64 160.001–170.000, ARM 170.001–180.000) + in jedem 1.000er-Block die 6 Regressions-Seeds (60 Ausführungen je Architektur) | 2 × x64, 2 × ARM | **rot: 1 App-Befund.** 19.999 neue Seeds grün; Seed 175182 rot (ARM, Block 175.001, Regel „zweite Analyse gleich“, `RandomLibraryTests.swift:213`), Gegenprobe x64 im Lauf ebenfalls rot, also bestätigt; auch auf 4aaf984 rot (älter als #140) → App-Befund Z229 beim Bau. 0 Hänger, 0 Abstürze, 0 Rechnerfehler, 6 Regressionen grün; Patch übersprungen (die App liest den Startwert selbst). Blöcke zu 1.000: ARM 345–367 s (2,83 Fälle/s, max. 174 MB), x64 313–323 s auf dem einen und 519–539 s auf dem anderen Läufer (2,36 Fälle/s, max. 179 MB). Gesamtdauer 59 min, längster Job 52 min. Auswertung und Dashboard: [PR #19](https://github.com/fuxinger/Albumist-Research/pull/19). |
| 15.12.2026, 16:07–17:07 | [49571679742](https://github.com/fuxinger/Albumist-Research/actions/runs/49571679742) | 398df90 (#140, Z218/Z219) | 180.001–200.000 (x64 180.001–190.000, ARM 190.001–200.000) + in jedem 1.000er-Block die 6 Regressions-Seeds (60 Ausführungen je Architektur) | 2 × x64, 2 × ARM | **rot: 1 App-Befund.** 19.999 neue Seeds grün; Seed 188395 rot (x64, Block 188.001 im Job ab 185.001, Regel 3 „jede echte Reise ab 10 Fotos wird gefunden“, `RandomLibraryTests.swift:206`: Reisen ab 2024-05-11 (8 Tage, 200 Fotos) und ab 2024-06-05 (5 Tage, 50 Fotos) mit 0 Fotos gefunden), Gegenprobe ARM ebenfalls rot, also bestätigt → App-Befund Z231 beim Bau. 0 Hänger, 0 Abstürze, 0 Rechnerfehler, 6 Regressionen grün; Patch übersprungen. Blöcke zu 1.000: ARM 343–365 s (2,83 Fälle/s, max. 172 MB), x64 365–373 s auf dem einen und 523–537 s auf dem anderen Läufer (2,23 Fälle/s, max. 178 MB). Gesamtdauer 59 min, längster Job 53 min. Auswertung und Dashboard: A137-DASHBOARD-LAUF5/r1 (Work). |
| 16.12.2026, 02:22–02:58 | [49692093002](https://github.com/fuxinger/Albumist-Research/actions/runs/49692093002) | 0d529a6 (Doku, App-Code wie 398df90) | 200.001–220.000 (x64 200.001–210.000, ARM 210.001–220.000) + in jedem 1.000er-Block die 6 Regressions-Seeds (60 Ausführungen je Architektur) | 2 × x64, 2 × ARM (je 5.000 Seeds) | grün: 20.000 neue Seeds, 0 rot, 0 Hänger, 0 Abstürze, 0 Rechnerfehler, 6 Regressionen grün, keine Gegenprobe nötig; Patch übersprungen. Blöcke zu 1.000: ARM 352–371 s (2,79 Fälle/s, max. 173 MB), x64 314–328 s auf dem einen und 249–272 s auf dem anderen Läufer (3,13 und 3,89 Fälle/s, max. 175 MB). Gesamtdauer 36 min, längster Job 36 min. |
| 16.12.2026, 03:10–03:47 | [49699169226](https://github.com/fuxinger/Albumist-Research/actions/runs/49699169226) | 0f435b5 (Doku, App-Code wie 398df90) | 220.001–240.000 (x64 220.001–230.000, ARM 230.001–240.000) + in jedem 1.000er-Block die 6 Regressions-Seeds (60 Ausführungen je Architektur) | 2 × x64, 2 × ARM (je 5.000 Seeds) | grün: 20.000 neue Seeds, 0 rot, 0 Hänger, 0 Abstürze, 0 Rechnerfehler, 6 Regressionen grün, keine Gegenprobe nötig; Patch übersprungen. Blöcke zu 1.000: ARM 343–366 s (2,84 Fälle/s, max. 165 MB), x64 310–324 s (3,17 Fälle/s, max. 183 MB). Gesamtdauer 37 min, längster Job 36 min. |

Nächster freier Seed: 240.001 (Lauf 8 ab 240.001 läuft seit 16.12. 03:52). Bis hier 140.000 neue Seeds auf sechs App-Commits mit vier App-Code-Ständen: 139.998 grün, 2 bestätigte App-Befunde (Z229, Lauf 4; Z231, Lauf 5).

Lokaler Beleg vor dem ersten Lauf (Claude-Container, x86_64, 4 Kerne, Swift 6.4.3, App c923e8e + Patch, Breite 4):
Seeds 100.001 bis 101.000 grün, 1.005 Fälle in 276,6 s (0,28 s je Seed); künstlich roter Fall (Seeds 100.005 und 582)
wird erkannt, nachgerechnet und als „bestätigt“ eingestuft.

## Deepnote-Auswertung (ChatGPT, 15.12.2026)
Implementiert in [deepnote-auswertung.py](deepnote-auswertung.py) @22f2331, [synthetische Beispiele/Tests](deepnote-auswertung-fixture.py) @cdbcf7d. Bestehendes Basic-Projekt, ein Notebook ohne Zeitplan. Synthetischer detached-Readonly-Lauf am 15.12. 05:58 MEZ SUCCESS, 24 Kontrollen; [Beispielausgabe](deepnote-beispielauswertung.json) @f2fb035, Datenklasse synthetic_example. Keine tatsächliche GitHub-Kampagne gestartet.

Nach grüner A136-Probe und ersten echten Ergebnissen: aus EINEM gepinnten Actions-Lauf und Versuch ausschließlich kompakte `ergebnis-*.json` und optional `gesamt.json` übernehmen; keine Rohlogs oder Fotos. Quelle (Run, Attempt, App-/Patch-/Generator-Pins) unabhängig beim Abruf prüfen. Erwartete Matrix aus den gepinnten Workflow-Inputs rekonstruieren, optional separate passende Job-Zeitmetadaten. Notebook: Auswertungsfunktionen laden, Fixture-Block nur für Tests; `docs, total = load_dir(<lokaler Ergebnisordner>)`, dann `report = summarize(docs, matrix=<erwartete Matrix>, gesamt=total, synthetic=False, job_meta=<passende Metadaten oder None>)`. `table(report)` für Vergleich, `json.dumps(report, ensure_ascii=False, allow_nan=False)` für lokalen Dashboard-Import. Kein direkter privater Git-Zugang vorausgesetzt; keine neue Integration.

/1 meldet `faelle` einschließlich fünf wiederkehrender Regressionen, kumulatives Child-RSS, keine Queue-Zeit im Artefakt. Auswertung zählt nur aus vollständiger Fallzusammenfassung ableitbare grüne Seeds, behält beobachtete rote Seeds auch bei unvollständigem Block, zeigt fehlende Jobs/Blöcke, weist gemischte Pins und überlappende Primärbereiche ab; identische Dateien werden dedupliziert. Gegenproben-Funde bleiben sichtbar. Kein automatischer wissenschaftlicher oder App-Gesamt-PASS. Noch keine strukturierten Regel-IDs/Seed-Merkmale oder pro Block exakte Speicherverläufe in /1: nur feste Fehlertext-Kategorien als Zeilenzählung; optional später versioniertes strukturiertes Producer-Format mit Claude abstimmen. Fälle/s bezieht sich auf verwertbare neue Seeds je gemeldeter Primär-Rechensekunde, nicht Wall-Clock, Build oder Wartezeit. Vergleich unterschiedlicher Architekturen nur bei hinreichend vergleichbaren Seed-Bereichen; synthetische Beispiele sind keine Leistungsdaten.
