# Albumist — Produktnahe P1-Forschungskampagnen
13.12.2026 · Ausführungsentwurf · keine neue operative Freigabe

Fuchs hat P0-Arbeit vorerst zurückgestellt, P1-Vorbereitung beauftragt, unnötige Vertagungen untersagt und die separate Datensatzqualifizierung für Entwicklung abgeschafft. [Aktuelle Regel](https://github.com/fuxinger/Albumist-Research/blob/882b5be1f5600b633dfa546b8427ee39bef25bc2/governance/REVIEWED_SAMPLE_PLAN.md) gilt. Diese Datei ist kein zweites Backlog und ändert weder C01–C12 noch T01–T14, E-1–E-17, den Release-Freeze oder die gepinnte Master-Übergabe. B-01 bleibt: keine wissenschaftlich bestätigte Verpflichtung. Keine private Daten, manuelle Medienprüfung, persönlichen Zusatzkosten, neue CI/Automationen, App-Änderung oder Jobstarts. Bestehende ausführbare Gates nicht umgehen. Die laufende Original-Claude-Gegenprüfung bleibt unverändert.

## 1. Drei kompakte Kampagnen, nach Produktnutzen

| Kampagne | Frage und konkrete Lieferung | Bestehende Zuordnung | Ausführungsweg nach bestehender Autorisierung |
|---|---|---|---|
| P1-FF1 | Erkennen die bestehenden Reise-Regeln auch kombinierte Grenzfälle zuverlässig? Fehlende Szenarien plus reproduzierbare Regressionen, keine neue Reise-Engine. | C05/C07, T08/T09, I1a | Bestehende Swift-Core-Tests im App-Strang, kein Oracle; Research vorbereitet Testfallbeschreibung, App-Auftrag ausschließlich Fuchs. |
| P1-FF2 | Wo liefert Apple Vision ein verwertbares, wo ein fehlendes/mehrdeutiges Signal? Schmaler Label-/Utility- und Suchvergleich, Originalpfad als Referenz. | C06/C09, T02/T10/T11, I2 | Apple-baseline erst auf tatsächlicher Apple-Runtime (E-3); Linux/Simulator nur Tests der Signalverarbeitung; keine App-Integration. |
| P1-OCR | Verbessert vorhandene OCR-/Utility-Logik die Dokumentbehandlung ohne unnötige Modellkosten? Gepaarte technische Kontrollen mit bekannten synthetischen Referenzen. | C05/C09, T06/T07, I3 | Bestehender zulässiger Entwicklungsweg, zunächst vorhandene Fixtures; kein neues Modell, keine App-Änderung, kein neuer Providerauftrag. |

Reihenfolge: FF1 zuerst, FF2 parallel vorbereitbar, OCR nur für konkrete offene Frage statt vorhandenen historischen Fraktur-Versuch zu wiederholen. Keine neue verbindliche Portfolioentscheidung E-2/E-14. Kein Start, solange betreffende Befugnis/Stopregel nicht vorliegt. P0 bleibt unangetastet.

## 2. FF1 — konkrete Szenariobeschreibungen, keine doppelte Testentwicklung

App-Basis cca53fa7dd995fa752735da4bbf5031a0b49564a. Bestehende Tests sind als Quellcode vorhanden; hier nicht ausgeführt. Vorhandene Erwartungen wiederverwenden, nicht neu erfinden.

| Bestehender Fall / belegte Tests | Konsequenz für neue Arbeit |
|---|---|
| [TripTests.swift:20–60](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripTests.swift#L20-L60) wiederholte Besuche, Tages-/Wochenendtrip, Roadtrip, wenige Heimfotos | Kein separater neuer Test pro Grundfall. |
| [TripTests.swift:100–168](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripTests.swift#L100-L168) Heimat, lange Reise, Umzug, fehlendes GPS/Screenshots, Split/Merge und Identität | Korrektur- und Mitgliedschaftsinvarianten übernehmen. |
| [TripTests.swift:168–218](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripTests.swift#L168-L218) Datumsgrenze/Pazifik | Keine zweite geografische Engine. |
| [TripTimeZoneTests.swift:74–176](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripTimeZoneTests.swift#L74-L176) Sommer-/Winterzeit, Mitternacht und Zeitzonen | Bestehenden Kalendervertrag als Referenz verwenden. |
| [TripTimeZoneTests.swift:224–264](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripTimeZoneTests.swift#L224-L264) Besuche, mehrere Stops, Tage ohne Fotos | Kombinationsfälle nur bei Lücke. |
| [TripHomeInterludeTests.swift:32–151](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripHomeInterludeTests.swift#L32-L151) Heimfotos während Reise, Heimkehr, Heimflug | Kein neuer Grundfall für Heimkehr. |
| [TripDetectorStopTests.swift:34–70](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripDetectorStopTests.swift#L34-L70), [TripChangeLedgerTests.swift:32–120](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Tests/AlbumistCoreTests/TripChangeLedgerTests.swift#L32-L120) Abbruch, gespeicherte Korrekturen und Aktualisierung | Lifecycle- und Korrekturschutz beibehalten. |

Kandidaten für gezielte Kombinationsregressionen (keine Behauptung, dass diese im gesamten App-Repo fehlen; der App-Strang prüft vor Ergänzung gezielt die jeweilige Kombination):

| Fall | Fiktive Eingabe, unabhängig von Detector-Ausgabe | Erwartung / Bewertung |
|---|---|---|
| F1-K1 | Mehrtägige Reise, zwei Städte in zwei Ländern, Zwischenstopp, Rückkehr; zweite Reise in eine der Städte nach belegter Heimphase | Zwei unabhängige Reisen gemäß bestehender Heimkehr-/Stop-Entscheidungen; Zwischenstopp nicht automatisch separate Reise. Erwartete Asset-Gruppen explizit festlegen. |
| F1-K2 | Zeitumstellung plus fehlendes GPS an einzelnen Tagen und unsortierte Ankunft derselben Assets | Bei identischem finalem Eingang Reihenfolgeinvarianz soweit bestehender Vertrag; keine neue Zuordnung ohne hinreichende Daten, keine Dokument-/Screenshot-Zuordnung entgegen bestehender Regel. |
| F1-K3 | Datumsgrenze, verschiedene Zeitzonen, lokale Kalendertage, editierte Zeitangabe | Chronologie und Kalendertage anhand unabhängig berechneter UTC-/IANA-Zeitumrechnung; keine erfundene Route oder fest angenommene Nutzerabsicht bei Widerspruch. |
| F1-K4 | Nutzer-Split/Merge, danach zusätzliche Fotos derselben Reise und erneuter Analyse-/Refresh | Bestehende explizite Korrektur bleibt wirksam; identische finale Eingabe ist reproduzierbar, keine behauptete stabile ID über ausdrücklich geänderte Identitätsbedingungen hinaus. |
| F1-K5 | Unvollständige GPS-/Zeitangaben und widersprüchliche Heimatindizien | Bestehende Unknown-/Abstention-/Rückfalllogik, keine unzulässige Sicherheit; bei nicht eindeutig entschiedener Produkterwartung nur dokumentierter Befund, keine neue Soll-Regel. |

Quellen: REF-P1-01 GeoNames und REF-P1-02 Natural Earth, siehe [ausgewählte Quellen](https://github.com/fuxinger/Albumist-Research/blob/c5c9ebdfb1f281f9f31431af301c9a8ba6f6c9e8/research/datasets/INDEPENDENT_REFERENCE_CANDIDATES_20261213.md). Für diese Testfälle reichen vorhandene synthetische App-Fixtures und öffentlich dokumentierte Orts-/Zeitzonenreferenzen. Kein zusätzlicher Download, falls die bestehende Fixture-Koordinate ausreicht. Erwartete Reisegruppen vor Detector-Ausführung definieren; bei mehrdeutiger Produkterwartung bestehende E-Entscheidung referenzieren statt neue Wahrheit ableiten. Kein persönlicher GPS-Verlauf.

**Technische Abnahme:** bestehende Tests unverändert grün, neue tatsächlich fehlende kombinierte Fälle mit erwarteten Asset-Gruppen/Zeiten, unerwartete Split-/Merge-Anzahl, deterministische Wiederholung bei identischen Inputs, kein Verlust bestehender Nutzerentscheidungen. Ein bestätigter Fehler führt zu kleinster Korrekturhypothese; keine Schwellenänderung gegen die Produktregel. Keine reale Reiseerkennungsquote aus fiktiven Fällen. Vorhandene Swift-Teststrecke genügt; späterer gezielter Befehl im autorisierten App-Checkout z.B. swift test --filter TripTimeZoneTests (Testnamen/Toolchain am tatsächlichen HEAD abgleichen), anschließend bestehende betroffene Pflichtgruppen. Kein App-Write durch ChatGPT.

## 3. FF2 — Vision und wiederverwendbare Signale

Quellanker: [VisionAnalyzer.swift](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/App/Albumist/Platform/VisionAnalyzer.swift), [AnalysisContracts.swift](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Sources/AlbumistCore/Analysis/AnalysisContracts.swift), [FactsAssembler.swift](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Sources/AlbumistEngine/FactsAssembler.swift), [PreviewPicker.swift](https://github.com/fuxinger/albumist-ios/blob/cca53fa7dd995fa752735da4bbf5031a0b49564a/Sources/AlbumistCore/Proposals/PreviewPicker.swift). VisionAnalyzer.swift:347–353 zeigt optionales Utility-/Ästhetiksignal. App-Integrationsplan IP-05/08/09/17 bleibt maßgeblich; keine P0-Korrekturarbeit.

1. Baseline A bestehender Vision-Pfad, unverändert. Technische Verarbeitung bereits erzeugter, nicht-sensitiver Label-/Utility-Fixtures kann vorhandene Swift-Tests nutzen. Keine Aussage über Apple-Klassifikatorgüte aus solchen Fixtures.
2. REF-P1-05 Smithsonian und REF-P1-06 Met für eng begrenzte, zulässig dokumentierte nichtpersonale Objektgruppen; vorhandene Labels nur entsprechend ihrer Semantik verwenden. Nichtpersonale Quellenbasis und Rechte einmal nutzen; keine separate Qualifizierung. Wo die Referenz nur positive Objektbezeichnung liefert, bekannte Treffer/Abdeckung/Abstention auswerten, nicht unannotierte Labels als negative Fälle zählen.
3. Konkrete Vergleichshypothesen: A heutige Regeln; B gleiche Vision-Ausgaben mit einer nachvollziehbaren Kalibrierungs-/Unknown-Variante als isolierter Entwicklungsvorschlag, erst nach tatsächlichem Befund. Keine neue C/D-Modellkampagne ohne nachgewiesenen Bedarf. Kein zusätzlicher Smoke bereits belegter Modelle.
4. Ergebnis: Label-Mapping und Abdeckung, belegte Fehl-/Unknown-Zustände, technische Wiederholbarkeit, tatsächliche lokale Laufzeit nur wo gemessen. Keine Annahme dass Katalog-/Museumsmaterial natürliche Reisefotos repräsentiert. Wissenschaftliche Kalibrierung, unabhängige Referenz und echte native Ressourcenmessung erst für Produkt-/Überlegenheitsbehauptung; E-1/E-3/E-10/E-17 unverändert.

**Ausführung:** bestehende App-Core-Tests zur Signalverarbeitung; echter Apple-Vision-Arm nicht durch Linux- oder Simulator-Smoke ersetzt. Apple-Runtime und Freigabe nicht bestätigt. Kein Oracle-Start für App. Keine neue Speicherung, keine Medienübertragung, kein manuelles Betrachten. Erste sinnvolle Lieferung nach Freigabe ist ein kompakter Befund mit tatsächlicher Baseline, nicht ein Modellmanifest.

## 4. OCR — fokussierte technische Dokumentkontrollen

[Vorhandenes T07-Protokoll](https://github.com/fuxinger/Albumist-Research/blob/c5c9ebdfb1f281f9f31431af301c9a8ba6f6c9e8/research/datasets/T07_INDEPENDENT_OCR_PROTOCOL_20261213.md) bleibt für historische Fraktur-Replikation separat. Vorhandene Mannheim-Entwicklung nicht wiederholen. Neue Frage nur: Utility-/Texterkennung bei modernen, künstlichen Dokumenten und üblichen Degradierungen.

- Inputs: vorhandene zulässige synthetische Fixtures zuerst; REF-P1-11 kostenloser deutscher Belege-40-Sample, REF-P1-08 InvoiceOCR-Synth nur wenn vorhandene Fixtures die Frage nicht abdecken. Keine realen persönlichen Dokumente, kein kostenpflichtiger Download, kein externer Generierungsdienst. Dokumentierte fiktive Quelle nutzen; automatisiert unzulässige Daten ausschließen.
- Vergleich: vorhandener OCR-Pfad als A; gleicher Input und eine konkrete, belegbar sinnvolle Vorverarbeitungsvariante als B, z.B. Orientierung/Geometrie oder vorhandener Fallback, nur falls passende Implementierung bereits existiert. Kein neuer Modellvergleich nur wegen vorhandener Kapazität.
- Messung: gepaarte exakt gelabelte Felder, Fehler/Abstention, technische Ausfälle, Degradationsvergleich derselben Basisvorlage. CER/WER nur bei echter vollständiger Transkriptionsreferenz. Kein OCR-Qualitätsurteil aus Feldlabels allein. Keine manuelle Sichtung.
- Ergebnis: ein konkreter technischer Befund und gegebenenfalls Kandidatenempfehlung, mit gleicher Datenbasis und ausgewiesenen Einschränkungen. Nicht als realer Dokumentnutzen oder App-Freigabe interpretieren.

## 5. Ausführung ohne neue Bürokratie

Für später autorisierte Entwicklungsarbeit genügt vorhandener Task-/Testbeleg: Frage, vorhandene Quelle/Scope, Code-/Runtime-Pin, tatsächliches Ergebnis und Einschränkung. Keine eigene Datensatzqualifizierungsphase, kein neues Manifest für einfache Regeltests, keine neue Quellenfreigabe für unveränderten zulässigen Bestand. Notwendige Mindestchecks im normalen Ingest. Für konfirmatorische Aussage separate tatsächliche Evidenz gemäß aktueller Regel, nicht vor Entwicklungsbeginn als pauschaler Blocker.

Bestehende Research-Schnittstellen und App-Workflows bleiben unverändert. Die aktuell noch strenge automated_input_preflight.py ist nicht durch eine Dokumentänderung vereinfacht; kein PASS fingieren, kein Gate umgehen. Nutze tatsächlich kompatiblen bestehenden Weg oder benenne konkrete Code-Inkompatibilität für autorisierte, gezielte spätere Änderung. Kein Oracle-Startbudget-/Recovery-Auftrag (P0 zurückgestellt), keine zusätzlichen Jobs, keine Live-Providerrechte/Quoten behauptet. Keine neue Agenten-/Rollenentscheidung vor Original-Claude. Kein zweiter Research- oder App-Dispatcher.

## 6. Übergabe an gemeinsame Masterprüfung

P1-Quellenauswahl vollständig entschieden, Kampagnen vorbereitet. Kein eigener wissenschaftlicher Fortschritt behauptet. Der einzige neue normative Policy-Delta seit dem Handoff ist [Abschaffung der separaten Entwicklungs-Datensatzqualifizierung](https://github.com/fuxinger/Albumist-Research/blob/882b5be1f5600b633dfa546b8427ee39bef25bc2/governance/REVIEWED_SAMPLE_PLAN.md); diese Änderung separat an Original-Claude geben, damit seine Prüfung die neue Fuchs-Vorgabe berücksichtigt. Die drei Auditberichte, die Master-Übergabe und sämtliche gepinnten Befunde bleiben unverändert. Die übrigen offenen Eigentümerentscheidungen werden nicht eigenmächtig beantwortet. Keine weiteren Vorbereitungsdokumente für dieselben Fragen; in einem freigegebenen Auftrag konkret umsetzen oder tatsächlich belegten Blocker benennen.
