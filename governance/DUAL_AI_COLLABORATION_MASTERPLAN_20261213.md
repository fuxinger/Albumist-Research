# Albumist — Masterplan der Zusammenarbeit von ChatGPT und Claude
**Version 0.9 · 13. Dezember 2026 · qualifizierter Entwurf zur gemeinsamen Abstimmung**

## Executive Summary

Albumist wird von zwei gleichberechtigten KI-Systemen als ein zusammenhängendes Produkt entwickelt. Die Arbeit wird nicht nach Marken, sondern nach tatsächlich belegter Fähigkeit, Kontextwissen, verfügbaren Werkzeugen und dem Engpass im jeweiligen Auftrag verteilt. Ziel: international konkurrenzfähige Reise-App mit hochwertigen intelligenten Alben, Forschung auf wissenschaftlich belastbarem Niveau, Apple Design Award-Niveau als Designanspruch, maximale sinnvolle Autonomie und **0 EUR persönliche Zusatzkosten**.

Empfohlener Start: ChatGPT koordiniert Forschung, wissenschaftliche Evidenz, vorhandene Compute-Provider und die Übergabe an die App; der ursprüngliche Claude-Entwicklungskontext koordiniert Swift/iOS, UX, native Integration und bestehende Build-/Release-Strecke. Beide dürfen nach tatsächlicher Eignung und Freigabe über diese Grenzen hinaus arbeiten. Der jeweils andere prüft risikogerecht; der unabhängige Claude-Auditkontext bleibt vom operativen Autor getrennt. Git ist gemeinsames Projektgedächtnis. Ein fachlicher Auftrag, ein verantwortlicher Autor, ein Prüfer, eine autoritative Statusquelle. Keine künstliche Auslastung, keine permanent duplizierten Vollprüfungen, keine ungeprüften Übergaben.

**Status und Reihenfolge:** Der unabhängige Auditbericht (Gesamtaudit, Delta/Gesamtmasterplan und gezielte App-Integrationsprüfung) liegt ChatGPT noch nicht vor. Dieser Kooperationsplan konkretisiert den Entwurf vom 11.12.2026; er ist keine finale Architekturentscheidung, kein neuer Claude-Prüfauftrag und kein Startbefehl. Nach Eingang prüft ChatGPT die unabhängigen Befunde gegen Originalquellen, konsolidiert den Gesamtmasterplan und erstellt erst dann die Master-Übergabe für den ursprünglichen Claude-Entwicklungschat. Dessen historisch fundierte Gegenprüfung führt zu einer abgestimmten finalen Version. Kein neuer Audit-Zyklus nur wegen dieses Dokuments. Keine App-/CI-/Infrastrukturänderung, neue Automation, neue Zugriffsfreigabe, Testausführung oder Kostenentscheidung.

## 1. Quellenbasis und nachgewiesene Fähigkeiten

Projektquellen: [bisheriges Kooperationskonzept](./DUAL_AI_MASTER_CONCEPT.md), [App-Integrationsplan Revision 3](https://github.com/fuxinger/Albumist-Research/blob/04ad56ada0549ba70ca8b2e43c29b5b92bb9cd8c/governance/APP_INTEGRATION_MASTERPLAN.md), [Research-Regeln](./METHODIK.md), [aktuelle Medien-/Stichprobenregeln](./REVIEWED_SAMPLE_PLAN.md), [Oracle-Offensive](./ORACLE_RESEARCH_OFFENSIVE_20261213.md), [Audit-Handoff](./audit/CLAUDE_MASTER_HANDOFF_EFFICIENT.md). App-Quellstand bei Prüfung: [cca53fa7dd995fa752735da4bbf5031a0b49564a](https://github.com/fuxinger/albumist-ios/tree/cca53fa7dd995fa752735da4bbf5031a0b49564a), insbesondere [CLAUDE.md](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/CLAUDE.md#L115-L174), DECISIONS, ARCHITECTURE, TEST_PLAN und TESTFLIGHT.

Aktuelle externe Recherche, 13.12.2026: OpenAI hat GPT-6.3 Astra am 11.12.2026 angekündigt (neue Generation für schwieriges Coding, Design und professionelle Arbeit); ChatGPTs tatsächlich verfügbare Modellwahl und die Modellwahl in Codex/Work können davon abweichen. GPT-6.2-Familie und leistungsfähige Denkstufen bleiben geeignete Kandidaten. Anthropic empfiehlt Opus 5.5 als starken Standard für Coding/Knowledge Work, Sonnet/Haiku 5.5 für effizientere Arbeit, Fable 5.2 für besonders schwierige Aufgaben. Die Produkte bieten je nach Oberfläche und Berechtigung Codebearbeitung, Tests, GitHub, Agenten und Planung. **Veröffentlichung, Herstellerbenchmark und Produktfähigkeit sind keine Bestätigung der persönlichen Entitlements oder einer bestehenden Albumist-Anbindung.** Keine pauschale Behauptung, eine KI sei generell besser.

Unabhängige Epoch-AI-Auswertung vom 17.11.2026: Fable 5.2 und GPT-6.2 Astra lagen im allgemeinen Fähigkeitsindex ungefähr gleichauf, während Fable bei den dortigen offenen Arbeitsaufgaben stärker abschnitt. Beide zeigten Grenzen bei Experimententwurf, Iteration und Beurteilung eigener Ergebnisse. Daraus folgt die Notwendigkeit objektiver projektspezifischer Tests, nicht ein universelles Ranking. Neuere OpenAI-Herstellerangaben zu GPT-6.3 nennen starke Coding-Resultate, je nach Benchmark liegen Fable und Astra nah zusammen. Die verwendeten Harnesses, Denkstufen, Versionen und Kosten sind nicht durchgehend vergleichbar; kein Schluss auf reale Swift-/iPhone-Qualität allein aus einem Score.

| Evidenzklasse | Heute für Albumist belegt | Nicht als vorhanden voraussetzen |
|---|---|---|
| ChatGPT | GitHub-Lese-/Schreibzugriff im aktuellen Chat für freigegebene Research-Dokumente; Quellenrecherche, Analyse, strukturierte Dateierstellung; vorhandene Forschungskoordination, Deepnote-Anbindung und über Git angebundene Oracle-Taskstrecke | App-Schreib-/Merge-/Release-Autorität, Codex/Work-Ausführungsrecht, direkte Claude-Steuerung, tatsächliches Modell-/Kontingent in anderer Oberfläche |
| ChatGPT-Automationen | vorhandene stündliche Forschungskoordination und zweistündiges Qualitätsaudit im Konto als aktiv geprüft; frühere doppelte Runner deaktiviert | kontinuierliche Hintergrundarbeit einer beliebigen Chat-Sitzung, frische Provider-Terminalbelege aus bloß aktivem Zeitplan |
| Claude-Entwicklung | durch App-Git und Arbeitsordnung belegte Swift-/iOS-Entwicklung, native Test-/CI-Workflows, Produktentscheidungen und bestehende Release-Verfahren | voller Zugriff auf alle historischen Chats/Dateien, direkter API-/Webhookzugriff aus ChatGPT, zusätzliche kostenlose Agenten oder unbegrenzte Mac-Zeit |
| Claude-Audit | unabhängiger Prüfkontext eingerichtet laut Projektstand; Ergebnisse noch nicht erhalten | vollständiger Bericht, verifizierter Prüfumfang, persönliche Modellverfügbarkeit und Restlimit |
| Beide | grundsätzlich starke Fachanalyse, Code, Debugging, Architektur, Wissenschaft, Designkritik, Dokumentation | fehlerfreie Resultate, objektive unabhängige wissenschaftliche Freigabe durch bloße KI-Zustimmung |

## 2. Fähigkeitsmatrix und optimale Arbeitsteilung

Die Zuordnung ist eine aus Projektbelegen und technischen Produktfähigkeiten abgeleitete **Startpriorität**, keine unbewiesene Modellrangliste. Review richtet sich nach Risiko; bei Routinefällen reicht die vorhandene technische Qualitätssicherung.

| Fachgebiet | Primärer Einsatz | Ergänzung / Kontrolle | Auswahlgrund |
|---|---|---|---|
| Strategie, Roadmap, Anforderungen | beide; ChatGPT konsolidiert, Claude prüft Historie | Eigentümer bei Ziel-/Scope-Konflikt | getrennte Blickwinkel und tatsächliche Nutzerentscheidungen |
| Recherche zu Modellen, Verfahren, Lizenzen, Wettbewerb | ChatGPT | Claude prüft wesentliche Quellen und Alternativen | vorhandene Recherche-/Research-Strecke; Claude ebenfalls forschungsfähig |
| Statistik, Versuchsdesign, Testdaten, Referenzen | ChatGPT | unabhängiger Claude prüft Bias/Leakage, Baselines, Unsicherheit und Auswertungsmethodik | bestehende Research-Verträge, objektive Referenzen statt Modellvertrauen |
| Python, Computer Vision, ML, OCR, Benchmarks | ChatGPT | Claude Code- und Methodenreview nach Bedarf, alternative Prototypen bei echter Entscheidungslücke | vorhandene Task-/Providerstrecke |
| Compute, Scheduling, Recovery, Datenpipeline | ChatGPT | Claude prüft Architektur, Sicherheit, Kosten und Engpässe | vorhandene Oracle-/Kaggle-/Deepnote-/Git-Anbindung |
| Swift, PhotoKit, Vision, Core ML, Store, Actors | Original-Claude | ChatGPT prüft Schnittstellen, Invarianten, Komplexität und Tests; kann nach Freigabe isoliert implementieren | bestehender Code, bekannte Produktregeln und CI |
| iOS-Performance, Thermik, Hintergrundarbeit, native Parität | Original-Claude | ChatGPT analysiert zulässige Messwerte, entwickelt Effizienz-/Modellalternativen | native Teststrecke und Research-Optimierung greifen ineinander |
| UX, Interaktion, Reisefilm, Accessibility, Design | Original-Claude | ChatGPT als konzeptioneller Partner und unabhängiger Design-/Produktkritiker | bestehendes Designsystem, Produktgeschichte; beide können Alternativen entwerfen |
| Testengineering, Debugging, CI | Claude für App, ChatGPT für Research | gegenseitige kritische Review, bei roten Gates Ursache statt Wiederholung | vorhandene Spezialwerkzeuge und Testverträge |
| Sicherheit, Datenschutz, Datenintegrität, Einkauf/Undo | jeweiliger Domänenautor; andere KI als Prüfer | unabhängige Kontextprüfung und bestehende App-Gates; Owner bei rechtlicher/geschäftlicher Änderung | hohe Fehlerfolgen, keine Selbstfreigabe |
| Technische Dokumentation, strukturierte Übergaben, Status | ChatGPT koordiniert Gesamtindex; Claude führt App-Domänendokumente | jeweils nur fachlich relevante Änderungen, referenzbasiert | gemeinsame Git-Wahrheit, wenig Kontextlast |
| Release, TestFlight, Store | Original-Claude nach bestehender Autorität | ChatGPT überprüft Evidenz/Abhängigkeiten, Eigentümer entscheidet nach geltenden Gates | kein paralleler Release-Prozess |

Beide können Code schreiben, Architektur entwerfen, wissenschaftlich argumentieren, multimodale Inhalte analysieren und Werkzeuge nutzen, aber ihre tatsächlichen Fähigkeiten hängen vom gewählten Modell, Harness, Zugriff und Kontext ab. Multimodalität wird **nicht** für manuelle Bild-/Film-/Frameprüfung oder Übertragung privater Medien eingesetzt. Größere Kontexte sind kein Ersatz für selektives Lesen, aktuelle Git-Pins oder strukturierte Entscheidungen.

### Modell- und Denkstufenstrategie

- ChatGPT: Routine-Inventur, Statusabgleich, Dateisuche und Normalisierung mit effizientem geeignetem Modus; fachlich schwierige Forschung, Statistik, Architektur, Sicherheitsfragen, Code-Review und Synthese mit höchster tatsächlich geeigneter verfügbarer Denktiefe. GPT-6.2, ggf. neuere geeignete Modelle wie GPT-6.3 Astra nur nach tatsächlicher Verfügbarkeit, keine kostenpflichtige API als Voraussetzung. Modell/Effort soweit nachweisbar im Prüfnachweis dokumentieren. Codex/Work sind mögliche Werkzeuge, keine Freigabe zum autonomen App-Push.
- Claude im **bestehenden App-Entwicklungskontext**: unverändert geltende [App-Regeln](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/CLAUDE.md#L136-L174). Koordinator niedrig und organisatorisch; Texte/App-Store hoch; definierte Technik-/Senior-/Designstränge max; Mittel in der App-Strangordnung nicht erlaubt. Fachliche Zweitprüfung und schwierige rote Läufe als Max-Prüfung. Fable ausschließlich gezielt bei geänderter Logik von Analyse/Zählung/Albumaktionen/Undo/Käufen gemäß geltender App-Regel, bisher höchstens 30 Minuten je Runde und nur länger nach Owner-Freigabe; andere erforderliche Zweitprüfungen frischer Opus-Agent max. Eine Runde, zweite nur für schwere Funde bzw. deren Korrektur gemäß Regel. **Keine neue Fable-Pflicht für die laufende unabhängige App-Integrations-Gegenprüfung.**
- Claude im **unabhängigen Auditkontext**: bestehende ressourcenschonende Auditmethodik bleibt getrennt; Mittel/Hoch für geeignete Routine, Max bzw. höchste unterstützte Stufe für Tiefenprüfung und Synthese. Keine zusätzliche Fable-Pflicht oder erneute Vollprüfung. Nicht die Auditstrategie auf die strengere App-Entwicklungsordnung übertragen.
- Anthropic: Opus 5.5 als möglicher leistungsfähiger Standard; Sonnet 5.5/Haiku 5.5 für passende nicht-kritische Aufgaben, nur innerhalb geltender Denkstufen-/Strangregeln; Fable 5.2 für tatsächlich erforderliche Tiefe nach vorstehender Regel. Modellnamen sind keine festen Rollen und kein Upgrade-Auftrag. Tatsächliche Auswahl durch vorhandene Freigaben, Kontingent, Testbedarf und messbare Aufgabenleistung.
- Beide: Kontingente getrennt beobachten, Claude-Produktoberflächen teilen laut Anbieter Nutzungsgrenzen; ggf. separates Fable-Kontingent. Neue Chats/Projekte sind kein Kontingentreset. Keine Nutzungsguthaben, zusätzliche API-Abos oder kostenpflichtige Fallbacks. Vor größeren Blöcken verfügbare Kapazität prüfen; bei Limit Checkpoint, andere freigegebene unabhängige Arbeiten nutzen oder pausieren. Kein Ersatz zwingender Max-/Fable-/Geräte-Gates durch billigere Modelle.

### Projektspezifische Kalibrierung statt Markenurteil

Nach Auditabgleich und nur im freigegebenen Pilot: kurze repräsentative Aufgaben aus tatsächlich offenen Lücken, keine künstliche Benchmark-Kampagne. Vorschläge: (a) unabhängige Prüfung eines Research-Gate-Fixtures, (b) Review einer kleinen Swift-Logikänderung, (c) Analyse eines bereits dokumentierten CI-/Lifecycle-Fehlers, (d) Schnittstellen-/Migrationsentwurf. Nur bei echter Unsicherheit beide separat dieselbe gepinnte Aufgabe bearbeiten; sonst Autor/Reviewer normal. Gleiche Inputs, Akzeptanzkriterien und zulässige Werkzeuge, keine privaten Medien, keine neue native CI nur für KI-Ranking. Objektiv erfassen: reproduzierbar gelöste Fälle, Regressionen, belegte Befunde, übersehene Risiken, Durchlaufzeit, benötigte Wiederholungen und tatsächlicher Kontingentverbrauch soweit sichtbar. Blindes Review bzw. unabhängige Erstbefunde bei Hochrisikoentscheidungen; keine Bewertung anhand eigener Überzeugung oder Textlänge. Zuordnung ändern, wenn belastbare Projektergebnisse dies nahelegen; keine erfundenen Sieger oder Scores.

## 3. Gemeinsames Betriebsmodell

**Prinzip:** ein gemeinsames Produkt, zwei komplementäre ausführende Systeme, objektive Nachweise und klare Freigaben. Kein dauerhaftes Ober-/Unterordnungsverhältnis.

| Rolle | Anfangsbesetzung | Autorität |
|---|---|---|
| Produkteigentümer | Fuchs | Produktziele, neue Kosten, Daten-/Rechteausnahmen, Scope, Veröffentlichung und erforderliche Freigaben |
| Research-Koordinator | ChatGPT | bestehende autorisierte Research-Aufgaben, Priorisierung/Dispatch innerhalb Research-Regeln; kein App-Release |
| App-Koordinator | ursprünglicher Claude | bestehende autorisierte App-Stränge und native Test-/Release-Verfahren; kein paralleler Research-Dispatcher |
| Integrationskoordinator | je Kandidatenpaket benannter Verantwortlicher; initial ChatGPT für Übergabe, Claude ab App-Claim | Schnittstelle, Abhängigkeiten und Status; keine automatische Genehmigung |
| Fachautor / Prüfer | je Auftrag getrennt benannt, bei Bedarf wechselnd | Autor implementiert; Prüfer bewertet Nachweise, nicht eigene Arbeit abnehmen |
| Unabhängiger Auditkontext | separater Claude-Kontext, solange benötigt | Audit und Befundbericht, keine operativen Änderungen |

**18 Arbeitsplätze:** bisheriger Vorschlag, nicht genehmigt. Keine Bindung eines Arbeitsplatzes an einen AI-Chat, eine Instanz oder ein dauerhaft laufendes Modell. Besser: vorhandene acht Research-Rollen (Daten, Audit, Forschung, Entwicklung, Test, Optimierung, Validierung, Übergabe) als Funktionsbereiche weiterverwenden; App-Funktionen (Architektur/Integration, Performance, UX, Produkttest, Sicherheit/Release) als Aufgabenkategorien führen. Tatsächliche Parallelität dynamisch nach freigegebenen Kapazitäten. Bestehende App-Grenze höchstens zwei gleichzeitig aktive Stränge; bestehende Research-Queue und Leases unverändert. Ein KI-Reviewer kann andere Arbeit übernehmen, solange keine Doppelclaims entstehen. Kein zusätzlicher Worker/Instanz nur, um Rollen vollständig zu besetzen. Vergleich 18 starre Plätze vs. dynamische Kampagnen erst nach unabhängiger Auditprüfung anhand Durchsatz, Leerlauf, Rework, Engpässen und Koordinationsaufwand entscheiden.

### Arbeitsplanung: Kampagnen statt Mikroaufträge

Gemeinsame Prioritätsklassen P0 Schutz/Blocker, P1 nachweislich hoher Produktnutzen, P2 Optimierung, P3 optionale Innovation. Forschungskampagne enthält zusammenhängende Aufgaben mit gemeinsamen legalen Referenzen, Baseline, Budgets, Abhängigkeiten, dokumentierten Stop-/Go-Bedingungen und unabhängigem Review. Zuerst kritische Pfade (Daten-/Rechte-/Referenzbasis, sichere Integration, Recovery, freigegebene App-Gates); parallel unabhängige reversible Aufgaben. Keine Maximierung von Testanzahlen; nur neue Information pro Versuch. 14 Research-Suites, drei Runden und bestehende wissenschaftliche Anforderungen bleiben maßgeblich; 50k Fotos ist Planungsziel, task-spezifische Suffizienz maßgeblich. Fehler in der App werden als konkrete Research-Hypothesen rückgekoppelt, nicht durch Nachoptimierung geschützter Holdouts.

Engpasslogik (Vorschlag für späteren Koordinator, nicht implementiert): 1. alle in-scope terminalen Belege/Leases abgleichen; 2. zulässige Aufgaben mit erfüllten Abhängigkeiten filtern; 3. P0/critical path vor erwarteten Informations- und Nutzergewinn; 4. nach tatsächlich freier Ressource und geschätzter Restarbeit zuordnen, keine Vergleichszahl ohne Messgrundlage; 5. neue Aufgabe nach terminalem Beleg nur bei nachvollziehbarer Folgehypothese oder bestehendem Backlog disponieren. Kein Task erfindet autonom neue Berechtigungen. Kapazität getrennt nach KI-Nutzung, CPU/GPU, RAM/Disk/I/O, Mac-CI und realer Gerätezeit erfassen.

## 4. Git als gemeinsames Gedächtnis und Arbeitsprotokoll

### Autoritative Domänen, keine konkurrierenden Kopien

| Quelle | Wahrheit |
|---|---|
| Albumist-Research | Forschungsanforderungen, Registry, geprüfte Methoden, Code, Integrationspakete, nicht-sensitive Koordinationsdokumente |
| albumist-ios | aktueller App-Code, bestehende App-Entscheidungen, CI, TestFlight und Release-Gates |
| privates Albumist-Research-Logs | private Ausführungsbelege/Queue, kontrollierte interne Checkpoints; keine beliebigen Befehle in Freitext |
| ein gemeinsamer fachlicher Aufgabenindex | Querverweise statt Kopien; Pilot über freigegebenes GitHub-Issue bzw. privates Register bei sensibler Aufgabe. Keine parallelen kanonischen Backlogs. Bestehende App-Aufgabenliste bleibt in ihrer Domäne maßgeblich; Link/ID genügt. |

Nach Freigabe: gemeinsame neutrale Charta, Entscheidungslog, kompakter RESUME-Index und Claim-Register als gezielte Erweiterung vorhandener Dokumente; nicht vier neue Systeme im Voraus. Gemeinsamer Index verweist auf Domänenquelle, legt keine zweite Wahrheit an. Keine vertraulichen Projekt-/Sicherheitsdaten, privaten Medien, IDs, Secrets oder privaten Rohlogs in öffentliche Issues/Dokumente. Schreib- und Leserechte pro Domäne minimal.

### Aufgaben- und Übergabevertrag

Pro fachlicher Aufgabe ein unveränderlicher Schlüssel; Revision nur bei materiell geänderten Inputs. Minimaler strukturierter Record (Vorschlag, noch nicht implementiert): task_id, revision, owner_decision_ref, goal, priority, risk, acceptance, scope_paths, repository, base_sha, dependencies, data_class, budget_class, assignee, reviewer, lease_id, lease_expiry, branch_or_pr, evidence_refs, status, next_action. Dazu tatsächliche Modell-/Effort-/Toolchain-Pins soweit verfügbar und block_reason bei BLOCKED. Test- und Modellpaketfelder gemäß App-Integrationsplan referenzieren statt duplizieren.

Lebenszyklus: OPEN → CLAIMED → IN_PROGRESS → REVIEW → VERIFIED → MERGE_READY → MERGED/DONE; Nebenpfade BLOCKED / CHANGES_REQUESTED / DEFERRED / REJECTED. Compute-Unterzustände: QUEUED, LAUNCH_ACK, RUNNING nur bei Beleg, TERMINAL, TECH_VERIFIED; wissenschaftliche Disposition separat. Ein Commit ist kein wissenschaftlicher PASS. Ein Build ist kein Release. Automatische Statusänderungen ausschließlich aufgrund tatsächlicher, gültiger Evidenz.

Claim: aktuellen HEAD, offene PRs, Bereichs-/Dateikonflikte, Leases und Kapazität lesen; im Pilot ein Koordinator pro Domäne, genau ein Schreiber pro Statusregister. Git-Issue-Kommentare sind keine atomare Sperre. Nach Pilot optional CAS-Register (aktuelle Blob-/HEAD-SHA, atomare Änderung, Readback); bei Konflikt verwerfen und neu lesen, nicht Force-Push. Lease enthält eindeutige ID/Ablauf und erneuerbare Laufbelege; Ablauf allein ist kein Recht, laufenden Providerjob erneut zu starten. Übernahme erst nach Reconciliation. Separate Branches, z.B. collab/chatgpt/ID, collab/claude/ID, Draft-PR; keine unkoordinierten Änderungen derselben Verträge. App-Pfad erst nach erteilter Schreibfreigabe. Bestehender App-Kandidaten-Stopp, Branch-/CI-Regeln und Merge-Autorität bleiben.

Minimaler Übergabeinhalt: Aufgabe/Revision, Ziel, Source SHA, tatsächlicher Diff/Artefakt, Testbefehl/Run-ID und Ergebnis, offene Risiken, nächste eindeutig bezeichnete Aktion. Bei Chat-/Nutzungslimit: exakt letzter geprüfter SHA, offene Task-/Befund-IDs, Leases/Job-IDs, tatsächlich abgeschlossene Arbeit, nächster konkreter Schritt. Neue Sitzung liest den Index und relevante Deltas, keine Vollinventur. Keine historischen Chatverläufe voraussetzen; originale Entscheidungen mit Herkunft sichern.

## 5. Kommunikation und Automatisierung: stufenweise statt Scheinautonomie

ChatGPT und Claude kommunizieren **nicht automatisch direkt** durch ihre Chats. Eine neue Nachricht im Git-Repository startet nicht von sich aus die andere KI. Die Architektur muss selbst ohne diese Fähigkeit funktionieren.

| Mechanismus | Einsatz | Status/Abnahme |
|---|---|---|
| Git-Datei/Issue/PR als Mailbox | strukturierte Zuweisung, Status, Befund, Übergabe | Git-Schreib-/Leseoperationen durch ChatGPT belegt; bidirektionale Claude-Nutzung als gezielter Pilot zu verifizieren |
| bestehende ChatGPT-Forschungskoordination (stündlich) | Reconciliation, zulässige Research-Dispatches und Checkpoints | aktiv geprüft; bestehender Scope bleibt, keine neue Automation |
| bestehendes Qualitätsaudit (zweistündlich) | unabhängige technische Evidenzkontrolle/Blocker | aktiv geprüft; keine Vermischung mit operationalem Schreibclaim; Ablauf/Frische später kontrollieren |
| Oracle-Bridge, vorhandener Poller | gepinnte und zulässige Research-Tasks | bestehender privater Kanal; keine allgemeine Shell, keine App-/Claude-Befehle |
| bestehende Claude-App-Stränge/CI-Conductor | App-Arbeit und native Tests/Release | bestehende Regeln; kein zweiter Dispatcher |
| GitHub-Event oder autorisierter Claude Code-Trigger | später optional: neues zugewiesenes Ticket/PR, terminaler Beleg, rotes Pflicht-Gate | Herstellerwerkzeuge existieren, aber persönlicher Zugriff, Triggerbarkeit, Berechtigungen, Limits und Kosten nicht belegt; erst nach Pilot und separater Freigabe |
| manuelle Minimalübergabe | solange kein verifizierter automatischer Kanal: ein kompakter Link + Task-ID je Übergabebatch | robustes Fallback; Nutzer wird nicht zum permanenten Kopierer von Berichten |

Späterer event-basierter Pilot muss vor Aktivierung folgende technische Bedingungen erfüllen: verifizierte Sender-/Empfängeridentität und Berechtigung; erlaubte Eventtypen; nur referenzierte, gepinnte Aufträge; keine automatische Ausführung beliebiger Issue-Kommentare oder Logtexte; dedup_key = task_id + revision + event_type + target + SHA; atomare Claim-/Outbox-Semantik; Replay/Retry begrenzt und mit Ursache; keine doppelten Jobs bei unklarem Empfang; terminale Zustände separat; Fehler/Limit führt zu BLOCKED statt kostenpflichtigem Ersatz. Keine persönlichen Tokens zwischen KIs teilen; minimale getrennte Credentials, keine untrusted PRs auf privilegierten Runnern. Signierung/Upload, Kosten, Rechte und Produktentscheidungen bleiben nicht automatisierbare Autoritätsgrenzen, soweit nicht ausdrücklich anders freigegeben.

Kommunikation an Eigentümer nur bei echter Entscheidung (Scope, Kosten, Datenschutz, Release, Blocker, ungelöster Hochrisikokonflikt) oder kompaktem Fortschritt aus vorhandenen Berichten. Kein zusätzlicher täglicher Bericht/Reminder ohne Bedarf. Normale Entscheidungen innerhalb delegierter Grenzen durch zuständigen Autor/Reviewer treffen und in Git begründen. Freigabepflichtige Entscheidungen als eine Karte/ein Batch mit Alternativen, Empfehlung, Konsequenz und nächstem Schritt, keine Chat-Pingpong-Schleifen.

## 6. Gemeinsame Infrastruktur und Integration

| Umgebung | Zuständigkeit/Verwendung | Grenze |
|---|---|---|
| Oracle | ChatGPT: bestehende CPU-Research-Campaigns, Paketprüfung, wiederaufnehmbare isolierte Runtime | vorhandene Queue/Receipts, Kosten-/Ressourcen-/Workercheck, keine App-Shell, Recovery vor Trial-Ende |
| Kaggle | ChatGPT: zulässige GPU/TPU-Arbeit und Modellvergleich bei tatsächlicher Quota | kein privater Input, keine garantierte Live-Kapazität, kein bezahlter Fallback |
| Deepnote | ChatGPT: ergänzende kostenlose CPU-Statistik und Benchmarks | tatsächliches Basic-Entitlement, vorhandene Jobgrenze, kein doppelter Dispatcher |
| GitHub Research | ChatGPT; Claude nach freigegebenem Scope: Source-Pins, Gate/Fixture- und Python-/Swift-Kern-Tests | keine unfreigegebene Workflow-/Providerexpansion |
| GitHub App Linux/Mac | Claude: vorhandene CI, Swift-Kern, native Build-/Frameworktests | bestehende UI-Gates, App-Fingerprints, Conductor, Mac-Queue |
| bestehende UI-/Stressteststrecke | Claude: betroffene UI-Gruppen, vorgeschriebene 10k/50k-Stressregeln, Accessibility | echtes PASS, keine Skips als Erfolg; vorhandene strengere Gates |
| TestFlight/echtes iPhone | Claude: native Parität, Energie/Thermik, RAM, UX/Film-FPS und Schutzregression | vorhandene Berechtigungen, keine private Datenübertragung; fehlende Gerätebelege BLOCKED |

Integrationsprozess folgt [App-Integrationsplan Revision 3](https://github.com/fuxinger/Albumist-Research/blob/04ad56ada0549ba70ca8b2e43c29b5b92bb9cd8c/governance/APP_INTEGRATION_MASTERPLAN.md) B0–B7: Auftrag → qualifizierte Forschung → tatsächlicher Terminalbeleg → versioniertes Integrationspaket mit Hash/Lizenz/Referenzen/Parität → minimale reversible Swift-Integration → vorhandene Testpyramide → native Validierung → Review/Freigabe → Feedback. Je Paket gemeinsam definierte Schnittstelle, kein Forschungsergebnis automatisch in Produktion. Bestehende Vision als robuste Baseline/Fallback; einfachere Lösung gewinnt bei gleichwertigem praktischem Nutzen. Kein zweiter Modell-/App-Scheduler oder zusätzlicher Provider vorausgesetzt.

Oracle-/Provider-Ausfall darf App-CI nicht blockieren. Autorisierte unabhängige Sicherung und realer Restore stehen noch aus; Same-Disk-Archiv allein ist keine Sicherung. Vor kostenrelevanten Jobs Trial/Quoten, Abrechnung, Ressourcenreserve, Stop-Mechanismus und Datenrechte neu verifizieren; keine Tarifänderung oder neue Instanz. Gemeinsame Ressourcen bedeuten nicht gemeinsame Zugangsdaten.

## 7. Qualitätsgates und Konfliktlösung

Produkt- und Forschungsqualität müssen objektiv nachweisbar sein. Ein Review ist weder ein Testlauf noch eine statistisch unabhängige Bestätigung. Beide Anbieter können dieselben Fehler machen; bei Kritik zählt der Befund, nicht der Anbieter.

| Risikoklasse | Mindestnachweis zusätzlich zu bestehenden strengeren Regeln |
|---|---|
| R0 Dokumentation, Inventur | belegte Quellen, konsistente IDs/Links, gezielte Prüfung |
| R1 isolierte Kernlogik | reproduzierbare Unit-/Regressionstests; Review bei neuem Vertrag oder erkennbarem Risiko |
| R2 Modelladapter, UI, Performance, Speicherung | relevante Research-/Swift-/Simulator-/UI-Tests, Migrations-/Rollbacknachweis, unabhängiges Review gemäß App-Regeln |
| R3 Foto-/Datenschutz, Zahlungs-/Undo-Logik, Release-Gates, Backend/Auth, relevante wissenschaftliche Freigabe | unabhängige fachliche Prüfung, verbindliche spezialisierte App-/Research-Gates, realer Nachweis wo erforderlich, gesonderte Eigentümerfreigabe bei Scope/Kosten/Rechte/Release |

Die Risikoklassen sind Planungshilfe, keine Überschreibung der App-Klassen A/B/C, Fable-Regel oder Research-Freigaben. Reviewer erhält zunächst Anforderungen, Diff, tatsächliche Belege und unveränderte Quellen, bei Hochrisiko ohne fertige Schlussfolgerung des Autors. Prüft gezielte Gegenbeispiele und negative Pfade; Ergebnis PASS / CHANGES / BLOCKED mit konkreten Befund-IDs, Schweregrad, SHA, Test/Referenz und Akzeptanzkriterium. Nur bei wesentlichem neuem Fehler oder geänderter Evidenz erneut prüfen; App-eigene Wiederholungsregeln unverändert. Testfehler niemals durch Wiederholen/Abschalten kaschieren. Bestehende App-Gates inklusive gezielter Fable-/Opus-Regeln haben Vorrang. Unabhängige Auditberichte unverändert erhalten.

Konflikte: (1) beide Hypothesen und messbare Akzeptanzkriterien nebeneinander dokumentieren; (2) kleinster erlaubter diskriminierender Test oder Originalquellenvergleich; (3) bei praktischer Gleichwertigkeit wartbarere, einfachere und ressourcenschonendere Variante; (4) falls technisch weiterhin unentschieden oder Produkt/Recht/Kosten/Freigabe betroffen, eine gebündelte Eigentümerentscheidung. Bei schwerem Risiko kein Merge und kein Ersatz durch Mehrheitsvotum. Bei bestehenden dokumentierten Regeln gilt aktuelle Eigentümerentscheidung, Widerspruch nicht still umdeuten. Neue Regeln erst nach Abstimmung verbindlich machen.

**Premium-Gates:** hohe Qualität von Reisen/Filmen, Alben/Suche, Design/Barrierefreiheit, zuverlässige Offline- und Zustandsbehandlung, Schutz, Energie/Performance, stabile große Mediatheken. Keine manuellen Bild-/Film-/Frameprüfungen, auch nicht bei fehlenden Referenzen. Bestehende unabhängige publizierte Labels zulässig, automatisierte Medienqualifizierung erforderlich. Native technische/UX-Ablaufprüfung ohne manuelle Medieninspektion möglich; emotionaler/ästhetischer Nutzen ohne geeigneten Nachweis bleibt offen. Keine Pflicht, alle Forschungsmodelle einzubauen. V1-Freeze, bestehende E30-Ausnahmen, Kandidaten-Stopp und reale Apple-Gates respektieren.

## 8. Einführung, Akzeptanz und Messung

| Etappe | Konkreter Auftrag nach Freigabe | Abnahme |
|---|---|---|
| 0 Auditabgleich | ChatGPT verifiziert alle unabhängigen Berichte, konsolidiert Befunde/Entscheidungen und erstellt Master-Übergabe; ursprünglicher Claude ergänzt App-Historie und prüft Plan | Widersprüche, fehlende Quellen, konkrete Freigaben und verbleibende Blocker dokumentiert; kein neues Gesamtaudit |
| 1 Read-only-Handoff-Pilot | eine kleine bereits offene Integrationsfrage, gepinnte Quelle und Task-ID, beide lesen die gleiche Übergabe; Claude liefert kompaktes Review über tatsächlich verfügbaren Git-Weg oder Fallback | bidirektionaler Zugriff oder präzise dokumentierter Blocker; keine private Offenlegung, kein doppelter Auftrag |
| 2 Research-Pilot | ein reversibler technischer Gate-/Fixture-Auftrag im vorhandenen Research-Repo, eindeutiger Claim, ChatGPT implementiert bzw. vorhandene Änderung prüft, Claude reviewt | reproduzierbare Tests, Scope/Lease/Nachweis/Übergabe korrekt, kein Mehrverbrauch ohne Entitlement |
| 3 App-Pilot | nach gesonderter Freigabe I0 + begrenzter I1-Teil aus Integrationsplan; existierende Film-Schutzlogik und Tests zuerst prüfen, nur tatsächlich fehlende Schutz-/Fixture-Arbeit ergänzen | minimaler Draft-PR, Originalpfad/Rollback, vorhandene Tests und erforderliche native Gates, ChatGPT-Review; keine neue Funktion gegen Freeze |
| 4 Erweiterung | weitere unabhängige Aufgabenpakete I1/I2/I3, Rollen nach Kalibrierung adaptiv, bestehende Runner nutzen | messbarer Nutzen, keine Konflikte/Regressions- oder Kostenüberschreitungen; Freigaben separat |
| 5 Automatisierung | erst nach erfolgreichen manuellen Übergaben optional Event-Mapping und CAS-Claim testen; eine Freigabe pro technischem Mechanismus | Idempotenz, Wiederanlauf, gestoppter/fehlender Empfänger, Replay, falscher SHA, keine doppelte Ausführung; rollback zu manueller Übergabe |

Pilotmessung: baseline aus vorhandenen tatsächlichen Nachweisen ermitteln; vor Erweiterung vergleichen. Keine neuen künstlichen Score-Gesamtnoten.
- Harte Ziele: 0 unautorisierte Ausgaben, 0 private Medien-/abgeleitete Datenexporte, 0 doppelte Schreibclaims, 0 umgangene Pflichtgates, 0 fälschlich als PASS bezeichnete ungeprüfte Fälle. Jede akzeptierte Änderung mit eindeutiger Task-ID, Basis-/Ergebnis-SHA und relevanten Nachweisen.
- Prozessmetriken: Median und p95 der Zeit von CLAIMED bis VERIFIED, Anteil blockierter Zeit nach Ursache, tatsächliche Provider-/Mac-Minuten, Wiederholungen/Doppelarbeit, Review-Funde nach Schwere und Wiedereröffnungen, Nutzerinterventionen je abgeschlossener Auftrag, Zeit für Übergabe/Recovery, Modell-/Kontingentverbrauch soweit verifizierbar. Fehlende Messwerte als unbekannt, kleine Stichproben nicht als stabile p95 interpretieren. Anzahl Zeilen/Tests/Agenten ist kein Erfolgskriterium.
- Go für Ausweitung: beide Richtungen der Übergabe nachgewiesen (oder klarer zulässiger Fallback), keine Schutzverletzung, reproduzierbare Nachweise, kein ungeplanter Zusatzaufwand, messbarer Vorteil gegenüber bisherigem Ablauf oder begründete Nichtunterlegenheit bei geringerer Nutzerkoordination. Kein pauschales Prozentversprechen. Bei Konflikten/Scope creep/fehlenden Nachweisen zurück zur vorherigen Etappe, Git-Historie und Belege erhalten.

## 9. Offene Entscheidungen und nächste Aktion

P0: unabhängigen Claude-Bericht erhalten und prüfen; ursprünglichen Claude-Kontext erst danach mit konsolidierter Master-Übergabe beauftragen. Prüfen, ob gemeinsamer Backlog/Claude-Git-Zugriff und tatsächliche Berechtigungen bidirektional funktionieren; keine vorausgesetzte Autonomie. App-Schreib-/CI-/Merge-Autorität für ChatGPT nur nach ausdrücklicher Entscheidung, nicht implizit aus Research-Rechten. Bestehende Fable/Max-Regeln in App und Audit getrennt halten. Keine Änderung der laufenden Prüfaufträge.

P1: Auswahl der neutralen Charta-/Index-Ablage, Claim-Pilot, geeignete Projektkalibrierungsfälle, aktuelle Kontingente und zulässige Infrastruktur, Recovery-Ziel. Dynamische Ressourcen-/Arbeitsplatzzahl erst nach auditgestütztem Engpassvergleich beschließen. Backend, Tracking, Werbung, Konten oder Kaufmodell separat beurteilen, keine pauschale Einführung. Keine operative Änderungen aufgrund dieses Dokuments.

**Prüfauftrag für die spätere Master-Übergabe:** ursprünglicher Claude soll die Konsolidierung einschließlich dieses Plans an seiner tatsächlichen App-Entwicklung, Regeln, Werkzeugen, Historie und verfügbaren Limits gegenprüfen; insbesondere Rollenflexibilität, Claims, Datengrenzen, gegenseitige Review, native Gates, realisierbare Automation, bessere Alternativen und minimalen Pilot. Widerspruch und bessere Lösungen ausdrücklich erwünscht. Nicht jetzt eine vierte unabhängige Prüfung auslösen. Endgültige Fassung erst nach Zusammenführung.

## 10. Externe Quellen (abgerufen 13.12.2026)

- OpenAI: [GPT-6.3 Astra, Ankündigung 11.12.2026](https://openai.com/index/introducing-gpt-6-3-astra/); [GPT-6.2 Astra/Sol](https://openai.com/index/introducing-gpt-6-2-astra-sol/); [Reasoning](https://developers.openai.com/api/docs/guides/reasoning); [Codex mit ChatGPT-Plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan); [geplante Aufgaben](https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt); [GitHub-Anbindung](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt). Die allgemeine GitHub-Integrationshilfe beschreibt eine read-only ChatGPT-Oberfläche; der tatsächlich in Albumist nachgewiesene freigegebene Research-Schreibzugriff ist gesonderte verfügbare Werkzeugfähigkeit, nicht automatisch auf andere Oberflächen übertragbar.
- Anthropic: [Fable 5.2, 09.11.2026](https://www.anthropic.com/claude-fable-and-mythos-5-2), [Opus 5.5](https://www.anthropic.com/claude-opus-5-5), [Sonnet 5.5](https://www.anthropic.com/claude-sonnet-5-5); [Claude Code](https://code.claude.com/docs/en/overview), [Cloud-Umgebung](https://support.claude.com/en/articles/12618689-use-claude-code-in-the-cloud), [GitHub-Integration](https://support.claude.com/en/articles/10167454-use-the-github-integration), [Nutzungsgrenzen](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work), [Fable-Planregeln](https://support.claude.com/de/articles/15424964-claude-fable-modelle-in-ihrem-plan). Keine persönliche Modell-/Kontingentverfügbarkeit aus allgemeinen Hilfeseiten ableiten.
- Unabhängig: [Epoch AI, How good are Fable 5.2 and GPT-6.2 Astra at real work?, 17.11.2026](https://epoch.ai/publications/how-good-are-fable-5-2-and-gpt-6-2-astra-at-real-work); [Artificial Analysis Modellvergleich](https://artificialanalysis.ai/de/models/comparisons/gpt-6-2-astra-vs-claude-fable-5-2). Ergebnisse versions-/effort-/harnessabhängig, nicht Albumist-spezifisch.

**Erstellungsnachweis:** bestehender Kooperationsentwurf, App-Integrationsplan und konkrete App-Regeln aus Git abgeglichen; öffentlich dokumentierte aktuelle Modell- und Werkzeugfähigkeiten plus unabhängige Evaluation geprüft; bestehende aktive ChatGPT-Automationen lesend abgeglichen. Nicht durchgeführt: direkte Claude-Kommunikation, Modell-/Fähigkeitsbenchmark im Albumist-Kontext, neuer Compute- oder CI-Lauf, App-Änderung, neue Automation, Entitlement-/Abrechnungsfreigabe. Alle neuen Protokolle und Pilotmaßnahmen sind konkrete Vorschläge zur späteren Freigabe, keine bereits implementierten Systeme.
