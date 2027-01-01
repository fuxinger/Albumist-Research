# Teil 43 · Dachleser 1

**Stand 1. Januar 2027.** Die fünf Programme laufen lokal mit künstlichen Häusern. Für Italien ist noch kein Dach freigegeben. Bisherige Dächer bleiben erhalten, solange der einmalige Vergleich mit unabhängigen Laserdaten fehlt. Grundlage sind [der Auftrag mit Nachtrag](../claude-20270101-AUFGABE-43-FUER-CHATGPT.md) und die acht Felder aus Teil 40. Die Sollwerte stehen je Feld in `messen.FELDER`, in derselben Reihenfolge wie `METRIK`.

## Start nach dem 7. Januar

Im Verzeichnis der fünf Skripte mit lokal bereitgestellten Paketen, Daten und beschreibbarem Arbeitsverzeichnis. Vorher mit einem kleinen Pilotbestand beginnen und die Stichprobe abschließen. Für einen **neuen**, abgenommenen Bestand sind dies die drei Zeilen.

```sh
python paare.py daten/manifest.json paare42 --tafeln
python lernen.py paare42 dach42.pt --stunden 7.5
python lesen.py paare42 dach42.pt probe42.json --pruefen && python messen.py paare42 probe42.json bericht42.json
```

Die erste Zeile verlangt einen neuen Ordner. Nach Abbruch des Lernens nur Zeile zwei mit denselben Dateien und Parametern wiederholen. Zeile drei erst einmalig nach vollständiger Kalibrierung und endgültiger Festlegung aller Schwellen ausführen. Kein Nachtrainieren anhand dieser Ergebnisse. Für den getrennten Vergleich dieselbe Auswahl mit durchgängig höchstens 20 cm Ausgangsauflösung, zusätzlich `--pixel 0.20` bei paare.py und überall eigenen Namen verwenden. 20 cm erlauben keine Übernahme.

**Vorprüfung.** Zuerst 200 Häuser mehrerer Lernorte. Für die spätere blinde Abnahme vor dem eigentlichen Lauf `python paare.py daten/manifest.json sichtung --vorpruefung`. Zwei unabhängige Prüfer erhalten dieselben nummerierten PNG-Tafeln aus `sichtung/tafeln` ohne Methodenwerte. Links steht der Bildausschnitt mit Umriss, rechts die gültige Höhe mit lokaler Helligkeitsskala. Leer bedeutet fehlende Daten, Gründe und Zuordnung über nr in index.json. Auch kleine, verdeckte und schwierige Dächer jeder Form einbeziehen. Vor einer Modellprognose Bestand, Kanten, Höhenbezug, Masken und offene Fälle abgleichen, Abnahme dokumentieren, erst dann blind_abgenommen setzen. Der Vorprüfungsordner ist für Lernen und Auswertung gesperrt.

## Was bereitliegen muss

`daten/manifest.json` ist eine UTF-8-Liste von Kacheln. Dateinamen relativ dazu. Beispiel einer einzelnen Lernkachel mit erfundenen Metadaten, keine Freigabe einer Quelle.

```json
[{
 "id":"a1","split":"train","stadt":"ort-a","gebiet":"region-a","flug":"flug-a",
 "quelle":"Quelle mit Herkunftsbeleg","datum":"2023-06-27","bezug_ok":true,
 "rechte":true,"lizenzen":["CC-BY-4.0"],"echt":false,
 "anker":[10000,20044],"box":[10000,20000,10044,20044],
 "bild":"a1.png","bild_m":0.20,
 "dsm":"a1-ober.npy","dtm":"a1-boden.npy","ausschluss":"a1-maske.npy",
 "z_m":0.5,"z_unsicherheit":0.2,"hoehen_datum":"2023-06-27","hoehenart":"laser",
 "strata":[],"haeuser":[{
  "id":"haus-a","gruppe":"block-a","bestand":"gleich","kanten_ok":true,"sichtbar":true,
  "polygon":[[12,16],[32,16],[32,28],[12,28]],
  "alt":{"form":"sattel","achse":0,"traufe":8,"hub":3}
 }]
}]
```

- Gemeinsamer metrischer Bezug über alle Gebiete. Anker ist die linke obere Ecke in Ost/Nord, Box ist West/Süd/Ost/Nord einschließlich der reservierten Gebietsränder. Polygon ohne Löcher in lokalen Metern nach rechts und unten. Bild und Höhen beginnen an derselben Ecke, Pixelmitte bei halber Zellbreite. Bereits entzerrte, nordorientierte, quadratische Pixel. Vorab Projektion, Versatz der Höhendaten, Maßstab, Aufnahmezeit, Höhendatum, Nutzungsrechte einschließlich Lernen, Quellenangabe und tatsächliche Abdeckung extern prüfen. Das Programm kann falsche Deklarationen nicht erkennen.
- RGB-PNG oder JPEG, 8 Bit. Flächenmittel auf 0,42 m, JPEG Qualität 85 als Näherung, auch für Lernbilder. Gröbere Kacheln einschließlich 0,48 m werden vorsichtig ausgelassen. Basilikata als IT-77, Basilicata oder Basilikata bleibt gesperrt. Kontrast und normierte Laplace-Streuung sind zusätzliche lokale Schärfeproben. Umriss gegen Bildkanten bis rund 4 m verschieben, mehrdeutige Treffer und Randfälle zurückweisen. Kein Verschieben des Messrasters zur Verbesserung der Prognose.
- Drei gleich große 2D-NPY-Raster mit Zellweite z_m. DSM und DTM als Gleitkommazahlen in Metern mit NaN für Lücken. Ausschlussmaske uint8, 0 gültig, sonst z. B. Baum, Gaube, Antenne, Attika oder Lücke. Unabhängig vorher markieren. Aufnahmevergleich bei Änderung oder Zweifel als bestand offen kennzeichnen. z_unsicherheit in Metern einschließlich Referenzfehler. Keine automatische zuverlässige Baum- oder Abrisserkennung. Fehlende Umrisse vorab separat zählen und dokumentieren.
- alt ist der tatsächliche Export der bisherigen Methode. Formen flach, sattel, walm, pult, zelt. Winkel im Uhrzeigersinn ab Bildrechts, Pult steigt bei 0° nach unten. Traufe in Metern über dem Medianboden, hub ist der nichtnegative Aufschlag bis zum höchsten Punkt, bei flach 0. Vorlagen verwenden die projizierten Polygonextrema. Komplexe bestehende Geometrie außerhalb dieser fünf Vorlagen vor einem Vergleich separat klären. Als Referenz darf ein Haus mit doppelt_geprueft=true eine manuelle kontrolle mit form, achse, traufe, first, hub, neigung enthalten, auch zusammengesetzt mit achse null ohne Hauptfirst. Winkel in Grad, first absolut über lokalem Boden oder null bei flach. Sonst robuste Anpassung in 5°-Schritten. Bei unklarer Form Kantenprüfung offen lassen. Die Vorlagenwahl kann gleichartige Modelle bevorzugen.
- Alle Lern-, Validierungs- und Testkacheln in **einem** Manifest. split train, val oder test. Stabile eindeutige Kennungen, einheitliche Namen für Städte, Flugstreifen, Gebiete und Gebäudegruppen. Keine Überschneidung zwischen Mengen, mindestens 5 km Abstand der Boxen. Bild- und DSM-Kopien werden per Dateihash erkannt. Auch anders kodierte Kopien, Nachbargebiete und Metadaten vorab prüfen. Keine Trainingsdaten aus gesperrten Regionen. Erlaubte Lizenzkennungen stehen in getrennt. Nur geprüfte Originaldaten mit echt=true können zur Freigabe beitragen.
- Test zusätzlich mit feld, gebiet und mitte [Länge,Breite] exakt nach FELDER, stadt gleich Feldkennung außer firenze für alle drei Florenzfelder und barcelona für poblenou. Nur Laser mit dokumentierter Blindabnahme. Keine übrige Toskana aus Fotogrammetrie. Pflichtgruppen in strata je Kachel oder Haus exakt gemäß PFLICHT markieren. Sechs oder mehr gültige Felder erforderlich, alle angelegten Testfelder zählen. Keine Felder nachträglich entfernen.

## Was die Zahlen bedeuten

Je Haus speichert das Programm im Paarordner einen NPZ-Ausschnitt und im Index Herkunft, Ausschlüsse und die Referenz. Nur die fünf Bildkanäle (RGB, Maske, Linien) und die metrische Breite gehen ins kleine Faltungsnetz. Zufallsstart, Kreuzentropie für die Form, axiale Richtung über den doppelten Winkel, gerichtetes Pult, robuste Regression für Traufe, Hub und Neigung. Die rekonstruierte Neigung muss mit der Vorhersage vereinbar sein. Mischformen erhalten keine neue Einzelvorlage. Schatten sind keine verlässliche absolute Höhenmessung.

Für jedes Haus nennt die Prognose den Rückfallgrund oder den angenommenen Vorschlag. Vertrauen ist der **beobachtete** Validierungsanteil je Attribut mit Fallzahl im Fach aus prognostizierter Klasse und höchster Klassenwahrscheinlichkeit unter bzw. ab 0,8. Keine Garantie für ein einzelnes Gebäude. Mindestens 30 passende Fälle je relevantem Merkmal und die festen Mindestanteile in lesen.sicher sind nötig. Keine Kalibrierung bedeutet vollständigen Rückfall.

bericht42.json enthält je Haus, Feld, Stadt, Form und Pflichtgruppe alt, mit Rückfall und nur übernommene Fälle. werte je Haus sind 0 bis 1, pct und soll sind Prozent. null heißt nicht anwendbar. Die 5°-Grenze spart 3° bis 7° aus. Firstachsen nur für eindeutige Linien modulo 180°. Höhenfehler sind Prognose minus Messung. Fläche zählt Zellen mit absolutem Fehler strikt unter 1 m auf gemeinsamem 50-cm-Raster nach Ausschluss einer Randzelle, mindestens 24 gültige Punkte und 80 % Deckung. Gröbere oder unsichere Höhen über 0,5 m erhalten keine Meter- und Neigungswertung. Unsichtbare Bilder mit gültiger Referenz bleiben über das alte Dach im Nenner. Die Feldmatrix zählt Referenz → gelieferte Form.

1.000 gepaarte Ziehungen von 200-m-Blöcken je Stadt, danach gleiches Gewicht je Stadt. Konservativ müssen alle sieben Attribute bestehen, einschließlich positiver unterer Intervallgrenze, 100 Referenzen und 30 Wertungen je Merkmal pro Feld, mindestens halber Abdeckung und höchstens drei Prozentpunkten Verlust je Pflichtgruppe. Teilwerte dienen der Diagnose. Keine isolierte Geometrieänderung. Zum späteren Anwenden `python paare.py neu/manifest.json neu42 --lesen` mit split lesen ohne Höhenfelder und danach `python lesen.py neu42 dach42.pt ausgabe.json --bericht bericht42.json`. Nur einen eigenen unveränderten Bericht verwenden. Ohne bestandenen Vergleich für genau diesen Modell- und Indexhash bleibt alt. Die Hashes sind keine Signatur.

## Nachweis und Kosten

Lokal bestanden mit `python test_dachleser.py -v` auf CPU unter Python 3.12.16. Acht Tests einschließlich fünf analytischer Formen, Mischform, Schatten, ±3 m, 90°, +2 m, Verdeckung, Masken, Ortstrennung, Mindestzahlen, Bildtafel, Zeitabbruch und Wiederaufnahme mit einer Mini-Epoche, fehlenden Vorhersagen und Rückfall. Die zufälligen Mini-Gewichte belegen keine reale Güte. Keine Echtdaten, keine externe Ausführung, kein Kaggle- oder GPU-Benchmark.

Grobe Planung für 50.000 Lernhäuser und zwölf Epochen bei angenommenen 30 bis 150 Häusern/s etwa 1,1 bis 5,6 Stunden fürs Lernen. Vorverarbeitung separat auf CPU, bei 20–100 ms je Dach rund 17–83 Minuten plus Datenträger. Erst Pilot messen. Das Lernprogramm prüft das kumulative 7,5-Stunden-Budget vor jeder Charge und während der Kalibrierung. Ein blockierter Dateizugriff oder ein harter Abbruch ist damit nicht zeitlich garantiert. 30 Minuten Reserve, Zwischenstand je 100 Chargen und Epoche mit Optimierer, Reihenfolge und Fortschritt. Bei Zeitende ohne Kalibrierung keine Übernahme. Prüfdaten und Zwischenstände lokal unverändert aufbewahren.

Verwendete direkte Bausteine ohne fremde Gewichte und ohne Netzabrufe im Programm

- [NumPy 2.6.0](https://numpy.org/doc/stable/license.html), BSD-3-Clause
- [OpenCV 5.1.0](https://opencv.org/license/), Apache-2.0, [Python-Paketierung](https://github.com/opencv/opencv-python/blob/4.x/LICENSE.txt) MIT
- [PyTorch 2.8.0](https://github.com/pytorch/pytorch/blob/v2.8.0/LICENSE), BSD-3-Clause für den Kern, lokal CPU

Die Liste gilt für verwendete Komponenten, nicht pauschal für alle mitgelieferten Bibliotheken in Binärpaketen. Vor Verteilung den konkreten Build prüfen, insbesondere OpenCV minimal ohne FFmpeg und Qt sowie die GPU-Umgebung. Kein Binärpaket und keine Gewichte liegen dieser Abgabe bei.
