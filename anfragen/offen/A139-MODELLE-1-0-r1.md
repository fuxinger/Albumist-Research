# A139-MODELLE-1-0/r1: Fairer Vergleich Apples Bildanalyse gegen SigLIP2/DINOv2 für Albumist 1.0

```text
ID: A139-MODELLE-1-0/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Forschung, Protokoll, Modell-Arme), Claude (App-Einordnung, Apple-Arm)
Klasse: A für Schritt 1 (Protokoll, öffentliche Daten, lokale Rechnung); Kaggle-Läufe nach R-FORSCHUNG/r1, sonst Fuchs' Wort mit ID im Chat; Apple-Arm auf einem Mac = Klasse B (Claude fragt Fuchs mit ID)
Stand: OFFEN
Zeit und Basis: 15.12.2026 16:35, App-main @398df90 (öffentlich), Research-main @673bf9d
Freigabe: Fuchs 15.12. 16:22 im Claude-Strang (E30-57, Karten-Tipp „Auch eigene KI-Modelle prüfen“); externe Läufe siehe Klasse
Frist: Schritt 1 vor dem nächsten Kaggle- oder Mac-Lauf; Stopp: jederzeit
Lieferung und Beleg: —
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
