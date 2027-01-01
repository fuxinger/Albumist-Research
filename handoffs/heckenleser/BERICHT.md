# Teil 46 · Zusammenhängende Gartenhecken

1. Januar 2027 · [Auftrag](../claude-20270101-AUFGABE-46-FUER-CHATGPT.md) · [Kurzfassung](TEIL-46.md)

**Mit Farbbild sind alle sechs Formen über dem Ziel von 85 %.** Der Leser findet mit RGB20 20.087,21 von 21.187,71 m echter Hecke. Für einen automatischen Einbau bleiben die Fehlmeldungen an Zäunen und Stützmauern sowie zwölf problematische Anschlüsse zu häufig. Empfehlung für Fuchs ist eine Vorschlagsliste mit Sichtprüfung. Die Messung betrifft ausschließlich erfundene Gärten.

| Messung auf denselben 1.120 Gärten | Ohne Bild | RGB20 | RGB40 |
|---|---:|---:|---:|
| Fund 45 → 46 | 39,69 → 93,89 % | 39,69 → 94,81 % | 39,69 → 94,90 % |
| Präzision 45 → 46 | 86,08 → 88,34 % | 92,89 → 91,55 % | 92,46 → 91,26 % |
| Schwächste der sechs Formen | 95,57 % | 95,24 % | 95,57 % |
| Hauswand, Ziel 65 % | 93,95 % | 93,95 % | 93,95 % |
| Baum, Ziel 65 % | 44,46 % | 69,90 % | 71,36 % |
| Mittlerer absoluter Fehler Breite / Höhe / Lage | 7 / 10 / 16 cm | 7 / 10 / 16 cm | 7 / 10 / 16 cm |

## Verfehlte Ziele und Gegenbeispiele

**Anschlüsse.** In jedem Modus bestehen 588 von 600 Knoten die Probe. Bei neun fehlt am Prüfpunkt ein Arm innerhalb der Lagetoleranz. Das kann auch eine Verschiebung sein, etwa am T-Stoß 46014153, wo sich alle drei Linien berühren. Drei weitere Knoten haben trotz vorhandener Arme eine Lücke über 50 cm. Die Diagnose für RGB20 zeigt die Grenzen der lokalen Prüfung.

- U-Form 46014244 hat zwei getrennte große Flächen in der Maske. Zwischen den Linien bleiben 1,45 m. Der Leser verbindet keine getrennten Flächen über eine mögliche Toreinfahrt hinweg.
- Vier Gärten 46014455 verlieren kurze Verbindungsstücke von rund 1,4 m bei der Mindestlängenprüfung. Die nächste Linie bleibt 1,22 m entfernt.
- Hausring 46014631 verliert kurze Stücke und verwirft weitere Profile wegen Breite oder Höhe. Der gemeinsame Achsenschnitt liegt teils zu weit entfernt. Hier treten sowohl ein fehlender Arm am Prüfpunkt als auch eine Lücke an einem anderen Knoten auf.

**Alte Fälle.** Wo beide Prozentwerte definiert sind, bleibt der größte Rückgang unter drei Punkten, beim Fund 0,79 Punkte an der Ecke, bei der Präzision 1,95 Punkte am Tor. Das reicht als Entwarnung nicht aus. Über die 20 alten Fälle zusammen fällt die Präzision mit RGB20 von 91,87 auf 83,60 %, mit RGB40 von 91,28 auf 82,96 %. Die langen neuen Hecken gleichen das in der Gesamttabelle aus.

In Gärten ganz ohne Hecke hat die Fundrate keinen Nenner. Deshalb zusätzlich je Fall die Anzahl der Gärten mit mindestens einer Fehlmeldung unter RGB20. **Nach dem Anteil korrekt leerer Gärten wird die Drei-Punkte-Grenze mehrfach verfehlt.** Schon zwei zusätzliche Fehlalarme entsprechen fünf Punkten. Für diese Zusatzprüfung je Seed `bool(lesen(d, g, a, r, y1=40))` in beiden Fassungen zählen.

| Fall, je 40 Gärten | Fehlalarm 45 | Fehlalarm 46 |
|---|---:|---:|
| Schatten | 0 | 1 |
| Mauer | 8 | 13 |
| Zaun | 4 | 21 |
| Autos | 0 | 1 |
| Gartenhaus | 0 | 0 |
| Holzstapel | 0 | 0 |
| Stützmauer | 4 | 22 |
| Hausrand | 0 | 1 |
| Waldrand | 0 | 2 |
| Mais | 0 | 3 |
| Wein | 3 | 4 |
| Busch | 0 | 1 |
| **Gesamt von 480** | **19** | **69** |

Die lokale Suche akzeptiert auch Teilstücke längerer Störflächen. An schmalen Mauern und Zäunen mischen sich grüne Nachbarpixel in das geglättete Bild. In den beiden schlechtesten Stützmauerfällen bleiben so ein Streifen von 32,01 m bzw. zwei mit zusammen 35,89 m übrig. Bei Wein 46013842 zerfällt eine der drei Reihen in zwei kürzere Stücke. Die Regel für drei ähnlich lange parallele Bänder greift dann nicht und alle vier Stücke bleiben stehen. Ohne Farbbild entfällt die Grünprüfung insgesamt und die Präzision bleibt unter 90 %.

**Kronen.** Ohne Bild fehlen Belege für eine Fortsetzung unter dem Baum. Auch mit Bild verlängert die Heuristik 2 von 40 tatsächlich endenden Hecken bei RGB20 und 3 bei RGB40 irrtümlich. Vor dem Einbau sind vor allem echte Kronenränder, Zäune vor Rasen, der Versatz zwischen Höhen und Luftbild und die Sichtbarkeit der Lücken im gerenderten Ort zu prüfen. Die Schwellen blieben nach der Auswertung unverändert.

## Was sich am Leser ändert

Bei einer U-Form lief in Teil 45 die Prüfung des gesamten Flecks ins Leere. Jetzt bleiben einfache gerade und parallele Bänder auf dem schnellen Weg über die Hauptachsen. Wenn dieser Weg keinen Streifen liefert, dünnt der Leser die Fläche bis zur Mittellinie aus. Sehr große Verbünde gehen direkt in diese Zerlegung. An Verzweigungen und Knicken beginnen neue Abschnitte. Geschlossene Schleifen haben einen eigenen Durchlauf. Für Bögen genügt eine Folge kurzer Geraden.

Querprofile liefern pro Arm Breite, Höhe und, falls vorhanden, Farbe. So kann ein ungeeigneter Rand entfallen und der Rest bestehen bleiben. An annähernd rechtwinkligen Anschlüssen werden die Achsen bei passender Flächenstützung bis zum gemeinsamen Schnitt geführt. Das Tor im Ring bleibt im Regressionstest offen. Eine Grenze bleibt der schnelle Weg, der bei einer überzeugenden Hauptachse einen kleinen abzweigenden Arm übersehen kann.

**Unter Baumkronen** sucht der Leser entlang von neun Spuren hinter der hohen grünen Fläche nach einem erhöhten, schmalen und dunkleren grünen Rest. Ein solcher Hinweis erlaubt eine Fortsetzung mit geschätzter Breite und Höhe des sichtbaren Stücks. Sie kommt als eigener Eintrag mit `sicher = 0.30` zurück und zählt in der Messung mit. Ohne RGB gibt es keine solche Ergänzung. Für den Einbau diese Stücke separat zur Prüfung zeigen. Der sichtbare Rest beweist keinen durchgehenden Verlauf.

## Vergleich mit der unabhängigen Probe aus Teil 45

Das unveränderte `gegenprobe_verbund.py` misst die Abdeckung von bekannten Linien in 120 Gärten. Die vier Ausfälle von Teil 45 sind reproduzierbar. Diese bekannten Beispiele dienten der Entwicklung. Die strengere, einmalige Zuordnung für die Zielprüfung steht weiter unten.

| Form | Abdeckung 45 | Abdeckung 46 |
|---|---:|---:|
| Gerade | 100 % | 100 % |
| T-Stoß | 100 % | 100 % |
| U-Form | 0 % | 100 % |
| Ring mit Tor | 0 % | 100 % |
| Vier Gärten | 0 % | 99,8 % |
| Bogen | 0 % | 99,7 % |

## Messplan

[Programm und Messregeln vor dem ersten Vergleich](https://github.com/fuxinger/Albumist-Research/commit/87b9aa9ebd020c5a9ce4cd26a7a08a98abf80efb) · [Bericht und ursprüngliche 400 Gärten aus Teil 45](https://github.com/fuxinger/Albumist-Research/blob/7f9924d0443afc7a96094a7befcbf271646a7a15/handoffs/heckenleser/BERICHT.md)

Alle 28 Fälle erhalten je 40 neue Gärten von 40 × 40 m. Pro Fallindex i ab null in Tabellenfolge und j von 0 bis 39 gilt `46012027 + 100*i + j`. Die 20 alten Fälle bleiben erhalten. Dazu kommen die sechs Formen mit veränderlichen Winkeln und Maßen, ein geschlossener Ring an der Hauswand und ein Übergang in den Wald. Beide Leser sehen dieselben 1.120 Gärten pro Modus, darunter 480 ohne Hecken. RGB40 ist ein Flächenmittel von RGB20. Die alten Spalten enthalten den neu gemessenen Stand aus #284. Zum Vergleich ergaben die ursprünglichen 400 Gärten mit RGB20 in Teil 45 82,63 % Fund und 91,56 % Präzision.

Bei jeder echten Ecke oder Verzweigung prüft der Test pro Arm einen Punkt 1 m vom Knoten. Fehlt im Abstand von 60 cm eine Linie, zählt der Anschluss als unvollständig. Andernfalls müssen sich alle Arme innerhalb eines Radius von 1,80 m durch eine Kette von Linien mit jeweils höchstens 50 cm Abstand erreichen lassen. Beide Fehlerarten zählen gegen das Ziel. Das ist eine lokale Stichprobe an Knoten, keine Garantie für jede Stelle eines Bogens. Weitere 40 Kontrollgärten mit denselben Baum-Seeds lassen die Hecke am Baum enden. Sie bleiben außerhalb der Gesamtraten.

Die Annahme eines ungefähr halben Meters Kantenunschärfe sowie verstärkter Fehler im Schatten folgt dem Abschnitt „Worauf es ankommt“ des Auftrags. **Eigene Stressannahmen** in `gaerten.py` sind ein Gaußfilter mit σ 0,84–1,22 Pixel (idealisiert 10–90 % über etwa 0,43–0,63 m), bis 27 cm horizontaler Versatz je Achse, bis 10 cm Höhenoffset, Streuung 6,6 cm im Licht und 15,5 cm im Schatten, 0,5 bzw. 3,8 % Pixellöcher, sieben zusätzliche Fehlstellen sowie 4,5 cm DGM-Streuung. Hausumrisse weichen je Achse bis 22 cm ab. Diese Fehler bilden weder die amtliche Gesamtunsicherheit noch echte Stereo-Ausfälle vollständig ab. Die Wahrheit wird vor allen Messfehlern erzeugt. Unter einer Krone zählt die ganze verdeckte Strecke mit.

`messen.py` zerlegt jede Achse in Abschnitte von höchstens 10 cm. Mittelpunkte bis 60 cm Entfernung mit höchstens 25° Richtungsabweichung werden nach kleinster Entfernung einmalig gepaart. Pro Paar zählt die kürzere Abschnittslänge. Dadurch gibt es keine doppelte Gutschrift. Die Zuordnung ist lokal und kann an Enden oder Kreuzungen konservativ sein. Treffer geteilt durch wahre bzw. gemeldete Meter ergeben Fundrate bzw. Präzision. Fehler werden mit der Trefferlänge gewichtet. Lage ist der euklidische Abstand der gepaarten Mittelpunkte. Ein Strich steht für einen leeren Nenner. Die drei schlechtesten Gärten je Modus haben die größte Summe aus übersehener und fälschlich gemeldeter Länge.

## Laufzeit und Schnittstelle

- 1 km² mit 625 Gärten aus 28 wiederholten Mustern auf einem CPU-Kern unter Linux, ein Rechenthread. Ohne Bild 3,588 s für 1.088 Stücke, mit RGB20 3,519 s für 1.044 Stücke. Die höchste Prozessbelegung lag bei 553.644 KiB (rund 541 MiB). Das erfüllt 120 s und 2 GB. Gemessen wurde das Lesen aus Arrays einschließlich Hausmaskierung, ohne Datei-I/O. Große, flächig verbundene Wälder sind durch diese Kachel nur eingeschränkt abgedeckt.
- Elf lokale Tests bestanden, darunter unveränderte Eingaben, Wiederholung, Kachelnaht, Tor, Kontrollfälle für fehlende und getrennte Arme sowie Kronenrand.
- Die lokale Schnittstellenprobe mit `regeln/hecken.py` und `wurf.py` ergab für die acht neuen Testformen 30 Tabellenzeilen und 3.034 Dreiecke mit endlichen Koordinaten. Dazu liefen `hecken.dazu` mit ebenem Boden und `mitten=None` sowie ein zählender Netzempfänger. Für das in diesem Pfad ungenutzte Modul `leben` diente ein leerer Importersatz. Geprüft wurde die Übergabe, kein gerendertes Bild.

## Daten und Nutzungsrechte

- Die [Bayerische Vermessungsverwaltung, Produkt DOM20](https://geodatenonline.bayern.de/opengeodata/OpenDataDetail.html?pn=dom20) führt beim Einzeldownload GeoTIFF, EPSG:25832, 1-km-Quadrate und **CC BY 4.0** auf. Der [Rundbrief 2024/7, S. 1](https://geodaten.bayern.de/odd/m/3/pdf/newsletter_archiv/2024_07.pdf) ist auf den 11.11.2024 datiert und bestätigt Format, Gitterweite und Kachelung.
- Die [Nutzungsbedingungen, Abschnitte Bedingungen und Namensnennung](https://www.geodaten.bayern.de/odd/m/3/html/nutzungsbedingungen.html) erlauben Bearbeitung und Weitergabe auch kommerziell. Für eine spätere Ableitung z. B. „Bayerische Vermessungsverwaltung – www.geodaten.bayern.de · DOM20 · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · bearbeitet, Heckenlinien abgeleitet“. Hinweise der konkreten Lieferung erhalten. Rechte an weiteren Eingaben separat prüfen.
- Laut [LDBV, Digitales Oberflächenmodell, Weitere Informationen und Technische Daten](https://www.ldbv.bayern.de/produkte/landschaftsinformationen/dom.html) stammt das Modell aus dichter Korrelation orientierter Luftbilder mit 20 cm Bodenpixeln. Das Amt nennt 0,4–0,6 m Lage- und Höhengenauigkeit. Das beschreibt weder die Breite eines Kantenübergangs noch die kleinste erkennbare Hecke. Für beides fand ich dort keine belastbare Angabe.

## Benutzung

Python 3.12.16, NumPy 2.6.0, SciPy 1.17, OpenCV 5.1, Shapely 2.2 und Rasterio 1.5.2. Im Verzeichnis dieser Datei lokal ausführen.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python test_heckenleser.py -v
python gegenprobe_verbund.py
basis=$(mktemp -d)
git show 7f9924d0443afc7a96094a7befcbf271646a7a15:handoffs/heckenleser/lesen.py > "$basis/lesen.py"
python messen.py --vergleich "$basis/lesen.py"
python messen.py --km
python lesen.py --dom west.tif ost.tif --dgm boden.tif --haeuser haeuser.geojson --luft farbe.tif > hecken.json
```

Ohne Bild entfällt `--luft`. Jede Rasterebene kann aus mehreren angrenzenden Dateien bestehen. Nord oben, ungedreht, gleiches projiziertes Meter-KBS, identische Außenkanten aller Ebenen, Zellmitten als Stützstellen, Höhen in Metern mit demselben vertikalen Bezug. Band 1 enthält Höhen, deklarierte NoData werden beim Mosaik berücksichtigt. RGB ist 8 Bit in den ersten drei Bändern. Die FeatureCollection enthält Polygon- oder MultiPolygon-Geometrien **bereits in Rasterkoordinaten in Metern**, kein Umprojizieren von WGS84. Bei abweichender Gitterlage, z. B. Punktgitter gegenüber Zellraster, zuvor fachgerecht ausrichten. Keine überlappenden Lieferungen verschiedener Jahre mischen.

```python
from lesen import lesen
Z = lesen(dom, dgm, haeuser, luft=None, x0=west, y1=nord)
```

Arrays mit NaN als Fehlwert in den Höhen. DOM20 hat fünfmal so viele Zeilen und Spalten wie DGM1. Optionales RGB ist H×W×3 oder bei 40 cm halb so breit und hoch. Häuser sind Shapely-Polygone oder Geometrie-Dicts. Ursprung ist die äußere Nordwestecke. Jeder Eintrag für `hecken.dazu` enthält `P` als NumPy-Array aus xy-Punkten im Abstand ≤ 2 m, `b` und `h` in Metern sowie `sicher` zwischen 0 und 1. Die Bewertung hängt vom Verfahren ab und berücksichtigt unter anderem Form und Grünanteil. Es ist keine kalibrierte Wahrscheinlichkeit. JSON-Leser müssen `P` wieder mit `np.asarray` in ein Array umwandeln. Vor dem Zeichnen bei Bedarf in das lokale Ortskoordinatensystem verschieben.

## Alle Fälle

Gemeldete und zugeordnete Meter sowie die drei Fehlermaße beziehen sich auf Teil 46. Für die Vergleichsspalten ist die alte Python-Datei nötig. Ohne `--vergleich` bleiben diese Spalten leer.

### Ohne Bild

| Fall | Echt m | Gemeldet m | Treffer m | Fund 45 % | Fund 46 % | Präz. 45 % | Präz. 46 % | Δ b m | Δ h m | Δ Lage m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hang | 771,25 | 757,99 | 743,00 | 96,34 | 96,34 | 98,02 | 98,02 | 0,05 | 0,13 | 0,12 |
| Ecke | 939,67 | 934,95 | 902,88 | 96,88 | 96,09 | 93,55 | 96,57 | 0,07 | 0,09 | 0,13 |
| Tor | 728,55 | 737,26 | 699,09 | 95,96 | 95,96 | 96,77 | 94,82 | 0,04 | 0,13 | 0,15 |
| Doppel | 1513,36 | 1489,31 | 1452,85 | 96,00 | 96,00 | 97,66 | 97,55 | 0,04 | 0,11 | 0,13 |
| Hauswand | 769,60 | 742,41 | 723,02 | 49,09 | 93,95 | 97,31 | 97,39 | 0,07 | 0,14 | 0,21 |
| Baum | 788,53 | 360,89 | 350,59 | 44,46 | 44,46 | 97,14 | 97,14 | 0,06 | 0,13 | 0,13 |
| Niedrig | 800,25 | 741,39 | 727,43 | 87,84 | 90,90 | 98,15 | 98,12 | 0,13 | 0,05 | 0,16 |
| Hoch | 799,26 | 784,83 | 767,84 | 96,07 | 96,07 | 97,84 | 97,84 | 0,04 | 0,17 | 0,12 |
| Schatten | 0,00 | 7,36 | 0,00 | – | – | – | 0,00 | – | – | – |
| Mauer | 0,00 | 772,06 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Zaun | 0,00 | 367,33 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Autos | 0,00 | 14,58 | 0,00 | – | – | – | 0,00 | – | – | – |
| Gartenhaus | 0,00 | 0,00 | 0,00 | – | – | – | – | – | – | – |
| Holzstapel | 0,00 | 172,87 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Stützmauer | 0,00 | 391,43 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Hausrand | 0,00 | 21,45 | 0,00 | – | – | – | 0,00 | – | – | – |
| Waldrand | 0,00 | 5,26 | 0,00 | – | – | – | 0,00 | – | – | – |
| Mais | 0,00 | 10,85 | 0,00 | – | – | – | 0,00 | – | – | – |
| Wein | 0,00 | 106,13 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Busch | 0,00 | 7,20 | 0,00 | – | – | – | 0,00 | – | – | – |
| Gerade | 781,19 | 789,78 | 763,68 | 97,76 | 97,76 | 96,70 | 96,70 | 0,05 | 0,10 | 0,12 |
| T-Stoß | 1098,01 | 1103,12 | 1054,10 | 97,80 | 96,00 | 94,21 | 95,56 | 0,07 | 0,10 | 0,18 |
| U-Form | 2149,96 | 2154,86 | 2078,94 | 2,66 | 96,70 | 95,18 | 96,48 | 0,06 | 0,07 | 0,16 |
| Ring mit Tor | 2851,47 | 2864,59 | 2754,09 | 0,00 | 96,58 | – | 96,14 | 0,07 | 0,08 | 0,15 |
| Vier Gärten | 2713,87 | 2730,50 | 2593,68 | 0,00 | 95,57 | – | 94,99 | 0,10 | 0,09 | 0,18 |
| Bogen | 1024,16 | 1030,87 | 982,39 | 0,00 | 95,92 | – | 95,30 | 0,10 | 0,06 | 0,22 |
| Hausring | 2905,64 | 2892,45 | 2789,44 | 0,00 | 96,00 | – | 96,44 | 0,08 | 0,09 | 0,16 |
| Waldanschluss | 552,93 | 527,71 | 510,53 | 92,33 | 92,33 | 96,74 | 96,74 | 0,05 | 0,13 | 0,14 |
| Alte Fälle | 7110,47 | 8425,55 | 6366,71 | 84,44 | 89,54 | 82,80 | 75,56 | 0,06 | 0,12 | 0,14 |
| **Gesamt** | 21187,71 | 22519,42 | 19893,57 | 39,69 | 93,89 | 86,08 | 88,34 | 0,07 | 0,10 | 0,16 |

Gesamtziele für Fund, Präzision, Breite, Höhe und Lage — ja, nein, ja, ja, ja.

| Anschluss | Anzahl | Arm fehlt | Lücke > 50 cm bei vorhandenen Armen |
|---|---:|---:|---:|
| Ecke | 40 | 0 | 0 |
| T-Stoß | 40 | 1 | 0 |
| U-Form | 80 | 1 | 1 |
| Ring mit Tor | 160 | 0 | 0 |
| Vier Gärten | 120 | 6 | 1 |
| Hausring | 160 | 1 | 1 |

Paarprobe mit Ende am Baum — 0 von 40 Gärten fälschlich verlängert.

- Wein (Seed 46013842) — 0,00 m übersehen, 67,06 m zu viel gemeldet.
- Stützmauer (Seed 46013463) — 0,00 m übersehen, 35,89 m zu viel gemeldet.
- Stützmauer (Seed 46013439) — 0,00 m übersehen, 32,01 m zu viel gemeldet.

### RGB20

| Fall | Echt m | Gemeldet m | Treffer m | Fund 45 % | Fund 46 % | Präz. 45 % | Präz. 46 % | Δ b m | Δ h m | Δ Lage m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hang | 771,25 | 757,99 | 743,00 | 96,34 | 96,34 | 98,02 | 98,02 | 0,05 | 0,13 | 0,12 |
| Ecke | 939,67 | 934,95 | 902,88 | 96,88 | 96,09 | 93,55 | 96,57 | 0,07 | 0,09 | 0,13 |
| Tor | 728,55 | 737,26 | 699,09 | 95,96 | 95,96 | 96,77 | 94,82 | 0,04 | 0,13 | 0,15 |
| Doppel | 1513,36 | 1489,31 | 1452,85 | 96,00 | 96,00 | 97,66 | 97,55 | 0,04 | 0,11 | 0,13 |
| Hauswand | 769,60 | 742,41 | 723,02 | 49,09 | 93,95 | 97,31 | 97,39 | 0,07 | 0,14 | 0,21 |
| Baum | 788,53 | 565,89 | 551,16 | 44,46 | 69,90 | 97,14 | 97,40 | 0,06 | 0,12 | 0,13 |
| Niedrig | 800,25 | 741,39 | 727,43 | 87,84 | 90,90 | 98,15 | 98,12 | 0,13 | 0,05 | 0,16 |
| Hoch | 799,26 | 784,83 | 767,84 | 96,07 | 96,07 | 97,84 | 97,84 | 0,04 | 0,17 | 0,12 |
| Schatten | 0,00 | 7,36 | 0,00 | – | – | – | 0,00 | – | – | – |
| Mauer | 0,00 | 241,55 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Zaun | 0,00 | 367,33 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Autos | 0,00 | 7,40 | 0,00 | – | – | – | 0,00 | – | – | – |
| Gartenhaus | 0,00 | 0,00 | 0,00 | – | – | – | – | – | – | – |
| Holzstapel | 0,00 | 0,00 | 0,00 | – | – | – | – | – | – | – |
| Stützmauer | 0,00 | 326,83 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Hausrand | 0,00 | 21,45 | 0,00 | – | – | – | 0,00 | – | – | – |
| Waldrand | 0,00 | 5,26 | 0,00 | – | – | – | 0,00 | – | – | – |
| Mais | 0,00 | 10,85 | 0,00 | – | – | – | 0,00 | – | – | – |
| Wein | 0,00 | 106,13 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Busch | 0,00 | 7,20 | 0,00 | – | – | – | 0,00 | – | – | – |
| Gerade | 781,19 | 789,78 | 763,68 | 97,76 | 97,76 | 96,70 | 96,70 | 0,05 | 0,10 | 0,12 |
| T-Stoß | 1098,01 | 1103,12 | 1054,10 | 97,80 | 96,00 | 94,21 | 95,56 | 0,07 | 0,10 | 0,18 |
| U-Form | 2149,96 | 2154,86 | 2078,94 | 2,66 | 96,70 | 95,18 | 96,48 | 0,06 | 0,07 | 0,16 |
| Ring mit Tor | 2851,47 | 2864,59 | 2754,09 | 0,00 | 96,58 | – | 96,14 | 0,07 | 0,08 | 0,15 |
| Vier Gärten | 2713,87 | 2730,50 | 2593,68 | 0,00 | 95,57 | – | 94,99 | 0,10 | 0,09 | 0,18 |
| Bogen | 1024,16 | 1023,94 | 975,46 | 0,00 | 95,24 | – | 95,27 | 0,10 | 0,06 | 0,22 |
| Hausring | 2905,64 | 2892,45 | 2789,44 | 0,00 | 96,00 | – | 96,44 | 0,08 | 0,09 | 0,16 |
| Waldanschluss | 552,93 | 527,71 | 510,53 | 92,33 | 92,33 | 96,74 | 96,74 | 0,05 | 0,13 | 0,14 |
| Alte Fälle | 7110,47 | 7855,38 | 6567,28 | 84,44 | 92,36 | 91,87 | 83,60 | 0,06 | 0,12 | 0,14 |
| **Gesamt** | 21187,71 | 21942,33 | 20087,21 | 39,69 | 94,81 | 92,89 | 91,55 | 0,07 | 0,10 | 0,16 |

Gesamtziele für Fund, Präzision, Breite, Höhe und Lage — ja, ja, ja, ja, ja.

| Anschluss | Anzahl | Arm fehlt | Lücke > 50 cm bei vorhandenen Armen |
|---|---:|---:|---:|
| Ecke | 40 | 0 | 0 |
| T-Stoß | 40 | 1 | 0 |
| U-Form | 80 | 1 | 1 |
| Ring mit Tor | 160 | 0 | 0 |
| Vier Gärten | 120 | 6 | 1 |
| Hausring | 160 | 1 | 1 |

Paarprobe mit Ende am Baum — 2 von 40 Gärten fälschlich verlängert.

- Wein (Seed 46013842) — 0,00 m übersehen, 67,06 m zu viel gemeldet.
- Stützmauer (Seed 46013463) — 0,00 m übersehen, 35,89 m zu viel gemeldet.
- Stützmauer (Seed 46013439) — 0,00 m übersehen, 32,01 m zu viel gemeldet.

### RGB40

| Fall | Echt m | Gemeldet m | Treffer m | Fund 45 % | Fund 46 % | Präz. 45 % | Präz. 46 % | Δ b m | Δ h m | Δ Lage m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hang | 771,25 | 757,99 | 743,00 | 96,34 | 96,34 | 98,02 | 98,02 | 0,05 | 0,13 | 0,12 |
| Ecke | 939,67 | 934,95 | 902,88 | 96,88 | 96,09 | 93,55 | 96,57 | 0,07 | 0,09 | 0,13 |
| Tor | 728,55 | 737,26 | 699,09 | 95,96 | 95,96 | 96,77 | 94,82 | 0,04 | 0,13 | 0,15 |
| Doppel | 1513,36 | 1489,31 | 1452,85 | 96,00 | 96,00 | 97,66 | 97,55 | 0,04 | 0,11 | 0,13 |
| Hauswand | 769,60 | 742,41 | 723,02 | 49,09 | 93,95 | 97,31 | 97,39 | 0,07 | 0,14 | 0,21 |
| Baum | 788,53 | 577,69 | 562,67 | 44,46 | 71,36 | 97,14 | 97,40 | 0,06 | 0,12 | 0,13 |
| Niedrig | 800,25 | 741,39 | 727,43 | 87,84 | 90,90 | 98,15 | 98,12 | 0,13 | 0,05 | 0,16 |
| Hoch | 799,26 | 784,83 | 767,84 | 96,07 | 96,07 | 97,84 | 97,84 | 0,04 | 0,17 | 0,12 |
| Schatten | 0,00 | 7,36 | 0,00 | – | – | – | 0,00 | – | – | – |
| Mauer | 0,00 | 261,71 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Zaun | 0,00 | 367,33 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Autos | 0,00 | 7,40 | 0,00 | – | – | – | 0,00 | – | – | – |
| Gartenhaus | 0,00 | 0,00 | 0,00 | – | – | – | – | – | – | – |
| Holzstapel | 0,00 | 7,46 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Stützmauer | 0,00 | 362,39 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Hausrand | 0,00 | 21,45 | 0,00 | – | – | – | 0,00 | – | – | – |
| Waldrand | 0,00 | 5,26 | 0,00 | – | – | – | 0,00 | – | – | – |
| Mais | 0,00 | 10,85 | 0,00 | – | – | – | 0,00 | – | – | – |
| Wein | 0,00 | 106,13 | 0,00 | – | – | 0,00 | 0,00 | – | – | – |
| Busch | 0,00 | 7,20 | 0,00 | – | – | – | 0,00 | – | – | – |
| Gerade | 781,19 | 789,78 | 763,68 | 97,76 | 97,76 | 96,70 | 96,70 | 0,05 | 0,10 | 0,12 |
| T-Stoß | 1098,01 | 1103,12 | 1054,10 | 97,80 | 96,00 | 94,21 | 95,56 | 0,07 | 0,10 | 0,18 |
| U-Form | 2149,96 | 2154,86 | 2078,94 | 2,66 | 96,70 | 95,18 | 96,48 | 0,06 | 0,07 | 0,16 |
| Ring mit Tor | 2851,47 | 2864,59 | 2754,09 | 0,00 | 96,58 | – | 96,14 | 0,07 | 0,08 | 0,15 |
| Vier Gärten | 2713,87 | 2730,50 | 2593,68 | 0,00 | 95,57 | – | 94,99 | 0,10 | 0,09 | 0,18 |
| Bogen | 1024,16 | 1030,87 | 982,39 | 0,00 | 95,92 | – | 95,30 | 0,10 | 0,06 | 0,22 |
| Hausring | 2905,64 | 2892,45 | 2789,44 | 0,00 | 96,00 | – | 96,44 | 0,08 | 0,09 | 0,16 |
| Waldanschluss | 552,93 | 536,11 | 511,32 | 92,33 | 92,47 | 96,74 | 95,38 | 0,05 | 0,13 | 0,14 |
| Alte Fälle | 7110,47 | 7930,37 | 6578,79 | 84,44 | 92,52 | 91,28 | 82,96 | 0,06 | 0,12 | 0,14 |
| **Gesamt** | 21187,71 | 22032,65 | 20106,44 | 39,69 | 94,90 | 92,46 | 91,26 | 0,07 | 0,10 | 0,16 |

Gesamtziele für Fund, Präzision, Breite, Höhe und Lage — ja, ja, ja, ja, ja.

| Anschluss | Anzahl | Arm fehlt | Lücke > 50 cm bei vorhandenen Armen |
|---|---:|---:|---:|
| Ecke | 40 | 0 | 0 |
| T-Stoß | 40 | 1 | 0 |
| U-Form | 80 | 1 | 1 |
| Ring mit Tor | 160 | 0 | 0 |
| Vier Gärten | 120 | 6 | 1 |
| Hausring | 160 | 1 | 1 |

Paarprobe mit Ende am Baum — 3 von 40 Gärten fälschlich verlängert.

- Wein (Seed 46013842) — 0,00 m übersehen, 67,06 m zu viel gemeldet.
- Stützmauer (Seed 46013463) — 0,00 m übersehen, 35,89 m zu viel gemeldet.
- Stützmauer (Seed 46013439) — 0,00 m übersehen, 32,01 m zu viel gemeldet.
