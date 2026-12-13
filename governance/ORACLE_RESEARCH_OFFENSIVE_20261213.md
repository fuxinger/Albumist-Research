# Masterplan — Oracle-Forschungsoffensive
Stand: 13.12.2026 · Planungszeitraum bis 08.01.2027

## Ziel und Ausgangslage
Parallel zum eingefrorenen unabhängigen Claude-Audit experimentelle Forschung und belastbare Infrastruktur verbessern. Keine Änderung der iPhone-App, keine Vorwegnahme endgültiger Architekturentscheidungen. Eigentümer meldet ca. 9 EUR Verbrauch von 250 EUR Startguthaben, somit rechnerisch ca. 241 EUR Rest. Dashboard nicht unabhängig verifiziert; Gültigkeit, Abrechnungsverzug, Trial-Berechtigung, regionale Kapazitäten und Ablaufdatum vor kostenrelevanten Entscheidungen prüfen. Bisher angenommener Ablauf 08.01.2027, Sicherung 04.01., Bereinigung 06.01. Keine zusätzlichen persönlichen Kosten.

## Budgetplanung
Unverbindliche Planungsobergrenzen, keine Preisprognosen und keine Ausgabenfreigaben:
- Bestehender Server 35 EUR.
- Optionale GPU-Forschung 100 EUR.
- Zusätzliche CPU-Experimente 40 EUR.
- Datensicherung/Transfer 16 EUR.
- Sicherheitsreserve 50 EUR.
Summe 241 EUR. Nicht benötigte Mittel müssen nicht verbraucht werden. Keine neue kostenrelevante Ressource ohne gesonderte Eigentümerfreigabe und verifizierte Abrechnung, tatsächliche Guthabendeckung, Laufzeitgrenze, Löschplan und Schutz vor persönlicher Belastung. Budgetwarnungen sind keine harte Kostensperre. Falls Kostenschutz nicht sicher belegbar: keine zusätzliche Ressource. Kaggle/Deepnote nur innerhalb tatsächlich bestehender kostenloser Kontingente. Keine Trial-Upgrades, kostenpflichtigen Zusatzkontingente, neuen CI- oder Automationsdienste.

## Zeitplan und Abnahmen
| Zeitraum | Arbeit | Abnahme |
|---|---|---|
| 13.–15.12. | Inventur, isolierte ARM-Toolchain | Tatsächliche vorhandene Versionen, Lizenz-/Herkunfts-/Hashprüfung, automatisierte Funktionskontrollen, keine Doppelinstallation |
| 15.–18.12. | Ressourcensteuerung, Cache, Watchdog, Wiederanlauf | Vergleichsmessungen, begrenzte Jobs, sichere Sperrordnung, keine doppelten Ausführungen, reproduzierbarer Recovery-Test |
| 18.–27.12. | CPU-Experimente; optionale GPU nur mit separater Freigabe | Tatsächliche Terminalbelege, gepinnte Inputs, gemessene Leistung und Kosten, keine Holdout-Abkürzungen |
| 27.12.–03.01. | Hybridverfahren, unabhängige Referenzquellen und Vergleiche | Vorab definierte Metriken, geeignete Gruppen-/Quelltrennung, Stichprobengüte, Unsicherheiten und Negativbefunde |
| 04.–05.01. | Sicherung und Restore | Prüfsummen, Wiederherstellungstest, unabhängiges zulässiges Sicherungsziel; gleiche Festplatte ist keine externe Sicherung |
| 06.–07.01. | Kostenkontrolle und Cloud-Bereinigung | Eigentümerautorisierte Bereinigung nach verifizierter Sicherung; keine kostenrelevanten Ressourcen vergessen, Dashboard kontrollieren |

Termine sind Zielmarken, keine garantierte Hintergrundausführung. Bei knappem Guthaben, nicht geklärten Schutzbedingungen oder nicht bestätigtem Ablaufdatum früher stoppen. Keine Löschung ohne gesonderte Autorisierung und verifizierte Sicherung.

## Technische Reihenfolge
1. Aktuellen read-only Bestand und Ressourcennutzung prüfen. FFmpeg/FFprobe, libvips, OpenCV, ONNX Runtime, libheif, LibRaw, Poppler, DuckDB/Parquet, zstd, gegebenenfalls sysstat/Restic: tatsächlichen Bedarf und ARM-Kompatibilität bewerten; nur fehlende benötigte Werkzeuge isoliert, versionsgepinnt, mit verifizierter Herkunft/Lizenz und begrenztem Speicher installieren. Kein pauschales Systemupgrade. Restic erst mit autorisiertem unabhängigem Sicherungsziel.
2. Bestehende acht logische CPUs adaptiv nach gemessener CPU/RAM/I/O/PSI und tatsächlichen Worker-Leases einsetzen. Initiale konservative Reserve: mindestens 8 GiB verfügbarer RAM und 15 GiB freier Root-Speicher, strengere taskspezifische Grenzen haben Vorrang. Keine maximale Dauerlast als Selbstzweck. Synchronous private task runner owns telemetry.lock; detached workers acquire only after release. Bounded timeout, retry only on material correction, actual terminal receipts.
3. Cache mit Daten-/Modell-/Code-/Parameterpins; private Daten bleiben lokal, öffentliche Git-Repos enthalten nur zulässigen Code und aggregierte Belege. Atomare Checkpoints, idempotenter Wiederanlauf, automatische Fehlerklassifikation, keine Lock-Deadlocks.
4. Vorhandene freie CPU/GPU-Kapazität anhand gemessener Auftragsprofile nutzen; keine neue Instanz ohne oben genannte Freigabe. GPU-Pilot nur mit rechtlich/datenschutzrechtlich zulässigen Inputs und exakten Modell-/Gewichtspins, tatsächlich verfügbarer GPU, belastbarer Preis-/Kontingentprüfung und kleinem Pilot vor größerem Lauf.
5. Alle T01–T14 bedarfsgerecht voranbringen, insbesondere automatisierte Medienqualifizierung, OCR-Routing, Video-/Filmanalyse, Hybridmethoden, unabhängige Referenzen. Keine manuelle Einzelbild-/Film-/Frameprüfung. Keine private oder abgeleitete private Mediendatenübertragung. Keine wissenschaftliche Freigabe aus Entwicklungstests, synthetischen Kontrollen oder Linux-Proxys; aktuelle REVIEWED_SAMPLE_PLAN und METHODIK beachten.
6. Resultate nach Auditfreeze separat versionieren, Belege und Limitationen sichern. Native iPhone-Tests und Architekturentscheidungen bleiben getrennt. Unabhängige Claude-Erstbewertung nicht mit neuen Hypothesen verankern.

## Kontrollpunkte
Vor jedem neuen Arbeitspaket: tatsächlichen Serverstatus, Worker, Ressourcenreserve, Kosten-/Berechtigungsnachweis und Inputpins abgleichen. Nach jedem Lauf: Terminalbeleg, Prüfsummen, Aufwand, Qualitätsmetriken, Fehler und nächste Entscheidung erfassen. Guthaben und Ablauf regelmäßig durch Eigentümer-Dashboard bestätigen. Keine Garantien für Preise, Verfügbarkeit, Qualität, tatsächliche Durchführung oder zusätzliche Kapazität. Plan allein autorisiert weder neue Ressourcen noch Installationen, Kosten oder Löschungen.
