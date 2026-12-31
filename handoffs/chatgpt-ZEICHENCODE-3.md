# Zeichencode 3 · Kamera, roter Faden, ganzer Film und Selbstprüfung

**Für den ersten iPhone-Film würde ich die Reise in lokalen Etappen rechnen und zunächst einen einzigen Übergang in voller Länge prüfen.** Bei 5 km Abstand passen beide Testhalte in den Nahbereich. Bei 200 km bekommen beide die Höhen am Kartenrand. Selbst bei nur einem Ort kann eine Mauer unmittelbar vor einem Foto die Landungsprüfung bestehen.

## Was belegt ist

Stand E30-105. Zwölf Fälle nach geschätzter Reichweite, innerhalb der Gruppen mit doppeltem Gewicht für Marokko. Die Ortsnamen sind Prüfziele. Alle Maße und Abläufe sind Testeingaben, keine Messungen auf der wirklichen Route. „Bestätigt“ bezeichnet den nachgerechneten Programmweg. Für die Beispiele wurden isolierte Originalfunktionen, synthetische Felder, Platzhalterdateien, NumPy, SciPy und geometrische Rechnungen verwendet. Kein Landschaftsabruf, keine Videokodierung, kein iPhone-Lauf.

**Was jeweils geprüft wird.** Der Reisefilm startet bei `ganzer_film.py` 61–66, 113–125, 153–184. Er verwendet `pruefe_film.py`. Der Einzelort prüft in `ort.py` 426–433 fünf Standbilder und den Anflug aus großer Höhe mit `pruefung.py`. Seine kurze Kamerafahrt und der optionale Nahflug haben andere Kurven. Ein grüner Ort sagt wenig über die Reise.

**Was im Paket fehlt.** Unter `ganz/` liegt nur die Anleitung. `vorbereiten.py` 9 und `pruefe_film.py` 19–20 importieren `film_regel.py`. `ganzer_film.py` 21, 83, 117, 125 benötigt auch `reise_weg.py`, `luftweg.py` und das dortige `lauf.py`. Ob diese Programme eine bestimmte Strecke vorab ablehnen oder anders planen, bleibt offen. Die folgenden Tests beginnen an den vorhandenen Schnittstellen.

### 1 · Marrakesch, Essaouira und Erg Chebbi · an fast jedem Ort bei weit auseinanderliegenden Halten · bestätigt

**Für die ganze Fahrt steht beim Zeichnen eine einzige feine Landschaft zur Verfügung.** `ganzer_film.py` 18–22, 61–66, 113–125, 153–165 ruft für alle Fotos zunächst den Aufbau um das Motiv und dann einmal um die Fahrt auf. `reiseort.py` 13–19, 36–50 rückt die Mitte und warnt ab einer Halbausdehnung über 4.920 m. Vom Mittelpunkt reichen die feinen Karten auf jeder Achse 5.120 m weit. `vorbereiten.py` 19–36 legt vorher ein Höhenfeld mit 4.096 Zellen zu 5 m je Achse an. Diese beiden Felder müssen in der Praxis nicht einmal dieselbe Mitte haben.

Nachrechnung mit `mitte` und `tempo.lade`, zwei Standorten symmetrisch in Ost-West-Richtung, Kameras 100 m darüber, beide Mitten im günstigsten Fall gleich. Alle Abstände sind Teststrecken, keine Entfernungsangaben zwischen den genannten Städten.

| Abstand | Halbe Weite | Platz bis zum feinen Rand pro Seite | Spalten der Höhenprobe | Ergebnis |
| --- | ---: | ---: | ---: | --- |
| 5 km, z. B. zwei Halte in Marrakesch | 2.500 m | +2.620 m | 1.548 und 2.548 | Beide passen. |
| 30 km über Meer, z. B. Straße von Gibraltar | 15.000 m | −9.880 m | 0 und 4.095 | Beide erhalten Randwerte. |
| 200 km, z. B. Stadt und Wüstenetappe | 100.000 m | −94.880 m | 0 und 4.095 | Dieselben Randwerte. |

Schon die Entscheidung zwischen Stadtflug und Landweg kann kippen. Im selben 30-km-Test landen die Halte in Spalte −952 und 5.048. `ganzer_film.py` 82–92, 113–117 sucht 80 Zellen nach beiden Seiten. Westlich reicht der Ausschnitt von 0 bis −872, in NumPy also über 3.224 Spalten. Östlich ist er leer. Ein einziger künstlicher Block von 300 Spalten über alle 160 Prüfzeilen in der Kartenmitte mit Häusern über 12 m Höhe ergibt im Westen 300/3.224 = 9,31 %, im Osten keinen Messwert. Damit erreicht einer von zwei Halten 8 %. Das genügt für den Stadtflug, obwohl an beiden Testhalten kein Haus steht. Bei 200 km bleiben beide Ausschnitte leer.

Mit 100 m am Westrand und 700 m am Ostrand liefert die Höhenabfrage in beiden langen Fällen 100 und 700 m. Ein Punkt 100 km westlich wird wie einer 10.237,5 m westlich behandelt. `tempo.py` 11–20 begrenzt die Indizes, `reisefaden.py` 439–458 wiederholt den Rand bei den Bodenabfragen. Vorgegebene Weg-Höhen können die Grundhöhe des Fadens retten. Die Herkunft der abgefragten Randhöhen bleibt gleich. Die Filmstücke aus `stuecke.py` 11–30 teilen nur die Zeit. `ganzer_film.py` 118–121 entfernt eine eventuell mitgelieferte Kartenliste. Das zweite Nahfenster in `gebiete.py` 12–13 ist für einen fest benannten Beispielort angelegt. Die Einzelortprüfung in `ort.py` 432–433 findet hier keine Anwendung. In den Zeilen 410–411 endet die erste Phase vorher. `zeichnen_reise.py` 27–33 baut die Filmwelt direkt. Jede Etappe braucht einen eigenen Nahbereich und einen geprüften Übergang. Fehlt die Abdeckung, sollte der Lauf vor dem Zeichnen anhalten. Ob die fehlende Wegsuche überhaupt bis zu diesem Schritt kommt, ist offen.

### 2 · Fès, Landung an einer Gassenwand · an fast jedem Ort mit passgenauem Foto · bestätigt

**Die Hindernisprüfung sieht bei einem 42°-Blick fast 175,5°.** `reisefilm.py` 16–38, 41–59 liefert die Brennweite in Bildbreiten. Beim Zeichnen multipliziert `filmen.py` 198–206, 266–268, 292–295 mit der Pixelbreite und wendet den Linsenhub an. Die Landungsprobe in `zeichnen_reise.py` 42–51 reicht die Kamera unverändert an `filmen.py` 170–179 weiter. Auch `rendern.py` 99–106 skaliert sie nicht. `welt3.isph` 180–188 teilt den Abstand von der Bildmitte direkt durch die übergebene Brennweite.

**Nachrechnung für beide Messzeitpunkte.** Waagerechter Blick aus 2 m Höhe, ebener Boden, freie Umgebung bis auf eine mittige 10 m breite, 11 m hohe Wand in 10 m Entfernung. Foto 4.000 × 3.000, Fotobrennweite 5.200 Pixel, Breitenanteil 0,88, Zeiten 1 / 2 / 5 / 6 s. Bei 66 × 144 Prüfpixeln muss aus 1,3 die Brennweite 85,8 werden. Der horizontale Winkel ist zweimal der Arkustangens von 33 geteilt durch die jeweilige Brennweite. Der Hub beträgt bei Sekunde 1 und 2 nach `kamera_K.py` 16–21 und der Hubkurve 0,199 und 0,304. Die Prüfung verwendet in der Strahlrichtung beide Male 0.

Für die 66 × 50 Pixelmitten der Zeilen 36 bis 85 jeweils waagerechten und senkrechten Abstand zur Bildmitte durch die Brennweite teilen, senkrecht den Hub addieren. Das gibt die seitliche und die aufwärts gerichtete Steigung. In 10 m Entfernung trifft die richtige Kamera mit allen 3.300 Strahlen die Wand, weitester Treffer unter 12,9 m. Die Prüfkamera trifft zweimal die Wand und 778-mal den Boden innerhalb von 15 m. Sie meldet **0,24 statt 1,00**. Die Rechnung nutzt die Originalumrechnung und analytische Strahlschnitte an den Pixelmitten. Selbst mit versetzten Abtastpunkten können bei der falschen Kamera höchstens die 14 unteren Reihen den Boden und nur wenige weitere Strahlen die Wand erreichen.

`pruefe_film.py` 85–88, 100–104 stoppt erst über 0,50. Eine strukturierte Mauer kann die getrennte Leerprüfung bestehen. Die Zusatzprüfung für Kotor aus `regeln-aus-den-zehn-orten.md` 275 braucht exakt dieselbe Projektion wie das gezeichnete Bild. Ein 15-m-Test mit der richtigen Kamera würde hier stoppen.

### 3 · Fès, Ankunft an einem Foto · an fast jedem Ort als Prüflücke · bestätigt

**„Faden da“ kann auch bei vollständig unsichtbarem Faden grün sein.** `pruefe_film.py` 53–78 vergleicht den Platz mit der Positionsreihe P. `reisefaden.py` 450–452, 494–499, 509–518, 525–528 liest beim Zeichnen die getrennten Angaben zu Fortschritt und Deckkraft. Probe mit 151 Zeitpunkten bei 30 Hz, geradem Weg, einem Rahmenfoto am Anfang des Wegs bei Sekunde 1, P dort, keine Drehung, alle Spitzenpaare auf (0, 0). Die Bahnprüfung nach der Kotor-Regel aus `regeln-aus-geminis-urteil.md` 10 meldet 0 m, 0° und 0 Mängel. Die Zeichenfunktion erhält Index −1 und kehrt zurück, ehe sie einen Strich zeichnet. Gegenprobe mit P um 81 m verschoben ergibt einen Mangel. Für die isolierte Bahnprüfung diente die mitgelieferte Ortsumrechnung aus `reisefaden.py` 34–46 anstelle des fehlenden Kameramoduls.

Auch bei stimmigen Daten kann der Kopf verdeckt sein. In `reisefaden.py` 238–252, 324–326, 415 ergibt sich bei 1.000 m bis zum Faden und 900 m bis zur Wand Sichtbarkeit 0, bei 950 m rund 0,73 und bei 975 m 1. Die Verdeckung hinter Gelände ist **so gewollt**. Die Vorgabe in `ganz/LIESMICH.md` 15 verlangt zugleich einen sichtbaren Kopf. Die Probebilder in `zeichnen_reise.py` 34–51 entstehen vor dem Auflegen des Fadens. Im fertigen Film sollte die Spitze über die Zeit verfolgt werden, mit erlaubten Pausen am Foto. Der Gegenversuch belegt die Prüflücke, keine vom fehlenden Planer erzeugte Fehlfahrt.

### 4 · Chefchaouen, Anflug auf die Altstadt · an fast jedem Ort beim Einzelorttest · bestätigt

**Selbst 100 % Verdeckung können diesen Test nicht auf Rot stellen.** `regeln.py` 2426–2447, 2488–2512 liefert einen Anteil. `pruefung.py` 25–30, 349–352 vergleicht ihn mit sechs Schritten. Der größte mögliche Anteil ist 1.

Probe mit der regulären Flugkurve aus `flug.py` 4–10, Endentfernung 1.000 m, 16,5° Höhe, Ziel im Ursprung, 60 Zielpunkte von x = −15 bis +15 m. Als Test für die Messung sind die Tiefenbilder konstant 500 m, die zwei Blicknoten pro Richtung jeweils 4. Von 100 Zeitpunkten bleiben 60 innerhalb der 9-km-Grenze. Bei 1.000 m müsste die Tiefe bereits über 935 m liegen. Der Test meldet an allen 60 Zeitpunkten Verdeckung. Ergebnis 60/60 = **1,00**, Grenze **6,00**, rot **nein**. Auch beide Flugrichtungen erhalten noch 4 + 4 − 4 = 4 Punkte. Ein Kontrollbild mit allen Punkten außerhalb des Ausschnitts zählt sogar null Verdeckungen, weil mindestens sechs Punkte im Bild liegen müssen.

Der Entfernungsfilter für den Riffelberg in `regeln-aus-den-zehn-orten.md` 171 ist **so gewollt**. Die beiden Standbilder in `pruefung.py` 347–348 prüfen andere Zeitpunkte. Bei einer Grenze von sechs Schritten muss 60 mit 6 verglichen werden. Fehlende Sichtproben gesondert ausweisen. Das Urteil hier betrifft den einzelnen Prüfwert.

### 5 · Marrakesch, erneuter Start nach Rot · an fast jedem Ort bei Wiederanlauf · bestätigt

**Ein abgelehnter Flug gilt beim zweiten Aufruf als erledigt.** In `ganzer_film.py` 127–147, 167–169 werden Film und Bogen vor dem Prüfergebnis geschrieben. `zeichnen_reise.py` 41–51 schreibt den Bogen sogar vor den Landungswerten. `ganzer_film.py` 200–223 prüft beim Fortsetzen nur Alter und Vorhandensein der Ergebnisse. Der Prüfstatus fehlt.

Nachrechnung mit der Original-Schrittfolge bis zur Probe und leeren Platzhalterdateien, jeweils eine Sekunde jünger als der Vorgänger. Bei 1,00 Anteil unter 15 m lehnt `pruefe_film.py` 100–118 die Landung ab, Grenze 0,50. Trotz hinterlegter Mängel überspringt der nächste Lauf Tempo und Probe und meldet beide als vorhanden. Im normalen Lauf folgt nun das Zeichnen. Der Stempel aus `stempel.py` 20–31 greift erst innerhalb aufgerufener Schritte. Beim Neustart muss die Ablehnung gelten, bis ein passendes positives Prüfergebnis vorliegt. Das betrifft auch eine misslungene Bahnprüfung bei schon geschriebener Filmdatei.

### 6 · Marokko-Rundreise · an fast jedem Ort ab 10.001 Bildern · bestätigt

**Nach 5 Minuten und 33⅓ Sekunden bei 30 Bildern/s fehlt das nächste Bild für den Faden.** `filmen.py` 255–257, 278–282 schreibt vier oder mehr Ziffern. `reisefaden.py` 893–896 erkennt ausschließlich vier. Probe mit den Dateinummern 9.998, 9.999, 10.000 und 10.001. Der größte erkannte Index ist 9.999, die exklusive Grenze 10.000. Ein letzter Abschnitt von 9.900 bis vor 10.002 erhält damit 100 von 102 Bildern. **Schon abgefangen** ist das lautlose Kürzen im normalen Erstlauf. `nebenher.py` 14–22 sieht alle Dateien und bricht beim Vergleich 100 gegen 102 ab. `ganzer_film.py` 179–184 hält an. Erwartet sind 102 Bilder und der geplante Schluss. Die zusätzlichen 1,5 s Standzeit entstehen erst beim Kodieren und zählen für diese Grenze nicht.

### 7 · Tanger und Tarifa · an einer Handvoll Orte mit mehreren Wegen · bestätigt für den zweiten aktiven Wegeintrag

**Sobald der zweite Weg die Feder übernimmt, kann das Zeichnen abbrechen.** `reisefaden.py` 452–476 erzeugt je Weg ein Wörterbuch mit einem NumPy-Feld an erster Stelle. Z. 494–499, 525–551 und 597–598 übergeben den vordersten aktiven Weg. In Z. 615 prüft Python zunächst die Gleichheit des zweiten Wörterbuchs mit dem ersten. Der anschließende Vergleich über die Identität käme zum richtigen Ergebnis, wird aber nicht mehr erreicht.

Nachgerechnet am Aufruf von `Faden.malen` mit zwei geraden Wegen von je 1.000,5 m über ebenem Grund, Vorgabehöhe 1 m. Die Bodenabfrage lieferte als Ersatz für OpenCV konstant null, die Rechenfunktionen liefen ohne JIT. Bei 4 m Schritt entstehen 251 Punkte und 10 Glättungsstufen einschließlich Ausgangslage. Bei Sekunde 14,6, Anteilen 1 und 0,46 sowie Deckkraft 1 wählt `stand` Index 1. Der Aufruf von `_feder` mit dem zweiten Eintrag scheitert am mehrdeutigen Wahrheitswert der beiden Felder der Form (10, 251, 3). Mit nur dem ersten Eintrag zeichnet dieselbe Funktion regulär. Bei 251 und 252 Punkten scheitert bereits der Formenvergleich. Der Aufrufer kennt den richtigen Index 1 bereits. Die Bahnprüfung verbindet die Wege für ihre Messung zu einer Linie und zeichnet keine Feder. Zwei Fotos allein lösen das nicht aus. Ob eine Überfahrt als ein Weg oder als mehrere ankommt, ist offen.

### 8 · Erg Chebbi bei Merzouga · an einer Handvoll Orte mit baumfreier Flugstrecke · bestätigt

**Kein Baum in der Nähe kann den gesamten Film stoppen.** `ort.py` 162–184 und `rendern.py` 212–213 hinterlegen die Baumliste. `zeichnen_reise.py` 27–30 ruft vor dem ersten Bild `reisefilm.py` 62–77 und 103–118 auf. Probe mit 36 Kamerapositionen bei x = y = 0, einem Rahmenfoto und einem einzigen Baum bei (500, 500) m. Die sechs abgefragten Positionen lassen im Suchkasten von ±20 m keinen Baum übrig. NumPy kann null Treffer nicht in die Form (0, unbekannt) umformen und wirft einen `ValueError`. Das gleiche Ergebnis liefert eine vorhandene leere Baumliste. Ein einzelner Baum am Standort ergibt dagegen regulär einen entfernten Baum. Erwartet wird ein Weiterlauf mit null entfernten Bäumen. Eine ganz fehlende Baumliste ist bereits abgefangen. Ein leeres Suchergebnis bleibt unbehandelt, die Bildprüfung läuft erst danach.

### 9 · Hoher Atlas, Toubkal · an einer Handvoll Orte oberhalb von 4.000 m · bestätigt für die Höhenkarte

**Der Prüfer kann eine Kamera im Berg für frei halten.** `vorbereiten.py` 30–36 begrenzt Boden und Hindernisse nach Multiplikation mit 8 auf 32.000. Auf einer künstlichen flachen Kuppe mit 4.150 m werden aus 33.200 genau 32.000 und beim Lesen 4.000 m. Eine Kamera auf 4.060 m meldet in `tempo.py` 11–20, 43 bei Stillstand +60 m statt −90 m. Auch `anflug_wahl.py` 14–21, 43–55 sähe mit 60 m den Abstand über seiner Grenze von 25 m. Die Zeichnung übernimmt Höhen als Gleitkommazahlen (`bauen.py` 303, `rendern.py` 29–32). Planung, Prüfung und Bild brauchen dieselbe ungekappte Höhe.

`tempo.py` 59 prüft nur Bewegung. `zeichnen_reise.py` 37–49 prüft das Bild alle zwei Sekunden und Hindernisse an zwei Zeitpunkten genauer Fotos. Das kann eine verdeckte Landung noch aufhalten. Die 60-m-Regel in `nahflug.py` 14, 47–66 betrifft den kurzen Ortsflug. Die für Kotor korrigierte Rasterweite (`regeln-aus-den-zehn-orten.md` 276) ändert den Höhenbereich nicht. Die konkrete Kollision auf einer automatisch gewählten Route ist offen.

### 10 · Essaouira, tiefer Flug über die Promenade · nur, wenn mehreres zusammentrifft · bestätigt für die Tempoprüfung

**Der Boden kann fast dreimal so schnell durchs Bild ziehen wie gemeldet.** Originalrechnung aus `tempo.py` 23–45, 54–59 mit ebenem Boden auf 0,5 m, Kamera auf 3,5 m, waagerechtem Blick, Brennweite eine Bildbreite, 6 m/s quer, kein Foto, 2,1 s. Der erste geprüfte Abstand ist 15 m. Der größte gemeldete Median unten beträgt 50,34 % der Bildbreite/s, das Mittel ebenfalls 50,34 %. `ruhig.py` 11–23, 32–36 dehnt bei Ziel 72 mit Faktor 1,00.

Die sechs Messreihen liegen 0,18 bis 0,46 Bildhöhen unter der Mitte. Bei 2.868 / 1.320 Höhe je Breite beträgt der mittlere Abstand 0,69527 Bildbreiten. Der Boden liegt in Blickrichtung dort bereits 3 / 0,69527 = 4,315 m entfernt. Die exakten Geschwindigkeiten der beiden mittleren Reihen ergeben 126,89 und 151,22 %, im Median **139,05 %/s**. Damit wären beide Grenzen 80 und 60 gerissen (`stadtregeln.md` 61). Die Prüfung muss die ersten 15 m einschließen. Ob der Wegplaner eine solche Querfahrt überhaupt ansetzt, bleibt offen.

### 11 · Casablanca, Kamerafahrt über die Dächer · nur, wenn mehreres zusammentrifft · bestätigt

**Zwischen den acht geprüften Stellen kann die Kamera durch ein Haus fahren.** Gemeint ist die sieben Sekunden lange Fahrt aus `blickkarte.py` 413–459 im Einzelortfilm. Prüfziel (0 / 0 / 0), Endkamera (0 / 1.000 / 30), Richtung 0°, Brennweite 1,3 Bildbreiten. Ein Kandidat beginnt bei (−338,095 / 725,046 / 18). Genau in der Mitte steht ein 50 m hoher Bau bei (−169,047 / 862,523). Auf ebener Fläche mit 20 m Umrissradius verfehlt jede der acht Proben im Abstand von einer Sekunde das Zentrum um mindestens 43,63 m. Bei Sekunde 3,5 liegt die Kamera auf 24 m. Das sind 26 m unter dem Dach. Im Testumriss liegen bei 30 Bildern/s die Bilder 99 bis 111, also **13 Bilder im Hindernis**.

**Gegenprobe gegen die Auswahl eines besseren Wegs.** Den Test im 5-m-Raster für alle Kandidaten wiederholt. Es gibt zwölf horizontale Wege aus drei Radien (800, 1.030, 1.350 m) und vier Richtungen (±6,25°, ±25°), jeweils mit vier Starthöhen. Für jeden Weg die Zellen mit Mittelpunkt höchstens 7,5 m von seiner Streckenmitte entfernt auf 50 m setzen. Der nächste an einer Prüfzeit abgefragte Zellmittelpunkt liegt 11,45 m von der nächsten dieser Mitten entfernt. Alle 48 Varianten passieren die Höhenprüfung. Jede erreicht bei Bild 105 ihre eigene Mitte mit 24 bis 30 m Höhe. Für den isolierten Funktionslauf wurden gleiche Bildnoten vorgegeben. Welche Note gewinnt, ändert an der zweiten Probe nichts.

`ort.py` 426–433, 437–442 übergibt der Selbstprüfung den gesonderten Anflug. Die 60-m-Regel in `nahflug.py` 14, 47–66 schützt einen dritten Weg. Vor dem Zeichnen die ausgewählte Kurve selbst mit den Hindernissen schneiden, mindestens einmal je Bild und dichter bei großen Schritten.

### 12 · Marrakesch, Atlas, Wüste · nur, wenn mehreres zusammentrifft · bestätigt

**Nach einem abgebrochenen Abschnitt kann der Mittelteil fehlen.** Bei einem Abbruch nach Setzen der Arbeitsmarke in `nebenher.py` 18–22 bleibt sie liegen. Mit demselben Stempel entfernt `stempel.py` 20–31 nichts. Test mit Schnitten 0, 300, 600, 900, fertigen Teilen 00 und 02 und nur der Arbeitsmarke für 01. Der Helfer meldet in Z. 11–13 und 25 „ALLE FERTIG“. Die Halbierung in `stuecke.py` 57–60 überspringt die fehlende Datei. Die Auswahl in `stuecke.py` 89–108 findet 00 und 02. Zusammen ergeben sie 600 statt 900 geplanter Bilder, also 10 s Verlust bei 30 Bildern/s vor Schlusszugabe. Die Dateiauswahl wurde mit Platzhaltern nachgerechnet, ohne Videokodierung. `seite.py` 32–33 und 48–49 prüft Größe und zählt Bilder, ohne gegen den Schnittplan zu vergleichen. Den fehlenden Abschnitt neu ansetzen und vor der Freigabe die Folge gegen den Schnittplan prüfen.

## Gegenproben und Grenzen

- **Schon abgefangen.** Erhält der Landungsprüfer den richtigen Wert 1,00, stoppt er zuverlässig im Erstlauf. Die normalen Proben im Abstand von zwei Sekunden sehen bei 30 Bildern/s die Bilder 0 und 60. Eine Störung nur in den Bildern 15 bis 44 dauert eine ganze Sekunde und fehlt auf dem Bogen.
- **So gewollt.** Stimmen die Koordinatensysteme überein, verschiebt `reisefilm.py` 16–27 Kamera und Fotostellen gemeinsam. Der Faden wird im ursprünglichen System mit der ursprünglichen Kamera projiziert (`reisefaden.py` 864–871). Für Kamera x = 200 m, Punkt x = 500 m und Verschiebung −100 m bleibt der Abstand 300 m. Allein der Versatz beweist keinen Sprung.
- **Unklar.** Wählt die neue Mitte eine andere UTM-Zone, stoppt die Gleichheitsprüfung in `reiseort.py` 40–44. Bei positiven Breiten und zwei angenommenen Ringmitten mit Längen −6,001° und −5,999° liefert `gebiete.py` 15–21 die Kennungen 32629 und 32630. Der Stopp verhindert eine falsche reine Verschiebung. Ob das an einer konkreten marokkanischen Etappe vorkommt, ist offen.
- **Unklar.** Eine Fahrt über das Meer kann ein einzelner Weg sein. Die Aufteilung entscheidet, ob Fall 7 eintritt. Es gibt keinen Beleg dafür, dass jeder Ortswechsel springt oder eine bestimmte Etappe minutenlang leer bleibt.
- **Lesestand.** Alle 19 ausdrücklich genannten Module und alle 36 Dateien unter `reise/` einschließlich `filmseite/` vollständig gelesen. Zusätzlich vollständig gelesen wurden unter anderem `reisefilm.py`, `kamera_K.py`, `film_cpu.cpp`, `fotoblick.py`, `ort.py` und `regeln.py`. Nur einschlägige Stellen herangezogen in `flug.py`, `gebiete.py`, `rendern.py`, `welt3.isph` und den Regelpapieren. Die oben genannten fehlenden Programme konnten nicht geprüft werden.

## Mein Urteil

### Schulnote in fünf Sätzen

**Ich gebe dem Zeichenprogramm für den unbeaufsichtigten Reisefilm eine 4 (ausreichend).** Die Landschaft entsteht aus erstaunlich vielen echten Beobachtungen, und die Suche nach Blick und Licht ist eine Stärke. Für Marokko wiegt doppelt, dass ein zweiter Weg, eine baumfreie Etappe oder ein locker bebauter Halt den Lauf beenden können. Am schwersten wiegt für mich die Landungsprüfung, weil sie eine Wand vor dem Foto mit der falschen Kamera misst und Entwarnung geben kann. Vor einer Vorführung würde ich deshalb einen vollständigen Ortswechsel mit den echten Fotos auf dem iPhone verlangen.

### Was genau so bleiben sollte

Die Kamera darf den besten Blick suchen, auch wenn der Fotograf ein paar Schritte daneben stand. Erst viele Richtungen und Sonnenstände günstig vergleichen, dann die besten am gezeichneten Ort nachmessen, das ist gut angelegter Rechenaufwand. Besonders wertvoll finde ich die Unterscheidung zwischen einer belegten Fotoposition und einem Foto im Rahmen. Sie lässt dem Zuschauer erkennen, wie genau sich seine Erinnerung und die gezeichnete Landschaft decken. Auch die Begründungen mit Ort, Zahlen und Gegenbeispiel würde ich behalten.

### Hält eine Regel je Fehler für die ganze Welt?

**Als Sammlung von Testfällen ja. Als immer längere Folge von Eingriffen nein.** Ein Schalter für Brandung nimmt dem Berg seinen Schnee. Eine Mittelmeerregel wählt bei fehlender Messung Ziegel. Zwei Altstadtregeln treffen erst die richtige und anschließend die falsche Entscheidung über dieselben 25 Dächer. Ein neuer Ort kann alle drei Voraussetzungen verbinden.

Ich würde die Zuständigkeit an drei Stellen zusammenführen. Erstens führt jede Landschaft pro Fläche getrennt, welche Höhe, Farbe und Nutzung gemessen wurden und wo Werte fehlen. Zweitens bekommt jedes Haus eine gemeinsame Entscheidung über Nutzung, Form und Höhe. Das ausdrücklich eingetragene Minarett behält seine Bedeutung auch neben einem religiösen Gebäude. Drittens verwenden Planung, Zeichnung und Prüfung dieselbe Kamera und dieselben Koordinaten. Streichen würde ich doppelte Vermutungen über bereits bekannte Gebäudearten und jede Freigabe, die aus einer fehlenden Messung null Fehler macht.

### Was dem Film am meisten bringt

Aufwand und Änderungsrisiko sind meine Schätzung. Klein bedeutet eine örtlich begrenzte Änderung mit Gegenprobe. Mittel betrifft mehrere Funktionen. Groß verändert die Aufteilung oder das Datenmodell des Films.

| Rang | Änderung und sichtbares Ziel | Aufwand | Risiko |
| ---: | --- | --- | --- |
| 1 | Pro Etappe eine passende Landschaft wählen. Beim Wechsel bleiben Faden, Höhe und Blickrichtung am selben Punkt. | groß | hoch |
| 2 | Der Landungsprobe die Kamera des Filmbilds geben. Eine Wand vor dem Foto muss sie stoppen. | klein | gering |
| 3 | Den schon bekannten Wegindex an die Feder weiterreichen und leere Baumtreffer zulassen. Küste und Wüste laufen bis zum Ende. | klein | gering |
| 4 | Einen Abschnitt erst mit positiver Prüfung und vollständiger Bildfolge abschließen. Nach Abbruch fehlt keine Sekunde. | mittel | mittel |
| 5 | Im fertig zusammengesetzten Bild verfolgen, wie lange die Fadenspitze fehlt. Die Kamera vor längeren Verdeckungen nachführen. | mittel | mittel |
| 6 | Tatsächliche Kamerabahn gegen ungekappte Höhen, Häuser und Kronen prüfen. Auch den Vordergrund unter 15 m für das Tempo messen. | mittel | mittel |
| 7 | Die bekannten Nutzungen und bewohnten Grundrisse vor der Wahl von Türmen, Fenstern und Ruinen schützen. | mittel | mittel |
| 8 | Bei fehlendem Infrarot, Dachton oder Ortston die Messlücke ausweisen und den letzten belastbaren Wert behalten, sofern vorhanden. | mittel | gering |
| 9 | Nasse und trockene Flussbetten mit dem örtlichen Ufer abgleichen. Nur verbundene Wasserflächen dürfen sich einen Spiegel teilen. | mittel | mittel |
| 10 | Die kleinen Gegenproben aus allen drei Berichten bei jeder Änderung wiederholen, dazu kurze bewegte Ausschnitte mit denselben Kameras vergleichen. | mittel | gering |

### Die fünf Sichtproben vor dem ersten Marokkofilm auf dem iPhone

1. **Ortswechsel von der Küste ins Landesinnere.** Je fünf Sekunden vor und nach dem Wechsel in Echtzeit laufen lassen. Der Faden muss am letzten Halt anschließen, die Landschaft ihre feinen Häuser zurückbekommen, die Bewegung ohne Seitensprung weitergehen. Danach denselben Abschnitt nach einem unterbrochenen Lauf vergleichen.
2. **Essaouira.** Über Hafenmauer und Strand auf ein Foto zufliegen. Stimmen Wasserkante und Plattformen, bleibt die Spitze vor dem Foto erkennbar, und landet der Blick frei von Mauer und Krone?
3. **Marrakesch oder Fès.** Im flachen Vorbeiflug die Silhouette eines Minaretts, die Fenster des Gebetssaals und die Dächer beider Straßenseiten mit dem Reisefoto vergleichen. Anschließend die Landung in der Gasse einzeln durchgehen.
4. **Hoher Atlas bis Aït-Ben-Haddou.** Auf dem Kamm den kleinsten Kameraabstand einblenden. Beim Abstieg auf angeschnittene Dächer, unvermittelt glatte Felswände, spiegelndes Kiesbett und fehlende Dächer im bewohnten Ksar achten.
5. **Drâa-Tal bis Erg Chebbi und Abspann.** Eine Palmenreihe bis in die baumfreie Etappe verfolgen. Den fertigen Film bis zum letzten Foto und allen Halten im Rückblick ansehen. Bei mehr als 5 Minuten und 33 Sekunden besonders den Übergang von Bild 9.999 zu 10.000 und die tatsächliche Gesamtlänge prüfen.
