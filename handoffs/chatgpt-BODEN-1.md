# Teil 34 · Trockener Boden in Kameranähe

1. **Zuerst die Lücken zeichnen.** Auf den Kykladen bleiben 37,37 % Fels und Boden frei. Auf der Sonora-Fläche ergibt die gesamte Kronensumme nur 16,33 %. Ein dichter kurzer Rasen würde beide Flächen verdecken. Gemessen und nachgerechnet in A und F.
2. **Spinifex als einzelne Kuppeln mit eigener Breite setzen.** Ein lebender Horst ist im Mittel 44,3 cm hoch und 71,6 cm breit. Bei 5 m sind das 280 × 453 Bildpunkte. Tote Horste bleiben sichtbar. Gemessen in J, Projektion unten.
3. **Ernte und Trockenzeit unterschiedlich behandeln.** Auf Maisfeldern bleiben im Mittel 55,48 % sichtbare Reste. Auf der Sommerweide fällt der Vegetationsindex, obwohl trockene Halme stehen können. Für freie Dünen keine Grashalme erzeugen. An einem Foto abgezählt in E, gemessen in C und I.

## So liest der Zeichner die Werte

[Maschinenlesbare Messungen](../kampagnen/welt/zutaten/bodenarten.json) · elf regionale Beispiele für die neun gewünschten Gruppen. Die Messwerte stammen aus verschiedenen Landschaften. Keine Farbänderung. Die Zwischenräume behalten die vorhandene Satellitentextur.

Bereiche in der Reihenfolge **[von / üblich / bis]**, im JSON als Zahlenfelder. „–“ bzw. `null` bedeutet unbekannt, auch beim Mittelwert. Die Mitte steht je nach Quelle für ein Mittel, einen Median oder einen Einzelwert. Nicht zwischen getrennt erhobenen Extremen würfeln. Abstände bezeichnen im Acker die Reihen, im Hain die Bäume. Die Büschelbreite steht im Textfeld `verteilung` oder in `herkunft`. Die fünf Deckungswerte im JSON bewahren die Stichprobe und ihre Lücken.

**Erkennung aus einer Vorschrift.** [ESA WorldCover, Klassentabelle](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf#page=15) · 10 umfasst auch Olivenbäume, 20 natürliche Sträucher ab 10 % Deckung, 30 krautige Bestände ab 10 % mit unter 10 % Gehölzen, 40 einjährige Kulturen, 60 höchstens 10 % Bewuchs im Jahresverlauf. An der Grenze Klasse 60 nicht automatisch ganz leeren. [SoilGrids](https://isric.org/explore/soilgrids) hat 250 m Rasterweite. [cfvo und sand](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html) sind Volumenanteil grober Bestandteile und Sand-Massenanteil des Bodens. Keiner liefert die sichtbare Steinfläche.

**Geschätzte Auswahlregel für alle Zeilen.** [Köppen](https://www.nature.com/articles/sdata2018214.pdf#page=5) und Regen begrenzen die Vergleichsregion. Innerhalb derselben WorldCover-Klasse die [Sentinel-2-Zeitreihe](https://documentation.dataspace.copernicus.eu/notebook-samples/sentinelhub/getting_started/custom_scripts/2_multi_temporal_evalscripts.html) wolken- und schneefreier Beobachtungen verwenden. NDVI = (B08 − B04)/(B08 + B04), ungültige Nenner auslassen. Pro Monat den Median mehrerer Jahre mit lokalen Jahreshochs und -tiefs vergleichen. Bei flacher Kurve oder unklarer Nutzung keine Art und keine Reihen erzwingen. Im Hochsommer beweist ein niedriger Wert weder kahle Erde noch den Verlust von Streu.

## Feldbelege und örtliche Auswahl

### A · Garrigue · niedrige Phrygana als Küstenbeispiel

**Kykladen, Griechenland · Agia Kali, Grambonisi, Tourlos**. Gemessen Mai–Juli 2022 auf drei Inseln ohne eingeführte Weidetiere. Der Besuch belegt keinen Jahresgang. Gemessen je vier 30-m-Transekte pro Insel mit einem Treffer je Meter. 62,63 % Vegetation − 9,09 % Kraut = 53,54 % Büsche. 100 − 62,63 − 20,20 = 17,17 % Fels. Zusammen 100 %, Streu nicht getrennt. Mittlere Gesamthöhe je Insel [0,1335 / 0,1526 / 0,355] m, Mitte ist Median. Nur Mischbestand, kein Maß einzelner Büsche oder Halme. Niedrige Inseln aus Sträuchern und Kraut zwischen offenem Boden und anstehendem Fels. Keine Distanzmessung.

**Erkennen.** Geschätzt. Auf sommertrockenen Mittelmeerinseln mit Köppen Csa, WorldCover 20 und grobem Boden laut SoilGrids bevorzugen, wenn der NDVI im Sommer unter dem Frühjahrswert liegt. Nur als Küstenvariante verwenden, Beweidung ist aus diesen Daten nicht sicher erkennbar.<br>
[Quelle 1](https://www.mdpi.com/1424-2818/16/4/244) · [Quelle 2](https://initiative-pim.org/web/wp-content/uploads/2025/07/Kossoff-et-al.-2024-Cyclades-Ecological-Impacts-of-Introduced-European-Rabbits-Oryctolagus-cuniculus-on-island-ecosystems-in-the-Mediterranean.pdf#page=1) · Kossoff et al. 2024, Diversity 16, 244, §§ 2.1, 2.3, 3.3.1, Abb. 3, Tab. A1. CC BY 4.0, PDF S. 1. Vier getrennte Trefferklassen. Unter Stein fällt auch anstehender Fels.

### B · Macchia · iberischer Strauchbestand

**Serra do Caldeirão, Algarve, Portugal · Kastilien und León, Spanien, nur Einzelpflanzen**. Gemessen im August 2022, je 15 Transekte pro Gruppe in Portugal. Die mittlere Höhe von 0,73 m gehört zur Deckung von 65,33 %. Für die Zeichnung die gemessenen Paare beibehalten. Gemessene Paare aus Höhe und Deckung im unversehrten Bestand 0,57 m und 43 %, auf den beiden Brandflächen 1,01 m und 56,67 % bzw. 0,73 m und 65,33 %. Rest nicht aufteilen. Separat in Spanien gemessen, Höhe und Kronenbreite im Mittel bei Cistus ladanifer 1,153 und 0,2868 m, Erica arborea 1,582 und 1,037 m. Breiten nicht mit portugiesischen Deckungen zur Dichte verrechnen. Im Unterwuchs von Korkeichen. Die Transekte liefern keine Büsche je Fläche.

**Erkennen.** Geschätzt. Bei Köppen Csa oder Csb und WorldCover 20 nur dann gegenüber Weide bevorzugen, wenn der sommerliche NDVI mehrjährig über dem benachbarter Grasflächen liegt. Unter Korkeichen nur den offenen Unterwuchs modellieren.<br>
[Quelle 1](https://www.mdpi.com/1999-4907/17/7/793) · [Quelle 2](https://www.scielo.cl/scielo.php?pid=S0718-221X2017000400443&script=sci_arttext) · Forests 17 (2026), 793, §§ 2.1–2.2, Tab. 1, CC BY. Separate Messung an Einzelpflanzen in Kastilien und León, Maderas. Ciencia y tecnología 19 (2017), Material and methods, Absatz zur Entnahme, CC Attribution.

### C · Trockenes Weideland im Sommer · Montado

**Mitra, Évora, Alentejo, Portugal**. Am 11. Juni 2024 wurde der Aufwuchs gemessen, kein einzelner Horst. Gemessen 14,4 und 17,9 cm bei hoher, 29,3 und 33,4 cm bei geringer Besatzdichte. Median (17,9 + 29,3)/2 = 23,6 cm. Frühjahrsdeckung nur visuell geschätzt, kein Sommerwert. In T1 ergeben Grün 86,8 % und Laubstreu 18,9 % bereits 105,7 %, nicht addieren. OptRx-NDVI 2015–2018 um 0,8 im Februar/März, um 0,2 im Juli–September. Die Monatsliste nennt nur das Grünmaximum. Zunahme im Oktober–Dezember bei Regen. Trockenphase nicht mit nacktem Boden gleichsetzen. Fleckige Artenverteilung auf Schafweiden, keine gemessenen Abstände zwischen Horsten.

**Erkennen.** Geschätzt. Köppen Csa, WorldCover 30 und sandiger Lehm laut SoilGrids. Trockenes Weideland nur bei wiederkehrendem Sommerminimum nach dem Wintermaximum des NDVI wählen. OptRx-Werte nicht als feste Sentinel-2-Schwellen einsetzen.<br>
[Quelle 1](https://www.mdpi.com/2076-3298/12/10/385) · [Quelle 2](https://www.mdpi.com/2073-4395/10/2/218) · Environments 12 (2025), 385, §§ 2.1–2.3, Tab. 2–4, Abb. 7, CC BY 4.0. Saison getrennt gemessen in Agronomy 10 (2020), 218, § 2.1 und Abb. 4 mit Begleittext, CC BY 4.0.

### D · Olivenhain · dicht bewachsene Gasse im Frühjahr

**Alozaina und Casarabonela, Málaga, Spanien · Suçães, Nordostportugal, nur Baumgeometrie**. Gemessen Mitte April. In 44 % der 115 Quadrate zu je 1 m² außerhalb der Kronen lag der Bewuchs über 80 %. Nur für diese Gruppe gelten die folgenden Grenzen. Klassengrenzen aus der Messung, keine beobachteten Extremwerte. Über 80 % verlangt 40 bis 49 Treffer von 49, also mindestens 81,6 %. Rest 0–18,4 % ohne Bewuchs, Material offen. Die Gassen können nach dem Pflügen selbst im April fast kahl sein. Kein vollständiger Monatsgang. In Suçães gemessene Kronen ergeben 7 % Projektion, rund 2,1 m äquivalenten Kreisdurchmesser bei 49 m² je Baum. Kronen überlagern die Bodenfläche und bleiben getrennt. Separat in einem Hain südlich von Madrid mit Raster 7 × 6 m geschätzt, etwa 5,5 % Steine im Frühjahr und bei Bodenbearbeitung 4 % Bewuchs. Sechs Beobachter, keine Punktzählung. Spanien, Baumraster mit 8–10 m Abstand. In Portugal separat 7 × 7 m. In den Gassen wechselt die Bodenvegetation je nach letzter Bodenbearbeitung.

**Erkennen.** Geschätzt. Mediterranes Klima mit trockenem Sommer, WorldCover 10 im kultivierten Mosaik, anhaltendes NDVI-Grundsignal der Kronen und zusätzlicher Frühjahrsanstieg. Jahresregen an den Referenzorten 636 und 508 mm, keine Schwellen. Andere Baumkulturen bleiben ähnlich. Nur bei bekanntem Olivenanbau Reihen setzen.<br>
[Quelle 1](https://www.mdpi.com/2072-4292/11/21/2564) · [Quelle 2](https://www.mdpi.com/2073-445X/12/9/1700) · [Quelle 3](https://www.mdpi.com/2073-4441/12/8/2230) · Remote Sensing 11, 2564, §§ 2.1, 2.2, 2.2.3, Abb. 4 und Diskussion zum SAVI. Land 12, 1700, §§ 2.1–2.2. Beide CC BY 4.0. Ergänzend Water 12, 2230, §§ 2 und 3.1, CC BY.

### E · Acker nach der Ernte · Maisstoppeln

**Gongzhuling, Jilin, Nordostchina, Deckung · Changchun, Jilin, Nordostchina, Geometrie**. An einem Foto abgezählt mittels Bildauswertung, je fünf Fotos auf 200 Feldern, 15.–30. Oktober 2025. Sichtbare Maisreste [0,91 / 55,48 / 94,77] %, Mitte ist das Mittel der Feldwerte. 100 − 55,48 = 44,52 % mittlerer Hintergrund ohne erkennbare Maisreste, keine Trennung nach Material. Aufrechte Stoppeln nicht nochmals zur Fläche addieren. Erntereste im November und April gemessen. Regionaler Kalender von Ende Oktober bis Ende April für Erntereste, von Mitte Mai bis Anfang Oktober für Maiswachstum. Kein gemessener durchgehender Grünzeitraum. Getrenntes Versuchsfeld in Changchun. Reihen 0,65 m auseinander, darin alle 0,22 m ein Pflanzplatz, also rechnerisch rund 699 je 100 m². Stoppeln 0,05–0,10 m hoch, gehäckselte Reste 0,05–0,15 m lang gleichmäßig verteilt.

**Erkennen.** Geschätzt. WorldCover 40 und starker NDVI-Rückgang nach einem ausgeprägten Sommermaximum, danach anhaltend niedriger Wert. Humusreicher Oberboden laut SoilGrids passt zum regionalen Schwarzerderevier. Schnee ausschließen. Nur bei bekanntem Maisanbau diese Reihenweite übernehmen. NDVI allein trennt Erntereste und blanke Erde nicht.<br>
[Quelle 1](https://www.mdpi.com/2072-4292/18/23/4194) · [Quelle 2](https://www.mdpi.com/2073-4395/13/9/2357) · [Quelle 3](https://www.mdpi.com/2072-4292/15/8/2179) · Remote Sensing 18, 4194, §§ 2.2.1 und 3.1, Abb. 3 und 5. Agronomy 13, 2357, § 2.3.1 und Tab. 3. Remote Sensing 15, 2179, § 2.1, Tab. 1 und Feldkampagnen. Alle CC BY.

### F · Halbwüste · Westliche USA

**Organ Pipe Cactus National Monument, Arizona**. Gemessen wurden nur Pflanzen über 0,15 m Höhe. Juli bis September und der Winter sind Regenzeiten, keine gesicherten Grünmonate. Gemessen, Höhe × Durchmesser und Anzahl je 100 m² aus der Inventur. A. dumosa 0,35 × 0,52 m und 10,10, A. deltoidea 0,38 × 0,63 m und 8,72, Kreosotbusch 1,15 × 1,74 m und 3,83. Die 55,67 % sind 422,36/758,74 der Kronensumme. Bezogen auf 4.645 m² nur 9,09 %. Alle Kronen zusammen 758,74 / 4.645 × 100 = 16,33 %, ohne Überlappungsprüfung. Jahressumme der Monatsmittel 244 mm. Gemessen 469 Ambrosia dumosa, 405 A. deltoidea und 178 Larrea auf 4.645 m². Einzeln in lockeren Gruppen ist geschätzt. Keine regelmäßige Pflanzung. Aus den beiden häufigen Ambrosia-Arten rechnerisch 18,82 Individuen pro 100 m², bei gleicher Verteilung rund 2,31 m Rasterabstand. Das ist keine Messung der nächsten Nachbarn.

**Erkennen.** Geschätzt. Im heißen Trockengebiet BWh/BSh bei WorldCover 20 bevorzugen, wenn der Jahresregen dem Organ-Pipe-Vergleich näher ist als der aktiven Sandwüste. Für ein örtliches Sommer- oder Wintermaximum im NDVI nur die Krautschicht anpassen. Bei Klasse 60 keine pauschale Übertragung der Deckung.<br>
[Quelle 1](https://pubs.usgs.gov/wri/1992/4065/report.pdf#page=6) · [Quelle 2](https://pubs.usgs.gov/of/2006/1076/of2006-1076.pdf#page=19) · [Quelle 3](https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted) · USGS WRI 92-4065, Tab. 1 und Inventurmethode. USGS OFR 2006-1076, Tab. 2.1, Klima 1948–2004. USGS, gemeinfrei.

### G · Halbwüste · Nordafrika

**Gourrigueur, Nordostalgerien · Cheneni, Tataouine, Tunesien als eigener Größenvergleich**. Gemessen in der intakten algerischen Halfa-Steppe. Vegetation [45 / – / 75], Streu [5 / – / 10], Grobmaterial [5 / – / 30], Erde [5 / – / 20] %, maximale Horsthöhe [0,35 / – / 0,70] m. Nur für Cheneni gilt September bis April als Wachstumszeit. Gemessen am Standort mit 377 mm mittlerem Jahresregen. In degradierten Beständen sinkt die Vegetationsdeckung auf [10 / – / 35] %, die maximale Halfa-Höhe auf [0,10 / – / 0,30] m. In Tunesien separat gemessen 0,14 m Höhe für Argyrolobium uniflorum und 1,36 × 2,21 m für Stipagrostis pungens im Frühjahr. Die Breite ist die Angabe aus dem Ergebnisteil. Kein typischer Wert für alle Grasbüschel. Halfa-Horste in Flecken. Die Deckungsbereiche gelten nur für die intakte reine Steppe. Steine sind das grobe Oberflächenmaterial der Erhebung.

**Erkennen.** Geschätzt. BSk oder BSh, WorldCover 30 und wiederkehrende Vegetation nach Regen, eher feine Böden und Jahresregen nahe dem lokalen Messbeispiel. Ist der NDVI gegenüber örtlich ähnlichen Steppen dauerhaft schwach, die lückige Variante als Kandidat prüfen. Überweidung nicht aus einem Monat ableiten.<br>
[Quelle 1](https://public-pages-files-2025.frontiersin.org/journals/environmental-science/articles/10.3389/fenvs.2022.846045/pdf#page=6) · [Quelle 2](https://www.mdpi.com/2223-7747/10/10/2031/pdf?version=1632891866#page=12) · Macheroum und Chenchouni 2022, Tab. 1 und Standort 2. Plants 2021, 10, 2031, §§ 2.1 und 4, je drei Pflanzen pro Art. Beide CC BY.

### H · Steinwüste · Reg

**Tankwa-Karoo, Südafrika. Übertragung auf Kiesebenen der Sahara nur als Hypothese**. Im Einzelprofil vom 22.10.2012 sind 75 % Steinfläche beschrieben, vorsichtshalber als geschätzt behandelt. Größen vor Ort erfasst. Über 90 % der Stücke sind kleiner als 5 cm, 5–10 % haben 8–12 cm Durchmesser. Stückzahlen nicht in Flächenanteile umdeuten. Die grobe Fraktion ist für die sichtbaren Einzelsteine relevant. Keine Daten für blanke Felsplatten. Geschlossene einlagige Pflasterung mit feinem Sediment in den Zwischenräumen. Nur eine Minderheit der Steine gehört zur angegebenen groben Größenklasse.

**Erkennen.** Geschätzt. Köppen BW, WorldCover 60, sehr niedriger örtlicher Jahresregen, schwache NDVI-Saisonalität. Nur bei mehr groben Fragmenten als auf benachbarten Sandflächen ein Reg versuchen. Bei Widerspruch keine dichte Steinlage erfinden.<br>
[Quelle 1](https://www.mdpi.com/2076-3263/8/5/171/pdf?version=1526894496#page=16) · Geosciences 2018, 8, 171, Abb. 6 und Tab. 2, CC BY 4.0.

### I · Sandwüste · offener Flugsand

**Tazhong, Taklamakan, China. Vergleich für offene Dünenflächen, nicht für Oasen**. Gemessen in Tazhong, 26 mm mittlerer Jahresregen und Korngröße [63 / – / 250] µm in der zweiten Untersuchung. Kein Kiesdurchmesser. An der Obergrenze ist ein Korn bei 5 m erst 0,16 Bildpunkte breit. Die beiden Messstellen liegen nah beieinander, sind keine gemeinsame Aufnahme. Freier Sand ohne gemeldete Vegetation am Messplatz. Einzelkörner weglassen. Dünenform kommt aus dem Gelände.

**Erkennen.** Geschätzt. BW und WorldCover 60, in der Region wenig Jahresregen, sandreicher Oberboden gegenüber Nachbarflächen, keine wiederkehrende NDVI-Spitze. Bei Gehölzsignal oder gemischten Randzellen nicht wählen. Niedriges NDVI allein unterscheidet Sand und Fels nicht.<br>
[Quelle 1](https://www.mdpi.com/2071-1050/14/3/1076) · [Quelle 2](https://www.mdpi.com/1660-4601/18/14/7393) · [Quelle 3](https://www.mdpi.com/openaccess) · Sustainability 2022, 14, 1076, § 2, NSL-west. IJERPH 2021, 18, 7393, §§ 2.1–2.2, Weststation. CC BY laut Verlag.

### J · Spinifex im australischen Outback

**Nombinnie und Round Hill, New South Wales (Triodia scariosa, Maße) · Field River, Simpsonwüste, Queensland (Deckungsvergleich)**. Gemessen ohne Blütenstände, Höhe [0,11 / 0,443 / 0,98] m. Die Randwerte schließen tote Horste ein, die Mitte ist der Mittelwert lebender Horste. Das gilt auch für die Breite. Tote Horste im Mittel 0,320 m hoch und 0,780 m breit. Die Form bleibt im Trockenen stehen. Keine festen Grünmonate in allen Gebieten. Niederschlag und Feuer beeinflussen Aufwuchs und Lücken. Durchmesser und Deckung stammen aus verschiedenen Gebieten und dürfen keine gemessene Horstdichte vortäuschen. Am Field River separat geschätzt, am Dünenkamm 26 % Gras und 9 % Strauch, in der Senke 51 % und 2 %. Einzelne flache Kuppeln mit Zwischenräumen. Bei alten Horsten kann die Mitte absterben und ein Ring bleiben. Das amtliche Vegetationsprofil hat keine festen Pflanzabstände. Gemessene Breite in Metern [0,45 / 0,716 / 1,99], mit derselben Auswahl wie für die Höhe.

**Erkennen.** Geschätzte Auswahlregel nur für das australische Binnenland. Köppen BWh oder BSh, WorldCover 30 und sandiger Oberboden aus SoilGrids, Jahresregen 150–350 mm. Die Regenbandbreite stammt aus der amtlichen Vegetationsbeschreibung MVG 20. NDVI nach Regen relativ zum lokalen Trockenminimum prüfen. Dieselben Daten erkennen die Art nicht sicher.<br>
[Quelle 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8059954/) · [Quelle 2](https://www.dcceew.gov.au/sites/default/files/documents/mvg20-nvis-hummock-grasslands.pdf#page=2) · [Quelle 3](https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0072690&type=printable#page=9) · K. J. Bell, T. S. Doherty und D. A. Driscoll, 2021, doi:10.1098/rspb.2020.2633, § 2a/b und 3a Thermal regimes, CC BY 4.0. Commonwealth of Australia, NVIS MVG 20, Structure and physiognomy sowie Environment, CC BY 4.0. Aus der amtlichen Klassifikation stammen der Bereich 150–350 mm, sandige Ebenen, Kuppeln und Altersringe. Free et al. 2013, Methoden und Abb. 5A/D, CC BY.

### K · Feuchte Baumsavanne Nordaustraliens

**Mary River National Park, Northern Territory (Höhen) · Howard Springs, Northern Territory (Jahresgang)**. Gemessen am Mary River im November, Februar und April der Reihe nach 0,22 / 0,29 / 0,40 m. Der Jahresgang stammt aus Howard Springs. Austrieb Ende Oktober oder Anfang November, Hauptwachstum Februar und März, ab April vertrocknet der Unterwuchs. Bis Oktober Trockenmasse stehen lassen, außer bei Brand. Im Juli nennt die Tabelle 0,13 m und der Fließtext 0,39 m. Juli bleibt deshalb ohne Höhenvorgabe. Die in der Einleitung genannten 20 cm sind eine Obergrenze des Basaldurchmessers heimischer Gräser, keine gemessene Kronenbreite dieser Stichprobe. Im April geschätzt 25,1 % Gras einschließlich Totmaterial und 24,6 % Kraut, ohne getrennte Überlagerungsprüfung. Heimische Grasbüschel unter offenem Eukalyptusbestand. Die Daten betreffen nach einem Brand untersuchte Flächen mit heimischen Gräsern.

**Erkennen.** Geschätzte Auswahlregel für Nordaustralien. Köppen Aw, Jahresregen über 1.200 mm, WorldCover 10 oder benachbartes 30, wiederkehrender NDVI-Anstieg im Südsommer. 1.200 mm aus der Gebietsabgrenzung von Moore et al. Die Baumkrone kann den NDVI des Unterwuchses verdecken.<br>
[Quelle 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5920062/) · [Quelle 2](https://bg.copernicus.org/articles/13/2387/2016/bg-13-2387-2016.pdf#page=4) · Setterfield et al. 2018, doi:10.1038/s41598-018-24704-5, Tab. 1b Native, Methoden Vegetation and microclimate und Results, CC BY 4.0. Moore et al. 2016, doi:10.5194/bg-13-2387-2016, Abschnitt zum Standort und Abb. 1, CC BY 3.0.

## Flächenprobe mit genau 100 % je Zeile

**Geschätzt, keine zusätzlichen Messfunde.** Jede Zahl ist hier ein Flächenanteil für eine Zeichenprobe, hergeleitet aus der gleich bezeichneten Feldprobe oben. G = Gras und Kraut, B = Büsche, L = Streu, K = Steine, E = offene Bodentextur. Wo nicht gemessen, bedeutet E „Rest unverändert zeigen“. Null setzt keine Zusatzobjekte und beweist keine Abwesenheit. Kronen und Boden sind getrennte Ebenen. Nur bei A liefern die vier tatsächlich aufgenommenen Trefferklassen selbst 100 %.

| Gebiet | G / B / L / K / E in % | Ableitung und Grenze |
|---|---|---|
| A · Garrigue | 9,09 / 53,54 / 0 / 17,17 / 20,2 | Vier Klassen gemessen. Keine eigene Streuschicht erhoben. Stein enthält Fels. |
| B · Macchia | 0 / 43 / 0 / 0 / 57 | Unverbrannter Bestand, gemessen 43 % Kronenschnitt. Die restliche Textur bleibt sichtbar. |
| C · Sommerweide | 86,8 / 0 / 13,2 / 0 / 0 | Nur Übergangsprobe April–Juni T1. Geschätzt 86,8 % Grün, 18,9 % Laub, Überschneidung auflösen. Nicht auf August übertragen. |
| D · Olivenhain | 81,6 / 0 / 0 / 0 / 18,4 | Untere Grenze der dichten Aprilklasse, 40/49. Die Baumkrone liegt darüber. |
| E · Maisstoppeln | 0 / 0 / 55,48 / 0 / 44,52 | An einem Foto abgezählt, über Felder gemittelt. Auch stehende Erntereste zählen zur Streu. |
| F · Sonora | 0 / 16,33 / 0 / 0 / 83,67 | Obergrenze aus der Kronensumme als Platzhalter für alle hohen Pflanzen. Keine Gras- oder Bodendeckung gemessen. |
| G · Nordafrika | 60 / 0 / 7,5 / 17,5 / 15 | Reine Halfa-Steppe. Mittelpunkte der drei Intervalle, dann 15 % Rest innerhalb des Bodenintervalls. |
| H · Steinwüste | 0 / 0 / 0 / 75 / 25 | Lokaler Profilwert. Nur die 75 % sind beschrieben, die übrigen 25 % als Zwischenräume behandeln. |
| I · Sandwüste | 0 / 0 / 0 / 0 / 100 | Vegetationsfreier Messplatz. Keine Übertragung auf die bewachsenen Randflächen. |
| J · Spinifex | 26 / 9 / 0 / 0 / 65 | Field River, Kamm. Geschätzte Senkenprobe alternativ 51 / 2 / 0 / 0 / 47. |
| K · Savanne | 49,7 / 0 / 0 / 0 / 50,3 | April, Feldschätzungen 25,1 + 24,6 unter der Annahme getrennter Treffer. Kein eigener Baumanteil im Boden. |

## Sichtbarkeit am iPhone

**Aus einer Vorschrift** im [Auftrag](claude-20261231-AUFGABE-34-FUER-CHATGPT.md). Bei 2.622 Punkten Bildhöhe und 45° senkrechtem Blickwinkel ist die Brennweite 2.622 / (2 × tan 22,5°) = 3165,03 Punkte. Am Bildzentrum für eine bildparallele Strecke gilt Größe in Punkten = Brennweite × Meter / Tiefe. Bei 5 / 15 / 40 m liegen zwei Punkte bei 0,32 / 0,95 / 2,53 cm. Das sind quer sichtbare Maße. Bei Blick entlang des Bodens verkürzt sich die sichtbare Tiefe eines Steins. Den Grenztest vor Rundung ausführen.

Pro Zelle **cm → Bildpunkte bei 5 / 15 / 40 m**. Größen jeweils gemessen oder aus der lokalen Messgrenze abgeleitet. **† verweist auf die Rechnung der ersten Tabellenzeile, weil das örtliche Maß fehlt.** Die Vergleichsmaße stammen vom Sonora-Busch aus F, der Februarhöhe aus K und der unteren Grenze grober Steine aus H. An solchen Stellen nichts allein aufgrund des Vergleichswerts zeichnen.

| Gebiet | Buschhöhe | Büschel- oder Aufwuchshöhe | Steinbreite | Weitere örtliche Größe |
|---|---|---|---|---|
| † Vergleich | 35 → 222 / 74 / 28 | 29 → 184 / 61 / 23 | 8 → 51 / 17 / 6 | Nur zum Größenvergleich |
| A · Garrigue | † | † | † | Bestandshöhe 15,26 → 97 / 32 / 12 |
| B · Macchia | 73 → 462 / 154 / 58 | † | † | Breite Zistrose 28,68 → 182 / 61 / 23 |
| C · Sommerweide | † | 23,6 → 149 / 50 / 19 | † | Stark beweidet 14,4 → 91 / 30 / 11 |
| D · Olivenhain | † | † | † | Breite Olivenkrone ≈ 210 → 1329 / 443 / 166 |
| E · Maisstoppeln | † | † | † | Stoppeln ab 5 → 32 / 11 / 4 |
| F · Sonora | 35 → 222 / 74 / 28 | † | † | Buschbreite 52 → 329 / 110 / 41 |
| G · Nordafrika | 14 → 89 / 30 / 11 | 35 → 222 / 74 / 28 | † | Halfa max. bis 70 → 443 / 148 / 55 |
| H · Steinwüste | † | † | 8 → 51 / 17 / 6 | Grobstein bis 12 → 76 / 25 / 9 |
| I · Sandwüste | † | † | † | Sandkorn bis 0,025 → 0,158 / 0,053 / 0,02 |
| J · Spinifex | † | 44,3 → 280 / 93 / 35 | † | Horstbreite 71,6 → 453 / 151 / 57 |
| K · Savanne | † | 29 → 184 / 61 / 23 | † | Aufwuchs April 40 → 253 / 84 / 32 |

Die letzte Spalte verwendet die Messwerte der zugehörigen Feldbelege. D ist aus der Kronenfläche abgeleitet. F und G zeigen den Unterschied zwischen bekannter Breite und bloßer Höhe. In I bleibt selbst das größte angegebene Sandkorn weit unter zwei Punkten, in J ist die Horstbreite noch auf 40 m gut zu sehen.

## Nichts gefunden und Grenzen

Keine der neun Gruppen blieb ohne örtlichen Befund. Keine der hier geprüften Quellen liefert je Ort zugleich alle fünf disjunkten Deckungen, beide Pflanzenmaße, Steindurchmesser und einen vollständigen Monatsgang. Für echte Felsplatten der Hamada, die Sommerhöhe abgeweideter Halme im August und eine weltweit sichere Trennung von Oliven, Obst und Naturgehölz fehlen mir belastbare Zahlen. Bei B und J bleibt der Jahresgang lokal offen. In F sind die Regenzeiten kein Blühkalender. Wo ein Halmdurchmesser oder Steinmaß fehlt, keine Serien kleiner Einzelobjekte erzeugen.

[AIM](https://www.blm.gov/aim), [TERN](https://portal.tern.org.au/metadata/TERN/f94d3dd5-2e19-4bde-8393-352557c3ba96) und [LUCAS](https://ec.europa.eu/eurostat/documents/205002/8072634/LUCAS-2018-C1-Instructions.pdf#page=170) sind für eine spätere Auswertung einzelner Flächen geeignet. Hier lagen daraus keine belastbar zusammengeführten Einzelmessungen vor. [NRCS R030XA029CA](https://edit.jornada.nmsu.edu/services/descriptions/esd/030X/R030XA029CA.pdf#page=5) trennt Blattdeckung und Boden. Die Einträge in der Bodentabelle ergeben keine vollständige Flächenbilanz. Keine Nullwerte daraus übernommen. Für die verwendeten Zeitschriften gelten die je Abschnitt genannten Lizenzen, ergänzend die [CC-BY-Angaben des Verlags](https://www.mdpi.com/openaccess). Nur Zahlen und eigene Auswertung, keine Bilder. Keine Aufnahme des Films geprüft.
