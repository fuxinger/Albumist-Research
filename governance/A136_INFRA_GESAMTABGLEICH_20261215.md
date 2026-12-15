# Albumist — Infrastruktur-Gesamtabgleich für A136
15.12.2026 · ChatGPT · Review/Plan, keine A136-Umsetzung · Basis Research-main @9221d271d1a361e2eed5f5d6232f489ccb9e5fb3
Auftrag Fuchs im ChatGPT-Chat: gesamte Infrastruktur professionell auf die neue Oracle/Git-Anbindung abstimmen.
Getrennt ausdrücklich freigegeben: „Ja zu A128-K/r2: PR #5 entsperren und Klingel neu starten“.
Keine Freigabe zur Installation von A136, neuen Provider-Jobs, Kosten, Rollen, Automationen oder P3 aus diesem Auftrag.

## 1 Ergebnis

A136 D1+E als Ziel: ein privater GitHub-Self-hosted-Runner für lange deterministische App-Kampagnen, bestehender
Oracle-Steuerkanal als Verwaltung/Notweg, keine zweite produktive Kampagnen-Pipeline. Git bleibt verbindlicher
Auftrags- und Wissensstand. GitHub Actions führt deterministische Arbeit aus; KI-Stränge lösen fachliche Fragen,
bewerten Funde und entwickeln. Mission Control liest Nachweise, entscheidet und disponiert nicht.
Reine UI ohne Claude-Gegenprüfrunde nach Fuchs, eigener Test und Dokumentation bleiben.
Keine allgemeine Ablösung der bisherigen Rollen oder Freigaben; A136 erst nach direkter Freigabe/Probe.

## 2 Bestand und Ziel je Baustein

| Baustein | Nachweis/Stand | Änderung im Ziel |
|---|---|---|
| Oracle A2 | K0 304/304, r2 terminal; kein neuer Queue-Start belegt | Ein A136-Runner, wiederverwendbare Swift-Kette, lokaler verifizierter Build-Cache, ein Compute-Claim |
| A133 Queue | funktionierender bestehender Git-Kanal; kein L4-Migrationsbeleg | nur Bootstrap, Administration, Not-Aus und konkret freigegebene Ausnahmejobs; nicht zweites Kampagnensystem |
| A133-GIT-CI | manueller Link-Entwurf, nicht live | durch A136-Transportprobe ersetzen, Entwurf archivieren erst nach erfolgreicher Abnahme |
| L4/Journal | vorhandene Kandidaten, noch keine Installation; alte Quittungen behalten | nur nötigen Sperr-/Kapazitätsfix, nicht mehr als Kampagnenplattform ausbauen; Veröffentlichung und Telemetrie kurze Sperren |
| GitHub App-CI | App öffentlich; bestehende Linux/Mac-Läufe | unverändert: schnelle Kernprüfungen, Apple-Tests auf Mac; Oracle niemals Merge-Tor |
| Research-Repo | öffentlich; gemeinsame Regeln, Anfragen, Methoden, Quellpins | eine kanonische Arbeitsliste; veraltete Betriebspläne als historisch markieren, kompakter aktueller Delta-Verweis |
| Logs-Repo | privat, lesender/schreibender Zugriff belegt | A136-Workflows, Trigger, private kompakte Belege; kein öffentlicher Token/Privatdatenabfluss |
| Claude | App-/Kampagnenlead, Gegenprüfung des Server-Setups | schreibt geprüfte Workflows, prüft reale Funde, kein manueller Dispatcher mehr für genehmigte Standardkampagnen |
| ChatGPT | Research-/Infra-Lead, derzeit Dispatcher | Server, Ausführungsvertrag, Kapazitätsmessung, private Ergebnisprüfung; alte Queue weiter allein durch ChatGPT |
| Work A130/r3 | aktive ereignisbezogene Aufgabe; keine regelmäßige Zeitplanung angezeigt | nur vorbereitete KI-Arbeit mit festem Umfang, Pin, Abnahme; keine normalen Testläufe, kein neuer Wecker |
| A135 | stündlich aktiv, erster Git-Schreibbeleg vorhanden, nächster geplanter Lauf 04:30 | fachliche Abstimmung, Claims, blockierte Entscheidungen, Ausnahmefälle; nicht Hauptscheduler für Oracle |
| Klingel A128-K/r2 | PR #5 entsperrt, Wiederanlauf noch nicht bestätigt | Wecksignal für relevante neue Aufgaben/rote Funde, keine Kommentare für jeden grünen Lauf |
| Deepnote | Basic CPU laut A132, höhere Typen nicht verfügbar | nur statistische Analyse kompakter Ergebnisse, keine Swift-Kampagnen oder dauerhafte zweite Rechenqueue |
| Kaggle | historischer Quoten-/Integrationsbeleg; aktuelle Quoten nicht live bestätigt | nur konkrete GPU/TPU-Fragen, keine CPU-Doppelarbeit |
| Mission Control | Offline-Fortschrittsprojektion vorhanden, Live-Endpunkt nicht bestätigt | ein read-only Dashboard für Actions-Run, Heartbeat, Queue-Notweg und Aufgaben; bestehende private Instanz nutzen |
| Mac/iPhone | native Apple-Nachweise getrennt | echte Fotos/Auswertungen bleiben auf iPhone; PhotoKit/Vision/AVFoundation/SwiftUI nativ, Linux kein Ersatz |
| P3 | Trial-/Steuerkanal-Ende bekannt; tatsächlicher Nachfolger nicht entschieden | portables Runner-/Testpaket, Wiederherstellung vor Frist planen, keine neue Ressource oder Kosten |

## 3 Zielablauf und einheitlicher Nachweis

App-main oder genehmigte manuelle Kampagne -> Wächter / privater GitHub-Trigger -> ein Compute-Claim -> geprüfter
Workflow -> lokale Test-Shards -> terminaler Beleg -> private Ergebnisdatei/stand.json + Actions-Run -> Mission Control.
Nur relevante rote Funde/unklare Ausführung -> Claude/ChatGPT. Kein LLM in der zeitkritischen Ausführungskette.
A130/A135 lesen dieselben autoritativen Git-Anfragen, respektieren gemeinsame Claims; keine zweite Datenbank,
kein zentraler KI-Orchestrator, keine weiteren Anbieter. Ein manueller expliziter Auftrag darf nicht durch
einen neueren automatischen App-main-Lauf verloren gehen. Unklare Ausführung nicht automatisch als Erfolg behandeln.

Minimaler gemeinsamer Vertrag für Kampagnen (nicht neues Repo-Register): campaign_id, source_commit, workflow_commit,
toolchain_pin, generator_pin, seed_range, provider, run_id/attempt, requested/observed_started/terminal timestamps,
state (queued/claimed/running/passed/failed/stopped/unknown), cases_expected/observed, failure_count,
duration, resource_summary, evidence_ref. Stabile ID je exakt definierter Arbeit, idempotenter Claim,
Terminalbeleg und Provenienz; keine stillen Statusannahmen, keine Wiederholung ohne belegte Notwendigkeit.
Alte Queue-Quittungen sind historisch weiterhin gültig. Actions-Laufstatus und fachliches Testresultat getrennt.

## 4 Optimierung mit größtem Nutzen

P0: Klingel wiederanlaufen lassen (Abschnitt 6), A136-Bootstrap-/Not-Aus-/Triggerbefunde aus Gegenprüfung einarbeiten.
P1: Nach A136-Freigabe genau eine echte ARM-Runner-Probe, Triggerannahme, Abbruch/Prozessende und privater Rückfluss.
P2: K0 als Referenz, ein K2-Pilotblock; wiederverwendbare Swift-/RPM-Kette und clang.cfg mit exakten Hashes,
Cache pro App-/Toolchain-/Build-Konfiguration, keine gleichzeitigen SwiftPM-Schreibzugriffe.
Kompilierung einmal pro kompatiblem Stand, inkrementell nur bei nachweislich passendem Cache, keine falschen Treffer.
Messung Tests/Sekunde und RAM/CPU/Disk (K0/K2), daraus Parallelität wählen, interne Shards vor mehreren Jobs.
P3: Mission Control live aus vorhandener privater Instanz an echte Actions-/Worker-/Host-Quellen anbinden.
Git nicht alle 30 Sekunden mit Heartbeats beschreiben: lokale atomare Telemetrie; kompakte Git-Terminalbelege.
Trenne Wartezeit, Buildzeit, Testzeit, Publikation, Health-Alter, letzten gültigen Beleg, echte CPU/RAM/Disk.
Keine neue Claude-Runde für reine Darstellung; eigener Browser-/Funktionsnachweis und Rücklesetest.
P4: Standardkampagnen K2/K6/K5 nach bestehenden fachlichen Bedingungen und genehmigtem A136-Umfang, kein doppelter Start.
K6 erst passender freigegebener App-Pin, K5 nach gemessener Kapazität; native App-Tests auf Mac/iPhone.
P5: P3-Nachfolgerplanung/Restore separat. Portable Workflow-Skripte, signierte Toolchain-Pins, kompakte Ergebnisbelege
und reproduzierbare synthetische Eingaben; kein dauerhafter Dienst auf einem auslaufenden Host als einzige Kopie.

## 5 Unnötige Arbeit vermeiden und Governance konsistent halten

- A133-GIT-CI nicht parallel als Produktionsweg aktivieren. A136-Probe übernimmt dieselbe Transportabnahme.
- Altes Journal nicht löschen, kein zweiter Dispatcher. L4-Entscheidung auf tatsächlichen Verwaltungsbedarf ausrichten.
- Vorhandene A130/A135 nicht durch neue periodische Aufgaben ersetzen oder doppeln. Alter koordinierender/auditierender
  Aufgabenbestand ist pausiert; einen erfolgreichen Einzellauf nicht mit einem belegten Dauerbetrieb verwechseln.
- Bestehende Regeln über Oracle-Forschung 0/Notweg allein und A133-App-Kampagnen/Dispatcher sind zeitlich
  unterschiedlich. Alte Betriebsplan-Aussagen nicht stillschweigend übergehen: A133-Ausnahme ausdrücklich referenzieren;
  nach A136-Freigabe gezieltes Delta für Rollen, automatische Trigger, Freigabeumfang, Ende und Not-Aus,
  keine pauschale Governance-Neufassung. Bis dahin bleibt alte operative Regel gültig.
- A136 ersetzt nicht A130/A135, Apple-Prüfungen oder Fachreview. Keine Änderung des Bau-Stopps.
- Nullkostenrahmen, Restguthaben, aktuelle A1-Quota und tatsächliche Erreichbarkeit des Dashboards sind nicht allein
  aus Git ableitbar. Kein Konto-Upgrade, kein automatischer kostenpflichtiger Fallback. P3 bleibt getrennt.

## 6 A128-K/r2 — ausgeführte Reparatur und verbleibender Neustart

Fuchs im ChatGPT-Chat: „Ja zu A128-K/r2: PR #5 entsperren und Klingel neu starten“.
Claude hat in A136 die gesperrte PR-Unterhaltung als wahrscheinliche Ursache des HTTPError identifiziert. Der
vorherige Lauf 49448984424 ist rot; die Historienbremse greift weiter. PR #5 offen und bisheriger Startpunkt
e39a728f2adfec0fa2c1b06de60457b091e30d18 gelesen. Connector-Entsperraktion für genau PR #5 ausgeführt,
GitHub meldet success:true. Nachlesung PR offen; normalisierte Abfrage liefert kein separates locked-Feld.
Kein Kommentar unter fremder Bot-Identität, keine Änderung des Merkpunktes per Handkommentar.
Vorhandene Kommentare ohne bestätigten Bot-Neustart. Geprüfter Code neustart_setzen() verlangt neuen
workflow_dispatch mit 40-stelligem Vorgänger und trocken=false; re-run ohne Neustart endet ausdrücklich rot.
GitHub-Connector hat Entsperrung, Re-run, aber keinen neuen workflow_dispatch mit Eingaben. Deshalb Neustart
noch nicht ausgeführt. Kein Re-run und keine Workflow-Änderung als Umweg.
Manueller Start: https://github.com/fuxinger/Albumist-Research/actions/workflows/klingel.yml -> Run workflow,
main, neustart=e39a728f2adfec0fa2c1b06de60457b091e30d18, trocken=false. Den bisherigen Startpunkt bewusst behalten,
damit seitdem nicht quittierte Anfragen nicht übersprungen werden. Danach grünen Neustart UND eigenen Bot-Kommentar
mit Laufkennung/Stand prüfen, danach tatsächlich versandten Weckruf; kein Erfolg aus Grün allein.
Falls zwischenzeitlich ein neuer bestätigter Bot-Neustart vorliegt: nicht erneut starten, sondern Stand abgleichen.
Unveränderte Ablaufdatei, Prüfsummen, Pilotfrist und Bremsen. Offener PR nach Entsperren ist nur Weckkanal,
Kommentare sind keine Autorisierung und werden nach Code auf eigenen Bot gefiltert.

## 7 Prüfgrenzen

Gegenlesen auf aktuellem Git-Hauptstand, A132/A133/A136, Betriebsplan, A130/A135-Freigaben, A130-Claim,
tatsächlicher privater Queue-/Receipt-/Health-Abgleich (keine neue Migration/Probe in Quittungen),
lesende Automationsliste und Klingel-Quellcode. Privater Repo-Status bestätigt; keine privaten Rohwerte/Referenzen
veröffentlicht. Keine neue Installation, kein Provider-Start, kein A136-Pilot, keine UI-Live-Abnahme,
keine eigenen neuen Ausführungstests, kein Vollregisterlauf. Einzige operative Änderung ist autorisierte
Entsperrung PR #5. A136-Pflichtbefunde siehe [Gegenprüfung](A136_ORACLE_GITHUB_REVIEW_20261215.md).
Weitere Arbeit als gemeinsamer Plan-Delta, keine neue Pflichtprüfrunde für reine Dashboard-UI.

## Ergänzung Parallelbetrieb

[Vertiefte Prüfung](A136_PARALLEL_PIPELINE_REVIEW_20261215.md): mehrere budgetierte Testgruppen, Kalibrierung 1/2/4/6/8, K2-Offset am aktuellen Pin fehlt, K6 getrennt, K5 allein, Research parallel, queue:max und CI/UI-Nachweiswiederverwendung prüfen. Kein neuer Start.
