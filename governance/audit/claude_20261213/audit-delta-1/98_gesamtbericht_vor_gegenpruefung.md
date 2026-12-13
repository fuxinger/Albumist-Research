# Albumist: Gesamtbericht und Masterplan nach der Delta-Prüfung 1

Stand 13.12.2026. Nur lesend erstellt: keine Commits, Pull Requests, CI-Läufe, Ressourcen oder Kosten. Die Phase A
bleibt unverändert in `/mnt/project-files/audit-phase-a/` (Prüfsumme der Datei `SHA256SUMS`:
`2f09436dbb5340ec2eea24ce4681964c153245e8ab53fe124db76d89b5f46660`). Alles, was nach Phase A erkannt wurde, trägt die
Marke **[Δ1]** und eigene IDs (N-, NS-, M-, E-12 bis E-14). Die IDs der Phase A (B-01 bis B-30, S-01 bis S-08, E-1 bis
E-11) gelten unverändert weiter.

| Rahmen | Inhalt |
|---|---|
| Auftrag [Δ1] | Delta-Prüfung aller Änderungen seit dem Prüfstand der Phase A; ursprüngliche Prüfung erhalten, Nachträge getrennt; keine erneute Prüfung unveränderter Bereiche (Auftrag des Eigentümers vom 13.12.2026, 19:22 UTC) |
| Stände | iOS `cca53fa7dd99` (unverändert) · Research `main` `c8d1e702b8e7` (Phase-A-Pin `0ad28eab2f57`, 46 Commits, 37 Dateien, +5.238/−4 Zeilen) · Medienzweig `434072b67a1e` (unverändert; Inhalt seit `941eaad` in `main`) |
| Quellen des Delta | Git-Historie beider Repos, GitHub-API (offene PRs), `governance/RESUME_CURRENT.md` (14 neue Einträge, jetzt gelesen, weil Phase A eingefroren ist), alle 37 geänderten Dateien |
| Nicht zugänglich | private Forschungsnachweise (Log-Repository, Belegregister, Abschlussquittungen): 73 von 136 im Nachtrag genannten Hashes sind nicht öffentlich, 15 davon als Commit bezeichnet. Das private Log-Repository wurde nach der Handoff-Regel „kein pauschaler Zugriff auf private Logs“ bewusst nicht angefordert. |
| Prüfer | Claude Opus 5.5 (`claude-opus-5-5`), Denkstufe max laut Sitzungseinstellung; Gegenprüfung in `26_gegenpruefung_delta.md` |
| Dateien | `20` Inventar (46 Commits, 37 Dateien) · `21` neue Befunde N-01 bis N-08 (CSV, JSON mit NS-01 bis NS-05 und E-12 bis E-14) · `22` Status von 25 Maßnahmen in fünf Stufen · `23` Status der Befunde B-01 bis B-30 · `24` dieser Bericht · `25` Kommandos · `26` Gegenprüfung · `29` Fortsetzungspunkt |

Zeilenangaben zu `governance/RESUME_CURRENT.md` nennen die Überschrift eines Eintrags; der Text steht in der Folgezeile.

---

## A. Kurzfazit [Δ1]

**Gesamtbild.** Seit dem Prüfstand der Phase A sind App und Medienzweig unverändert. In der Forschung lief während des
Audits, zwischen 17:52 und 19:10 UTC, eine „Oracle-Offensive“: 23 neue Task-Skripte, zehn isolierte
Werkzeugumgebungen, OCR-Entwicklungsergebnisse, Vergleiche auf generierten Daten, Kandidaten für unabhängige Referenzen
und die Übernahme des automatischen Entwicklungs-Vorabtors in `main`. Die Einträge sind ungewöhnlich ehrlich und alle
30 öffentlich prüfbaren Quellpins stimmen. Wissenschaftlich validiert ist weiterhin nichts. Die vier Blocker der
Phase A sind unbearbeitet: Datenschutzweg für natürliche Fotos (B-02), Vertrauensanker der Tore (B-03), Sicherung
außerhalb der VM (B-04) und die Produktfragen der Reise-App (B-10, F1, F2). Neu sind ein Datumswiderspruch bei der
Sicherung, eine überzeichnete Darstellung des Routing-Kandidaten und ein Merge ohne CI gegen die eigene Regel.

| Bereich | Phase A | Nachtrag [Δ1] | Stufe jetzt |
|---|---|---|---|
| Aussagekraft der Forschung | kritisch (B-01) | 0 validiert; neue Ergebnisse nur Entwicklung oder generiert | **kritisch**, unverändert |
| Datenschutzweg und Tore | hoch (B-02, B-03) | Entwicklungs-Vorabtor in `main`, lokal reproduziert, korrekt abgegrenzt; kein Datenschutzweg, kein Anker | **hoch**, unverändert; N-01 |
| Infrastruktur und Frist | hoch (B-04, B-05) | Plan rechnet mit 08.01., IaC endet 06.01. 22:59 UTC; nur eine Mini-Sicherung auf derselben Platte; Push-Code 95-fach kopiert | **hoch**, verschärft; N-05, N-06 |
| Ausrichtung der Forschung | hoch (B-10, B-11) | 23 Tasks: T07 mit Tesseract, T03/T04 und T12 generiert, Infrastruktur; kein Task zu F1, F2, B-02, B-04, E-3 | **hoch**; N-02, N-07 |
| Aussagekraft neuer Zahlen | – | generierte Vergleiche teils zirkulär; Routing-Prüfung nur behauptet | **mittel**; N-03, N-04 |
| App | Fotoschutz niedrig; Geräte hoch | unverändert, nicht erneut geprüft | wie Phase A |

**Stand der 25 Maßnahmen nach fünf Stufen** (Einzelheiten in `22_massnahmenstatus.csv`):

| Höchste erreichte Stufe | Zahl | Maßnahmen |
|---|---|---|
| geplant (oder Steuerungsdokument) | 3 | M-06, M-08, M-23 |
| implementiert, noch nicht ausgeführt | 2 | M-19, M-20 |
| ausgeführt laut Eigenangabe (privater Beleg, nicht eingesehen) | 17 | M-02 bis M-05, M-07, M-09 bis M-18, M-21, M-22 |
| Feststellung laut Eigenangabe | 2 | M-24, M-25 |
| technisch verifiziert, unabhängig | 1 | M-01 (Tests lokal reproduziert, Blobgleichheit) |
| wissenschaftlich validiert | 0 | – |

**Die fünf wichtigsten Schritte jetzt** (Abschnitt H): (1) Sicherungsziel freigeben, sichern und die Wiederherstellung
auf einem zweiten Ziel vor dem 20.12.2026 testen (E-13, N-05, B-04). (2) Restliche Testzeit auf F1 und F2 und die
Blocker ausrichten statt auf weitere Breite (E-14, N-02). (3) Datenschutzweg entscheiden (E-1, B-02). (4) Push-CI für
Research-`main` und einen zentralen Publisher im Runner (E-12, N-01, N-06). (5) Den vorhandenen verkleinerten
Audit-Belegindex teilen, damit Ausführungsangaben prüfbar werden (E-6, B-20, N-08). Daraus folgt keine Freigabe.

---

## B. Was sich seit Phase A geändert hat [Δ1]

- **iOS:** `main` identisch mit `cca53fa`. Offene PRs #121 (Entwurf, zuletzt 05:55 UTC) und #124 (Dependabot, 14:03 UTC)
  wurden vor dem Prüfstand zuletzt geändert und gehören nicht zum Delta.
- **Medienzweig:** unverändert `434072b`; PR #4 ist offen, obwohl sein Code seit `941eaad` in `main` liegt (N-01).
- **Research-`main`:** 46 Commits. Vier betreffen die Audit-Übergabe (17:12 bis 17:34 UTC), 42 die Offensive (17:52 bis
  19:10 UTC); 16 Commits ändern nur `RESUME_CURRENT.md`. Geändert sind 37 Dateien: 23 Task-Skripte (11 Infrastruktur,
  7 T07, 2 T03/T04, 1 T12, 1 T02, 1 Tor-Regression), 7 Dateien der Tore (blob-gleich mit dem Medienzweig), der
  Offensivplan, zwei Dokumente zu Referenzen und OCR-Protokoll, drei Audit-Dokumente und das RESUME.
- **Unverändert seit dem Pin** (darum nicht erneut geprüft): Runner, IaC, Telemetrie, Budgetwächter,
  `coverage_launch_gate.py`, `expanded_test_coverage.json`, `validate_expanded_coverage.py`; weitere Zweige der Research
  haben seit dem Pin keine neuen Commits.

## C. Methode der Delta-Prüfung [Δ1]

Fünf Stufen je Maßnahme: **geplant** (in Plan oder Protokoll, kein Code) · **implementiert** (Code im öffentlichen Repo,
Quellpin geprüft) · **ausgeführt** (Abschlussbeleg laut Eigenangabe, privat) · **technisch verifiziert** (vom Auditor
unabhängig nachvollzogen) · **wissenschaftlich validiert** (unabhängige Referenz oder Holdout nach
`REVIEWED_SAMPLE_PLAN`, mit Abnahme). Geprüft wurden: alle Quellpins im RESUME gegen Git (30 von 30 Tripel aus Commit, Pfad und Blob stimmen; `pins_pruefen.py`), alle
berichteten Kennzahlen auf Stimmigkeit, die Tore durch lokale Tests, acht Task-Skripte in den entscheidenden Teilen, die
übrigen 15 per Muster-Scan (Netz, Prozesse, Grenzen, Publikation, Fristen). Die Kommandos stehen in `25_kommandos.md`.

## D. Neue Befunde [Δ1]

| ID | Stufe, Priorität | Klasse | Befund |
|---|---|---|---|
| N-01 | mittel, P2 | Widerspruch (belegt) | Das Entwicklungs-Vorabtor kam per Direkt-Push ohne PR und CI in `main` (`941eaad`), entgegen der eigenen Regel „no architectural merge before audit reconciliation“ (`RESUME_CURRENT.md:138`). Technisch sauber: blob-gleich mit dem geprüften Zweig (ohne dessen zwei Testquittungen), 18 + 20 + 16 lokal grün, der neue Status öffnet keinen konfirmatorischen Pfad. |
| N-02 | hoch, P1 | Lücke (belegt) | Die Offensive arbeitet an Suites mit geringem Produktbezug (Tesseract auf historischen Fraktur-Zeitungen, generierte Duplikate und Schnitte, Werkzeuge), während die App Apples Texterkennung nutzt, keine Nah-Duplikate erkennt und keine Videos analysiert. F1, F2, B-02, B-04 und E-3 bleiben unbearbeitet. |
| N-03 | mittel, P2 | Risiko (belegt) | Generierte Vergleiche sind teils zirkulär: Der Schnitt-Detektor enthält Regeln genau für die erzeugten Fallarten (F1 = 1,0). Als Softwarekontrolle brauchbar, als Methodenvergleich nicht. |
| N-04 | mittel, P2 | Widerspruch (belegt) | Der Routing-Kandidat prüft übergebene Wahrheitswerte wie `authenticated` und `cost_policy_verified`; das RESUME beschreibt „authenticated … gates“. |
| N-05 | hoch, P1 (vor 20.12.) | Widerspruch (belegt) | Der Offensivplan nimmt den Ablauf am 08.01.2027 an und sichert am 04.–05.01.; Runner, Telemetrie und Worker-Zulassung enden am 06.01.2027 um 22:59 UTC. Ausgeführt ist nur die Sicherung eines Index mit 7 Einträgen auf derselben Platte. |
| N-06 | mittel, P2 | Risiko (belegt) | Der Push-Code mit Runner-Schlüssel steckt in 95 Task-Skripten; ein Sperrfehler (Exit 124) wurde nur per Konvention in der Folgetask behoben. |
| N-07 | niedrig, P3 | Risiko (belegt) | Werkzeugausbau ohne benannten Abnehmer: 10 Umgebungen, 685 MB Archive, darunter PyTorch, Optuna, Polars, Memray, auf einer Maschine mit Ablaufdatum. |
| N-08 | niedrig, P3 | Risiko (belegt) | „verified“ im privaten Register (92 von 99) heißt Eigenrücklesung; 73 von 136 genannten Hashes sind nicht öffentlich. |

Zählung [Δ1]: 2 hoch, 4 mittel, 2 niedrig; 3 Widersprüche, 5 Risiken oder Lücken; keine Hypothese, nichts kritisch.
Alle Felder in `21_delta_befundregister.csv`.

## E. Positive Nachträge [Δ1]

- **NS-01 Vorregistriertes OCR-Protokoll** (`T07_INDEPENDENT_OCR_PROTOCOL_20261213.md`): feste Arme und Normalisierung,
  gepaarte Gruppen-Bootstrap-Intervalle, Fehler im Nenner, Versiegelung vor der Inferenz, keine Abstimmung auf der
  Auswertung. Stufe geplant.
- **NS-02 Lieferkette der Werkzeuge** (`oracle_offensive_toolchain_v3.py:60-139`): SHA256 je Archiv, nur conda-forge,
  Umleitungen nur auf dieselbe Ressource, nur CPU-Builds, Lizenzmetadaten, Offline-Installation, Grenzen für Speicher und
  Zeit. Restschwächen: installierte Hashes dürfen fehlen (`:139`), Lizenzfilter nur als Negativliste (`:105`).
- **NS-03 Enger Netzzugriff für Referenzen:** feste URLs, keine fremden Umleitungen, Größe und MD5 gepinnt, nur Metadaten
  und XML.
- **NS-04 Ehrliche Einträge:** 30 von 30 öffentlichen Quellpins stimmen; jede Ergebnisangabe nennt ihre Grenzen; die
  Kennzahlen sind stimmig (CER 7.451 und 5.600 von 51.948 Zeichen; F1 0,9505; 48 Schnitte).
- **NS-05 Entwicklungsstatus technisch abgegrenzt:** `PASS_AUTOMATED_DEVELOPMENT_PREFLIGHT_ONLY` wird von
  `sample_plan.py:56`, `autonomous_runner.py:84` und `specialist_run.py:53` nicht akzeptiert; Video und PDF lehnt der
  automatische Pfad ab (`automated_input_preflight.py:36`).

## F. Wirkung auf die Befunde der Phase A [Δ1]

| Befund | Status nach Δ1 | Grund |
|---|---|---|
| B-01 | unverändert, kritisch | 0 validiert; neue Ergebnisse Entwicklung oder generiert |
| B-02 | unverändert | kein positiver Datenschutzweg; T02-Bindung nur Metadaten |
| B-03 | unverändert, Muster wiederholt | Vertrag und Hash kommen beim neuen Pfad vom Aufrufer (`input_gate.py:106-116`); N-04 |
| B-04 | verschärft, teilweise adressiert | Datumswiderspruch und späte Sicherung (N-05); Paketmanifest exportiert (M-16) |
| B-05 | unverändert, Exposition gestiegen | 23 neue Tasks in rund 80 Minuten mit Schlüsselzugriff; Freigaben als Zitate; N-06 |
| B-10 | unverändert | keine macOS-Laufzeit; stattdessen ONNX und PyTorch unter Linux |
| B-11 | gestützt, weiter Hypothese | Breite statt Fokus; GPU-Quellen nicht verfügbar (M-24) |
| B-12 | teilweise adressiert | HEIF und Video an generierten Dateien geprüft; RAW nicht; Tore unverändert |
| B-20 | unverändert, Weg benannt | verkleinerter Audit-Belegindex existiert privat (83 Einträge, 570 Kennzahlen) |
| B-24 | teilweise adressiert | Lizenzlage nur für T07-Referenzkandidaten erfasst |
| B-25 | teilweise adressiert | neue Quittungen und das Paketmanifest nennen exakte Versionen |
| übrige 19 | unverändert | App, IaC und Register seit dem Pin unverändert |

Alle 30 Zeilen in `23_phase_a_befundstatus.csv`. Die Stop- und Go-Bedingungen der Phase A gelten weiter.

## G. Widersprüche, Redundanzen, übersehene Möglichkeiten, bessere Alternativen [Δ1]

**Widersprüche.** (1) Regel „kein Architektur-Merge vor dem Audit-Abgleich“ gegen `941eaad` (N-01). (2) Planannahme
08.01.2027 gegen IaC und Telemetrie 06.01.2027, 22:59 UTC (N-05). (3) „authenticated … gates“ gegen übergebene
Wahrheitswerte (N-04). (4) Commit-Titel wie „Validate …“ oder „real precision benchmarks“ gegen die eigenen
Grenzangaben im RESUME (N-03). (5) „use existing compute, no additional unnecessary software“ kam erst nach dem Ausbau
auf zehn Umgebungen (N-07).

**Redundanzen.** 95 Kopien des Push-Codes (N-06); drei Fassungen der Werkzeugkette, drei der Berliner Referenzprüfung,
zwei der Laufzeitprüfung (N-07); zwei überlappende T03/T04-Pakete auf generierten Daten; vier Läufe auf denselben 1.552
Mannheimer Zeilen (Erweiterung, Wegwahl, Wiederherstellung, Live-Lauf), wobei dieselben Daten Hypothese und Prüfung
liefern.

**Übersehene Möglichkeiten.** (a) Ein macOS-Runner im öffentlichen Research-Repo für Apple Vision: F2 und ein
OCR-Vergleich mit Apples Motor (E-3); ob macOS-Runner dort kostenlos sind, nennt GitHub nicht ausdrücklich (Phase A,
EV-W-0011). (b) Synthetische Reisen-Szenarien für F1 unter Linux, in Phase A als „GO sofort“ genannt. (c) Push-CI für
Research-`main` (E-12). (d) Sicherung jetzt statt am 04.01. (E-13). (e) Den vorhandenen Audit-Belegindex teilen (E-6).
(f) Statt Löschung die Verkleinerung auf eine Always-Free-Form prüfen (E-4). (g) Ein Publisher im Runner, der zugleich
den Schlüsselzugriff der Tasks beendet (B-05, N-06).

**Bessere Alternativen.** OCR: Apples `RecognizeTextRequest` gegen Tesseract auf den unabhängigen Referenzen, sobald
Rechte und Datenschutz geklärt sind; das wäre produktnah und unabhängig zugleich. T12: Methoden erst auf unabhängigen
Referenzen vergleichen (etwa TRECVID-Schnittgrenzen nach Rechteprüfung), generierte Clips nur als Regressionstests.
T03/T04: Nah-Duplikate sind im Produkt ein Nicht-Ziel; bis Version 1.1 zurückstellen. Routing: erst Nachweisobjekte mit
Signatur, dann Einbindung (N-04).

## H. Masterplan für die nächste Forschungs- und Entwicklungsoffensive [Δ1]

Alle Schritte 0 EUR, nur mit vorhandenen Mitteln; neue kostenrelevante Ressourcen bleiben gesondert
freigabepflichtig. Daten sind Zielmarken, keine Zusagen.

| Phase | Zeitraum | Arbeit | Abnahme | Befunde, Entscheidungen |
|---|---|---|---|---|
| 0 | sofort bis 16.12. | Stoppregel für Forschungsaussagen bestätigen; Sicherungsziel freigeben; Belegindex teilen; Push-CI für Research-`main`; PR #4 schließen oder kommentieren | Entscheidungen dokumentiert; CI grün auf `main` | B-01, E-13, E-6, E-12, N-01 |
| 1 | bis 20.12. | Inventar der nur auf der VM liegenden Daten; Sicherung mit Hash-Liste; Wiederherstellung auf zweitem Ziel; Entwurf Vertrauensanker mit Publisher im Runner und signierten Freigaben; Entscheidung Datenschutzweg | identische Hashes nach Wiederherstellung; Negativtests für Freigaben | N-05, B-04, B-03, B-05, N-04, N-06, E-1, E-5 |
| 2 | bis 03.01. | F1: synthetische Reisen-Szenarien gegen die Regeln der Reisen-Erkennung; F2: Kalibrierung von Apple Vision auf einem macOS-Runner, sobald zulässige Daten da sind; OCR Apple gegen Tesseract auf qualifizierten Referenzen nach dem Protokoll NS-01 | vorab festgelegte Kennzahlen mit Intervallen; Negativbefunde berichtet | E-14, E-2, E-3, B-10, B-11, N-02 |
| 3 | bis 05.01. | letzte Sicherung; Entscheidung Verkleinern oder Löschen; Bereinigung vor dem 06.01., 22:59 UTC | Kosten-Dashboard ohne offene Ressourcen; Sicherung geprüft | E-4, N-05 |
| App | parallel | statischer Fotoschutz-Wächter; Spezifikation nachziehen; Nur-melden-Liste; native Gerätemessung nach Protokoll | wie Phase A, Abschnitt E | B-14, B-29, B-13, B-21, E-10 |

**Stop und Go [Δ1], ergänzend zur Phase A:**
- **STOP** weitere Werkzeug- oder Generatorbreite ohne Bezug zu F1, F2 oder einem P0/P1-Befund (N-02, N-07).
- **STOP** Einbindung des Routing-Kandidaten, bis Nachweisobjekte geprüft werden (N-04).
- **STOP** Methodenrangfolgen aus generierten Daten (N-03).
- **FRIST 20.12.2026:** Sicherung und Wiederherstellung auf einem zweiten Ziel geprüft (N-05).
- **GO** Entwicklungsarbeit am Tor und am OCR-Protokoll; sie ist technisch sauber abgegrenzt (NS-01, NS-05).

**Offene Eigentümerentscheidungen.** E-1 bis E-11 aus Phase A bleiben offen; E-6 ist jetzt konkret, weil der Index
existiert. Neu [Δ1]:

| ID | Entscheidung | Befunde |
|---|---|---|
| E-12 | Schutz und automatischer Testlauf für Research-`main`; Freigaberegel für Tor-Änderungen während eines Audits | N-01 |
| E-13 | Unabhängiges Sicherungsziel jetzt freigeben; Sicherung und Wiederherstellungstest vor dem 20.12.2026 | N-05, B-04 |
| E-14 | Fokus der restlichen Testzeit auf F1, F2 und die Blocker vor weiterer Breite über T01–T14 | N-02, B-11 |

## I. Grenzen [Δ1]

Keine Einsicht in private Belege; jede „ausgeführt“-Angabe ist Eigenangabe. Keine Ausführung auf Oracle, keine
Messung, keine Medien; lokal liefen nur die Tests der Tore. 8 der 23 Task-Skripte sind in den entscheidenden Teilen
gelesen, 15 per Muster-Scan. Unveränderte Bereiche (App, IaC, Register, Medienzweig) wurden nicht erneut geprüft. Das
RESUME wurde erst nach dem Einfrieren der Phase A gelesen; der Abgleich mit früheren KI-Bewertungen und dem bisherigen
Chatverlauf (Phase B) ist nicht Teil dieses Nachtrags. Daraus folgt keine Release- und keine wissenschaftliche Freigabe.
