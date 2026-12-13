# Albumist: Gesamtbericht und Masterplan nach der Delta-Prüfung 1

Stand 13.12.2026, nach der unabhängigen Gegenprüfung. Nur lesend erstellt: keine Commits, Pull Requests, CI-Läufe,
Ressourcen oder Kosten. Die Phase A bleibt unverändert in `/mnt/project-files/audit-phase-a/` (Prüfsumme der Datei
`SHA256SUMS`: `2f09436dbb5340ec2eea24ce4681964c153245e8ab53fe124db76d89b5f46660`). Alles, was nach Phase A erkannt wurde,
trägt die Marke **[Δ1]** und eigene IDs (N-, NS-, M-, E-12 bis E-14). Die IDs der Phase A (B-01 bis B-30, S-01 bis S-08,
E-1 bis E-11) gelten unverändert weiter. Der Entwurf vor der Gegenprüfung liegt unverändert in
`98_gesamtbericht_vor_gegenpruefung.md`.

| Rahmen | Inhalt |
|---|---|
| Auftrag [Δ1] | Delta-Prüfung aller Änderungen seit dem Prüfstand der Phase A; ursprüngliche Prüfung erhalten, Nachträge getrennt; keine erneute Prüfung unveränderter Bereiche (Auftrag des Eigentümers, 13.12.2026) |
| Stände | iOS `cca53fa7dd99` (unverändert) · Research `main` `c8d1e702b8e7` (Phase-A-Pin `0ad28eab2f57`, 46 Commits, 37 Dateien, +5.238/−4 Zeilen) · Medienzweig `434072b67a1e` (unverändert; Inhalt seit `941eaad` in `main`) |
| Danach, nicht Teil dieses Delta | Research `main` lief bis `4bd7b20` weiter: `3ce3b81`, `6ef0618`, `04ad56a` ändern nur `governance/APP_INTEGRATION_MASTERPLAN.md`; `4a7832c`, `4bd7b20` legen den Prüfauftrag für diesen Plan ab. Der Plan ist gesondert geprüft (`/mnt/project-files/audit-app-integrationsplan/`). |
| Quellen des Delta | Git-Historie beider Repos, GitHub-API, `governance/RESUME_CURRENT.md` (16 neue Einträge, jetzt gelesen, weil Phase A eingefroren ist), alle 37 geänderten Dateien |
| Nicht zugänglich | private Forschungsnachweise (Log-Repository, Belegregister, Abschlussquittungen): 75 von 138 im Nachtrag genannten Hashes liegen nicht in den öffentlichen Repos. Das private Log-Repository wurde nach der Handoff-Regel „kein pauschaler Zugriff auf private Logs“ bewusst nicht angefordert. |
| Prüfer | Claude Opus 5.5 (`claude-opus-5-5`), Denkstufe max; unabhängige Gegenprüfung Claude Fable 5.2, Denkstufe max (Wortlaut `26b`, Abgleich `26`) |
| Dateien | `20` Inventar · `21` Befunde N-01 bis N-09 (CSV; JSON mit NS-01 bis NS-05 und E-12 bis E-14) · `22` Status von 25 Maßnahmen in fünf Stufen · `23` Status der Befunde B-01 bis B-30 · `24` dieser Bericht · `25` Kommandos · `26` Gegenprüfung · `29` Fortsetzungspunkt · `98_*` Stand vor der Gegenprüfung |

Zeilenangaben zu `governance/RESUME_CURRENT.md` nennen die Überschrift eines Eintrags; der Text steht in der Folgezeile.

---

## A. Kurzfazit [Δ1]

**Gesamtbild.** Seit dem Prüfstand der Phase A sind App und Medienzweig unverändert. In der Forschung lief während des
Audits, zwischen 17:52 und 19:10 UTC, eine „Oracle-Offensive“: 23 neue Task-Skripte, zehn isolierte
Werkzeugumgebungen, OCR-Entwicklungsergebnisse, Vergleiche auf generierten Daten, Kandidaten für unabhängige Referenzen
und die Übernahme des automatischen Entwicklungs-Vorabtors in `main`. Die Einträge benennen ihre Grenzen, und alle 30
öffentlich prüfbaren Quellpins stimmen. Wissenschaftlich validiert ist weiterhin nichts. Die Blocker der Phase A sind
nicht gelöst: Datenschutzweg für natürliche Fotos (B-02), Vertrauensanker der Tore (B-03), Sicherung außerhalb der VM
(B-04; jetzt mit Plan und Paketmanifest) und die Produktfragen der Reise-App (B-10, F1, F2). Am dringendsten ist neu:
Der Task-Kanal der VM hat nur noch 28 bis 31 Starts (N-09), und Sicherung und Wiederherstellung liegen ohne Ziel und Weg
auf den letzten Tagen vor seiner Selbstabschaltung (N-05).

| Bereich | Phase A | Nachtrag [Δ1] | Stufe jetzt |
|---|---|---|---|
| Aussagekraft der Forschung | kritisch (B-01) | 0 validiert; neue Ergebnisse nur Entwicklung oder generiert | **kritisch**, unverändert |
| Datenschutzweg und Tore | hoch (B-02, B-03) | Entwicklungs-Vorabtor in `main`, lokal reproduziert, korrekt abgegrenzt; kein Datenschutzweg, kein Anker | **hoch**, unverändert; N-01 |
| Infrastruktur und Frist | hoch (B-04, B-05) | Startbudget fast verbraucht; Sicherung spät und ohne Weg; Push-Code 95-fach kopiert | **hoch**; N-09, N-05, N-06 |
| Ausrichtung der Forschung | hoch (B-10, B-11) | 23 Tasks: T07 mit Tesseract, T03/T04 und T12 generiert, Infrastruktur; kein Task zu F1, F2, B-02, E-3 | **hoch** (Phase A); N-02 als Entscheidungsvorlage, N-07 |
| Aussagekraft neuer Zahlen | – | T12-Vergleich zirkulär; Routing-Kandidat mit missverständlicher Kurzform | **mittel**; N-03, N-04 |
| App | Fotoschutz niedrig; Geräte hoch | unverändert, nicht erneut geprüft | wie Phase A |

**Stand der 25 Maßnahmen nach fünf Stufen** (Einzelheiten in `22_massnahmenstatus.csv`):

| Höchste erreichte Stufe | Zahl | Maßnahmen |
|---|---|---|
| geplant (oder Steuerungsdokument) | 3 | M-06, M-08, M-23 |
| implementiert, nicht erfolgreich ausgeführt | 3 | M-07 (zwei Läufe gescheitert, dritter offen), M-19, M-20 |
| ausgeführt laut Eigenangabe (privater Beleg, nicht eingesehen) | 16 | M-02 bis M-05, M-09 bis M-18, M-21, M-22; davon M-10 und M-12 nur teilweise |
| Feststellung laut Eigenangabe | 2 | M-24, M-25 |
| technisch verifiziert, unabhängig | 1 | M-01 (Tests lokal reproduziert, Blobgleichheit) |
| wissenschaftlich validiert | 0 | – |

**Die fünf wichtigsten Schritte jetzt** (Abschnitt H): (1) Startbudget des Runners festlegen und Starts für Inventar,
Sicherung und Wiederherstellung reservieren (N-09). (2) Umfang, Ziel und Weg der Sicherung entscheiden, dann sichern und
auf einem zweiten Ziel wiederherstellen, so früh wie möglich (E-13 mit E-8, N-05, B-04). (3) Den Fokus der restlichen
Arbeit entscheiden: F1, F2 und Blocker vor weiterer Breite (E-14, E-2, N-02). (4) Datenschutzweg entscheiden (E-1,
B-02). (5) Den vorhandenen verkleinerten Audit-Belegindex teilen und gescheiterte Läufe ins Register aufnehmen (E-6,
B-20, N-08). Daraus folgt keine Freigabe.

---

## B. Was sich seit Phase A geändert hat [Δ1]

- **iOS:** `main` identisch mit `cca53fa`. Offene PRs #121 (Entwurf, zuletzt 05:55 UTC) und #124 (Dependabot, 14:03 UTC)
  wurden vor dem Prüfstand zuletzt geändert und gehören nicht zum Delta.
- **Medienzweig:** unverändert `434072b`; PR #4 ist offen, obwohl sein Code seit `941eaad` in `main` liegt (N-01).
- **Research-`main`:** 46 Commits. Vier betreffen die Audit-Übergabe (17:12 bis 17:34 UTC), 42 kamen nach dem Einfrieren
  (17:52 bis 19:10 UTC), davon 38 ab dem Offensivplan (18:09 UTC); 16 Commits ändern nur `RESUME_CURRENT.md`. Geändert
  sind 37 Dateien: 23 Task-Skripte (11 Infrastruktur, 7 T07, 2 T03/T04, 1 T12, 1 T02, 1 Tor-Regression), 7 Dateien der
  Tore (blob-gleich mit dem Medienzweig, ohne dessen zwei Testquittungen), der Offensivplan, zwei Dokumente zu Referenzen
  und OCR-Protokoll, drei Audit-Dokumente und das RESUME.
- **Unverändert seit dem Pin** (darum nicht erneut geprüft): Runner, IaC, Telemetrie, Budgetwächter,
  `coverage_launch_gate.py`, `expanded_test_coverage.json`, `validate_expanded_coverage.py`, `sample_plan.py`; weitere
  Zweige der Research haben seit dem Pin keine neuen Commits. Neu bewertet wurde der unveränderte Runner nur dort, wo sich
  sein Verbrauch änderte (N-09).

## C. Methode der Delta-Prüfung [Δ1]

Fünf Stufen je Maßnahme: **geplant** (in Plan oder Protokoll, kein Code) · **implementiert** (Code im öffentlichen Repo,
Quellpin geprüft) · **ausgeführt** (Abschlussbeleg laut Eigenangabe, privat) · **technisch verifiziert** (vom Auditor
unabhängig nachvollzogen) · **wissenschaftlich validiert** (unabhängige Referenz oder Holdout nach
`REVIEWED_SAMPLE_PLAN`, mit Abnahme). Geprüft wurden: alle Quellpins im RESUME gegen Git (30 von 30 Tripel aus Commit,
Pfad und Blob stimmen; `pins_pruefen.py`), alle berichteten Kennzahlen auf Stimmigkeit, die Tore durch lokale Tests, acht
Task-Skripte in den entscheidenden Teilen, die übrigen 15 per Muster-Scan. Danach eine unabhängige Gegenprüfung (Fable
5.2, max); jeder ihrer Punkte wurde an der Quelle nachgeprüft und als eigene Korrekturdatei eingearbeitet
(`delta_korrekturen_gp.py`, Protokoll in `26`). Die Kommandos stehen in `25_kommandos.md`.

## D. Neue Befunde [Δ1]

| ID | Stufe, Priorität | Klasse | Befund |
|---|---|---|---|
| N-09 | hoch, P1 | Lücke (belegt) | Der Task-Kanal der VM ist auf 128 Starts über ihre Lebenszeit begrenzt (`private_task_runner.py:64-69`); 97 sind verbraucht, 20 davon im Delta in rund 80 Minuten. Für Inventar, Sicherung und Wiederherstellung ist nichts reserviert. Aus der Gegenprüfung. |
| N-05 | mittel, P1 terminiert (Nachtrag zu B-04) | Risiko (belegt) | Sicherung und Wiederherstellung liegen auf dem 04.–05.01., kurz vor der Selbstabschaltung des Task-Kanals am 06.01.2027 um 22:59 UTC (23:59 MEZ); Ziel und Weg sind nicht benannt. Die IaC trägt nur ein Datums-Etikett und schaltet nichts ab. Ausgeführt ist nur die Sicherung eines Index mit 7 Einträgen auf derselben Platte. |
| N-01 | mittel, P2 | Widerspruch (Auslegung offengelegt) | Das Entwicklungs-Vorabtor kam während des Audits per Direkt-Push ohne PR in `main` (`941eaad`), nach naheliegender Auslegung entgegen der eigenen Regel „no architectural merge before audit reconciliation“. Technisch sauber: blob-gleich mit dem geprüften Zweig, 18 + 20 + 16 lokal grün, der neue Status öffnet keinen konfirmatorischen Pfad. „Ohne CI“ entspricht der Vorgabe des Eigentümers. |
| N-02 | mittel, P2 | Bewertung des Auditors (Entscheidungsvorlage) | Die Offensive arbeitet überwiegend an Suites mit geringem Produktbezug (Tesseract auf historischen Fraktur-Zeitungen, generierte Duplikate und Schnitte, Werkzeuge). Die App liest Text mit Apples Motor nur auf Bildschirmfotos und Dokumenten, erkennt keine Nah-Duplikate und analysiert Videos nur über ihr Vorschaubild. Der Plan des Eigentümers verlangt diese Breite; auf der Linux-VM waren F2 und E-3 gar nicht bearbeitbar. |
| N-03 | mittel, P2 | Risiko (belegt) | Bei T12 sind die generierten Vergleiche zirkulär: Der Detektor enthält Regeln genau für zwei erzeugte Fallarten (F1 = 1,0; von der Gegenprüfung nachgebaut). T03/T04 ist schwächer betroffen. Vorgängerfassungen und Herkunft der Schwellen sind nicht öffentlich. |
| N-04 | mittel, P2 | Risiko (belegt) | Der Routing-Kandidat prüft nur vom Aufrufer gesetzte Wahrheitswerte; der Code sagt das selbst und gibt nie eine Freigabe aus. Die RESUME-Kurzform „authenticated … gates“ ist missverständlich; vier Nachweisfelder haben keinen Negativtest. |
| N-06 | mittel, P2 | Risiko (belegt) | Der Push-Code mit Runner-Schlüssel steckt in 95 Task-Skripten; ein Sperrfehler (Exit 124) wurde nur per Konvention behoben; drei Quittungen tragen die Commit-Nachricht einer fremden Task. |
| N-07 | niedrig, P3 | Risiko (belegt) | Werkzeugausbau ohne Abnehmer für sieben von zehn Umgebungen (685 MB Archive) auf einer Maschine mit Ablaufdatum. |
| N-08 | niedrig, P3 | Risiko (belegt) | „verified“ im privaten Register heißt Eigenrücklesung gelungener Läufe; gescheiterte Läufe fehlen, „92 von 99“ ist keine Erfolgsrate. 75 von 138 genannten Hashes sind nicht öffentlich. |

Zählung [Δ1]: 1 hoch, 6 mittel, 2 niedrig; 1 Widerspruch, 1 Bewertung, 7 Risiken oder Lücken; nichts kritisch. Alle
Felder und das Ergebnis der Gegenprüfung je Befund stehen in `21_delta_befundregister.csv`.

## E. Positive Nachträge [Δ1]

- **NS-01 Entwurf eines OCR-Prüfprotokolls vor dem Datenzugriff** (`T07_INDEPENDENT_OCR_PROTOCOL_20261213.md`): feste
  Arme und Normalisierung, gepaarte Gruppen-Bootstrap-Intervalle, Fehler im Nenner, Versiegelung vor der Inferenz.
  Startwert, Wiederholungen, Auswertungscode und Stichprobenumfang sind noch offen (`:23`). Stufe geplant.
- **NS-02 Sorgfältig geprüfte Downloads der Werkzeuge** (`oracle_offensive_toolchain_v3.py:60-139`): SHA256 und Größe je
  Archiv, nur conda-forge, nur CPU-Builds, Offline-Installation. Restschwächen: installierte Hashes dürfen fehlen
  (`:139`), Lizenzfilter nur als Negativliste (`:105`), Versionen und Hashes kommen zur Laufzeit vom selben Kanal
  (`:16`, `:65`).
- **NS-03 Enger Netzzugriff für Referenzen:** feste URLs, keine fremden Umleitungen, Größe und MD5 gepinnt, nur Metadaten
  und XML.
- **NS-04 Ehrliche Einträge:** 30 von 30 öffentlichen Quellpins stimmen; jede gelesene Ergebnisangabe nennt ihre Grenzen;
  die Kennzahlen sind stimmig (CER 7.451 und 5.600 von 51.948 Zeichen; F1 0,9505; 48 Schnitte) bis auf eine
  folgenlose Rundung (`:157`: 24,8436 % statt 24,8423 %).
- **NS-05 Entwicklungsstatus technisch abgegrenzt:** `PASS_AUTOMATED_DEVELOPMENT_PREFLIGHT_ONLY` wird von
  `sample_plan.py:56`, `autonomous_runner.py:84` und `specialist_run.py:53` nicht akzeptiert; Video und PDF lehnt der
  automatische Pfad ab (`automated_input_preflight.py:36`).

## F. Wirkung auf die Befunde der Phase A [Δ1]

| Befund | Status nach Δ1 | Grund |
|---|---|---|
| B-01 | unverändert, kritisch | 0 validiert; neue Ergebnisse Entwicklung oder generiert |
| B-02 | unverändert | kein positiver Datenschutzweg; T02-Bindung nur Metadaten |
| B-03 | unverändert, Muster wiederholt | Vertrag und Hash kommen beim neuen Pfad vom Aufrufer (`input_gate.py:106-116`); N-04 |
| B-04 | teilweise adressiert; durch N-09 zusätzlich gefährdet | erstmals Plan mit Abnahme und Paketmanifest; Sicherung offen, Termin knapp (N-05); Startbudget (N-09) |
| B-05 | unverändert, Exposition gestiegen | 23 neue Tasks in rund 80 Minuten mit Schlüsselzugriff; N-06 |
| B-10 | unverändert | keine macOS-Laufzeit; stattdessen ONNX und PyTorch unter Linux |
| B-11 | leicht gestützt (ein Datenpunkt), weiter Hypothese | Deepnote ohne GPU (M-24); Kaggle ungeprüft |
| B-12 | unverändert; Voraussetzung geschaffen | Tore lehnen Video und PDF weiter ab; Werkzeuge an erzeugten Dateien geprüft |
| B-20 | unverändert, Weg benannt | verkleinerter Audit-Belegindex existiert privat (83 Einträge, 570 Kennzahlen) |
| B-24 | unverändert | betrifft Rechte der Modellkandidaten; Lizenzlage der T07-Referenzen steht bei M-05 |
| B-25 | teilweise adressiert | neue Quittungen und das Paketmanifest nennen exakte Versionen |
| übrige 19 | unverändert | App, IaC und Register seit dem Pin unverändert |

Alle 30 Zeilen in `23_phase_a_befundstatus.csv`. Die Stop- und Go-Bedingungen der Phase A gelten weiter.

## G. Widersprüche, Redundanzen, übersehene Möglichkeiten, bessere Alternativen [Δ1]

**Widersprüche und Unstimmigkeiten.** (1) Regel „kein Architektur-Merge vor dem Audit-Abgleich“ gegen `941eaad`, nach
naheliegender Auslegung (N-01). (2) Im Offensivplan selbst: `:5` nennt Sicherung am 04.01. und Bereinigung am 06.01.,
die Tabelle `:23-24` 04.–05.01. und 06.–07.01.; der zweite Bereinigungstag liegt nach der Selbstabschaltung des
Task-Kanals (N-05). (3) Die RESUME-Kurzform „authenticated … gates“ gegen übergebene Wahrheitswerte (N-04). (4) Der
Commit-Titel „real precision benchmarks“ (`be1e8df`) gegen generierte Daten (N-03). (5) „use existing compute, no
additional unnecessary software“ kam erst nach dem Ausbau auf zehn Umgebungen (N-07). (6) „verified“ im Register gegen
mindestens sieben gescheiterte oder teilweise Läufe, die dort fehlen (N-08).

**Redundanzen.** 95 Kopien des Push-Codes (N-06); drei Fassungen der Werkzeugkette, drei der Berliner Referenzprüfung,
zwei der Laufzeitprüfung (N-07); zwei überlappende T03/T04-Pakete auf generierten Daten; vier Läufe auf denselben 1.552
Mannheimer Zeilen (Erweiterung, Wegwahl, Wiederherstellung, Live-Lauf), wobei dieselben Daten Hypothese und Prüfung
liefern. Jede Wiederholung kostet einen der verbleibenden Starts (N-09).

**Übersehene Möglichkeiten.** (a) Starts bündeln: eine Task für Inventar, Sicherung und Prüfung (N-09). (b) Sicherung im
Dezember statt am 04.01., Ziel ohne Kosten über den vorhandenen Tailscale-Dienst oder den in `services.tf` vorbereiteten
Bucket mit Abruf durch den Eigentümer (E-13 mit E-8; Oracle-Bedingungen an der Primärquelle prüfen). (c) F1 als Regeltest
mit erzeugten Reisen-Szenarien im Linux-Kerntest der App, in Phase A als „GO sofort“ genannt; Stufe technisch
verifiziert, keine Trefferquote. (d) Den vorhandenen Audit-Belegindex teilen (E-6). (e) Statt Löschung die Verkleinerung
auf eine Always-Free-Form prüfen (E-4; ungeprüfte Annahme). (f) Ein Publisher im Runner, der zugleich den
Schlüsselzugriff der Tasks beendet (B-05, N-06), aber erst, wenn E-4 den Weiterbetrieb nach dem 06.01. entscheidet.

**Bessere Alternativen.** OCR: Apples Motor auf rechtlich und datenschutzrechtlich geklärten Bildschirmfotos und
Dokumenten, dem Einsatzbereich der App; historische Fraktur nur, wenn E-2 T07 in dieser Form behält. Ein Lauf auf macOS
ist Stellvertreter für das iPhone (B-10) und teilt die fünf Macs des Kontos mit der Bau-Strecke der App: nur kurz,
einzeln, außerhalb voller Läufe, zuerst als Kurzbeweis; ob macOS-Runner im öffentlichen Research-Repo kostenlos sind,
nennt GitHub nicht ausdrücklich (Phase A, EV-W-0011). T12: Methoden erst auf unabhängigen Referenzen vergleichen (die
TRECVID-Schnittgrenzen hat der Eigentümer bereits als Kandidaten erfasst), generierte Clips nur als Regressionstests.
T03 bis Version 1.1 zurückstellen (Nah-Duplikate sind kein Produktziel); T04 nur zusammen mit F2, weil die App Apples
Ästhetikwert nutzt. Routing: erst Nachweisobjekte mit Signatur und Negativtests, dann Einbindung (N-04).

## H. Masterplan für die nächste Forschungs- und Entwicklungsoffensive [Δ1]

Reihenfolge statt Zieltermine: Termine setzt der Eigentümer. Die einzige feste Marke ist die Selbstabschaltung des
Task-Kanals am 06.01.2027 um 23:59 MEZ (22:59 UTC). Alle Schritte kosten 0 EUR unter den genannten Annahmen; neue
kostenrelevante Ressourcen bleiben gesondert freigabepflichtig.

| Phase | Reihenfolge und Schätzung | Arbeit | Abnahme | Befunde, Entscheidungen |
|---|---|---|---|---|
| 0 | sofort; frühestens in Tagen erledigt | Stoppregel für Forschungsaussagen bestätigen; Startbudget festlegen und Starts reservieren; Entscheidungen zu Sicherung (E-13 mit E-8), Fokus (E-14) und Belegindex (E-6); PR #4 schließen oder kommentieren; gescheiterte Läufe ins Register | Entscheidungen dokumentiert; jede Quittung nennt den Journalstand | B-01, N-09, E-13, E-14, E-6, N-01, N-08 |
| 1 | so früh wie möglich; Empfehlung des Auditors: bis 20.12. | Inventar mit Einstufung je Datenart; Sicherung zulässiger Daten mit Hash-Liste, Manifeste für personenbezogene Kandidaten; Wiederherstellung auf einem zweiten Ziel; Entscheidung Datenschutzweg; Entscheidung Weiterbetrieb oder Löschung | identische Hashes nach Wiederherstellung; Entscheidungen E-1 und E-4 dokumentiert | N-05, N-09, B-04, E-1, E-4 |
| 2 | danach, abhängig von E-1, E-2, E-3 | F1: Regeltest an erzeugten Reisen-Szenarien im Linux-Kerntest der App (technisch verifiziert, keine Trefferquote); F2 und OCR: Kennzahlen mit Intervallen nur auf zugelassenen echten Daten, macOS als Stellvertreter gekennzeichnet; Vertrauensanker und Publisher im Runner nur bei Weiterbetrieb | „wissenschaftlich validiert“ erst nach Messung auf dem iPhone oder unabhängigem Holdout; Negativbefunde berichtet | E-14, E-2, E-3, B-10, B-03, B-05, N-02, N-04, N-06 |
| 3 | vor dem 06.01.2027, 23:59 MEZ | letzte Sicherung; Verkleinern oder Löschen; Bereinigung über die Konsole; Kosten-Dashboard prüfen | keine offenen Ressourcen; Sicherung geprüft | E-4, N-05 |
| App | parallel | statischer Fotoschutz-Wächter; Spezifikation nachziehen; Nur-melden-Liste; native Gerätemessung nach Protokoll | wie Phase A, Abschnitt E | B-14, B-29, B-13, B-21, E-10 |

Annahmen zu „0 EUR“: Push-CI auf Linux-Standard-Runnern ist für öffentliche Repos kostenlos, verlangt aber, dass der
Eigentümer die Vorgabe „keine neuen CI- oder Automationsdienste“ (Offensivplan `:14`) ändert; Tailscale besteht bereits;
Objektspeicher und Always-Free-Formen bei Oracle sind an der Primärquelle zu prüfen.

**Stop und Go [Δ1], ergänzend zur Phase A:**
- **STOP** weitere Breite, solange keine Starts für Inventar, Sicherung und Wiederherstellung reserviert sind (N-09),
  und Werkzeug- oder Generatorbreite ohne Bezug zu F1, F2 oder einem P0/P1-Befund (N-02, N-07).
- **STOP** Einbindung des Routing-Kandidaten, bis Nachweisobjekte geprüft werden (N-04).
- **STOP** Methodenrangfolgen aus generierten Daten (N-03).
- **Empfehlung:** Sicherung und Wiederherstellung auf einem zweiten Ziel bis 20.12.2026 geprüft; das ist keine Frist aus
  einer Quelle, belegt ist nur der 06.01.2027, 23:59 MEZ (N-05).
- **GO** Entwicklungsarbeit am Tor; sie ist technisch sauber abgegrenzt (NS-05). Das OCR-Protokoll nur, wenn E-2 T07 in
  dieser Form behält (NS-01, N-02).

**Offene Eigentümerentscheidungen.** E-1 bis E-11 aus Phase A bleiben offen; E-6 ist jetzt konkret, weil der Index
existiert. Neu [Δ1]:

| ID | Entscheidung | Befunde |
|---|---|---|
| E-12 | Freigaberegel für Tor-Änderungen während eines Audits; ob Research-`main` Schutz und einen automatischen Testlauf bekommt, was die Vorgabe „keine neuen CI- oder Automationsdienste“ ändern würde | N-01 |
| E-13 | Umfang der Sicherung (nur zulässige Daten; Manifeste für personenbezogene Kandidaten), Ziel und Weg ohne Kosten (mit E-8, Tailscale), reserviertes Startbudget; Sicherung und Wiederherstellungstest so früh wie möglich | N-05, N-09, B-04 |
| E-14 | Entscheidungsvorlage: Fokus der restlichen Testzeit auf F1, F2 und die Blocker vor weiterer Breite über T01–T14; jeder neue Auftrag nennt Produktfrage und Umgebung | N-02, E-2 |

## I. Grenzen [Δ1]

Keine Einsicht in private Belege; jede „ausgeführt“-Angabe ist Eigenangabe. Die einzige unabhängige Nachrechnung eines
Oracle-Ergebnisses ist der Nachbau dreier T12-Arme durch die Gegenprüfung. Keine Ausführung auf Oracle, keine Messung,
keine Medien; lokal liefen nur die Tests der Tore. 8 der 23 Task-Skripte sind in den entscheidenden Teilen gelesen, 15
per Muster-Scan, sechs davon von der Gegenprüfung in Teilen gelesen. Angaben zu Oracle (Testende, Karenz, Always Free,
Objektspeicher) und zu GitHub-Preisen für Macs sind nicht an der Primärquelle geprüft. Unveränderte Bereiche (App, IaC,
Register, Medienzweig) wurden nicht erneut geprüft. Das RESUME wurde erst nach dem Einfrieren der Phase A gelesen; der
Abgleich mit früheren KI-Bewertungen und dem bisherigen Chatverlauf (Phase B) ist nicht Teil dieses Nachtrags. Daraus
folgt keine Release- und keine wissenschaftliche Freigabe.
