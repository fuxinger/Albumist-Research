# Zeichenprogramm · Gesamtprüfung vom 1. Januar 2027

**Vor dem nächsten Film würde ich die Korrekturen 01 bis 05 zuerst prüfen.** Ein abgebrochener Export kann dauerhaft warten. Beim Ersetzen eines Fotos kann der Export das alte Bild behalten. Ein Ort mit vollständigen Höhen und Farben kann ohne Häuser und Straßen durch die Abdeckungsprüfung kommen. Beim Bergsee genügte eine Höhenlücke von 0,0244 % des Rasters, um den gesamten See aus der Wasserklasse zu entfernen. Beim Rückflug konnte ein Baum in der Kamerabahn bleiben.

**18 Korrekturvorschläge mit 19 gezielten Tests.** Die beiden Fälle in 13 betreffen dieselbe Luftbilddatei. Zwei separate Zusatzpatches betreffen nur bereits vorhandene Tests. Das Paket ist zur unabhängigen Prüfung bestimmt. Keiner dieser Vorschläge ist hier in den produktiven Zeichner übernommen worden.

Geprüft wurde der Stand `6e1d1f80` von `a231r`. Die 568 Dateien der gelieferten ZIP zum Stand `a1fe6793` stimmten byteweise mit der ausgepackten Kopie überein. Für die neuere Fassung wurden die laut Git-Vergleich geänderten und hinzugekommenen Dateien bis zu diesem Stand aus dem privaten Projekt übernommen und anhand der Git-Objektkennungen verifiziert. Das schließt die jüngsten Änderungen für Hallendächer und Verkehrsinseln ein. Alle zwölf Tests aus Teil 41 bestanden in den gezielten lokalen Proben vor und nach den neuen Änderungen.

## Was zuerst anzusehen ist

| Prüfung | Beobachtung, an der die Abnahme hängt |
|---|---|
| Reiseexport nach Abbruch | JPEG ohne Tiefenbild liegen lassen. Der neue Durchgang muss das Paar reparieren, der Abschnitt muss fertig werden. Danach ein gewähltes Foto ersetzen und die Ausgabe schmaler rechnen. |
| Florenz, Kotor und Siena | In einer engen Gasse zweimal dasselbe Dach bei vertauschter Gebäudereihenfolge vergleichen. An einem Turm mit doppeltem Eintrag Schaft und Glockenstube getrennt ansehen. |
| Zermatt und Hoher Atlas | Am Bergsee zuerst die Höhen und die Wasserklasse prüfen. Beim Abstieg über denselben Hang Baumkronen im Sichtfeld beobachten. |
| Marokko | Bei einer Moschee zuerst die Gesamthöhe bis zur Spitze und die beiden äußeren Dachschiffe prüfen. Bei demselben Ort mit neuem Reisetag die Wiesenfarbe vergleichen. |
| Ortsfenster an ±180° | Kurze Reise über die Naht mit zwei Bildern. Die erste Welt muss dort liegen, der versetzte Höhenring muss den Ort enthalten und die Raster müssen auf beiden Seiten Daten liefern. |

Die Ortsnamen sind Prüfziele. Die folgenden Werte stammen aus kontrollierten Proben mit dem Programm. Sie belegen den jeweiligen Rechenweg. Wie häufig die Eingaben in wirklichen Ortsdaten auftreten, wurde nicht gemessen.

## Einzelbefunde

Die Nummern verweisen auf die gleichnamigen Patches in diesem Ordner. Pfade sind relativ zu `a231r/programm`. Die Zeilen beziehen sich auf den unveränderten Stand.

| Patch | Ursache und Nachrechnung | Ergebnis und Kontrollfall |
|---|---|---|
| [01 · Bildpaare](01-filmbildpaare.patch) | `regeln/filmen.py` 261, 282–286, `reise/nebenher.py` 15–18, 41–43, `reise/ganzer_film.py` 194–197. Ein JPEG reicht dem Zeichner zum Überspringen. Der Helfer wartet alle fünf Sekunden erneut auf das zugehörige Tiefen-PNG. | Bei einem JPEG und null PNG wurde kein Bild neu berechnet. Jetzt entsteht ein vollständiges Paar. Schreibfehler werden gemeldet. Vollständige Paare bleiben erhalten, ein Auftrag ohne Tiefenbild funktioniert weiterhin. Vorhandene beschädigte Dateien brauchen eine eigene Inhaltsprüfung. |
| [02 · Geänderte Filmvorlage](02-filmeingaben.patch) | `reise/ganzer_film.py` 186–197, 221–226, 242–260. Der äußere Ablauf überspringt die spätere Inhaltsprüfung. Austausch einer Fotodatei bei gleicher Länge und gleichem Zeitstempel, dann Wechsel von 1.320 auf 660 Pixel. Jeweils liefen 0 von 3 beobachteten Schritten neu. Der simulierte Export enthielt das alte Foto. | Jetzt laufen bei Fototausch Blick und Bilder, bei Breitenwechsel Schnittplanung und Bilder. Bei unveränderten Eingaben läuft keiner der drei Schritte. Alte Stände ohne Fotobeleg werden erstmals neu geprüft. Der Helfer startet nach Abgleich der Rohbilder. Das erfordert einmal zusätzliche Rechenzeit. |
| [03 · Fehlende Karte](03-fehlende-karte.patch) | `regeln/zutaten.py` 247–259, 290–305, 624 und `regeln/pruefung.py` 315–330. Fehlende Naturblöcke wurden gezählt, fehlende Vektorarchive übersprungen. Die Liste entstand zudem vor Abschluss der Tabellenarbeit. Eine Testkachel enthält den gesamten 5,2-km-Prüfkreis. | Fehlendes Archiv ergab 0 % statt 100 % fehlender Abdeckung. Jetzt greift die vorhandene 2-%-Grenze. Eine vorhandene, absichtlich leere Karte bleibt bei 0 %. Gemessen ist der einzelne Prüfwert, kein kompletter Ortsstatus. |
| [04 · Bergsee](04-wasser-hoehenluecke.patch) | `regeln/zutaten.py` 455–460, 485–495, 558–571. 16 von 65.536 Höhen fehlen. Das sind 0,0244 % bei einer Grenze von 0,2 %. Die Lücke wird aufgefüllt und anschließend auf Meereshöhe gesetzt. Die Hangprüfung deutet den künstlichen Krater als Fels. | Der 12 × 12 Zellen große See im 10-m-Raster verliert alle 14.400 m² Wasser. Nachher bleiben alle 144 Zellen auf 1.600 m erhalten. Auch 0 m, −25 m und erhöhtes Ufer geprüft. Fehlt am gesamten Lückenrand jeder gemessene Wasserpunkt, bleibt das bisherige Verhalten. Große Lücken zusätzlich auf Speicherverbrauch prüfen. |
| [05 · Tiefer Rückflug](05-rueckflug-baum.patch) | `regeln/reisefilm.py` 63–75, 150–165. Bei einem 10 m hohen Baum mit 3 m Radius liegen nach zwei Sekunden Überflug in 58 m Höhe schon mehr als sechs Kameraproben horizontal näher am Stamm als beim späteren Abstieg auf 8 m mit 1 m Seitenversatz. Nur die sechs nächstgelegenen zählten. | Vorher blieb der Baum selbst beim tiefen Durchgang stehen. Jetzt wird er in beiden Flugrichtungen nach der bestehenden 14-m-Regel entfernt. Beim reinen Überflug bleibt er. Zwischen den weiterhin nur alle sechs Bilder gewählten Proben gibt es keine lückenlose Kollisionsgarantie. |
| [06 · Wasserzeit](06-wasserzeit.patch) | `regeln/filmen.py` 271, 292–309 und `welt/welt3.isph` 152. Bei direkter Nachzeichnung einer verdeckten Stelle in Bild 9 blieb die Uhr bei Bild 14. Bei 30 Bildern/s beträgt die Phasenverschiebung des Wasserfallmusters 7 × (14 − 9) / 30 = 1,167 m. | Tiefe und direkte Nachzeichnung verwenden nun beide 0,3 s. Im Stillstand bleibt die Uhr auf null. Die Probe erzwang eine einzelne Lücke. Die Verschiebung betrifft zeitabhängiges Material an solchen Stellen. |
| [07 · Gassenfarbe](07-dachfarbe-gasse.patch) | `regeln/dachfoto.py` 73–103 und `regeln/feinbild.py` 718–737. Zwei Dächer von 4 × 16 m und eine 2,4 m breite Gasse, dazu 28 Vergleichsdächer. Die größte Dachnummer erhielt alle umstrittenen Gassenpixel. Schon eine Umnummerierung änderte den linearen Farbwert desselben Dachs von 0,10 auf 0,20. | Nachher 0,10 in beiden Reihenfolgen. Auch in der Haustabelle und am Bildpunkt nachgestellt. Ein klar verschattetes Dach wird weiter korrigiert. Durch das Auslassen mehrdeutiger Pixel bleiben in dicht bebauten Straßen weniger Proben. Der Fehler liegt vor dem Merken der Farbe beim Telewechsel aus Teil 41. |
| [08 · Minarett](08-minarett.patch) | `regeln/regeln.py` 1778–1803, `regeln/moschee.py` 178–191. Bei der Ersatzbreite von 4,6 m kappt die Modellstufe eine übergebene Höhe von 120 m auf 12 × 4,6 + 6 = 61,2 m. Zwei andere Bauweisen verlängern 40 m auf 50 bzw. 44 m. | Das fertige Dreiecksnetz erreicht jetzt einschließlich Spitze 120, 40 und 40 m. Ohne Vorgabe bleibt die Schätzung erhalten. Die übergebene Höhe kann bereits eine Schätzung sein. Die Korrektur vertraut positiven endlichen Angaben. Extremwerte vor der Übernahme separat prüfen. |
| [09 · Gebetssaal](09-ziegelschiffe.patch) | `regeln/moschee.py` 126–147, 215–218. Umriss um 0,8 m eingezogen, Dachschiffe auf alter Breite verteilt. Die erste Prüflinie liegt bei 10 m Breite nur 0,06 × 2,5 = 0,15 m vom Rand und damit 0,65 m außerhalb. | Verteilung auf 10 − 2 × 0,8 = 8,4 m. Bei 30 × 10 m entstehen nun zwei statt null Satteldächer, bei 30 × 20 m vier statt zwei. Über den Modellaufruf 8 statt 0 und 16 statt 8 Dachdreiecke. Stark ausgebuchtete Grundrisse bleiben eine Näherung. |
| [10 · Doppelter Turmschaft](10-doppelschaft.patch) | `regeln/turmkranz.py` 65–88. Bei identischer Gebäude- und Teilzeile reicht ein zweiter 9 × 9 m großer Schaft bis 94 m. Der erste endet bei 0,775 × 94 + 0,3 = 73,15 m. Die zusätzlichen 20,85 m verdecken die 5,4 × 5,4 m große Glockenstube. | Jetzt bleibt oben nur die 29,16 m² große Glockenstube. Unterschiedliche Grundflächen, Höhen, Mindesthöhen und ein 102-m-Aufbau bleiben erhalten. Die Probe belegt einen Duplikatfehler. Ob ein bestimmter Turm in Siena so erfasst ist, bleibt offen. |
| [11 · Schräge Brücke](11-brueckenradius.patch) | `regeln/bruecken.py` 97–101, 125–132, `regeln/dachwerk.py` 1321. Die Endpunkte (3470, 3570) und (3570, 3470) sind jeweils 4.978,53 m vom Zentrum entfernt. Die getrennten Maxima ergeben die erfundene Ecke (3570, 3570) bei 5.048,74 m. | Die 141,42 m lange Linie liegt ganz im 5-km-Kreis. Jetzt bleibt sie in beiden Richtungen in der Auswahl. Ein wirklicher Ausreißer auf der Linie bleibt ausgeschlossen. Der spätere Brückenbau hängt weiter von den Höhen ab. |
| [12 · Reisetag](12-ort-reisetag.patch) | `regeln/ort.py` 397–408, 479–485 und `regeln/bergschatten.py` 330–385. Derselbe Ort wurde trotz eines anderen Datums vor der Farbberechnung zurückgegeben. Folge Januar, Juli, Juli, Standardtag, Standardtag bei zunächst gespeicherten Januarfarben. | Zuvor null Aktualisierungen, danach genau zwei für Juli und den Standardtag. Gleiche Tage verwenden den gespeicherten Stand. Beim Wechsel werden die Zutaten neu aufgebaut. Dies betrifft den Einzelortaufruf mit `--zeit`. |
| [13 · Luftbild und Ort](13-feinbild-ort.patch) | `regeln/ort.py` 481–485 und `regeln/feinbild.py` 45–62. Jede automatisch erzeugte Bilddatei galt als Handeinlage und blockierte neuere Karten. Zudem können zwei UTM-Streifen die gleichen lokalen Zahlen haben. Bei 31° N ergeben 9° W und 3° W in EPSG 32629 und 32630 jeweils gerundet (500.000, 3.429.600) m. | Beim Wechsel des Streifens erhielt die zweite Welt zuvor die Kennfarbe der ersten. Jetzt stimmen beide. Neuer Kartenstand löst bei neu gekennzeichneten automatischen Bildern einen Neuaufbau aus. Wiederholung ohne Änderung bleibt im Speicher. Ältere Dateien ohne Kennzeichen werden vorsichtshalber wie bisher behandelt und benötigen für die Sichtprobe einen frischen Ortsordner. |
| [14 · Waldgrenze](14-stadtbaum-waldgrenze.patch) | `regeln/ort.py` 201–215, `regeln/stadtbaum.py` 109–131. Nach der Höhenprüfung eingefügte Registerbäume verdrängten andere Pflanzen. Bei einer Grenze von 2.100 + 200 m ersetzte ein 15-m-Eintrag auf 2.580 m einen 1,80-m-Strauch. | Die Höhenprüfung erfolgt vor dem Verdrängen. Strauch, Talbaum auf 1.600 m und 2-m-Strauch am Berg bleiben erhalten. Ob ein tatsächlich vor Ort vermessener Einzelbaum die allgemeine Modellregel überstimmen soll, ist eine fachliche Entscheidung. |
| [15 · Reisemitte](15-reisemitte.patch) | `reise/ganzer_film.py` 71–73. Zwei Fotos auf 17° S, 179,99° O und 179,99° W liegen rund 2,127 km auseinander. Das arithmetische Mittel von +179,99 und −179,99 bestellt die erste Welt bei 0°. Mit dem Kugelradius 6.371 km aus der Filmrechnung sind das 16.234,46 km bis zu jedem Foto. | Die Mitte liegt jetzt bei −180°, etwa 1,063 km je Foto. Auch über Greenwich und bei 8° W geprüft. Diese Probe prüft den Auftrag für die erste Welt. Ein Wechsel des Koordinatennetzes bei der zweiten Zentrierung bleibt möglich. |
| [16 · Höhenring](16-ringmitte-epsg.patch) | `regeln/zutaten.py` 351–363 und `welt/gebiete.py` 15–21. Verschiebung zum Gebirge bei 17° S, 179,99° O auf 180,12165°. Die Wahl von EPSG 32761 ergibt eine Verschiebung um 21.528,42 m. Der halbe 10-m-Ring reicht nur 4.096 × 10 / 2 = 20.480 m. | Die 360° / 6° = 60 Zonen laufen jetzt zyklisch. Mit den echten Transformationen ergeben sich 14.030,29 m nach Osten und Westen, nördlich und südlich des Äquators. |
| [17 · Raster an der Naht](17-raster-naht.patch) | `regeln/zutaten.py` 193–230, 247–249 und der geerbte Kachelzugriff. Das Archiv läuft um, der Dateiname sucht darin Spalte 8192 statt 0 oder −1 statt 8191. Bei vier Punkten kommen nur die ersten zwei Höhen an. | Nun sind beide Seiten mit 10, 10, 20, 20 m belegt. Zweite Probe mit 24 Punkten und Zwischenspeicher ergab 24 statt 12 gültige Höhen. Die Bildadresse läuft ebenso um, die Lage im Zielfeld bleibt unverändert. Der Vektorzugriff wird in 18 gesondert geprüft. |
| [18 · Gebäude an der Naht](18-vektoren-naht.patch) | `regeln/zutaten.py` 290–322. Fenster 179,98 bis 180,02°. Das zweite Archiv enthält Längen um −179,99°. Vorfilter und Endfilter vergleichen diese mit dem positiven Fenster. Westlich von −180° rundet außerdem die Ganzzahlumwandlung in die falsche Richtung. | Vorher 1 von 2 Häusern, danach 2 von 2. Gleiches Ergebnis für ein um 360° verschobenes Fenster. Die Kontrollprobe am Nullmeridian enthält genau das erwartete Haus. Geprüft sind getrennte Polygone. Ein einzelnes Polygon, das selbst die Naht schneidet, bleibt gesondert zu prüfen. |

## Zusätzliche Gegenproben

- **Jahreszeit.** In einer synthetischen Testwiese mit gleichen Ausgangsfarben und 100 m Höhe ergaben die Originalfunktionen in `bergschatten.py` für den 15. Januar Rot/Grün = 0,848 und für den 15. Juli 1,1564. Bei altem Boden kann der zweite Wert trotz Datumswechsel ausbleiben. Eingesetzt wurden 31° N, eine durchgehende Wiesenklasse 30, lineares RGB (0,16 / 0,16 / 0,09), 10 m Rasterweite, Monatsmittel der Temperatur [10, 12, 15, 20, 26, 30, 35, 32, 28, 21, 15, 11] und Regen [110, 100, 100, 70, 20, 1, 1, 1, 1, 45, 95, 115]. Das sind Testeingaben und keine Wetterbeobachtungen.
- **Luftbild.** Mit pyproj nachgerechnet liegen die beiden Punkte aus 13 auf dem WGS84-Ellipsoid 572.956 m auseinander. Trotzdem stimmen die auf 10 m gerundeten lokalen Koordinaten überein. Das erklärt, warum die Prüfung der Position allein nicht ausreicht. Im gelieferten Test sind die übereinstimmenden lokalen Koordinaten fest vorgegeben.
- **Kamera und Licht.** In einer kleinen künstlichen Welt mit 141 Bäumen, 2.560 Häusern und 30.720 Dreiecken habe ich drei Bilder mit 132 × 288 Pixeln berechnet. Ausgangsblick, 20 m seitliche Bewegung mit 0,25 s Zeitsprung und Rückkehr. Alle 38.016 Tiefenwerte und alle Farbkanäle waren endlich. Bei Rückkehr zu gleicher Kamera, Zeit und gleichem Startwert änderten sich null Farb- oder Tiefenwerte. Es wurden dieselbe bereits aufgebaute Welt und eine lokale, vereinfachte C++-Fassung benutzt. Diese Probe prüft die Wiederholbarkeit eines Blicks. Sie erlaubt keine Aussage zur optischen Qualität eines ganzen Reisefilms.
- **Technische Grenze des zweiten Zeichners.** `grafik/neu/uebersetzen.py` bricht beim aktuellen Quellstand ab. Der verbliebene Schleifenausdruck im Export `luftweg` führt in der Diagnose zu einem `TypeError`. Das Paket bezeichnet die Grafikfassung bereits als zurückliegend. Für die eben genannte lokale Probe habe ich den Übersetzer nur im Arbeitsverzeichnis angepasst, den Palmenteil ergänzt, den Tabellenexport ausgeklammert, den Byte-Typ umgesetzt und eine einzelne Rechenspur für die Sonnenprobe benutzt. Die Weltstruktur kam aus dem aktuellen `welt/rendern.py`, die Entwicklung aus dem kompilierten `regeln/film/film_cpu.cpp`. Diese Hilfsanpassungen gehören nicht zum Patchpaket. ISPC, CUDA und ein echtes iPhone wurden damit nicht getestet.

## Prüfumfang und Grenzen

Erfasst wurden **591 Dateien mit 55.966 Zeilen** einschließlich Tests, Daten und Anleitungen. Davon entfallen 265 Dateien auf die Regeln, 67 auf die Welt, 44 auf die Reise, 45 auf Live, 32 auf die Grafik, 83 auf Hilfen, 33 auf die Zufallsproben und 22 auf die übrigen Bereiche. Geprüft wurden Syntax und Übersetzbarkeit der 505 Python-Dateien, die Syntax von 33 Shellskripten und vier JavaScript-Dateien, neun JSON-Dateien sowie lokale Einbindungen der C-, C++- und ISPC-Quellen. Der Umfang dieser automatischen Prüfung ist breiter als die inhaltliche Durchsicht.

Vertieft verfolgt wurden Kartenabruf und Koordinaten, Höhenringe, Ufer, Vegetation, Bildquellen, Tageswechsel, Gebäudemodelle, Dachfarbe, Brücken, Kamerabahn, Wasserzeit, Wiederanlauf, Fadenübergabe und Abdeckungsprüfung. Große Regeldateien, Live- und Grafikhilfen, Stadtmodelle, Licht- und Materialregeln, Titelseite und Einzelwerkzeuge wurden nur abschnittsweise inhaltlich gelesen. Insbesondere fehlen im gelieferten Baum die in `ganz/kamera/` erwarteten Planer. Die vollständige Wegwahl, komplette zweite Ortszentrierung und reale Wiedergabe bleiben offen. Es gab keinen vollständigen Durchlauf mit den Originaldaten von Florenz, Kotor, Siena, Zermatt oder Marokko.

### Testergebnisse

| Prüfgruppe | Ausgangsstand | Mit den Vorschlägen |
|---|---|---|
| 19 neue Regressionstests | 19 gezielte Fehlschläge an der jeweiligen inhaltlichen Aussage | 19 bestanden mit ihrem jeweiligen Einzelpatch, 19 bestanden mit 01 bis 18 zusammen |
| 12 frühere Regressionstests aus Teil 41 | 12 bestanden mit lokalen Anbindungen | 12 bestanden mit den gleichen Anbindungen |
| Alle 153 bisherigen Testdateien im lokalen Python ohne Ersatzanbindungen | 35 bestanden, 117 mit Fehler, 1 ausgelassen | Mit 01 bis 18 unveränderter Status jeder einzelnen Datei |
| Dieselben 153 mit beiden zusätzlichen Testkorrekturen | 3 bisherige Tests lokal blockiert | 38 bestanden, 114 mit Fehler, 1 ausgelassen. Nur die drei reparierten Testdateien wechselten den Status. |

Bei den 114 übrigen Fehlern fehlten im verwendeten Python 63-mal cv2, 48-mal shapely und 3-mal pyproj. Der Netztest `test_laden.py` blieb ausgelassen. Für die gezielten Prüfungen wurden je nach Fall lokale Anbindungen an GEOS, OpenCV 4.10 und das installierte pyproj aus dem System-Python, NumPy, PyArrow und SciPy verwendet. Einzelne Operationen wie das Markieren zusammenhängender Flächen wurden nachgebildet. Bei Bedarf liefen isolierte Originalfunktionen ohne JIT, mit künstlichen Daten, Dateischreibern oder simulierten Folgeschritten. Die jüngsten Tests für Hallendächer und Verkehrsinseln bestanden mit lokalen Anbindungen vor und nach den Änderungen. Die Zeilen der Tabelle überlappen sich und werden nicht addiert.

- [EXTRA · Schnee und Brandung](EXTRA-schnee-brandung-test.patch) macht `std::min` im C++-Probeprogramm verfügbar. Die vorhandenen Erwartungen für Schnee und Schaum bleiben unverändert.
- [EXTRA · Lokale Testumgebung](EXTRA-testumgebung.patch) ergänzt zwei unvollständige Hilfen für Umgebungen ohne cv2 oder Shapely. Die Reliefprobe erhält lineare Abtastung. Für achsenparallele Rechtecke der Trockenbettprobe werden Fläche und Umfang berechnet. Kein fachlicher Grenzwert wurde verändert.

### Nachstellen

Ausgehend von einer sauberen Kopie des angegebenen Stands im Verzeichnis direkt oberhalb von `a231r` erst nur die neuen Testdateien des jeweiligen Patches übernehmen, dann die übrigen Änderungen. Der folgende Ablauf ist für eine separate Kopie mit den vollständigen Projektbibliotheken gedacht. Er verwendet die im Paket enthaltenen Tests ohne meine lokalen Ersatzanbindungen. `P` zeigt auf diesen Paketordner.

```bash
export PYTHONPATH="$PWD/a231r/programm/regeln:$PWD/a231r/programm/welt${PYTHONPATH:+:$PYTHONPATH}"
for datei in "$P"/[0-9][0-9]-*.patch
do
    git apply --whitespace=error --include='*/test_*.py' "$datei" || exit 1
done
```

Im ersten Durchgang müssen 19 Tests aus fachlichen Gründen fehlschlagen. Ein fehlgeschlagener Import gilt nicht als Nachweis. Die folgende Funktion führt jede Datei getrennt aus und gibt die Anzahl der Erfolge aus.

```bash
pruefe_zeichenprogramm() {
    local testpfad
    local ok=0
    local zahl=0
    while IFS= read -r testpfad
    do
        zahl=$((zahl+1))
        echo "$testpfad"
        if python3 -B "$testpfad"
        then
            ok=$((ok+1))
        fi
    done < <(sed -n 's|^+++ b/\(.*\/test_.*\.py\)$|\1|p' "$P"/[0-9][0-9]-*.patch)
    echo "$ok von $zahl bestanden"
    [[ "$zahl" == 19 && "$ok" == "$1" ]]
}
pruefe_zeichenprogramm 0
```

Danach folgt in derselben Arbeitskopie der Programmteil.

```bash
for datei in "$P"/[0-9][0-9]-*.patch
do
    git apply --whitespace=error --exclude='*/test_*.py' "$datei" || exit 1
done
git diff --check
pruefe_zeichenprogramm 19
```

Die beiden `EXTRA`-Patches erst danach getrennt prüfen. Beide Wege funktionierten auf frischen Kopien, sowohl die getrennte Übernahme von Tests und Programmänderungen als auch die Anwendung der 20 vollständigen Patches. Das Ergebnis stimmte byteweise mit dem geprüften Endstand überein. Für die Sichtabnahme frische Ortsordner verwenden und die kritischen Abschnitte einmal unterbrechen und wiederaufnehmen.
