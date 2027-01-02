# Freie Sicht im Handschnitt

**Ergebnis der Modellprüfung vom 2. Januar 2027.** In allen 7 020 Bildern bleibt der vordere Teil des Sichtfelds bis 8 % der Zieltiefe frei. Am engsten wird es beim Abflug von der Rocca, kurz vor Sekunde 68. Dort bleiben rechnerisch **16,95 m** über dem angesetzten Hindernis. Die engste Sichtlinie zu einer Spitze verläuft bei 52,58 s **12,06 m** über der Torre Rognosa zur Torre Grossa. Das sind vertikale Reserven im Modell, keine vermessenen Abstände vor Ort.

Die Häuser ohne Höhenangabe und die Sockelhöhen der Städte sind **Schätzungen**. Der Nachweis gilt für die unten benannten Daten und Strahlen. Die tatsächlichen Bildanteile von Himmel, Nahflächen und verdeckten Motiven sowie der kürzeste Abstand zum fertigen Dreiecksnetz bleiben Sache des Zeichenprogramms. Eine absichtliche Verdeckung gehört zur Inszenierung. Der Turm in Siena gibt die Mitte des Platzes erst bei **101,55 s** frei.

## Nachrechnen

Alle Aufrufe ab `handoffs/hand-schnitt/`, Python ab 3.9, nur Standardbibliothek. Ausgabe und große Quelldaten bleiben außerhalb des Repositories. Für Teile 50 und 51 gilt der [gemeinsame Ausgangsstand](https://github.com/fuxinger/Albumist-Research/tree/a76e1bf5b7426e4168b967b57a1415a3742530a6/handoffs).

```sh
D=$(mktemp -d)
python3 -m unittest -v
python3 flug.py -o "$D/flug.json"
python3 flug.py --regie -o "$D/regie.json"
python3 ../filmkamera/kamera_pruefen.py "$D/flug.json"
```

**Der letzte Befehl liefert absichtlich Status 1.** Der unveränderte [Prüfer aus Teil 50](../filmkamera/kamera_pruefen.py) meldet genau einmal `HORIZONT`, Bilder [6275, 6690) bzw. 104,583–111,500 s. Der Blick senkt sich auf den Campo und der Horizont steigt über die obere Toleranzgrenze hinaus. Einstellung 10 erhält Note 2, die übrigen zehn Note 1. Keine Meldung zu Stillstand, Tempo, Drehung, Zoom oder Ruck. Auch die Ausgabe mit Regie ergibt denselben Befund. Alle vier optionalen Messanteile sind null, weil noch kein Tiefenbild des Renderers vorliegt. Die 16 Tests verlangen genau diesen Befund und die richtigen Bildgrenzen.

Für die Höhenprobe im selben Terminal beide Kacheln wie unten beschrieben in `$D` legen. [osm.py](osm.py) lädt nur fehlende XML-Dateien. Der nächste Aufruf kann offline damit arbeiten.

```sh
python3 osm.py "$D" --laden
python3 pruefe_glo30.py "$D"
python3 sicht.py "$D"
```

[Zwei Rastertests](pruefe_glo30.py) prüfen auch den Kachelrand. [sicht.py](sicht.py) vergleicht die Prüfsummen der bereinigten OSM-Grundrisse und [glo30.py](glo30.py) die der Originalraster. OSM ändert sich. Bei einem neuen Stand erlaubt `python3 sicht.py "$D" --aktuell` eine getrennte Neuberechnung mit Ausgabe der abweichenden Prüfsummen. Alle geometrischen Grenzen bleiben dabei erhalten. Für die damaligen Vergleichswerte zählen die in den Skripten festgehaltenen Datenstände.

## Was knapp wird

[Rechnung je Bild](sicht.py) aus [245 Stützpunkten](schnitt.json). Die Spalte „Oberfläche“ nutzt nur das Höhenraster, die nächste zusätzlich die geschätzten oder bekannten Aufbauten. Je Spalte steht das Minimum über die gesamte Einstellung. Höhen in Metern, Zeitpunkt des zweiten Minimums in Sekunden.

| Einstellung | Oberfläche | Mit Aufbauten | Sekunde | Maßgebendes Hindernis |
|---|---:|---:|---:|---|
| 01 Arno | 84,26 | 44,39 | 9,467 | OSM r21744601 |
| 02 Bogen | 89,08 | 51,76 | 13,483 | w253942619 |
| 03 Rippen | 77,15 | 24,24 | 20,100 | w249686038 |
| 04 Chianti | 3 992,30 | 3 842,30 | 23,500 | Raster + 150 m |
| 05 Zwischenraum | 66,80 | 23,41 | 62,467 | w165386193 |
| 06 Schwingen | 71,12 | 16,95 | 67,983 | w182529612, Torre Grossa |
| 07 Zypressen | 3 767,10 | 3 617,10 | 68,000 | Raster + 150 m |
| 08 Wasser | 102,61 | 63,40 | 93,967 | w50083709 |
| 09 Marmor | 98,13 | 55,90 | 97,967 | w275960448 |
| 10 Muschel | 70,02 | 25,02 | 98,000 | w45665402 |
| 11 Leine | 96,68 | 64,41 | 111,517 | w952687147 |

**Nahraum.** Mit Sensorbreite B = 36 × 1 206 / 2 622 mm, Brennweite f, Neigung θ vom Lot und D = 0,08 × Entfernung reicht der vordere Bildkegel höchstens D × √(1 + ((B/2)² + 18²)/f²) vom Kameralot weg. Seine tiefste Kante liegt D × (cos θ + 18/f × sin θ) unter der Kamera. Der Suchkasten umfasst auch die Verschiebung bis zum nächsten Bild derselben Fahrt, 8 m Planungsabstand und 6 m horizontale Reserve. Ausgangshöhe ist die niedrigere der beiden Kamerahöhen. Vom Ergebnis gehen weitere 4 m Höhenreserve ab. Der Test schlägt unter 8 m vertikaler Resthöhe an.

Je Gebäude zählt die maximale Rasterhöhe im umschließenden Kasten plus die gesamte Gebäudehöhe. Das kann Dächer doppelt zählen und verschärft hier die Probe. Für die beiden Überlandflüge setze ich pauschal 150 m über dem Raster an (**Schätzung**). Auch die gesamte Mittelachse bis 80 % der Zieltiefe bleibt dort frei. Das umschließende Gelände erreicht maximal 915,34 bzw. 673,04 m. Selbst mit Aufschlag und Reserve bleiben 301,92 bzw. 453,82 m. Weiter hinten soll der Blick auf die Landschaft treffen.

**Blick aufs Motiv.** Für jede Spitze vergleiche ich getrennt das Oberflächenprofil und die tatsächlichen OSM-Außenringe. Das Profil verwendet höchstens 10 m lange Abschnitte mit 12 m Suchradius und jeweils dem tieferen Strahlende. Bei Gebäuden zählt der letzte Schnitt mit dem Grundriss, weil der Strahl fällt. Die Stadt steht dafür auf einer gemeinsamen geschätzten Ebene. Eigene Turmteile des Ziels sind vom Fremdvergleich ausgenommen. Die Angabe für die Kuppelmitte ist ein gewählter Zielpunkt innerhalb der Hülle.

| Ziel | Höhe über Sockel | Luft zum Raster nach Reserve | Luft über fremden Dächern | x im Hochformat von links |
|---|---:|---:|---:|---:|
| Florenz, Laterne | 116 m | 102,26 m | 72,85 m | 35–70 % |
| Florenz, Kuppelkörper | 74 m | 68,40 m | 36,80 m | 36–69 % |
| San Gimignano, Grossa | 54 m | 34,85 m | 12,06 m | 42–75 % |
| San Gimignano, Rognosa | 50,65 m | 33,73 m | 24,65 m | 31–48 % |
| Siena, Turmkopf | 87 m | 69,28 m | 61,00 m | 53–83 % |

- **Türme.** Aus den projizierten Außenkanten ergibt sich um 52,10 s eine horizontale Überlappung von 8,63 % der Bildbreite. Die Spitzen liegen dabei verschieden hoch. Ab 55,233 s beträgt die Lücke mindestens 3,5 %, um 59 s genau 21,2 % nach Rundung. Das ist der Abstand der modellierten Turmköpfe. Welche Farbe die Lücke bekommt, entscheidet der Hintergrund.
- **Muschel.** Der [Campo](https://www.openstreetmap.org/relation/5965021) passt mit allen Knoten seines äußeren Rings ab 106,567 s ins Bild. Bei 98 s sind vier von neun Prüfstrahlen zum Pflaster frei, ab 109 s alle neun bei jeder halben Sekunde bis 111 s. Die Platzmitte hat ab 108 s mindestens 37,64 m Reserve über den geschnittenen Dächern. Die Bodenprobe benutzt das angenommene Platzniveau und Gebäude, weil das grobe Radar benachbarte Dächer in die Platzfläche mischt. Neun freie Punkte belegen keine vollständige Flächensicht.
- **Faden.** Auf den beiden langen Flügen projiziere ich seine Spitze für jedes Bild mit der Höhe aus dem Raster. Sie bleibt zwischen 49,35 und 51,12 % der Bildhöhe und außerhalb aller Fotorechtecke. In der Stadt darf sie hinter einem Haus oder Foto verschwinden. Vor dem Export außerdem an den drei in [FILM.md](FILM.md) benannten Stellen die echten Tiefenbilder und die Lesbarkeit auf dem Telefon prüfen.

## Gebäude und Maßstab

© [OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Drei Ausschnitte der Karten-API, abgerufen am 2. Januar 2027 um 07:55–07:57 UTC, Grenzen in [osm.py](osm.py). Die 4 774 Außenringe umfassen auch Gebäudeteile und Mehrfachringe. In Florenz sind es 2 888, in San Gimignano 352, in Siena 1 534. 776 Ringe tragen Höhenangaben, weitere 806 Geschosszahlen. Höfe sind vorsichtshalber geschlossen. Die unvollständige Randrelation r19138799 in Siena fehlt. Alle städtischen Nahraumkästen liegen innerhalb der Ausschnitte.

Wo sich Quellen unterscheiden, verwende ich für Hindernisse die größere Höhe und für den sichtbaren Zielpunkt die angegebene niedrigere Marke. Fehlt beides, gilt als **Schätzung** für Türme und Masten 60 m, für Kirchen 45 m, sonst vier Meter je gemeldetem Geschoss plus sechs Meter Dach oder pauschal 26 m. Lokale Sockel und begrenzte Erfassung schmaler Bauwerke bleiben die größten Unsicherheiten.

- **Florenz.** [Brunelleschis Kuppel](https://duomo.firenze.it/it/opera-magazine/post/5017/l-avvio-dei-lavori-della-cupola) mit Laterne 116 m, im [OSM-Bauteil](https://www.openstreetmap.org/way/397848200) 114,5 m. [Giottos Campanile](https://duomo.firenze.it/it/scopri/campanile-di-giotto) 84,7 m, in OSM 85 m mit separater Spitze bis 90 m. [Torre di Arnolfo](https://ticketsmuseums.comune.fi.it/31_torre-di-arnolfo/) 95 m.
- **San Gimignano.** [Städtischer UNESCO-Plan, S. 26–27](https://municipium-images-production-autopilot.s3.eu-south-1.amazonaws.com/s3/6203/allegati/piano-di-gestione-2022/piano-di-gestione-unesco-in-italiano.pdf#page=26) mit 56,25 m für die [Grossa](https://www.openstreetmap.org/way/182529612) und 50,65 m für die [Rognosa](https://www.openstreetmap.org/way/255644374). In OSM stehen 54 und 52 m. Weitere Zuordnungen anhand des Lageplans sind in `BAUTEN` offen ausgewiesen.
- **Siena.** Die [Stadt](https://www.comune.siena.it/luogo/torre-del-mangia) nennt knapp 87 m über dem Campo und 102 m bis zum Blitzableiter. Der [Turm](https://www.openstreetmap.org/way/265416598) ist mit 88 m eingetragen. Die Hindernisprobe umfasst die vollen 102 m.

### Höhen und Lizenz

[Copernicus DEM GLO-30 Public, Ausgabe 2021](https://registry.opendata.aws/copernicus-dem/), abgerufen am 2. Januar 2027. Die [Oberflächenhöhen](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) enthalten Gebäude und Vegetation, soweit das Radar sie erfasst hat. Ein schmaler Turm kann trotzdem fehlen. Der [Höhenbezug](https://object.cloud.sdsc.edu/v1/AUTH_opentopography/www/metadata/Copernicus_metadata.pdf) ist EGM2008 in Metern. Die nominellen absoluten Fehler unter 4 m vertikal und 6 m horizontal gelten statistisch (90 %), nicht als Garantie für einen einzelnen Bildpunkt.

Die [COGs](https://copernicus-dem-30m.s3.amazonaws.com/readme.html) haben je 3 600 × 3 600 Werte mit einer Bogensekunde Abstand. Rasterpunkt (Zeile i, Spalte j) liegt bei 44° − i/3 600 und E + j/3 600, ab Index 0, E = 10° oder 11°. Die Sichtprüfung verwendet die volle Auflösung. `hoehe` nimmt den nächsten Rasterpunkt. `maximum` schließt jede angeschnittene Zelle im Kasten ein. Für Radius r in Metern betragen die halben Seiten in Grad Δφ = r/111 000 und Δλ = r/(111 300 · cos(φ + Δφ)), jeweils konservativ für 43–44° N. Falsche Prüfsummen und Fenster außerhalb der Abdeckung führen zum Abbruch.

Die [Westkachel](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N43_00_E010_00_DEM/Copernicus_DSM_COG_10_N43_00_E010_00_DEM.tif) und die [Ostkachel](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N43_00_E011_00_DEM/Copernicus_DSM_COG_10_N43_00_E011_00_DEM.tif) bleiben außerhalb des Repositories. Die SHA-256-Werte stehen in `glo30.py`. Dieser Aufruf speichert die beiden Originaldateien im oben gewählten temporären Ordner.

```sh
for e in 010 011; do
  k=Copernicus_DSM_COG_10_N43_00_E${e}_00_DEM
  curl -fLSs "https://copernicus-dem-30m.s3.amazonaws.com/$k/$k.tif" -o "$D/$k.tif"
done
```

Der einmalige Gegencheck mit GDAL 3.10.3 ergab identische Werte für alle 25 920 000 Rasterpunkte. 10 000 zufällige Punkt- und Fensterabfragen sowie 21 Fälle genau an Block- und Dateigrenzen stimmten ebenfalls überein. GDAL wird für die Sichtprüfung nicht benötigt.

[Lizenz für Copernicus WorldDEM-30, Art. 4–6](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)

Berechnet mit Copernicus WorldDEM-30

> © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

Die kraft Gesetzes oder Übertragung für das Copernicus-Programm zuständigen Organisationen haften für keinerlei Nutzung von Copernicus WorldDEM-30.

## Vorgaben für das Zeichenprogramm

1. **Nur die gemeinsame Landschaft verwenden.** Die neu geladenen Daten dienen allein der Gegenprobe. [schnitt.json](schnitt.json) ist eine Liste von elf Einstellungen. Der erste Eintrag enthält zusätzlich die einmaligen Film- und Layoutwerte. Zeiten gelten ab Filmanfang in Sekunden, Beginn einschließlich, Ende ausschließlich. Der Stützpunkt am Ende steuert noch die Kurve. Keine Doppelbilder an den zehn echten Schnitten.
2. **Kamera.** [flug.py](flug.py) liefert den unveränderten Feldsatz aus Teil 50. Natürliche kubische Splines je Einstellung, Richtung über Nord entrollt. WGS84-Kameralot, Richtung ab Nord im Uhrzeigersinn, kein Rollen. Höhe in Metern über EGM2008 = `bezug_m + entfernung_m × cos(neigung_deg)` mit Gradmaß. Feste Bezugsebenen als **Schätzung** für Florenz 50 m, San Gimignano und Siena 325 m, Land 300 m. Die Entfernung reicht bis zur Ebene. Sie wird beim Kreuzen einer Dachkante nicht nachgeführt.
3. **Regie.** Mit `--regie` kommen je Bild Zeit, Bezug, Fadenkopf, Sonnenrichtung, Foto und Schrift samt Deckkraft hinzu. Die Fadenpunkte in Reihenfolge verbinden und vor Fotos und Schrift zeichnen. Verlauf auf Gelände, Brücken und Wasser mit Tiefentest, nie auf Turmdächern. Der Weg ist eine gestaltete Verbindung der Halte ohne behauptete GPS-Spur. Bei 31/32 steht er am Motiv und führt anschließend zur Rocca. Der Aufnahmeort bestimmt unabhängig davon die Sonnenrichtung.
4. **Fotos.** EXIF-Ausrichtung zuerst. `ausschnitt_xywh` bezeichnet links, oben, Breite, Höhe als Anteile des aufrechten Originals. Danach proportional in das vorgegebene Rechteck legen. Bildschirmposition x/y ist die Mitte, Breite und Höhe beziehen sich auf die jeweilige Bildachse. Bei 31/32 sind die Steinkanten anhand der Commons-Vorschauen angenähert ausgerichtet. Sonst bleibt der volle Bildinhalt. Alle 60 Motive gesichtet, 19 über die Originaldatei mit Prüfsumme, 41 über 500 Pixel breite Commons-Vorschauen. Für die Zeichnung Originale aus [Teil 51](../reise-toskana/fotos.json) gegen die dortigen SHA-256-Werte prüfen.
5. **Sonne.** Die Fotoliste gibt Tag und Ortszeit vor. Als gemeinsame Kalenderannahme setze ich 18.–26. Juni 2026 in Europe/Rome, UTC+02:00. So hat das Turmpaar um 20:12 und 20:39 noch 6,74° und 2,43° Sonnenhöhe. Für den Blindvergleich dieselben Kalendertage für beide Fassungen verwenden. Das sind Reisedaten, keine EXIF-Daten. [NOAA/Meeus](https://gml.noaa.gov/grad/solcalc/calcdetails.html), geometrische Sonnenmitte ohne Refraktion. Azimut ab Nord über Ost. Maßgeblich ist `fotos[].sonne`, der Kopf der Einstellung nennt den Anfangsstand. Direkt aufeinanderfolgende Fotos wechseln hart. In den zwei Zeitlücken der Landflüge wird die direkte Lichtkomponente kurz diffus, damit die Schatten nicht über die Hügel rasen. `direkt_faktor` ist eine gestalterische Gewichtung, kein Wetterwert. Bei Foto 60 steht die Sonnenmitte bei −0,36°, nur Dämmerungslicht.

**Begleitnachweis für den privaten Test.** 14 ausgewählte Bilder sind CC0. Zwei weitere bleiben unbeschnitten und werden lediglich skaliert und ein- bzw. ausgeblendet. Zu jedem Export die folgenden Nachweise getrennt vom Bild mitgeben. Die [Hinweise zu Kulturgütern aus Teil 51](../reise-toskana/LIESMICH.md) bleiben offen.

- Foto 51 · [Bassin Fonte Branda.jpg](https://commons.wikimedia.org/wiki/File:Bassin_Fonte_Branda.jpg) · Ushenna Elyolah · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0)
- Foto 60 · [Hanged Out Into the Light to Dry (Siena, Italy, 2015).jpg](https://commons.wikimedia.org/wiki/File:Hanged_Out_Into_the_Light_to_Dry_(Siena,_Italy,_2015).jpg) · Simon Matzinger · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0)
