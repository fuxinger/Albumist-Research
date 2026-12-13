# Delta 1: Protokoll der unabhängigen Gegenprüfung und ihres Abgleichs

| Kopf | Inhalt |
|---|---|
| Prüfer | Claude Fable 5.2 (`claude-fable-5-2`) als Unter-Agent, Denkstufe max ausdrücklich gesetzt; eine Runde |
| Zeitraum | 13.12.2026, 19:46:13 bis 20:11:02 UTC (rund 25 Minuten) |
| Grundlage | Dateien `20` bis `25` dieses Ordners (Stand der `98_*`-Kopien), die Quellen selbst (`c8d1e70`, `434072b`, iOS `cca53fa`), Phase A nur lesend; keine Herleitung des Erstprüfers außer diesen Dateien |
| Grenzen des Prüfers | nur lesend, `gh api` nur GET, lokale Tests nur der Tore, keine Netzziele außer der GitHub-API, keine privaten Repositories |
| Wortlaut | `26b_gegenpruefung_wortlaut.md` (54.986 Byte, sha256 `c1c73d46…a96a6`), unverändert übernommen |
| Abgleich | jeder Punkt vom Erstprüfer an der Quelle nachgeprüft (Kommandos unten); Korrekturen als eigene Datei `skripte/delta_korrekturen_gp.py`, Stand davor reproduzierbar mit `delta_build.py --vor-gegenpruefung` (sha256-gleich mit `98_*`) |

Ergebnis: Kein Befund wurde im Kern widerlegt. Übernommen wurden alle Korrekturen und alle acht neuen Punkte; ein neuer
Befund (N-09) kam hinzu. Angepasst wurde nur die Benennung der Schwere (die Gegenprüfung nennt GP-01 „schwer“, das
Register dieser Prüfung kennt „hoch, P1“).

## Abgleich je Punkt

| Punkt | Urteil der Gegenprüfung | an der Quelle nachgeprüft | Entscheidung, Ort der Änderung |
|---|---|---|---|
| N-05 | bestätigt mit Korrektur (mittel): kein belegter Widerspruch, „IaC endet“ falsch, „einzige Wiederherstellung“ falsch, 20.12. nur Empfehlung, als Nachtrag zu B-04 „mittel“ | Offensivplan `:5`, `:12`, `:14`, `:23-24`, `:33`; `main.tf:35`, `:194`, `:224`; `install_telemetry.sh:11`, `:40`; `worker_budget_guard.py:9`, `:39-40`, `:49-50`; RESUME `:136` | übernommen: N-05 neu gefasst (Klasse Risiko, mittel, P1 terminiert), `24` A, D, G, H |
| GP-01 | neu, schwer: Journal des Runners fasst 128 Einträge, 97 verbraucht | `private_task_runner.py:64-69`, `:90-96`; `pull_runner.py:84-92`; RESUME `:139` (77), `:169`, `:181` (97) | übernommen als **N-09** (hoch, P1); `24` A, D, H; B-04 |
| GP-02 | neu, mittel: Weg und Umfang der Sicherung fehlen | `services.tf:1-36` (Bucket nur Entwurf), Offensivplan `:33`; Tasks `mission_control_tailscale_*` vorhanden | übernommen in N-05 (Alternativen, Abhilfe) und E-13 |
| N-01 | bestätigt mit Korrektur (klein): Auslegung offenlegen; „ohne CI“ kein Regelverstoß; „Prüfstand wurde Hauptstand“ ungenau | RESUME `:138-139`, `:178`; Offensivplan `:14`; `automated_gate_regression_v1.py:1`, `:34`; `gh api …/branches/main` → `protected: false`, `…/rulesets` → 0; Abschluss 18:54:05 UTC, Commit 18:55:05 UTC | übernommen: Titel, Unsicherheit, Auswirkung, Abhilfe; E-12 |
| N-04 | bestätigt mit Korrektur (klein): Risiko statt Widerspruch | `oracle_offensive_dispatch_backup_v1.py:2`, `:34`, `:36`, `:38`, `:51`, `:55` | übernommen: Klasse, Titel, Tatsache, Abhilfe |
| N-03 | bestätigt mit Korrektur (klein): T12 zirkulär, T03/T04 schwächer, Matrix 16 × 256 mal 256 × 256, nur `be1e8df` missverständlich | RESUME `:163`; Commit-Titel `be1e8df`; `t03_t04_robustness_bundle_v1.py:26-28`, `:81-82`; Nachbau `t12_nachbau.py` vom Erstprüfer erneut ausgeführt: Pixel 24/12/0, Persistenz 24/4/0, Helligkeitsregel 24/0/0 | übernommen |
| GP-03 | neu, klein: keine öffentliche v1 von T12 v2 und T03/T04 v2 | `git log --all -- …_v1.py` leer | übernommen in N-03 |
| N-02 | bestätigt mit Korrektur (mittel): Videos über das Vorschaubild, T04 mit Produktbezug, Stufe mittel als Bewertung, Abnahme ohne Quote | iOS `VisionAnalyzer.swift:330`, `:348`, `:383-386`; `AnalysisContracts.swift:254-258`; `docs/PRODUCT_SPEC.md:41`; Video-Schnittstellen nur in `FilmProofTests+Probes.swift`; Offensivplan `:33`; RESUME `:178` | übernommen: Klasse, Stufe, Tatsache, Alternativen, Akzeptanz; M-17 |
| N-06, GP-04 | bestätigt; drei Quittungen mit fremder Commit-Nachricht | `automated_gate_regression_v1.py:26`; dieselbe Nachricht in beiden T03/T04-Tasks (legitim nur in `t07_independent_reference_metadata_v1.py`) | übernommen in N-06 |
| N-07 | bestätigt mit Korrektur (klein): sieben von zehn Umgebungen ohne Abnehmer | Gruppen in `oracle_offensive_toolchain_v2.py:15`, `oracle_offensive_extension_v1.py:16`; Abnehmer per `grep` nur `video-env`, `vision-env`, `inference-env` | übernommen |
| N-08, GP-05, GP-07 | bestätigt mit Korrektur (klein): 138/75 statt 136/73; Register nur mit gelungenen Läufen | `pins_pruefen.py` korrigiert und erneut ausgeführt → 138, 63, 75; RESUME `:157` (86), `:163` (91), `:166` (93), `:169` (94), `:172` (95), `:181` (99), „blocked“ stets 7 | übernommen; `25` Abschnitt 5 |
| NS-01, NS-02, NS-04 | Korrekturen (klein): Entwurf statt vorregistriert; Versionen nicht im Quelltext gepinnt; 24,8436 % statt 24,8423 % | Protokoll `:1`, `:23`; `toolchain_v3.py:16`, `:65`; RESUME `:157`; 1.851 / 7.451 = 24,8423 % | übernommen |
| NS-03, NS-05 | bestätigt | – | unverändert |
| `22` | M-07 zu hoch; M-10, M-12 teilweise; M-21, M-22 „implementiert“ nur Eigenangabe; M-01 nur lokal | RESUME `:181` (Berlin v1 BLOCKED, v2 HTTP 406, drei Tasks offen) | übernommen: M-07 jetzt „implementiert“ |
| `23` | B-04, B-11, B-12 umformulieren; B-24 Fehlzuordnung | Phase A `06_befundregister.csv`: B-24 betrifft Rechte der Modellkandidaten, B-12 die Formate der Tore, B-11 die Rechenleistung | übernommen |
| `24`, 18 Punkte | 8 mittel, 10 klein | einzeln nachgeprüft (u. a. 16 neue Einträge per `git diff -U0 … \| grep -c '^+###'`; Commit-Zeiten `bc526fd` 17:52:28 bis `90a45cc` 17:58:48, Offensivplan 18:09:20 UTC; TRECVID in `INDEPENDENT_REFERENCE_CANDIDATES_20261213.md:15-18`; fünf Macs in iOS `docs/TESTFLIGHT.md:212`, `:243-244`, `:838`) | alle übernommen; `24` neu geschrieben |
| GP-06 | neu, mittel: macOS-Läufe der Forschung teilen die fünf Macs des Kontos | iOS `docs/TESTFLIGHT.md:212`, `:243-244`, `:838` | übernommen in `24` G und H (betrifft einen Vorschlag des Erstprüfers, darum kein eigener N-Befund) |
| GP-08 | neu, klein: erster Testlauf ohne `-B` | `__pycache__` mit Zeitstempel 19:29:38 UTC im entpackten Stand | übernommen; `25` Abschnitt 4 |

## Was die Gegenprüfung nicht prüfen konnte

Private Belege; Oracle-Angaben (Testende, Karenz, Always Free, Objektspeicher, ob der Bucket existiert) und GitHub-Preise
für Macs; Eigentümerzitate; Zeilenangaben zu M-03 und M-04; neun der 15 nur per Muster geprüften Tasks; die
`--selftest`-Kontrollen der Tasks; Kanten-Arm, voller Hybrid-Detektor und x264-Hälfte bei T12; T03/T04-Nachbau (OpenCV
fehlt lokal). Diese Punkte stehen im Fortsetzungspunkt (`29`).

## Skripte der Gegenprüfung

`skripte/gegenpruefung/t12_nachbau.py`, `pins_gp.py`, `tripel_gp.py` (Arbeitskopien des Prüfers, unverändert übernommen).
