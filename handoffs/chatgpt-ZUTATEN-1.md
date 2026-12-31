# Teil 31 · Was den Ort im Flug erkennbar macht

1. **Huayna Picchu zuerst.** Die vorhandene Gipfelkorrektur am tatsächlichen Hangfuß begrenzen. Auch ohne gezeichnete Klippe lässt sich eine zu breite Schulter erkennen. Den grünen Hang dabei grün lassen.
2. **Den hellen Ring am Meer unterbrechen.** Palau mit einer Tiefenkachel prüfen. Schon bei 2,5 m Uferabstand macht die bisherige Rampe aus 20 m Tiefe rechnerisch 6,40 m. Schaum und Sand getrennt behandeln.
3. **Die Terrassen im Atlas sichtbar machen.** Den gemessenen Höhenunterschied über die gezeichneten Mauern verteilen. Bei fünf Stufen über 7,50 m Fall müssen nach der Änderung oben und unten dieselben Höhen herauskommen.

**17 neue Dateifunde** stehen in der [maschinenlesbaren Liste](../kampagnen/welt/zutaten/chatgpt-zutaten.json). Zwei liefern Tiefen, einer vermessene Trockenmauern, 14 sind Modelle. Alle Rechenregeln, Ortsbeispiele und verworfenen Kandidaten bleiben außerhalb der Zählung.

Grundlage sind [der Vergleich mit 14 Bildern](chatgpt-LUECKEN-1.md), [der aktuelle Auftrag](claude-20261231-AUFGABEN-31-FUER-CHATGPT.md) und die Rechenwege der bereitgestellten ZIP unter `a231r/programm/`. Die neueren Wände in Railay sind laut Nachtrag vorhanden. Die ZIP belegt den damaligen Stand. Alle Rechnungen hier sind prüfbare Beispiele. Es wurde kein neuer Film gezeichnet. Stand 31.12.2026.

## 1 · Steile Flanken ohne kartierte Klippe

### Was sich sofort prüfen lässt

In `regeln/gipfel.py:31–76` gibt es schon einen Gipfelvergleich. Er läuft ab 20 m Rasterweite, sucht das Maximum in 13 × 13 Zellen des 10-m-Feldes, prüft Höhe und Relief und setzt die Fußweite mindestens auf 0,55 × fehlende Höhe. Die Form wächst danach je Richtung unterschiedlich. Bei Huayna Picchu stehen **215 m fehlende Höhe** im Kommentar zu Zeile 107. Das ergäbe schon vor der Richtungsänderung mindestens **118,25 m** Fußweite. Diese Zahl ist eine Eigenschaft des Codes. Sie ist keine gemessene Wandbreite. Ein weiterer pauschaler Höhenaufschlag kann den Grat breiter machen.

**Wichtigste Gegenprobe.** Beim nächsten Zeichnen prüfen, ob der Gipfel überhaupt bearbeitet wird. Rasterweite, bereits vorhandene `gipfel.json`, Originalmaximum, akzeptierte Höhe, Kammrichtung und Fußpunkte je Blickrichtung protokollieren. Bei 15 m wird dieser Weg ausgelassen. Bei 30 m kann ein einziger hoher Nachbar bis 60 m seitlich im Prüffenster einen fehlenden schmalen Gipfel verdecken. Eine neue Regel zuerst auf dem Originalfeld anwenden und für alle Bildabstände denselben Grat verwenden.

### Was in der Karte belegt ist

Kartennachweise über die jeweils verlinkte Anzeige von OpenStreetMap. Objektkennungen dienen der Gegenprüfung im vorhandenen Kartenausschnitt. © OpenStreetMap-Mitwirkende, [ODbL](https://www.openstreetmap.org/copyright). Die dort angezeigte Höhe kann aus einer weiteren Quelle stammen. Nur einen im Import tatsächlich vorhandenen und geprüften Wert aus [ele](https://wiki.openstreetmap.org/wiki/Key:ele) als Höhe in Metern über dem Meer verwenden.

| Gegend | Abgelesene Objekte | Konsequenz |
|---|---|---|
| Machu Picchu | [Huayna Picchu, Knoten 1696000048](https://mapcarta.com/35738186), `natural=peak`, Anzeige 2.693 m. [Montaña Machupicchu, 1337820969](https://mapcarta.com/35738180), ebenfalls Gipfel, 3.061 m. [ENEA, Abb. 1](https://www.eai.enea.it/archivio/knowledge-diagnostics-and-preservation-of-cultural-heritage/the-geomorphological-hazard-of-machu-picchu-citadel-and-aguas-calientes-village.html) zeigt den Grat. | Höhen der beiden Berge nie vertauschen. 368 m Differenz. Der zweite Berg liegt auf der anderen Seite der Anlage. Keine Aussage über das Fehlen einzelner Klippen im aktuellen Datenbestand. |
| Meteora | [Aya, Weg 629598659](https://mapcarta.com/W629598659) hat `natural=bare_rock`. [Grail, 1337233350](https://mapcarta.com/W1337233350) und [Dupiani, 118610627](https://mapcarta.com/W118610627) haben `natural=cliff` und `sport=climbing`. | Erstes Objekt liefert die Felsfläche, die beiden anderen liefern eigene Kanten. Keine zweite Wand auf dieselbe Linie setzen. |
| Krabi | [The North Wall, Knoten 13408106567](https://mapcarta.com/N13408106567) ist ein Kletterpunkt. [Khao Ao Nam Mao, 6175179846](https://mapcarta.com/28889714) ist ein Gipfel. | Räumlich verschiedene Objekte. Ein Kletterpunkt hat weder Richtung noch Wandhöhe. Auch [climbing=crag](https://wiki.openstreetmap.org/wiki/Tag:climbing=crag) kann mehrere Routen gruppieren. |
| Kleine Inseln | [Totem Pole, Weg 1220665871](https://mapcarta.com/W1220665871) und [Rockall, 1339962684](https://mapcarta.com/17624198) zeigen `natural=coastline` und `place=islet`. | Den Umriss in Originalkoordinaten behalten. Eine Rasterzelle kann den ganzen Pfeiler verschlucken. |

Für die weiteren Orte der Suchliste liegt keine vollständige Einzelprüfung aller Kartenobjekte vor. Die direkte OSM-Abfrage der beiden peruanischen Knoten war hier gesperrt. Weder ein nackter Gipfelpunkt noch eine Ortsnamensuche beweist eine nackte Wand.

### Eine Regel für den Querschnitt

1. **Nur belastbare Enden verbinden.** Originalhöhe ohne bisherige Erhöhung sichern. Bestehende Plausibilitätsprüfung für Gipfel, Einheit und zweite Quelle beibehalten. Von der bestätigten Gratlinie quer zum Hang bis zum ersten bestätigten Fuß gehen. An Land ist das der Knick zwischen Steilhang und Auslauf, abgesichert durch die Grenze einer [Felsfläche](https://wiki.openstreetmap.org/wiki/Tag:natural=bare_rock) oder eine zweite unabhängige Geländeansicht. Auf kleinen Felsinseln gilt stattdessen der erste Schnitt mit der geschlossenen Küste und dem lokalen Wasserspiegel. Keine konkave Bucht überbrücken.
2. **Richtung prüfen.** Bei [natural=cliff](https://wiki.openstreetmap.org/wiki/Tag:natural=cliff) liegt links die hohe Seite. Ist die Linie umgekehrt zum gemessenen Gefälle, aussetzen. Die bereits bearbeitete Kante ist gesperrt. Ohne Linie die Richtung aus den Höhen beiderseits des Kamms ableiten. Kein Eingriff bei wechselnder Fallrichtung, fehlendem Fuß, unsicherer Höhe, Gebäude oder künstlicher Böschung.
3. **Steilheit aus der Geometrie.** Höhe über dem Fuß `H = Gipfel − Fuß`, horizontaler Abstand `R`. Nur bei `H > R` und einer nachgewiesenen Lücke im Profil eingreifen. Das entspricht mehr als 45°, also mehr Höhengewinn als Strecke. Es ist eine bewusst enge Auswahl für die Zeichnung. Dieselbe Winkelgrenze dient im mitgelieferten Papier `regeln-aus-den-zehn-orten.md`, Zeile 13, schon zur Messung an Steilhängen. Bei bekannter Messunsicherheit muss sogar die kleinste plausible Höhe größer als die größte plausible Strecke sein.
4. **Fehlenden Keil ergänzen.** Für eine geradlinig belegte Felsflanke in Entfernung `x` vom Fuß zum Grat ist der einfache Vorschlag `z = max(z_alt, z_Fuß + H × x/R)`. Nur innerhalb des gesicherten Querschnitts und höchstens bis zur Gipfelhöhe ergänzen. Bestätigte Zwischenpunkte teilen die Strecke. Eine Senke, einen zweiten Gipfel oder eine echte Hohlform aussparen. Das ersetzt in diesem Streifen den frei geschätzten Gipfelfuß. Außerhalb bleibt das Ausgangsfeld. Zusammenhängende Querschnitte mit gemeinsamen Kanten vermaschen. Ein Hang mit richtigem Gipfel, aber schon zu breit modelliertem Fuß braucht eine beidseitig gemessene neue Kontur. Mit bloßem Anheben wird er nicht schmaler.
5. **Unterhalb der Rasterweite** ein eigenes kleines Netz mit der gemessenen Wasserlinie und einem belegten oberen Umriss einsetzen. Andernfalls bleibt die Silhouette offen. Eine Rasterhöhe kann weder einen Überhang noch zwei Oberflächen an derselben Stelle beschreiben. Beim Wechsel in die Ferne dieselben Eckpunkte auf den Bildschirm projizieren. Wenn die projizierte Breite kleiner als ein Pixel ist, die Flächendeckung verwenden.

**Drei Küstenrechnungen.** Bei den isolierten Pfeilern ist die angegebene Höhe über dem Wasser zugleich die sichtbare Höhe der Felsform vom Wasser bis zur Spitze. Das ist keine vermessene Länge einer senkrechten Kletterroute. Die Winkel verwenden für die Probe einen mittigen Gipfel und die kurze Breite B, also `R = B/2`. Im Film gilt der echte Abstand je Richtung.

| Ort und Quelle | Spitze über Wasser, Breite am Wasser, sichtbarer Anstieg | Kleine Nachrechnung und Entscheidung |
|---|---|---|
| [Ko Tapu, Phang Nga, Geology Page](https://www.geologypage.com/2016/05/ko-tapu-rock-james-bond-island.html) | rund 20 m, 4 m, 20 m. Oben etwa 8 m breit. | `atan(20/2) = 84,3°`. Die Oberkante ragt je Seite etwa 2 m vor. Selbst bei 15 m Raster verschwände die Basis in 0,27 Zellen. Oberen Ring separat bilden. Die [benachbarte größere Insel](https://mapcarta.com/27903500) liefert dafür den falschen Umriss. |
| [Totem Pole, Cape Hauy, Royal Geographical Society](https://www.rgs.org/media/wj3kab3y/fantasticplaceslesson5totempolefactsheet.pdf#page=1) | 65 m, 4 m, 65 m. [ABC](https://www.abc.net.au/news/2015-01-15/climb-tasmanias-60-metre-high-four-metre-wide/6017838) nennt gerundet 60 m. | `atan(65/2) = 88,2°`. Selbst mit 60 m sind es 88,1°. Gleiche Entscheidung. Den schmalen Pfeiler von der Landzunge getrennt lassen. |
| [Rockall, Maße und Quellen](https://en.wikipedia.org/wiki/Rockall#Dimensions), [Karte](https://mapcarta.com/17624198) | 17,15 m, 25 × 31 m an der Basis, 17,15 m. Der [ältere Küstenführer § 6.2](https://www.petersoncutter.org/ftp/SailingDirections/141%20Scotland%20Pilot/Pub141bk.pdf#page=95) nennt 19 m. | `atan(17,15/12,5) = 53,9°` quer und `atan(17,15/15,5) = 47,9°` längs. Keine senkrechte Walze. Bei unsicherem Gipfelversatz die flachere Seite sperren. |

**Machu Picchu ohne Linie.** Ein Höhenverlust von 215 m reicht allein nicht für eine Wand. Selbst wenn dieser Verlust der ganzen Höhe eines fehlenden Abschnitts entspräche, kämen über 90 m etwa 67,3°, über 240 m nur 41,9° heraus. Beides sind Testbreiten. Im zweiten Fall gibt es keine Freigabe. Die Breite am Fuß und der tatsächliche Verlauf sind hier offen. Der Kartenpunkt und ein verrauschtes Schattenbild dürfen die Ruinen nicht hochziehen.

**Ausgeführte Gegenprobe mit erfundenen Höhen.** Vier Stationen zu je 30 m Abstand, von unten nach oben 0, 24, 49, 71 m, unabhängig bestätigter Grat bei 100 m. Die Rechnung liefert 0, 33,33, 66,67, 100 m. Beim zweiten Anwenden kommt exakt dieselbe Folge heraus. Dieselbe Reihe ohne Felsnachweis, ohne zweite Bestätigung und die Variante 0, 24, 20, 71 mit Senke bleiben jeweils unverändert. Drei Prüforte, an denen nichts passieren darf, sind [Silbury Hill](https://www.english-heritage.org.uk/visit/places/silbury-hill/history/description/) mit rund 30 m über etwa 80 m Halbmesser, die schon gezeichnete Klippe von Dupiani bei aktivem Klippenweg und die Terrassen der Zitadelle von Machu Picchu. Im ersten Fall ist der Hügel zu flach, im zweiten wäre die Wand doppelt, im dritten ist die Form gebaut.

### Kahle Stellen zwischen Bäumen

Steilheit bestimmt die Form. Die Oberfläche braucht einen eigenen Nachweis. Das Papier zur ZIP beobachtet am Machu Picchu noch Wald bis 68°. [NASA](https://science.nasa.gov/earth/earth-observatory/measuring-vegetation-ndvi-evi/) ordnet NDVI bis 0,1 kahlen Flächen einschließlich Sand und Schnee zu. [Copernicus, Klasse 332](https://land.copernicus.eu/content/corine-land-cover-nomenclature-guidelines/html/index-clc-332.html) setzt für blanken Fels mindestens 90 % Felsmaterial und unter 10 % Bewuchs an. Das sind Flächenanteile. Ein NDVI von 0,1 bedeutet keineswegs zehn Prozent Vegetation.

Auf einer belegten Flanke nur gültige, schnee-, wasser-, schatten- und wolkenfreie [Sentinel-2-Reflexionen](https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l2a/) gleicher Aufnahme vor der Farbkurve auswerten. Bei positivem Nenner ist `NDVI = (B08 − B04)/(B08 + B04)`. Für `NDVI ≤ 0,1` **und** unabhängigen Felsnachweis die dichten Baumkronen auf dieser Teilfläche unterdrücken. Einen im Bild sonnigen grünen Absatz bewahren. Bei Mischpixeln, Widerspruch oder fehlendem Infrarot die bestehende Grünregel belassen. Keine Rückrechnung aus dem fertigen RGB-Filmbild.

Gegenprobe bei identischer Neigung von 60° mit erfundenen Werten für Rot und Nahinfrarot. Aus 0,18 und 0,20 folgt 0,053. Dort darf die Granitfläche sichtbar werden. Aus 0,08 und 0,38 folgt 0,652. Dort bleibt der Wald. Ein schneebedeckter Hang mit dem ersten Wert bleibt durch die Maske gesperrt.

### Datensuche für die 19 Ortsgruppen

**Kein zusätzlicher, hinreichend belegter Gelände-Download für die Zählung.** Zwei Angebote sind nah dran. Die Punktwolke für Huayna Picchu ist für kommerzielle Nutzung ausgeschlossen. Das Modell von Meteora ist interessant, doch die Erlaubnis am Original ließ sich nicht belegen. „Nichts gefunden“ bezieht sich jeweils auf die Verbindung von Ort, Feinheit unter 10 m oder vermessenem 3D-Modell, Rechten und offenem Bezug. Ein Suchergebnis ohne geöffneten Eintrag steht unter „nicht geprüft“.

| Ort | Gelesener Eintrag oder geprüfter Suchweg und Ergebnis |
|---|---|
| Railay und Ko Phi Phi | Krabi, Ao Nang und Phi Phi mit LiDAR, UAV, DEM, Tsunami und Zenodo gesucht. Die [Modellstudie](https://www.researchgate.net/publication/228578457_Inundation_Modelling_of_the_December_2004_Indian_Ocean_Tsunami) ersetzt keinen offenen, fein vermessenen Felsdatensatz. Nichts gefunden. |
| Ha Long | [Open Development Mekong](https://data.vietnam.opendevelopmentmekong.net/en/dataset/digital-elevation-model-dem) nennt 30 m und CC BY-SA. Beide Bedingungen verfehlt. |
| El Nido | [LiPAD der Universität der Philippinen](https://lipad.dream.upd.edu.ph/) fordert Registrierung und Antragsformular. Der offene Sonderfall Taal liegt woanders. |
| Rock Islands, Palau | [DAI, Palau](https://www.dainst.org/en/research/projects/noslug/5851?cHash=22237be0568cf1b894a413d3bf13a81f&tx_wfdaiprojects_projects%5Bnav%5D=open&tx_wfdaiprojects_projects%5Bsection%5D=research) und Suche nach Koror, Chelbacheb und Punktwolken. Keine passende offene Höhe für die Inselwände gefunden. Die Wassertiefe in Abschnitt 2 endet an der Küste. |
| Machu Picchu | University of Arkansas, CAST, [Huayna Picchu](https://gmv.cast.uark.edu/region-data/region/peru/machu-picchu-peru-huayna-picchu-2/) und [Gesamtscan](https://gmv.cast.uark.edu/region-data/region/peru/machu-picchu-peru-entire-site-2/). Der verlinkte Lizenztext ist [BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/). Die 3–20 cm Auflösung des Gesamtscans ändern daran nichts. |
| Uluru und Kata Tjuta | [Geoscience Australia, ELVIS](https://www.ga.gov.au/scientific-topics/national-location-information/elvis-elevation-information-system) ist der Suchdienst. Ein [Uluru-Angebot](https://elev.com.au/products/uluru-25m-digital-elevation-models-g5208) nennt 25 m. Keine frei belegte feine Abdeckung beider Felsgruppen gefunden. |
| Guilin und Yangshuo | Zenodo, Suche nach Karst-LiDAR und chinesischen Punktwolken sowie [Guilin Online](https://github.com/idoknow/guilinol) geprüft. Keine freigegebene Vermessung der Türme gefunden. |
| Zhangjiajie | Unter Wulingyuan und 张家界 gesucht. [Das Rasterangebot](https://gisdata.cn/elev/hunan/zhangjiajie/) nennt 30 m. Kein dichteres, frei belegtes Raster gefunden. |
| Huangshan | Unter Huangshan, 黄山, Tiandu, UAV, DEM und LiDAR in der Datensatzsuche und bei Zenodo nichts Geeignetes gefunden. |
| Meteora | [Zenodo 10379319](https://zenodo.org/records/10379319), fogiagas, 2016, Fotogrammetrie, GLB 17,8 MB. Der Eintrag sagt „Creative Commons Attribution 4.0 International“. Als Herkunft steht Objaverse über Sketchfab. Weder ursprüngliche Aufnahmerechte noch Maßstab unabhängig belegt. Zurückgestellt. |
| Sigiriya | [Fab, 272 Aufnahmen](https://www.fab.com/listings/f367ce5d-28f5-43cf-9eef-61f022fd5786). Für das Modell keinen Beleg der verlangten Lizenz samt kontofreiem Bezug gefunden. |
| Zuckerhut und Corcovado | Das IPP-Geländemodell Rio mit 5 m ist in der vorhandenen Liste. In der Suche nach zusätzlichen SGB- und CPRM-Punktwolken für die Gipfel nichts Belegtes gefunden. |
| Tafelberg | [Western Cape, Höhenebenen](https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/Elevation/MapServer/layers) und Stadtportale. Der Höhenabstand von Konturen ist keine horizontale Auflösung. Der 2-m-Dienst steht unten. |
| Milford Sound | [OpenTopography, Southland 2020–24](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.042023.2193.3) nennt „Released under Creative Commons CC BY 4.0“. Ohne bestätigten Schnitt der Erfassung mit den Wänden am Milford Sound kein lokaler Treffer. Das schon geprüfte landesweite Oberflächenmodell entfällt. |
| Pitons, St. Lucia | [Weltbank, Karibik](https://datacatalog.worldbank.org/search/dataset/0039936/caribbean-islands-digital-elevation-model) nennt „Creative Commons Attribution 4.0“, ZIP mit GeoTIFFs 204,2 MB. Keine belegte Rasterweite unter 10 m an den Pitons. [CHARIM](https://geocris2.cdema.org/documents/lca_CHaRIM_Landslide_Susceptibility_report.pdf#page=37) behandelt auch feine optische Bilder. Deren Punktweite ist kein Beleg für die Höhen. |
| Tsingy, Madagaskar | Zenodo, Bemaraha und Drohnenhöhen. Die [Vermessung bei Toliara](https://zenodo.org/records/10079914) betrifft einen anderen Ort. Nichts Passendes gefunden. |
| Wadi Rum | [Druckmodell](https://www.embossify.com/places/wadi-rum), OpenTopography und Zenodo nach Jordanien und Drohnenaufnahmen durchsucht. Kein belegter feiner Scan zur Übernahme. |
| Petra | [Visualskies](https://visualskies.com/title-projects/end-to-end-3d-service/) beschreibt eigene Aufnahmen und Laserscans. Keine freie Auslieferung der Punktwolke belegt. |
| Kappadokien | [Yıldız Technical University, YTU-CH3D](https://zenodo.org/records/13856669), 3,9 GB, enthält die Felsenkirche St. Theodore. „Creative Commons Attribution Non Commercial 4.0 International“ schließt das Paket aus. |

**Nicht geprüft.** Kein Zugriff auf den [2-m-Kartendienst Kapstadt](https://cityimg.capetown.gov.za/erdas-iws/esri/GeoSpatial%20Datasets/rest/services/Elevation_DTM_2m/MapServer), den [zweiten Eintrag zu St. Theodore](https://zenodo.org/records/17099510), [den einzelnen Scan von Sigiriya](https://sketchfab.com/3d-models/lions-rock-sigiriya-sri-lanka-3d-scan-7fe544d327924d5f97bbdaec2416b10a) und [2cofly Palau](https://www.2cofly.com/projects/archaeological-lidar-survey-in-palau). Keine Nutzdaten geladen. Die [103 vorhandenen Einträge](../kampagnen/welt/quellen-geprueft.json), die sieben gefundenen Dateien unter [Bilder](../kampagnen/bilder/) und die Ausnahmen im Auftrag wurden für die Suche nach neuen Quellen ausgefiltert. Bereits verfügbare Karten und Satellitenbilder fließen nur als Eingaben in die Regeln ein.

## 2 · Der türkise Rand um die Inseln

**Als Erstes die künstliche Aufhellung an Steilwänden abschalten, wo ein heller Grund unbelegt ist.** Der vorhandene Satellitenton bleibt. Regionale Tiefen unter 100 m gibt es ohne Konto. Weltweit trennt kein einzelner Farbwert flaches von tiefem Wasser verlässlich.

### Wieso selbst mit einer Tiefenkarte ein heller Streifen bleibt

In der ZIP ruft `welt/bauen.py:309` die Funktion nur mit `geo`, `meersaum` und vorhandener `ufer_nah.npz` auf. Für Messwerte muss außerdem `meerestiefe` gesetzt sein. Die 20 m im Beispiel sind eine erfundene gültige Eingabe nach `meerestiefe.glaubhaft`, keine Messung aus der Palau-Kachel. Dort zwingt `meersaum` in Zeilen 646–658 auch gemessene Tiefe am Ufer gegen null. Rechenprobe mit 20 m Tiefe, 10 m Punktabstand, 2,5 m Uferabstand, ruhigem klarem Wasser, ohne Kaimauer, Zufallsfaktor 1, vollem Randgewicht und Standardgrund. Die Rechnung ergibt `z = 0,15 + 20 × 2,5 / 8 = 6,40 m`. Aus Grün 0,030 wird `0,030 + (0,118 − 0,030) × exp(−0,18 × 6,40) = 0,0578`. Ohne die Rampe ergäben 20,15 m nur 0,0323. Gegenprobe mit denselben Werten in 8 und 15 m Uferabstand. In beiden Fällen erreicht die Rampe bereits 1 und der Grünwert bleibt 0,0323. Die Abweichung sitzt hier im schmalen Uferstreifen.

**Änderung für den Film.** Die künstliche Rampe und den Zufallsfaktor bei einer belegten Wand mit tiefer Messung weglassen. Bei unsicherem Grund den Zusatz in Zeile 658 auf null setzen. Die gemessene Wasserfarbe und die Brandung bleiben getrennt. Bei sehr schmalen Inseln verhindern, dass `meerestiefe.raster` in Zeilen 68–80 eine Messung aus der Lagune über Land auf die Außenseite trägt. Die bisherige Suche nach dem nächsten Messpunkt kennt dort keine Landbarriere.

### Zwei frei zugängliche Quellen

- **Palau, 10 m.** [Pacific Community, Digital Earth Pacific](https://registry.opendata.aws/dep-satellite-derived-bathymetry/) nennt „Creative Commons Attribution 4.0 International license“ und „No AWS account required“. Aus Sentinel-2 geschätzte Tiefen bei sichtbarem Grund, laut Anbieter bis etwa 30 m. [Katalog](https://stac.digitalearthpacific.org/collections/dep_s2_sdb) und [Gebietssuche](https://stac-browser.digitalearthpacific.org/collections/dep_s2_sdb) mit 134,25–134,50° Ost und 7,05–7,40° Nord ergaben drei Kacheln. Bei [013_049](https://stac-browser.digitalearthpacific.org/collections/dep_s2_sdb/items/dep_s2_sdb_013_049_2024-07/2024-12) habe ich den Link für [depth, GeoTIFF](https://dep-public-data.s3.us-west-2.amazonaws.com/dep_s2_sdb/0-0-1/013/049/2024-07/2024-12/dep_s2_sdb_013_049_2024-07/2024-12_depth.tif) im Katalog abgelesen. EPSG:3832, 9.600 × 9.600 Punkte, Float32. Ein Band braucht roh 351,56 MiB. Dateigröße unbekannt. Für das iPhone vorab zuschneiden. **Nur 0,683 % dieser Kachel sind laut Bandstatistik gültig.** Sie führt NaN, die Sammlung −32767 als Fehlwert. Beides vor der Umrechnung ausmaskieren. Die gültigen Werte der Kachel liegen zwischen −18,845 und −0,469. Für die positive Tiefe des Zeichners das Vorzeichen umkehren. Die übrigen Felder heißen `count`, `stdev` und `mean`. Die Lücken sagen nichts über die Tiefe aus.
- **Malediven, 5 m.** [Magoodhoo und Dharanboodhoo, Universität Milano-Bicocca](https://zenodo.org/records/15113509), eigene Messung per Fächerecholot 2019, veröffentlicht 2025. „Creative Commons Attribution 4.0 International“. Der Eintrag kennzeichnet Daten und Dateien als öffentlich. [ASCII-Raster, 44,3 MB](https://zenodo.org/records/15113509/files/Magoodhoo_SeaBat_DTM_5m.asc?download=1) und [Projektion, 128 Byte](https://zenodo.org/records/15113509/files/Magoodhoo_SeaBat_DTM_5m.prj?download=1). Gute unabhängige Gegenprobe für die Farbregel innerhalb des vermessenen Lagunenteils.

Die Meterangaben in der JSON bezeichnen den Rasterabstand. Keine garantierte Genauigkeit der Tiefe. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) erlaubt kommerzielle Bearbeitung mit Quellen- und Lizenzangabe sowie Angabe der Änderungen. Nennungsvorschläge stehen in der JSON. Den tatsächlichen Abruf und die vorgenommenen Bearbeitungen erst bei der Übernahme ergänzen.

### Gegenprobe am Eingang des Zeichners

Wenn nur die gültigen Werte dieser Palau-Kachel ankommen, ist die tiefste Stelle nach dem Vorzeichenwechsel 18,845 m. In `regeln/meerestiefe.py:147–156` braucht `grund` mindestens 200 gültige Punkte mit **mehr als 30 m** Tiefe. Diese Kachel allein liefert dafür genau null. Die Funktion nimmt deshalb den Ersatz aus der Hangneigung. Auch die Auswahl über 35 m in `meer:119–126` bleibt leer. Die Kachel eignet sich als positiver Hinweis auf vorhandenes Flachwasser. Für die tiefe Referenz eine zweite, unabhängig bekannte Fläche wählen. Niemals einen Fehlwert als tiefen Ozean einsetzen.

Zweite Kontrolle der obigen Grünrechnung mit dunklem Bodenfaktor 0,25. Dann sind `0,118 × 0,25 = 0,0295` bereits kleiner als 0,030. Der in Zeile 658 auf positive Beiträge begrenzte Zusatz ist bei beiden Tiefen **null**. Daher bei einem sichtbaren Ring zuerst `grund_`, Wassertiefe und die verwendete Maske am selben Punkt ausgeben. Die Rampe ist nur dann der sichtbare Verursacher, wenn der Zusatz tatsächlich positiv ist.

### Regel für vorhandene Sentinel-2-Aufnahmen

1. Nur für klare, wolkenfreie Wasserflächen, ohne Schatten, Schaum, Boote und Landmischung. Gleiche Aufnahme und lineare Reflexionswerte der [10-m-Bänder B02, B03 und B08](https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l2a/) verwenden. In `regeln/pruefung.py`, Zeilen 165–173, gibt es bereits [NDWI](https://custom-scripts.sentinel-hub.com/custom-scripts/sentinel-2/ndwi/) aus Grün und nahem Infrarot. `(B03−B08)/(B03+B08) > 0,5` ist ein vorsichtiger Wasserhinweis. Keine Tiefenmessung.
2. [ESA Sen2Coral](https://step.esa.int/main/wp-content/help/versions/13.0.0/snap-supported-plugins/org.esa.sen2coral.sen2coral.algorithms/deglint/DeglintAlgoSpec.html) zeigt die Glanzkorrektur an einem Riff vor Palau. Auf einer gleichartigen tiefen Wasserfläche mit unterschiedlich starkem Glanz je Band i die Steigung `bᵢ = cov(Bᵢ,B08)/var(B08)` bestimmen. Für Blau und Grün `Cᵢ = Bᵢ − bᵢ × (B08 − min(B08 der Referenz))` rechnen. Bei ungeeigneter Referenz, unklarer Bandzuordnung, ungültigen Werten oder verschwindender Varianz keine Korrektur erzwingen.
3. [Lee, Traganos und Reinartz 2022, Abschnitte 2.3–2.5 und Tabelle A5](https://www.mdpi.com/2072-4292/14/3/590) prüfen unter anderem Blau/Grün und lokal gelernte Trennwerte. Für den Film schlage ich folgende Kombination vor. Je Aufnahme `q = C02/C03` bei positiven Werten berechnen. An getrennten, gleich großen Stichproben von bekannt hellem Flachwasser und tiefem Wasser alle Mittelpunkte zwischen benachbarten sortierten q-Werten sowie beide Richtungen testen. Die Grenze mit den wenigsten Fehlern wählen. Andere Uferabschnitte zur Kontrolle zurückhalten. Aufhellen nur bei passender Flachwasserklasse und Grün oberhalb der tiefen Vergleichsfläche. Für eine konservative erste Fassung deren höchsten bereinigten Grünwert verwenden. Ohne Beleg beider Klassen, bei Widerspruch oder instabiler Zuordnung keine zusätzliche Aufhellung. Maske vorab je Ort berechnen und im Film festhalten.

**Rechenprobe, frei gewählte Testwerte.** Zwei Wasserpunkte mit B08 = 0,005 haben bei Grün 0,050 und 0,020 jeweils einen positiven Wasserhinweis von 0,818 und 0,600. Bei glanzfreiem Referenzwert 0,005 und Blau 0,060 bzw. 0,040 folgt q = 1,20 bzw. 2,00. Wären das die beiden einzigen bekannten Gruppenwerte, läge die Grenze bei 1,60. Sie gilt nur für diese Probe. Für die Bahamas nennt Tabelle A5 bei B02/B03 auf L2A 84 % Gesamttreffer mit gelernter Grenze und 48 % mit automatischer Otsu-Grenze. Das sind Werte der Studie. Die kombinierte Filmregel ist ungetestet. Schwebstoffe können Helligkeit vortäuschen, Seegras kann flachen Grund verdunkeln.

| Kontrollort | Was der Film zeigen soll |
|---|---|
| [Little Bahama Bank bei Strangers Cay](https://science.nasa.gov/earth/earth-observatory/little-bahama-bank-89060/) | Helle Sandwirbel auf der Bank erhalten. Hinter der Riffkante wird es rasch tiefer. Weiße Brecher separat behandeln. |
| [Cakaulevu-Riff, Fidschi](https://science.nasa.gov/earth/earth-observatory/cakaulevu-reef-fiji-51731/) | Türkis den sichtbaren flachen Riffzügen folgen lassen. |
| [Molokini, Hawaii](https://files.hawaii.gov/dlnr/dar/mlcd_molokini.html) | Die südliche Außenwand fällt auf über 200 Fuß, also über 60,96 m. Dort keinen Sandrand erfinden. Nordwestlich liegt zugleich ein echtes flaches Riff. |
| [Roca Partida, Mexiko](https://www.padi.com/dive-site/mexico/roca-partida/) | Steilabfälle rund um den Fels. [Tauchbericht](https://nautilusliveaboards.com/2013/12/10/resting-white-tip-reef-sharks/) bis über 200 Fuß. Kein geschlossener heller Saum. |

**Nichts gefunden** mit allen vier Nachweisen für die marokkanischen Suchorte Agadir, Nador und die Straße von Gibraltar bei Zenodo, PANGAEA, Figshare und EMODnet. [GEBCO global](https://www.gebco.net/data-products/gridded-bathymetry-data) hat 15 Bogensekunden. Beim [EMODnet-Standardraster](https://emodnet.ec.europa.eu/en/emodnet-bathymetry-dtm-2024-release) sind es rund 115 m in Nord-Süd-Richtung. Die [feineren Ausschnitte](https://emodnet.ec.europa.eu/en/emodnet-technical-blog-12december-2026-emodnet-bathymetry-marine-data-seamless-digital-model) decken nur ausgewählte Gebiete ab. Keine passende marokkanische Einzelkachel belegt.

**Nicht geprüft** sind die Dateninhalte und der tatsächliche Transfer. Die Downloadziele wurden nur am jeweiligen Katalog abgelesen. Die Metadatenseite der Nachbarkachel 013_050 gab beim Direktaufruf 404 zurück. Für 012_049 wurde nur der Listeneintrag gesehen. Die vier Kontrollorte sind belegte Sollbilder, keine ausgewerteten Sentinel-Szenen. Vorhandenes Sentinel-2 und die Vergleichsbilder zählen nicht als neue Funde.

## 3 · Gleise, Zufahrten, Terrassen und kleine Dachaufbauten

**Zuerst die Stützmauern für Marokko.** Die Fassung aus der ZIP verwirft die eingelesene Höhe beim Zeichnen. Für Köln gibt es bereits Schwellen und Schienen. Dort lohnen sich vor allem getrennte Schotterstreifen und saubere Weichen. Die folgenden Proben rechnen am Programmstand der ZIP mit angegebenen Testmaßen. Ob die konkreten Kartenausschnitte alle Merkmale liefern, ist ungeprüft.

### Köln · Wo die braune Fläche bleiben kann

`regeln/dachwerk.py:1120–1124` ruft bereits `gleise.dazu` auf. `regeln/gleise.py:78–105,138–146` setzt auf dem erhöhten Deck die ganze Oberfläche auf eine Schotterfarbe. Das eigene Band von 3,80 m Breite gibt es nur am Boden. Dazu kommen quer 2,60 m lange Schwellen im Abstand 0,65 m. Dem Stand aus dem Bildvergleich würde ich deshalb zuerst ein frisches Bild gegenüberstellen.

| Was zeichnen | Regel und Beleg |
| --- | --- |
| Einzelne Achsen | [railway=rail](https://wiki.openstreetmap.org/wiki/Tag:railway=rail) je vorhandener Gleislinie. [service=yard](https://wiki.openstreetmap.org/wiki/Tag:service=yard), [siding](https://wiki.openstreetmap.org/wiki/Tag:service=siding) und [spur](https://wiki.openstreetmap.org/wiki/Tag:service=spur) behalten. Bei [tracks](https://wiki.openstreetmap.org/wiki/Key:tracks) keine Nachbargleise verdoppeln. Für Bahnhöfe nennt [EBO § 10 Abs. 3](https://www.gesetze-im-internet.de/ebo/__10.html) als Regelmaß mindestens 4,00 m zwischen Achsen, im Neubau 4,50 m, mit Ausnahmen. Damit Parallelabschnitte prüfen. Weichen, Bestandsachsen und Lücken für Bahnsteige unverändert lassen. |
| Zwei Stahlbänder | [gauge](https://wiki.openstreetmap.org/wiki/Key:gauge) in Millimetern auswerten. [EBO § 5](https://www.gesetze-im-internet.de/ebo/__5.html) misst die 1,435 m **innen**. Beispiel [60E1 mit 72 mm Kopfbreite](https://rails.arcelormittal.com/profiles/transport-rails/european-standards/rail-uic60-60e1/). Die Bandmitten liegen bei ±(1,435 + 0,072)/2 = ±0,7535 m. Heute entstehen zwischen den 12 cm breiten Bändern 1,435 − 0,12 = 1,315 m. Das sind 12 cm zu wenig. Bei unbekannter Schmalspur oder mehreren Spurweiten keine Normalspur erzwingen. |
| Bett und Schwellen | [BSI, B 70 W](https://betonschwellenindustrie.de/fileadmin/user_upload/4_informationen-downloads/BSI-Schwellenbroschuere-2025-Final-WEB.pdf#page=6) zeigt 2,60 m Länge und 0,30 m Fußbreite. [Trackopedia](https://www.trackopedia.com/lexikon/infrastruktur/oberbau/oberbauformen) nennt u. a. 0,60 und 0,65 m Abstand. 0,65 m behalten, die Teilung an Segmentgrenzen fortsetzen. [TU München, Tab. 5.2](https://mediatum.ub.tum.de/doc/1295100/1295100.pdf#page=76) nennt bis 160 km/h 0,40 m Schotter vor dem Kopf. Damit ist die obere Fläche 2,60 + 2 × 0,40 = 3,40 m breit. Bei 4,50 m Achsabstand bleiben 1,10 m zwischen den Oberflächen. Dort liegen Flanken oder Deck, keine erfundene Grünfläche. |
| Abzweig | Am gemeinsamen [railway=switch](https://wiki.openstreetmap.org/wiki/Tag:railway=switch) den geradesten Strang durchziehen. Den Abzweig tangential ansetzen. [railway:radius, railway:turnout_side und railway:switch](https://wiki.openstreetmap.org/wiki/DE:OpenRailwayMap/Tagging) haben Vorrang. Beim Beispiel EW 49-190-1:9 aus [Nottbeck, TU München, Kap. 4.4.3, Tab. 4.8](https://mediatum.ub.tum.de/doc/1295100/1295100.pdf#page=70) folgt für den vereinfachten Kreisbogen α = arctan(1/9) ≈ 6,34°. Bei 190 m Radius sind es 20,98 m vorwärts und 1,16 m seitwärts. Nur anwenden, wenn Verlauf und Typ passen. |

**Einbau.** Die Linien in `gleise.py:19,60` enthalten bisher keine genannten Spur- und Weichenfelder. Bei der Übernahme die vorhandenen OSM-Angaben samt Knotennummer und Höhenebene bewahren. Pro Ebene die Bettflächen vereinigen und am Deckrand abschneiden. Halle und Bahnsteige aussparen. Im gemeinsamen Stück einer einfachen Weiche pro Abstand eine lange Schwelle über beide Stränge legen. Am Schnittpunkt der inneren Schienen das Herzstück als kurzen Keil zeichnen. Reine Kreuzungen und unterschiedlich hohe Strecken nie verbinden. Liegen weniger als zwei Bildpunkte zwischen zwei Schwellen, das Muster in einen gemittelten Ton überblenden. So flimmert der Anflug weniger.

### Zufahrten · Die Durchfahrt im Hof offenlassen

[highway=service](https://wiki.openstreetmap.org/wiki/Tag:highway=service) mit [service=driveway](https://wiki.openstreetmap.org/wiki/Tag:service=driveway) führt zu einem Grundstück. [parking_aisle](https://wiki.openstreetmap.org/wiki/Tag:service=parking_aisle) liegt zwischen Stellplätzen. [tunnel=building_passage](https://wiki.openstreetmap.org/wiki/Tag:tunnel=building_passage) erhält die Durchfahrt unter dem Haus. Privat bedeutet keine öffentliche Durchfahrt, der Weg bleibt sichtbar.

`regeln/regeln.py:655–681` setzt für service zunächst 3,40 m und bildet bei mehreren Breiten einen gemeinsamen Median. Stattdessen an jedem Wechsel von [Breite](https://wiki.openstreetmap.org/wiki/Key:width) oder [Belag](https://wiki.openstreetmap.org/wiki/Key:surface) teilen. Beidseits die halbe lokale Breite abtragen. Danach den Weg am unveränderten Kartenziel enden lassen. Erst bei fehlendem Maß [est_width](https://wiki.openstreetmap.org/wiki/Key:est_width) verwenden. Beispiel mit 2,60 m am Tor und 4,20 m im Hof ergibt im alten Weg 3,40 m durchgehend und 40 cm zu viel je Torseite. Sand bleibt sandfarben, Pflaster behält Fugen. [NRW, § 123 Abs. 3](https://recht.nrw.de/system/files/BH/35784-22882.htm) nennt 2,75 m für Fahrbahnen vor Mittel- und Großgaragen. Das ist nur ein Vergleich für diesen Bautyp.

### Terrassen · Die Höhe gehört zwischen zwei Bodenflächen

[barrier=retaining_wall](https://wiki.openstreetmap.org/wiki/Tag:barrier=retaining_wall) trägt die Erdmasse links, die tiefere Seite liegt rechts in ursprünglicher Linienrichtung. [man_made=embankment](https://wiki.openstreetmap.org/wiki/Tag:man_made=embankment) ergibt eine Böschung. [farmland=terraced](https://wiki.openstreetmap.org/wiki/Key:terrace) ist ein seltener Hinweis ohne Einzellinien. [building=terrace](https://wiki.openstreetmap.org/wiki/Tag:building=terrace) heißt Reihenhaus.

| Gebiet | Regionaler Befund |
| --- | --- |
| Hoher Atlas, Marokko | [WOCAT, Terrasses, Abschnitt c](https://wocat.net/documents/1161/WOCAT_documentation_of_selected_SLM_practices_Module_7.pdf#page=19) beschreibt 1–2 m Höhe, 0,80 m Breite unten und 0,50 m oben. Die Zeichnung auf Seite 20 enthält auch niedrigere Mauern bis 0,50 m. |
| Machu Picchu, Pisac, Moray | [Vallejo, Abb. 12 und Text](https://www.issmge.org/uploads/publications/84/85/15-05-luis-e-vallejo.pdf#page=7) nennt 1,5–7 m für die drei Anlagen zusammen. Die Obergrenze ist kein typischer Einzelwert. |
| Manarola, Cinque Terre | [Borselli u. a., Untersuchungsfläche rund 1 ha](https://www.irpi.cnr.it/conference-files/geomorphometry-2020/15.pdf#page=1) berichten im Mittel 2 m hohe Mauern mit rund 6 m Abstand. |
| Toskana | [Water 13, 113](https://www.mdpi.com/2073-4441/13/2/113) nennt 1,43 m im Mittel, Standardabweichung 0,54 m, Spannweite 0,5–3,31 m. |

**Probe für den Atlas.** In `regeln/mauern.py:27,47,84–92` wird die Höhe gelesen und der Zuschlag zur geglätteten höheren Seite dann immer auf 0,40 m gesetzt. Auf einem quer um 25 % fallenden Hang ohne Längsneigung misst die Flanke über 0,50 m Mauerbreite nur 0,125 + 0,40 = 0,525 m über Boden. Fünf kartierte Mauern über 30 m mit 7,50 m Gesamtabfall ergeben bei waagerechten Beeten dagegen 1,50 m je Mauer. Gegenprobe mit 5 % durchgehendem Beetgefälle über 30 m. Jetzt entfallen 1,50 m auf die Beete und nur noch 6,00 / 5 = 1,20 m auf jede Mauer. Zusammen wieder 7,50 m.

**Regel.** Nur an gezeichneten, annähernd parallelen Stufen mit bestätigter Hangseite quer zum Hang rechnen. Gesamtabfall zwischen sicheren Endhöhen messen. Den Höhenverlust der Beete und bekannte Mauerhöhen abziehen, Rest nach den zugehörigen quer gemessenen Beetbreiten auf unbemaßte Stufen verteilen. Nur plausible regionale Werte übernehmen. Oben Boden und Mauerkrone verbinden, unten den Boden an den Fuß ziehen. Keine Höhe doppelt addieren. Sind Linienrichtung und Höhen widersprüchlich oder fehlen die Einzelkanten, den Hang belassen. Ein Stadtwall, ein Bahndamm oder ein Haus am Hang allein liefert keine Ackerterrasse.

**Ein neuer Dateifund für Nahbilder.** Shah Mati Ullah, Emeri Farinetti, Fernando Moreno-Navarro, Katrin Beyer und Savvas Saloustros dokumentieren [zwei Trockenmauern der Monti Lucretili, V1.1, Zenodo](https://zenodo.org/records/20394343). Der offene Eintrag nennt für [die aufbereiteten Daten](https://zenodo.org/records/20394343/files/02_Processed_data.7z?download=1) 1,2 GB, Format 7z, und „Creative Commons Attribution 4.0 International“. Die direkte Adresse und die README im Eintrag bestätigen das Archiv und die Geometrien in OBJ. Die Steinlagen und die eingepassten Einzelsteine sind separat aufgeführt. Das Archiv eignet sich als Vergleich für Steinlagen. Urheber, Quelle, [Lizenz](https://creativecommons.org/licenses/by/4.0/) und Bearbeitungen nennen. Kein Grund, das Archiv auf dem iPhone auszuliefern.

### Kleine Kuppeln, Laternen und Glockenträger

1. [Simple 3D Buildings](https://wiki.openstreetmap.org/wiki/Simple_3D_Buildings) ordnet bei `type=building` die Rollen `outline` und `part` zu. Sonst innenliegende `building:part`-Flächen prüfen. Ein eigenes [roof:shape=dome](https://wiki.openstreetmap.org/wiki/Tag:roof:shape=dome) oder [onion](https://wiki.openstreetmap.org/wiki/Tag:roof:shape=onion) des Teils hat Vorrang vor dem flachen Hauptdach. [roof:height](https://wiki.openstreetmap.org/wiki/Key:roof:height) ist in `height` enthalten. `min_height` und `height` beziehen sich auf dieselbe Bodenhöhe.
2. **Nachrechnung.** Ein 2 × 2 m großer Dachaufsatz auf 12 m mit `min_height=12`, `height=15`, `roof:height=1` hat 2 m senkrechte Wand und 1 m Haube. In `regeln/dachwerk.py:91,109–113,128–132` scheitern 4 m² schon an der Grenze von 6 m². Bei einem isolierten 3 × 3 m großen Aufbau greift die zweite Grenze, denn 15 m überschreiten 12 + 4 m nicht. Eindeutig zugeordnete, bemaßte Dachkörper über der lokalen Dachfläche vor beiden Filtern sichern. Ihre eigene Klasse erhalten. Nur die belegte Dachfläche von technischen Aufbauten freihalten.
3. **Laterne.** Einen separat kartierten oberen Körper mit eigener Standfläche und Höhen am Scheitel zeichnen. `regeln/kloster.py:147–151` ergänzt bereits eine Laterne bei bestimmten Rundkirchen. Bei vorhandenem oberen Teil diese Ergänzung auslassen. Für einen allgemein verlässlichen einzelnen Dachlaternen-Schlüssel im OSM-Wiki **nichts gefunden**. Aus einer runden Dachform allein keine Laterne ableiten.
4. **Glocken.** [building:part=bell_tower](https://wiki.openstreetmap.org/wiki/Tag:tower:type=bell_tower) bezeichnet den angebauten Turm. [bell_tower=bell_gable](https://wiki.openstreetmap.org/wiki/Key:bell_tower) ergibt eine schmale Giebelwand mit Öffnungen, `bell_tower=campanile` einen freistehenden Turm. [tower:type=minaret](https://wiki.openstreetmap.org/wiki/Tag:tower:type=minaret) unbedingt vor der Umdeutung durch `kloster.py:111–113` schützen. Aus einem Punkt ohne Grundriss ergeben sich keine belegten Wandmaße.

**Suchgrenzen.** In den Angeboten von Stadt Köln, Open.NRW und bei der Suche nach offenen DB-Gleisdaten habe ich für das Kölner Vorfeld keine zusätzliche frei belegte Datei mit Weichengeometrien gefunden. Auch für die einzelnen Stufen in Imlil ergab die Suche bei WOCAT und IRD keine verwendbare Einzelvermessung. OSM dient als vorhandener Kartenbestand. Fachtexte liefern Maße, keine übernommenen Bilder oder Zeichnungen. Nicht geprüft sind Dateiübertragung, Inhalt des 7z-Archivs, Dreieckszahl, metrische Genauigkeit und die Darstellung im neuen Film.

## 4 · Freie Modelle zum Aufstellen

**14 Modelle für 14 Formen.** Für Marokko würde ich zuerst die Dattelpalme an einer Oase in Kameranähe ausprobieren.
Die Krone hat einen anderen Umriss als die Kokospalme. Das runde Minarett unten scheidet für die Koutoubia aus.
Für Railay ist das Boot mit langer Motorwelle die deutlichste Ergänzung.

**Herkunft für jede Zeile.** Die verlinkten Einzelblätter nennen Mint als Ersteller. Mint hat die Modelle mit KI erzeugt.
Laut der jeweiligen Antwort zur kommerziellen Nutzung hat Mint selbst die Geometrie und alle drei Texturen unter
[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) gestellt.
Der gelesene Wortlaut auf jedem Blatt ist „Free under CC0 1.0“ und „no account, no attribution, commercial use allowed“.
Eine Namensnennung ist laut Anbieter freiwillig. Die Angaben betreffen das fertige Modell. Eine neue Generierung kostet Geld.
Die Ausgangsprompts und mögliche Referenzbilder veröffentlicht Mint auf diesen Blättern nicht. Die Herkunftsaussage bleibt eine Herstellerangabe.

Alle sind **statische GLB-Dateien** (binäres glTF 2.0 mit eingebetteten Texturen). Die Größen und Dreieckszahlen stammen aus den jeweiligen Dateiangaben.
Die Links „GLB“ führen zu den von Mint genannten Dateiadressen. Bei Windmühle, Leuchtturm und Kokospalme führt der Link zur GLB-Quelle aus dem veröffentlichten Einbettungscode.
Die Adresse der Gondel habe ich an der Schaltfläche abgelesen. Ich habe keinen Download ausgelöst.

| Typ | Einzelblatt von Mint | Datei | Byte | Dreiecke | Einsatz und Grenze |
|---|---|---|---:|---:|---|
| Dattelpalme | [Date Palm Tree](https://mint.gg/free-3d-models/date-palm-tree) | [GLB](https://mint.gg/free-3d-models/download/date-palm-tree.glb) | 3.662.212 | 19.602 | Gerader Stamm, bogige Wedel und Fruchtstände. Erste Wahl für einzelne nahe Oasenpalmen. |
| Minarett | [Stone Minaret Tower](https://mint.gg/free-3d-models/stone-minaret-tower) | [GLB](https://mint.gg/free-3d-models/download/stone-minaret-tower.glb) | 2.972.776 | 19.946 | Runder Turm mit Kegelhaube. Für eckige Türme wie die Koutoubia sperren. |
| Segler mit Mast | [Small Sailing Dinghy](https://mint.gg/free-3d-models/small-sailing-dinghy) | [GLB](https://mint.gg/free-3d-models/download/small-sailing-dinghy.glb) | 1.572.044 | 18.942 | Ein Mast, ein Dreieckssegel, offenes Cockpit. Schwert und Ruder beim Einsetzen ins Wasser beachten. |
| Fischerboot | [Fishing Boat](https://mint.gg/free-3d-models/small-fishing-boat) | [GLB](https://mint.gg/free-3d-models/download/small-fishing-boat.glb) | 2.975.268 | 19.878 | Netzwinde, Mast und Steuerhaus machen das Arbeitsboot auch aus der Ferne erkennbar. |
| Longtail-Boot | [Asian Longtail Boat](https://mint.gg/free-3d-models/asian-longtail-boat) | [GLB](https://mint.gg/free-3d-models/download/asian-longtail-boat.glb) | 2.998.152 | 19.418 | Geschwungener Bug, außenliegender Motor und lange Welle. Am Heck Platz bis zur Schraube lassen. |
| Ausflugsschiff auf Flüssen | [Sightseeing Tour Boat](https://mint.gg/free-3d-models/sightseeing-tour-boat) | [GLB](https://mint.gg/free-3d-models/download/sightseeing-tour-boat.glb) | 2.355.264 | 19.708 | Flacher Rumpf, Sitzreihen und Bogenverdeck passen zu einer kurzen Rundfahrt. |
| Gondel | [Venetian Gondola](https://mint.gg/free-3d-models/venetian-gondola) | [GLB](https://mint.gg/free-3d-models/download/venetian-gondola.glb) | 1.805.636 | 19.746 | Schwarzer Rumpf und metallener Bugkamm. Die seitliche Ausladung des Ruders bei der Platzierung berücksichtigen. |
| Windmühle | [Low Poly Windmill](https://mint.gg/free-3d-models/low-poly-windmill) | [GLB](https://cdn.mint.gg/owned-artifacts/5f2a6896187c3a25cc8fca52dee3f1776e60865c7a2310e7706b7e3fb3cb2b17) | 1.727.148 | 19.418 | Vier Gitterflügel am konischen Turm. Nur einsetzen, wenn ein statisches Modell genügt. |
| Leuchtturm | [Low Poly Lighthouse](https://mint.gg/free-3d-models/low-poly-lighthouse) | [GLB](https://cdn.mint.gg/owned-artifacts/352defaa89d2aff5bcdee0f7aacd93729e718f4a000576237b541c895d3cd367) | 1.418.092 | 19.104 | Rot-weißer Turm mit Galerie. Der Felsfuß gehört zum Modell und muss ins Gelände eintauchen. |
| Pagode | [Nepali Pagoda Temple](https://mint.gg/free-3d-models/nepali-pagoda-temple) | [GLB](https://mint.gg/free-3d-models/download/nepali-pagoda-temple.glb) | 3.028.512 | 18.804 | Drei gestaffelte Ziegeldächer und ein Sockel mit Treppe ergeben die charakteristische Dachlinie. |
| Stupa | [Shwedagon Pagoda](https://mint.gg/free-3d-models/shwedagon-pagoda) | [GLB](https://mint.gg/free-3d-models/download/shwedagon-pagoda.glb) | 3.514.800 | 19.140 | Goldene Glockenform mit Spitze und Kranz kleiner Pavillons. Annäherung an diese Anlage. |
| Kokospalme | [Coconut Palm Tree](https://mint.gg/free-3d-models/coconut-palm-tree) | [GLB](https://cdn.mint.gg/owned-artifacts/8e3682817ae6257ad8068014018cf68763474c16a1012e605f82f0763c232825) | 3.628.664 | 19.584 | Schlanker Stamm und herabhängende Wedel unterscheiden die Krone von der Dattelpalme. |
| Zypresse | [Italian Cypress Tree](https://mint.gg/free-3d-models/italian-cypress-tree) | [GLB](https://mint.gg/free-3d-models/download/italian-cypress-tree.glb) | 2.785.448 | 18.498 | Schmale, spitze Krone für Baumreihen und Gärten. |
| Schirmkiefer | [Italian Stone Pine Tree](https://mint.gg/free-3d-models/italian-stone-pine-tree) | [GLB](https://mint.gg/free-3d-models/download/italian-stone-pine-tree.glb) | 3.115.672 | 19.282 | Breite, abgeflachte Krone über gebogenem Stamm für die Silhouette von Pinien. |

### Was auf dem iPhone zählt

Die 14 Dateien ergeben zusammen **37.559.688 Byte** und je einmal aufgestellt **271.070 Dreiecke**.
100 Dattelpalmen in voller Auflösung ergäben allein 1.960.200 Dreiecke pro Bild vor Verdeckung.
Die Geometrie deshalb nur für die nächsten Exemplare verwenden und die vereinfachten Pflanzen in der Ferne beibehalten.
Auch „Low Poly“ im Namen ist hier keine Zusage für ein kleines Netz.

Bei den gelieferten Abmessungen zeigt Y nach oben. Die Dattelpalme ist in der Datei 1,88 m hoch, das Ausflugsschiff 1,91 m lang.
So groß ist das Modell direkt nach dem Import. Für die Szene den Maßstab aus der tatsächlichen Höhe oder Länge am Ort berechnen.
Bei einer angenommenen Zielhöhe von 10 m für eine einzelne Palme ergibt sich der Faktor 10 / 1,88 ≈ 5,32.
Es gibt keine vermessene Ortsgenauigkeit. Beim Einsetzen der Boote die Wasserlinie in der Seitenansicht kontrollieren.

### Ausgeschlossen und nicht geprüft

- **Eckiges Minarett für Marrakesch** – nichts gefunden, das die Bedingungen erfüllt. Gesucht bei Mint und per Websuche nach Koutoubia, Hassan II und „square minaret“.
  [MiniWorld3D bei Polyzon](https://polyzon.org/en/model/cults3d/c3d-koutoubia-minaret-marrakech-morocco) nennt STL, CC BY-NC-ND und „Non-commercial use only“.
- [Low Poly Sailboat](https://mint.gg/free-3d-models/low-poly-sailboat) bringt eine kreisrunde türkise Wasserplatte mit. Deshalb die Jolle mit einzelnem Mast.
  [River Cruise Ship](https://mint.gg/free-3d-models/river-cruise-ship) ist ein mehrstöckiges Kreuzfahrtschiff. Für die Tagesfahrt passt das kleinere Boot mit Sitzreihen.
- [Innerscene, Gondola](https://www.innerscene.com/tools/library/3d-parts/gondola-generic-40d4275b) ist mit 172 KB interessant.
  Die Seite nennt „Original Innerscene model, released CC0“. Die direkte Dateiadresse und Kontofreiheit blieben offen. In der Zählung fehlt sie daher.
- **Nicht geprüft** sind OpenGameArt (kein Seitenzugriff), der Eintrag bei 3DGo, die Modellübertragung einschließlich einer möglichen nachgeschalteten Abfrage,
  die tatsächlichen Meshes, die maßstäbliche Übereinstimmung mit einzelnen Bauwerken und Laufzeit oder Speicherverbrauch auf dem iPhone.
  Vor dem Einbau außerdem bei den Palmen die Lücken zwischen den Wedeln und bei der Windmühle die statische Stellung der Flügel ansehen.

## Gegenprobe vor der Übernahme

Gleicher Kamerapfad, Bildausschnitt, Sonnenstand, Zufall und Farbkurve. Pro Vergleich genau eine Regel ändern. Vor diesem Vergleich auch die am Ort bereits aktive Regel feststellen. Ein Bild der alten ZIP allein ist keine Gegenprobe für den heutigen Stand.

| Paar | Was im Bild und in den Zahlen zu prüfen ist | Wann verwerfen |
|---|---|---|
| Huayna Picchu und eine schon bearbeitete Wand von Railay | Im Seitenblick die Breite am Fuß und den höchsten Punkt an denselben Bildkoordinaten vergleichen. In der Ferne die Umrisslinie auf der Hin- und Rückfahrt prüfen. | Die Zitadelle hebt sich mit, Wald verschwindet, eine zweite Wand erscheint oder der Gipfel springt beim Abstandwechsel. |
| Palau und Molokini | Einen belegten hellen Grund, eine dunkle Wand und einen Punkt ohne Tiefenwert verfolgen. Vor und nach der Tiefenrampe dieselbe Stelle auslesen. | Ein Riff wird dunkel, die Brandung verschwindet oder eine Datenlücke erzeugt eine helle Kontur. |
| Atlas und Köln | Die Summe aller Höhenstufen gegen das Gelände halten. Die beiden inneren Schienenkanten messen. Auf der Fahrt zählen, ob sich die sichtbaren Stränge nur an den Weichen ändern. | Der Hang wächst, der untere Weg verschwindet oder eine zweite Spur entsteht ohne Kartenbeleg. |
| Nahe Dattelpalme und Boot | Einmal nah und einmal aus regulärer Filmhöhe bei identischer Kamera. Auf Maßstab, durchsichtige Krone, Wasserlinie und Schatten achten. | Der Aufwand steigt ohne erkennbaren Unterschied, der Rumpf schwebt oder eine ortsfremde Silhouette fällt auf. |

**Prüfstand.** Lokale Rechenproben und Gegenlesen der Kataloge sind abgeschlossen. Weder Modell- noch Geländedateien wurden geladen. Es gibt keine Messung des Films auf dem iPhone. Ohne echte Bildpaare bleibt die sichtbare Verbesserung eine Vorhersage.
