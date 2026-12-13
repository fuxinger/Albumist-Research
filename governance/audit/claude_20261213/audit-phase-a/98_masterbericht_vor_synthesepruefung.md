# Albumist: Unabhängiges Master-Audit, Phase A

Stand der Quellen und des Berichts: 13. Dezember 2026. Nur lesend erstellt: keine Commits, Pull Requests, CI-Läufe,
Ressourcen oder Kosten. Ablage außerhalb der Repositories in `/mnt/project-files/audit-phase-a/`; der Ordner wird
mit `SHA256SUMS` eingefroren und ist die Phase-A-Fassung für die Gegenprüfung durch ChatGPT.

| Rahmen | Inhalt |
|---|---|
| Auftrag | `governance/audit/CLAUDE_MASTER_HANDOFF_EFFICIENT.md` (Research `main` 7d70ddb) und eingefrorenes Mandat `CLAUDE_INDEPENDENT_AUDIT_20261213.md` (Commit 201f550); alle 40 Blob-Hashes des Mandats bestätigt |
| Gepinnte Stände | iOS `cca53fa7dd99` (= `main`; Tree gleich dem Kopf von PR #123, 0264697) · Research `0ad28eab2f57` · ungemergter Medienzweig `automation/media-evidence-v1` `434072b67a1e` (PR #4, offen) |
| Hauptprüfer | Claude Opus 5.5 (`claude-opus-5-5`), Denkstufe max laut Sitzungseinstellung; von innen nicht unabhängig verifizierbar |
| Gegenprüfung 1 | eigener Kontext, Modell Fable, Denkstufe max (Agent-Aufruf), etwa 224.000 Tokens, 43 Werkzeugaufrufe; Ergebnis in `08_gegenpruefung.md` |
| Gegenprüfung 2 | Synthese-Prüfung, siehe `08_gegenpruefung.md`, Abschnitt 2 |
| Dateien | `01` Quellen- und Abdeckungsmatrix (3.787 Zeilen) · `02` Inventar (477) · `03` Verpflichtungen (1.876) · `04` Suites T01–T14 · `05` Produktanforderungen (25) · `06` Befundregister (30 Befunde, CSV und JSON) · `09` Fortsetzungspunkt · `skripte/` |

Evidenzklassen dieses Audits: **K0** nur Entwurf · **K1** Code oder Route vorhanden · **K2** lokal erzeugte
Softwarekontrolle oder Linux-Proxy · **K3** CI-Test im Simulator mit synthetischen Daten · **K4** Experiment auf
zugelassenen echten Daten · **K5** eingefrorener unabhängiger Holdout · **K6** native Gerätemessung · **K7** unabhängige
externe Begutachtung. Keine Aussage in diesem Bericht erreicht K4 oder höher, weil kein solcher Nachweis zugänglich war.

---

## A. Kurzfazit

**Gesamtbild.** Die iPhone-App ist beim Schutz der Fotos sorgfältig gebaut und ungewöhnlich ehrlich dokumentiert, aber
auf echten Geräten unvermessen. Die Forschung hat eine strenge Begriffs- und Torarchitektur, aber noch kein einziges
wissenschaftlich belastbares Ergebnis, keinen implementierten Weg zu einem positiven Datenschutz-Nachweis für
natürliche Fotos und eine
Infrastruktur, die am 06.01.2027 ausläuft. Zwischen beiden fehlt die Brücke: Der Hebel, der die App in Version 1
ohne Umfangsänderung verbessern könnte (Kalibrierung der Apple-Vision-Schwellen), ist in der Forschung zuletzt gereiht.

| Bereich | Stufe | Kernaussage | Befunde |
|---|---|---|---|
| Forschung: Aussagekraft | **kritisch** | 0 von 1.876 Verpflichtungen und 0 von 53 Paketen bestätigt; kein natürliches Foto zugelassen | B-01 |
| Forschung: Datenweg und Tore | **hoch** | kein implementierter Datenschutz-Nachweis für natürliche Fotos; Freigaben ohne unabhängigen Vertrauensanker; Holdout-Frische nur per Datei-Hash | B-02, B-03, B-07 |
| Forschungsinfrastruktur | **hoch**, Frist 06.01.2027 | Oracle-Testzeitraum, Selbstabschaltung, Boot-Volume wird nicht erhalten, kein Wiederherstellungstest; Task-Kanal ohne Isolation | B-04, B-05, B-06 |
| Forschungsumfang | **hoch** | Pflichtumfang mit 0 EUR absehbar nicht erreichbar (Hypothese); direkter Produkthebel ungenutzt | B-10, B-11 |
| App: Fotoschutz, Datenschutz, Käufe | **niedrig bis mittel** | im gelesenen Code stark und gegengeprüft; statischer Wächter fehlt | B-14 bis B-18, S-01 bis S-04 |
| App: Qualität auf echten Geräten | **hoch** vor Einreichung | Laufzeit, Speicher, Energie, Wärme, Hintergrund unvermessen; Schwellen nicht an echten Fotos gemessen; Modellstand nicht festgehalten | B-21, B-10, B-30, B-13 |
| Produktsoll und Markt | **mittel** | Spezifikation hinter den Entscheidungen vom 01.12.; Mehrwert gegenüber kostenlosen Alternativen unbelegt | B-29, B-28 |
| Nachweise | **hoch** | Belegindex lag nicht vor; private Quittungen und Gerätedaten nicht zugänglich | B-20, B-22 |

**Beweisgrenzen.** Geprüft wurden Code, Register, Dokumente und CI-Metadaten der gepinnten Stände, dazu öffentliche
Primärquellen. Nicht zugänglich waren der datensparsame Belegindex, private Ausführungsquittungen (Oracle, Deepnote,
Kaggle, ChatGPT-Automationen), TestFlight, App Store Connect und Gerätemessungen. Im Container gab es kein Swift; die
App wurde nur über CI-Belege und Codelektüre beurteilt, davon nur Ausschnitte der rund 1.000 Swift-Dateien. Medien
wurden nicht angesehen. Daraus folgt: **keine Release-Freigabe und keine wissenschaftliche Freigabe**, auch nicht
teilweise. Die Zahl der Tests (4.070 Swift-Testing-Fälle, 89 XCTest-Funktionen) ist kein Qualitätsbeleg.

**Die fünf wichtigsten Schritte** (Abschnitt E): (1) Stoppregel für Forschungsaussagen (B-01). (2) Entscheidung über
den Datenschutzweg für natürliche Fotos (E-1, B-02). (3) Sicherung und Wiederherstellungstest vor dem 06.01.2027 (B-04).
(4) Forschungspriorität 1: Original und Apple Vision kalibrieren, mit festgehaltenem Modellstand (B-10, B-30).
(5) Vor der Einreichung: native Gerätemessung gegen vorab festgelegte Grenzen und statischer Fotoschutz-Wächter
(B-21, B-14).

---

## B. Abdeckung

### B.1 T01–T14 (Einzelheiten in `04_suites_T01_T14.csv`)

Für jede Suite gilt im Forschungsregister `partial_existing_route_not_confirmatory`; wissenschaftlich bestätigt ist
in keiner Suite etwas. Die Produktspalte beschreibt, was die App tatsächlich tut.

| Suite | Pflichten | Forschung (Klasse) | App: Umsetzung (Klasse) | Wichtigster fehlender Nachweis | Nächste Prüfung | Befunde |
|---|---|---|---|---|---|---|
| T01 Import/Formate | 32 | Tore nur Pillow-Formate (K1–K2) | PhotoKit-Metadaten, Analyse auf Vorschaubildern (K3) | Formatmatrix auf dem Gerät | native Formattests | B-12, B-21 |
| T02 Objekt/Szene | 153 | Vision-Arm geplant, zuletzt (K1) | Vision-Klassifikation, Schwellen 0,8/0,55/0,35 (K3) | Precision/Recall auf echten Fotos | Kalibrierung mit Revisionsangabe | B-10, B-30 |
| T03 Ähnlichkeit | 101 | großer Kandidatenpool (K1) | nur Serien über `burstIdentifier` (K3); visuell K0 | Produktbedarf | nur bei Bedarf; Vision-FeaturePrint als einfachste Alternative | B-11 |
| T04 Technische Qualität | 84 | IQA-PyTorch blockiert (K1) | Vision-Ästhetikwert (K3) | Treffer auf echten Fotos | mit B-10 | B-10, B-24 |
| T05 Ästhetik | 84 | Primärmetrik menschliches Urteil, unzulässig (K0–K1) | wie T04 (K3) | zulässiger Validierungsweg | E-9 | B-27 |
| T06 Dokumente | 109 | Teilroute (K1) | Text, Barcodes, minimierte Speicherung (K3) | Trefferquote echter Dokumente | mit B-10 | B-10 |
| T07 OCR/Layout | 79 | Ausführung nur privat behauptet (K1) | Vision-Texterkennung (K3) | Ausführungsbeleg, Erkennungsrate | Belegindex, dann B-10 | B-20, B-10 |
| T08 Orte | 99 | Teilroute (K1) | GPS, optionale Ortsnamen über CLGeocoder (K3) | Offline und Ortsnamen auf dem Gerät | Flugmodus-Test (D.3) | B-17, B-21 |
| T09 Ereignisse/Reisen | 112 | keine echten Referenzen (K1) | Reisen-Erkennung mit Zuhause-Regeln (K3) | Trefferquote an echten Mediatheken | Tester-Vergleich | B-21, B-28 |
| T10 Alben | 284 | Teilroute (K1) | geschlossene Operationsmenge, Rückgängig mit Guards (K3 plus Code, gegengeprüft) | Rückgängig auf dem Gerät mit iCloud | Wächter, natives Szenario | B-14, B-15, B-16 |
| T11 Suche | 207 | Teilroute (K1) | Labels ab 0,5, Himmel ab 0,9 ungemessen (K3) | Precision@k auf echten Fotos | B-10; test1b beheben | B-10, B-13, B-30 |
| T12 Video | 123 | Tore lehnen Video ab (K0) | Videos werden nicht analysiert (K0, nicht im Umfang) | – | zurückstellen (E-2) | B-11, B-12 |
| T13 Film | 240 | Primärmetrik menschliches Urteil, unzulässig (K0–K1) | Reisefilm mit 3D-Karte, Saliency (K3) | Bildrate, Akku, Nutzerurteil, Abnahmekriterien | D.3, B-28, E-9 | B-21, B-27, B-28, B-29 |
| T14 Lebenszyklus/Ressourcen | 169 | Linux-Proxys (K2) | Etappen, Pausen, Hintergrund, Journal (K2/K3) | alle Gerätemessungen | Protokoll D.3 | B-13, B-21 |

### B.2 Inventar, Kandidaten, drei Runden und Altanforderungen

- **477 Einträge** = 432 Pool + 22 Hypothesen (Hybride) + 23 Altbaselines; davon 416 `planned_identity_and_eligibility`,
  36 `partial_route_review_required`, 22 geplante Hypothesen, 3 blockiert (MobileCLIP2, MobileCLIP, IQA-PyTorch).
  Eigentümer-Pool: 432 von 432 `intake_only` (390 Eignung offen, 40 nur Referenz, 1 separate Gewichtsprüfung,
  1 blockiert). Jede Zeile hat in `02` und `03` einen Prüfstatus; einzeln geprüft wurden Identität, Lizenz und Lauf
  nur für die in B-24 genannten Kandidaten.
- **1.876 Verpflichtungen**, Summe der Suite-Spalte oben; maschinell gegen das Originalregister nachgezählt.
- **Drei Runden:** keine Runde hat begonnen; das Startpaket von Runde 1 ist durch offene Tore gesperrt. Die
  Mindestbedingungen der Runden 2 und 3 (mindestens 10 neue unabhängige Methoden, 10 weitere KI-Methoden, frische
  Holdouts) sind im Code nur schwach durchgesetzt (B-07, B-08).
- **Altanforderungen:** 23 Altbaselines (unter anderem ResNet50, Tesseract, klassische Verfahren) sind im Inventar.
  Für CP/BX, FND/V/F/R25, U2 und die 34 historischen Stufen gibt es im Pin kein maschinenlesbares Originalregister (B-22).
- **Ältere gegen neuere Vorgaben:** Die numerischen Mindestmengen 10k/30k/2k sind seit 11.12. abgelöst
  (`REVIEWED_SAMPLE_PLAN.md:2`), stehen aber noch als nicht absenkbare Werte in Matrix und Validator (B-09). Seit 13.12.
  gibt es keine manuelle Bild- und Filmprüfung mehr (`REVIEWED_SAMPLE_PLAN.md:7-15`); das kollidiert mit den
  Primärmetriken von T05 und T13 (B-27). Die Revision von METHODIK vom 11.12. hebt kategorische Ausschlüsse auf, ohne
  etwas zu genehmigen; das Audit liest sie so.

### B.3 Produktanforderungen (Einzelheiten in `05_produktanforderungen.csv`)

| Anforderung | Stand | Klasse | Befunde |
|---|---|---|---|
| AK-1 Keine Operation löscht, verändert oder kopiert Originale | für Planoperationen bestätigt; ein Löschpfad nur für eigene Beispielfotos; kein statischer Wächter | K3 plus Code | B-14, B-16 |
| AK-2 Ohne Bestätigung keine Änderung | im gelesenen Umfang bestätigt (Planvorschau, iOS-Dialog, Kurzbefehl nur Analyse); Hintergrundlauf nicht im Code geprüft | K1/K3 | B-14 |
| AK-3 Jeder Plan rückgängig machbar | Guards im Code; Grenzen dokumentiert; Altplan-Hypothese | K3 plus Code | B-15 |
| AK-4 Ergänzen statt duplizieren | `MatchingTests` vorhanden; Regeldokument nicht gelesen | K3 | – |
| AK-5 Analyse unterbrechbar und fortsetzbar | Tests vorhanden; ein Fortsetzungstest nur meldend | K3 | B-13, B-21 |
| AK-6 Nur Koordinaten verlassen das Gerät | keine eigene Netzwerkkommunikation gefunden; Soll widerspricht PRIVACY.md | K1 | B-17 |
| Abläufe 1–8, Kurzbefehl, Atlas, Apple Intelligence, Kauf | UI- und Kerntests vorhanden (K3); im Detail geprüft nur Kurzbefehl und Kauf | K1–K3 | B-29 |
| Umfangsausnahmen Reisefilm, Reisepass, Startseite „Reisen“, Städte-Alben | Code vorhanden; keine Abnahmekriterien in der Spezifikation; keine Gerätemessung | K1–K3 | B-21, B-28, B-29 |

### B.4 Abgleich vor Abschluss

Alle 14 Suites, alle 1.876 Verpflichtungen, alle 477 Einträge und 25 Zeilen Produktanforderungen haben in `02` bis
`05` einen dokumentierten Prüfstatus. Ergebnis: 0 wissenschaftlich bestätigt; die App erreicht höchstens K3.
Widersprüche: B-06 (Infrastruktur gegen IaC-Beschreibung), B-09 (30k gegen 11.12.), B-16 und B-17 (Regeltext gegen
Verhalten), B-26 (Freigaberegel), B-27 (Primärmetrik gegen 13.12.), B-29 (Spezifikation gegen 01.12.).

---

## C. Befundregister (Übersicht; alle Felder in `06_befundregister.csv` und `.json`)

**Fehler oder Widersprüche (belegt):** B-03 Tore ohne Vertrauensanker (hoch, P1) · B-05 Task-Kanal ohne Isolation,
Selbstermächtigung möglich (hoch, P1) · B-06 Tailscale-Dashboard gegen „no-inbound“ (mittel, P2) · B-07 Holdout-Frische
nur per Datei-Hash (hoch, P2 vor Runde 2) · B-09 30k-Werte und veraltete Quittung (niedrig, P2) · B-16 Löschpfad für
Beispielfotos gegen absoluten Regeltext (niedrig, P3) · B-17 Abnahmekriterium Datenabfluss gegen PRIVACY.md (niedrig, P3)
· B-26 Eintrag ohne Eigentümerfreigabe (niedrig, P3) · B-27 T05/T13 gegen Verbot manueller Prüfung (mittel, P1) ·
B-29 Spezifikation hinter den Entscheidungen (mittel, P2).

**Risiken oder Lücken (belegt):** B-01 nichts bestätigt (kritisch, P0) · B-02 kein Datenschutzweg (hoch, P0/P1) · B-04
Oracle-Frist ohne Wiederherstellung (hoch, P1) · B-08 Methodenzahl über Selbstdeklaration (niedrig, P3) · B-10
Vision-Kalibrierung ungenutzt (hoch, P1) · B-12 iPhone-Formate in den Toren (mittel, P2) · B-13 zwei Tests nur meldend
(mittel, P2) · B-14 kein statischer Fotoschutz-Wächter (mittel, P1) · B-18 Tester-Screenshots auf GitHub-Runnern
(niedrig, P2) · B-19 Audit-Token mit Schreibrechten (niedrig, P3) · B-23 Namensnennung je Datei (niedrig, P3) · B-24
Rechte für rund 90 % offen (mittel, P2) · B-25 Quittungen ohne Abhängigkeitsversionen (niedrig, P3) · B-30
Vision-Modellstand nicht festgehalten (mittel, P2).

**Hypothesen:** B-11 Pflichtumfang mit 0 EUR nicht erreichbar (hoch, P1) · B-15 Altplan ohne Guards (niedrig, P3) ·
B-28 Mehrwert gegenüber Alternativen unbelegt (mittel, P2).

**Nicht prüfbar:** B-20 Ausführungsbelege (hoch, P1) · B-21 Gerätemessungen (hoch, P1) · B-22 Altregister (mittel, P2).

Zählung: kritisch 1, hoch 9, mittel 10, niedrig 10.

### Eigenständige positive Befunde

- **S-01 Fotoschutz-Architektur.** Geschlossene Operationsmenge (`Sources/AlbumistCore/Planning/ChangePlan.swift:18-28`);
  Löschen nur eigener Alben und nur mit Guards (`ChangeExecutor.swift:758-785`, Rückgängig 1225-1300); erneute Zählung
  im Änderungsblock, Rücklesen und iOS-Dialog (`App/Albumist/Platform/PhotoKitLibrary.swift:600-720`). Von der
  Gegenprüfung bestätigt.
- **S-02 Keine stillen Änderungen** im geprüften Umfang: Der Kurzbefehl „Neue Fotos sortieren“ startet nur die Analyse
  (`App/Albumist/App/Shortcuts.swift:5-23`).
- **S-03 Datenschutz.** Kein eigener Netzwerkcode im Muster-Scan; Online-Ortsbestimmung nur nach Zustimmung
  (`SystemServices.swift:33-62`); Manifest „keine erhobenen Daten“ stimmig mit Apples Regel (EV-W-0004);
  Tester-Feedback wird verschlüsselt, der Klartextmodus ist gesperrt, solange das Repo öffentlich ist (`asc-feedback.yml`).
- **S-04 Käufe.** Nur verifizierte Transaktionen; die Testfreischaltung existiert nur in DEBUG-Builds.
- **S-05 Barrierefreiheit automatisiert.** Apples Audit lässt den Test bei Kontrast, abgeschnittenem Text, zu kleinen
  Trefferflächen und fehlenden VoiceOver-Beschreibungen scheitern (`App/AlbumistUITests/AccessibilityUITests.swift:16-20`),
  dazu eigene Prüfungen des Bedienbaums; Reduce Motion und Kontrast in den Bildtests.
- **S-06 Ehrliche Selbstauskunft.** `docs/KNOWN_LIMITATIONS.md` nennt fehlende Gerätetests (472-474), die Journal-Grenze
  (513-520) und PhotoKit-Grenzen (475-512); `docs/AI_PIPELINE.md:48` nennt den ungemessenen Wert 0,9; die Register setzen
  `scientifically_passed` auf 0; die Quittungen des Medienzweigs nennen die offene Producer-Authentizität selbst.
- **S-07 Forschungs-Tore fail-closed und reproduzierbar.** Lokal nachgestellt: 18 + 20 + 16 Tests grün (Python 3.13.18,
  Pillow 13.0.0); Holdout im automatischen Pfad verboten; Lizenzfelder für alle 135 öffentlichen Medien; die Sperren der
  MobileCLIP-Familie stimmen mit der Primärquelle (EV-W-0005).
- **S-08 Abwärtskompatibilität.** Upgrade-Tests mit Datenbanken älterer Builds (Fixtures `UpdateFromBuild41`, `…48`).

---

## D. Bewertungen

### D.1 Methodik, Daten und Modelle

Auf dem Papier ist die Methodik strenger als üblich: Sie trennt Soll, geplant, ausgeführt und bestätigt, kennt
Gruppen- und Quelltrennung, unabhängige Holdout-Quellen, Stufen 0 bis 5 und Freigabetore für Rechte, Datenschutz,
Laufzeit und native Eignung. Die bindenden Engpässe liegen woanders:

1. **Zulässige Daten und Referenzen.** Kein natürliches Foto ist zugelassen; der automatische Pfad (PR #4) gilt nur
   für Entwicklung und Validierung. Veröffentlichte Referenzannotationen sind erlaubt, aber noch keine zugelassen (B-02).
2. **Vertrauen in Freigaben.** Freigaben sind selbst gesetzte Werte ohne unabhängigen Anker (B-03); Holdouts sind nicht
   an das Korpus gebunden (B-07); die Methodenzählung ist deklarativ (B-08).
3. **Statistische Aussagekraft.** Laut privatem Beleg (unverifiziert, B-20) behalten 34 von 60 Konzepten mindestens
   5 positive und 5 negative Gruppen. Mit so wenigen Gruppen sind gruppenweise Konfidenzintervalle breit; kleine
   Unterschiede zwischen Modellen sind nicht auflösbar. Nötig ist je Produktfrage eine Power-Abschätzung mit vorab
   festgelegtem kleinstem relevantem Effekt, bevor Daten beschafft werden.
4. **Mehrfachtests.** 477 Kandidaten über bis zu 14 Aufgaben und drei Runden erzeugen ohne vorab festgelegte
   Primärendpunkte praktisch sicher falsche „Sieger“. Empfohlen: je Produktfrage ein Primärendpunkt, alles andere
   explorativ, hierarchisches Testen oder Holm- beziehungsweise Benjamini-Hochberg-Korrektur.
5. **Negative und Einwilligung.** Unbekannte Labels sind keine Negativbeispiele, Schweigen eines Detektors ist keine
   Einwilligung. Die zweite Regel ist seit 13.12. festgeschrieben. Wie die „negativen Gruppen“ des Filters entstanden
   sind, ist nicht belegt; das muss der Belegindex zeigen.
6. **Leakage.** Datei-Hashes und Gruppenkennungen werden geprüft (`input_gate.py:58-64`). Ob nahezu gleiche Bilder
   über Splits hinweg erkannt werden (etwa per Wahrnehmungs-Hash), hat dieses Audit nicht geprüft.
7. **Verzerrung und Klassenabdeckung.** Ein Korpus ohne Personen bildet Reisen, Familie und Film schlecht ab (B-02);
   iPhone-typische Formate fehlen in den Toren (B-12). Die Produkttests sind synthetisch (K3) und sagen nichts über
   reale Verteilungen.
8. **Baselines und Ablationen.** Altbaselines sind vorhanden. Die für das Produkt entscheidende Baseline ist das
   unveränderte Original mit Apple Vision; sie ist zuletzt gereiht und ohne Laufzeit (B-10).
9. **Modell- und Versionspins.** TinyCLIP, DINOv2, SigLIP2 und torchvision sind mit Lizenz und Hash gepinnt; rund 90 %
   des Pools sind offen (B-24). Apple Vision hat keinen festgehaltenen Modellstand (B-30). Quittungen nennen keine
   Abhängigkeitsversionen (B-25).

### D.2 Alternative Forschungsdesigns und Prioritäten

| Design | Kern | Bewertung |
|---|---|---|
| **1 Entscheidungsgetriebenes Minimalportfolio (empfohlen)** | drei bis fünf Produktfragen mit Primärendpunkt, Rechenbudget in Stunden und Abbruchkriterium; alle übrigen Verpflichtungen `deferred` oder `reference_only` mit Begründung (die Matrix erlaubt das) | mit 0 EUR machbar; liefert Produktnutzen; verlangt E-2 |
| 2 Produktintegrierte Auswertung auf dem Gerät | Kennzahlen nur aggregiert, mit Einwilligung, im Diagnosebericht | passt zum Versprechen „Auswertungen verlassen nie das iPhone“; braucht E-9 und Eigentümerregeln |
| 3 Status quo | 477 Kandidaten, 14 Aufgaben, drei Runden, voller gemeinsamer Korpus | mit 0 EUR absehbar nicht erreichbar (B-11) |

Vorgeschlagene Produktfragen für Design 1, in dieser Reihenfolge:

- **F1 (T02, T11):** Sind die Vision-Schwellen für Themen und Suche richtig gesetzt? Arme: Original und Apple Vision.
  Maß: Precision bei fester Recall je Thema, gruppiertes Konfidenzintervall. Ergebnis: nur neue Schwellen, kein neuer
  Umfang. Laufzeit: macOS-Runner (E-3); Standard-Runner in öffentlichen Repos sind laut GitHub kostenlos (EV-W-0011),
  ob das gewählte macOS-Label dazu zählt, vorab in der Abrechnung bestätigen. macOS-Vision ist ein Stellvertreter;
  die Endprüfung geschieht auf dem iPhone.
- **F2 (T06, T07):** Treffen Dokument- und Bildschirmfoto-Alben? Daten: lizenzklare öffentliche Dokumentsätze.
- **F3 (T09):** Wie gut ist die Reisen-Erkennung? Synthetische Szenarien plus aggregierte Kennzahlen auf dem Gerät des
  Eigentümers, sofern E-9 das zulässt.
- **F4 (T05, T13):** Titelbilder und Film erst nach E-9.
- **F5 (für 1.1):** Schlägt ein lizenzklares Embedding-Modell Apple Vision bei Suche und Ähnlichkeit um eine vorab
  festgelegte Marge bei vertretbarer Gerätelast? Nur wenn ja, wird Architektur B (D.4) geprüft.

T03 (für v1 kein Produktbedarf belegt) und T12 (Videos sind in v1 nicht im Umfang) sollten bis zu einer
Produktentscheidung zurückgestellt werden.

### D.3 iOS-Risiken und vorgeschlagene native Tests

| Risiko | Beleg | Befund |
|---|---|---|
| R-1 Laufzeit und Speicher bei großen Mediatheken | nur synthetisch auf Linux: 100.000 Fotos in 54 s, 563 MB, ohne Bilderkennung (`KNOWN_LIMITATIONS.md:472-474`) | B-21 |
| R-2 Abschluss im Hintergrund | iOS entscheidet über die Laufzeit; nur im Simulator geprüft | B-21 |
| R-3 Wärme, Stromsparmodus, Akku | Pause und Fortsetzung nur simuliert; ein Test nur meldend | B-13 |
| R-4 Haltbarkeit des Journals | `synchronous = FULL` ohne `fullfsync`, Kosten ungemessen (`KNOWN_LIMITATIONS.md:513-520`) | B-21 |
| R-5 Modellwechsel durch iOS-Updates | Vision-Revision nicht festgehalten | B-30 |
| R-6 Ortsnamen | CLGeocoder veraltet (gelistet); Verhalten ohne Netz ungeprüft | B-17 |
| R-7 Reisefilm | 3D-Karte nur auf dem Mac vermessen; Bildrate und Akku auf dem iPhone SE ungemessen | B-21 |
| R-8 Sicherung und Wiederherstellen | auf neuem iPhone ungetestet (`KNOWN_LIMITATIONS.md:527-531`) | B-21 |
| R-9 PhotoKit ohne bedingtes Löschen | dokumentiert und durch erneute Zählung abgefedert (`KNOWN_LIMITATIONS.md:475-481`) | – |

**Natives Testprotokoll (Vorschlag; Durchführung nur mit Freigabe des Eigentümers).** Alle Daten bleiben auf dem
Gerät; exportiert werden nur Aggregatzahlen, die der Eigentümer selbst weitergibt.

1. Geräte nach `.github/toolchain.json` und CLAUDE.md: iPhone SE (3. Generation) und iPhone 18 Pro mit iOS 27.x;
   ein Gerät mit iOS 26 nur zur Mindestversion, beschriftet.
2. Mediatheken: Albumists eigene Beispielbibliotheken mit 5.000, 20.000 und 100.000 Objekten auf einem Testgerät;
   einen iCloud-optimierten Anteil nur, soweit vorhandener Speicher reicht (keine neuen Kosten); dazu die echte
   Mediathek des Eigentümers nur auf dessen Gerät.
3. Messen: Zeit bis zum ersten Vorschlag; volle Analyse p50 und p95 aus drei kalten und drei warmen Läufen;
   Spitzenspeicher; Energie als Akkuverbrauch je 1.000 Fotos ohne Ladekabel und CPU-Zeit (MetricKit); Verlauf des
   Wärmezustands mit korrekter Pause und Fortsetzung; Abschlussquote des Hintergrundlaufs über drei Nächte; Abstürze
   und Watchdog-Abbrüche (MetricKit-Diagnosen); Rückgängig Ende zu Ende mit Abgleich auf einem zweiten Gerät über
   iCloud-Fotos; alle Abläufe im Flugmodus; Bildrate und Ruckler des Reisefilms auf dem iPhone SE; Kosten von
   `fullfsync` bei 300 Schritten im A/B-Vergleich; Sicherung und Wiederherstellen auf ein anderes iPhone.
4. Grenzwerte legt der Eigentümer vorher fest (E-10). Ergebnis ist ein Messprotokoll gegen diese Grenzen, kein
   Einzelwert.

### D.4 Integration und alternative Gesamtarchitekturen

Heute ist die App ein reiner Apple-Stack auf dem Gerät (Vision, optional FoundationModels, MapKit, CLGeocoder), ohne
Modelle Dritter und ohne eigenen Server. Die Forschung ist ein großer Python-Kandidatenpool auf Oracle. Ein Weg von
Forschungsergebnissen ins Produkt ist nicht beschrieben (`research/testsuite/coverage.json`, Lücke „product
integration“), und Version 1 ist im Umfang eingefroren; in v1 können Ergebnisse nur Schwellen ändern.

| Architektur | Inhalt | Bewertung |
|---|---|---|
| **A Apple-only (empfohlen für 1.0 und 1.1)** | Vision mit kalibrierten Schwellen, festgehaltener Revision, bei Bedarf Vision-FeaturePrint für Ähnlichkeit | keine Lizenzfragen, kein Modellgewicht, passt zum Datenschutzversprechen; Nachteil: wenig Kontrolle, Modellwechsel durch iOS (B-30) |
| B Apple plus ein lizenzklares Core-ML-Embedding | für Suche und Ähnlichkeit ab 1.1 | nur wenn F5 eine vorab festgelegte Marge zeigt; kostet Modellgröße, Konvertierung, Energie; MobileCLIP-Familie gesperrt |
| C Verarbeitung auf Servern | seit der METHODIK-Revision vom 11.12. für die Forschung nicht mehr kategorisch ausgeschlossen | widerspricht dem Produktversprechen „Fotos und Auswertungen verlassen nie das iPhone“; für das Produkt nicht empfohlen |

Integrationsrisiken: gemischte alte und neue Analysen nach Modellwechseln (B-30) oder Build-Wechseln
(`KNOWN_LIMITATIONS.md:260-266`); Upgrade-Pfade sind mit Fixtures getestet (S-08).

### D.5 Produktstrategie und Wettbewerb (Desk-Vergleich, keine Bedienprüfung)

| Angebot | Für Albumist relevante Funktion | Konto und Daten | Quelle |
|---|---|---|---|
| Apple Fotos | Reisen in Sammlungen gruppiert; Rückblick-Filme; laut Fachpresse in iOS 27 Album-Organisation, Stichwörter, Diashow als Video | systemeigen, kostenlos | EV-W-0006, EV-W-0007, EV-W-0012 |
| Google Fotos | Video maker mit Prompt-Auswahl, Vorlagen, Beat-Matching; Rückblicke | Konto; Verarbeitungsort im Artikel nicht genannt | EV-W-0008 |
| Polarsteps | „Trip Reels“ mit „dynamic map flyovers“; Reisebücher (Premium) | Konto | EV-W-0009 |
| FindPenguins | automatisches Routen-Tracking; „3D flyover videos“ kostenlos; Fotobuch | Konto; App-Store-Angaben: Standort, Kontaktdaten und Nutzerinhalte mit dem Nutzer verknüpft | EV-W-0010 |

Bewertung: Albumists verteidigbare Merkmale sind Privatsphäre ohne Konto, echte Alben und Ordner in Apples Fotos-App
und Filme aus der vorhandenen Mediathek. Die gelesenen Seiten beschreiben die Flugvideos der Reise-Apps als Videos
„of your recorded route“; Albumist rekonstruiert Reisen nachträglich aus Fotos. Das ist ein mögliches
Alleinstellungsmerkmal, am Markt aber ungeprüft. Apple liefert Reisen-Sammlungen und Rückblick-Filme kostenlos im
System; ob Nutzer für Albumists Film zahlen, ist offen (B-28). Für einen Einmalkauf (E30-21) ist ein vorab
festgelegter Tester-Vergleich vor der Einreichung der günstigste Beleg.

### D.6 Ressourcen, Kosten und Wiederherstellung

- **Oracle:** `VM.Standard.A2.Flex` mit 4 OCPU, 48 GB und 100 GB Boot-Volume (`main.tf:171-179`), Boot-Volume wird
  beim Löschen nicht erhalten (`main.tf:194`). Always Free umfasst laut Oracle nur A1.Flex mit 2 OCPU und 12 GB
  (EV-W-0002); nach Ablauf eines Testzeitraums gelten 30 Tage Karenz, danach werden bezahlte Ressourcen zurückgefordert
  (EV-W-0001). Runner und Telemetrie enden am 06.01.2027, 22:59 UTC, von selbst (`worker_budget_guard.py:9`,
  `install_telemetry.sh:40`). Ein Wiederherstellungsplan oder -test fehlt (B-04).
- **Start und Ende:** „SUCCEEDED“ heißt nur, dass der Starter mit 0 endete; 52 von 76 Task-Skripten lösen Worker ab
  (`start_new_session`, `nohup`, `setsid`). Ein Abschluss braucht eine eigene Worker-Endquittung, gebunden an die
  Startquittung (B-05). Prozessinventar und echte Auslastung waren nicht zugänglich; alle Werte dazu sind historisch,
  keine Live-Messung (B-20).
- **Weitere Rechenleistung:** Deepnote Basic (2 CPU, 5 GiB) und Kaggle (2 × T4) laut Repo; Quoten nicht eingesehen.
- **Kosten:** 0 EUR gilt, solange der Testzeitraum läuft. Danach entweder kleinere Last auf A1 Always Free oder
  Bezahlung (E-4). Die macOS-Läufe der App laufen auf GitHub-Runnern eines öffentlichen Repos; für F1 gilt dasselbe
  Prinzip (EV-W-0011).

---

## E. Maßnahmen und Stop-/Go-Bedingungen

| Prio | Maßnahme | Befund | Abhängig von | Nutzen | Evidenzbedarf | Kosten |
|---|---|---|---|---|---|---|
| P0 | Stoppregel: Forschung nicht als Produktgrundlage, bis Stufe 4 je Frage | B-01 | – | verhindert unbelegte Produktentscheidungen | Holdout-Lauf mit Rohbeleg-Hash | 0 EUR |
| P0 | Entscheidung über den Datenschutzweg für natürliche Fotos | B-02 | E-1 | entsperrt T02 bis T13 | Producer mit rotem und grünem Test | 0 EUR möglich |
| P1, Frist 06.01.2027 | Inventar der Boot-Volume-Daten, Sicherung mit Hash-Liste, Wiederherstellungstest auf einem Ziel ohne Testzeitraum | B-04 | E-4 | verhindert Totalverlust | Hashes reproduziert, Kontroll-Task identisch | 0 EUR möglich |
| P1 | Signaturprüfung gegen Eigentümerschlüssel im Startpfad; Producer-Attestierung | B-03 | E-5, B-02 | Freigaben werden fälschungssicher | Negativ- und Positivtests | 0 EUR |
| P1 | Task-Kanal trennen: eigener Nutzer, kein Schlüsselzugriff, Netzsperre, Endquittung | B-05 | E-5 | Integrität aller Forschungsquittungen | Test-Task scheitert an Schlüssel, Queue und Netz | 0 EUR |
| P1 | Forschungspriorität 1: Original und Apple Vision kalibrieren (F1, F2) | B-10 | B-02, E-3 | einziger Produkthebel ohne Umfangsänderung | Kalibrierungsbericht mit Kurven und Intervallen | 0 EUR mit öffentlichen Runnern |
| P1 | Minimalportfolio mit Stoppregeln festlegen | B-11 | E-2 | Forschung wird beantwortbar | Fragenliste, Budget, Dispositionen | 0 EUR |
| P1 | Statischer Fotoschutz-Wächter in CI | B-14 | – | Kernversprechen technisch abgesichert | Negativtest schlägt an | 0 EUR |
| P1 | Belegindex und gezielte Lesefreigaben | B-20 | E-6 | Ausführungsbehauptungen prüfbar | Indexeintrag mit Hash je Behauptung | 0 EUR |
| P1 | Natives Messprotokoll vor der Einreichung | B-21 | E-10 | Hänger, Abbrüche, Akkuprobleme früh erkannt | Protokoll gegen Grenzwerte | 0 EUR (Zeit des Eigentümers) |
| P1 | Validierungsweg für T05 und T13 | B-27 | E-9 | Film und Ästhetik werden prüfbar | schriftlich festgelegter Weg | 0 EUR |
| P2 | Holdout parsen, binden, Disjunktheit prüfen; `reuse` binden | B-07 | – | gültige Runden 2 und 3 | Negativtests | 0 EUR |
| P2 | Tailscale-ACL begrenzen oder Dienst entfernen; IaC nachziehen | B-06 | E-8 | weniger Angriffsfläche | ACL-Export | 0 EUR |
| P2 | Vision-Revision und iOS-Build je Analyse festhalten | B-30 | B-10 | reproduzierbare Schwellen | Diagnosebericht, Regressionstest | 0 EUR |
| P2 | Spezifikation auf den Stand der Entscheidungen | B-29 | – | prüfbares Soll für Film und Reisepass | Abnahmekriterien mit Testnamen | 0 EUR |
| P2 | Tester-Vergleich gegen Apple-Rückblick und eine Reise-App | B-28 | E-9 | Beleg für den Kaufgrund | Präferenzanteil mit Intervall | 0 EUR |
| P2 | Native Formatmatrix | B-12 | E-2 | T01 und T12 abgedeckt | Matrix mit Ergebnis | 0 EUR |
| P2 | Nur-melden-Einträge beheben; `since` strikt als Datum | B-13 | B-21 | hartes Urteil | zwei volle Läufe hart grün | 0 EUR |
| P2 | Weitere: 30k-Werte und Quittung (B-09), Tester-Hinweis (B-18), Altregister (B-22), Rechteprüfung nur priorisiert (B-24) | – | E-7, B-11 | konsistente Register | siehe Register | 0 EUR |
| P3 | Hygiene: B-08, B-15, B-16, B-17, B-19, B-23, B-25, B-26 | – | – | weniger Restrisiko | siehe Register | 0 EUR |

**Stop-/Go-Bedingungen**

- **STOP Forschungsaussagen:** keine Produktentscheidung auf Forschungsbasis, bis die jeweilige Frage Stufe 4 erreicht
  (B-01).
- **STOP Zulassung und konfirmatorische Läufe:** bis E-1 entschieden ist, ein Producer mit Tests existiert (B-02) und
  Vertrag, Policy und Sample-Plan signaturgeprüft werden (B-03).
- **STOP Runde 2:** bis B-07 behoben ist.
- **FRIST 06.01.2027:** Sicherung und Wiederherstellungstest erfolgreich; bis dahin keine Zustände, die nur auf der VM
  liegen (B-04).
- **GO sofort:** nicht konfirmatorische Arbeit (Softwarekontrollen, Trockenläufe mit synthetischen Daten,
  Rechteprüfung priorisierter Kandidaten, Härtung nach B-03, B-05, B-07).
- **App:** Im gelesenen Fotoschutz-Code wurde kein P0-Fehler gefunden. Für die Einreichung gelten als Go-Bedingungen:
  native Messungen innerhalb der Grenzen des Eigentümers (B-21, E-10), Fotoschutz-Wächter aktiv (B-14),
  Abnahmekriterien für die Umfangsausnahmen (B-29), Nur-melden-Liste leer oder je Eintrag vom Eigentümer freigegeben
  (bestehende Regel, B-13). Daraus folgt keine Freigabe; die Entscheidung bleibt beim Eigentümer.

---

## F. Quellen, Grenzen, Kommandos und Entscheidungen

### F.1 Geprüfte Quellen (Zählung aus `01_quellen_abdeckungsmatrix.csv`)

| Quelle | vollständig | teilweise | gegengeprüft | maschinell | ausgeführt | Muster-Scan | nur inventarisiert | Binär (nur Hash/Pfad) | zurückgestellt | offen |
|---|---|---|---|---|---|---|---|---|---|---|
| Research `0ad28ea` (1.169 Dateien) | 13 | 17 | 3 | 23 | – | – | 939 | 136 | 38 | – |
| Medienzweig `434072b` (1.174) | 5 | 1 | – | – | 4 | – | 1.164 | – | – | – |
| iOS `cca53fa` (1.425) | 12 | 26 | 4 | 571 | – | 457 | 304 | 42 | 6 | 3 |
| Extern | 9 Web gelesen, 3 Web teilweise (Titel oder Metadaten), 4 GitHub-API ausgewertet | | | | | | | | | 4 nicht zugänglich |

„Nur inventarisiert“ heißt: Pfad, Blob und Größe erfasst, Inhalt nicht gelesen. Im Medienzweig sind das die mit
`main` identischen oder für den Diff unerheblichen Dateien.

### F.2 Nicht geprüft

- `docs/DECISIONS.md` (nur Suche), `docs/TESTFLIGHT.md`, `docs/ALBUM_MATCHING.md`, `docs/DATA_MODEL.md`.
- Der größte Teil der rund 1.000 Swift-Dateien (nur Muster-Scan und gezielte Ausschnitte); die Bau-Strecke über die
  gelesenen Workflows hinaus; Bildschirme und Design (Umfangsausnahme UA-5).
- 76 Task-Skripte nur per Suche; BX-Archive und T07-Pilotdokumente nicht gelesen.
- Historische KI-Berichte und Planungsstände (RESUME_CURRENT bis auf eine dokumentierte Ausnahme, QUICK_RESUME,
  APP_INTEGRATION_MASTERPLAN, `governance/history`, `governance/independent_data_audit`, `docs/review`): bewusst
  zurückgestellt; der Abgleich gehört in Phase B.
- Private Belege, Gerätedaten, TestFlight, App Store Connect, Environment-Schutzregeln (Proxy verweigert, EV-X-0004),
  Tailscale-ACLs.

### F.3 Grenzen

Kein Swift im Container, also kein eigener Build. Keine Medienansicht (Regel). Webfakten vom 13.12.2026.
Wettbewerbsvergleich nur aus öffentlichen Seiten. Eine Ausnahme von der Leseregel: Diff-Zeilen von
`governance/RESUME_CURRENT.md` in den Commits 0ad28ea und f8fd8da, weil sie der einzige Beleg für Start- gegen
Abschlussstatus des Filters waren. Der wortgleiche Bericht der Gegenprüfung 1 ging durch eine Kontextverdichtung
verloren; erhalten sind die Ergebnisse je Prüfpunkt (`08_gegenpruefung.md`). Zeilenangaben des Vorentwurfs
(`99_entwurf_vor_gegenpruefung.md`) waren teils verschoben und sind im Register korrigiert.

### F.4 Reproduzierbare Prüfkommandos (lesend)

```bash
# 40 Blob-Hashes des Mandats (Erwartung: 40 x OK)
bash skripte/verify_blobs.sh
# Registerzählung (Erwartung: total 477, task_obligations 1876, scientifically_passed 0)
python3 -I -c "import json;print(json.load(open('research/testsuite/master10k/expanded_test_coverage.json'))['counts'])"
# Medienzweig 434072b in einer Kopie (Erwartung: 18 OK, PASS_SYNTHETIC_GATE_CONTROLS 20, 16 OK)
cd research/testsuite/master10k && python3 -m unittest -q test_automated_input_preflight test_automated_input_cli.Cli \
  && python3 input_gate_controls.py && python3 -m unittest test_automated_media_evidence
# CI-Belege zum Tree von cca53fa
gh api repos/fuxinger/albumist-ios/commits/02646973f13ddcc17d51f9728850a11dc2b06144/check-runs \
  --jq '.check_runs[] | [.name, .conclusion] | @tsv'
# Fotoschutz-Muster (Erwartung: Schreibzugriffe auf Assets nur in App/Albumist/Platform/SamplePhotos.swift)
grep -rnE "deleteAssets|PHAssetChangeRequest|PHAssetCreationRequest|PHContentEditingOutput" --include=*.swift App Sources
```

### F.5 Offene Entscheidungen für den Eigentümer

| ID | Entscheidung | Befunde |
|---|---|---|
| E-1 | Datenschutzweg für natürliche Fotos (Optionen a bis e in B-02) | B-02 |
| E-2 | Forschungsfragen, Stoppregeln, Zurückstellen von T03 und T12 | B-11, B-12, B-24 |
| E-3 | macOS-Laufzeit für Original und Apple Vision (neuer CI-Lauf im öffentlichen Research-Repo oder anderer Weg) | B-10 |
| E-4 | Zielsystem nach dem Testzeitraum und Umfang der Sicherung | B-04 |
| E-5 | Wer den Signaturschlüssel als Vertrauensanker hält | B-03, B-05 |
| E-6 | Belegindex und gezielte Lesefreigaben für benannte Quittungen | B-20, B-21 |
| E-7 | Altregister liefern oder für abgelöst erklären | B-22 |
| E-8 | Tailscale-Dashboard mit ACL behalten oder entfernen | B-06 |
| E-9 | Validierungsweg für T05 und T13; gelten Tester-Urteile als manuelle Prüfung? | B-27, B-28 |
| E-10 | Grenzwerte für die Gerätemessung (p95-Analysezeit, Spitzenspeicher, Akku je 1.000 Fotos, Bildrate) | B-21 |
| E-11 | Nur-Lese-Zugang für künftige Auditläufe | B-19 |

### F.6 Modell, Denkstufe und Kontingent

Hauptprüfung mit Claude Opus 5.5 auf Denkstufe max laut Sitzungseinstellung; Gegenprüfung 1 mit Fable auf max per
Agent-Aufruf (etwa 224.000 Tokens). Den Verbrauch der Hauptsitzung kann der Prüfer nicht messen; der Eigentümer sieht
ihn unter Einstellungen > Nutzung. Die fachliche Abdeckung steht in B und F.1 und ist vom Kontingent unabhängig
ausgewiesen.
