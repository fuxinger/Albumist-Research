# Teil 45 · Gartenhecken aus DOM20 und DGM1

1. Januar 2027 · [Auftrag](../claude-20270101-AUFGABE-45-FUER-CHATGPT.md) · [Stand vor der Auswertung](https://github.com/fuxinger/Albumist-Research/commit/4a2017759832bcdf7436001c987e530339249840)

**Empfehlung für den Einbau:** Mit Luftbild als Vorschlagsliste erproben. Vor einer automatischen Übernahme an echten Orten insbesondere Mauern, Hauswände und verdeckte Hecken nachmessen. Keine amtliche Kachel geladen. Alle Zahlen unten betreffen erfundene Gärten.

Von 3.543,69 m bekannter Hecke wurden 2.928,01 m zugeordnet. Damit fehlen 2,37 Prozentpunkte zum Ziel von 85 %. Das Bild prüft die Farbe bereits gefundener Streifen. Bei RGB20 entfallen dadurch 360,80 m Fehlmeldungen, ohne dass Treffer verloren gehen. Verdeckte Hecken gewinnt diese Prüfung nicht zurück.

| Eingabe | Gefunden ≥ 85 % | Präzision ≥ 90 % | Breitenfehler ≤ 30 cm | Höhenfehler ≤ 30 cm | Lagefehler ≤ 40 cm |
|---|---:|---:|---:|---:|---:|
| Höhen und Häuser | **82,63 %** | **82,28 %** | 5 cm | 13 cm | 15 cm |
| zusätzlich RGB20 | **82,63 %** | 91,56 % | 5 cm | 13 cm | 15 cm |
| zusätzlich RGB40 | **82,63 %** | 91,35 % | 5 cm | 13 cm | 15 cm |

Maßfehler sind mittlere absolute Fehler der Treffer. Komplett verfehlte Abschnitte zählen bei der gefundenen Länge. Die Zentimeterwerte sind keine Genauigkeitszusage für Bayern.

## Daten und Nutzungsrechte

- Die [Bayerische Vermessungsverwaltung, Produkt DOM20](https://geodatenonline.bayern.de/opengeodata/OpenDataDetail.html?pn=dom20) führt beim Einzeldownload GeoTIFF, EPSG:25832, 1-km-Quadrate und **CC BY 4.0** auf. Der [Rundbrief 2024/7, S. 1](https://geodaten.bayern.de/odd/m/3/pdf/newsletter_archiv/2024_07.pdf) ist auf den 11.11.2024 datiert und bestätigt Format, Gitterweite und Kachelung.
- Die [Nutzungsbedingungen, Abschnitte Bedingungen und Namensnennung](https://www.geodaten.bayern.de/odd/m/3/html/nutzungsbedingungen.html) erlauben Bearbeitung und Weitergabe auch kommerziell. Für eine spätere Ableitung z. B. „Bayerische Vermessungsverwaltung – www.geodaten.bayern.de · DOM20 · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · bearbeitet, Heckenlinien abgeleitet“. Hinweise der konkreten Lieferung erhalten. Rechte an weiteren Eingaben separat prüfen.
- Laut [LDBV, Digitales Oberflächenmodell, Weitere Informationen und Technische Daten](https://www.ldbv.bayern.de/produkte/landschaftsinformationen/dom.html) stammt das Modell aus dichter Korrelation orientierter Luftbilder mit 20 cm Bodenpixeln. Das Amt nennt 0,4–0,6 m Lage- und Höhengenauigkeit. Das beschreibt weder die Breite eines Kantenübergangs noch die kleinste erkennbare Hecke. Für beides fand ich dort keine belastbare Angabe.

## Benutzung

Python 3.12.16, NumPy 2.6.0, SciPy 1.17, OpenCV 5.1, Shapely 2.2 und Rasterio 1.5.2. Im Verzeichnis dieser Datei lokal ausführen.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python test_heckenleser.py -v
python messen.py
python messen.py --km
python lesen.py --dom west.tif ost.tif --dgm boden.tif --haeuser haeuser.geojson --luft farbe.tif > hecken.json
```

Ohne Bild entfällt `--luft`. Jede Rasterebene kann aus mehreren angrenzenden Dateien bestehen. Nord oben, ungedreht, gleiches projiziertes Meter-KBS, identische Außenkanten aller Ebenen, Zellmitten als Stützstellen, Höhen in Metern mit demselben vertikalen Bezug. Band 1 enthält Höhen, deklarierte NoData werden beim Mosaik berücksichtigt. RGB ist 8 Bit in den ersten drei Bändern. Die FeatureCollection enthält Polygon- oder MultiPolygon-Geometrien **bereits in Rasterkoordinaten in Metern**, kein Umprojizieren von WGS84. Bei abweichender Gitterlage, z. B. Punktgitter gegenüber Zellraster, zuvor fachgerecht ausrichten. Keine überlappenden Lieferungen verschiedener Jahre mischen.

```python
from lesen import lesen
Z = lesen(dom, dgm, haeuser, luft=None, x0=west, y1=nord)
```

Arrays mit NaN als Fehlwert in den Höhen. DOM20 hat fünfmal so viele Zeilen und Spalten wie DGM1. Optionales RGB ist H×W×3 oder bei 40 cm halb so breit und hoch. Häuser sind Shapely-Polygone oder Geometrie-Dicts. Ursprung ist die äußere Nordwestecke. Jeder Eintrag für `hecken.dazu` enthält `P` als NumPy-Array aus xy-Punkten im Abstand ≤ 2 m, `b` und `h` in Metern sowie `sicher` zwischen 0 und 1. Letzteres bewertet Schlankheit, gleichmäßige Breite und Grünanteil heuristisch. Es ist keine kalibrierte Wahrscheinlichkeit. JSON-Leser müssen `P` wieder mit `np.asarray` in ein Array umwandeln. Vor dem Zeichnen bei Bedarf in das lokale Ortskoordinatensystem verschieben.

## Verfahren und Grenzen

1. Alle Nachbarn einer Ebene zuerst mosaikieren. DGM1 bilinear auf DOM20 interpolieren und abziehen. Kleinräumig glätten, gültige Nachbarn normieren. Streifen mit 16 Pixeln Überlappung verhindern Filterränder.
2. Schwelle ab 32 cm und rund halber lokaler Spitzenhöhe, nahe Häusern 58 cm. Gebäude, hoch aufragende Flächen und deren unmittelbare Ränder ausblenden. Nur kleine Löcher füllen. Die zusammenhängenden Bereiche über die ganze Karte bestimmen.
3. Hauptachsen fitten. Zwei durch einen Steg verbundene Bänder anhand eines Quertals trennen, rechtwinklige Schenkel mit zwei senkrechten Streifen entlang der Hüllkanten suchen. Länge ab 3,60 m, hinreichend schlank und gleichmäßig. Die Breite ist der Median der Flächen je Längenabschnitt geteilt durch dessen Länge, mit 24 cm Zuschlag bei einseitig hoher Nachbarschaft. Höhe aus dem 70. Perzentil der gültigen relativen Höhen.
4. Ein Bild kann Kandidaten mit zu wenig Grün verwerfen. Drei oder mehr ähnliche parallele Zeilen gelten als Anbau. Das kann reale Gruppen von Hecken kosten. Geschwungene, verzweigte, sehr breite, kurze und stark unterbrochene Hecken sind Grenzen des Modells. Die beiden Schenkel einer Ecke sind eigene Einträge.

## Prüfanordnung

Die Ziele stammen unverändert aus dem Auftrag. Entwicklung mit Seeds 325–444, Laufzeitmuster 8100–8119. **Vor** der ersten Auswertung wurden Leser, Generator, Tests und Messregeln in Commit `4a201775` festgeschrieben. Danach blieb der Programmstand unverändert. 20 Fälle × 20 neue Seeds, jeweils 40 × 40 m, davon 160 Gärten mit Hecke und 240 ohne. Pro Fallindex i ab null in der Tabellenreihenfolge und j von 0 bis 19 gilt `45012027 + 100*i + j`. Alle drei Modi sehen dieselben 400 Gärten. RGB40 ist ein Flächenmittel von RGB20. Häufigkeiten und Farben modellieren keine bestimmte Gemeinde.

Die Annahme eines ungefähr halben Meters Kantenunschärfe sowie verstärkter Fehler im Schatten folgt dem Abschnitt „Worauf es ankommt“ des Auftrags. **Eigene Stressannahmen** in `gaerten.py` sind ein Gaußfilter mit σ 0,84–1,22 Pixel (idealisiert 10–90 % über etwa 0,43–0,63 m), bis 27 cm horizontaler Versatz je Achse, bis 10 cm Höhenoffset, Streuung 6,6 cm im Licht und 15,5 cm im Schatten, 0,5 bzw. 3,8 % Pixellöcher, sieben zusätzliche Fehlstellen sowie 4,5 cm DGM-Streuung. Hausumrisse weichen je Achse bis 22 cm ab. Diese Fehler bilden weder die amtliche Gesamtunsicherheit noch echte Stereo-Ausfälle vollständig ab. Die Wahrheit wird vor allen Messfehlern erzeugt. Unter einer Krone zählt die ganze verdeckte Strecke mit.

`messen.py` zerlegt jede Achse in Abschnitte von höchstens 10 cm. Mittelpunkte bis 60 cm Entfernung mit höchstens 25° Richtungsabweichung werden nach kleinster Entfernung einmalig gepaart. Pro Paar zählt die kürzere Abschnittslänge. Dadurch gibt es keine doppelte Gutschrift. Die Zuordnung ist lokal und kann an Enden oder Kreuzungen konservativ sein. Treffer geteilt durch wahre bzw. gemeldete Meter ergeben Fundrate bzw. Präzision. Fehler werden mit der Trefferlänge gewichtet. Lage ist der euklidische Abstand der gepaarten Mittelpunkte. Ein Strich steht für einen leeren Nenner. Die drei schlechtesten Gärten je Modus haben die größte Summe aus übersehener und fälschlich gemeldeter Länge.

## Wo die Länge verloren geht

- An Hauswänden und unter Bäumen fehlen zusammen rund 425 m. Im schlechtesten Garten `Hauswand 45012438` verbreitert ein Rand die Komponente quer zur Hauptachse. Der Leser prüft auf eine Ecke, findet im kurzen Schenkel nur 23 statt mindestens 42 Pixel und verwirft die ganze Komponente.
- Bei `Niedrig 45012635` bleibt vom 60 cm hohen Band eine geschätzte Breite von 55 cm, unter der Grenze von 64 cm. Bei `Niedrig 45012632` zerfällt es in drei Stücke. Eines ist mit 3,52 m zu kurz, die zwei anderen sind mit 57 und 58 cm zu schmal.
- Ohne Bild dominieren Mauern mit 345,80 m Fehlmeldungen. Auch Holzstapel können wie geschnittene Hecken aussehen. Im Bild färbt benachbarter Rasen schmale Objekte scheinbar grün. Das erklärt, warum die Farbauswahl bei dünnen Zäunen wenig hilft.

Für die erste Feldprobe braucht es unabhängig vermessene Achsen, Breiten und Höhen, auch von fehlenden Hecken. An Querprofilen durch sonnige und verschattete Stellen Kantenbreite, Lageversatz, Dachüberstand, Belaubung und Ausfallrate prüfen. DGM, DOM, Hausumrisse und Luftbild können aus verschiedenen Jahren stammen. Ein neues Testgebiet für spätere Änderungen zurückhalten.

## Laufzeit und Prüfergebnis

Acht lokale Tests bestanden, darunter identische Ergebnisse auf zwei GeoTIFF-Nachbarn gegenüber einer durchgehenden Datei sowie gleiche Ausgaben bei Wiederholung in allen drei Modi. Die Nahtprobe verwendet eine quer über die Grenze laufende Hecke. Einzelne, getrennt erkannte Linien nachträglich zusammenzukleben wäre ein anderes Verfahren.

Linux, ein per CPU-Affinität gebundener Kern eines AMD EPYC 9V74, OpenCV und BLAS mit einem Thread. 5.000 × 5.000 DOM-Pixel, 625 aneinandergelegte Gärten mit Häusern. Die Zeit umfasst `lesen` mit Daten im Speicher, ohne Dateizugriff und Aufbau der Testdaten. Der Spitzenverbrauch umfasst den Prozess einschließlich Testdaten.

| Modus | Zeit pro km² | Bisheriger Prozesshöchstwert |
|---|---:|---:|
| Ohne Bild | 2,241 s | 557.152 KiB |
| RGB20 | 1,875 s | 560.904 KiB |

Beide Messungen bleiben unter 120 s und 2 GB. Einzelmessungen in dieser Reihenfolge, kein Beleg für einen Geschwindigkeitsvorteil des Bildes. Mehrere gleichzeitig geladene Kacheln erhöhen den Speicherbedarf. Extrem fragmentierte reale Flächen können die Laufzeit erhöhen.

## Messwerte je Fall

### Ohne Bild

| Fall | Echt m | Gemeldet m | Treffer m | Gefunden % | Präzision % | Breite Δ m | Höhe Δ m | Lage Δ m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Hang | 416,36 | 409,17 | 397,65 | 95,51 | 97,19 | 0,04 | 0,12 | 0,16 |
| Ecke | 479,33 | 495,37 | 466,50 | 97,33 | 94,17 | 0,04 | 0,14 | 0,15 |
| Tor | 354,32 | 350,96 | 337,74 | 95,32 | 96,23 | 0,04 | 0,13 | 0,13 |
| Doppel | 761,66 | 747,99 | 731,73 | 96,07 | 97,83 | 0,04 | 0,15 | 0,13 |
| Hauswand | 390,51 | 173,31 | 167,04 | 42,77 | 96,38 | 0,09 | 0,08 | 0,21 |
| Baum | 362,11 | 165,85 | 160,29 | 44,26 | 96,64 | 0,06 | 0,12 | 0,17 |
| Niedrig | 386,26 | 296,96 | 289,26 | 74,89 | 97,41 | 0,12 | 0,04 | 0,18 |
| Hoch | 393,15 | 386,24 | 377,80 | 96,09 | 97,81 | 0,03 | 0,22 | 0,11 |
| Schatten | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Mauer | 0,00 | 345,80 | 0,00 | – | 0,00 | – | – | – |
| Zaun | 0,00 | 35,01 | 0,00 | – | 0,00 | – | – | – |
| Autos | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Gartenhaus | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Holzstapel | 0,00 | 80,94 | 0,00 | – | 0,00 | – | – | – |
| Stützmauer | 0,00 | 55,76 | 0,00 | – | 0,00 | – | – | – |
| Hausrand | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Waldrand | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Mais | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Wein | 0,00 | 15,22 | 0,00 | – | 0,00 | – | – | – |
| Busch | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| **Gesamt** | 3543,69 | 3558,58 | 2928,01 | 82,63 | 82,28 | 0,05 | 0,13 | 0,15 |

Ziele in Spaltenreihenfolge ab „Gefunden“ — nein, nein, ja, ja, ja.

- Hauswand (Seed 45012438) — 23,93 m übersehen, 0,00 m zu viel gemeldet.
- Niedrig (Seed 45012635) — 23,90 m übersehen, 0,00 m zu viel gemeldet.
- Niedrig (Seed 45012632) — 23,65 m übersehen, 0,00 m zu viel gemeldet.

### RGB20

| Fall | Echt m | Gemeldet m | Treffer m | Gefunden % | Präzision % | Breite Δ m | Höhe Δ m | Lage Δ m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Hang | 416,36 | 409,17 | 397,65 | 95,51 | 97,19 | 0,04 | 0,12 | 0,16 |
| Ecke | 479,33 | 495,37 | 466,50 | 97,33 | 94,17 | 0,04 | 0,14 | 0,15 |
| Tor | 354,32 | 350,96 | 337,74 | 95,32 | 96,23 | 0,04 | 0,13 | 0,13 |
| Doppel | 761,66 | 747,99 | 731,73 | 96,07 | 97,83 | 0,04 | 0,15 | 0,13 |
| Hauswand | 390,51 | 173,31 | 167,04 | 42,77 | 96,38 | 0,09 | 0,08 | 0,21 |
| Baum | 362,11 | 165,85 | 160,29 | 44,26 | 96,64 | 0,06 | 0,12 | 0,17 |
| Niedrig | 386,26 | 296,96 | 289,26 | 74,89 | 97,41 | 0,12 | 0,04 | 0,18 |
| Hoch | 393,15 | 386,24 | 377,80 | 96,09 | 97,81 | 0,03 | 0,22 | 0,11 |
| Schatten | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Mauer | 0,00 | 88,85 | 0,00 | – | 0,00 | – | – | – |
| Zaun | 0,00 | 35,01 | 0,00 | – | 0,00 | – | – | – |
| Autos | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Gartenhaus | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Holzstapel | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Stützmauer | 0,00 | 32,85 | 0,00 | – | 0,00 | – | – | – |
| Hausrand | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Waldrand | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Mais | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Wein | 0,00 | 15,22 | 0,00 | – | 0,00 | – | – | – |
| Busch | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| **Gesamt** | 3543,69 | 3197,78 | 2928,01 | 82,63 | 91,56 | 0,05 | 0,13 | 0,15 |

Ziele in Spaltenreihenfolge ab „Gefunden“ — nein, ja, ja, ja, ja.

- Hauswand (Seed 45012438) — 23,93 m übersehen, 0,00 m zu viel gemeldet.
- Niedrig (Seed 45012635) — 23,90 m übersehen, 0,00 m zu viel gemeldet.
- Niedrig (Seed 45012632) — 23,65 m übersehen, 0,00 m zu viel gemeldet.

### RGB40

| Fall | Echt m | Gemeldet m | Treffer m | Gefunden % | Präzision % | Breite Δ m | Höhe Δ m | Lage Δ m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Hang | 416,36 | 409,17 | 397,65 | 95,51 | 97,19 | 0,04 | 0,12 | 0,16 |
| Ecke | 479,33 | 495,37 | 466,50 | 97,33 | 94,17 | 0,04 | 0,14 | 0,15 |
| Tor | 354,32 | 350,96 | 337,74 | 95,32 | 96,23 | 0,04 | 0,13 | 0,13 |
| Doppel | 761,66 | 747,99 | 731,73 | 96,07 | 97,83 | 0,04 | 0,15 | 0,13 |
| Hauswand | 390,51 | 173,31 | 167,04 | 42,77 | 96,38 | 0,09 | 0,08 | 0,21 |
| Baum | 362,11 | 165,85 | 160,29 | 44,26 | 96,64 | 0,06 | 0,12 | 0,17 |
| Niedrig | 386,26 | 296,96 | 289,26 | 74,89 | 97,41 | 0,12 | 0,04 | 0,18 |
| Hoch | 393,15 | 386,24 | 377,80 | 96,09 | 97,81 | 0,03 | 0,22 | 0,11 |
| Schatten | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Mauer | 0,00 | 73,27 | 0,00 | – | 0,00 | – | – | – |
| Zaun | 0,00 | 35,01 | 0,00 | – | 0,00 | – | – | – |
| Autos | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Gartenhaus | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Holzstapel | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Stützmauer | 0,00 | 55,76 | 0,00 | – | 0,00 | – | – | – |
| Hausrand | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Waldrand | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Mais | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| Wein | 0,00 | 15,22 | 0,00 | – | 0,00 | – | – | – |
| Busch | 0,00 | 0,00 | 0,00 | – | – | – | – | – |
| **Gesamt** | 3543,69 | 3205,11 | 2928,01 | 82,63 | 91,35 | 0,05 | 0,13 | 0,15 |

Ziele in Spaltenreihenfolge ab „Gefunden“ — nein, ja, ja, ja, ja.

- Hauswand (Seed 45012438) — 23,93 m übersehen, 0,00 m zu viel gemeldet.
- Niedrig (Seed 45012635) — 23,90 m übersehen, 0,00 m zu viel gemeldet.
- Niedrig (Seed 45012632) — 23,65 m übersehen, 0,00 m zu viel gemeldet.
