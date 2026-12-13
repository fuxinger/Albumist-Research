# 31 Gegenprüfung App-Integrationsplan: Architektur, KI-Integration, Datenschutz, Infrastruktur, Teststrecke (Wortlaut)

- Prüfer: unabhängiger Unter-Agent (nur lesend), Modell laut Laufzeitangabe „Fable 5.2“ (`claude-fable-5-2`); Denkstufe vom Auftraggeber gesetzt (im Agenten selbst nicht verifizierbar, laut Auftrag max).
- Beginn: 2026-12-13T20:32:52Z. Ende: 2026-12-13T20:51Z (Uhr des Containers).
- Prüfgegenstand: `governance/APP_INTEGRATION_MASTERPLAN.md` @ `fuxinger/albumist-research` `04ad56ada0549ba70ca8b2e43c29b5b92bb9cd8c`, Blob `b3d4d09b929c60fa2eabbd832edad8593046dd43` (lokal nachgerechnet: `git rev-parse 04ad56a:governance/APP_INTEGRATION_MASTERPLAN.md` = `b3d4d09b…`). Zeilenangaben „Plan Z. n“ beziehen sich auf die Kopie `00_plan_04ad56a_kopie.md` (188 Zeilen).
- iOS-App: `/home/claude/albumist-ios` @ `cca53fa7dd995fa752735da4bbf5031a0b49564a` (= main, `git rev-parse HEAD` bestätigt).
- Forschung: Git-Objekte `04ad56a`, `c8d1e70`, `0ad28ea` in `/home/claude/Albumist-Research`.
- Arbeitsweise: nur Lesen von Code, Workflows, Dokumenten; keine Läufe, keine Medien geöffnet; Netz nur vier lesende `gh api`-Aufrufe (GET) auf die beiden Repos (Sichtbarkeit, Kopf von Research-`main`, Vergleich `04ad56a…50fa621`).

Status: abgeschlossen. 27 Befunde (GA-01 bis GA-27); die Reihenfolge nach Risiko steht vor dem Abschnitt „Ungeprüft geblieben“. Kein neuer P0-Befund im geprüften Bereich; die P0-Blocker aus Phase A (B-01, B-02) gelten unverändert.

Kürzel: iOS = `fuxinger/albumist-ios` @ `cca53fa`; Plan = Kopie `00_plan_04ad56a_kopie.md`; T = Tatsache (am Code gelesen), H = Hypothese.

## Prüfpunkt 1: Abschnitt 0.2, AI-02 bis AI-06

Vorab, Zitatprüfung (alle am Stand `cca53fa` gelesen): AI-02 `Sources/AlbumistMap/TripPhotos.swift:87-89` stimmt (`static let filmRanks: [PreviewRank] = [.photo, .unknown]`), `docs/KNOWN_LIMITATIONS.md:191-194` stimmt. AI-03 `docs/PRIVACY.md:27-35` stimmt. AI-04 `Sources/AlbumistCore/Analysis/AnalysisContracts.swift:166-245` stimmt (der Merge `addingLabels` reicht bis :249), `App/Albumist/Platform/VisionAnalyzer.swift:329-353` stimmt. AI-05 `Sources/AlbumistStore/AlbumistStore.swift:125-145` stimmt (Löschzeile :142), `Sources/AlbumistCore/Similarity/Similarity.swift:8-28` stimmt; `docs/DATA_MODEL.md#L52-L79` zeigt über das Dateiende hinaus (die Datei hat 71 Zeilen; v6 :52-66, v7 :67-70, „nur vorwärts“ :71). AI-06 `Sources/AlbumistEngine/AnalysisPipeline.swift:1285-1381` stimmt. Kein Zitat ist inhaltlich falsch.

### GA-01 — AI-02 ist kein Forschungs-Integrationsrisiko, sondern eine schon entschiedene und getestete Produktregel; die Abhilfe des Plans ändert A70 ohne Eigentümerentscheidung
- Stelle: Plan 0.2 AI-02 (Z. 20), 0.7 D (Z. 99).
- Art: Widerspruch (zu einer bestehenden Entscheidung) und bessere Alternative; Schwere im Plan zu hoch angesetzt.
- Beleg (T): iOS `Tests/AlbumistMapTests/TripFilmTests.swift:285-290` zitiert Fuchs 4.12.2026, E30-42: „Erkannte Bildschirmfotos und Dokumente grundsätzlich nicht automatisch im Film zeigen. Noch nicht analysierte Fotos möglichst gezielt lokal auf Eignung prüfen.“ Der Test `theFilmShowsNoScreenshotOrDocument` verlangt ausdrücklich, dass ein noch nicht angesehenes Foto nach den angesehenen im Film steht (`:306`, `:311`, `:314`: `photos.film == ["dom", "neu"]`). `docs/KNOWN_LIMITATIONS.md:191-194`: „…damit eine frisch gefundene Reise Fotos hat (A70) … Ziel: solche Fotos vor dem Film gezielt auf dem iPhone prüfen (Fuchs 4.12.2026, E30-42, „möglichst“)“. Favoriten überstimmen den Rang schon heute nicht: `TripPhotos.swift:119-124` vergleicht zuerst den Rang, erst dann den Favoriten; Test `TripFilmTests.swift:313-314` („a favourite screenshot does not change that“). Bildschirmfotos ohne Analyse sind nie `.unknown` (`Sources/AlbumistCore/Proposals/PreviewPicker.swift:54-55` → `.sensitive`). Für Bilder, die das iPhone verlassen können, gilt bereits die strengere Regel: `.unknown` „never in the shared atlas image“ (`PreviewPicker.swift:12-14`). Einen Film-Export gibt es am Stand nicht (`docs/DECISIONS.md:158`, E30-42 Punkt 11: „Videoexport … später“; Teilen-Stellen: `App/Albumist/Views/Atlas.swift:368`, `:807`, `PlanReceiptView.swift:74`, `DiagnosticShareRow.swift:12`, `PhotoViewer/PhotoShare.swift:75`, keine im Film).
- Tatsache/Hypothese: T. H ist nur die Häufigkeit des Falls auf echten Mediatheken (nicht messbar ohne Gerät).
- Auswirkung: (a) „unbekannt … nicht als sicher behandeln; … Station/Foto auslassen oder neutrale Fotogeschichte“ würde A70 umkehren (frische Reise ohne Fotos) und den vorhandenen Test rot machen; das ist eine Produktentscheidung, keine Planfestlegung. (b) Die Einstufung „P0-Integrationsrisiko“ koppelt eine reine App-Lücke an die Forschung, obwohl kein Forschungsergebnis und kein Modell nötig ist. (c) Es verlässt nichts das Gerät: Sichtbarkeitsrisiko beim Herzeigen, kein Datenabfluss.
- Priorität: P1 (Bildschirm-Film, heutiger Stand); P0 nur als Invariante für jeden künftigen Export- oder Teilen-Weg des Films (A94).
- Korrektur am Plan (Wortlaut): „AI-02: Bestehende Eigentümerregel A70/E30-42 (KNOWN_LIMITATIONS:191-194; Test `theFilmShowsNoScreenshotOrDocument`). Kein Forschungspaket. Kleinste Abhilfe ohne neues Modell: Vor dem Start eines Films analysiert die App die höchstens k besten Kandidaten je Station, die noch `.unknown` sind, über den vorhandenen Weg `ContentAnalyzing.analyzeContent` (lokale Vorschau, kein Netz, `VisionAnalyzer.swift:329-354`) mit festem Zeitbudget und speichert das Ergebnis über den vorhandenen Speicherweg (Art `content`). Ob ein nach Ablauf des Budgets weiter unbekanntes Foto gezeigt wird (heute: ja, nach den angesehenen), entscheidet Fuchs; bis dahin gilt A70 unverändert. Harte Invariante für jeden Weg, der Filmbilder aus der App bringt (A94, Teilen-Bilder mit Fotos): `.unknown` nie, wie beim geteilten Atlas-Bild.“
- Abnahmekriterium: Linux-Kerntest: Kandidatenliste je Station, Budget abgelaufen, Lesefehler (`failedAttempts`), Pause, Zugriff entzogen; der bestehende Test bleibt grün oder wird mit der Eigentümerentscheidung geändert. Für den Exportweg ein Kerntest „kein `.unknown` in der Exportauswahl“. Im Diagnosebericht eine Zahl „Filme mit mindestens einem ungesehenen Foto“ (zählt nur, keine Inhalte).
- Offen/Eigentümer: Bleibt `.unknown` nach abgelaufenem Budget im Bildschirm-Film (A70) oder nicht? Gehört die vorgezogene Prüfung zu 1.0 (sie ist Teil von E30-42) oder zu 1.1?

### GA-02 — AI-04 benennt die Signalzustände richtig, übersieht aber den heutigen konkreten Fall: „analysiert“ kann „Dokumentsignal nie erhoben“ heißen und zählt dann als gewöhnliches Foto
- Stelle: Plan 0.2 AI-04 (Z. 22), 0.5 Nr. 3 (Z. 48), 0.7 C `unknown_semantics` (Z. 93).
- Art: Lücke (konkreter Regressionsfall fehlt).
- Beleg (T): `FactsAssembler.swift:125` `looksLikeDocument: content?.isDocumentLike ?? false`, `:127` `contentKnown: content.map { $0.failedAttempts == nil } ?? false`. `AnalysisContracts.swift:262-268`: `isDocumentLike` = `looksLikeDocument` oder `isUtility == true` oder ein Dokument-Label ab 0,5. `VisionAnalyzer.swift:351-353` setzt `looksLikeDocument` nie (bleibt `false`); `isUtility` kommt aus `try? await CalculateImageAestheticsScoresRequest()` (`:348`, bei Fehler `nil`); Labels gibt es nur, solange „Themen“ oder „Dokumente“ an ist (`AnalysisPipeline.swift:1188-1189` `classify: labels != nil`, `:517-519`). `PreviewPicker.swift:61-64`: ist `contentKnown` wahr und nichts spricht für ein Dokument, gilt `.photo`. `AnalysisContracts.swift:183-187`: ältere gespeicherte Ergebnisse haben `aestheticsScore`/`isUtility` = `nil` und „stay valid“.
- Tatsache/Hypothese: T für den Codepfad; H für die Häufigkeit (Standard ist beides an: `OrganizationSettings.swift:30`).
- Auswirkung: Ein abfotografiertes Papier, analysiert bei abgeschalteten Bereichen „Themen“ und „Dokumente“ oder mit fehlgeschlagener Ästhetik-Anfrage, ist für Film, Titelbilder und Vorschau ein gewöhnliches Foto. Das ist genau die „stille Umdeutung“ (nicht angefordert → gültig negativ), die AI-04 für neue Signale verhindern will; sie besteht schon im Schutzpfad.
- Priorität: P1.
- Korrektur am Plan: „I0 nimmt als ersten Signalzustands-Fall den bestehenden Schutzpfad auf: Für `PreviewRank` zählt ein Foto nur dann als `.photo`, wenn das Dokumentsignal tatsächlich erhoben wurde (Labels angefordert oder `isUtility != nil`); sonst `.unknown`. Kein neues Schemafeld nötig: ableitbar aus `labels_version`, `labels.isEmpty` und `isUtility`.“
- Abnahmekriterium: Kerntests in `Tests/AlbumistCoreTests` (PreviewRank) und `Tests/AlbumistEngineTests` (FactsAssembler): (1) Ergebnis ohne Labels und `isUtility == nil` → `.unknown`; (2) ohne Labels, `isUtility == false` → `.photo`; (3) Altbestand ohne beide Felder → `.unknown`; dazu die Zahl betroffener Fotos im Diagnosebericht.
- Offen/Eigentümer: Verhaltensänderung an Vorschau und Film (mehr Fotos „unbekannt“) ist Stufe A/B nach `CLAUDE.md`; Entwurf und Zweitprüfung nötig.

### GA-03 — AI-03: das „unmittelbare Zugriffsgate“ ist für Bildpixel unnötig und für abgeleitete Daten nicht konkret; Spotlight liegt außerhalb der App-Datenbank
- Stelle: Plan 0.2 AI-03 (Z. 21), AI-02 letzter Halbsatz „Autorisierungsstatus beim Laden … erneut prüfen“ (Z. 20).
- Art: Lücke / teils unnötig.
- Beleg (T): `docs/PRIVACY.md:31-33`: „…die Fotos selbst gibt iOS nur heraus, wenn sie freigegeben sind“; `docs/KNOWN_LIMITATIONS.md:210-212`: lädt kein Foto einer Station, zeigt der Film eine dunkle Fläche mit Ortsnamen. Beiseitelegen geschieht nur im Inventarschritt eines Laufs: `AnalysisPipeline.swift:1089` (`store.setAside(notIn:)`), `AlbumistStore.swift:199-204`. Der Lauf selbst prüft den Zugriff je Stapel (`AnalysisPipeline.swift:1292`). Spotlight erhält Vorschlagstitel und Länder mit Fotozahl als `IndexedEntity` (`App/Albumist/App/AppEntities.swift:6-27`, `:51-60`), also in den Systemindex.
- Tatsache/Hypothese: T.
- Auswirkung: Für Pixel erzwingt iOS die Freigabe; eine zweite Prüfung „beim Laden“ bringt nichts. Offen sind allein abgeleitete Daten (Titel, Ortsnamen, Zahlen, Suchtreffer, künftig Vektoren und Modelltexte). Dafür nennt der Plan weder Auslöser noch Ort. Ein neuer Index, der nicht über `Self.inView` filtert (`AlbumistStore.swift:600`), erbt die Lücke nicht nur, er vergrößert sie (semantische Treffer auf nicht freigegebene Fotos).
- Priorität: P1.
- Korrektur am Plan: „AI-03: Jede neue Leseabfrage auf abgeleitete Daten läuft über den vorhandenen Filter `out_of_view = 0` (`AlbumistStore.inView`); ein eigener Vektorspeicher bekommt denselben Filter oder liegt als Art in `analysis_results`. Zusätzlich für neue Projektionen: ändert sich `PHPhotoLibrary.authorizationStatus` gegenüber dem beim letzten Inventar gespeicherten Stand (`runAccess`, `AnalysisPipeline.swift:1048`), blendet die neue Projektion aus, bis ein Inventar gelaufen ist. Spotlight: neue Signale werden nicht in `IndexedEntity` oder `CSSearchableItem` geschrieben, solange es kein Entfernen bei Zugriffsänderung gibt.“
- Abnahmekriterium: Store-Test: neue Abfrage liefert kein beiseitegelegtes Foto; Engine-Test: Zugriff von voll auf ausgewählt ohne Lauf → neue Projektion leer; ein Regeltest (grep in `.github/scripts`), dass kein neuer Typ `IndexedEntity` ohne Eintrag in `docs/PRIVACY.md` dazukommt.
- Offen/Eigentümer: Soll die bestehende Lücke (Zahlen, Suche, Spotlight bis zum nächsten Lauf) in 1.0 geschlossen werden? Der Plan sagt nur „gezielt bewerten“.

### GA-04 — AI-05: „atomare Invalidierung“ ohne die drei fest verdrahteten Stellen; ein Dimensionsfehler ist heute ein Absturz
- Stelle: Plan 0.2 AI-05 (Z. 23), 0.3 (Z. 29), hist. 5.1 (Z. 168).
- Art: Lücke.
- Beleg (T): Arten sind an drei Stellen namentlich verdrahtet: `AlbumistStore.swift:142` (`kind IN ('content', 'text', 'labels')` bei geändertem Bild), `:1207` (`resetAnalysis` löscht eine feste Tabellenliste), `Migrations.swift:59-66` (nur `analysis_results` hat `ON DELETE CASCADE` auf `assets`). `Similarity.swift:18`: `precondition(values.count == other.values.count, …)` bricht den Prozess auch im Release-Build ab; `:24-28` `mean` läuft bei kürzerem Vektor über das Feldende (Absturz), bei längerem schneidet es still ab; `:10-13` normalisiert einen Nullvektor nicht und prüft keine NaN. Ergebnisse werden als JSON gespeichert (`AlbumistStore.swift:373` `try json(value)`).
- Tatsache/Hypothese: T.
- Auswirkung: Ein Vektor falscher Länge (Modellwechsel, alter Bestand, Rückfall) ist kein Qualitäts-, sondern ein Absturzrisiko („schwer“ nach `CLAUDE.md`). Eine neue Art oder Tabelle bleibt nach Bildbearbeitung, „Analyse neu aufbauen“ und Löschung stehen, wenn sie nicht in alle drei Stellen eingetragen wird.
- Priorität: P1 (vor jedem Kandidaten mit Vektoren).
- Korrektur am Plan: „Vor dem ersten Vektor-Kandidaten: (1) Vektoren nur als eigene Art in `analysis_results` (erbt Kaskade und `inView`) oder als Tabelle mit `REFERENCES assets(id) ON DELETE CASCADE`; (2) die Artliste in `upsertAssets` und die Tabellenliste in `resetAnalysis` kommen aus einer gemeinsamen Konstante, ein Test schlägt fehl, wenn eine gespeicherte Art dort fehlt; (3) Vergleichsfunktionen für Vektoren werfen oder liefern `nil` statt `precondition`; Vektoren tragen Raumkennung und Dimension, geprüft beim Lesen; (4) Speicherung binär (BLOB, float16 oder float32), nicht als JSON-Zahlenfeld.“
- Abnahmekriterium: Store-Tests: Bild geändert → jede Art weg; `resetAnalysis` → jede abgeleitete Tabelle leer; Foto gelöscht → nichts verwaist. Kerntest: zwei Vektoren verschiedener Länge → kein Absturz, Ergebnis „nicht vergleichbar“. Lasttest (`LoadTests`) mit 100.000 Vektoren: Datenbankgröße und Lesezeit als `LOAD_`-Zeilen.
- Offen: keine Eigentümerfrage; technische Vorbedingung.

### GA-05 — AI-06 und 0.3: „Adapter über ContentAnalyzing“ unterschlägt, dass der Vertrag Felder führt, die niemand füllt, und dass ein Modellwechsel heute nur über eine einzige ganzzahlige Version läuft
- Stelle: Plan 0.2 AI-06 (Z. 24), 0.3 (Z. 29), 0.5 Nr. 3 (Z. 48).
- Art: Lücke / Widerspruch im Plan („Rollback über Featurepfad“ gegen „Ergebnisgeneration atomar konsistent“).
- Beleg (T): `AnalysisPipeline.swift:1188-1193` fordert immer `featurePrint: true`; `VisionAnalyzer.swift:329-354` wertet `request.featurePrint`, `detectFaces`, `detectAnimals` nicht aus. `AnalysisPipeline.swift:289` `contentVersion = 1`, `:295` `labelsVersion = 1`, `:307` `textVersion = 2`; „erledigt“ ist `assets.analysis_version >= version` (`AlbumistStore.swift:378-381`, `:398`). Eine Angabe, welches Modell ein Ergebnis erzeugt hat, gibt es nicht (Phase A, B-30).
- Tatsache/Hypothese: T.
- Auswirkung: (a) Schaltet ein Schalter einen Kandidaten ein, muss entweder `contentVersion` steigen (dann wird die ganze Mediathek neu angesehen; im Simulator rund 8 Stunden für 50.000 Fotos, `ui-stress.yml:63-64`) oder es entstehen gemischte Bestände ohne Herkunft. (b) Beim Abschalten bleiben Kandidaten-Ergebnisse unter derselben Art `content` liegen und fließen weiter in Regeln und Suche: Der „Rückfall über den Funktionspfad“ ist dann kein Rückfall der Ergebnisse. Der Plan fordert beides, sagt aber nicht wie.
- Priorität: P1.
- Korrektur am Plan: „Kandidaten schreiben nie in die Art `content`. Jeder Kandidat hat eine eigene Art (`cand.<id>.<generation>`) mit eigener Versionsspalte bzw. eigenem Versionswert; die bestehenden Verbraucher lesen sie nur bei eingeschaltetem Schalter. Abschalten = Art nicht mehr lesen; Aufräumen = `removeResults(kind:)` (vorhanden, `AlbumistStore.swift:431-438`) in Stapeln. Damit sind Rückfall und Generation ohne Schema-Rückmigration konsistent, und `contentVersion` bleibt unberührt. „Erledigt“ für einen Kandidaten ist das Vorhandensein seiner Zeile (Abfrage vorhanden: `AlbumistStore.swift:631`), Fehlversuche stehen als eigene Art nach dem Muster `LabelAttempts` (`AnalysisContracts.swift:271-286`); eine neue Spalte wie `labels_version` (Migration v5) ist dafür nicht nötig.“
- Abnahmekriterium: Engine-Test: Schalter an → Lauf → Schalter aus: `currentFacts()` ist bytegleich mit dem Stand vor dem Einschalten; kein Foto wird wegen des Kandidaten neu im Schritt „Bildinhalte“ gezählt.
- Offen: Name und Ort des Schalters (siehe GA-08).

## Prüfpunkt 2: Architektur 0.3 und Übergabevertrag 0.5 / 0.7 C

### GA-06 — Das Kandidatenmanifest hat keinen Vertrauensanker; der richtige Anker ist das App-Repo, nicht Research
- Stelle: Plan 0.7 C (Z. 93), 0.7 B4 „vertrauenswürdige Hashquelle“ (Z. 84), 0.5 Nr. 1 (Z. 46).
- Art: Lücke (Fortschreibung von Phase A, B-03).
- Beleg (T): Der Plan selbst: „SHA-Pins sind Identität, keine alleinige Vertrauens- oder Lizenzfreigabe“ (Z. 93), nennt aber kein Verfahren. Research-`main` nimmt Direkt-Pushes ohne Prüflauf an: `git log c8d1e70..04ad56a` zeigt drei Commits, die nur diesen Plan ändern, ohne PR; `gh api …/compare/04ad56a…50fa621`: drei weitere Commits bis 20:25 UTC. Einziger Research-Workflow mit Rechenlauf: `.github/workflows/research-model-smoke.yml@04ad56a:2-3` (nur `workflow_dispatch`), `:25` (`cost_checked` ist ein selbst gesetzter Schalter). Im App-Repo dagegen sind Merge-Tor und Regelprüfungen vorhanden (`ci.yml:54-57` „App rules and strings“, `ui.yml:1177` „UI verdict (full)“, Ruleset laut `CLAUDE.md`).
- Tatsache/Hypothese: T.
- Auswirkung: Ein Manifest in Research kann jeder Schreibende (auch der privilegierte Task-Kanal, B-05) nachträglich ändern; `state`, `scientific_review_ref` und Messwerte sind selbst erklärt. „Vertrauenswürdige Hashquelle“ ist damit undefiniert.
- Priorität: P1.
- Korrektur am Plan: „Verbindlich ist die Kopie des Manifests im App-PR (`docs/candidates/<id>/manifest.json`), nicht die Datei in Research. Der App-PR enthält: Manifest, JSON-Schema-Prüfung als Skript-Test im vorhandenen Job ‚App rules and strings‘, SHA-256 jedes Modellartefakts als Konstante im Code mit Prüfung beim Bau, und die Zeile in `docs/DECISIONS.md` mit der E-Nummer der Freigabe (`owner_decision_ref`). Research liefert nur den Vorschlag. Eine Änderung am Manifest nach dem Merge ist ein neuer App-PR.“
- Abnahmekriterium: Skript-Test mit grünem und rotem Fall (fehlendes Pflichtfeld, falscher Hash, `evidence_level` unter der für den Zustand verlangten Stufe); Bau scheitert bei abweichendem Artefakt-Hash.
- Offen/Eigentümer: Freigabeweg (Karte von Fuchs) für `owner_decision_ref`.

### GA-07 — Im Manifest fehlen acht Feldgruppen, ohne die die Abnahme nicht prüfbar ist
- Stelle: Plan 0.7 C (Z. 93-95).
- Art: Lücke.
- Beleg (T, soweit Code): Nachweisstufe: Phase A B-01 und Delta N-08 („verified“ = Eigenrücklesung), N-03 (generierte Daten sind kein Methodenvergleich); das Feld `state` hat keine definierte Wertemenge. Schalter: vorhandenes Muster `Sources/AlbumistMap/FilmEdition.swift:25-44` (Standard „today“, unbekannt = Standard, in den `UserDefaults`). Geräte: Mindestversion iOS 26 (`Package.swift:13`), Simulatoren iPhone 17e, iPhone 18 Pro, iPhone SE 3 (`.github/toolchain.json`). Hintergrund: `AnalysisContracts.swift:317-320` („no access to the graphics hardware in the background“); Hintergrundaufgaben ohne GPU-Anforderung (`App/Albumist/Platform/BackgroundWork.swift:37-39`, `ContinuedAnalysis.swift:164`). Kein Core ML im Repo (`grep -rl "import CoreML\|MLModel" App Sources` leer). Vorschau rund 512 px (`docs/AI_PIPELINE.md:17-18`).
- Tatsache/Hypothese: T; H: Auf dem Simulator steht die Neural Engine nicht zur Verfügung (Apple-Angabe prüfen, im Repo nicht belegt).
- Auswirkung: Ohne diese Felder lassen sich „GO“ und „Rückfall“ nicht prüfen, und Forschungswerte aus voller Auflösung sind auf die 512-px-Vorschau der App nicht übertragbar.
- Priorität: P1.
- Korrektur am Plan (Felder ergänzen): (1) `evidence_level` je Messwert aus {geplant, implementiert, ausgeführt, technisch verifiziert (unabhängig nachgerechnet), wissenschaftlich validiert} und `data_kind` aus {synthetisch, generiert, öffentlich natürlich, freigegeben privat}; ein Wert unter „technisch verifiziert“ oder aus generierten Daten begründet kein GO. (2) `feature_flag`: Name, Standard „aus“, Speicherort, Sichtbarkeit (nie für Tester ohne Freigabe), nach dem Muster `FilmSwitch`. (3) `device_classes[]` mit Chip, RAM, iOS-Build, „gemessen ja/nein“; nicht gemessene Klassen bleiben auf dem Originalpfad. (4) `min_os` und `model_min_deployment` (≤ iOS 26), `tested_os_builds[]`. (5) `bundle_delta_bytes` (gepackt und entpackt), `peak_footprint_mb` je Klasse, `load_ms`, `compute_units`, `precision` (fp16/fp32, Quantisierung), `converter_version`. (6) `background_ok` (läuft ohne Grafikhardware). (7) `input_contract`: längste Kante und Skalierung wie die lokale Vorschau der App, Farbraum, Dekodierer; Forschungswerte müssen auf vorschaugleichen Eingaben gemessen sein. (8) `stored_kinds[]` mit Sichtbarkeit, Löschung, „nicht im Backup“, „nicht in Spotlight“; `attribution_text` und `training_data_provenance` für die Lizenzseite.
- Abnahmekriterium: Schema im App-Repo; Skript-Test lehnt ein Manifest ohne diese Felder ab; für (7) ein Research-Nachweis „Messung auf 512-px-Eingaben“ mit Befehl.
- Offen: Wertebereiche der Gerätebudgets erst nach Messung (GA-12).

### GA-08 — „Featureflag standardmäßig Originalpfad“: das Muster existiert schon; der Plan benennt es nicht und lässt den zweiten Analyzer-Schalter für UI-Läufe aus
- Stelle: Plan 0.5 Nr. 6 (Z. 51), 0.7 B4/B6 (Z. 84, 86).
- Art: bessere Alternative (Vorhandenes nutzen).
- Beleg (T): `FilmEdition.swift:3-5`, `:25-44`; `App/Albumist/Model/FilmSwitchStore.swift`, `App/Albumist/Views/FilmSwitchSection.swift`; Test `Tests/AlbumistCoreTests/FilmSwitchSourceTests.swift`. Der Analyzer wird an genau einer Stelle gesetzt: `App/Albumist/Model/AppModel.swift:855` (`analyzer: UITestSupport.analyzer(VisionAnalyzer())`). In UI-Läufen ersetzt `UITestSupport.analyzer` Vision für die Demo-Mediathek durch feste Ergebnisse (`Sources/AlbumistCore/Analysis/DemoAnalysis.swift:17-30`).
- Tatsache/Hypothese: T.
- Auswirkung: Ein zweiter, anders gebauter Schalter wäre unnötig; und ein Kandidat, der hinter `UITestSupport.analyzer` hängt, wird in keinem UI-Lauf der Demo-Mediathek ausgeführt.
- Priorität: P2.
- Korrektur am Plan: „Der Kandidatenschalter folgt dem Muster `FilmSwitch` (Wert in den `UserDefaults`, unbekannt = Original, Quelltext-Test, nie für Tester sichtbar). Einhängepunkt ist `AppModel.swift:855`: ein zusammengesetzter Analyzer, der Vision immer ausführt und den Kandidaten zusätzlich. UI-Gruppen prüfen damit Bedienung und Ablauf, nicht die Modellausgabe.“
- Abnahmekriterium: Quelltext-Test wie `FilmSwitchSourceTests`; App-Test: Schalter aus → kein Aufruf des Kandidaten (Zähler im Fake).
- Offen/Eigentümer: Wer den Schalter sehen darf (bisher nur Fuchs; Tester nie ohne Freigabe).

### GA-09 — „pro unterstütztem Geräteprofil“ ist mit den vorhandenen Geräten nicht erfüllbar; der Plan sagt nicht, was dann gilt
- Stelle: Plan 0.3 (Z. 31), 0.5 Nr. 4 (Z. 49), 0.7 A TestFlight (Z. 72).
- Art: Lücke.
- Beleg (T): `CLAUDE.md` („bis zu den 10–20 Testern Fuchs am iPhone“); `docs/KNOWN_LIMITATIONS.md:472-474` laut Phase A B-21 („Nicht auf echten Geräten getestet“); Messmittel vorhanden: `App/Albumist/Platform/BatteryLog.swift:119`, `BackgroundRunLog.swift:68-75`, `EnergyMetricsSubscriber.swift:52`, `Map/World/Film/FilmMemory.swift:3-12`; `docs/PRIVACY.md:239`.
- Tatsache/Hypothese: T; welche iPhones iOS 26 trägt, ist im Repo nicht belegt (Annahme: bis zu Geräten mit deutlich weniger RAM als das iPhone 18 Pro).
- Auswirkung: Mit einem einzigen Messgerät wäre jedes Paket nach dem Wortlaut dauerhaft BLOCKED oder die Regel würde still aufgeweicht.
- Priorität: P1.
- Korrektur am Plan: „Gemessen wird auf den tatsächlich vorhandenen iPhones (zuerst Fuchs' Gerät, Modell im Manifest). Für jede nicht gemessene Geräteklasse bleibt der Kandidat abgeschaltet (Schalter je Klasse). Die Liste der unterstützten Klassen kommt aus Apples aktueller Angabe zu iOS 26, nicht aus dem Gedächtnis eines Agenten.“
- Abnahmekriterium: Manifest nennt je Klasse „gemessen“ mit Diagnosebericht-Beleg oder „aus“.
- Offen/Eigentümer: Welche iPhones stehen für Messungen bereit?

## Prüfpunkt 3: Weg zur nativen Parität

### GA-10 — Der Plan nennt für native Parität den falschen Einstieg; der vorhandene Weg ist `mac-proof.yml` mit dem Muster der Film-Proben, und die Regel „Mac-Kurzbeweis zuerst“ fehlt
- Stelle: Plan 0.7 A, Zeilen GitHub App `ci.yml` und `ui.yml` (Z. 69-70), 0.7 C (Z. 95), hist. P4 (Z. 164).
- Art: Fehler (Einstieg) und Lücke.
- Beleg (T): `ci.yml:229-255`: Der Mac-Job „iOS build and tests (macOS)“ läuft auf einem Pull Request, der „Ready“ ist, gar nicht (`:255`); dort prüft `ui.yml` („Core and app tests hard (macOS)“, `ci.yml:237-243`). In keinem Tor läuft heute ein Test, der Vision auf Bilddateien ausführt: `grep -rl "ClassifyImageRequest\|CalculateImageAestheticsScoresRequest\|RecognizeTextRequest" App/AlbumistTests` findet nur `AlbumistAppTests.swift` (dort nur `supportedIdentifiers()`, `:34-37`) und `FilmProof/FilmProofTests+Probes.swift`. Diese Probe (`:16-64`) führt `ClassifyImageRequest` und `VNGenerateImageFeaturePrintRequest` auf gemeinfreien Fotos aus (`App/AlbumistTests/FilmProof/FOTOS.md:1-10`, CC0, Metadaten entfernt und per Skript-Test geprüft) und schreibt Zahlen als Logzeilen; sie läuft nur in `mac-proof.yml` (`FilmProofGate.swift:4-16`; `mac-proof.yml:3-10`: ein Mac, eine Testklasse, kein Tor, Logzeilen über `marker`, höchstens 25 Minuten `:85`; Start per `workflow_dispatch` `:18-25` oder Push auf `claude/mac-proof-**` `:16-17`). UI-Gruppen ersetzen Vision für die Demo-Mediathek durch feste Ergebnisse (`DemoAnalysis.swift:17-30`). `CLAUDE.md` „Immer“ Nr. 8 verlangt für neue Testarten zuerst einen Mac-Kurzbeweis mit gemessener Dauer.
- Tatsache/Hypothese: T.
- Auswirkung: Wer nach dem Plan „native Framework-Parität“ in `ci.yml`/`ui.yml` sucht, findet dort nichts Passendes; ein neuer Paritätstest direkt in den Toren kostet Mac-Minuten in jedem Lauf (fünf Macs, `docs/TESTFLIGHT.md:212`, `:243-244`) und verstößt gegen die Kurzbeweis-Regel.
- Priorität: P1.
- Korrektur am Plan (Zeile in 0.7 A ersetzen): „Native Ausgaben für öffentliche Fixtures: Stufe 1 `mac-proof.yml` (Modus `unit`, eine Testklasse nach dem Muster `FilmProofTests+Probes`, eigener Schalter wie `FilmProofGate`, Ergebnis als Logzeilen mit `marker`, Dauer im PR). Erst wenn der Beweis trägt, Stufe 2: derselbe Test als App-Test in `App/AlbumistTests` (läuft dann in `ci.yml` für Entwürfe und in `ui.yml` ‚Core and app tests hard (macOS)‘ für fertige PRs), mit gemessenen Mac-Minuten vorher und nachher. UI-Gruppen sind kein Paritätsnachweis.“
- Abnahmekriterium: Mac-Beweis-Lauf mit Lauf-ID, Minuten und den Paritätszeilen; danach ein roter und ein grüner Fall des Auswerteskripts gegen die gespeicherte echte Mac-Ausgabe (`CLAUDE.md` Nr. 9).
- Offen: Fixtures im öffentlichen Repo brauchen je Datei Lizenz und Metadaten-Prüfung (Muster `FOTOS.md`, `test_film_proof_photos.py`).

### GA-11 — Simulator-Parität ist keine Geräte-Parität; für das Gerät fehlt ein konkreter Weg ohne private Daten und ohne Sichtung
- Stelle: Plan 0.7 A TestFlight (Z. 72), 0.7 B6 (Z. 86), 0.7 C letzter Satz (Z. 95).
- Art: Lücke; bessere Alternative.
- Beleg (T): Der Plan verlangt „Automatisierte lokale Diagnosen und zulässige aggregierte Messwerte“, nennt aber nicht, wie Zahlen das iPhone verlassen. Vorhandener Weg: Diagnosebericht nur auf Wunsch über das Teilen-Menü (`docs/PRIVACY.md:233`, `:239`; `App/Albumist/Views/DiagnosticShareRow.swift:12`); er enthält bereits Gerätemodell, iOS-Version, Akku-Abschnitte, Wärme, MetricKit-Zahlen. Die Vision-Ausgabe hängt vom iOS-Build ab und wird nicht je Analyse festgehalten (Phase A, B-30; `VisionAnalyzer.swift:336`, `:348` ohne Revision).
- Tatsache/Hypothese: T für den vorhandenen Weg; H: abweichende Zahlen zwischen Simulator (CPU) und Gerät (Neural Engine, halbe Genauigkeit).
- Auswirkung: Ohne festgelegten Rückweg bleibt B6 Handarbeit oder entfällt; mit Fotos als Eingabe wäre es ein Datenschutzproblem.
- Priorität: P1.
- Korrektur am Plan: „Geräte-Parität über eine Selbstprüfung im Build nur für Fuchs: Hinter dem Kandidatenschalter rechnet die App eine feste Reihe im Code erzeugter Eingaben (deterministische Muster, kein Foto, keine Datei im Bündel) durch den Kandidaten und vergleicht mit den erwarteten Werten aus dem Manifest. In den Diagnosebericht kommen nur: Kandidaten-ID, Zahl der Eingaben, größte Abweichung, Zahl außerhalb der Toleranz, Recheneinheit, Ladezeit, p50/p95 je Eingabe, höchster Speicherstand (`phys_footprint`), Wärmestufe. Derselbe Code läuft im Simulator (Stufe 1 und 2 aus GA-10) und in Research (Referenz). `docs/PRIVACY.md` und die Diagnose-Zeile ziehen im selben PR nach (Stufe A).“
- Abnahmekriterium: Kerntest für den Mustergenerator (gleiche Bytes auf Linux und macOS, Hash im Manifest); Diagnosebericht eines echten Geräts mit „0 außerhalb der Toleranz“; `PromiseWordingTests` grün.
- Offen/Eigentümer: Fuchs teilt den Bericht selbst; kein automatischer Versand.

## Prüfpunkt 4: Infrastruktur und Übergabe 0.7 A, B, E

### GA-12 — Oracle ist als Ausführungsort der Integration zeitlich und nach Starts begrenzt; der Plan prüft die falsche Grenze und behandelt das Ende des Testzeitraums als „Ausfall“
- Stelle: Plan 0.7 A Oracle (Z. 65), B2 (Z. 82), E (Z. 105).
- Art: Fehler (falsche Grenze) und Lücke (Fortschreibung von N-09, N-05, B-04).
- Beleg (T): `research/provider/oci_trial_master_v1/private_task_runner.py@04ad56a:56` (nach `DEADLINE` kehrt der Runner ohne Meldung zurück), `:65-69` (Journal höchstens 128 Einträge, „journal full“). `governance/RESUME_CURRENT.md@04ad56a:181`: „28/32 … 97 receipts“. Der Plan nennt nur „28/32 zuletzt gelesen“ (Z. 82): das sind die Plätze der Warteschlange, die sich verdichten lässt, nicht die 128 Starts des Journals, von denen 97 verbraucht sind. `governance/ORACLE_RESEARCH_OFFENSIVE_20261213.md@04ad56a:5`, `:23-24` (Sicherung 04.–05.01., Bereinigung 06.–07.01.), `:14` (keine neuen CI- oder Automationsdienste).
- Tatsache/Hypothese: T. H: Bis zum 06.01.2027 liegt kein freigegebener Kandidat vor (der Plan selbst setzt vorher Audit-Abgleich, Konsolidierung, Master-Übergabe und Gegenprüfung an, Z. 55, 117).
- Auswirkung: Jede Integrationsaufgabe auf Oracle verbraucht einen der 31 verbleibenden Starts, die auch Inventar, Sicherung und Wiederherstellung brauchen; nach dem 06.01.2027, 22:59 UTC, läuft dort nichts mehr. Die Zeile „Oracle“ in 0.7 A trägt die Integration also voraussichtlich nie.
- Priorität: P1 (terminiert).
- Korrektur am Plan: „Für die Integration wird Oracle nicht vorausgesetzt. Fixture-Erzeugung, Manifest- und Hashprüfung und reine Logik laufen dauerhaft im Linux-Job des App-Repos (`ci.yml` ‚Core tests (Linux)‘ und Skript-Tests), der kein Ablaufdatum hat. Rechenintensive Vergleiche nur, solange die bestehenden kostenlosen Strecken laufen; ihr Ergebnis muss vor dem 06.01.2027 als portables Paket (Code, Pins, Befehl, erwartete Hashes) außerhalb der VM liegen. B2 prüft vor jedem Eintrag den Journalstand (x von 128), nicht nur die Warteschlange. Das Ende des Testzeitraums ist ein Termin, kein Ausfall: danach gilt für Oracle-Schritte ‚nicht verfügbar‘.“
- Abnahmekriterium: Startbudget mit Reserve für Sicherung im Plan; jedes Integrationsartefakt nennt einen Befehl, der auf einem frischen Linux-Rechner ohne die VM dasselbe Ergebnis (Hash) liefert.
- Offen/Eigentümer: Sicherungsziel (N-05); ob nach dem 06.01. überhaupt eine Forschungsstrecke weiterläuft.

### GA-13 — Die Zeile „GitHub Research“ verspricht Tests, die es dort nicht gibt; Kaggle- und Deepnote-Angaben sind hier nicht prüfbar
- Stelle: Plan 0.7 A, Zeilen Kaggle, Deepnote, GitHub Research (Z. 66-68), B2 (Z. 82).
- Art: Fehler (GitHub Research); nicht prüfbar (Kaggle, Deepnote).
- Beleg (T): `git ls-tree -r 04ad56a | grep "^.github/"` → nur `research-model-smoke.yml` und `research-photo-corpus.yml`. `research-model-smoke.yml:2-12`: nur von Hand, Eingabe `model` ist eine feste Auswahl (`dinov2`, `siglip2`); `:25` läuft nur mit `cost_checked == true`; `:61` führt allein `research/compute/smoke.py` aus. Tests von „Manifest, Gate, Konvertierungs-/Exportcode“ kann dieser Ablauf ohne Änderung nicht ausführen, und der Plan schließt neue Abläufe aus. Beide Repos sind öffentlich (`gh api repos/fuxinger/albumist-research` → `"visibility":"public"`). Kaggle („30 GPU-/20 TPU-Stunden“, „Zwei GPUs“) und Deepnote („Basic 2 CPU/5 GiB“) stehen nur als Eigenangaben im RESUME (`RESUME_CURRENT.md@04ad56a:13`, `:20`, `:28`).
- Tatsache/Hypothese: T für GitHub; Kaggle/Deepnote: nicht prüfbar (private Belege, kein Zugang).
- Auswirkung: Der einzige Ort, an dem Manifest und Konvertierungscode unter einem Tor geprüft würden, fehlt in Research; siehe GA-06 (Anker im App-Repo). Für Kaggle/Deepnote darf kein Schritt der Abnahme von nicht einsehbaren Belegen abhängen.
- Priorität: P2.
- Korrektur am Plan: Zeile „GitHub Research“ auf das Tatsächliche kürzen („ein Rauchtest für zwei fest benannte Modelle, von Hand, kein Tor“) und die Prüfung von Manifest und Exportcode in den App-PR legen. Kaggle/Deepnote: „Angaben des Forschungsstrangs, im Audit nicht einsehbar; ihre Ausgaben zählen erst, wenn sie auf einer zweiten, einsehbaren Strecke nachgerechnet sind (Paritätszeilen aus GA-10).“
- Abnahmekriterium: Kein Abnahmeschritt verweist allein auf einen privaten Beleg.
- Offen/Eigentümer: Einsicht in die privaten Belege für Kaggle und Deepnote, falls sie je als Nachweis zählen sollen.

### GA-14 — Core-ML-Konvertierung: Ort und Prüfung fehlen; „vorhandene autorisierte Apple-Strecke prüfen, sonst blockiert“ ist der Normalfall, nicht die Ausnahme
- Stelle: Plan 0.7 B3 (Z. 83), 0.3 (Z. 31), hist. P3 (Z. 163).
- Art: Lücke.
- Beleg (T): Kein Mac in Research (0.7 A nennt Oracle ARM, Kaggle, Deepnote, GitHub Linux); die einzige Apple-Laufzeit sind die Mac-Läufer des App-Repos (`runs-on: xcode-27`, `ci.yml:256`, `mac-proof.yml:81`). `mac-proof.yml:7-10` baut App und Tests und führt eine Testklasse aus.
- Tatsache/Hypothese: H: Ein konvertiertes Modell lässt sich nur auf macOS ausführen und gegen die Referenz prüfen; ob der Konverter auf Linux/ARM überhaupt läuft, ist im Repo nicht belegt.
- Auswirkung: Jeder Kandidat der Varianten C/D braucht die Mac-Läufer des App-Repos schon in B3, also vor „B4 Original-Claude“. Das widerspricht der Rollenteilung des Plans (Research liefert ein fertiges Paket) und der Stranggrenze (AI-07).
- Priorität: P2.
- Korrektur am Plan: „B3 endet für Modellkandidaten mit Referenzausgaben und Exportskript. Übersetzen in das Apple-Format, Kompilieren und die erste Ausführung geschehen im App-Strang als Mac-Kurzbeweis (GA-10, Stufe 1) und zählen dort zu den zwei Strängen. Varianten A und B (kein eigenes Modell) brauchen das nicht und sind schon deshalb zuerst zu prüfen.“
- Abnahmekriterium: Mac-Beweis-Lauf mit Modell-Hash, Ladezeit und Paritätszeilen.
- Offen: Ob der Konverter auf den vorhandenen Linux-Strecken läuft (hier nicht geprüft); Mac-Minuten des App-Strangs dafür.

## Prüfpunkt 5: Datenschutz und Sicherheit

Bestätigt (T): Die Datenbank ist von Gerätesicherungen ausgenommen und geschützt: `App/Albumist/Model/AppModel.swift:1279-1287` (`completeUntilFirstUserAuthentication`, `isExcludedFromBackup = true` auf dem ganzen Ordner), `:1293-1296` (auch `-wal`, `-shm`); deckt sich mit `docs/PRIVACY.md:19-25`. Neue Arten in `analysis_results` erben das. Kein Netzcode im App- und Kernquelltext (`grep -rl "URLSession\|NWConnection\|CFNetwork" App/Albumist Sources` leer).

### GA-15 — Die Entscheidungs-Kopie im Geräte-Backup nimmt jeden neuen Einstellungswert mit, der nicht mit `analysis.` beginnt
- Stelle: Plan hist. 5.3 (Z. 170: „not in decisions backup unless specifically approved“), 0.5 Nr. 3 (Z. 48), 0.7 C `privacy_scope` (Z. 93).
- Art: Lücke (konkreter Abflussweg in die Sicherung).
- Beleg (T): `Sources/AlbumistStore/SafetyBackup.swift:275` (`keptValues = "key NOT LIKE 'analysis.%' AND key NOT LIKE 'execution.%' AND key NOT LIKE 'identity.%' AND key <> 'database.identity'"`), `:311` (alle übrigen `settings`-Zeilen gehen in die Kopie); `docs/PRIVACY.md:37-49` (die Kopie ist Teil des Geräte-Backups, auch in iCloud); `AlbumistStore.swift:1213` (`resetAnalysis` löscht nur `analysis.%`).
- Tatsache/Hypothese: T.
- Auswirkung: Legt ein Kandidat abgeleitete Werte unter einem anderen Namen in `settings` ab (Kalibrierung je Mediathek, Gruppenschwerpunkte, Modellstand, Kennzahlen), landen sie ohne weitere Zeile Code im Backup des Nutzers, überleben „Analyse neu aufbauen“ und werden auf einem neuen iPhone wiederhergestellt. Das widerspräche „Fotos und Auswertungen verlassen nie das iPhone“ in der Lesart von `docs/PRIVACY.md:48-49`.
- Priorität: P1.
- Korrektur am Plan: „Alles, was ein Kandidat aus Fotos ableitet und in `settings` speichert, trägt die Vorsilbe `analysis.` (nicht im Backup, mit ‚Analyse neu aufbauen‘ gelöscht). Der Schalter selbst liegt in den `UserDefaults` wie `FilmSwitch`, nicht in `settings`.“
- Abnahmekriterium: Store-Test: Nach einem Lauf mit Kandidat enthält `safetyBackup()` keinen Schlüssel, der nicht schon vorher darin war (feste Liste); `resetAnalysis()` hinterlässt keinen Kandidatenwert.
- Offen: keine.

### GA-16 — Vektoren lassen sich nicht maskieren: Regeln für sensible Dokumente und für nicht mehr freigegebene Fotos fehlen
- Stelle: Plan 0.3 („nur bei nachgewiesenem Nutzen persistieren“, Z. 29), AI-05 (Z. 23), I3 (Z. 40), hist. §1 Store (Z. 132).
- Art: Lücke.
- Beleg (T): Texte werden vor dem Speichern verkleinert und maskiert (`docs/PRIVACY.md:97-98`, `:118`); sensible Texte werden nicht gespeichert (`:240`). Für beiseitegelegte Fotos behält die Datenbank Analyseergebnisse (`docs/PRIVACY.md:27-35`, `docs/DATA_MODEL.md:52-59`). Die Einstufung „sensibel“ entsteht erst im Textschritt nach dem Bildschritt (`PreviewPicker.swift:46-66` aus Dokument- und Textfakten).
- Tatsache/Hypothese: T für die Regeln; H: Ein allgemeiner Bildvektor erlaubt Ähnlichkeitssuche auch über Ausweise, Karten und Befunde.
- Auswirkung: Ein im Bildschritt gespeicherter Vektor eines Ausweises bliebe liegen, obwohl dessen Text bewusst nicht gespeichert wird; bei „Ausgewählte Fotos“ blieben Vektoren entzogener Fotos durchsuchbar, sobald eine Abfrage den Filter vergisst (GA-03).
- Priorität: P1 (vor jedem Vektor-Kandidaten).
- Korrektur am Plan: „Für Fotos mit Rang `.sensitive` oder `.document` und für Bildschirmfotos wird kein Bildvektor gespeichert; ein vorhandener wird gelöscht, sobald der Textschritt das Foto so einstuft. Für beiseitegelegte Fotos (`out_of_view = 1`) werden Vektor-Arten gelöscht statt behalten (neu berechenbar). `docs/PRIVACY.md` (Speicherorte) nennt Vektoren ausdrücklich; `PromiseWordingTests` zieht nach.“
- Abnahmekriterium: Engine-Tests: Foto wird im Textschritt sensibel → Vektor weg; Zugriff eingeschränkt → Vektoren der entzogenen Fotos weg; Wortlauttest grün.
- Offen/Eigentümer: Formulierung in der Datenschutzerklärung.

### GA-17 — „Kein Netz im Analysepfad“ und „kein Modell-Download“ sind nur Feststellungen, kein Tor; Außentexte und Lizenzseite fehlen im Plan
- Stelle: Plan 0.3 letzter Satz (Z. 31), 0.5 Nr. 1 und 3 (Z. 46, 48), hist. §2 (Z. 137).
- Art: Lücke (gleiches Muster wie Phase A, B-14).
- Beleg (T): `docs/PRIVACY.md:238` („Kein eigener Netzwerkcode (`URLSession` o. ä. kommt nicht vor)“) ist eine Prüfnotiz vom 14.11.2026; unter `.github/scripts/*.py` und `Tests/` gibt es keine Regel dazu (`grep -rn "URLSession" .github/scripts/*.py Tests` leer). Regelskripte nach diesem Muster existieren (`.github/scripts/privacy_manifest_rule.py:1-12`, Job `ci.yml:54-57`). `docs/AI_PIPELINE.md:4`, `:14`: „Ausschließlich Apples Vision-Framework … Kein eigenes Modell, kein Training“. Eine Lizenz- oder Danksagungsseite gibt es in der App nicht (`grep -rln "Acknowledg\|Lizenzen\|Open Source" App/Albumist` leer).
- Tatsache/Hypothese: T.
- Auswirkung: Ein Kandidat mit eigenem Modell kann unbemerkt Netzcode oder nachladbare Ressourcen mitbringen; die Aussage „kein eigenes Modell“ würde falsch; Lizenzen mit Namensnennung wären in der App nicht erfüllbar.
- Priorität: P2.
- Korrektur am Plan: „Vor dem ersten Modellkandidaten: Regelskript im Job ‚App rules and strings‘, das Netz- und Nachlade-Schnittstellen im ausgelieferten Code außerhalb einer benannten Liste verbietet (grüner und roter Fall). Ein Kandidat mit eigenem Modell zieht im selben PR `docs/AI_PIPELINE.md`, `docs/PRIVACY.md` und eine Lizenzangabe in der App nach (Stufe A und B); ohne erfüllbare Namensnennung kein GO.“
- Abnahmekriterium: Regelskript mit Tests in `.github/scripts/tests`; PR-Liste der geänderten Außentexte.
- Offen/Eigentümer: Eine neue Seite „Lizenzen“ ist eine Bildschirmänderung (Entwurf für Fuchs).

## Prüfpunkt 6: Leistung und Skalierung

### GA-18 — Der Härtetest trägt die Aussage „Skalierung“ für Modellkandidaten nicht; vorhandene Basiswerte fehlen im Plan
- Stelle: Plan 0.7 A `ui-stress.yml` (Z. 71), 0.5 Nr. 4 (Z. 49), 0.3 (Z. 31).
- Art: Lücke; teils Fehler in der Erwartung.
- Beleg (T): `ui-stress.yml:33-34`: der Simulator analysiert rund 1,75 Fotos je Sekunde (5.042 Fotos in 48 Minuten; 3.419 in 31 Minuten); `:63-64`: rund 8 Stunden für 50.000 Fotos. Der volle Durchgang misst 45 Minuten, der Bildschritt beginnt nach rund 14 Minuten (`:34-35`): Es werden also nur einige tausend der 50.000 Fotos angesehen. Speicher ist die Größe des Simulator-Prozesses auf dem Mac (`:5-7`, `:243`), nicht der Stand, den iOS gegen die Grenze der App zählt. Zeitgrenzen des Tests: Pause nach 200 Fotos oder 2 Minuten im Bildschritt (`:31-32`), Anzeige steht höchstens 10 s (`:40-41`). Linux-Lasttest: 20.000 und 100.000 Fotos ohne echte Bilderkennung (`ci.yml:198-203`; `docs/KNOWN_LIMITATIONS.md:472-474`: 100.000 Fotos in 54 s, 563 MB Spitze, „Laufzeit, Wärme und Akku auf iPhones sind ungemessen“); Umrechnung auf das Gerät mit einem angenommenen Faktor 3 (`Tests/AlbumistEngineTests/CatchUpLineTests.swift:138`). Ein Stapel von 50 Fotos brauchte 5 s, auf warmem Gerät 18 s (`AnalysisPipeline.swift:1319-1320`, „simulated full run“). Ein Test der Gruppe „device conditions“ steht derzeit auf „nur melden“ (`.github/ui-report-only.json`: `DeviceConditionUITests/test03_BackgroundExpiryAndRelaunchContinue`, seit 2026-12-09).
- Tatsache/Hypothese: T.
- Auswirkung: Ein zusätzlicher Rechenschritt je Foto senkt den Durchsatz im Simulator weiter und kann `test12` an seinen Zeitgrenzen scheitern lassen, ohne dass die App auf dem Gerät ein Problem hätte, oder umgekehrt grün bleiben, obwohl das Gerät warm läuft. Der Test beweist für Kandidaten Stabilität von Pause und Fortsetzen, nicht Skalierung, Speicher oder Wärme.
- Priorität: P1.
- Korrektur am Plan: „`ui-stress.yml` belegt für Kandidaten nur: Pause, Fortsetzen, kein Hänger, kein Absturz. Durchsatz, Speicher und Wärme gelten nur vom Gerät. Vor dem Einschalten eines Kandidaten im Härtetest wird sein Einfluss auf die Zeitgrenzen von `test12` im Mac-Kurzbeweis gemessen. Kein GO, solange ein Test der betroffenen Gruppe in `.github/ui-report-only.json` steht. Basiswerte, an denen sich jeder Kandidat misst: Simulator 1,75 Fotos/s; Linux 100.000 Fotos in 54 s bei 563 MB ohne Bilderkennung; Gerät: noch keiner (B-21).“
- Abnahmekriterium: Mac-Beweis mit `UI_TIMING`-Zeilen vor und nach dem Kandidaten; Gerätewerte aus dem Diagnosebericht (GA-11).
- Offen/Eigentümer: Messprotokoll am Gerät, siehe GA-20.

### GA-19 — Die Rechnung 50.000 × 512 stimmt, aber nicht für den Weg, den der Plan vorsieht
- Stelle: Plan hist. 5.4 (Z. 171), 0.3 „optional wiederverwendbare Signale … persistieren“ (Z. 29), hist. §2 (Z. 138).
- Art: Fehler in der Anwendbarkeit; bessere Alternative.
- Beleg (T): 50.000 × 512 × 4 Byte = 102,4 MB und 1.249.975.000 Paare sind richtig gerechnet. Der vorhandene Platz für Vektoren ist aber `ContentAnalysis.featurePrint: Embedding?` (`AnalysisContracts.swift:171`) mit `values: [Float]` (`Similarity.swift:4-6`), gespeichert als JSON (`AlbumistStore.swift:373`); und alle Ergebnisse der Art `content` werden an vier Stellen vollständig gelesen und dekodiert (`AnalysisPipeline.swift:1739`, `:1950`, `:2242`, `:2814`; `AlbumistStore.swift:596-605`). Der Maßstab der App ist 100.000 Fotos (`ci.yml:198`), nicht 50.000.
- Tatsache/Hypothese: T für den Weg; H (Schätzung, nicht gemessen): als JSON rund 10 bis 13 Zeichen je Zahl, also etwa 5 bis 7 kB je Vektor, 250 bis 350 MB je 50.000 Fotos in der Datenbank und zusätzlich alle Vektoren im Arbeitsspeicher bei jedem Zusammenstellen der Fakten.
- Auswirkung: Über die vorhandene Naht wäre ein Vektor je Foto ein Speicher- und Startzeitproblem für jede Übersicht, lange bevor ein Vergleich gerechnet wird.
- Priorität: P1 (vor jedem Vektor-Kandidaten).
- Korrektur am Plan: „Vektoren nie im Ergebnis der Art `content`. Eigene Art oder Tabelle, binär (float16, 512 Werte = 1.024 Byte; 100.000 Fotos = 102 MB), gelesen nur für die gerade gebrauchte Menge (eine Reise, eine Station), nie für die ganze Mediathek. Vergleiche nur innerhalb einer Station oder eines Zeitfensters; die Listen je Station liefert `TripPhotos.best(ofStations:)` schon. Rechnung im Plan auf 100.000 Fotos und auf den gewählten Speicherweg umstellen.“
- Abnahmekriterium: `LoadTests` mit 100.000 Vektoren: Datenbankgröße, Zeit und Spitzenspeicher von `currentFacts()` unverändert gegenüber heute (Zeilen `LOAD_TIMING`, `LOAD_MEMORY`).
- Offen: keine.

### GA-20 — Wärme und Energie: der Messweg existiert, das Messprotokoll fehlt
- Stelle: Plan 0.5 Nr. 4 (Z. 49), 0.7 B6 (Z. 86).
- Art: Lücke; Vorhandenes nutzen.
- Beleg (T): Akku-Abschnitte der Analyse mit Wärmestufe (`App/Albumist/Platform/BatteryLog.swift:119`; `docs/PRIVACY.md:75-78`), MetricKit CPU- und GPU-Zeit (`EnergyMetricsSubscriber.swift:52`), Speicherstand (`FilmMemory.swift:3-12`), Hintergrundläufe (`BackgroundRunLog.swift:68-75`). Die Analyse lässt sich auf ein Jahr begrenzen (`Sources/AlbumistEngine/FactsAssembler.swift:51-53`, `AnalysisPipeline.swift:1295-1296` `within: year?.range`) und neu aufbauen (`AlbumistStore.swift:1204-1213`); beides ist in den Einstellungen erreichbar (`App/Albumist/Views/SettingsView.swift:169`, `:273-274`).
- Tatsache/Hypothese: T.
- Auswirkung: „Baseline und Kandidat auf demselben Gerät/OS/Zustand“ ist ohne begrenzte, wiederholbare Einheit nicht machbar (eine volle Mediathek dauert Stunden und heizt das Gerät unterschiedlich vor).
- Priorität: P2.
- Korrektur am Plan: „Messeinheit am Gerät: ein festes Jahr der eigenen Mediathek (vorhandener Umfang ‚Jahr‘), zweimal neu aufgebaut, einmal ohne und einmal mit Kandidat, bei gleicher Ausgangstemperatur und am Strom wie ohne Strom. Verglichen werden die Zahlen des Diagnoseberichts: Fotos je Sekunde, Akkuprozent je 1.000 Fotos, höchste Wärmestufe, CPU- und GPU-Zeit, höchster Speicherstand. Grenzen werden vor der Messung relativ zur Baseline festgelegt.“
- Abnahmekriterium: zwei Diagnoseberichte desselben Geräts mit denselben Fotozahlen; die Differenz liegt innerhalb der vorab genannten Grenzen.
- Offen/Eigentümer: Fuchs führt die beiden Läufe aus (rund zweimal die Dauer eines Jahres); ob der Diagnosebericht zusätzlich die Übereinstimmung Kandidat gegen Vision als reine Zahl zeigen darf (einziger Weg zu einem Befund auf echten Fotos ohne Datenabfluss, B-02), ist eine Datenschutzentscheidung.

## Prüfpunkt 7: Widersprüche zwischen Revision 2/3 und den historischen Abschnitten

### GA-21 — Rückfall: historisch „rollback“-Migrationstests, Revision 2 „kein Schema-Rückweg“; der Code kennt keinen Schutz vor einer Datenbank aus einem neueren Build
- Stelle: Plan AI-05 (Z. 23) gegen hist. 5.1 (Z. 168) und hist. P3 (Z. 163, „DB migration proposal and rollback“).
- Art: Widerspruch und Lücke.
- Beleg (T): `Sources/AlbumistStore/Migrations.swift:167-169`: es laufen nur Schritte mit `version > current`; ist die gespeicherte Version höher als die höchste bekannte, öffnet die App die Datenbank ohne Meldung. `schemaVersion` wird im App-Code nirgends geprüft (`grep -rn "schemaVersion" App/Albumist` leer). `docs/DATA_MODEL.md:71`: nur vorwärts. TestFlight-Builds entstehen nur aus `main` (`.github/workflows/testflight.yml:160-162`, `:213-219`); älterer Code trifft also dann auf ein neueres Schema, wenn ein Kandidaten-PR nach dem Merge zurückgenommen wird (genau der Rückfall, den der Plan meint) oder wenn nach dem Start ein App-Store-Build über einen neueren TestFlight-Build installiert wird.
- Tatsache/Hypothese: T.
- Auswirkung: Bringt ein Kandidaten-Build eine Schemaänderung mit und folgt danach ein Build ohne sie, arbeitet älterer Code auf neuerem Schema. Der „Rückfall über den Funktionspfad“ gilt nur, solange das Schema gleich bleibt.
- Priorität: P1.
- Korrektur am Plan: „Kandidaten hinter einem Schalter ändern das Schema nicht (Schema bleibt v7; eigene Art in `analysis_results`, GA-05). Eine Schemaänderung gibt es erst mit der Freigabe als Standard, dann nur additiv und mit einem Test ‚älterer Build öffnet neuere Datenbank‘. Der historische Satz zu Rollback-Migrationen entfällt.“
- Abnahmekriterium: Store-Test: Datenbank mit höherer `user_version` und zusätzlicher Tabelle → Start gelingt, Entscheidungen und Verlauf unverändert; oder die App verweigert kontrolliert mit Hinweis.
- Offen/Eigentümer: Soll die App eine neuere Datenbank ablehnen (eigene kleine Änderung, Stufe A)?

### GA-22 — Swift-Logik an zwei Orten: historisch ein Nachbau in Research, Revision 3 der Adapter im App-Repo
- Stelle: Plan hist. P2 (Z. 162), hist. §6 (Z. 178), hist. P0 (Z. 160) gegen 0.7 A Oracle „ggf. reine Swift-Logik“ (Z. 65) und B4 (Z. 84).
- Art: Widerspruch; bessere Alternative.
- Beleg (T): Das Kernpaket baut und testet auf Linux im Container `swift:6.4-noble` (`ci.yml:171`, `:194-197`); `Package.swift:1` (`swift-tools-version: 6.0`), `:13`. Das App-Repo ist öffentlich (`gh api repos/fuxinger/albumist-ios` → `"visibility":"public"`).
- Tatsache/Hypothese: T.
- Auswirkung: Ein in Research nachgebauter „Swift pure logic harness“ läuft der App davon (jede Regeländerung in `PreviewRank`, `TripPhotos`, `PhotoPair` müsste doppelt gepflegt werden) und liefert Baselines, die nicht die App beschreiben.
- Priorität: P2.
- Korrektur am Plan: „Research baut keine App-Logik nach. Braucht ein Experiment die Regeln der App, wird das Kernpaket am gepinnten App-Commit nur lesend ausgecheckt und über ein kleines Testprogramm aufgerufen; die Baseline nennt den App-Commit. Der historische ‚Swift harness in Research‘ entfällt.“
- Abnahmekriterium: Jede Baseline im Manifest nennt `app_base_commit` und den Befehl; kein Swift-Quelltext mit App-Regeln in Research.
- Offen: Läuft die Swift-Werkzeugkette auf der ARM-Maschine (der Plan nennt selbst eine „Toolchain-Funktionsprüfung“); sonst der Linux-Job des App-Repos.

### GA-23 — Pilot D baut teilweise nach, was im neuen Film schon liegt
- Stelle: Plan 0.7 D (Z. 99), I1 (Z. 38), hist. §3 T03/T13 (Z. 145, 155).
- Art: unnötig (Teilmenge) / bestätigt (Richtung „nur Lückenschließung“).
- Beleg (T): „Wirklich anders“ ist umgesetzt: `Sources/AlbumistMap/PhotoPair.swift:221-257` (mindestens 10 Minuten Abstand, höchstens ein Anteil gemeinsamer Stichwörter; Unbekanntes gilt nicht als verschieden), mit dem Vermerk „Untested on real trips“ (`:224`). Eine Probe mit Vision-Merkmalsabständen zwischen Beispielfotos gibt es (`App/AlbumistTests/FilmProof/FilmProofTests+Probes.swift:42-62`, Zeilen `LOOK_DISTANCE`). Schutzrang und Favoriten: GA-01.
- Tatsache/Hypothese: T.
- Auswirkung: Ein eigener synthetischer Fixture-Satz für „Ranking-/Veto-Invarianten“ prüfte Regeln, die schon Kerntests haben; der offene Punkt ist die Eichung der vorhandenen Regel an echten Reisen, nicht ihr Bau.
- Priorität: P2.
- Korrektur am Plan: „Pilot D, Teil Redundanz: Gegenstand ist die vorhandene Regel `PhotoPair.differs`. Forschungsfrage: Trennt Zeitabstand plus Stichwörter ähnliche Fotos einer Station so gut wie ein Merkmalsabstand? Vergleich Variante A gegen B auf den vorhandenen gemeinfreien Fotos und weiteren zulässigen; kein neuer Regelbau vor diesem Ergebnis.“
- Abnahmekriterium: Vergleichstabelle A gegen B mit Unsicherheit und Datenart; Änderungen an `PhotoPair` nur mit Fable-Prüfung, falls sie ändern, was gezeigt wird.
- Offen/Eigentümer: Der neue Film bleibt hinter dem Schalter, bis Fuchs ihn freigibt (E30-42); eine Regeländerung dort folgt seiner Freigabe.

### GA-24 — Kleinere Widersprüche und Ungenauigkeiten (gesammelt)
- Stelle: jeweils im Unterpunkt genannt. Art: Ungenauigkeit oder Widerspruch. Beleg (T): jeweils im Unterpunkt. Tatsache/Hypothese: T. Auswirkung: gering, erschwert aber das Nachprüfen an der Quelle. Priorität: P3, (c) P2. Korrektur am Plan und Abnahmekriterium: jeweils im Unterpunkt; abgenommen, wenn die genannte Zeile im Plan geändert ist. Offen: nichts.
- (a) Plan Z. 69: Befehl verkürzt. Tatsächlich `swift build --build-tests`, dann `swift_test_watch.py … swift test --skip-build --parallel`, Lasttest getrennt mit `ALBUMIST_LOAD_TEST=1 … --filter LoadTests` (`ci.yml:194-203`). P3. Korrektur: Befehle wörtlich aus `ci.yml` übernehmen; schwere neue Tests gehören in den Lasttest-Schritt.
- (b) Hist. P4 (Z. 164) misst „model download/bundle“, Revision 2 (Z. 31) setzt keinen Modell-Download voraus. P3. Korrektur: „download“ streichen; nur Bündelgröße.
- (c) Hist. §3 (Z. 157) verlangt je Runde mindestens zehn weitere Methoden, Revision 2 (Z. 29, 47) „einfachere Variante gewinnt“ und „keine neue numerische Universalhürde“. Für die Architekturwahl heißt das: Mindestzahlen dürfen die Auswahl A/B vor C/D nicht aufhalten. P2 (Bereich des zweiten Prüfers, hier nur genannt).
- (d) Hist. §1 (Z. 131) nennt „max 14 stations, max 60s“ als heutigen Stand; Revision 2 (Z. 11) ordnet das richtig als historisch ein. Kein Handlungsbedarf.
- (e) Plan Z. 23: `DATA_MODEL.md#L52-L79` zeigt über das Dateiende (71 Zeilen). P3.
- (f) Research-`main` steht inzwischen auf `50fa621` (drei Commits nach dem Pin, zwei neue Dokumente unter `governance/`; der Plan selbst ist unverändert). Nicht geprüft, außerhalb des Auftrags.

### GA-25 — Gerätebelege gibt es nur aus `main`: Ein Kandidat muss vor jeder Gerätemessung gemergt sein; der Plan ordnet es umgekehrt und nennt den Konflikt mit dem eingefrorenen Umfang nicht
- Stelle: Plan 0.7 B4 bis B6 (Z. 84-86), 0.5 Nr. 4 und 6 (Z. 49, 51), 0.7 A TestFlight (Z. 72), 0.1 (Z. 11).
- Art: Fehler in der Reihenfolge / Lücke (Teststrecke; berührt den Bereich des zweiten Prüfers nur am Rand).
- Beleg (T): `.github/workflows/testflight.yml:160-162`, `:213-219`: Ein TestFlight-Lauf startet nur auf `main` („On another branch the first job is skipped and with it the whole run“; `if: github.ref == 'refs/heads/main'`), die Umgebung `testflight-upload` gilt nur für `main` (`:62`, `:67-68`). Vorbild für „in `main`, aber unsichtbar“: der neue Film hinter dem versteckten Schalter (`git log`: `ebec0db … (A108) … (#120)`; `Sources/AlbumistMap/FilmEdition.swift:3-5`), gedeckt durch eine ausdrückliche Ausnahme (E30-42, `docs/DECISIONS.md:158`). `CLAUDE.md:46-57`: Umfang von 1.0 eingefroren, nach dem Release-Kandidaten nur Fehlerkorrekturen.
- Tatsache/Hypothese: T.
- Auswirkung: Die Kette „B4 Entwurfs-PR → B5 Tests → B6 Gerät → Freigabe“ ist so nicht ausführbar: Ohne Merge nach `main` gibt es keinen Build fürs iPhone, also keinen Gerätebeleg; mit Merge liegt Kandidatencode (und gegebenenfalls ein Modell von vielen Megabyte) in jedem folgenden Build für Tester und im App-Store-Bau, bevor er auf einem Gerät gemessen wurde. Vor 1.0 braucht das je Kandidat eine Ausnahme von Fuchs wie beim Film.
- Priorität: P1.
- Korrektur am Plan: „B6 setzt den Merge nach `main` hinter abgeschaltetem Schalter voraus. Reihenfolge: (1) Mac-Kurzbeweis auf dem Zweig (GA-10); (2) volle Tore und Merge mit Schalter ‚aus‘, ohne Schemaänderung (GA-21) und ohne sichtbare Änderung; (3) Build nur für Fuchs, Selbstprüfung und Messung (GA-11, GA-20); (4) erst dann die Entscheidung über das Einschalten. Schritt (2) ist vor 1.0 eine Ausnahme vom eingefrorenen Umfang und braucht Fuchs' Entscheidung mit E-Nummer; ohne sie beginnt die Geräteprüfung erst nach 1.0. Ein Kandidat, dessen Modell das Bündel vergrößert, wird vor dem Release-Kandidaten wieder entfernt oder ausdrücklich freigegeben.“
- Abnahmekriterium: Quelltext-Test „Schalter aus = kein Kandidatenaufruf, kein Kandidatenwert gespeichert“ grün auf `main`; Bündelgröße vor und nach dem Merge im PR (`archive_check.py` um eine Größenzeile ergänzt); Eintrag in `docs/DECISIONS.md`.
- Offen/Eigentümer: Ausnahme vom Einfrieren je Kandidat ja oder nein; Obergrenze für die Bündelgröße.

### GA-26 — Ablageort der Modellartefakte: das App-Repo ist öffentlich; `authorized_location` braucht eine Regel (kein Git LFS, Lizenz muss öffentliche Weitergabe decken)
- Stelle: Plan 0.7 C `artifact_sha256/size/authorized_location` (Z. 93), B4 „Modellartefakte nur mit geprüften Rechten“ (Z. 84), 0.5 Nr. 1 (Z. 46).
- Art: Lücke.
- Beleg (T): `gh api repos/fuxinger/albumist-ios` → `"visibility":"public"`; `CLAUDE.md` letzter Satz („Das Repository ist öffentlich“). Kein Git LFS im Repo (`grep -rn "lfs" .github/workflows/*.yml .gitattributes` leer). Zwei Jobs holen die ganze Historie (`ui.yml:297`, `:1202` `fetch-depth: 0`). Muster für gepinnte Fremddateien mit Prüfsumme vorhanden: `.github/toolchain.json` (`xcodegen.url`, `xcodegen.sha256`). Vorhandene Fixture-Größe als Maßstab: 22 gemeinfreie Fotos, zusammen 3,1 MB (`App/AlbumistTests/FilmProof/*.jpg`).
- Tatsache/Hypothese: T; H: Git LFS hat im kostenlosen Konto ein knappes Übertragungskontingent, das die Checkouts der Bau-Strecke aufbrauchen würden (Kostenrisiko; an GitHubs aktueller Angabe zu prüfen).
- Auswirkung: Ein Modell im öffentlichen Repo ist eine öffentliche Weitergabe, nicht nur eine Weitergabe im App-Bündel; jede Modellrevision bleibt dauerhaft in der Historie. Mit LFS drohen Kosten oder blockierte Läufe.
- Priorität: P2.
- Korrektur am Plan: „`authorized_location` ist entweder eine Datei im App-Repo (nur wenn die Lizenz öffentliche Weitergabe erlaubt und die Datei klein ist) oder eine gepinnte Adresse mit SHA-256 nach dem Muster `toolchain.json`, geprüft beim Bau. Kein Git LFS. Das Feld `redistributable_license` unterscheidet ‚im App-Bündel‘ und ‚öffentlich im Repo‘. Testbilder folgen dem Muster `FOTOS.md` (Lizenz je Datei, Metadaten entfernt, Skript-Test).“
- Abnahmekriterium: Bau scheitert bei falscher Prüfsumme (roter Fall als Skript-Test); Lizenznachweis je Artefakt mit Quelle im PR.
- Offen/Eigentümer: Obergrenze für Dateien im Repo.

### GA-27 — „Ein Modellfehler darf vorhandene Analyse nicht dauerhaft blockieren“: nach heutiger Logik stoppt der Lauf nach fünf Analyzer-Fehlern in Folge
- Stelle: Plan 0.3 (Z. 31), 0.5 Nr. 3 „kontrollierte Fehler“ (Z. 48), B4 (Z. 84).
- Art: Lücke (konkrete Regel fehlt).
- Beleg (T): `Sources/AlbumistEngine/AnalysisPipeline.swift:311-313` (`analyzerFailureLimit = 5`), `:1436-1439` (ab fünf Fehlern in Folge endet der Lauf mit `analyzerUnavailable`); `AnalysisContracts.swift:317-320` (jeder Fehler außer `AnalysisError` gilt als Ausfall des Analyzers, etwa „no access to the graphics hardware in the background“). Vorbild für „Zusatz darf nichts kosten“: `App/Albumist/Platform/VisionAnalyzer.swift:346-348` (`try?` um die Ästhetik-Anfrage: „a failure here never costs the labels“).
- Tatsache/Hypothese: T.
- Auswirkung: Wirft ein Kandidat innerhalb von `analyzeContent` (Modell lädt im Hintergrund nicht, Speicher knapp, Recheneinheit fehlt), endet nach fünf Fotos die ganze Analyse mit „Analyse nicht verfügbar“, auch der Originalpfad.
- Priorität: P1.
- Korrektur am Plan: „Der zusammengesetzte Analyzer (GA-08) reicht nie einen Fehler des Kandidaten weiter: Vision-Ergebnis zuerst, Kandidat danach in eigener Fehlergrenze; ein Kandidatenfehler wird gezählt (Diagnosebericht) und als Fehlversuch der Kandidaten-Art gespeichert. Nach n Fehlern in Folge schaltet sich der Kandidat für diesen Lauf ab; der Originalpfad läuft weiter.“
- Abnahmekriterium: Engine-Test mit einem Fake-Kandidaten, der immer wirft: Lauf endet vollständig, `analyzerUnavailable == false`, Ergebnisse der Art `content` bytegleich mit einem Lauf ohne Kandidat; Test für Abbruch (Pause) während des Kandidatenschritts.
- Offen: Wert von n.

## Reihenfolge der Korrekturen nach Risiko
1. GA-15, GA-16: abgeleitete Werte und Vektoren dürfen weder ins Geräte-Backup noch für sensible oder entzogene Fotos gespeichert bleiben (Schutz der Fotos, „Auswertungen verlassen nie das iPhone“).
2. GA-05, GA-21, GA-27: Kandidaten ohne Schemaänderung, in eigener Art, mit eigener Fehlergrenze; sonst ist der „Rückfall über den Funktionspfad“ kein Rückfall und ein Modellfehler stoppt die Analyse.
3. GA-25: Gerätebelege gibt es nur aus `main`; Reihenfolge B4 bis B6 umstellen, Ausnahme vom eingefrorenen Umfang je Kandidat entscheiden lassen.
4. GA-01, GA-02: AI-02 als bestehende Eigentümerregel führen; die echte Lücke im Schutzpfad („Signal nie erhoben“ zählt als Foto) in I0 aufnehmen.
5. GA-04, GA-19: Vektoren getrennt, binär, mit Dimensionsprüfung ohne Absturz; Rechnung auf 100.000 Fotos und den echten Speicherweg.
6. GA-10, GA-11: Paritätsweg über `mac-proof.yml` und eine Selbstprüfung im Diagnosebericht.
7. GA-06, GA-07: Manifest mit Anker im App-Repo und den fehlenden Feldern.
8. GA-12: Oracle nicht voraussetzen; Journalstand statt Warteschlange prüfen.
9. GA-18, GA-20, GA-09, GA-03: Messgrenzen des Härtetests, Messprotokoll am Gerät, Geräteklassen, Zugriffsfilter für neue Projektionen.
10. P2/P3: GA-08, GA-13, GA-14, GA-17, GA-22, GA-23, GA-24, GA-26.

## Ungeprüft geblieben
- `ui.yml` im Einzelnen (Gruppen, Fingerabdrücke, `ui-groups.json`), `testflight.yml` über die Jobliste hinaus (Tore `fast`/`owner`), `nightly.yml`, `sanitize.yml`.
- `docs/TEST_PLAN.md:17-65` (Zitat in AI-07) und die Zeilen 0.4/0.6/0.8 des Plans (Bereich des zweiten Prüfers).
- Inhalt von `RESEARCH_COMPUTE.md`, `AUTONOMOUS_RUNNER.md`, `SPECIALIZED_RUNNERS.md` über die Existenz hinaus; alle Angaben zu Kaggle und Deepnote (nicht einsehbar).
- Ob der Konverter in das Apple-Format auf Linux/ARM läuft, ob der Simulator die Neural Engine nutzt, welche iPhones iOS 26 trägt, Lizenzlage einzelner Modelle (im Bericht als Hypothese oder Annahme markiert; aus Apples und den Lizenzgebern aktuellen Angaben zu belegen).
- Die beiden nach dem Pin hinzugekommenen Research-Dokumente (`DUAL_AI_COLLABORATION_MASTERPLAN_20261213.md`, `audit/CLAUDE_APP_INTEGRATION_COUNTERREVIEW_20261213.md`).
- Keine Läufe, keine Medien, keine Geräte: alle Leistungszahlen sind aus Kommentaren und Dokumenten des Repos zitiert, nicht nachgemessen.

## Gesamteinschätzung
Die Revision 2/3 liegt in der Richtung richtig (kleinster Eingriff, Originalpfad als Standard, Gerät statt Simulator), ihre Quellzitate stimmen, und die bestehenden Nähte der App tragen einen Adapter grundsätzlich. Tragfähig wird der Plan aber erst mit sechs Korrekturen am Code-nahen Teil: Kandidaten ohne Schemaänderung in eigener Art statt in `content` (GA-05, GA-21), Vektoren getrennt, binär und nie im Backup oder für sensible und entzogene Fotos (GA-04, GA-15, GA-16, GA-19), das App-Repo als Vertrauensanker des Manifests (GA-06, GA-07), `mac-proof.yml` und eine Selbstprüfung im Diagnosebericht als Paritätsweg (GA-10, GA-11), Oracle nicht als Voraussetzung (GA-12) und AI-02 als bestehende Eigentümerregel statt als Forschungs-P0 (GA-01, GA-02); dazu die richtige Reihenfolge, weil es Gerätebelege nur aus `main` gibt (GA-25). Ohne Gerätemessung und ohne zugelassene natürliche Fotos bleibt jedes Paket jenseits der Varianten A und B blockiert; das sollte der Plan offen als Stand sagen, statt es über acht Umgebungszeilen zu verteilen.

