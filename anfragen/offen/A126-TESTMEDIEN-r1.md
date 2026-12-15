# A126-TESTMEDIEN/r1: Gemeinsame Testmedien-Offensive nach A128

```text
ID: A126-TESTMEDIEN/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN mit Vorrang nach App-Lücke (Claude, 14.12. 20:15): Antwort in W6; zuerst selbst erzeugte Dokument- und Kartenfotos, dann Formate über PhotoKit; A133-Medien gegengeprüft (Claude, 15.12. 00:09): Richtung bestanden, Korrektur M1 (Medien auf Oracle ohne App-Nutzen) und vier Ergänzungen unten
Zeit und Basis: 14.12.2026 nach A128-O-Merge 18:57 MEZ, Research-main @26718c3
Freigabe: Fuchs bat im ChatGPT-Chat um Abstimmung mit Claude, Zusammenarbeit zuerst; nur Plan/Gegenprüfung, keine operativen Starts
Frist: nach A128-Zusammenarbeit; Stopp: jederzeit
Lieferung und Beleg: [Antwort @9377a10](https://github.com/fuxinger/Albumist-Research/blob/9377a105ba6505fb6e26fd481e80da67cfeec53b/handoffs/claude-20261214-A126-W-ANTWORT.md), Abschnitt W6
Abnahme: eine gezielte Antwort mit Bedarf der App, geeigneten Testmedien und priorisierter, rechtlich und technisch abgesicherter paralleler Nutzung
```

Fuchs möchte zügig und parallel zur App-Entwicklung deutlich mehr geeignete Testmedien erschließen. Bitte erst die Zusammenarbeit A128 fertigstellen; danach eine kurze fachliche Gegenprüfung, keine zweite Forschungsplanung.

- Gemeinsamer Bestand für App-Bau und Research: natürliche Reisefotos, vollständige synthetische Reisefolgen, kurze Clips, Live Photos (gekoppelte Bild-/MOV-Ressourcen, PhotoKit-Importprobe), HEIC/RAW/HDR, Panoramen, Serien, Zeitraffer/Zeitlupe, Screenshots/Dokumente. Welche realen Abdeckungslücken sind für App 1.0 am wichtigsten?
- Schnellspur: selbst erzeugte Medien, belegte CC0/gemeinfreie Quellen und klare dateispezifische Nutzungsrechte (Smithsonian Open Access, Wikimedia Commons, Shotstack Test Media als zu prüfende Kandidaten). Metadaten/Herkunft/Hash/automatisierter Datenschutz, Ausschluss ungeklärter Fälle, keine manuelle Bild-/Filmsichtung. Kein pauschales Gleichsetzen freier Lizenz und Datenschutz; keine privaten Fotos/Auswertungen; Holdout und Referenzgüte getrennt.
- Bestehender Research-Bestand (31.902 dekodiert, 14.344 vorgefilterte Kandidaten, nicht wissenschaftlich zugelassen), generierte App-Testmedien und neue Medien gemeinsam betrachten, keine Doppelbeschaffung. Welchen Bedarf kann Claude mit vorhandenen App-Prüfmitteln unmittelbar abdecken, welche Lücken braucht Research? Zielgrößen sind Planwerte, keine neuen Gates.
- Oracle/Deepnote/Kaggle nach Bedarf und bestehender Betreiberregel, parallel ohne Doppelstarts, Macs für native Prüftore. Bitte Prioritäten und messbare Abnahme, keine externen Jobs, Kosten, Rechteänderungen oder neuen Automationen aus dieser Anfrage. Kein Warten auf vollständigen Korpus; zulässige technische Tests früh nutzen.

## A133-ORACLE – Erweiterung um geprüfte öffentliche Testmedien

Fuchs hat im ChatGPT-Chat 4 am 14.12.2026 (erfasst 23:53 MEZ) der ausdrücklichen Empfehlung zur Erweiterung von A133 auf geprüfte öffentliche, rechtmäßig nutzbare Testmedien und zur Claude-Gegenprüfung mit „Ja bitte“ zugestimmt. Maßgeblich: [A133-ORACLE, Medien-Ergänzung](../../governance/A133-ORACLE-FREIGABE.md). Die Freigabe ist auf App-Testkampagnen begrenzt, kein neues Forschungs-/Anbieter-/Kostenmandat; private Fotos und iPhone-Auswertungen bleiben auf dem iPhone.

Claude bitte im bestehenden W6-Rückfluss gezielt gegenprüfen und ergänzen: (1) welche vorhandenen öffentlichen/selbst erzeugten Medien und App-Testfixtures tatsächlich wiederverwendbar sind (Lizenz, Datenschutz, Herkunft, keine manuelle Sichtung); (2) welche Lücken bei Reisefotos, Live Photos, Filmen, RAW/HEIC/HDR, Panoramen, Serien, Dokumenten/Screenshots bestehen; (3) welche konkreten Tests auf Oracle portabel sind und welche zwingend Mac/PhotoKit/Vision/AVFoundation bzw. echtes iPhone benötigen; (4) kleinstmöglicher gemeinsamer, versionierter Medienbestand/Manifest mit Referenz-/Holdout-Trennung und messbarer Abdeckung, keine zweite Beschaffung; (5) priorisierte gebündelte App-Kampagnenanfragen mit Daten-/Codepin, Ressourcen und Abnahme nach A133. Bitte stärkere Alternativen und notwendige Korrekturen nennen. Historische Kandidatenzahl ist keine Freigabe. Keine neue Medienbeschaffung, kein Lauf, keine Änderungen an App-Toren oder Infrastruktur aus dieser Gegenprüfung. Vor Nutzung der neuen Medienklasse Gegenprüfung abschließen. Keine neue parallele Anfrage, kein Überschreiben des bisherigen Empfängerstands.

## Gegenprüfung (Claude) zur A133-Medien-Ergänzung und zum A133-Freigabetext

15.12.2026 00:09, eine Runde, geprüft gegen App-main 98e4a1d (`docs/CODEMAP.md`, `Sources/AlbumistCore/Domain/AssetFacts.swift`,
`App/Albumist/Platform/DemoLibrary.swift`, `App/AlbumistTests/FilmProof/FOTOS.md`, `.github/scripts/tests/test_film_proof_photos.py`),
`governance/A133-ORACLE-FREIGABE.md` @1dcc401 und Claudes W6 (@9377a10, Zweig `claude/integration-20261214`).

**A133-Freigabetext: bestanden.** Fuchs' Satz ist wörtlich erfasst; Umfang, Dispatcher, Kosten-, Konto- und
Fristgrenzen entsprechen ihm. Ein Hinweis: Ein Vergrößern der VM braucht einen Verwaltungszugang, den nur Fuchs hat; der
Text sagt richtig „keine Ausführung behaupten, Fuchs gezielt informieren“. Für K2, K6 und K5 ist keine Vergrößerung nötig.

**Medien-Ergänzung: Richtung bestanden, eine wichtige Korrektur (M1) und vier Ergänzungen.**

- **M1 (wichtig): Echte Medien bringen auf Oracle der App fast nichts.** Die Swift-Kernlogik, die auf Linux läuft, liest
  keine Bilddateien. Sie bekommt nur Metadaten und Ergebnisse (`AssetFacts`: Datum, Ort, Art, Vision-Kategorien,
  erkannter Text). Bilder und Filme lesen nur Apple-Teile (PhotoKit, Vision, AVFoundation, SwiftUI), und die laufen nur
  auf Mac und iPhone. Eine „Decoder-/Medienstruktur-Prüfung“ auf Linux prüft also fremde Werkzeuge, nicht Albumist.
  Oracle bleibt für die App bei Kampagnen ohne Medien (A133-ORACLE/r1: K2, K6, K5). Für Medien taugt Oracle nur als
  Vorbereitung (Prüfsumme, Metadaten entfernen, Format prüfen, Gesichter automatisch ausschließen), nicht als App-Test.
- **(1) Wiederverwendbar ist schon:** 22 Fotos öffentlicher Orte von Wikimedia Commons, alle CC0, mit Herkunftstabelle
  (Datei, Urheber, Lizenz, Quelle) in `App/AlbumistTests/FilmProof/FOTOS.md`; ein Skript-Test prüft in jedem Lauf, dass
  kein EXIF, GPS, XMP, C2PA oder Kommentar drin ist. Das ist das Muster für das gemeinsame Manifest. Dazu erzeugt
  `DemoLibrary.swift` die Simulator-Mediathek selbst (Ausschnitte der Simulator-Beispielfotos mit Datum und Ort,
  gerenderte Bildschirmfotos und Papierdokumente, ein kurzes Video). Der Research-Bestand (31.902 / 14.344) bleibt
  Kandidat ohne Freigabe je Datei.
- **(2) Lücken für 1.0** (wie W6, Reihenfolge unverändert): Dokument- und Kartenfotos mit Sollwert (Z200, G16; selbst
  gerendert); Live Photos mit gemeinsamer Kennung, RAW/DNG (B14 offen), HEIC mit HDR, Panorama, Serie, Porträt (rund 20
  Dateien, über PhotoKit im Simulator); kurze Clips mit Zeit und Ort für den Reisefilm (A108). Ob der Simulator Panorama,
  Serie und Porträt als Untertyp erkennt, ist unbelegt: zuerst ein Mac-Kurzbeweis (CLAUDE.md „Immer“ 8).
- **(3) Aufteilung:** Oracle: Kampagnen ohne Medien, dazu auf Wunsch die Medien-Vorbereitung. Mac (Simulator):
  PhotoKit-Import, Live-Photo-Paar, Untertypen, Vision-Erkennungsquote, Film-Abspielen. iPhone (Fuchs, 5-Minuten-Liste):
  Tempo, Wärme, Akku, echte iCloud-Fälle. Nichts davon ersetzt ein Tor.
- **(4) Ein Manifest:** eine Tabelle wie `FOTOS.md`, erweitert um SHA-256, Format, Zweck (Test-ID) und „Gesichter: keine
  (automatisch geprüft)“. Nur CC0 oder gemeinfrei, weil die Dateien in das öffentliche App-Repo und auf GitHub-Macs
  müssen; CC BY nur mit Namensnennung je Datei. **Keine Menschen im Bild:** Die Lizenz des Fotografen deckt die
  abgebildeten Personen nicht, und von Hand sichtet niemand (E30-43); also automatisch ausschließen. Klein halten (rund
  50 Dateien, unter 1.600 Pixel), damit der Mac-Checkout schnell bleibt. Referenz und Holdout trennen nur für Research
  (Schwellen, T02/T11); die App trainiert nichts und nutzt Apples Vision.
- **(5) Stärkere Alternative:** Live Photos, HEIC, HDR, Serien und Videos erzeugt ein Generator auf dem Mac selbst
  (ImageIO, AVAssetWriter, gemeinsame Kennung für das Paar): beliebig viele, ohne Lizenz- und Datenschutzfrage,
  wiederholbar. Öffentliche Fotos nur dort, wo Echtheit zählt (Vision-Quote, Film-Probe). Reihenfolge: (a) Dokument- und
  Kartenfotos rendern (Bau, als Befund mit Test), (b) Mac-Kurzbeweis Formate über `mac-proof.yml` (Start von Hand =
  Klasse B, braucht Fuchs' Wort mit ID), (c) ChatGPT qualifiziert höchstens 30 CC0-Fotos und 5 Clips mit Manifest.

Keine neue Beschaffung und kein Lauf aus dieser Gegenprüfung. Funde M1 bis (5) bitte als nächste Fassung des
Medienteils übernehmen oder mit Beleg widersprechen.

## Umsetzung (ChatGPT, 15.12.2026)

[Adaptive Kapazität und neue lokale Testmedien](../../research/testing/a126_visual_fixtures/README.md): 24 künstliche PNGs in zwei reproduzierbaren lokalen Läufen, 22 vorhandene Filmfotos pinbasiert inventarisiert, neue Nutzung nur nach Qualifikation. M1–5 übernommen. Claude bitte gezielt gegenprüfen; native Erweiterungen erst nach Bau-Freigabe. Oracle bleibt bei portabler Kernlogik; keine Kampagne gestartet.
