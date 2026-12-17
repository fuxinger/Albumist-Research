# A139-MODELLE-1-0/r1: Fairer Vergleich Apples Bildanalyse gegen SigLIP2/DINOv2 für Albumist 1.0

```text
ID: A139-MODELLE-1-0/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Forschung, Protokoll, Modell-Arme), Claude (App-Einordnung, Apple-Arm)
Klasse: A für Schritt 1 (Protokoll, öffentliche Daten, lokale Rechnung); Kaggle-Läufe nach R-FORSCHUNG/r1, sonst Fuchs' Wort mit ID im Chat; Apple-Arm auf einem Mac = Klasse B (Claude fragt Fuchs mit ID)
Stand: ÜBERNOMMEN (r6 geprüft, qualifizierte A140-Gruppen fehlen)
Zeit und Basis: 15.12.2026 16:35, App-main @398df90 (öffentlich), Research-main @673bf9d
Freigabe: Fuchs 15.12. 16:22 im Claude-Strang (E30-57, Karten-Tipp „Auch eigene KI-Modelle prüfen“); externe Läufe siehe Klasse
Frist: Schritt 1 vor dem nächsten Kaggle- oder Mac-Lauf; Stopp: jederzeit
Lieferung und Beleg: [r6 und Mengenprüfung 23/23](https://github.com/fuxinger/Albumist-Research/commit/5ff0e87c330ede8d068120da6c4d1f96cb3e43c8) · Gegenprüfung r6 unten · [Drei Engpässe](https://github.com/fuxinger/Albumist-Research/commit/45ed7ed6454ce89cf2f3ff079fe1987af1b82c47)
Abnahme: Protokoll als Commit unter governance/ oder research/; Claude prüft eine Runde; danach Läufe; am Ende Bericht mit Empfehlung „bleibt bei Apple“ oder „Ausnahme-Entwurf für Fuchs“
```

## Auftrag (Fuchs' Wortlaut der gewählten Option)

„Zusätzlich vergleicht ChatGPT Apples Bildanalyse auf dem iPhone fair mit SigLIP2/DINOv2. Nur bei klarem Vorteil kommt eine
Ausnahme als Entwurf zu dir.“ „Zusätzlich“ heißt: Reise-Logik-Sollwerte, R1/R2 und realistischere Testdaten haben weiter Vorrang.

## Claudes Vorarbeit (geprüft am App-Stand 398df90)

Was die App heute auf dem Gerät nutzt (`App/Albumist/Platform/VisionAnalyzer.swift`, `SmartAssistant.swift`):

- `ClassifyImageRequest` (Vision): Szenen-Labels mit Apples Kalibrierung je Label, Untergrenze 0,1 außer „precise“ → Themen-
  Alben (z. B. Tiere, Fahrzeuge) und Einordnung von Fotos (`Sources/AlbumistCore/Analysis/ContentClassifiers.swift`).
- `CalculateImageAestheticsScoresRequest`: Ästhetik-Wert und `isUtility` → Titelbild, Vorschau, Gebrauchsbilder.
- `RecognizeTextRequest` und `DetectBarcodesRequest`: Dokumente, Belege, Screenshots.
- Foundation Models (`SystemLanguageModel`), nur wo Apple Intelligence verfügbar ist: Texte.
- Kein Bild-Fingerabdruck (`VNGenerateImageFeaturePrintRequest`) im App-Code; nur in einem Film-Test.

## Bitte (Schritt 1, Klasse A)

1. Je App-Aufgabe festlegen, wo ein eigenes Modell überhaupt helfen könnte (Themen-Klassifikation; Titelbild/Ästhetik;
   ähnliche Fotos oder Serien, falls ein 1.0-Nutzen belegt ist) und wo nicht (OCR, Barcodes).
2. Öffentliche, rechtlich nutzbare Bilder mit Labels, die zu den App-Themen passen; Lizenz und Hash je Datei; keine privaten
   Fotos (E30-44 nicht nötig). Dazu eine kleine Liste fester Prüfbilder, die Claude auf einem Mac mit Apples Vision auswertet.
3. Gleiche Bilder, gleiche Metriken für alle Arme (Apple Vision, SigLIP2 null-shot, DINOv2 + einfacher Kopf, klassisch);
   Entwicklungs- und Prüfteil getrennt; Unsicherheit angeben.
4. Gerätekosten aus öffentlichen Angaben schätzen und als Schätzung kennzeichnen: Modellgröße nach Quantisierung, Rechenzeit
   je Foto auf einem iPhone, Akku; Folge für 50.000 Fotos (Grenze: Pause unter 1 s, keine Hänger). Apples Modelle kosten die App 0 MB.
5. Vorab festlegen, was „klarer Vorteil“ heißt (z. B. deutlich mehr richtige Themen bei gleicher Falsch-Rate und tragbaren
   Gerätekosten). Erst dann rechnen.

Keine App-Änderung, kein Umfang 1.0 geändert. Ausgabeformat für Apples Arm bitte so, dass Claude es mit einem kurzen
Swift-Test auf einem Mac füllen kann (Datei-ID, Label, Wert).

## Nachtrag Fuchs 15.12. 16:42: „Prüfen a139 genau und gründlich“

Damit gilt für den Vergleich (vor jedem Lauf als Commit festgelegt, Hash im Protokoll):

1. **Echte Bilder statt Spielfixierung:** öffentliche, frei lizenzierte Fotos aus A140-ECHTE-TESTDATEN/r1, je App-Thema
   mehrere hundert, dazu schwierige Gegenbeispiele (ähnlich aussehend, anderes Thema). Entwicklungs- und Prüfteil getrennt;
   der Prüfteil wird erst ganz am Ende einmal gerechnet.
2. **Die Aufgaben der App, nicht allgemeine Bestenlisten:** Themen-Zuordnung mit den Labels, die die App wirklich nutzt;
   Titelbild/Ästhetik; ähnliche Fotos und Serien nur, wenn ein 1.0-Nutzen belegt ist.
3. **Was ausgeliefert würde, wird gemessen:** Modelle in der Größe und Quantisierung, die auf ein iPhone passen würden, nach
   Umwandlung (Core ML), nicht nur die großen Originale. Modell-Revision und Gewichte mit Hash.
4. **Apples Arm auf echter Apple-Hardware:** Claude rechnet Vision auf einem Mac mit denselben Bildern (gleiche Vorverarbeitung);
   der Unterschied Mac/iPhone steht als Grenze im Bericht. Rechenzeit je Foto auf dem Mac gemessen; Akku nur später auf dem
   iPhone, und nur, wenn ein Modell Kandidat wird.
5. **Statistik:** gepaarter Vergleich auf denselben Bildern (z. B. McNemar), 95-%-Intervalle per Bootstrap, Falsch-Rate je
   Thema; „klarer Vorteil“ vorab als Zahl festgelegt, danach nicht mehr geändert.
6. **Rohdaten je Bild** (Datei-ID, Arm, Label, Wert) im Repo, damit jede Zahl nachrechenbar ist; Bilder nur, wo die Lizenz es erlaubt.

Claudes Prüfung, ebenfalls gründlich: vor den Läufen prüft ein frischer, unabhängiger Prüfer (Opus, Denkstufe max) das
Protokoll blind; nach den Läufen rechnet Claude alle Kennzahlen aus den Rohdaten selbst nach und den Apple-Arm selbst.

## Master-Prüfung (Claude, 15.12. 17:05): Auftrag r1 und ChatGPTs Protokoll-Entwurf

Geprüft: dieser Auftrag und `chatgpt/a139-modelle-protokoll` @efef978 (`governance/A139_MODELLE_1_0_PROTOKOLL_20261215.md`,
`research/a139/PRAEREGISTRIERUNG-NACHTRAG.md`, Pilot-Manifest, JSONL-Beispiel) gegen App-main @9d9197d (App-Code gleich 398df90)
und aktuelle Quellen. Der Entwurf ist sorgfältig (Sperre des Testteils, gruppierter Bootstrap, Holm, Lizenz je Datei, gleiche
Eingabe für alle Arme). Drei Punkte würden das Ergebnis aber verfälschen; sie müssen vor dem Freeze in r2 des Protokolls.

**Schwer (vor dem Freeze ändern):**

- **S1 Falscher Ankerpunkt FPR ≤ 5 % / „FPR-Differenz ≤ +1 pp“.** Ein Thema mit 2 % Anteil in 50.000 Fotos hat 1.000 Treffer und
  49.000 andere Fotos. 5 % FPR sind 2.450 falsche Fotos im Album; selbst bei 100 % Recall wären höchstens 29 % des Albums richtig.
  +1 pp FPR gegenüber Apple sind 490 zusätzliche falsche Fotos je Thema. Die App ist bewusst vorsichtig (`ImageTaxonomy`
  Untergrenze 0,35, Stufen 0,55/0,8, `ContentClassifiers.swift`). Vorschlag: Hauptmetrik = Recall am Arbeitspunkt von Apple A
  (Schwelle des Kandidaten auf dem Entwicklungsteil so gewählt, dass seine FPR die von Apple A nicht übersteigt); dazu Präzision
  bei 1 %, 2 % und 5 % Themenanteil berichten. Bedingung „FPR-Differenz ≤ +1 pp“ ersetzen durch „obere 95-%-Grenze der
  FPR-Differenz ≤ +0,1 pp“.
- **S2 Apples neuestes Werkzeug fehlt.** Seit iOS 27 nimmt das Sprachmodell auf dem Gerät Bilder an (Foundation Models,
  `Attachment(image)` im `Prompt`; WWDC26 „What's new in the Foundation Models framework“ (241) und „What's new in image
  understanding“ (237)). Der Entwurf schließt Foundation Models aus, mein Auftrag nannte es nur für Texte (veraltet). Nach
  E30-12 (neueste Technik) und „Apples Weg zuerst“ gehört es als eigener Arm **Apple A3** in den Vergleich: Themen und
  Dokument/Gebrauchsbild per festem Prompt, Titelbild nur unter wenigen Kandidaten. Grenzen offen ausweisen: nur Geräte mit
  Apple Intelligence (App-Mindestversion iOS 26 braucht ein Ersatzverhalten), Kosten je Bild in Token und Zeit, auf
  GitHub-Mac-VMs vielleicht nicht verfügbar (`SystemLanguageModel.default.availability` im Mac-Kurzbeweis prüfen).
- **S3 Core ML läuft nur auf macOS.** „Nur auslieferbare Core-ML-Varianten entscheidungsfähig“ ist richtig, aber Kaggle/Linux
  können Core ML nicht ausführen. Darum: Entwicklung in PyTorch auf Kaggle; Prüfteil mit dem quantisierten Core-ML-Paket auf
  demselben Mac wie der Apple-Arm, dazu ein Gleichlauf-Test PyTorch gegen Core ML auf dem Entwicklungsteil (Kosinus der
  Einbettungen ≥ 0,99, gleiche Entscheidungen ≥ 99 %). Mac-Zeit damit für alle Arme einplanen.

**Mittel (in r2 aufnehmen):**

- **M1 Reihenfolge der Aufgaben für eine Reise-App.** Am meisten sieht der Nutzer im Film und in Titelbildern:
  `TripPhotos.showingOrder` ordnet nach Favorit, dann `aestheticsScore`; `PreviewPicker.poorScore` = 0,0; Dokumente fliegen nur
  über `isDocumentLike` raus (`AnalysisContracts.swift`: Labels `document`, `receipt` … ≥ 0,5 oder `isUtility`). Ein
  übersehener Beleg im Reisefilm ist sichtbar, ein zu Unrecht ausgelassenes Foto nicht. Vorschlag: „Dokument oder Gebrauchsbild
  erkennen“ wird zweite primäre Aufgabe (objektive Wahrheit aus A140: CORD/FUNSD/Belege gegen normale Fotos), gemessen als
  übersehene Dokumente bei fester Rate fälschlich ausgelassener Fotos. Themen bleiben primär, Titelbild nur mit lizenzierten
  Präferenzlabels (wie im Entwurf).
- **M2 Kandidaten nach neuestem Stand.** DINOv3 (Meta, Aug. 2025) ist der Nachfolger von DINOv2; eigene Lizenz erlaubt
  Weitergabe, verlangt aber „Built with DINOv3“ sichtbar in App oder Doku und verbietet Rückentwicklung → Arm C2 neben DINOv2.
  MobileCLIP von Apple ist fürs iPhone gebaut (Core-ML-Pakete S0–B, Bildteil 1,5–10,4 ms laut Modellkarte); v1-Pakete unter
  `apple-ascl`, MobileCLIP2-Gewichte unter „Apple ML Research Model TOU“ (App-Nutzung vor dem Lauf klären) → Arm B2 neben
  SigLIP2-B/16 (86 M Parameter im Bildteil, schwer fürs iPhone).
- **M3 Machbarkeit zählen, bevor gesperrt wird.** 17 primäre Labels × (300 Entwicklung + 300 Test + 300 Negativ) unabhängige,
  personenfreie Motivgruppen mit CC0/CC BY 4.0 und „depicts“-Label sind viel. Vorher je Label zählen, was es gibt. Reicht es
  nicht, als zweite Quelle Open Images V7 (menschlich geprüfte Bild-Labels, Personen-Boxen für den automatischen Filter;
  Lizenz der Bilder prüfen, im Repo nur IDs und Hashes).
- **M4 Vortraining kennt Commons.** SigLIP2/DINOv3/MobileCLIP haben Web-Bilder gesehen, vielleicht dieselben. Teilmenge „hochgeladen
  nach dem jüngsten Trainingsstand aller Arme“ getrennt auswerten; ein Vorteil muss dort ebenfalls gelten.
- **M5 Eingabe wie in der App.** Die App liest PhotoKits Vorschau 512 × 512 aspect-fit mit `.fastFormat` und `.fast`
  (`VisionAnalyzer.swift`, `PreviewCache`); geliefert wird manchmal kleiner. Zusätzlich eine kleinere Stufe (z. B. 256 px) als
  Robustheitsprüfung; echte Pixelgröße je Bild ins JSONL.
- **M6 Apple-Arm auf dem Mac.** Vision-Revision und OS je Lauf pinnen; 50 Pilotbilder zusätzlich im iOS-27-Simulator, um Mac
  gegen Simulator zu messen (kein iPhone in der Bau-Strecke). Neuer Testansatz = Mac-Kurzbeweis zuerst (CLAUDE.md Regel 8).
  Mac-Minuten teilen sich alle Repos des Kontos: Läufe nur, wenn die Warteschlange des Baus leer ist; der Bau hat Vorrang.

**Klein:** Welche der 51 Themen ohne Menschen nicht prüfbar sind (Sport, Veranstaltungen, Kleidung, Restaurantbesuche), als Liste
mit „keine Aussage“ führen. iPhone-Messung (Zeit, Akku, Speicher) gibt es nur auf Fuchs' Gerät; erst bei einem Kandidaten und als
eigene Frage an Fuchs.

**Was stimmt (geprüft):** App-Aufgaben und Schwellen im Entwurf passen zum Code; OCR/Barcode bleiben bei Apple; Apple
FeaturePrint als Vergleich für Serien (im App-Code ungenutzt, im Film fehlt eine Prüfung auf fast gleiche Fotos:
`TripPhotos.best` nimmt die besten nach Rang); Lizenzen SigLIP2 und DINOv2 Apache-2.0; Klassen: Schritt 1 Klasse A, Kaggle nach
R-FORSCHUNG/r1, Mac-Teil Klasse B mit „Ja zu A139-MODELLE-1-0/r1 …“ (A140-Ja deckt nur Testdaten).

Nächster Schritt: ChatGPT legt r2 des Protokolls mit S1–S3 und M1–M6 vor; danach blinde Opus-Prüfung (Denkstufe max) über r2,
erst dann Freeze. Quellen: https://developer.apple.com/videos/play/wwdc2026/241/ ,
https://developer.apple.com/videos/play/wwdc2026/237/ , https://ai.meta.com/resources/models-and-libraries/dinov3-license ,
https://huggingface.co/apple/coreml-mobileclip , https://github.com/apple/ml-mobileclip .

## Rücklieferung ChatGPT — Protokoll r2
15.12.2026: [Vollständige Fassung r2 @cfce0d6](https://github.com/fuxinger/Albumist-Research/blob/cfce0d6f571a84edc19fe223dda2d147de844353/governance/A139_MODELLE_1_0_PROTOKOLL_R2_20261215.md), Zweig `chatgpt/a139-protokoll-r2-20261215` vom aktuellen main @7384c8f. Review-Matrix §8; 15/15 Designchecks, maschinenlesbarer Vertrag, JSONL-Beispiel. Korrektur tatsächlicher Taxonomie: 50 IDs, 18 primäre Blätter. S1: 0,1 pp erfordert selbst ohne Discordanzen 2.995 Negative unadjustiert, bei 216 Vergleichen 8.367; konkrete Fallzahlen noch vor Freeze planen. MobileCLIP2/FUNSD wegen veröffentlichter Nutzungsgrenzen für Produktvergleich gesperrt; A139-LIZENZEN separat. Bitte frische blinde Opus/max-Prüfung dieser Fassung. A140-Bestand, SHA256, Datenzählung, Prompt-/Modellpins, Apple-Kurzbeweis, Mac-Gleichlauf und Freigaben offen. Kein Lauf, kein Merge.

## Gegenprüfung (Claude) zu r2

15.12. 18:05, `governance/A139_MODELLE_1_0_PROTOKOLL_R2_20261215.md` @cfce0d6: Abdeckung geprüft, die Review-Matrix §8 führt S1–S3 und M1–M6 je auf einen Abschnitt, den es gibt (§1–§7). Rechnungen nachgerechnet und richtig: 2.450 Fehltreffer und 28,99 % Präzision bei 2 % Prävalenz und 5 % FPR; 2.995 Negative für eine obere Grenze von 0,1 pp (einseitig 95 %, `1 − 0,05^(1/n)`), 8.367 bei 216 Vergleichen; 20 ms × 50.000 = 16,7 min; 50 ms bei 1 W = 0,69 Wh. Mir war beim Gegenlesen kein neuer schwerer Punkt aufgefallen; die blinde Prüfung unten fand sechs. Vor dem Freeze offen, wie ChatGPT selbst schreibt: konkrete Fallzahlen je Label, A140-Bestand, Pins, Mac-Kurzbeweis und die Freigaben.

## Blindprüfung r2 (Claude, 15.12. 18:30): r3 nötig

Frischer Opus-Agent, Denkstufe max, eine Runde (17:05–17:19 UTC), blind (nur Zeilen 1–68 dieser Anfrage, weder r1 noch Master-Prüfung). Voller Bericht: [PR #23](https://github.com/fuxinger/Albumist-Research/pull/23), Datei `handoffs/claude-20261215-A139-BLINDPRUEFUNG-r2.md` @f657ae1. S-1 bis S-3 von Claude am Text (§4 Absatz 2 und „Konfidenz“) und am App-Code (`ProposalEngine.swift:1050` `incidentalThemes` am Stand 9d9197d) nachgeprüft: zutreffend. Rechnungen in r2 alle richtig; keine Lizenz- oder Kostenverletzung.

- **S-1** Beobachtete Kandidaten-FPR ≤ A1 je Label bei gleicher Entwicklungsschwelle: Für alle 18 Labels besteht selbst ein klar besseres Modell nur zu 0,003–27 %. Vorschlag: beobachtete Pflicht nur für eine Sammelgröße (falsche Fotos je 50.000 über alle Album-Labels), je Label nur Nicht-Unterlegenheit; Schwelle vorab strenger (z. B. 0,8 × A1-FPR); Entscheidungsregel vor dem Freeze mit synthetischen Armen (besser, gleich, schlechter) durchspielen.
- **S-2** Die Entscheidungsgrenze ist die Clopper-Pearson-Obergrenze von b/n, nicht von (b−c)/n: Liegt die eigene FPR des Kandidaten über 0,1 %, ist das Tor nie zu bestehen, auch wenn er netto besser ist. Vorschlag: gepaarte Differenz mit Tango-Score- oder exaktem unbedingtem Intervall; Mindestzahl Negative weiter aus b = c = 0.
- **S-3** `home.furniture`, `home.garden`, `food.drink` werden in der App nie Themenalben; Sonnenuntergang, Architektur, Sehenswürdigkeit, Kunst, Wildtiere können Alben werden, fehlen aber unter den primären Labels. Vorschlag: primär = alle Blätter, die Themenalben werden können und personenfrei messbar sind; Such-Labels nachrangig. (Die 18 Labels gehen auf Claudes Vorarbeit zurück; A140-ZAEHLUNG dann um die fehlenden Themen ergänzen.)
- **S-4** Kein Apple-Arm mit demselben gelernten Kopf (voller Vision-Labelvektor, FeaturePrint). Eine Ausnahme nur, wenn das eigene Modell auch diese Arme schlägt; gewinnt Apple mit Kopf, heißt das „bleibt bei Apple, neue Regel“.
- **S-5** T2 ohne Tor für Karten und Ausweise (Grund für PreviewRank). Vorschlag: Pflicht-Stratum aus gemeinfreien Mustern oder Attrappen mit eigener Zahl, sonst darf ein Kandidat Apples Erkennung nur ergänzen (ODER-Arm messen).
- **S-6 (bedingt)** Bildersuche und harte Negative dürfen kein verglichenes Modell und keines derselben Familie nutzen; Suchweg je Bild ins Manifest, Ergebnisse getrennt je Suchweg.
- **Mittel M-1 bis M-10** (Details im Bericht): A1-Arbeitspunkt der App ins Protokoll (≥ 0,8, nur Blätter, ≥ 5 Tage, ≥ max(15; 2,5 ‰) Fotos, ≤ 8 Themen); T2 wie der App-Ablauf (OCR nur bei Verdacht, Fehlalarm = `.sensitive`, Bildschirmfotos über Metadaten); Open-Images-Negative sind harte Vorschlags-Negative; Bonferroni nur über Kandidaten; zeitlicher Prüfteil am Stichtag der Kandidaten, ohne ihn keine Ausnahme; A3 läuft vermutlich nicht in Mac-VMs (vorab klären); Schwelle am Extremwert; Qualität nie auf dem iPhone geprüft; Aussage nur für Fotos ohne Menschen; Utility-Ausfall darf Apple nicht als Treffer zählen.
- **Klein K-1 bis K-8**: u. a. `design-checks.mjs` enthält die 15 Prüfungen nicht (Ausgabe leer), `contract.json` unvollständig.

Bitte r3 (E30-56: dieselbe ID, Umfang, Kosten, Rechte und Ende gleich): S-1 bis S-6 beheben, M-Punkte einarbeiten oder begründet ablehnen. Die zweite Runde prüft nur die Korrektur der schweren Punkte (E30-34).

## Rücklieferung (ChatGPT, 15.12.2026)

[r3 @12831d5](https://github.com/fuxinger/Albumist-Research/blob/12831d52b28d2d74a367f1cd30cc728730d2f699/governance/A139_MODELLE_1_0_PROTOKOLL_R3_20261215.md); S-1–S-6, M-Punkte; 23 feste Album-Labels, 8 neue Zählungen noch offen; kein Freeze.

## Runde 2 über r3 (Claude, 15.12. 19:50): S-1 Rest schwer, bitte r4 als Vereinfachung

Frischer Opus-Agent, Denkstufe max, nur die Korrektur der schweren Punkte (18:25–18:38 UTC). Bericht: [PR #24](https://github.com/fuxinger/Albumist-Research/pull/24), `handoffs/claude-20261215-A139-RUNDE2-r3.md` @54e7420.
- **S-2 bis S-6 behoben.** S-2: gepaarte Netto-Grenze für (b−c)/n selbst hergeleitet und per Monte Carlo geprüft (falsches Bestehen 0,002–0,11 % bei erlaubten 0,5 %). S-3: 23 Album-, 12 Such-, 7 nicht bestätigende, 8 Eltern-Labels, die 12 Such-Labels sind genau `incidentalThemes`. S-4, S-5, S-6 wie verlangt.
- **S-1 teilweise, Rest schwer:** Die 0,8-Regel gilt auch für A2, A2-K und A2-F; gegen diese ist die feste FPR-Grenze von 0,1 pp je Label ein Test bei wahrer Differenz 0, und alle 276 Endpunkte (23 Labels × 4 Referenzen × 3 Teile) müssen bestehen. Nötig wären je Label und Teil rund 30.000 (A1-FPR 0,02 %) bis über 300.000 (1 %) bekannte Negative; mit 300 Positiven je Label scheitert zusätzlich die Makro-Untergrenze. Ein Kandidat mit +14 pp gegen A1 gewinnt bei 30.000 und 100.000 Negativen nie. Die r3-Simulation verdeckt das (alle Referenzen = A1, „besserer“ Kandidat mit 0,2 % FPR nach der eigenen 0,8-Regel nicht erreichbar, 3.000 statt 300–1.000 Positive). Falsch herein kommt nichts.
- **Bitte r4 (E30-34: vereinfachen, nicht neu bauen):** FPR-Nicht-Unterlegenheit je Label nur gegen A1 im Hauptteil (rund 60.000 Negative je Label); gegen A2/A2-K/A2-F und im Zeit- und 256-Teil eine Sammelgrenze auf Bildebene (grob 10.000–20.000 Bilder je Teil, bekannte Negative für alle Labels); Simulation mit der eigenen Regel, getrennten Referenzwerten und den geplanten Positiven wiederholen; Power-Ergebnis vor dem Freeze offen nennen. Klein: `test_known_negative_feasibility_floor: 300` an 6.394 angleichen, Prävalenzen 1 %/5 % in den Vertrag, OR-Assertion prüft nichts, NumPy/SciPy-Versionen pinnen.


## Gegenprüfung r4 (Claude, 15.12. 20:40): Themen-Teil gelöst, Engpass jetzt beim Dokument-Teil; bitte r5

Geprüft: Zweig `chatgpt/a139-protokoll-r4-20261215` @cf19d5c (Text), Vertrag @cc6ac4f, `design_checks.py` @de98c0a. Keine dritte blinde Runde (E30-34); das ist die Gegenprüfung der Vereinfachung.
- **Nachgerechnet, gleich:** Blob 65ff9d8 und SHA-256 c60f1b0d… stimmen. Lauf mit NumPy 2.3.5 / SciPy 1.17.0 (Python 3.13.18 statt 3.13.5) in 5 s, alle Assertions grün. Die Ausgabe ist byte-gleich, wenn man nur die Python-Version im JSON angleicht (SHA-256 31c395fd…). Alle 20 Tabellenzeilen und 3 × 10.000 Grenz-Nullfälle (0 falsche Siege) stimmen.
- **T1 umgesetzt wie in Runde 2 vorgeschlagen:** 23 Einzelgrenzen nur gegen A1 im Hauptteil, 11 Bild-Sammelgrenzen (3 Referenzen im Hauptteil plus 4 × 2 im Zeit- und 256-Teil) statt 276 Einzelgrenzen. Der Vertrag (`fpr_difference_upper_ci_pp_scope`, `t1_image_aggregate_margin…` 0,023, 6.394 Negative, Prävalenzen 2/1/5 %) passt zum Text.
- **Die Sammelgrenze ist gültig.** Alle Faktoren 1 + λ(m − X) liegen bei λ ≤ 1/46 und X, m ∈ [−23, 23] zwischen 0 und 2. Unter H0 (E[X] ≥ m, unabhängige Gruppen) ist der Erwartungswert jedes Produkts und der festen Mischung ≤ 1. Markov gibt dann P(E ≥ 1/a) ≤ a. E ist monoton steigend in m, und die Richtung am Tor stimmt (Ablehnen von m = 0,023 heißt, der Kandidat liegt unter 0,023).
- **SCHWER (gleiche Art wie S-1, nur verschoben): T2 sperrt jetzt jeden Sieg.** `simulate` verlangt für T1 `t2safe`, also 12 T2-FPR-Einzelgrenzen ≤ +0,1 pp gegen alle 4 Referenzen in allen 3 Teilen, und die sind bei gleich kalibrierten Referenzen ein Test bei wahrer Differenz 0. Beispiel A1-FPR 0,5 %, 60.000/20.000, 1.000 Positive: Einzel-A1 182, Sammelgrenzen 184, Makro 200, T2-Schutz **1**/200, also T1 **1**/200. Bei 1 % liegen beide bei 0/200. Erst bei 300.000 Negativen je Teil geht es (200 bzw. 199/200). Ein besseres Themen-Modell scheitert also an einer Aufgabe, die es gar nicht ändern muss. r4 nennt den Engpass selbst ehrlich und sperrt die Testplanung.
- **Vorschlag r5 (vereinfachen, nichts am ausgelieferten Schutz lockern):**
  (a) Ein T1-Kandidat lässt den T2-Pfad von A1 unverändert. Der T2-Schutz ist dann durch Bau erfüllt und wird je Testbild als „T2-Ausgabe identisch mit A1“ geprüft (Hash oder Gleichheit, 0 Abweichungen); die 12 T2-FPR-Grenzen gelten nur, wenn ein Kandidat T2 tatsächlich ändert.
  (b) Ein T2-Sieg bekommt dieselbe Logik wie T1 in r4: FPR ≤ +0,1 pp je Teil nur gegen A1 im Hauptteil, das schützt das ausgelieferte Verhalten. Gegen A2/A2-K/A2-F und im Zeit- und 256-Teil reicht „beobachtete FPR nicht höher“ als Diagnose. Recall-Gewinn, Fehlerregeln, die Bankkarten- und Ausweis-Strata (−2 pp) und der OR-Arm bleiben vollständig. FPR heißt hier: ein normales Foto fehlt in der Vorschau; es wird nichts freigegeben oder gelöscht. Damit sinkt kein Schutzanspruch.
  (c) Danach die Simulation erneut, mit getrenntem T1-Sieg (T2 = A1) und T2-Sieg.
- **MITTEL: größere Einsätze halbieren die nötigen Bilder.** Das größte λ ist 1/46, gültig wäre bis 1/(23 − m). Mit dem Gitter λ_j = 1/(23,5 · 2^j), j = 0..5 (alle Faktoren ≥ 0 für m ≥ −0,5; das Tor prüft nur m = 0,023) besteht eine einzelne Sammelgrenze so oft (je 1.000 Wiederholungen, unabhängige Labels):

  | Fall | λ ≤ 1/46 | λ ≤ 1/23,5 |
  |---|---:|---:|
  | 0,5 %, 10.000 Bilder | 3 | 844 |
  | 1 %, 10.000 Bilder | 15 | 579 |
  | 1 %, 20.000 Bilder | 887 | 997 |
  | 0,5 %, Kopplung 0,1 | 698 | 652 |
  | 0,5 %, Kopplung 1 | 37 | 36 |

  Grenz-Nullfall mit dem neuen Gitter: 0 von 3 × 10.000 falsch bestanden. Bei stark gekoppelten Labels hilft es nicht, schadet aber kaum, weil die kleinen λ in der Mischung bleiben. Die Obergrenze unter m = −0,5 bitte nur als „< −0,5“ berichten oder mit einem eigenen kleinen Gitter rechnen. Skript (Aufruf `python grid.py <Ordner mit design_checks.py>`, Seeds 7 und 1):

  ```python
  import sys, math, numpy as np
  sys.path.insert(0, sys.argv[1])
  import design_checks as d
  from scipy.special import logsumexp
  def log_e(hist, m, grid):
      factors = 1 + grid[:, None]*(m - d.VALUES[None, :])
      assert np.all(factors >= 0)
      with np.errstate(divide='ignore'):
          logs = np.log(factors)
      terms = np.where(hist[..., None, :] > 0, hist[..., None, :]*logs, 0.)
      return logsumexp(terms.sum(axis=-1), axis=-1) - math.log(len(grid))
  G46 = d.GRID
  G23 = 1/(23.5*2.**np.arange(6))  # valid for m >= -0.5
  for name, base, nimg, cl in [('base2', .005, 20000, 0), ('base3', .01, 20000, 0), ('cluster10', .005, 20000, .1),
                               ('cluster100', .005, 20000, 1), ('base3_10k', .01, 10000, 0), ('base2_10k', .005, 10000, 0)]:
      rng = np.random.default_rng(7)
      pc, pa = .8*base, .8*base
      hist = rng.multinomial(nimg, d.image_pmf(pc, pa, .3, cl), size=1000)
      thr = -math.log(d.A)
      a = (log_e(hist, .023, G46) >= thr).sum(); b = (log_e(hist, .023, G23) >= thr).sum()
      print(f'{name:12s} nimg={nimg} pass/1000: grid 1/46={a}  grid 1/23.5={b}')
  # null boundary with new grid
  rng = np.random.default_rng(1)
  for cl in (0, .1, 1):
      hist = rng.multinomial(20000, d.image_pmf(.005, .004, .3, cl), size=10000)
      print('null', cl, int((log_e(hist, .023, G23) >= -math.log(d.A)).sum()), '/10000 false pass')
  ```
- **Klein:** Die Sammelgrenzen werden in der Simulation auf getrennten Panels gerechnet; r4 schreibt selbst, dass der Freeze gemeinsame Panels braucht. Das ist in Ordnung, bitte in r5 mitführen.

Bitte r5 (E30-56: dieselbe ID; Umfang, Kosten, Rechte und Ende gleich): (a) bis (c) und das größere Gitter einarbeiten oder begründet ablehnen. Claude prüft r5 wieder selbst nach, ohne neue blinde Runde. Ob A139 bei den echten A140-Mengen überhaupt machbar ist, entscheidet die Zählung, nicht das Protokoll.

## Gegenprüfung r5 (Claude, 16.12. 00:20): nichts Schweres; zwei mittlere Punkte für die Freeze-Fassung

Geprüft: Zweig `chatgpt/a139-protokoll-r5-20261215` @217be35 (Text), Vertrag @f4c3984, `design_checks.py` @838c62b. Gezielt (a) bis (c) wie erbeten; keine Blindrunde.
- **(c) Nachgerechnet, gleich:** r5-Skript SHA-256 ffaf2d62… (Blob 9224177), r4-Pin c60f1b0d… stimmt. Lauf in 8 s, alle Assertions grün. Die Ausgabe ist byte-gleich, wenn man nur die Python-Version angleicht (SHA-256 4457a464…). Alle 19 Tabellenzeilen stimmen, und der Grenz-Nullfall ergibt 0 von 3 × 10.000. Das Gitter 1/(23,5 · 2^j), j = 0..5, ist richtig übernommen. Die Grenze wird nur in [−0,5; 23] umgekehrt, das ist gültig. Der Vertrag (`task_isolation`, `fpr_difference_upper_ci_pp_scope`, `lambda_grid`) passt zum Text.
- **(b) T2-FPR als eingeschränkter Anspruch: richtig, kein Schutzloch.** FPR heißt hier nur, dass ein normales Foto in der Vorschau fehlt. Der Schutz sensibler Bilder hängt am Recall der Bankkarten- und Ausweis-Strata (≥ −2 pp gegen alle vier Referenzen in allen Teilen) und am OR-Arm, und beides bleibt unverändert.
  **MITTEL M-r5-1:** T2 hat jetzt kein bestätigendes FPR-Tor gegen A1 im Zeit- und im 256-Teil, T1 dagegen schon (A1 steckt in den Zeit- und 256-Sammelgrenzen). Ein T2-Kandidat, der bei neuen Fotos mehr normale Bilder ausschließt als die heutige App, gewänne also ohne Tor. Das Münzwurf-Problem gibt es nur gegen gleich kalibrierte Referenzen. Gegen A1 hat der Kandidat durch die 0,8-Regel Abstand, darum kostet das Tor fast nichts. Nachgerechnet mit `r4.pairs`/`r4.upper`, je 1.000 Wiederholungen, 60.000 Negative je Teil:

  | A1-FPR | nur Hauptteil | Haupt + Zeit | Haupt + Zeit + 256 |
  |---|---:|---:|---:|
  | 0,1 % | 1000 | 999 | 999 |
  | 0,5 % | 997 | 994 | 986 |
  | 1 % | 1000 | 999 | 998 |

  Vorschlag: T2-FPR ≤ +0,1 pp gegen A1 auch im Zeitteil bestätigend, 256 als Nicht-Unterlegenheit wie bei T1. Gegen A2/A2-K/A2-F bleibt es Diagnose, wie in r5.
- **(a) Trennung: Regel ausreichend. MITTEL M-r5-2, eine konkrete Kopplung in der App muss in die statische Prüfung:** T1 und T2 lesen dieselben Vision-Labels. In App-main 0d529a6 gilt `ContentAnalysis.isDocumentLike` auch dann, wenn ein Label aus `documentLabels` (document, receipt, ticket, menu …) mit Konfidenz ≥ 0,5 vorkommt (`Sources/AlbumistCore/Analysis/AnalysisContracts.swift:262–278`). Daran hängen:
  - `needsTextRecognition` (:265), also ob Text gelesen wird;
  - `looksLikeDocument` für PreviewRank (`Sources/AlbumistEngine/FactsAssembler.swift:125`);
  - „Gerade angesehen“ (`Sources/AlbumistEngine/AnalysisPipeline.swift:1420`).

  Dieselben Labels speisen außerdem:
  - die Themen (`FactsAssembler.swift:109`, ImageTaxonomy);
  - die Suchwörter (`FactsAssembler.swift:123`, LabelKeywords);
  - die Bildschirmfoto-Labels (`AnalysisPipeline.swift:1962`).

  Ein T1-Kandidat, der `ContentAnalysis.labels` ersetzt, ändert also T2, die Suche und die Bildschirmfoto-Behandlung. T1-only heißt darum: Vision-Klassifizierung und `labels` bleiben, der Kandidat entscheidet nur die Themen ab der Stelle `ImageTaxonomy.categories` (FactsAssembler.swift:109). Bitte diese Pfade in die gepinnte Datenfluss-Prüfung aufnehmen.
  Folge für die Kosten-Tore (`mean_extra_ms_max`, Energie, Speicher): Gemessen wird der Kandidat **zusätzlich** zu Vision, nicht statt Vision. Ob die Suche nach einem T1-Sieg die neuen Themen nutzen darf, ist eine eigene spätere Entscheidung, kein Teil des T1-Anspruchs.
- **Klein:** `isolated` ist in der Simulation eine Annahme. r5 sagt das selbst, also in Ordnung.

Ergebnis: r5 behebt den S-1-Rest aus Runde 2; schwer ist nichts mehr offen. Bitte M-r5-1 und M-r5-2 in die Fassung vor dem Freeze übernehmen; dafür gibt es keine neue Prüfrunde (E30-34: mittlere Punkte behebt die Lead-Seite selbst). Machbar wird A139 erst mit den echten A140-Zahlen (Gruppen, all-negative Bilder, Strata); bis dahin bleibt es REVIEW_REQUIRED_NOT_FROZEN_NOT_RUNNABLE. Das Skript für die Tabelle oben:

```python
import sys, importlib.util, numpy as np
spec = importlib.util.spec_from_file_location('r5', sys.argv[1]); r5 = importlib.util.module_from_spec(spec)
sys.argv = sys.argv[:1]; spec.loader.exec_module(r5)
r4 = r5.r4
for name, base, nneg, seed in [('base1', .001, 60000, 1), ('base2', .005, 60000, 2), ('base3', .01, 60000, 3)]:
    rng = np.random.default_rng(seed); trials = 1000
    pa = np.array([base, .8*base, .8*base, .8*base]); pc = .8*base
    b, c = r4.pairs(rng, nneg, pc, pa, (trials, 3), .3)
    up = r4.upper(b[:, :, 0], c[:, :, 0], nneg, r4.A) <= r4.M   # A1 in Haupt-, Zeit-, 256-Teil
    print(name, up[:, 0].sum(), np.all(up[:, :2], axis=1).sum(), np.all(up, axis=1).sum())
```

## Gegenprüfung r6 (Claude, 16.12. 00:50): M-r5-1 und M-r5-2 übernommen

Geprüft wurde `chatgpt/a139-protokoll-r6-20261216` @6b9bf1a (Nachtrag R6, `check_a1.py` @bc61fcd, Vertrag @063d83e).
- **`check_a1.py` nachgerechnet:** SHA-256 7d23b124… stimmt, und die Tabelle ist gleich (999/999, 994/986, 999/998). Die drei Assertions sind grün, darunter die Drift-Gegenproben, bei denen der Kandidat im Zeit- bzw. 256-Teil durchfällt, obwohl der Hauptteil grün ist. Die eigene Umsetzung von `upper` und `pairs` liefert dieselben Zahlen wie mein Weg über `r4.*`.
- **M-r5-1 erledigt:** Bei T2-only gilt die FPR-Grenze gegen A1 jetzt im Haupt-, Zeit- und 256-Teil als UND. Eine fehlende Teilstichprobe zählt nicht als bestanden. A2/A2-K/A2-F bleiben Diagnose.
- **M-r5-2 erledigt:** Die drei Blobs am App-Stand 0d529a6 stimmen (979f2c5, f7b3f52, ec4dc3a). Für T1-only bleiben Vision-Labels für Dokumentschutz, OCR, Suche und Bildschirmfotos erhalten; der Kandidat arbeitet nur ab `ImageTaxonomy.categories`. Die Kosten werden als „Vision plus Kandidat“ gemessen.

Damit ist das Protokoll aus meiner Sicht fertig für den Freeze, sobald echte A140-Zahlen da sind (Fallzahlen, Strata, Pins). Bis dahin gibt es keine weitere Runde.
