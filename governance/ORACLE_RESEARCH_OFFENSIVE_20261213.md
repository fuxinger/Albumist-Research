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

## Aktualisierung 15.12.2026 — R-FORSCHUNG/r1, gebündelter Freigabevorschlag

**Historischer Vorschlagsstand vor dem ID-Ja unten:** Fuchs hat auf den Vorschlag zur parallelen Wiederaufnahme und Vorbereitung gebündelter Forschungsfreigaben mit „Ok passt. Mach das“ geantwortet. Lokale Klasse-A-Arbeit wieder aufgenommen, kein ID-Ja zu externen Jobs daraus abgeleitet. Ersetzt weder A133 (konkrete App-Testkampagnen) noch A136 (Runner und Betriebsabnahmen), noch P3 oder App-Bau-Stopp. Keine neue Aufgabenliste; T01–T14 und BX-Portfolio bleiben maßgeblich; die alten allgemeinen Provider-HOLDs werden erst nach ausdrücklichem ID-Ja in diesem Umfang aufgehoben. Ursprüngliche Zeit-/Budgetplanung oben ist historisch, keine Ausgabenfreigabe.

### Gemeinsames, befristetes Paket (Vorschlag für Fuchs)

Ziel: vorhandene kostenlose Rechenwege für methodische Forschungsversuche nutzen, parallel zur App-Qualitätssicherung, ohne einzelne neue Fuchs-Freigaben pro Versuch innerhalb des exakt vereinbarten Umfangs. Ende spätestens 21.12.2026 16:23 MEZ (bestehender A128-R-/Work-Rahmen), früher bei Stopp, unklarer Ausführung, Kosten-/Datenrisiko oder Anbieterfrist; keine automatische Verlängerung. A136/App-Tests laufen nach ihren eigenen Fristen.

| Weg | Zugelassener Versuchstyp nach ID-Ja | Startvoraussetzung / Grenze |
|---|---|---|
| Eigener ChatGPT-Arbeitskontext | T01–T14: Quellen, Sollwerte, Simulation, Auswertung, reproduzierbare technische Tests | Klasse A bereits erlaubt, keine externen Starts |
| Oracle vorhandene VM | synthetische algorithmische Forschungsfälle, Skalierung, Statistik, keine Fotos oder echten persönlichen Daten | A136-Pilot einschließlich Abbruch/Rückfluss abgenommen; K2/K6/K5 haben Vorrang; gemeinsamer Compute-Claim, zunächst gemessene Breite und bestehende Reserven (8 GiB RAM / 15 GiB Disk / Steuerkapazität), kein Resize |
| Deepnote Basic | CPU-Statistik, synthetische bzw. nachweislich zulässige öffentliche Referenz-/Benchmarkdaten, klassische Vergleichsverfahren | tatsächliche Basic-/kostenlose Laufzeit und zulässiger Datenweg geprüft; ein Notebook-Lauf gleichzeitig, keine bezahlte Ressource, zunächst maximal 30 Minuten je Lauf |
| Kaggle | konkrete moderne Modell-/Hybrid-/Ablationsfrage, GPU oder TPU nur wenn erforderlich | aktuell verfügbare Gratisquote, bestehender autorisierter Zugang, private/offline Durchführung soweit verfügbar, Modell- und Testdatenrechte je Quelle; zunächst maximal 30 Minuten Pilot, danach max. 2 Stunden je Lauf innerhalb Gratisquote, höchstens ein Lauf gleichzeitig |
| GitHub Linux | reproduzierbare öffentliche synthetische Forschungsregression oder zulässiger Modell-Smoke auf bestehender Research-Teststrecke | Standard-Linux kostenlos verifiziert, maximal zwei Forschungsjobs gleichzeitig unter gemeinsamem CI-Budget, keine Macs, kein neuer Workflow/Trigger, kein hosted fallback in privaten Repos |
| Work | ausschließlich vorbereitete Klasse-A-Aufträge innerhalb bestehender Weckregeln | exakte Inputs, Befehle, Abnahme; kein eigener Provider-Dispatch aus diesem Paket; A136-B2-Einzelfreigabe unverändert |
| Claude | App-Referenz, gezielte unabhängige Prüfung und spätere genehmigte Integration | App-Bau-Stopp und bestehende native Tore gelten; kein neuer App- oder Produktauftrag |

Keine neue VM, Anbieter-, Konto-, Rechte-, Token-, Workflow-, Automations- oder Repo-Einstellungsänderung. Keine kostenpflichtigen Ressourcen, kein Upgrade oder Zusatzkontingent, keine Überschreitung tatsächlich verfügbarer kostenloser Kontingente. Kein privates Medium, Nutzer-/Standortprofil, private Ableitung oder iPhone-Auswertung außerhalb des iPhone. Auf Oracle weiterhin nur synthetische Forschungsdaten. Andere bestehende Anbieter nur bei bereits zulässigem Datenweg und dokumentierter Quelle/Lizenz/Datenschutz; kein Upload oder Modelllauf bei unklarer E30-44-/Rechtslage, keine menschliche Medienbeurteilung. Kein Umgehen von wissenschaftlicher Datenqualifikation für Generalisierung, keine Veröffentlichung neuer Mediendateien ohne Rechteprüfung. Kein Produktbau aus Forschungsbefund. Provider-Quoten und aktueller Zugang hier nicht unabhängig neu geprüft, konkrete Quellen-/Modellpins erst je Versuch.

### Arbeitsreihenfolge aus dem bestehenden Portfolio

1. **Lokale Forschung jetzt:** BX316–320 / T03, T09–T11: statistische Stichprobeneinheit, Mehrfachmitgliedschaft und unabhängige Ereignisgruppen. Erster tatsächlich durchgeführter Versuch [cluster-uncertainty-01](../research/BX316-320/cluster-uncertainty-01/REPORT.md), 12.000 synthetische Replikate, 24.001 Assertions pro Lauf, vollständig deterministisch wiederholt; kein neuer BX-Abschluss.
2. **CPU-Vergleiche:** bestehende offene klassisch/neuronal/hybrid-Vergleiche und 34-Stufen-Replay gezielt prüfen, gleiche Testeingaben und getrennte Gruppen/Splits. Kein erneutes Holdout-Tuning. Oracle ausschließlich nach A136-Abnahme und App-Kampagnen-Priorität; Deepnote nach Paket-Ja und Preflight.
3. **Modellvergleiche:** MobileCLIP/SigLIP2/DINO-Familien und geeignete lokale Mehrfachobjektsignale gegen vorhandene MobileNet-/klassische Referenzen prüfen. Erst Primärquelle, Modellversion, Lizenz, Input- und Rechenvertrag, danach echter kleiner Pilot; kein Modelldownload oder Job aufgrund bloßer Namensliste. Kaggle nach ID-Ja/Quota.
4. **Restliches T01–T14:** gemäß bestehendem METHODIK/ROADMAP/BUNDLES, offene Originalgates und natürliche/native Referenzen erhalten. Native Apple-Messungen bleiben eigene Aufgaben. Keine künstliche Erledigt-Meldung aus Checkpoints.

Jeder externe Versuch vorab: ID im bestehenden Portfolio, Frage/Hypothese, gepinnte Inputs, Provider/aktuelle Quota, Kostenschutz, Deadline, Ressourcen, Stopp, Abnahme, eindeutige Run-ID und zuständiger Dispatcher (ChatGPT); keine parallelen Wiederholungen. Abnahme erst echte Terminal-/Rücklesebelege und reproduzierbare Ergebnisse. Negative Ergebnisse erhalten. Bei unklarer Lage kein Start. A135 darf im vorhandenen Auftrag passende vorbereitete eigene Schritte abarbeiten, nur nach ID-Ja und allen Gates; keine neue Automation, keine Erweiterung von A130. Bestehende Gates und gemeinsame A136-Pipeline bleiben unverändert.

**Vorgeschlagener eindeutiger Fuchs-Wortlaut:** „Ja zu R-FORSCHUNG/r1: lokale und die beschriebenen kostenlosen externen Forschungsversuche über Oracle, Deepnote, Kaggle und GitHub Linux nach den Bedingungen im Dokument, bis 21.12.2026, 16:23 Uhr. Keine zusätzlichen Kosten.“ Kein externes Pilot-Ja vor diesem Wortlaut. Claude erhält reife Befunde über bestehende Wege; keine neue allgemeine Review-Runde.

## Direkte Freigabe am 15.12.2026 – ChatGPT-Kanal

Fuchs wörtlich: „Ja zu R-FORSCHUNG/r1 und A137-VERBUND/r1: die kostenlosen Forschungsversuche über Oracle, Deepnote, Kaggle und GitHub-Linux und die App-Testkampagnen auf GitHub-Linux mit Oracle als Referenz und Deepnote-Auswertung, jeweils nach den Bedingungen und mit dem Ende in den Dokumenten; keine Kosten, keine privaten Fotos oder Daten.“

**Status: FREIGEGEBEN im ChatGPT-Kanal**, Basis Research-main @adeb9b64a4de50d85de9e761623a74d9f4bd2bb3, [A137/r1](../anfragen/offen/A137-VERBUND-r1.md), [ChatGPT-Gegenprüfung](../handoffs/chatgpt-20261215-A137-VERBUND-r1.md). R-FORSCHUNG endet 21.12.2026 16:23 MEZ, A137 endet 06.01.2027 23:59 MEZ; jeweils früher bei Stopp oder Wegfall der Voraussetzungen. Keine Verlängerung von A128-R, A130 oder A135. A137 verlangt zusätzlich Fuchs' eigenes Wort im Claude-Strang; hier nicht als nachgewiesen gewertet. A136-B2 bleibt bei Work; Oracle-Forschung erst nach abgenommenem Pilot, A137 erst nach Probe. Alle übrigen Bedingungen, gemeinsame 4+2 Linux-Grenze, keine Zusatzkosten, keine privaten Fotos oder Daten bleiben unverändert. Kein neuer Work-Dispatch oder Automationsauftrag. Freigabe ist keine Bestätigung eines Starts oder der Quota.
