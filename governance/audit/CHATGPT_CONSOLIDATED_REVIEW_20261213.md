# Albumist — kritischer Abgleich der drei unabhängigen Claude-Audits
Stand 13.12.2026 · Entscheidungsvorlage, keine Freigabe, keine Master-Übergabe

## 1. Urteil und Herkunft
B-01 gilt uneingeschränkt: 477 Einträge, 1.876 Verpflichtungen, 0 wissenschaftlich bestätigt; weder Produktnutzen noch Überlegenheit eines Verfahrens sind aus technischen Tests ableitbar. Der Audit liefert wertvolle Fehler- und Risikohinweise, keine wissenschaftliche Validierung. Die beiden P0-Planfehler IP-01/02 sind bestätigt. P1-Korrekturen müssen vor einer Übergabe in den Integrationsplan. Alle Eigentümerentscheidungen bleiben offen, sofern nicht bereits durch eine bestehende ausdrückliche Vorgabe gebunden. Keine neue Ausnahme. Keine manuelle Bild-/Filmprüfung, keine privaten Daten, keine Kosten, keine Ausführung, kein neuer CI-Lauf.

Unveränderliche Quellen: [Auditbaum c99a8a0](https://github.com/fuxinger/Albumist-Research/tree/c99a8a0d76d5bcd2ff366b4277aa6ebe0f46557e/governance/audit/claude_20261213), in Reihenfolge [Phase A](https://github.com/fuxinger/Albumist-Research/blob/c99a8a0d76d5bcd2ff366b4277aa6ebe0f46557e/governance/audit/claude_20261213/audit-phase-a/00_INDEX.md), [Delta 1](https://github.com/fuxinger/Albumist-Research/blob/c99a8a0d76d5bcd2ff366b4277aa6ebe0f46557e/governance/audit/claude_20261213/audit-delta-1/00_INDEX.md), [App-Integration](https://github.com/fuxinger/Albumist-Research/blob/c99a8a0d76d5bcd2ff366b4277aa6ebe0f46557e/governance/audit/claude_20261213/audit-app-integrationsplan/00_INDEX.md). Die Originalbefunde, Gegenprüfungen, Register, 49 Prüferzuordnungen und Maßnahmen bleiben dort, kein Umschreiben. Vollständige Hauptberichte 07/24/30 und Befundregister 06/21/33 abgerufen, Anhänge/Tabellen maschinell erfasst. SHA256: 17/17 nicht-Skriptdateien Phase A, 14/14 nicht-Skriptdateien Delta, 9/9 Dateien IP (einschließlich Registerskript) stimmen mit jeweiligem SHA256SUMS überein; weitere Phase-A-/Delta-Skripte nicht vollständig geprüft. Plan-Kopie Blob b3d4d09b929c60fa2eabbd832edad8593046dd43 stimmt mit Original überein. Das ist Integritätsprüfung, keine inhaltliche Zertifizierung. Die ursprüngliche Fable-Gegenprüfung Phase A ist laut Audit nicht wortgetreu erhalten; die dokumentierten Befunde und Synthese bleiben maßgeblich.

Quellkürzel für die nachfolgenden Nachweise:
- A = [Research 0ad28ea](https://github.com/fuxinger/Albumist-Research/tree/0ad28eab2f5728355b3b24c53694d53ae30e8021)
- V = [Medienzweig 434072b](https://github.com/fuxinger/Albumist-Research/tree/434072b67a1e898c4a0b7acf899d2624b8ec1fa8)
- D = [Research c8d1e70](https://github.com/fuxinger/Albumist-Research/tree/c8d1e702b8e75dfee20ec28fc9563818e448936f)
- P = [Plan 04ad56a](https://github.com/fuxinger/Albumist-Research/blob/04ad56ada0549ba70ca8b2e43c29b5b92bb9cd8c/governance/APP_INTEGRATION_MASTERPLAN.md)
- I = [iOS cca53fa](https://github.com/fuxinger/albumist-ios/tree/cca53fa7dd995fa752735da4bbf5031a0b49564a)
- In A/D sind die in den Originalregistern genannten Gate-/Runner-/Task-Dateien unter den dort angegebenen vollständigen Pfaden zu finden; bei I stehen App-Quellen unter Sources/ bzw. App/Albumist/ und Tests unter Tests/. Die Originalregister enthalten die vollständigen Quellbezüge und sind Bestandteil dieses Nachweises, nicht durch Kurzbezeichnungen ersetzt.

Bewertungsstufen: **Q** = entscheidende Aussage an gepinnter Quelle nachvollzogen; **T** = Teilbeleg, Auditbewertung plausibel, Rest offen; **U** = nicht unabhängig überprüfbar; **R** = Empfehlung/Hypothese, keine erwiesene Tatsache. Q bedeutet nie wissenschaftliche Bestätigung und schließt ausdrücklich gekennzeichnete Grenzen ein. Kein flächendeckendes Neuaudit: nicht jede der 3.788 Quellenzeilen und jede der 1.876 Verpflichtungen wurde separat erneut semantisch geprüft, nicht jede Aussage der Wortlaut-Anhänge erneut geprüft; keine Wiederholung von Läufen, keine privaten Belege, keine aktuelle Provider-/Geräte-/IAM-/Billing-Messung, keine erneute externe Markt-/Lizenzrecherche. Nicht bestätigte Behauptungen werden nicht als widerlegt behandelt.

## 2. Einmalige Arbeitsstränge (kanonische Zuordnung)
Die IDs sind Querverweise, keine neuen parallelen Tickets. Reihenfolge ist Priorisierung zur Entscheidung, kein Startauftrag. IP-P0-Dokumentkorrektur zuerst, dann IP-P1, danach restliche Planpflege. Operative P0/P1 bleiben bis zur Freigabe gesperrt.

| Strang | Zugeordnete Befunde (jeweils einmal) | Nächster nach Freigabe prüfbarer Abschluss |
|---|---|---|
| C01 Wissenschaftliche Sperre und Zulassung | B-01 B-02 B-27 IP-07 | Positiver Daten-/Rechte-/Datenschutznachweis je Quelle/Task, vertrauenswürdige Referenz, kein manueller Weg; E-1/E-9. |
| C02 Vertrauensanker und Experimentdesign | B-03 B-07 B-08 B-09 N-03 N-04 | Unabhängig gepinnter Vertrag/Attestierung, frischer disjunkter Holdout, Nachweise für reuse und Methodenidentität, konsistente Validatoren, negative Kontrollen; keine generierten Rankings als Wissenschaft. |
| C03 Recovery und Startbudget | B-04 N-05 N-09 IP-06 | Reservierte Starts und nachgewiesene zulässige unabhängige Wiederherstellung vor Runner-Stichtag; E-4/E-13. App benötigt 0 Oracle-Starts. |
| C04 Ausführung, Zugriff, Nachweise | B-05 B-06 B-19 B-20 B-25 N-06 N-08 | Authentisierte, getrennte Ausführung und Veröffentlichung; belegte terminale Worker, Belegstufen, eingeschränkte Rechte; E-5/E-6/E-8/E-11. |
| C05 Forschungsportfolio und Ressourcen | B-11 B-12 B-22 B-23 B-24 N-02 N-07 | Produktfragen FF1/FF2 plus P0/P1 priorisieren, Rest mit Gründen/Status behalten; E-2/E-7/E-14; Rechte und native Formate belegen. |
| C06 Apple-Referenz und echte Geräte | B-10 B-21 B-30 IP-05 IP-11 IP-12 | Native Baseline, vorab festgelegte Margen, echte Gerätemessung, bestehende CI korrekt einordnen; E-3/E-10. |
| C07 Produkt Film / Reisen | IP-01 IP-02 IP-13 IP-14 IP-17 | A70-Rest und vorhandene Filmregeln, keine Neuentwicklung; Reisen-Erkennung separat prüfen; E-15 und E-9. |
| C08 Release, Rollen, Entscheidungsweg | IP-03 IP-04 N-01 | Bestehende F1–F13, Kandidaten-Stopp, AUFGABEN/E-Entscheidungen; E-12/E-16/E-17. |
| C09 Schutz, Zugriff und Speicherung | B-14 B-15 B-16 B-17 B-18 IP-08 IP-09 | Originalschutz, Undo, Backup-Ausschluss, Sichtbarkeitsfilter, sichere Invalidierung, Fehlerisolation, Test- und Textnachweise. |
| C10 CI- und Abnahmebelege | B-13 B-26 | Bestehende Regeln, nur tatsächlich gültige Ausnahmen, negatives Ergebnis bleibt sichtbar; keine eigenmächtige Toränderung. |
| C11 Produktziel und Umfang | B-28 B-29 IP-15 | Gültige E30-Entscheidungen und App-Ziele, keine unbewiesene Wettbewerbsbehauptung, keine vorgezogene Funktion. |
| C12 Planhygiene und Modellartefakt | IP-10 IP-16 | Korrekte Quellpfade, keine doppelte Swift-Implementierung, Manifest erst bei tatsächlich genehmigtem Modell, App-Repo als Vertrauensanker. |

## 3. Befundweise Gegenprüfung / Abweichungen
Alle 56 Original-IDs, ohne den Originalwortlaut zu duplizieren. Prioritäten bleiben laut Originalregister; P0 der Integrationsplan-Korrektur ist nicht gleich ein neuer P0-App-Fehler. Abweichungen ausdrücklich nachstehend.

| ID | Urteil | Quellenbezug und Konsequenz |
|---|---|---|
| B-01 | Q | A research/testsuite/master10k/expanded_test_coverage.json und validate_expanded_coverage.py:48, owner_expanded_candidate_pool.json; governance/roadmap.json. 477/1876/0 und 432 intake_only sowie 17 teilweise/36 geplant überprüft. Null ist erzwungener Registerstatus, nicht Messergebnis. Keine zugelassenen natürlichen Fotos belegt; Filterzahlen nicht unabhängig verifiziert. |
| B-02 | Q/T | A governance/REVIEWED_SAMPLE_PLAN.md:7-15; V/D automated_media_evidence.py:59-78,102-127. Positive Basis erforderlich; Validator ist kein Producer. Abwesenheit sämtlicher Producer nicht per Vollscan nachgewiesen; keine Zulassung ableiten. |
| B-03 | Q | A input_gate.py:26-29,60; privacy_review_authenticated.py:30-38,65-75; D automated_input_preflight.py:18-35. HMAC ist ein Integritätsbeleg, aber vom übergebenen Schlüssel abhängig; kein unabhängiger Vertrauensanker belegt. |
| B-04 | Q/T | A main.tf:35,171-194,223-224; install_telemetry.sh:40; worker_budget_guard.py:9,39-50. Runner-Stopp 06.01.2027 22:59 UTC, nicht nachgewiesenes Trial-/Abrechnungsende; IaC-Tag schaltet nichts automatisch ab. Sicherung unabhängig wiederherstellen, nicht erst am Stichtag. |
| B-05 | Q/T | A private_task_runner.py:17,41-54,62-104 und install_telemetry.sh:40-44. Gemeinsamer Account/Schlüsselpfad und Python-Ausführung; kein Nachweis echter Isolation, Launcher-Beleg nicht Terminal. Keine privaten Prozessdetails überprüft. |
| B-06 | Q/T | A mission_control_tailscale_prepare_v2.py:50,72; mission_control_install_v1.py:90-99. Overlay-Serve und lokale Host-/Origin-Prüfungen belegt; keine eigene Authentisierung belegt. Korrektur: no-inbound-IaC und Overlay sind nicht gleich öffentlicher Inbound-Port; aktuelle ACL/Exposition unbekannt. |
| B-07 | Q | A coverage_launch_gate.py:75-87. Dateihash allein belegt keine disjunkten Zeilen/Gruppen/Quellen; reuse muss gebunden werden. |
| B-08 | Q | A coverage_launch_gate.py:54-59. Beliebige Fingerprints ersetzen keine sachlich neue Methodenfamilie. |
| B-09 | Q | A research/testsuite/master10k/validate_expanded_coverage.py:43 vs governance/REVIEWED_SAMPLE_PLAN.md:2. 30k/2k harte Design-Validator-Grenzen widersprechen aufgabenbezogener Suffizienz, nicht automatisch ein Launch-Blocker. runner_30k_threshold_receipt.json:66 nennt SHA256 3cf9572f…, tatsächlicher SHA256 von autonomous_runner.py am Pin = 3e54ea2bcb0df433ba1fb98351634682df4c90a8f86e47d045ffbf3f3aba7dd0. Alte Receipt ist nicht aktuell; Controls nicht ausgeführt. |
| B-10 | Q/T | I docs/AI_PIPELINE.md:39-48: 0,9 explizit geschätzt und nicht real gemessen; übrige Kalibrierung nicht belegt. Nicht pauschal behaupten, es habe niemals eine Messung gegeben. Apple-Arm nativ, nicht per Linux-/Simulator-Ersatz. |
| B-11 | R/Q | A expanded_test_coverage.json und Validator:43-48: Breite und drei Runden dokumentiert; Machbarkeit bei unbekannten Laufzeiten/Kontingenten Hypothese, keine erwiesene Unmöglichkeit. Keine Streichung ohne E-2. |
| B-12 | Q | A research/testsuite/master10k/input_gate.py:48-50,93,102: video/pdf überspringen Bilddekodierung, reguläre Bilder via Pillow verify/load; V automated_input_preflight.py:36,49-54 lehnt video/pdf und Mehrbilddateien ab. Keine Format-/Paar-Abnahme aus bloßer Byteprüfung. Technische Decoder-/Fixture-Tests sind keine unabhängige Medienzulassung. |
| B-13 | Q/T | I .github/ui-report-only.json und .github/scripts/ui_evidence.py:397-425. Ausnahmen betreffen zwei Tests; bestehende sieben Tage und definierte Fehler. Korrektur: since enthält nach dokumentiertem Format Datum plus Kontext, kein Fehler allein deshalb; erlaubtes Report-only ist nicht automatisch falsch-grün. Ablauf und reale Runs nicht erneut geprüft. |
| B-14 | Q/T | I .github/workflows/codeql.yml (Swift-Core, App-Ausschluss); Originalregister-Suche nach Schreibschutz. Fehlende App-Abdeckung bestätigt, Abwesenheit jedes denkbaren statischen Guards nicht neu vollgescannt. Sample-/Demo-Ausnahmen erhalten. |
| B-15 | Q/T | I Sources/AlbumistCore/Execution/ChangeExecutor.swift:758,780 (Altplan-Guard fehlt); AppModel.swift:3620. Risiko plausibel, reale Erreichbarkeit/Schadensfall nicht bewiesen. |
| B-16 | Q/T | I SamplePhotos.swift create/delete und DemoLibrary.swift simulator create; Originalbefund B-16. Namens-/Datumszuordnung prüfen; keine Aussage über tatsächliche Löschung fremder Fotos. |
| B-17 | Q | I docs/PRODUCT_SPEC.md:53 vs docs/PRIVACY.md:238, Onboarding. Karten/iCloud/StoreKit und explizite Geocoder-Regel dokumentiert; keine Netzwerk-Runtimeprüfung. Texte angleichen ohne neue Datenfreigabe. |
| B-18 | Q/T | I .github/workflows/asc-feedback.yml. Verschlüsselung erfolgt nach temporärer Verarbeitung; öffentliches Vollfeedback blockiert. Aktuelle Environment-/Consent- und Löschpraxis nicht belegt. |
| B-19 | U | Rechte des historischen Audit-Tokens nicht mit anderem Connector reproduzierbar. E-11 minimaler Lesezugang empfohlen; keine Rechteänderung. |
| B-20 | U | Private Nachweise nicht geöffnet. Öffentlich dokumentierte Commit-/Hashreferenzen kein eigener Ausführungsbeleg. |
| B-21 | Q/T | I docs/KNOWN_LIMITATIONS.md:472-474,513-520. Reale Messungen der bezeichneten Größen fehlen; vorhandene dokumentierte iPhone-Nutzung nicht negieren. Kein neuer Gerätebefund. |
| B-22 | Q/T | A research/testsuite/coverage.json:634-635 und master10k/expanded_test_coverage.json:scope nennen die alte Traceability-/34-Stufen-Lücke explizit. Keine Aussage über nicht zugängliche historische Dokumente, keine vollständige Archivsuche. E-7. |
| B-23 | Q/T | A Git-Tree research/datasets: 135 Mediendateipfade, 135 Metadatensätze mit deklarierter Lizenz (inkl. batch-*.json und PlantVillage-Lizenz auf Batch-Ebene), 135 eindeutige Pfadzuordnungen. research/datasets/README.md:11,30-46 Rechte ausstehend. Kein Medienabruf/Sichtung, keine erneute rechtliche Primärquellenprüfung. Korrektur: nicht alle Metadaten liegen in */manifest.json, 41 liegen in git2000-Batchdateien. |
| B-24 | Q/T | A research/testsuite/master10k/owner_expanded_candidate_pool.json: items/eligibility, 390 pending, 40 Referenz/Komponente, 1 separate Gewichtsprüfung, 1 blockiert, 432 intake_only. expanded_test_coverage.json blockiert MobileCLIP2, MobileCLIP und IQA-PyTorch. model_weight_review_20261211.md:3-7: Torchvision-Gewichtsrechte ausstehend, auch vorhandene Pins sind keine Produktlizenz. Keine erneute rechtliche Primärquellenprüfung. |
| B-25 | Q | V research/testsuite/master10k/automated_input_preflight_test_receipt.json und automated_media_evidence_test_receipt.json enthalten Python 3.13.5, keine Pillow-Version. Claude-Reproduktion laut Audit; hier kein neuer Test. D M-16/RESUME kein Wiederaufbaubeweis. |
| B-26 | Q/T | I .github/ui-evidence-unreadable.json, erste Ausnahme 27.11., Regel 29.11. laut Audit. Fehlender expliziter Beleg bleibt, aber keine rückwirkend bewiesene Regelverletzung. |
| B-27 | Q | A governance/REVIEWED_SAMPLE_PLAN.md:7-15; Originalregister T05/T13 menschliche Kriterien. E-9 offen; striktes Mandat bis Entscheidung, keine eigene Ausnahme. |
| B-28 | R/U | Original Phase-A-Desk-Review. Wettbewerbsposition nicht empirisch nachgewiesen; keine erneute Markt-/Benutzerprüfung; keine manuelle Medienprüfung als Lösung. |
| B-29 | Q | I PRODUCT_SPEC.md vs DECISIONS.md:135,141,158 und TEST_PLAN.md. E30-Reiseprodukt führend, ältere Texte nicht neue Soll-Anforderungen; Abnahmelücken gezielt erfassen. |
| B-30 | Q/T | I VisionAnalyzer.swift:336,348,383-389; DeviceInfo und labelsVersion (Originalregister). Implizite Request-Revision, App-Schema und aktuelles OS sind nicht dasselbe wie belegte Modellidentität pro Ergebnis. |
| N-01 | Q/R | D RESUME_CURRENT.md:138,177-178, automated_gate_regression_v1.py:1,34. Commit 941eaadf6adbd5da1e56428c1bcabf3990731038 hat einen Parent 4996d09; alle 7 Datei-Blobs identisch mit V. Commit-API: 0 PRs, 0 Check-Runs, 0 Statusmeldungen; PR #4 offen, Head V, merged=false. Statusgrenze Entwicklung-only bestätigt. Ob Architekturmerge verboten war, Auslegung; kein CI-Verstoß bewiesen, historische Rulesets nicht rekonstruiert. E-12; kein rückwirkender Revert. |
| N-02 | R | D Offensivplan:33 und RESUME:135,162-180. Produktbezug variiert; T01–T14-Breite war autorisiert. Priorisierung FF1/FF2 empfehlen, nicht alte Arbeit pauschal entwerten. |
| N-03 | Q/R | D t12_generated_scene_cascade_v2.py:37-76,101-117; t03_t04_robustness_bundle_v1.py:26-28,81-82. Generator und Regeln eng gekoppelt; technische Messwerte innerhalb Fixtures legitim, keine unabhängige Rangfolge; absichtliches Tuning nicht bewiesen. |
| N-04 | Q | D oracle_offensive_dispatch_backup_v1.py:32-55,103-128: Caller-Booleans, explizit dispatch_authorized=False; negative Tests keine authentisierten Live-Beweise. |
| N-05 | Q/T | D ORACLE_RESEARCH_OFFENSIVE_20261213.md:23-24; oracle_offensive_dispatch_backup_v1.py:67-94. Sieben lokale Indexeinträge, offsite_backup=False, corpus_backup=False. Geplantes Jan-Fenster riskant; tatsächliches Trial-Ende unbekannt. |
| N-06 | Q/T | D automated_gate_regression_v1.py:26 irreführender Committext; t07_ocr_adaptive_recover_v2.py:194 Sperrkonvention. Duplikationszahl 95 laut Audit, nicht neu gezählt. Ein Publisher/Lease-Konzept empfehlen; keine Ausführung. |
| N-07 | T/R | D Offensivplan/RESUME und M-10/12/16. Nicht jeder Werkzeugkette ist ein Nutzer zugeordnet; 7/10 ohne Abnehmer nicht neu inventarisiert. Nur nachgewiesenen Bedarf ausbauen. |
| N-08 | T/U | D RESUME und M-22. „verified“/blocked sind administrative Stufen, keine unabhängige Erfolgsquote; privates Register nicht gelesen. |
| N-09 | Q/T | A private_task_runner.py:36-43 (Queue 32),64-69 (Journal 128). Delta nennt 97 verbraucht/3 offen: 31 theoretisch, 28 nach diesen Starts; kein aktueller Zähler. Keine weitere Breite vor belegter Recovery-Reserve. |
| IP-01 | Q | I TripPhotos.swift:19-24,87-89; KNOWN_LIMITATIONS.md:191-194; DECISIONS.md:158; TripFilmTests.swift:285-326. A70 nicht umkehren; lokale budgetierte Vorprüfung, E-15 offen; vorhandenes Veto/Atlas-Schutz nicht nachbauen. |
| IP-02 | Q | I FilmDirection.swift:4-25; PhotoPair.swift:221-259; FilmMeasurement.swift:3-11,92-101; TEST_PLAN.md:1067. Gebaute Regeln statt neuem Ranking. Korrektur: 30–60 % Fotopaare ist Vorschlag im Code, keine freigegebene Grenze; Display-Link-Ticks sind nicht tatsächliche MapKit-Bildrate. |
| IP-03 | Q/R | I CLAUDE.md:46-57, docs/DECISIONS.md:105, docs/TESTFLIGHT.md:1756-1770, testflight.yml:158-162,213-219. Release-Zuordnung und Restart-Gates verbindlich berücksichtigen; 1.0.1/1.1 als Vorschlag, E-17 nicht vorwegnehmen. |
| IP-04 | Q/R | I CLAUDE.md:112-118,136-175. Fuchs-/Aufgaben-/Prüfweg zwingend; ChatGPT beratend bis E-16. Abweichung: A70 je tatsächlicher Diff als Film- oder Analyseänderung klassifizieren; bei Analyse greift bestehendes Fable-Tor, nicht automatisch Opus. |
| IP-05 | Q | I FilmProofTests.swift:136-140, DemoAnalysis.swift:17-30, .github/workflows/mac-proof.yml:7-10. Simulator-Fixtures nicht native Vision. Wesentliche Präzisierung: mac-proof baut/läuft derzeit im Simulator, kein nativer macOS-Vision-Nachweis allein durch Workflowname. E-3: vorhandene autorisierte Strecke mit tatsächlich nativem Host-Test nachweisen oder iPhone. |
| IP-06 | Q | D N-09, A private_task_runner.py:64-69. Keine Oracle-Starts für App-Integration; Reserve und echter Journalstand für Research. |
| IP-07 | Q/R | A REVIEWED_SAMPLE_PLAN.md:7-15 vs I DECISIONS.md:158. Kein Aufweichen für Fuchs/Tester ohne E-9; technische nicht-visuelle Bedien-/Gerätemessung bleibt möglich. |
| IP-08 | Q | I SafetyBackup.swift keptValues; AlbumistStore.swift:629-632 (resultAssets), AppModel.swift:1279-1287, PRIVACY.md. Neue Signale aus Backup/Spotlight ausschließen, jeden neuen Lesepfad sichtbarkeitsprüfen, keine Vektoren für sensible/verborgene/entzogene Fotos. Bestehende Altgrenzen nicht als gelöst ausgeben. |
| IP-09 | Q/T | I AlbumistStore.swift (Invalidierung), AnalysisPipeline.swift (fünf Fehler), Similarity.swift (Dimension-precondition), Migrations.swift. Kandidatenfehler lokal isolieren, Versions-/Dimensions-/Endlichkeitsprüfung, kein neuer Schema-Pfad hinter Schalter, 100k technische Regression. Keine Umsetzung getestet. |
| IP-10 | R | P 0.7C und I Toolchain/Bundle-/App-Repo; Manifest erst bei echtem genehmigtem Modell, Bundle-/Build-Hash und Herkunft prüfen, kein paralleles Register. |
| IP-11 | Q/R | I DECISIONS.md:105, TEST_PLAN.md:1067, FilmMeasurement.swift:3-11,92-101. Messgrenzen E-10 vor Messung. Korrektur: bei drei Läufen keine belastbare p95 behaupten; Rohwerte/Median/Maximum oder ausreichend viele Stichproben. Simulator-Stress nicht Gerätedurchsatz, Testerbeleg nicht Hardwaremessung. |
| IP-12 | Q/T | I CLAUDE.md, TEST_PLAN.md und mac-proof.yml:7-10; App-Mac-Kontingent laut Audit fünf, aktuelle Zuteilung nicht geprüft. Research-Smoke kein nativer Benchmark; keine neue CI oder Swift-Doppelimplementierung. |
| IP-13 | R/Q | I DECISIONS.md:135,141,158; bestehende Reiseerkennung. Eigenständiges Ziel mit Szenario-Regression und Nutzerkorrekturen, keine neue Funktion ohne Freigabe. |
| IP-14 | Q/R | I TEST_PLAN.md:1067, DECISIONS.md:158 und App-Regeln Stufe B. Ruhige Fassung heute alter Film; no-net/Reduce Motion prüfen, nicht manuell sichten. 27.2 Simulatorprofile keine vorhandenen physischen Geräte. |
| IP-15 | Q/R | I docs/AI_PIPELINE.md, ROADMAP.md, DECISIONS.md:158. Kein eigenes Modell heute; bestehende Behauptungen und tatsächlicher Code müssen bei genehmigtem Modell geändert werden. „Belege verstehen“ später; I4 zurückstellen als Empfehlung, nicht Scope-Entscheidung. |
| IP-16 | Q | P historische Abschnitte vs I DATA_MODEL.md bis Z.71, .github/workflows/ci.yml, DECISIONS.md:105. Alte Abschnitte nicht normativ, FF1/FF2 klar von Release-F1/F2 trennen. |
| IP-17 | Q | I VisionAnalyzer.swift:348-353, FactsAssembler.swift und PreviewPicker.swift. Fehler der optionalen Utility-/Ästhetikabfrage kann bei sonstiger Analyse ein gewöhnliches Foto ergeben. Auftreten unbekannt; Status separat erfassen, E-15-Rückfall nicht vorwegnehmen. |

## 4. Delta-Maßnahmen: historischer Ausführungsstatus, kein Auftrag
Kanonische Originaltabelle [22_massnahmenstatus.csv](https://github.com/fuxinger/Albumist-Research/blob/c99a8a0d76d5bcd2ff366b4277aa6ebe0f46557e/governance/audit/claude_20261213/audit-delta-1/22_massnahmenstatus.csv). Alle 25 IDs einmal, ohne private Referenzen/Resultatdaten zu kopieren. „Eigenangabe“ ist keine unabhängige Prüfung. Neue Ausführungen nicht behauptet.

| ID | Maßnahme / höchster belegter oder berichteter Stand | Zuordnung |
|---|---|---|
| M-01 | Entwicklungs-Vorabtor: vom Claude-Auditor technisch lokal reproduziert, keine wissenschaftliche Freigabe; kein neuer ChatGPT-Lauf | C02/C08 |
| M-02 | Mannheim-OCR-Erweiterung: Entwicklung, Ausführung laut Eigenangabe | C01/C05 |
| M-03 | Adaptive OCR-Wegwahl: v1 Fehler, v2 Entwicklung laut Eigenangabe; teilweise statisch geprüft | C05 |
| M-04 | Live-OCR-Kaskade: Laufzeit/Parität Eigenangabe, teilweise Codeprüfung | C05 |
| M-05 | Unabhängige Referenzkandidaten: Metadaten/Vorprüfung laut Eigenangabe, keine Zulassung | C01/C05 |
| M-06 | OCR-Protokoll: geplant, kein belegtes versiegeltes Ausführungsmanifest | C02 |
| M-07 | Berliner Struktur-Audit: v1 blockiert, v2 kein Archiv, v3 am Delta-Pin offen; spätere Stände nicht aus privaten Belegen übernommen | C01 |
| M-08 | Oracle-Offensivplan: Dokument, teilweise Ausführung berichtet, keine Recovery | C03 |
| M-09 | Software-Inventur: Eigenangabe | C05 |
| M-10 | ARM-Toolchains: teilweise ausgeführt laut Eigenangabe, kein Produktnachweis | C05 |
| M-11 | Generierte Laufzeit-/ONNX-Kontrollen: Eigenangabe, kein realer Medienbenchmark | C05 |
| M-12 | Toolchain-Erweiterung: teilweise laut Eigenangabe, Abnehmer offen | C05 |
| M-13 | SQLite-Zwischenspeicher/Wiederanlauf: Kandidat, generierte Kontrollen laut Eigenangabe, nicht reproduziert | C04 |
| M-14 | Worker-Abgleich: Eigenangabe, kein vollständiges Inventar | C04 |
| M-15 | Routing/Index-Sicherung: Kandidat, lokale Kontrollen laut Eigenangabe, kein Offsite-Restore | C02/C03 |
| M-16 | Paketmanifest: Eigenangabe; Wiederaufbau ungetestet | C03 |
| M-17 | T12 generierte Clips: Eigenangabe, Teilrechnung/Codeprüfung, keine unabhängige Validierung | C02 |
| M-18 | T03/T04 generierter Vergleich: Eigenangabe, Arithmetik plausibel, Softwarekontrolle | C02 |
| M-19 | T03/T04 Robustheitspaket: implementiert, am Delta-Pin offen | C02 |
| M-20 | T02 Metadatenbindung: implementiert, am Delta-Pin offen, keine positive Datenschutzbasis | C01 |
| M-21 | Queue-Archivpflege: Eigenangabe, nicht unabhängig prüfbar | C03/C04 |
| M-22 | Belegregister: Eigenangabe, nicht unabhängig prüfbar | C04 |
| M-23 | Audit-Handoff-Dokumente: vorhanden, kein Ausführungsnachweis | C08 |
| M-24 | Weitere Rechenquellen: Beobachtung laut Eigenangabe, aktuelle Verfügbarkeit/Quoten unbekannt | C05 |
| M-25 | Belegindex: Existenz laut Eigenangabe, keine Lesefreigabe/Verifikation hier | C04 |

## 5. Entscheidungen für Fuchs — keine Entscheidung getroffen
E-3, E-9, E-10, E-15 bis E-17 blockieren betroffene Integrationspfade. Alle übrigen Entscheidungen bleiben für den Gesamtmasterplan erhalten. Empfehlung ist keine Freigabe.

| ID | Entscheidung | Empfehlung |
|---|---|---|
| E-1 | Datenschutzweg natürliche Fotos | Positiver Quellen-/Einwilligungs-/zulässiger Transformationsnachweis je Aufgabe; bis dahin blockiert. Keine privaten Daten oder manuelle Sichtung. |
| E-2 | Forschungsfragen, Stopps, T03/T12 und Matrix | FF1 Reisen und FF2 Vision sowie P0/P1 vor weiterer Breite; Restinventar vollständig erhalten, keine Streichung ohne Entscheidung. |
| E-3 | Native Apple-Vision-Laufzeit | Vorhandene autorisierte Apple-Strecke mit tatsächlich nativem Host-Prozess nachweisen, sonst iPhone; mac-proof im jetzigen Zustand nur Simulator. Keine neue CI oder Kosten. |
| E-4 | Ziel nach Oracle und Sicherung | Frühe unabhängige Sicherung/Rücklese nur zulässiger Artefakte und bestätigtes kostenloses Ziel; tatsächliche Trial-/Billing-Daten separat autorisiert klären, kein Shutdown durch diesen Plan. |
| E-5 | Vertrauensanker | Eigentümerautorisierter unabhängiger Schlüsselhalter, getrennte Worker-/Publisher-Rechte; keine Schlüsselübergabe im Chat oder Git. |
| E-6 | Belegindex/Lesefreigaben | Nur freigegebene datensparsame Aggregat-/Hashbelege, keine pauschale Freigabe privater Daten. |
| E-7 | Altregister | Gepinnte Originale bereitstellen oder begründet als abgelöst kennzeichnen; keine Rekonstruktion aus Vermutungen. |
| E-8 | Tailscale | Minimal nötige ACL, andernfalls nach Freigabe entfernen; aktuelle Exposition erst belegen. |
| E-9 | T05/T13, Geltung keine manuelle Prüfung | Strikte Vorgabe für alle beibehalten; objektive technische Bedien-/Gerätemessung und zulässige unabhängige Labels; keine eigene Mediatheksichtung, Tester-/Fuchs-Ausnahme nicht unterstellen; emotionale Wirkung ohne zulässigen Beleg offen. |
| E-10 | Geräte und Grenzwerte | Verfügbare reale Geräte/OS, Protokoll und Margen vor Messung verbindlich festlegen; bestehende F-Gates unangetastet, keine erfundenen Grenzwerte. |
| E-11 | Audit-Zugriff | Nur erforderliche Leserechte, keine zusätzlichen administrativen Rechte. |
| E-12 | Toränderung während Audit, main-Schutz/CI | Prospektiv klare Änderungsfreigabe und PR-Referenz; kein rückwirkender Revert, keine neue CI bis ausdrücklicher Freigabe. |
| E-13 | Recovery-Ziel, Umfang, Startreserve | Starts für Inventar/Export/Wiederaufbau zuerst reservieren, unabhängigen Restore möglichst bis 20.12. anstreben (Empfehlung, keine Fristfreigabe); nur zulässige Daten. |
| E-14 | Restliche Testzeit | FF1/FF2 und Blocker priorisieren; jeder Auftrag nennt Frage, Evidence-Gate und Umgebung, bisheriger Umfang nicht eigenmächtig reduziert. |
| E-15 | A70 bei Zeitbudget-/Utility-Ausfall | Heutige Reihenfolge gewöhnlich vor nicht analysiert als bevorzugter Rückfall nach lokaler gezielter Prüfung, niemals erkannte Dokumente/Screenshots; nicht als sicher deklarieren, Ausfälle aggregiert zählen. Strikter Ausschluss reduziert Risiko, kann aber leere/fehlende Fotos bewirken. Rückfall erst nach Entscheidung. |
| E-16 | Rolle ChatGPT App | Bis zur Entscheidung Beratung/Research, Aufträge weiterhin Fuchs, App-Tore unverändert. Spätere Team-/Agenten-/Rechteoptionen erst mit Original-Claude bewerten. |
| E-17 | Forschungsänderungen vor 1.0 | Freeze erhalten; 1.0 nur bereits freigegebene Arbeit, Forschung-Regel-/Schwellenkandidaten frühestens 1.0.1, Modelle/Schema frühestens 1.1 als Empfehlung. Kein Merge hinter Schalter ohne Entscheidung. |

## 6. Eigene Synthese und nächster Schritt
Die Audits machen eine klare Zweiteilung nötig: (a) vorhandenes Reiseprodukt und dessen freigegebene Regeln mit bestehenden App-Tests sauber fertigstellen; (b) Forschung methodisch absichern, produktnahe Fragen priorisieren und erst nach unabhängigen Belegen und Freigabe kleinste sinnvolle Kandidaten integrieren. Gemeinsame Abhängigkeiten über C01–C12 statt paralleler Doppelarbeit. Die spätere Kooperationsplanung und Systemanschlusspläne sind nicht Bestandteil des gepinnten Audits; nicht als geprüft ausgeben. Kein neuer Runner, keine autonome Kommunikation behaupten. Die ursprünglichen Audits bleiben unverändert. Erst IP-01/IP-02, danach P1 und restliche Planpflege im bestehenden APP_INTEGRATION_MASTERPLAN.md. Danach Fuchs' Entscheidungen und ausdrückliche Freigabe abwarten; keine Master-Übergabe vorwegnehmen. Dieser Abgleich allein autorisiert weder Tests noch Ausführung, Merge, Gerätezugriff, Datenverarbeitung oder Release.

## 7. Abschluss der Dokumentkorrekturen / Integritätsnachweis
- P0: [5af1350](https://github.com/fuxinger/Albumist-Research/commit/5af135067a3e705529dbbf8e90d7108ca5663db7), IP-01/02 zuerst separat.
- P1/P2/P3: [3906ee8](https://github.com/fuxinger/Albumist-Research/commit/3906ee89b66320c503df688b73146091b1a24d85), danach [265781b](https://github.com/fuxinger/Albumist-Research/commit/265781b05f8240a50f60c3fc82f02311d1d941c6) mit exakter K0–K7-Terminologie, N0–N4 und Kandidaten-Stopp. [Verifizierte Planrevision 4b](https://github.com/fuxinger/Albumist-Research/blob/265781b05f8240a50f60c3fc82f02311d1d941c6/governance/APP_INTEGRATION_MASTERPLAN.md).
- Nachträge B-09/12/22/23/24/25/N-01: tatsächliche Runner-Hash-Diskrepanz, Decodergrenze, Altregisterlücke, 135/135 Metadatensatz-Zuordnungen ohne Medienzugriff, Rechte-Statuszählung, Receipt-Runtime-Lücke, 7/7 Blobgleichheit und Commit-API/PR #4 lesend nachgeprüft. D research/datasets/INDEPENDENT_REFERENCE_CANDIDATES_20261213.md bestätigt nur Kandidaten-Metadaten, keine Zulassung.
- Keine Entscheidungen getroffen, keine Master-Übergabe, kein Start, keine App- oder Infrastrukturanpassung. Die übrigen in Abschnitt 3 als teilweise/nicht prüfbar markierten Belege sind nicht vollständig unabhängig bestätigt; keine Freigabe auf Grundlage dieser Teilbelege. Der Benutzer erhält die Entscheidungsvorlage und kann über Freigabe und etwaige weitere gezielte Quellenprüfung entscheiden.

**Git-Topologie geprüft:** c99a8a0 (alle 64 Auditdateien) und der erste Konsolidierungscommit 9f73725 haben denselben Parent f9a570c; der Auditcommit liegt separat vom aktuellen Research-main. Die Berichte wurden nicht nach main übernommen, nicht verändert und nicht gelöscht; alle Dokumentlinks zeigen deshalb ausdrücklich auf c99a8a0. Keine Zusammenführung ohne Freigabe. Die vorgenommenen Commits ändern ausschließlich dieses Konsolidierungsdokument und den vorhandenen Integrationsplan.
