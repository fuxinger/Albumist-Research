# Albumist: Unabhängiges Master-Audit, Phase A

Stand der Quellen und des Berichts: 13. Dezember 2026. Nur lesend erstellt: keine Commits, Pull Requests, CI-Läufe,
Ressourcen oder Kosten. Ablage außerhalb der Repositories in `/mnt/project-files/audit-phase-a/`; der Ordner wird
mit `SHA256SUMS` eingefroren und ist die Phase-A-Fassung für die Gegenprüfung durch ChatGPT.

| Rahmen | Inhalt |
|---|---|
| Auftrag | `governance/audit/CLAUDE_MASTER_HANDOFF_EFFICIENT.md` (Research `main` 7d70ddb) und eingefrorenes Mandat `CLAUDE_INDEPENDENT_AUDIT_20261213.md` (Commit 201f550); alle 40 Blob-Hashes des Mandats bestätigt |
| Gepinnte Stände | iOS `cca53fa7dd99` (= `main`; Tree gleich dem Kopf von PR #123, 0264697) · Research `0ad28eab2f57` · ungemergter Medienzweig `automation/media-evidence-v1` `434072b67a1e` (PR #4, offen) |
| Hauptprüfer | Claude Opus 5.5 (`claude-opus-5-5`), Denkstufe max laut Sitzungseinstellung; von innen nicht unabhängig verifizierbar |
| Gegenprüfung 1 | kritische Punkte; eigener Kontext, Modell Fable, Denkstufe max (Agent-Aufruf), etwa 224.000 Tokens; Ergebnisse je Prüfpunkt in `08_gegenpruefung.md` |
| Gegenprüfung 2 | Synthese; eigener Kontext, Fable 5.2, Denkstufe max (Agent-Aufruf), etwa 104.000 Tokens, 27 Minuten; Wortlaut in `08b_gegenpruefung_synthese_wortlaut.md`; Korrekturen in F.7 |
| Dateien | `00_INDEX.md` Übersicht und Prüfanleitung (`SHA256SUMS`) · `01` Quellen- und Abdeckungsmatrix (3.788 Zeilen) · `02` Inventar (477) · `03` Verpflichtungen (1.876) · `04` Suites T01–T14 · `05` Produktanforderungen (25) · `06` Befundregister (30 Befunde, CSV und JSON) · `08` Gegenprüfungen, `08b` Wortlaut der Gegenprüfung 2 · `09` Fortsetzungspunkt · `10` Executive Summary (Auszug aus A) · `11` eigenständige Fachbefunde je Strang · `98_*` Stände vor Gegenprüfung 2 · `99_*` Vorentwurf vor Gegenprüfung 1 · `skripte/` |

Evidenzklassen dieses Audits: **K0** nur Entwurf · **K1** Code oder Route vorhanden · **K2** lokal erzeugte
Softwarekontrolle oder Linux-Proxy · **K3** CI-Test im Simulator mit synthetischen Daten · **K4** Experiment auf
zugelassenen echten Daten · **K5** eingefrorener unabhängiger Holdout · **K6** native Gerätemessung · **K7** unabhängige
externe Begutachtung. Keine Aussage in diesem Bericht erreicht K4 oder höher, weil kein solcher Nachweis zugänglich war.

---

## A. Kurzfazit (Executive Summary)

**Gesamtbild.** Die iPhone-App ist beim Schutz der Fotos sorgfältig gebaut und ungewöhnlich ehrlich dokumentiert, aber
auf echten Geräten unvermessen. Die Forschung hat eine strenge Begriffs- und Torarchitektur, aber noch kein einziges
wissenschaftlich belastbares Ergebnis, keinen implementierten Weg zu einem positiven Datenschutz-Nachweis für
natürliche Fotos und eine Infrastruktur, deren Runner und Telemetrie am 06.01.2027 von selbst enden. Zwischen beiden
fehlt die Brücke: Die Fragen, mit denen die Reise-App in Version 1 ohne Umfangsänderung besser werden könnte (Regeln
der Reisen-Erkennung, Schwellen der Bilderkennung), sind in der Forschung nicht ausführbar. Apple Vision ist dort als
prioritäre Familie genannt, hat aber keine macOS- oder iOS-Laufzeit.

| Bereich | Stufe | Kernaussage | Befunde |
|---|---|---|---|
| Forschung: Aussagekraft | **kritisch** | 0 von 1.876 Verpflichtungen und 0 von 53 Paketen bestätigt (erklärter, vom Validator erzwungener Zustand); kein natürliches Foto zugelassen | B-01 |
| Forschung: Datenweg und Tore | **hoch** | kein Producer für die erlaubten Datenschutz-Grundlagen; Freigaben ohne unabhängigen Vertrauensanker; Holdout-Frische nur per Datei-Hash | B-02, B-03, B-07 |
| Forschungsinfrastruktur | **hoch**, Frist 06.01.2027 | Oracle-Testzeitraum, Selbstabschaltung, Boot-Volume wird nicht erhalten, kein Wiederherstellungstest; Task-Kanal ohne Isolation | B-04, B-05, B-06 |
| Forschungsumfang | **hoch** | Pflichtumfang mit 0 EUR absehbar nicht erreichbar (Hypothese); Fragen mit Produktnutzen nicht ausführbar | B-10, B-11 |
| App: Fotoschutz | **niedrig** | im gelesenen Code stark und von beiden Gegenprüfungen bestätigt; statischer Wächter fehlt | B-14, B-15, B-16; S-01, S-02 |
| App: Datenschutz | **niedrig**, nicht gegengeprüft | kein eigener Netzwerkcode im Muster-Scan; Soll weicht von PRIVACY.md ab; Tester-Screenshots auf GitHub-Runnern | B-17, B-18; S-03 |
| App: Käufe | **nicht bewertet** | zwei Schutzmerkmale bestätigt; die Kauflogik (Gratis-Filme, Wiederherstellen, Rückerstattung, Familienfreigabe) nicht geprüft | S-04 |
| App: Qualität auf echten Geräten | **hoch** vor Einreichung | Laufzeit, Speicher, Energie, Wärme, Hintergrund unvermessen; Schwellen nicht an echten Fotos gemessen; Modellstand nicht festgehalten | B-21, B-10, B-30, B-13 |
| Produktsoll und Markt | **mittel** | Mehrwert gegenüber kostenlosen Alternativen unbelegt; Spezifikation hinter den Entscheidungen (Kriterien stehen verteilt im Testplan) | B-28, B-29 |
| Nachweise | **hoch** | Belegindex lag nicht vor; private Quittungen und Gerätedaten nicht zugänglich | B-20, B-22 |

**Beweisgrenzen.** Geprüft wurden Code, Register, Dokumente und CI-Metadaten der gepinnten Stände, dazu öffentliche
Primärquellen. Nicht zugänglich waren der datensparsame Belegindex, private Ausführungsquittungen (Oracle, Deepnote,
Kaggle, ChatGPT-Automationen), TestFlight, App Store Connect und Gerätemessungen. Im Container gab es kein Swift; die
App wurde über CI-Belege und Codeausschnitte der rund 1.000 Swift-Dateien beurteilt. Berechtigungen, Fehlerbehandlung,
Bedienung und mehrere Abläufe sind nur über vorhandene Tests erfasst, nicht im Detail; die Bau-Strecke mit den
Upload-Toren (`docs/TESTFLIGHT.md`) und die Kauflogik sind ungeprüft. Medien wurden nicht angesehen. Daraus folgt:
**keine Release-Freigabe und keine wissenschaftliche Freigabe**, auch nicht teilweise. Die Zahl der Tests (4.070
Swift-Testing-Fälle, 34 Bedienungstests in 11 Dateien) ist kein Qualitätsbeleg.

**Die fünf wichtigsten Schritte** (Abschnitt E): (1) Stoppregel für Forschungsaussagen (B-01). (2) Entscheidung über
den Datenschutzweg für natürliche Fotos (E-1, B-02). (3) Sicherung und Wiederherstellungstest vor dem 06.01.2027 (B-04).
(4) Forschung auf zwei Produktfragen der Reise-App ausrichten: Reisen-Erkennung (T09) und Schwellen der Bilderkennung
(T02, T11) mit festgehaltenem Modellstand; das braucht eine Regeländerung durch den Eigentümer (B-10, B-11, B-30).
(5) Vor der Einreichung: native Gerätemessung gegen vorab festgelegte Grenzen und statischer Fotoschutz-Wächter
(B-21, B-14).

---

## B. Abdeckung

### B.1 T01–T14 (Einzelheiten und Primärquellen beider Seiten in `04_suites_T01_T14.csv`)

Für jede Suite gilt im Forschungsregister `partial_existing_route_not_confirmatory`; wissenschaftlich bestätigt ist
in keiner Suite etwas. Die Produktspalte beschreibt, was die App tatsächlich tut.

| Suite | Pflichten | Forschung (Klasse) | App: Umsetzung (Klasse) | Wichtigster fehlender Nachweis | Nächste Prüfung | Befunde |
|---|---|---|---|---|---|---|
| T01 Import/Formate | 32 | nur Pillow-Formate dekodiert; Video und PDF nur über Hash und Größe (K1–K2) | PhotoKit-Metadaten, Analyse auf Vorschaubildern (K3) | Formatmatrix auf dem Gerät | native Formattests | B-12, B-21 |
| T02 Objekt/Szene | 153 | Vision prioritär genannt, ohne Laufzeit (K1) | Vision-Klassifikation, Schwellen 0,8/0,55/0,35 (K3) | Precision/Recall auf echten Fotos | Frage F2 mit Revisionsangabe | B-10, B-30 |
| T03 Ähnlichkeit | 101 | großer Kandidatenpool (K1) | nur Serien über `burstIdentifier` (K3); visuell K0 | Produktbedarf | nur bei Bedarf; Vision-FeaturePrint als einfachste Alternative | B-11 |
| T04 Technische Qualität | 84 | IQA-PyTorch blockiert (K1) | Vision-Ästhetikwert (K3) | Treffer auf echten Fotos | mit F2 | B-10, B-24 |
| T05 Ästhetik | 84 | zentrale Metrik menschliches Urteil, als Abnahme ausgeschlossen (K0–K1) | wie T04 (K3) | zulässiger Validierungsweg | E-9 | B-27 |
| T06 Dokumente | 109 | Teilroute (K1) | Text, Barcodes, minimierte Speicherung (K3) | Trefferquote echter Dokumente | Frage F3 | B-10 |
| T07 OCR/Layout | 79 | Ausführung nur privat behauptet (K1) | Vision-Texterkennung (K3) | Ausführungsbeleg, Erkennungsrate | Belegindex, dann F3 | B-20, B-10 |
| T08 Orte | 99 | Teilroute (K1) | GPS, Ortsnamen über CLGeocoder nach ausdrücklicher Wahl (K3) | Offline und Ortsnamen auf dem Gerät | Flugmodus-Test (D.3) | B-17, B-21 |
| T09 Ereignisse/Reisen | 112 | keine echten Referenzen (K1) | Reisen-Erkennung mit Zuhause-Regeln (K3) | Trefferquote an echten Mediatheken | Frage F1, Tester-Vergleich | B-21, B-28 |
| T10 Alben | 284 | Teilroute (K1) | geschlossene Operationsmenge, Rückgängig mit Guards (K3 plus Code, gegengeprüft) | Rückgängig auf dem Gerät mit iCloud | Wächter, natives Szenario | B-14, B-15, B-16 |
| T11 Suche | 207 | Teilroute (K1) | Labels ab 0,5, Himmel ab 0,9 ungemessen (K3) | Precision@k auf echten Fotos | F2; test1b beheben | B-10, B-13, B-30 |
| T12 Video | 123 | nur Hash und Größe; automatischer Pfad lehnt ab (K0–K1) | Videos werden nicht analysiert (K0, nicht im Umfang) | – | zurückstellen (E-2) | B-11, B-12 |
| T13 Film | 240 | blinder Vergleich eine von mehreren Metriken; technisch prüfbar (K0–K1) | Reisefilm mit 3D-Karte, Saliency (K3) | Bildrate, Akku, Nutzerurteil | D.3, B-28, E-9 | B-21, B-27, B-28, B-29 |
| T14 Lebenszyklus/Ressourcen | 169 | Linux-Proxys (K2) | Etappen, Pausen, Hintergrund, Journal (K2/K3) | alle Gerätemessungen | Protokoll D.3 | B-13, B-21 |

### B.2 Inventar, Kandidaten, drei Runden und Altanforderungen

- **477 Einträge** = 432 Pool + 22 Hypothesen (Hybride) + 23 Altbaselines; davon 416 `planned_identity_and_eligibility`,
  36 `partial_route_review_required`, 22 geplante Hypothesen, 3 blockiert (MobileCLIP2, MobileCLIP, IQA-PyTorch).
  Eigentümer-Pool: 432 von 432 `intake_only` (390 Eignung offen, 40 nur Referenz, 1 separate Gewichtsprüfung,
  1 blockiert). Jede Zeile hat in `02` und `03` einen Prüfstatus; Identität, Lizenz und Lauf wurden einzeln nur für
  die in D.1 Nr. 9 genannten Kandidaten geprüft.
- **1.876 Verpflichtungen**, Summe der Suite-Spalte oben; maschinell gegen das Originalregister nachgezählt.
- **Drei Runden:** keine Runde hat begonnen; das Startpaket von Runde 1 ist durch offene Tore gesperrt. Die
  Mindestbedingungen der Runden 2 und 3 (mindestens 10 neue unabhängige Methoden, 10 weitere KI-Methoden, frische
  Holdouts) sind im Code nur schwach durchgesetzt (B-07, B-08).
- **Altanforderungen:** 23 Altbaselines (unter anderem ResNet50, Tesseract, klassische Verfahren) sind im Inventar.
  Für CP/BX, FND/V/F/R25, U2 und die 34 historischen Stufen gibt es im Pin kein maschinenlesbares Originalregister (B-22).
- **Ältere gegen neuere Vorgaben:** Die numerischen Mindestmengen 10k/30k/2k sind seit 11.12. abgelöst
  (`REVIEWED_SAMPLE_PLAN.md:2`), stehen aber noch als nicht absenkbare Werte in Matrix und Validator (B-09). Seit 13.12.
  ist manuelle Bild- und Filmprüfung keine Abnahmebedingung mehr; technische Prüfung des fertigen Produktverhaltens
  bleibt zulässig (`REVIEWED_SAMPLE_PLAN.md:7-15`). Das trifft die zentrale Metrik von T05 und eine Metrik von T13
  (B-27). Die Revision von METHODIK vom 11.12. hebt kategorische Ausschlüsse auf, ohne etwas zu genehmigen; das Audit
  liest sie so.

### B.3 Produktanforderungen (Einzelheiten in `05_produktanforderungen.csv`)

| Anforderung | Stand | Klasse | Befunde |
|---|---|---|---|
| AK-1 Keine Operation löscht, verändert oder kopiert Originale | für Planoperationen bestätigt; Löschpfad nur für eigene Beispielfotos; Demo-Fotos nur im Simulator; kein statischer Wächter | K3 plus Code | B-14, B-16 |
| AK-2 Ohne Bestätigung keine Änderung | im gelesenen Umfang bestätigt (Planvorschau, iOS-Dialog, Kurzbefehl und Nachtlauf nur Analyse); Ein-Tipp-Anlegen legt nach einem Tipp ohne Vorschau an, mit „Widerrufen“, und steht nicht in der Spezifikation | K1/K3 | B-29 |
| AK-3 Jeder Plan rückgängig machbar | Guards im Code; Grenzen dokumentiert; Altplan-Hypothese | K3 plus Code | B-15 |
| AK-4 Ergänzen statt duplizieren | `MatchingTests` vorhanden; Regeldokument nicht gelesen | K3 | – |
| AK-5 Analyse unterbrechbar und fortsetzbar | Tests vorhanden; ein Fortsetzungstest nur meldend | K3 | B-13, B-21 |
| AK-6 Nur Koordinaten verlassen das Gerät | keine eigene Netzwerkkommunikation gefunden; Soll widerspricht PRIVACY.md und der voreingestellten Apple-Karte | K1 | B-17 |
| Abläufe 1–8, Kurzbefehl, Atlas, Apple Intelligence, Kauf | UI- und Kerntests vorhanden (K3); im Detail geprüft nur Kurzbefehl und zwei Kaufmerkmale | K1–K3 | – |
| Umfangsausnahmen Reisefilm, Reisepass, Startseite „Reisen“, Städte-Alben | Code vorhanden; Kriterien mit Testnamen in `docs/TEST_PLAN.md` (Reisefilm, Startseite, Reisen als Alben), für den Reisepass kaum; keine Gerätemessung | K1–K3 | B-21, B-28, B-29 |

### B.4 Fachstränge A bis J

| Strang | Wo im Bericht | Befunde |
|---|---|---|
| A Produktstrategie, Innovation | A, D.2, D.5 | B-10, B-11, B-17, B-28, B-29 |
| B iOS, Swift, Architektur | B.3, D.3, D.4 | B-13, B-15, B-21, B-30; S-01, S-08 |
| C Wissenschaft, Algorithmen, KI, Hybride | D.1, D.2 | B-01, B-10, B-11, B-12, B-27, B-30 |
| D Daten, Rechte, Referenzen, Statistik | D.1 | B-01, B-02, B-12, B-23, B-24 |
| E Testarchitektur, Evidenz | B.1, B.2, C | B-01, B-03, B-07, B-08, B-09, B-12, B-13, B-14, B-20, B-22, B-25, B-26; S-06, S-07 |
| F Infrastruktur, Leistung, Automatisierung, Kosten, Recovery | D.6 | B-04, B-05, B-06, B-11, B-19, B-20, B-21 |
| G Sicherheit, Datenschutz, Fotoschutz | C (S-01 bis S-04) | B-02, B-03, B-05, B-06, B-14, B-15, B-16, B-17, B-18; S-01, S-02, S-03, S-04 |
| H UX, Design, Barrierefreiheit, Wettbewerb | S-05, D.5 | B-21, B-27, B-28; S-05; Design und Bedienung ungeprüft (F.2) |
| I Integration, alternative Gesamtarchitekturen | D.4 | B-10, B-30 |
| J Gegenprüfung, Synthese | `08`, `08b`, F.7 | B-01, B-09, B-11, B-22, B-26, B-27, B-29 |

### B.5 Abgleich vor Abschluss

Alle 14 Suites, alle 1.876 Verpflichtungen, alle 477 Einträge und 25 Zeilen Produktanforderungen haben in `02` bis
`05` einen dokumentierten Prüfstatus. Ergebnis: 0 wissenschaftlich bestätigt; die App erreicht höchstens K3.
Widersprüche: B-06 (Infrastruktur gegen IaC-Beschreibung), B-09 (30k gegen 11.12.), B-16 und B-17 (Regeltext gegen
Verhalten), B-26 (Freigaberegel), B-27 (Metriken gegen 13.12.), B-29 (Spezifikation gegen 01.12.).

---

## C. Befundregister (Übersicht; alle Felder in `06_befundregister.csv` und `.json`)

**Fehler oder Widersprüche (belegt):** B-03 Tore ohne Vertrauensanker (hoch, P1) · B-05 Task-Kanal ohne Isolation,
Selbstermächtigung möglich (hoch, P1) · B-06 Tailscale-Dashboard gegen „no-inbound“ (mittel, P2) · B-07 Holdout-Frische
nur per Datei-Hash (hoch, P2 vor Runde 2) · B-09 30k-Werte und veraltete Quittung (niedrig, P2) · B-16 Löschpfad für
Beispielfotos gegen absoluten Regeltext (niedrig, P3) · B-17 Abnahmekriterium Datenabfluss gegen PRIVACY.md (niedrig, P3)
· B-26 Eintrag ohne Eigentümerfreigabe (niedrig, P3) · B-27 T05/T13 gegen den Ausschluss manueller Prüfung (mittel, P1)
· B-29 Spezifikation hinter den Entscheidungen (niedrig, P2).

**Risiken oder Lücken (belegt):** B-01 nichts bestätigt (kritisch, P0) · B-02 kein implementierter Datenschutzweg
(hoch, P0/P1) · B-04 Oracle-Frist ohne Wiederherstellung (hoch, P1) · B-08 Methodenzahl über Selbstdeklaration
(niedrig, P3) · B-10 Schwellen nie an echten Fotos gemessen (hoch, P1) · B-12 iPhone-Formate in den Toren (mittel, P2)
· B-13 zwei Tests nur meldend (mittel, P2) · B-14 kein statischer Fotoschutz-Wächter (mittel, P1) · B-18
Tester-Screenshots auf GitHub-Runnern (niedrig, P2) · B-19 Audit-Token mit Schreibrechten (niedrig, P3) · B-21 keine
Gerätemessung (hoch, P1) · B-23 Namensnennung je Datei (niedrig, P3) · B-24 Rechte für rund 90 % offen (mittel, P2) ·
B-25 Quittungen ohne Abhängigkeitsversionen (niedrig, P3) · B-30 Vision-Modellstand nicht festgehalten (mittel, P2).

**Hypothesen:** B-11 Pflichtumfang mit 0 EUR nicht erreichbar (hoch, P1) · B-15 Altplan ohne Guards (niedrig, P3) ·
B-28 Mehrwert gegenüber Alternativen unbelegt (mittel, P2).

**Nicht prüfbar:** B-20 Ausführungsbelege (hoch, P1) · B-22 Altregister (mittel, P2).

Zählung: kritisch 1, hoch 9, mittel 9, niedrig 11.

### Eigenständige positive Befunde

- **S-01 Fotoschutz-Architektur.** Geschlossene Operationsmenge (`Sources/AlbumistCore/Planning/ChangePlan.swift:18-28`);
  Löschen nur eigener Alben, heutige Planer setzen Guards (`ChangeExecutor.swift:758-785`, Rückgängig 1225-1300;
  Altpläne ohne Guards: B-15); erneute Zählung im Änderungsblock, Rücklesen und iOS-Dialog
  (`App/Albumist/Platform/PhotoKitLibrary.swift:600-720`). Von beiden Gegenprüfungen bestätigt.
- **S-02 Keine stillen Änderungen im geprüften Umfang.** Kurzbefehl und Nachtlauf starten nur die Analyse
  (`App/Albumist/App/Shortcuts.swift:5-23`, `App/Albumist/Platform/BackgroundWork.swift:10-27`). Das Ein-Tipp-Anlegen
  legt erst nach einem Tipp an und bietet „Widerrufen“ (`Sources/AlbumistCore/Planning/QuickCreate.swift:3-7`).
  Laut Gegenprüfung 2 schreibt nur `ChangeExecutor` in die Mediathek. Das ist eine Quelltextsuche, kein Laufzeitnachweis.
- **S-03 Datenschutz.** Kein eigener Netzwerkcode im Muster-Scan; die Online-Ortsbestimmung verlangt beim Einstieg eine
  ausdrückliche Wahl (`App/Albumist/Views/OnboardingView.swift:43,81-86`), obwohl sie im Datenmodell voreingestellt ist
  (`OrganizationSettings.swift:197`); das Manifest „keine erhobenen Daten“ ist stimmig mit Apples Regel (EV-W-0004);
  Tester-Feedback wird verschlüsselt, der Klartextmodus ist gesperrt, solange das Repo öffentlich ist (`asc-feedback.yml`).
- **S-04 Zwei Kaufmerkmale.** Nie Freischaltung ohne verifizierte Transaktion (`App/Albumist/Platform/Purchases.swift:578-590,
  626-640`); die Testfreischaltung gibt es nur in DEBUG-Builds (`Purchases.swift:165,201`,
  `App/Albumist/Platform/UITestSupport.swift:9-17`). Die übrige Kauflogik ist nicht bewertet.
- **S-05 Barrierefreiheit automatisiert.** Apples Audit lässt den Test bei Kontrast, abgeschnittenem Text, zu kleinen
  Trefferflächen und fehlenden VoiceOver-Beschreibungen scheitern (`App/AlbumistUITests/AccessibilityUITests.swift:16-20`),
  dazu eigene Prüfungen des Bedienbaums; Reduce Motion und Kontrast in den Bildtests. Gelesen wurden Kopf und Ausschnitte
  des Tests, nicht die Bildschirme selbst.
- **S-06 Ehrliche Selbstauskunft.** `docs/KNOWN_LIMITATIONS.md` nennt fehlende Gerätetests (472-474), die Journal-Grenze
  (513-520) und PhotoKit-Grenzen (475-481); `docs/AI_PIPELINE.md:48` nennt den ungemessenen Wert 0,9; die Register setzen
  `scientifically_passed` auf 0; die Quittungen des Medienzweigs nennen die offene Producer-Authentizität selbst.
- **S-07 Forschungs-Tore reproduzierbar und bei Formfehlern geschlossen.** Lokal nachgestellt: 18 + 20 + 16 Tests grün
  (Python 3.13.18, Pillow 13.0.0); Holdout im automatischen Pfad verboten; Lizenzfelder für alle 135 öffentlichen Medien;
  die Sperren der MobileCLIP-Familie stimmen mit der Primärquelle (EV-W-0005). Einschränkung: Im Hauptstand prüft das Tor
  Video und PDF nur über Hash und Größe (`input_gate.py:48,59`), und den Schutz vor Nah-Duplikaten belegt dort nur ein
  gesetzter Wert (`input_gate.py:28`).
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
6. **Leakage.** Datei-Hashes und Gruppenkennungen werden geprüft (`input_gate.py:58-64`). Der Schutz vor Nah-Duplikaten
   über Splits hinweg ist im Tor nur ein gesetzter Wert (`input_gate.py:28`); `audit_perceptual.py` existiert und blieb
   ungelesen.
7. **Verzerrung und Klassenabdeckung.** Ein Korpus ohne Personen bildet Reisen, Familie und Film schlecht ab (B-02);
   iPhone-typische Formate fehlen in den Toren (B-12). Die Produkttests sind synthetisch (K3) und sagen nichts über
   reale Verteilungen.
8. **Baselines und Ablationen.** Altbaselines sind vorhanden. Die für das Produkt entscheidende Baseline ist das
   unveränderte Original mit Apple Vision. Die Governance nennt Apple Vision als prioritäre Familie
   (`METHODIK.md:21`) und das Original als Arm A (`TEST_ARCHITECTURE_CONTRACT.md:21`), es fehlt aber eine macOS- oder
   iOS-Laufzeit (`ARCHITECTURE_CAMPAIGN.md:4`); ausgeführt ist nichts (B-10).
9. **Externe Modelle, Versionen und Lizenzen** (laut `research/testsuite/master10k/model_weight_review_20261211.md`; die
   Primärquellen wurden außer bei MobileCLIP2 nicht erneut abgerufen):

   | Modell | Pin | Lizenz laut Quelle | Stand |
   |---|---|---|---|
   | TinyCLIP `wkcn/TinyCLIP-ViT-8M-16-Text-3M-YFCC15M` | Hugging-Face-Metadaten | MIT (Model Card) | Lizenz geprüft, Lauf nicht verifiziert |
   | DINOv2 | offizielle Model Card | Apache-2.0 (Code und Gewichte) | wie oben |
   | SigLIP2 `google/siglip2-base-patch16-224` | Model Card | Apache-2.0 | wie oben |
   | torchvision ResNet50, SSDLite320, FasterRCNN320 | PyTorch-Doku | Gewichte können Bedingungen der Trainingsdaten tragen | eingeschränkt |
   | MobileCLIP, MobileCLIP2 | – | `apple-amlr` (EV-W-0005) | blockiert |
   | IQA-PyTorch | – | Rechteprüfung negativ | blockiert |
   | Apple Vision, FoundationModels (App) | Systemframework, Version folgt iOS | Apple-SDK | Revision nicht festgehalten (B-30) |

   Rund 90 % des Pools sind ungeprüft (B-24). Quittungen nennen keine Abhängigkeitsversionen (B-25).

### D.2 Alternative Forschungsdesigns und Prioritäten

| Design | Kern | Bewertung |
|---|---|---|
| **1 Entscheidungsgetriebenes Minimalportfolio (empfohlen)** | drei bis fünf Produktfragen mit Primärendpunkt, Rechenbudget in Stunden und Abbruchkriterium; übrige Einträge mit den Dispositionen `excluded`, `reference_only` oder `not_applicable` samt Begründung und Beleg (`coverage_launch_gate.py:40-48`) | mit 0 EUR machbar; liefert Produktnutzen; verlangt E-2 und eine Regeländerung, weil voller Korpus, drei Runden und Mindestzahlen im Validator festgeschrieben sind (`expanded_test_coverage.json:298`, `validate_expanded_coverage.py:43-44`) |
| 2 Produktintegrierte Auswertung auf dem Gerät | Kennzahlen nur aggregiert, mit Einwilligung, im Diagnosebericht | passt zum Versprechen „Auswertungen verlassen nie das iPhone“; braucht E-9 und Eigentümerregeln |
| 3 Status quo | 477 Kandidaten, 14 Aufgaben, drei Runden, voller gemeinsamer Korpus | mit 0 EUR absehbar nicht erreichbar (B-11) |

Vorgeschlagene Produktfragen für Design 1. F1 und F2 sind gleichrangig: Seit E30-17 ist Albumist eine Reise-App, und
die Reisen-Erkennung trägt Startseite, Reise-Alben und Film; die Schwellen der Bilderkennung tragen Themen, Suche und
Dokumente. F2 ist früher prüfbar (öffentliche Daten), F1 braucht synthetische Szenarien und Gerätekennzahlen.

- **F1 (T09):** Wie gut erkennt Albumist Reisen? Synthetische Szenarien mit bekannter Wahrheit (Zuhause-Regeln,
  Zeitzonen, Rückkehr) plus aggregierte Kennzahlen auf dem Gerät des Eigentümers, sofern E-9 das zulässt. Ergebnis:
  nur geänderte Regeln, kein neuer Umfang.
- **F2 (T02, T11):** Sind die Vision-Schwellen für Themen und Suche richtig gesetzt? Arme: Original und Apple Vision.
  Maß: Precision bei fester Recall je Thema, gruppiertes Konfidenzintervall. Ergebnis: nur neue Schwellen. Laufzeit:
  macOS-Runner (E-3); Standard-Runner in öffentlichen Repos sind laut GitHub kostenlos (EV-W-0011), ob das gewählte
  macOS-Label dazu zählt, vorab in der Abrechnung bestätigen. macOS-Vision ist ein Stellvertreter; die Endprüfung
  geschieht auf dem iPhone. Die Vision-Revision wird festgehalten (B-30).
- **F3 (T06, T07):** Treffen Dokument- und Bildschirmfoto-Alben? Daten: lizenzklare öffentliche Dokumentsätze.
- **F4 (T05, T13):** Titelbilder und Film erst nach E-9; technische Metriken von T13 sind schon jetzt zulässig.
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
| R-5 Modellwechsel durch iOS-Updates | Vision-Revision nicht je Analyse festgehalten | B-30 |
| R-6 Ortsnamen | CLGeocoder veraltet (in `deprecations.json` gelistet); Verhalten ohne Netz ungeprüft | B-21 |
| R-7 Reisefilm | 3D-Karte nur auf dem Mac vermessen; Bildrate und Akku auf dem iPhone SE ungemessen | B-21 |
| R-8 Sicherung und Wiederherstellen | auf neuem iPhone ungetestet (`KNOWN_LIMITATIONS.md:527-531`) | B-21 |
| R-9 PhotoKit ohne bedingtes Löschen | dokumentiert und durch erneute Zählung abgefedert (`KNOWN_LIMITATIONS.md:475-481`) | – |

**Natives Testprotokoll (Vorschlag; Durchführung nur mit Freigabe des Eigentümers).** Alle Daten bleiben auf dem
Gerät; exportiert werden nur Aggregatzahlen, die der Eigentümer selbst weitergibt. Der Diagnosebericht der App erfasst
schon Akkuverbrauch, Wärme und MetricKit-Zahlen (`docs/PRIVACY.md:239`) und ist das erste Messmittel.

1. Geräte nach `.github/toolchain.json` und CLAUDE.md: iPhone SE (3. Generation) und iPhone 18 Pro mit iOS 27.x;
   ein Gerät mit iOS 26 nur zur Mindestversion, beschriftet; für den iCloud-Abgleich ein zweites Gerät. Kosten 0 EUR
   nur, wenn die Geräte vorhanden sind (E-10).
2. Mediatheken: Albumists eigene Beispielbibliotheken mit 5.000, 20.000 und 100.000 Objekten auf einem Testgerät;
   einen iCloud-optimierten Anteil nur, soweit vorhandener Speicher reicht; dazu die echte Mediathek des Eigentümers
   nur auf dessen Gerät.
3. Messen: Zeit bis zum ersten Vorschlag; volle Analyse p50 und p95 aus drei kalten und drei warmen Läufen;
   Spitzenspeicher; Akkuverbrauch je 1.000 Fotos ohne Ladekabel und CPU-Zeit; Verlauf des Wärmezustands mit korrekter
   Pause und Fortsetzung; Abschlussquote des Hintergrundlaufs über drei Nächte; Abstürze und Watchdog-Abbrüche;
   Rückgängig Ende zu Ende mit Abgleich auf dem zweiten Gerät; alle Abläufe im Flugmodus; Bildrate und Ruckler des
   Reisefilms auf dem iPhone SE; Kosten von `fullfsync` bei 300 Schritten im A/B-Vergleich; Sicherung und
   Wiederherstellen auf ein anderes iPhone.
4. Funktion: Kauf und Wiederherstellen in der Sandbox oder über TestFlight; begrenzter und abgelehnter Fotozugriff;
   Formatmatrix (HEIC, ProRAW, Live Photo, Kinomodus, Bildschirmfotos; B-12).
5. Grenzwerte legt der Eigentümer vorher fest (E-10). Ergebnis ist ein Messprotokoll gegen diese Grenzen, kein
   Einzelwert.

### D.4 Integration und alternative Gesamtarchitekturen

Heute ist die App ein reiner Apple-Stack auf dem Gerät (Vision, optional FoundationModels, MapKit, CLGeocoder), ohne
Modelle Dritter und ohne eigenen Server. Die Forschung ist ein großer Python-Kandidatenpool auf Oracle. Ein Weg von
Forschungsergebnissen ins Produkt ist nicht beschrieben (`research/testsuite/coverage.json`, Lücke „product
integration“), und Version 1 ist im Umfang eingefroren; in v1 können Ergebnisse nur Schwellen und Regeln ändern.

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

Bewertung: Albumists verteidigbare Merkmale sind Analyse auf dem Gerät ohne Konto, echte Alben und Ordner in Apples
Fotos-App und Filme aus der vorhandenen Mediathek; Kartenbilder lädt auch Albumist von Apple (B-17). Die gelesenen
Seiten beschreiben die Flugvideos der Reise-Apps als Videos „of your recorded route“; Albumist rekonstruiert Reisen
nachträglich aus Fotos. Das ist ein mögliches Alleinstellungsmerkmal, am Markt aber ungeprüft. Apple liefert
Reisen-Sammlungen und Rückblick-Filme kostenlos im System; ob Nutzer für Albumists Film zahlen, ist offen (B-28). Eine
eigene Prüfung der Reise-Apps vom 01.12. liegt außerhalb der Repositories (`docs/DECISIONS.md:135`) und wurde nicht
eingesehen. Für einen Einmalkauf (E30-21) ist ein vorab festgelegter Tester-Vergleich vor der Einreichung der
günstigste Beleg.

### D.6 Ressourcen, Kosten und Wiederherstellung

- **Oracle:** `VM.Standard.A2.Flex` mit 4 OCPU, 48 GB und 100 GB Boot-Volume (`main.tf:171-179`), Boot-Volume wird
  beim Löschen nicht erhalten (`main.tf:194`), Aufräumtermin `trial_cleanup_deadline = 2027-01-06` (`main.tf:35`).
  Runner und Telemetrie enden am 06.01.2027 von selbst (`private_task_runner.py:18,56`; `install_telemetry.sh:40`,
  22:59 UTC); `worker_budget_guard.py:9` nutzt denselben Termin für die Zulassung von Workern. Das Ende des
  Testzeitraums selbst ist nicht einsehbar. Always Free umfasst laut Oracle nur A1.Flex mit 1.500 OCPU- und 9.000
  GB-Stunden im Monat, also 2 OCPU und 12 GB (EV-W-0002, Seite geändert 12.06.2026; nach Rückfrage der Gegenprüfung 2
  erneut bestätigt); nach Ablauf eines Testzeitraums gelten 30 Tage Karenz, danach werden bezahlte Ressourcen
  zurückgefordert (EV-W-0001). Ein Wiederherstellungsplan oder -test fehlt (B-04).
- **Start und Ende:** „SUCCEEDED“ heißt nur, dass der Starter mit 0 endete; 52 von 76 Task-Skripten lösen Worker ab
  (`start_new_session`, `nohup`, `setsid`). Ein Abschluss braucht eine eigene Worker-Endquittung, gebunden an die
  Startquittung (B-05). Prozessinventar und echte Auslastung waren nicht zugänglich; alle Werte dazu sind historisch,
  keine Live-Messung (B-20).
- **Weitere Rechenleistung:** Deepnote Basic (2 CPU, 5 GiB) und Kaggle mit zwei T4 „when fresh quota permits“ laut
  `governance/ADAPTIVE_FUSION_RESEARCH_PROTOCOL.md:12`; Quoten nicht eingesehen.
- **Kosten:** 0 EUR gilt, solange der Testzeitraum läuft. Danach entweder kleinere Last auf A1 Always Free oder
  Bezahlung (E-4). Die macOS-Läufe der App laufen auf GitHub-Runnern eines öffentlichen Repos; für F2 gilt dasselbe
  Prinzip (EV-W-0011).

---

## E. Maßnahmen und Stop-/Go-Bedingungen

| Prio | Maßnahme | Befund | Abhängig von | Nutzen | Evidenzbedarf | Kosten |
|---|---|---|---|---|---|---|
| P0 | Stoppregel: Forschung nicht als Produktgrundlage, bis Stufe 4 je Frage | B-01 | B-02, B-03, B-20 | verhindert unbelegte Produktentscheidungen | Holdout-Lauf mit Rohbeleg-Hash | 0 EUR |
| P0 | Entscheidung über den Datenschutzweg für natürliche Fotos | B-02 | E-1, B-03 | entsperrt T02 bis T13 | Producer mit rotem und grünem Test | 0 EUR möglich |
| P1, Frist 06.01.2027 | Inventar der Boot-Volume-Daten, Sicherung mit Hash-Liste, Wiederherstellungstest auf einem Ziel ohne Testzeitraum | B-04 | E-4, B-05 | verhindert Totalverlust | Hashes reproduziert, Kontroll-Task identisch | 0 EUR möglich |
| P1 | Signaturprüfung gegen Eigentümerschlüssel im Startpfad; Producer-Attestierung | B-03 | E-5, B-02 | Freigaben werden fälschungssicher | Negativ- und Positivtests | 0 EUR |
| P1 | Task-Kanal trennen: eigener Nutzer, kein Schlüsselzugriff, Netzsperre, Endquittung | B-05 | E-5 | Integrität aller Forschungsquittungen | Test-Task scheitert an Schlüssel, Queue und Netz | 0 EUR |
| P1 | Forschungsfragen F1 (Reisen-Erkennung) und F2 (Vision-Schwellen) gleichrangig ansetzen | B-10 | B-02, E-3, E-9 | Produkthebel ohne Umfangsänderung (Regeln, Schwellen) | Kalibrierungsbericht mit Kurven und Intervallen; Szenario-Ergebnisse | 0 EUR mit öffentlichen Runnern |
| P1 | Minimalportfolio mit Stoppregeln festlegen und Matrix und Validator ändern | B-11 | E-2, B-04 | Forschung wird beantwortbar | Fragenliste, Budget, geänderte Anforderungen, Dispositionen | 0 EUR |
| P1 | Statischer Fotoschutz-Wächter in CI (erlaubt: `SamplePhotos.swift`; Erstellen zusätzlich `DemoLibrary.swift`, nur Simulator) | B-14 | – | Kernversprechen technisch abgesichert | Negativtest schlägt an | 0 EUR |
| P1 | Belegindex und gezielte Lesefreigaben | B-20 | E-6 | Ausführungsbehauptungen prüfbar | Indexeintrag mit Hash je Behauptung | 0 EUR |
| P1 | Natives Messprotokoll vor der Einreichung | B-21 | E-6, E-10 | Hänger, Abbrüche, Akkuprobleme früh erkannt | Protokoll gegen Grenzwerte | 0 EUR mit vorhandenen Geräten |
| P1 | Validierungsweg für T05 und T13 | B-27 | E-9 | Film und Ästhetik werden prüfbar | schriftlich festgelegter Weg | 0 EUR |
| P2 | Holdout parsen, binden, Disjunktheit prüfen; `reuse` binden | B-07 | – | gültige Runden 2 und 3 | Negativtests | 0 EUR |
| P2 | Tailscale-ACL begrenzen oder Dienst entfernen; IaC nachziehen | B-06 | E-8 | weniger Angriffsfläche | ACL-Export | 0 EUR |
| P2 | Vision-Revision und iOS-Build je Analyse festhalten | B-30 | B-10 | reproduzierbare Schwellen | Speicherung je Analyse, Regressionstest | 0 EUR |
| P2 | Spezifikation nachziehen oder auf TEST_PLAN verweisen; Kriterien für den Reisepass | B-29 | – | ein Soll für alle Leser | Kriterien mit Testnamen | 0 EUR |
| P2 | Tester-Vergleich gegen Apple-Rückblick und eine Reise-App | B-28 | E-9 | Beleg für den Kaufgrund | Präferenzanteil mit Intervall | 0 EUR |
| P2 | Native Formatmatrix | B-12 | E-2 | T01 und T12 abgedeckt | Matrix mit Ergebnis | 0 EUR |
| P2 | Nur-melden-Einträge beheben; `since` strikt als Datum | B-13 | B-21 | hartes Urteil | zwei volle Läufe hart grün | 0 EUR |
| P2 | Weitere: 30k-Werte und Quittung (B-09), Tester-Hinweis (B-18), Altregister (B-22), Rechteprüfung nur priorisiert (B-24) | – | E-7, B-11 | konsistente Register | siehe Register | 0 EUR |
| P3 | Hygiene: B-08, B-15, B-16, B-17, B-19, B-23, B-25, B-26 | – | E-11 für B-19 | weniger Restrisiko | siehe Register | 0 EUR |

**Stop-/Go-Bedingungen**

- **STOP Forschungsaussagen:** keine Produktentscheidung auf Forschungsbasis, bis die jeweilige Frage Stufe 4 erreicht
  (B-01).
- **STOP Zulassung und konfirmatorische Läufe:** bis E-1 entschieden ist, ein Producer mit Tests existiert (B-02) und
  Vertrag, Policy und Sample-Plan signaturgeprüft werden (B-03).
- **STOP Runde 2:** bis B-07 behoben ist.
- **FRIST 06.01.2027:** Sicherung und Wiederherstellungstest erfolgreich; bis dahin keine Zustände, die nur auf der VM
  liegen (B-04).
- **GO sofort:** nicht konfirmatorische Arbeit (Softwarekontrollen, Trockenläufe mit synthetischen Daten,
  synthetische Reisen-Szenarien für F1, Rechteprüfung priorisierter Kandidaten, Härtung nach B-03, B-05, B-07).
- **App:** Im gelesenen Fotoschutz-Code wurde kein P0-Fehler gefunden. Für die Einreichung gelten als Go-Bedingungen:
  native Messungen innerhalb der Grenzen des Eigentümers (B-21, E-10); Fotoschutz-Wächter aktiv (B-14); Spezifikation
  nachgezogen oder auf die Kriterien in `docs/TEST_PLAN.md` verwiesen, Kriterien für den Reisepass (B-29);
  Nur-melden-Liste leer oder je Eintrag vom Eigentümer freigegeben (bestehende Regel, B-13); Einreichungs-Build über
  das volle Tor. Ein Build über die Schalter `fast` oder `owner` (CLAUDE.md, E30-36) braucht eine dokumentierte
  Risikoannahme des Eigentümers; diese Schalter hat Phase A nicht geprüft. Aus all dem folgt keine Freigabe; die
  Entscheidung bleibt beim Eigentümer.

---

## F. Quellen, Grenzen, Kommandos und Entscheidungen

### F.1 Geprüfte Quellen (Zählung aus `01_quellen_abdeckungsmatrix.csv`)

| Quelle | vollständig | teilweise | gegengeprüft | maschinell | ausgeführt | Muster-Scan | nur inventarisiert | Binär (nur Hash/Pfad) | zurückgestellt | offen |
|---|---|---|---|---|---|---|---|---|---|---|
| Research `0ad28ea` (1.169 Dateien) | 13 | 17 | 3 | 23 | – | – | 939 | 136 | 38 | – |
| Medienzweig `434072b` (1.174) | 5 | 1 | – | – | 4 | – | 1.164 | – | – | – |
| iOS `cca53fa` (1.425) | 12 | 26 | 4 | 571 | – | 457 | 304 | 42 | 6 | 3 |
| Extern (20) | 9 Web gelesen, 3 Web teilweise (Titel oder Metadaten), 4 GitHub-API ausgewertet | | | | | | | | | 4 nicht zugänglich (EV-X-0004, EV-N-0001 bis EV-N-0003) |

„Nur inventarisiert“ heißt: Pfad, Blob und Größe erfasst, Inhalt nicht gelesen. Im Medienzweig sind das die mit
`main` identischen oder für den Diff unerheblichen Dateien. Die Matrix führt den Stand vor Gegenprüfung 2; die dort
zusätzlich gelesenen Stellen stehen in `08b` und F.7.

### F.2 Nicht geprüft

- `docs/TESTFLIGHT.md` mit Upload-Toren, erlaubten Wiederholungen und den Schaltern `fast` und `owner`;
  `docs/DECISIONS.md` (nur Suche), `docs/ALBUM_MATCHING.md`, `docs/DATA_MODEL.md`.
- Der größte Teil der rund 1.000 Swift-Dateien (nur Muster-Scan und gezielte Ausschnitte); Berechtigungen und
  Fehlerbehandlung im Detail; die Kauflogik; Bildschirme und Design (Umfangsausnahme UA-5); der Inhalt geteilter Bilder
  des Atlas.
- 76 Task-Skripte nur per Suche; BX-Archive, T07-Pilotdokumente und `audit_perceptual.py` nicht gelesen.
- Historische KI-Berichte und Planungsstände (RESUME_CURRENT bis auf eine dokumentierte Ausnahme, QUICK_RESUME,
  APP_INTEGRATION_MASTERPLAN, `governance/history`, `governance/independent_data_audit`, `docs/review`): bewusst
  zurückgestellt; der Abgleich gehört in Phase B.
- Private Belege, Gerätedaten, TestFlight, App Store Connect, Environment-Schutzregeln (Proxy verweigert, EV-X-0004),
  Tailscale-ACLs, die Prüfung der Reise-Apps vom 01.12. auf dem Projektlaufwerk.

### F.3 Grenzen

Kein Swift im Container, also kein eigener Build. Keine Medienansicht (Regel). Webfakten vom 13.12.2026.
Wettbewerbsvergleich nur aus öffentlichen Seiten. Eine Ausnahme von der Leseregel: Diff-Zeilen von
`governance/RESUME_CURRENT.md` in den Commits 0ad28ea und f8fd8da, weil sie der einzige Beleg für Start- gegen
Abschlussstatus des Filters waren. Der wortgleiche Bericht der Gegenprüfung 1 ging durch eine Kontextverdichtung
verloren; „Originalbefunde erhalten“ ist für diesen einen Bericht nicht erfüllt. Erhalten sind seine Ergebnisse je
Prüfpunkt (`08_gegenpruefung.md`) und je Befund (Spalte `gegenpruefung` im Register). Der Vorentwurf vor
Gegenprüfung 1 (`99_entwurf_vor_gegenpruefung.md`, Zeilenangaben teils verschoben) und die Stände vor Gegenprüfung 2
(`98_*`) liegen unverändert bei. Gegenprüfung 2 hat acht Hilfsskripte außerhalb der Ablage angelegt und wieder
gelöscht und zwei lesende GitHub-Abfragen gemacht; an den geprüften Ständen hat sich nichts geändert (`08b`, Kopf).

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
# Fotoschutz-Muster. Erwartung: deleteAssets und PHAssetChangeRequest nur in App/Albumist/Platform/SamplePhotos.swift;
# PHAssetCreationRequest zusätzlich in App/Albumist/Platform/DemoLibrary.swift (nur Simulator); PHContentEditingOutput nirgends
grep -rnE "deleteAssets|PHAssetChangeRequest|PHAssetCreationRequest|PHContentEditingOutput" --include=*.swift App Sources
```

### F.5 Offene Entscheidungen für den Eigentümer

| ID | Entscheidung | Befunde |
|---|---|---|
| E-1 | Datenschutzweg für natürliche Fotos (Optionen a bis e in B-02) | B-02 |
| E-2 | Forschungsfragen, Stoppregeln, Zurückstellen von T03 und T12, Änderung von Matrix und Validator | B-11, B-12, B-24 |
| E-3 | macOS-Laufzeit für Original und Apple Vision (neuer CI-Lauf im öffentlichen Research-Repo oder anderer Weg) | B-10 |
| E-4 | Zielsystem nach dem Testzeitraum und Umfang der Sicherung | B-04 |
| E-5 | Wer den Signaturschlüssel als Vertrauensanker hält | B-03, B-05 |
| E-6 | Belegindex und gezielte Lesefreigaben für benannte Quittungen | B-20, B-21 |
| E-7 | Altregister liefern oder für abgelöst erklären | B-22 |
| E-8 | Tailscale-Dashboard mit ACL behalten oder entfernen | B-06 |
| E-9 | Validierungsweg für T05 und T13; gelten Tester-Urteile und Kennzahlen aus der eigenen Mediathek als manuelle Prüfung? | B-27, B-28, F1 |
| E-10 | Grenzwerte für die Gerätemessung (p95-Analysezeit, Spitzenspeicher, Akku je 1.000 Fotos, Bildrate) und welche Geräte zur Verfügung stehen | B-21 |
| E-11 | Nur-Lese-Zugang für künftige Auditläufe | B-19 |

### F.6 Modell, Denkstufe und Kontingent

Hauptprüfung mit Claude Opus 5.5 auf Denkstufe max laut Sitzungseinstellung; Gegenprüfung 1 mit Fable auf max per
Agent-Aufruf (etwa 224.000 Tokens); Gegenprüfung 2 mit Fable 5.2 auf max per Agent-Aufruf (etwa 104.000 Tokens). Den
Verbrauch der Hauptsitzung kann der Prüfer nicht messen; der Eigentümer sieht ihn unter Einstellungen > Nutzung. Die
fachliche Abdeckung steht in B und F.1 und ist vom Kontingent unabhängig ausgewiesen.

### F.7 Änderungen nach Gegenprüfung 2

Der Hauptprüfer hat jeden übernommenen Punkt an der Quelle nachgeprüft. Der Stand davor liegt in
`98_masterbericht_vor_synthesepruefung.md` und `98_befundregister_vor_synthesepruefung.csv`.

| Punkt der Prüfung | Übernommen | Änderung |
|---|---|---|
| 2.1 „zuletzt gereiht“ unbelegt | ja (`METHODIK.md:21`, `ARCHITECTURE_CAMPAIGN.md:4-6` gelesen) | B-10 neu gefasst: Lücke (ungemessene Schwellen) getrennt von der Nutzen-Hypothese; Kurzfazit, T02, D.1 Nr. 8 |
| 2.2 Kriterien stehen in TEST_PLAN | ja (`TEST_PLAN.md:174-175,210,219-220,1039,1063-1067` gelesen) | B-29 neu gefasst und von mittel auf niedrig gestuft; Go-Bedingung, UA-1 bis UA-4 |
| 2.3 Prüfkommando und Wächter | ja (`DemoLibrary.swift:1,14-15,128,144`) | F.4 und B-14 um die Simulator-Datei ergänzt |
| 2.4 Käufe und Datenschutz zu breit | ja (`Purchases.swift`, `UITestSupport.swift` gelesen) | Kurzfazit in drei Zeilen geteilt; Käufe „nicht bewertet“; S-04 belegt |
| 2.5 Reihenfolge der Fragen, „einziger Hebel“ | ja | F1 (Reisen) und F2 (Schwellen) gleichrangig; „einziger“ gestrichen |
| 2.6 B-30 Suchergebnis | ja (`DeviceInfo.swift:17`, `AlbumistAppTests.swift:34-37`) | Quelle, Gegenbeleg und Kriterium berichtigt |
| 2.7 Video im Hauptstand | ja (`input_gate.py:48,59`) | T01, T12, S-07 |
| 2.8 Ein-Tipp-Anlegen, Hintergrund | ja (`QuickCreate.swift`, `BackgroundWork.swift` gelesen; die Aussage zu `ChangeExecutor` als einzigem Schreiber stammt aus der Gegenprüfung) | AK-2, S-02, B-29 |
| 2.9 Kleinere Punkte | ja, alle | Zustimmung zur Ortsbestimmung (S-03, B-17), S-01, B-28 „auf dem Gerät“, Testzahl, Matrixzahl, Abhängigkeiten in E, R-6, „die Matrix erlaubt das“ (B-11), B-27, Stichtagsbelege (B-04, D.6), Nah-Duplikate (D.1) |
| 3 Lücken | ja | Beweisgrenzen erweitert; Strangübersicht B.4; Primärquellen der Forschung in `04`; D.3 um Kauf, Fotozugriff, Formate und Diagnosebericht ergänzt; Modelltabelle D.1 Nr. 9; Abgabeform: eigene Dateien `10` und `11`, Übersicht in `00_INDEX.md` |
| 4 Beobachtungen | ja | B-13 Laufergebnis; B-01 als Zustandsbefund; B-21 als belegte Lücke; Geräte für E-10; B-28 nennt die Prüfung vom 01.12.; Always Free erneut an der Primärquelle bestätigt (2 OCPU, 12 GB) |
| Eigene Durchsicht vor dem Einfrieren | – | B.4 aus dem Feld `bereich` des Registers erzeugt; dabei B-11 um C, B-12 um D und B-30 um I ergänzt (`skripte/korrekturen_einfrieren.py`); `10` und `11` von `skripte/einfrieren.py`, die Tabelle je Befund in `08` von `skripte/gegenpruefung_08.py` aus Register und Bericht erzeugt |
