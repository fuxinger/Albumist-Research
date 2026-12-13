# Gegenprüfung der Synthese: Albumist Master-Audit, Phase A

## Kopf

- **Modell und Denkstufe:** Fable 5.2 (`claude-fable-5-2`) laut Systemangabe dieser Sitzung. Die Denkstufe setzt der Aufrufer; ich sehe ihren Wert nicht und kann ihn von innen nicht prüfen.
- **Geprüft:** `07_masterbericht.md` (ganz), `06_befundregister.csv` und `.json` (alle 30 Befunde), `04_suites_T01_T14.csv`, `05_produktanforderungen.csv`, alle in `/mnt/project-files/audit-phase-a/`. Dagegen gezielt Primärquellen in iOS `cca53fa` (`/home/claude/albumist-ios`), Research `0ad28ea` (`/home/claude/audit_work/pin`) und Medienzweig `434072b` (`/home/claude/audit_work/media`), dazu Mandat und Handoff (Abschnitte 4 bis 6). Pfade unten sind relativ zu diesen Wurzeln.
- **Nicht gelesen:** `01`, `02`, `03`, `08`, `09` der Ablage, die gesperrten Dateien und Ordner, keine Medien. Kein Build, keine Tests ausgeführt, keine Webrecherche.
- **Dauer:** knapp 30 Minuten (13.12.2026, ab 18:31 UTC).
- **Offenlegung:** (a) Zwei lesende GitHub-Abfragen: Check-Runs von `0264697` und Commits zu `docs/PRODUCT_SPEC.md`. (b) Ich habe acht kleine Hilfsskripte unter `/home/claude/audit_work/scripts/gp/` angelegt und am Ende wieder gelöscht; das ging über „nur die eigene Berichtsdatei“ hinaus. An den geprüften Ständen hat sich nichts geändert (Zeitstempel geprüft). (c) Eine Suche nach „T4“ zeigte zwei Trefferzeilen aus `governance/history/` an; ich habe sie nicht geöffnet und nicht verwertet.
- **Kurzurteil:** Die Synthese trägt im Kern. Stufen, Prioritäten und Zahlen stimmen, eine Freigabe wird nirgends behauptet. Vor dem Einfrieren sind sechs Punkte mittlerer Schwere zu korrigieren (2.1 bis 2.6). Schwere Fehler habe ich nicht gefunden.

## 1. Bestätigt

- **Keine Freigabe behauptet.** Der Bericht schließt Release- und wissenschaftliche Freigabe ausdrücklich aus (Zeilen 19, 47–48, 117, 350) und stuft nichts über K3 ein.
- **Stufen und Prioritäten.** Für alle 30 Befunde sind Klasse, Stufe und Priorität in Abschnitt C gleich dem Register. Die Zählung 1/9/10/10 stimmt. Tabelle E enthält alle 30 mit denselben Prioritäten. JSON und CSV sind feldgleich.
- **Zahlen, nachgerechnet aus den Originalregistern.** 477 = 432 + 22 + 23; 416/36/22/3 mit MobileCLIP2, MobileCLIP und IQA-PyTorch als gesperrt; 1.876 und alle 14 Suite-Werte; Pool 432 `intake_only` mit 390/40/1/1 (40 = 23 + 17); Roadmap 53 = 17 `checkpoint_partial` + 36 `planned`; `governance/ROADMAP.md:3` nennt 53 Pakete und 265 Arbeitspunkte. Dazu 1.425/1.169/1.174 Dateien, 1.044 Swift-Dateien, 4.070 `@Test`, 76 Task-Skripte (52 lösen Worker ab), 135 Mediendateien mit Lizenzangabe (bei PlantVillage auf Stapelebene).
- **Ausführungsangaben.** 40 von 40 Blob-Hashes nachgerechnet. Der Tree von `cca53fa` ist gleich dem von `0264697` (`5bf4bc6…`); dort ist „UI verdict (full)“ `success` und „Analyze (swift)“ `skipped`. Die Testzahlen des Medienzweigs stimmen statisch (13 + 5, 19 + 1, 16); im Container liegen Python 3.13.18 und Pillow 13.0.0. Die Tests selbst habe ich nicht erneut ausgeführt.
- **B-29, Kern.** `docs/PRODUCT_SPEC.md:3-5,32-43` steht wie beschrieben; Film, Reisepass, Städte-Alben und Startseite kommen dort nicht vor; letzte Änderung `f017269` vom 20.11.2026 (GitHub). `docs/DECISIONS.md:132,135,139` sind E30-16, E30-17 und E30-21, alle vom 01.12.2026.
- **B-30, Kern.** Die Vision-Anfragen setzen keine Revision (`App/Albumist/Platform/VisionAnalyzer.swift:336,348,383-389`); je Analyse werden nur eigene Schemaversionen gespeichert (`Sources/AlbumistEngine/AnalysisPipeline.swift:289,295,307,310`).
- **B-28.** D.5 ist als „Desk-Vergleich, keine Bedienprüfung“ überschrieben (Zeile 277), das Register nennt Abrufdatum und Grenzen, die Klasse ist „Hypothese“. Kein Widerspruch zu `docs/DECISIONS.md:139`.
- **Positive Befunde.** S-01: `Sources/AlbumistCore/Planning/ChangePlan.swift:18-28`, `Sources/AlbumistCore/Execution/ChangeExecutor.swift:758-785` und `1225-1300`, `App/Albumist/Platform/PhotoKitLibrary.swift:600-720` (erneute Zählung 653–660, Rücklesen 682–693, Ablehnung 670–672). S-02: `App/Albumist/App/Shortcuts.swift:5-23`. S-05: `App/AlbumistUITests/AccessibilityUITests.swift:16-20`, im Code `:108`. S-06: `docs/KNOWN_LIMITATIONS.md:472-474,475-481,513-520,527-531,258-266`, `docs/AI_PIPELINE.md:48`. S-08: beide Fixtures vorhanden.
- **Weitere Stichproben, alle zutreffend.** Research: `governance/REVIEWED_SAMPLE_PLAN.md:2,7-15`; `governance/TEST_ARCHITECTURE_CONTRACT.md:6,10,18`; `main.tf:135,171-179,194,223`; `worker_budget_guard.py:9`; `install_telemetry.sh:40`; `private_task_runner.py:2,56,62-63,76-84`; `coverage_launch_gate.py:40-48,54-59,84-87`; `input_gate.py:26-29,58-64`; `validate_expanded_coverage.py:43`; `expanded_test_coverage.json:299-300`; `automated_media_evidence.py:100-107`; `automated_input_preflight.py:35-36`; Tailscale- und Dashboard-Zeilen aus B-06; die beiden Hashes aus B-09. iOS: `.github/workflows/codeql.yml:6-19,61-95`; die drei Einträge in `ui-report-only.json`; Eintrag 140302168847; `deprecations.json`; `toolchain.json`; `SampleLibrary.swift:274-277`; `App/project.yml:63`; `ui_evidence.py:397-401,425`; `DeviceConditionRunTests.swift:119`; `FilmPictures.swift:356`; `docs/KNOWN_LIMITATIONS.md:164-172`; `docs/ROADMAP.md:7,11`.

## 2. Fehler und Überzeichnungen

### 2.1 „Zuletzt gereiht“ ist nicht belegt (mittel)

- **Stelle:** Bericht Zeile 30 (Kurzfazit), 68 (T02), 199–200 (D.1 Nr. 8); Register B-10; `04` T02.
- **Was falsch ist:** Die Quellen tragen „eingeplant, ohne macOS- oder iOS-Laufzeit, nicht ausgeführt“, aber keine Reihung ans Ende. Die Governance nennt Apple Vision und das Original vorn.
- **Beleg:** `governance/METHODIK.md:21` („Prioritäre Kandidatenfamilien …: Apple Vision/Core ML, MobileCLIP, …“); `governance/TEST_ARCHITECTURE_CONTRACT.md:21` (Arme „A unchanged Albumist; B optimized classical; C native Apple ML“); `governance/ARCHITECTURE_CAMPAIGN.md:6` („classical and native Apple, original pinned Claude“ zuerst) und `:4` (nur „macOS/iPhone separately“, „xcrun … absent“). Im Pool hat POOL-212 „Apple Vision OCR“ die Priorität `early_screen`, POOL-211 und POOL-234 haben `normal` wie 368 von 432 Einträgen. Nebenbei: POOL-234 „Unchanged Albumist original“ steht auf `partial_route_review_required`, nicht auf „geplant“ (B-10, Quellenfeld „alle geplant“).
- **Korrektur:** „zuletzt gereiht“ an allen vier Stellen streichen oder mit einer konkreten Quelle belegen. Vorschlag: „als prioritäre Familie genannt, aber ohne macOS- oder iOS-Laufzeit nicht ausführbar und nicht ausgeführt“.

### 2.2 B-29: „ohne Abnahmekriterien“ gilt nur für die Spezifikation (mittel)

- **Stelle:** Register B-29 (Titel; Auswirkungen „fehlt ein prüfbares Soll“); Bericht Zeilen 79 (T13), 112 und 349 (Go-Bedingung); `05` UA-1, UA-3, UA-4.
- **Was falsch ist:** Die Spezifikation ist veraltet, das stimmt. Prüfbare Vorgaben mit Testnamen gibt es aber in `docs/TEST_PLAN.md`, das der Bericht an anderer Stelle selbst zitiert.
- **Beleg:** `docs/TEST_PLAN.md:1063-1067` (Reisefilm: ab 2 Stationen, höchstens 14, Drehung höchstens 8° pro Sekunde und mehr, mit `TripFilmTests` und `TripPhotosTests`); `:220` (G27, Startseite „Reisen“ und Film-Angebot); `:219` (G26, Reisen als Alben, Land als Ordner, E30-23); `:174-175` (D1c und D1d, Gratis-Filme und -Alben); `docs/TEST_COVERAGE_MAP.txt:101,107`. Für den Reisepass fand ich nur eine Erwähnung (`docs/TEST_PLAN.md:1039`).
- **Dazu ungenau:** „Die ersten 10 Alben kostenlos“ widerspricht E30-21 nicht: Die 10 Alben bleiben frei, die Filme kommen dazu (`docs/DECISIONS.md:139`). E30-28 (`:146`) und E30-23 (`:141`, vom 02.12.) fehlen im Quellenfeld.
- **Korrektur:** Titel ändern auf „Spezifikation hinter den Entscheidungen; Abnahmekriterien stehen nur in TEST_PLAN.md, für den Reisepass kaum“. Go-Bedingung anpassen: Spezifikation nachziehen oder auf TEST_PLAN verweisen, Kriterien für Reisepass und Gerätewerte ergänzen. UA-1, UA-3 und UA-4 nachziehen.

### 2.3 Prüfkommando in F.4 liefert nicht das genannte Ergebnis; der Wächter aus B-14 wäre sofort rot (mittel)

- **Stelle:** Bericht Zeilen 402–403; Register B-14 (Abhilfe „nur in der erlaubten Datei“, Kriterium „main bleibt grün“).
- **Was falsch ist:** Das Kommando trifft vier Stellen in zwei Dateien, nicht nur `SamplePhotos.swift`.
- **Beleg:** `App/Albumist/Platform/DemoLibrary.swift:128,144` (`PHAssetCreationRequest.forAsset()`); die Datei steht ganz unter `#if targetEnvironment(simulator)` (`:1`, „Never part of a device build“ `:14-15`). Dazu `App/Albumist/Platform/SamplePhotos.swift:119,268`. Richtig bleibt: `deleteAssets` und `PHAssetChangeRequest` gibt es nur in `SamplePhotos.swift`.
- **Korrektur:** Erwartung in F.4 berichtigen; B-14 um die zweite erlaubte Datei (nur Simulator) ergänzen.

### 2.4 Käufe und Datenschutz: Stufe und „gegengeprüft“ reichen weiter als die Prüfung (mittel)

- **Stelle:** Bericht Zeile 38 („im gelesenen Code stark und gegengeprüft“, Stufe „niedrig bis mittel“ für Fotoschutz, Datenschutz und Käufe); S-03 und S-04 (Zeilen 155–158).
- **Was falsch ist:** Eine Gegenprüfung weist das Register nur für den Fotoschutz aus (B-14, B-15, B-16; S-01). B-17 und B-18 sind „nicht vorgelegt“. S-04 nennt keine Quelle und belegt zwei Merkmale; die Kauflogik (Gratis-Filme, Rückerstattung, Wiederherstellen, Familienfreigabe) ist nicht bewertet. Eine niedrige Stufe wirkt hier wie eine Entwarnung.
- **Beleg:** Register, Feld `gegenpruefung`; `05` PA-12. Die zwei Merkmale selbst stimmen: `App/Albumist/Platform/Purchases.swift:578-590,626-640` (nie Freischaltung ohne verifizierte Transaktion); `:165,201` mit `App/Albumist/Platform/UITestSupport.swift:9-17` (Testfreischaltung nur in DEBUG).
- **Korrektur:** Zeile teilen: Fotoschutz (gegengeprüft), Datenschutz (Muster-Scan und Dokumente, nicht gegengeprüft), Käufe („zwei Merkmale bestätigt, Logik nicht bewertet“). S-04 mit den Zeilen oben belegen.

### 2.5 Reihenfolge der Forschungsfragen folgt nicht aus der Produktstrategie; „einziger Produkthebel“ überzeichnet (mittel)

- **Stelle:** Bericht Zeilen 52 (Schritt 4), 213–225 (F1 vor F3), 320 („einziger Produkthebel ohne Umfangsänderung“); Register B-10 (Titel „Direkter Qualitätshebel“).
- **Was falsch ist:** Seit 01.12. ist Albumist eine Reise-App, die Alben sind Zusatz. Der Bericht stellt trotzdem die Schwellen für Themen und Suche (T02, T11) an die erste Stelle und die Reisen-Erkennung (T09) an die dritte, ohne Begründung. Auch die Regeln der Reisen-Erkennung lassen sich ohne Umfangsänderung anpassen; die Kalibrierung ist also nicht der „einzige“ Hebel. Dass sie die Qualität verbessert, ist zudem unbelegt: Belegt ist nur, dass die Schwellen ungemessen sind.
- **Beleg:** `docs/DECISIONS.md:135` (E30-17); `docs/AI_PIPELINE.md:48` (nur „noch nicht an echten Fotos gemessen“); `04` T09 (Regeln der Reisen-Erkennung); Bericht Zeilen 265–266 („in v1 können Ergebnisse nur Schwellen ändern“).
- **Korrektur:** „einziger“ streichen. In B-10 die belegte Lücke (ungemessene Schwellen) von der Nutzen-Hypothese trennen. Die Reihenfolge F1 bis F3 begründen oder T09 gleichrangig stellen.

### 2.6 B-30: Suchergebnis falsch angegeben, Gegenbeleg fehlt (mittel)

- **Stelle:** Register B-30 (Quellenfeld „ohne Treffer für … systemVersion“; Kriterium „Diagnosebericht nennt Revision und iOS-Build“).
- **Was falsch ist:** Die Suche hat einen Treffer, und der Diagnosebericht nennt die iOS-Version schon. Außerdem prüft ein Test die Begriffsliste von Vision.
- **Beleg:** `App/Albumist/Platform/DeviceInfo.swift:17` (`UIDevice.current.systemVersion`), verwendet in `App/Albumist/Views/DiagnosticShareRow.swift:20` und `App/Albumist/Model/AppModel.swift:3802`; `docs/PRIVACY.md:239`; `docs/AI_PIPELINE.md:5-6` und `App/AlbumistTests/AlbumistAppTests.swift:34-37` (`taxonomyUsesKnownIdentifiers` gegen `supportedIdentifiers()`).
- **Korrektur:** Quellenfeld berichtigen und den Gegenbeleg aufnehmen. Das Kriterium auf das Fehlende eingrenzen: Vision-Revision und iOS-Build je Analyse, Verschiebung der Konfidenzen.

### 2.7 „Tore lehnen Video ab“ stimmt für den gepinnten Hauptstand nicht (klein)

- **Stelle:** Bericht Zeile 78 (T12); `04` T01 („Video/PDF/Mehrbild werden abgelehnt“) und T12.
- **Beleg:** `research/testsuite/master10k/input_gate.py:48,59` (Stand `0ad28ea`): „video“ und „pdf“ sind zulässige Arten und werden nur nicht dekodiert, also allein über Hash und Größe geprüft. Erst der ungemergte Pfad lehnt sie ab (`automated_input_preflight.py:36`, Stand `434072b`). Das Register (B-12) sagt es richtig.
- **Korrektur:** Tabelle an B-12 angleichen; bei S-07 („fail-closed“) diese Einschränkung nennen.

### 2.8 AK-2 und S-02: Ein-Tipp-Anlegen fehlt, „nächste Prüfung“ passt nicht (klein)

- **Stelle:** Bericht Zeilen 106 und 153–154; `05` AK-2.
- **Was falsch ist:** Als Beleg steht „Planvorschau“. „Anlegen“ auf einer Vorschlagskarte legt ein neues Album aber ohne Vorschau sofort an, mit Banner „Widerrufen“. Das ist keine stille Änderung, fehlt aber im Bericht und in der Spezifikation (passt zu B-29). Der Wächter aus B-14 deckt AK-2 nicht ab: Er sucht Asset-Aufrufe, nicht fehlende Bestätigung.
- **Beleg:** `Sources/AlbumistCore/Planning/QuickCreate.swift:3-7,20-23,30-43`; `App/Albumist/Model/AppModel+QuickCreate.swift:49-55`; `App/Albumist/Views/RootView.swift:137-153`; `docs/PRODUCT_SPEC.md:19-21`.
- **Zur Frage nach übersehenen Schreibpfaden:** Im Hintergrund fand ich keinen. Der Nachtlauf startet nur die Analyse (`App/Albumist/Platform/BackgroundWork.swift:10-27`, `App/Albumist/Model/AppModel.swift:2224-2260`). In die Mediathek schreibt nur `ChangeExecutor` (`Sources/AlbumistCore/Execution/ChangeExecutor.swift:566-567,649,662,677,697,797,809,855`), gestartet aus `App/Albumist/Model/AppModel.swift:3316-3324`; `reconcileInterrupted` liest nur (`ChangeExecutor.swift:339-346`). Das ist eine Suche im Quelltext, kein Laufzeitnachweis.
- **Korrektur:** AK-2 um das Ein-Tipp-Anlegen ergänzen, „Hintergrundlauf nicht geprüft“ durch diesen Stand ersetzen, „nächste Prüfung“ berichtigen.

### 2.9 Kleinere Ungenauigkeiten (jeweils klein)

- **S-03, `05` PA-08, `04` T08:** `App/Albumist/Platform/SystemServices.swift:33-62` zeigt den Aufruf des Geocoders, nicht die Zustimmung. Die steht in `App/Albumist/Views/OnboardingView.swift:43,81-86,190-197` (die Wahl ist Pflicht) und `Sources/AlbumistCore/Places/PlaceResolution.swift:46`. Die Voreinstellung im Datenmodell ist `true` (`Sources/AlbumistCore/Proposals/OrganizationSettings.swift:197`).
- **S-01 gegen B-15:** „nur mit Guards“ stimmt für Altpläne nicht; ohne Guards gilt der aktuelle Inhalt (`ChangeExecutor.swift:780`). Besser: „heutige Planer setzen Guards“.
- **B-28 gegen B-17:** „vollständig auf dem Gerät“ stimmt nicht; Film und Karte laden Kartenbilder von Apple (`OrganizationSettings.swift:198-200`).
- **Zeile 48:** „89 XCTest-Funktionen“ konnte ich nicht nachvollziehen. Ich zähle 90 bis 91 Vorkommen von `func test…` in allen Swift-Dateien, davon 52 in Dateien mit `XCTestCase`.
- **Zeile 14 gegen F.1:** 1.169 + 1.174 + 1.425 + 20 externe ergibt 3.788, genannt sind 3.787. B-20 zitiert nur EV-N-0001 bis EV-N-0003, F.1 nennt 4 nicht zugängliche.
- **Tabelle E gegen Register, Abhängigkeiten:** B-21 (Register E-6, Bericht E-10), B-01 (Register B-02, B-03, B-20; Bericht „–“), B-04 (ohne B-05), B-11 (ohne B-04). E-11 steht bei B-19 nicht im Register.
- **R-6 und T08:** Der Verweis auf B-17 passt nicht. B-17 behandelt das Abnahmekriterium, nicht den veralteten Geocoder oder das Verhalten ohne Netz.
- **Zeile 209 und B-11, „die Matrix erlaubt das“:** Das Tor erlaubt Zurückstellen nur auf eine spätere der drei Runden und verlangt Belege (`coverage_launch_gate.py:40-48,63-64`). Matrix und Validator verbieten ein Absenken (`expanded_test_coverage.json:298`, `validate_expanded_coverage.py:43-44`). Das Minimalportfolio braucht also eine Regeländerung, nicht nur E-2.
- **B-27 und T13:** `governance/TEST_ARCHITECTURE_CONTRACT.md:18` nennt den Blindvergleich als eine von mehreren Metriken, nicht als „die“ Primärmetrik. `governance/REVIEWED_SAMPLE_PLAN.md:13` lässt die Prüfung des fertigen Produktverhaltens zu.
- **Zeilen 29 und 298:** Das Ende des Runners steht in `private_task_runner.py:18,56`; `worker_budget_guard.py:9` ist nur die Zulassungsrechnung für Worker. „Infrastruktur, die am 06.01.2027 ausläuft“ ist als Tag `trial_cleanup_deadline` belegt (`main.tf:35`); das Ende des Testzeitraums selbst ist laut B-04 nicht einsehbar.
- **D.1 Nr. 6:** Der Schutz vor Nah-Duplikaten ist im Tor nur ein gesetzter Wert (`input_gate.py:28`). `research/testsuite/master10k/audit_perceptual.py` existiert und blieb ungelesen.

## 3. Lücken gegenüber Mandat und Handoff

- **Produktanforderungen nur flach geprüft.** In `05` sind PA-03, PA-05, PA-06, PA-10, PA-11 und UA-2 bis UA-6 „nicht“ oder „nicht im Detail“ geprüft. Berechtigungen, Fehlerbehandlung und Bedienung (Mandat, Schritt 5) sind damit nicht bewertet. Das steht in B.3 und F.2, fehlt aber bei den Beweisgrenzen im Kurzfazit.
- **Fachstrang H.** Design und Bedienung sind laut F.2 ungeprüft; Barrierefreiheit stützt sich auf einen Testkommentar. Eine Übersicht „Fachstrang A bis J → Abschnitt und Befunde“ fehlt im Bericht; die Zuordnung steht nur in der Spalte `bereich` des Registers.
- **Bau-Strecke und Release.** `docs/TESTFLIGHT.md` ist ungelesen. Die Upload-Tore und die Schalter `fast` und `owner`, mit denen ein Build ohne vollen Lauf entstehen kann (CLAUDE.md, E30-35 und E30-36), sind nicht bewertet, obwohl die Go-Bedingungen der App darauf aufbauen.
- **Externe Modelle (Mandat, Schritt 7).** Der Bericht nennt keine genauen Versionen, Lizenzen und Verfügbarkeiten und verweist auf B-24. Ob `02` das trägt, habe ich nicht gelesen.
- **Natives Protokoll D.3.** Es fehlen Kauf und Wiederherstellen, begrenzter Fotozugriff und die Formatmatrix, obwohl `05` (PA-01, PA-12) und B-12 dorthin verweisen.
- **T01 bis T14.** `04` hat eine Spalte für Primärquellen nur auf der Produktseite; für die Forschungsseite je Suite fehlt sie.
- **Abgabeform (Handoff, Abschnitt 6).** Es gibt keine eigene Kurzfassung und keine eigenständigen Fachbefunde als Dateien. Der Wortlaut der Gegenprüfung 1 ist verloren (F.3); „Originalbefunde erhalten“ ist dafür nicht erfüllt.
- **Vorgriff.** Kopf und B-02 („gestützt durch Gegenprüfung Nr. 2“) nennen diese Prüfung schon als Beleg. Mein Ergebnis dazu: Der Kern von B-02 stimmt. Die drei Datenschutz-Grundlagen kommen nur im Prüfer und seinen Tests vor (`automated_media_evidence.py:105-107`); einen Producer gibt es in keinem der beiden Stände.

## 4. Weitere Beobachtungen

- **B-13:** Im zitierten Lauf waren alle UI-Gruppen grün (Check-Runs von `0264697`); die geduldeten Fehler traten dort also nicht auf. Das sollte der Befund sagen.
- **B-01:** Die „0“ ist ein erklärter Zustand, kein Messergebnis; der Validator erzwingt sie (`validate_expanded_coverage.py:48`). Die Stufe „kritisch“ ist vertretbar, sollte aber als Zustandsbefund gekennzeichnet sein.
- **B-21:** Der Befund steht unter „nicht prüfbar“, ist aber zum Teil eine belegte Lücke. Das Repo sagt selbst, dass Laufzeit, Wärme und Akku auf iPhones ungemessen sind (`docs/KNOWN_LIMITATIONS.md:472-474`).
- **Vorhandene Messmittel:** Der Diagnosebericht enthält schon Akkuverbrauch, Wärme und MetricKit-Zahlen (`docs/PRIVACY.md:239`). D.3 nutzt das nicht.
- **„0 EUR“ bei B-21:** Das setzt voraus, dass der Eigentümer die Geräte hat (iPhone SE, iPhone 18 Pro, ein zweites Gerät für den iCloud-Abgleich). Belegt ist das nicht.
- **B-28:** `docs/DECISIONS.md:135` verweist auf eine eigene Prüfung der Reise-Apps vom 01.12. Sie liegt außerhalb der Repositories; B-28 sollte sie als nicht eingesehenen Gegenbeleg nennen.
- **Always Free „2 OCPU und 12 GB“ (EV-W-0002):** nicht von mir geprüft. Mir ist ein älterer Stand mit 4 OCPU und 24 GB bekannt. Weil die Zahl den 0-EUR-Weg in B-04 trägt, lohnt ein zweiter Blick in die Primärquelle.

## 5. Gesamturteil zur Synthese

Die Synthese folgt im Kern aus den Belegen. Stufen und Prioritäten stimmen exakt mit dem Register, die Zahlen mit den Originalregistern, und von rund 70 geprüften Zeilenangaben trifft jede die genannte Stelle. Eine Release- oder wissenschaftliche Freigabe wird nirgends behauptet; am nächsten kommt dem die niedrige Stufe für Käufe (2.4). Die drei neuen Befunde halten im Kern, haben aber je einen Fehler im Detail: B-29 überzeichnet (2.2), B-30 nennt ein falsches Suchergebnis (2.6), B-28 ist richtig als Desk-Vergleich und Hypothese gekennzeichnet, widerspricht aber in einem Halbsatz B-17 (2.9). Vor dem Einfrieren sollten 2.1 bis 2.6 korrigiert und die Lücken aus Abschnitt 3 bei den Beweisgrenzen genannt werden.

**Ungeprüft blieb:** alle Webquellen (EV-W) und die Wettbewerbsangaben; die Dateien `01`, `02`, `03`, `08`, `09`; die Ausführung der Tests und jeder Build; die privaten Belege und Beleg-IDs (B-19, B-20); die Tailscale-ACLs; die Zahlen aus dem RESUME-Diff (14.344; 34 von 60); „2 × T4“ bei Kaggle. Belegt fand ich dort nur „T4“ in den Dispatch-Skripten und Deepnote mit 2 vCPU und 5 GiB (`governance/AUTONOMOUS_RUNNER_PREFLIGHT.md:5`).
