# Zeichencode 1 · Boden, Farbe, Wasser, Pflanzen und Licht

**Für Marokko würde ich zuerst das Ufer von Essaouira, den Oued vor Aït-Ben-Haddou und einen locker bebauten Halt vor der Wüste prüfen.** Ein grüner Küstenwert belegt derzeit keine Übereinstimmung mit dem Satelliten. Zwei Fälle können den Ortsbau beenden.

Stand E30-105, a231r mit Eingangsform a232. Zwölf bestätigte Rechenwege, nach geschätzter Verbreitung geordnet. Bei ähnlicher Reichweite haben Fälle für den ersten Film doppeltes Gewicht. Die Orte sind konkrete Prüfziele. Es lagen keine Landschaften oder gerenderten Bilder bei. „Bestätigt“ gilt für die angegebenen Eingaben. Wie oft sie am genannten Ort wirklich vorkommen, ist ungemessen. Verwendet wurden isolierte Python-Funktionen, NumPy, SciPy und Nachrechnungen der angegebenen Formeln. Keine Ortsdaten nachgeladen.

### 1 · Essaouira · an vielen Küsten · bestätigt

**Die Küste erhält auch bei völlig vertauschten Seiten null Fehler.** `zutaten.py` 217, 479–481, 504 und `pruefung.py` 164–185, 327–332. Beim neuen Ortsbau bekommen die drei Farbkanäle ein viertes Band voller Nullen. Die Prüfung erwartet dort positives Infrarot. Probe mit dem isolierten Test, gerader Uferlinie und euklidischen Abständen aus SciPy. Von 512 × 512 Zellen prüft er die mittleren 256 × 256, je zur Hälfte Wasser und Land. Im Abstand 30 bis 70 m liegen beidseits je fünf Spalten, zusammen 2.560 Punkte. Grün überall 1.000, Infrarot im angeblichen Wasser 2.000 und an Land 500 ergeben −0,333 und +0,333. Alle Punkte widersprechen der Karte, Messwert 1,00 bei Grenze 0,12. Mit dem gespeicherten Nullband bleiben 0 gültige Punkte, Messwert 0,00.

`bergschatten.py` 308, 338, `uferrein.py` 94–102, 124–127 und `pflanzfelder.py` 318, 337 liefern das vierte Band nicht nach. Blaues Land und Höhenstufen sind eigene Tests. Ohne unabhängige Messung muss hier „ungeprüft“ stehen.

### 2 · Marrakesch mit dem Atlas am Horizont · an vielen Orten mit Bergen auf einer Seite · bestätigt

**Die Aufhellung der Gassen kann sich nach dem unbebauten Stadtrand richten.** `zutaten.py` 304–316, `regeln.py` 76–87, 157–167, 2294–2301, 2341–2348. Testort im Zentrum des Nahfelds, Mitte der weiten Ringe um 14 km nach Osten versetzt. Der richtige Index im 10-m-Feld ist 2.048 − 14.000 / 10 = 648. Die Hausdichte liegt aber im 2,5-m-Feld um den Nahpunkt. Spalte 648 liegt dort 3.500 m westlich. Korrekt wäre 2.048.

Je 240 × 240 Zellen mit mittlerer Dichte 0,02 dort und 0,30 am Ort geben der gemessenen Rückstrahlung Gewicht 0 statt 1. Bei Ausgangswert 0,05 und Zielwert 0,12 bleibt also 0,05. Ohne Versatz stimmt die Mitte. Der spätere Wandschein nutzt die bereits gesetzten Werte. Für den Ausschnitt müssen Ursprung und Schritt des Dichtefelds gelten.

### 3 · Todra-Schlucht · an vielen kahlen Hängen in Trockengebieten · bestätigt

**Derselbe Fels verliert seine Struktur, sobald das Umland die Sandregel einschaltet.** `regeln.py` 123–126, 362–366, `bauen.py` 278–289, 304, 310 und `welt3.isph` 228, 233, 277. Test im Landesinneren, Steppe, Klasse 60, gleichmäßiger 35°-Hang auch im 90-m-Fenster. Bei 34,9 % kahler Fläche in der Stichprobe bleibt er Fels, Stoff 2. Bei 35,1 % wird er Sand, Stoff 4. Die Steigung 0,7002 übertrifft tan(34°) = 0,6745, verfehlt aber 0,72. Erst oberhalb 35,75° greift die Rückstufung über die Nachbarschaft.

`regeln-trockene-orte.md` 15–18 verlangt oberhalb 34° Fels. Der Zeichner setzt den Felsanteil bei Sand auf null. Die erlaubte Glätte echter Dünen ist **so gewollt**. Die auf den ganzen Ort angewandte Leergrenze in `pruefung.py` 341–342 lässt dadurch auch 25 % zeichnungslose Fläche bei 60 % Grenze durch, sonst wären es 6 %. Den lokalen Hang vor dem Sandurteil prüfen.

### 4 · Zagora im Drâa-Tal · an vielen fein kartierten Baumreihen · bestätigt

**Mehr Kartenpunkte können eine ganze Allee löschen.** `regeln.py` 686–697, 1328–1355, 1404–1410. Gerade Reihe auf freiem Boden in der Wüstenzone, Bach weiter als 14 m entfernt, keine Einzelbäume oder gemessenen Kronen. Der Originalaufruf mit 9 m Abstand setzt zwischen 0 und 90 m zehn Dattelpalmen, von 4,5 bis 85,5 m. Dieselbe Linie mit einem Stützpunkt alle 3 m ergibt null. Die ersten 4,5 m werden auf jedem Einzelstück neu abgezählt. Erwartet bleiben zehn Bäume von 8 bis 13 m Höhe.

Die Längenprüfung sieht 90 m und lässt die Reihe zu. Die spätere Kollisionsprüfung kann nur entfernen. `ort.py` 163–185 und `pflanzen.py` 107–111 können unabhängige Kronen einbringen. `pruefung.py` 148–161 zählt keine fehlenden Reihen. Den Restabstand über die Eckpunkte mitnehmen.

### 5 · Lofoten · an vielen offenen Schneeküsten · bestätigt

**Brandung löscht den Schneebelag auch im Gebirge.** `regeln.py` 265–276, 310–321, `bauen.py` 185–187, 270–277, 291, 296, 315, `rendern.py` 34, `welt3.isph` 207–209, 283. Großes ebenes Landstück der Klasse 70 mit drei Farbwerten von je 0,20. Die Schneeformel ergibt 0,90, die Glättung einer konstanten Fläche ebenfalls 0,90. Kommt eine offene Küste mit Brandung 2 hinzu, schreibt die Brandung auf Land 0. Auch der Nahbereich übernimmt 0. Ohne Brandung blieben rund 0,90.

Der Zeichner setzt den gemeinsam genutzten Wert bei Brandung nochmals auf null. Helle Grundfarbe kann bleiben, der eigene Schneeauftrag entfällt. Der in `handeinstellungen.md` 23 beschriebene Messwert soll an Land unabhängig vom Meer gelten. Den Kanal nur auf Wasser umdeuten.

### 6 · Ouarzazate · an einer Handvoll Orte mit heißer Steppe und feinem Luftbild · bestätigt

**Rötliche Erde wird wie trockenes Gras am Riffelberg gefärbt.** `klima.py` 64–77, `feinbild.py` 255–268, 330, 365–376, `welt3.isph` 231, 236. Testklima BSh, kältester Monat 10 °C, Winterregenanteil 50 %. Das ergibt Steppe. Bei aktivem Fotoboden, offener ebener Fläche und linearem RGB (0,24 / 0,12 / 0,06) am Eingang der Stoffwahl sind Grün/Rot und Blau/Grün beide 0,5. Stein und grünes Gras erhalten Gewicht 0. Die 82-%-Mischung mit trockenem Gras liefert vor der gemeinsamen Helligkeit (0,1600 / 0,1623 / 0,0741). Rot/Grün kippt von 2,00 auf 0,986.

`regeln-aus-den-zehn-orten.md` 164 begrenzt diese Färbung auf kühle und gemäßigte Gegenden. Die Funktion nimmt jede Steppe. In der Wüstenzone bleibt der Quotient 2,00. Der spätere Helligkeitsfaktor 0,74 ändert ihn nicht. Ob ein geeignetes Luftbild vorliegt, ist offen. Heiße Steppe nach Temperatur trennen.

### 7 · Agadir · an einer Handvoll Orte mit lückenhaftem Luftbild · bestätigt

**Wo das Foto fehlt, kann auch die gezeichnete Straße verschwinden.** `feinbild.py` 20, 59–68, 242–259, 375–389, `ort.py` 200–212, `rendern.py` 158–160. Test mit 60 % Deckung links, rechts eine Lücke, Hausdichte 0,10, Fotoboden eingeschaltet. Ein zentriertes Bild deckt nominell 4.096 × 0,4 = 1.638,4 m ab. Auf der 8.192er Wegemaske werden ab Index 3.288 für 1.614 Zellen je Achse die Wegbits gelöscht. Eine 300 m lange Straße von x = +300 bis +600 m bei y = 0 liegt vollständig in der Lücke. Alle 300 Meterzellen verlieren Bit 2, das Fotogewicht dort ist ebenfalls null. Erwartet sind 300 erhaltene Zellen.

Bei weniger als halber Abdeckung wird die Quelle verworfen. Hier besteht sie. Nach der Löschung wird die Zeichnermaske neu gepackt. Das Zurücksetzen der Python-Maske ändert diesen Speicher nicht mehr. Die grobe Farbkarte kann noch eine Spur enthalten. Nur tatsächlich bildgedeckte Straßen ausblenden.

### 8 · Hoher Atlas bei Imlil · nur, wenn mehreres zusammentrifft · bestätigt

**Eine reine Farblücke kann gültiges Relief beseitigen.** `zutaten.py` 398–414, 430–446, 509–521. Im Nahfeld 80 × 80 Zellen zu 2,5 m, Höhe im Inneren 1.200 m, nach außen auf 1.000 m fallend, umliegendes Land konstant 1.000 m. Nur der rote Kanal fehlt in diesem Quadrat. Alle 6.400 Höhen erhalten dieselbe Fehlmarke. Die Füllung verwirft sie. Weil jeder verbliebene Nachbar 1.000 m hoch ist, gilt in jeder Glättungsstufe Zähler = 1.000 × Gewicht. Im Zentrum kommen 1.000 statt 1.200 m an. Mit vollständiger Farbe bleibt die Kuppe.

Für die Probe fehlen optionale Zusatzhöhen, Laserdaten und ein eigens markierter Gipfel. `bauen.py` 303 übernimmt die Nahhöhe auf Land. `gelaende.py` 93–100 überträgt sie sogar auf den 10-m-Ring. `pruefung.py` 57–68 sieht gültige Zahlen. Fehlstellen für Farbe und Höhe getrennt füllen.

### 9 · Aït-Ben-Haddou, Oued vor dem Ksar · nur, wenn mehreres zusammentrifft · bestätigt

Ein helles, trockenes Kiesbett wird gerade dann zu Wasser, wenn es schmal ist. `ufer.py` 3–4, 253–259, 268–286, 296–306, 387–389, 501–510. Probe direkt am 10-m-Raster der Umrissnummern. Ein Rechteck aus 2 × 80 Zellen in sonst leerer Karte, Satellitenklasse 60, Helligkeit 0,20, kein Eintrag für zeitweiliges Wasser und keine präzisere Uferaufnahme. Nur Zellen mit vier gleichen Nachbarn zählen. Es bleiben 0 Innenzellen, 0 Wasser- und 0 Dunkeltreffer. Weil 0 kleiner als 6 ist, gilt der ganze Umriss als nass. Bei 3 × 80 Zellen bleiben 78 Innenzellen und die Entscheidung kehrt sich bei gleicher Farbe zu trocken um. Ein 800 m langes Bett mit diesen Rastermaßen kann so über die ganze Länge spiegeln.

Ein ausdrücklicher Eintrag als zeitweise trocken scheidet schon in Zeile 255 aus. Eine vorhandene Uferaufnahme kann den Umriss ersetzen (287–291). Der spätere Helligkeitsfilter gilt nur außerhalb angenommener Umrisse. Die Glättung schützt sogar schmale Rinnsale (598–599). `pruefung.py` 173–180 überspringt ein einzelnes solches Gewässer bereits wegen zu geringer Wasserfläche. Bei zu wenigen Innenpunkten die Farbe unter dem feineren Umriss prüfen und „keine Evidenz“ als eigenen Fall behandeln.

### 10 · Dadès-Tal · nur, wenn mehreres zusammentrifft · bestätigt

Ein Flussarm mit eigener Fläche, aber ohne eigene Mittellinie, kann den Spiegel eines anderen Tals bekommen. `ufer.py` 330, 348–377, 381–385, 519–532. Nachrechnung ab der ermittelten Flusslinie mit der verwendeten SciPy-Nachbarsuche. Elf Punkte des ersten Gewässers bei x = 5 m, y = 5 bis 205 m in Schritten von 20 m, jeweils 1.020 m hoch und 20 m breit. Das abgetrennte zweite Gewässer hat 5 × 21 Zellen bei x = 305 bis 345 m, y = 5 bis 205 m in 10-m-Schritten. Lokaler Sollspiegel 1.000 m, Ufer 1.002 m. Die größte Entfernung zum gewählten Punkt beträgt 340,15 m. Damit gewinnen in allen 105 Zellen die fremden 1.020 m, denn die Suche lässt bis 1.500 m zu. Ohne die fremde Linie gibt dieselbe Rechnung 1.000 m. Das zweite Gewässer liegt 18 m über dem Umland, und direkt daneben wird das Ufer auf mindestens 1.020,25 m gezogen.

Die Glättung erhält einen konstanten Spiegel. Die Korrektur für Burano (`regeln-aus-den-zehn-orten.md` 263) braucht angrenzendes stilles Wasser, hier fehlt es. Mitten im Nahbereich greift kein Ringabgleich. `pruefung.py` 103–109 und 216–237 überspringt Wasser bei Landnähten und vergleicht den Spiegel nur zwischen Ringen. Vor der Entfernung die Zugehörigkeit zur verbundenen Wasserfläche prüfen, sonst den lokalen Sollwert verwenden.

### 11 · Erg Chebbi bei Merzouga · nur, wenn mehreres zusammentrifft · bestätigt

**Ein einziges fernes Haus reicht zum Abbruch.** `zutaten.py` 44, 533–543, `ort.py` 143–145, `bauen.py` 348, `bauplan.py` 12–17, `gelaende.py` 47, 55–59, 93, `flink.py` 155–158. Einziges Haus 10 × 10 m, Mitte 5.500 m östlich, liegt im 6.500-m-Lesebereich. Die Hausplätze reichen bis 4.096 × 2,5 / 2 − 40 = 5.080 m. Es bleibt kein Haus. Alle Abstandswerte bleiben 16 m und die Auswahl unter 0,5 m enthält null Werte. Der Aufruf der Perzentile 50 und 95 darauf ergab in NumPy einen IndexError.

Die leere Liste wird im schnellen Rechenteil korrekt übersprungen. Erst die Statistik direkt danach bricht ab, noch vor der Selbstprüfung. Fehlt die Tabelle völlig, wird auch die Statistik übersprungen. Erwartet ist in beiden Fällen ein Ortsbau ohne Hausplätze.

### 12 · Skoura · nur, wenn mehreres zusammentrifft · bestätigt

**Bei lockerer Bebauung kann das Licht vor dem ersten Bild abbrechen.** `regeln.py` 157–180, 1598, 2341–2348, `ort.py` 216, 372, `zeichnen_reise.py` 31. Probe ab der geglätteten Hausdichte. 240 × 240 Landzellen mit Dichte 0,16 und nirgends mehr als 0,22. Die Lichtmischung verwendet (0,16 − 0,12) / 0,16 = 0,25 und damit Gewicht 0,15625. Sie fordert den gemessenen Ortston an. Nur 0 statt mindestens 4.000 Zellen taugen für dessen Messung. Die isolierten Funktionen liefern erst „keine weißen Häuser“, dann KeyError für `ort_hell`.

Auch ein vorheriger Aufruf der Weißprüfung hinterlegt bei dieser Dichte keinen Farbwert. Bei 0,12 ist das Gewicht null und der Zugriff entfällt. Bei fehlender Messung das bereits berechnete Umgebungslicht beibehalten.

## Prüfgrenze und Lesestand

Alle 32 in Teil 1 genannten Python-Dateien vollständig gelesen. Ergänzend vollständig gelesen wurden unter anderem `bauplan.py`, `flink.py` und `pruefung.py`. Nur einschlägige Stellen geprüft in `rendern.py`, `welt3.isph`, `welt.ispc`, `neudaten.py`, `gitter.py`, `handeinstellungen.md` und `regeln-aus-den-zehn-orten.md`. Die übrigen Hilfs- und Versuchsdateien waren kein Vollständigkeitsziel. Kein vollständiger Film- oder Gerätetest. Die Farbwerte sind Zwischenwerte vor Beleuchtung und Ausgabe.
