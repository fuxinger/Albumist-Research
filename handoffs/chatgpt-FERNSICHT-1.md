# Teil 33 · Fernsicht für den Reisefilm

Für den Schluss empfehle ich eine Welttextur aus NASA Blue Marble in 4096 × 2048 und GEBCO-Höhe in 1024 × 512. Unter 310 km kommt pro Strecke ein vorab berechnetes Fenster bis 1024 × 512 für Farbe und 256 × 128 für Höhe dazu. Welt und zwei gleichzeitig geladene Fenster belegen mit Mipmaps rechnerisch 51,90 MB Texturspeicher, zuzüglich einer kleinen Lufttabelle. Das mit echten Daten gebaute Beispiel blieb bei 1,52 MB für die Welt und 0,10 MB für die Alpenreise samt Index, bei Grenzen von 15 MB und 5 MB. Den Übergang mit Nahdaten und die Luft im bestehenden WebGL2-Zeichenpass prüfen, bevor die zusätzlichen Texturen in den Film kommen.

## Kamera · gelesen und nachgerechnet

App-Stand [bf72f55](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistMap/TripFlight%2BPlan.swift). `TripFlight+Plan.swift` behandelt Strecken unter 310 km als Überflug und wählt unter anderem die längste Überflugstrecke mal 0,8 für die Höhe; `TripFlight+Views.swift` setzt den Verlauf fort. `FilmLens.swift` unterscheidet 28,8° für die Planung und 30° für das volle Bild; Eigenwelt übernimmt 30° als vertikales Sichtfeld. `OwnWorldEye.swift` rechnet die Neigung ab Nadir. `OwnWorldAbove.swift` beschreibt die flache Doppelseite, `OwnWorldSurround.swift` das Fotoumfeld. Die folgende Tabelle setzt echte Augenhöhe über einer Kugel mit 6371 km Radius an. Falls eine Kamerastufe den Zielabstand liefert, muss der Aufrufer daraus erst die Augenhöhe bestimmen.

Das Raster ist 1206 × 2622 Pixel (402 × 874 Punkte bei 3×), Brennweite 4893 Pixel. Pro Bildpunkt gilt für normierte Richtung *d* und Auge *o*: `t = −o·d − sqrt((o·d)² − (|o|²−R²))`. Eine negative Diskriminante oder ein Schnitt hinter dem Auge bedeutet Himmel. Breite ist die Strecke auf der Kugel über die mittlere Zeile, Länge die Strecke der mittleren Spalte bis zum oberen Bildrand oder zur Tangente. Skalen sind horizontale × vertikale Meter je Pixel unten, in der Mitte und knapp am sichtbaren oberen Bodenrand (1,5 px Abstand). Die Horizontdistanz gibt zuerst den Erdbogen, dann die Sichtlinie an. An der Tangente selbst ist die vertikale Skala nicht endlich.

| Höhe (km) | Neigung | Breite × Länge (km) | Unten / Mitte / oben (m/px) | Horizont Erdbogen / Sichtlinie (km) | Horizont im Bild |
|---:|---:|---:|---|---:|:---:|
| 5000 | 0° | 1242 × 2783 | 1053×1147 / 1022×1022 / 1053×1146 | 6219 / 9419 | nein |
| 5000 | 10° | 1278 × 3104 | 994×972 / 1051×1105 / 1208×1777 | 6219 / 9419 | nein |
| 5000 | 25° | 1530 × 5323 | 1015×1031 / 1251×1906 / 1863×62812 | 6219 / 9419 | ja |
| 5000 | 33° | 2096 × 4498 | 1086×1258 / 1644×7004 / 1886×63577 | 6219 / 9419 | ja |
| 3000 | 0° | 743 × 1640 | 624×652 / 613×613 / 624×652 | 5245 / 6872 | nein |
| 3000 | 10° | 760 × 1757 | 596×580 / 627×649 / 691×852 | 5245 / 6872 | nein |
| 3000 | 25° | 869 × 2912 | 606×605 / 716×914 / 1007×2977 | 5245 / 6872 | nein |
| 3000 | 33° | 1007 × 4240 | 639×693 / 827×1382 / 1352×53354 | 5245 / 6872 | ja |
| 240 | 0° | 59 × 129 | 49×49 / 49×49 / 49×49 | 1722 / 1765 | nein |
| 240 | 10° | 60 × 133 | 48×46 / 50×51 / 52×56 | 1722 / 1765 | nein |
| 240 | 25° | 66 × 162 | 48×47 / 54×60 / 63×81 | 1722 / 1765 | nein |
| 240 | 33° | 71 × 195 | 50×51 / 59×71 / 73×110 | 1722 / 1765 | nein |
| 160 | 0° | 39 × 86 | 33×33 / 33×33 / 33×33 | 1413 / 1437 | nein |
| 160 | 10° | 40 × 89 | 32×31 / 33×34 / 35×37 | 1413 / 1437 | nein |
| 160 | 25° | 44 × 107 | 32×31 / 36×40 / 42×53 | 1413 / 1437 | nein |
| 160 | 33° | 47 × 129 | 33×34 / 39×47 / 48×71 | 1413 / 1437 | nein |
| 80 | 0° | 20 × 43 | 16×16 / 16×16 / 16×16 | 1004 / 1013 | nein |
| 80 | 10° | 20 × 44 | 16×15 / 17×17 / 17×19 | 1004 / 1013 | nein |
| 80 | 25° | 22 × 53 | 16×16 / 18×20 / 21×26 | 1004 / 1013 | nein |
| 80 | 33° | 24 × 64 | 17×17 / 20×23 / 24×35 | 1004 / 1013 | nein |

Bei 80 km und Nadir sind es in der Mitte etwa 16 m je Pixel. Ziel der Fernsicht ist hier die durchgehende Farbe unter dem Überflug. Weltfarbe mit 4096 Spalten entspricht 9,8 km am Äquator. Ein Fenster mit 1024 Farben in Reiserichtung hat bei 310 km maximal rund 0,89 km je Texel. Die Höhendaten tragen im Fenster grobe Profile bei rund 3,56 km, während das Nahmodell die lokale Kamera und den sichtbaren Reliefanschluss trägt. Höhere Fensterauflösung erst anhand eines echten Überflugs wählen.

Die Kugelrundung passt ins Modell, die komplette Erdscheibe passt bei 3000–5000 km nicht in das 30°-Hochformat. Blick gerade auf die Erde: Der sichtbare Winkelradius ist `asin(R/(R+h))`. Für die volle Scheibe müsste das vertikale Sichtfeld bei 3000 km mindestens 127,2° und bei 5000 km mindestens 111,6° umfassen (ohne Rand). Für den jetzigen Objektivpfad empfehle ich einen Ausschnitt mit sichtbarem Rand. Eine vollständige Scheibe braucht eine eigene Schlusskamera.

| Speicherposten | Farbdaten | Höhe | Zusammen |
|---|---:|---:|---:|
| Welt | 44,74 MB | 1,40 MB | 46,14 MB |
| Ein Streckenfenster | 2,80 MB | 0,09 MB | 2,88 MB |
| Welt + zwei Fenster | | | 51,90 MB |

Rechnung mit RGBA8 für Farbe, R16UI für Höhe, jeweils bis zur 1×1-Mipstufe: 13 Weltstufen und 11 für das größte Fenster als Obergrenze. Höhe kann zunächst auf Basisstufe bleiben; für weitere Stufen müssen NoData-Werte beim Vorfiltern maskiert werden. Bei einem neuen Fenster das älteste vor der nächsten Dekodierung freigeben. Eine zusätzliche bildschirmfüllende RGBA8-Textur hätte allein 12,65 MB und würde den 60-MB-Rahmen überschreiten. Die Tabelle zählt Inhalte, Treiber und Upload-Spitzen brauchen ein iPhone-Profil.

## Öffentliche Daten · Stand 31.12.2026

| Zweck | Auflösung, Jahr, Größe und Datei | Lizenz und Entscheidung |
|---|---|---|
| Farbe, saisonaler Schnee und Eis | NASA Earth Observatory, [Blue Marble Next Generation](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/), zwölf Monatsmosaike für 2004. [Juli, globales JPEG in 21600 × 10800](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-base/july/world.200407.3x21600x10800.jpg), 21.125.326 Bytes gemessen; [5400 × 2700](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-base/july/world.200407.3x5400x2700.jpg), 1.617.810 Bytes gemessen. 500-m-Fassung im NASA-Katalog kachelweise. | NASA: „including commercial purposes, except for where copyright is indicated.“ Die Produktseite nennt NASA Earth Observatory/Reto Stöckli als Quelle und weist für diese Basiskarte keine fremden Bildrechte aus. Quelle am Produkt nennen. Monatsbilder sind eine farbliche Momentaufnahme. [NASA-Nutzungsbedingungen](https://science.nasa.gov/earth/faq/) |
| Landhöhe, Eisschildoberfläche und Meerestiefe | GEBCO Compilation Group, [GEBCO_2025](https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2025-grid), 15″ / 86400 × 43200, 2025, Pixelzentren und Meter relativ zu mittlerem Meeresspiegel. [COG des Australian Antarctic Division](https://data.source.coop/ausantarctic/gebco/GEBCO_2025.tif), 3.263.078.317 Bytes laut HTTP-Kopf; GeoTIFF-Übersicht 5400 × 2700 gelesen. | „The GEBCO Grid is placed in the public domain and may be used free of charge.“ Quelle GEBCO Compilation Group (2025), GEBCO 2025 Grid nennen. Für die Visualisierung; der Herausgeber schließt Navigation aus. [Nutzungsbedingungen](https://www.gebco.net/data-products/gridded-bathymetry/terms-of-use) |
| Seen | Natural Earth, [1:50 Mio., v5.0.0 (2021), 246,69 KB](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-lakes/), [Shape-ZIP](https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_lakes.zip). | „All versions of Natural Earth raster + vector map data found on this website are in the public domain.“ Für breite Seen und zur Maske beim Farbabgleich. [Nutzungsbedingungen](https://www.naturalearthdata.com/about/terms-of-use/) |
| Eisumrisse | Natural Earth, [1:50 Mio., v4.0.0, 211,41 KB](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-glaciated-areas/), [Shape-ZIP](https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_glaciated_areas.zip). Generalisierte DCW-/MOA-Umrisse mit unterschiedlichen Erfassungsjahren. | Gleiche Natural-Earth-Bedingungen. Für eine grobe Dauereismaske; den saisonalen Schnee aus dem passenden NASA-Monat beziehen. |
| Nahfarben und Gegenprobe | EOX IT Services, [EOxCloudless](https://cloudless.eox.at/license-non-commercial), Sentinel-2, Produktjahrgang 2016, Szenen aus 2016 und 2017, natives Sentinel-2-RGB bei 10 m. Öffentlicher WMTS/WMS, Ausgabe bis 4096 px je Anfrage. Kachelausgabe variiert, eine frei ladbare Gesamtdatei samt Größe für diese Ausgabe ist unbelegt. | „For the year 2016, EOxCloudless is licensed under the Creative Commons Attribution 4.0 International License.“ Für 2018–2025 nennt EOX CC BY-NC-SA 4.0. Ältere Dateiausgaben haben teils eigenes SA: Lizenz am konkreten Layer prüfen. Für 2016 den veröffentlichten Credit anzeigen und die Rohkacheln nicht als eigenen GIS-Datensatz weitergeben. Eingebettete kommerzielle Nutzung laut [EOX-FAQ](https://cloudless.eox.at/documentation/faq); die erste App-Fassung bleibt bei NASA für die Fernfarbe. |

Die NASA- und GEBCO-URLs oben lieferten ohne Konto die Eingaben der Probe. GLO-30 und WorldCover bleiben vorhandene Nahdaten. Flächen mit fehlender Höhe bleiben markiert; für Wasser wird die Oberfläche bei 0 m gezeichnet, die GEBCO-Tiefe bleibt als Information erhalten. Bei einem späteren echten Farbwechsel pro Monat die Farbe zusammen mit Maske und Credit versionieren.

## Übergang zur Nahlandschaft

Beide Raster am selben Punkt im selben Höhenbezug reprojizieren, auf die gröbere gemeinsame Auflösung vorfiltern und vor der Beleuchtung in linearer sRGB-Farbe vergleichen. Überlappungsmaske nur auf vergleichbarem Land, ohne Wasser, Schnee, Schatten und fehlende Werte. Pro Kanal das robuste Verhältnis der Spannen (P90−P10) berechnen, auf 0,7–1,4 begrenzen und über die Mediane einen auf ±0,15 begrenzten Offset schätzen. Das Rohbild bleibt bei fehlender tragfähiger Überlappung unverändert. Zwischen den letzten beiden LODs mit demselben räumlichen Smoothstep für Farbe und interpolierte Höhe gewichten. Wasser für den Geometrieanschluss flach halten, Lücken nur aus einer tatsächlich vorhandenen Quelle füllen und eine einzige Oberfläche zeichnen.

Beim Abstieg einen Streifen über jede Fensterkante aufnehmen. Gemessen wird das P95 des zusätzlichen Sprungs im linearen RGB an der Kante gegenüber den beiden Nachbarspalten, quer zur Kante und nur auf gültigen vergleichbaren Pixeln. Startwert für die Prüfung: Zusatzsprung unter 0,02 und keine wandernde Linie in der Abfolge; Schwellwert anschließend auf den echten Nahfarben prüfen. Im Komponententest wird eine künstlich eingefügte Kante gefunden, ein korrigierter weicher Übergang passiert den Grenzwert. Der Versuch mit App-Nahdaten steht aus.

## Atmosphäre

Sphärische Hülle bis 80 km, Dichte als `D₀ exp(−h/8000 m)`. Optische Säule bis Boden oder Hüllenaustritt einmal offline tabellieren; `kamera.py` enthält die numerische Referenz. Für Beobachter oberhalb der Hülle reichen zwei getrennte 1D-Kurven über die Strahl-Achsennähe: bodentreffend bis zum ersten Bodenschnitt oder am Rand vorbei durch die ganze Luftsäule. Die Fallunterscheidung an der Tangente vermeidet einen Filterfehler; aus lokalem Hülleneintritt und Höhe nahe 80 km mit dem vorhandenen Dunst überblenden. Bei Kameras innerhalb der Hülle erlaubt eine kleine Tabelle über Höhe und radialen Richtungskosinus die gleiche Rechnung. Box-Grenzen vorher per Strahl-Kugel-Schnitt bestimmen.

Ein Read im bestehenden WebGL2-Pass für die optische Säule und `T = exp(−β_RGB · D₀ · Säule)` mit `β_RGB ∝ λ⁻⁴`. Für die Vorschau atmosphärische Eigenfarbe als `L_air(1−T)+L_surface·T` ansetzen. `D₀` bleibt einstellbar. Ziel unter 1 ms pro Bild für diesen Zusatzpass, auf dem Gerät mit Timer-Queries und mehreren Kamerawinkeln prüfen. Das ist eine einschichtige Näherung nach dem Modell exponentieller Dichte und vorab tabellierter optischer Tiefe, keine GPU-Messung. [Bruneton, Referenzimplementierung für vorab berechnete Atmosphärenstreuung](https://ebruneton.github.io/precomputed_atmospheric_scattering/)

## Ablage und Prüfung

- [Programm, Aufruf und Manifestbeschreibung](../kampagnen/welt/ferne/README.md)
- [Alpen, 160 km](../kampagnen/welt/ferne/proben/alpen-160km.jpg) · [Mittelmeer, 3000 km](../kampagnen/welt/ferne/proben/mittelmeer-3000km.jpg) · [Pazifik und Datumsgrenze, 5000 km](../kampagnen/welt/ferne/proben/pazifik-5000km.jpg)
- **Gemessen am Rechner:** GDAL 3.10.3, Python 3.12.16, NumPy 2.3.5 und Pillow 13.0.0. Sieben Offline-Tests bestanden. Das echte Paket hatte 1.517.691 Bytes Weltfarbe und -höhe, 95.555 Bytes für das Alpenfenster und 1.522 Bytes Manifest. Drei Ansichten aus dem Paket gerendert. GEBCO in PNG verpackt, Bilder in CPU-Kugelgeometrie ohne Höhenversatz; Texturschnittstellen, GPU-Laufzeit und Übergang zum App-Nahmodell bleiben offen.
- **Quellprüfung:** NASA-Juli-JPEG SHA-256 `dea8b4dc8a4f93f5f8bce0c8c85a508a178e7901e9ed8e6bf86e6ce7ef6d61e2`. Extrahierte 5400er GEBCO-Übersicht SHA-256 `caeb4673d63f36966a7d6d4acee9eb86bbfe08c1875014eec06004f2670084d0`. Keine Quelldaten oder Reisepakete im PR; nur Code, Anleitung und JPEG-Vorschauen.
