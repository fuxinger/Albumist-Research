# Teil 38 · Was fällt in Füssen auf?

1. **Straßen wirken zu dunkel.** Nach globalem Helligkeitsausgleich fehlen im Wohnviertel 26,3 und in der Altstadt 34,9 von 255 Stufen, jeweils grob ±8. In beiden Bildern sieht man das auf langen Abschnitten. Die Messung stützt sich auf 1.330 und 1.218 vergleichbare Querschnitte. In `regeln.py` 727–736 erhält Stadtasphalt bis zu zehn Prozent weniger Helligkeit. Diese Regel und die Belagswahl zuerst getrennt testen. Die zehn Prozent allein erklären den Abstand nicht.
2. **Die Zwischenräume wirken zu hart.** Im Wohnviertel sind 3,9 gegenüber 20,3 Prozent der Freifläche am Haus glatt und grün, in der Altstadt 2,0 gegenüber 16,6 Prozent. Der Unterschied liegt in der Struktur. In der Altstadt ist der gesamte sichtbare Grünanteil sogar ähnlich. Wahrscheinliche Ursachen sind der Vorrang der Steinfläche in `regeln.py` 930–955 und der dichte Besatz in `gartengruen.py` 21–47. Empfindlich gegen Sonne und Jahreszeit. Daraus lässt sich keine versiegelte Fläche beweisen.
3. **Zwei Becken fehlen im Wohnviertel.** Beide kompakten hellblauen Flecken sind im Luftbild im Gartenumfeld erkennbar, beide fehlen in der Zeichnung und in der Wasserkarte. Schon fehlende Kartengeometrie verhindert hier eine Platzierung. Im untersuchten Stand filtert `ufer.py` 18 und 299 außerdem künstliche Gewässer aus. Ein reiner Kartenfix kann diese zwei Fälle nicht lösen. Die Quadrate überlappen sich, ein Becken ist auf beiden Luftbildern zu sehen. Die Zahlen nie addieren.

Das sind die drei am besten sichtbaren, voneinander unabhängigen Unterschiede. Die vermuteten Ursachen beziehen sich auf den mitgelieferten Programmstand. Kein erneutes Zeichnen zur Ursachenprüfung. Unterschiede zwischen Aufnahmetagen, Sonnenstand, Relief und Blattwerk können den Vergleich beeinflussen. Die hohen Differenzen der Textur am Waldrand sind besonders empfindlich gegen Schatten. Sie belegen keine fehlende Waldfläche.

## Ausführen

```sh
git apply --check stadtvergleich.patch
git apply stadtvergleich.patch
H=a231r/programm/hilfen
O=orte/fuessen/wohnviertel
python "$H/stadtvergleich.py" "$O/unser-bild-von-oben.jpg" "$O/luftbild-gleiches-feld.jpg" "$O" --ausgabe vergleich
python "$H/test_stadtvergleich.py" "$O"
```

Der Bildordner ist das dritte Argument. Bei einem Teilquadrat liegen Karten und `LIESMICH.md` eine Ebene darüber. Alternativ den Versatz in Metern mit `--versatz OST NORD` übergeben. Bei zwei Orthofotos `--orthogonal` setzen. Lokale Ausgabe als Tabelle, `werte.json` mit Hausmessungen und Beckenlagen sowie `stellen.svg` mit zehn paarweisen Ausschnitten. Die Vorschau zeigt die Eingabefarben. Sie bleibt zusammen mit den Einzelwerten privat. Pixel im JSON beziehen sich auf das Vergleichsraster, nicht auf die Eingabegröße.

## Alle fünf Quadrate

Je Zelle **Zeichnung / Luftbild ± geschätzte Unsicherheit des Vergleichs**. Bei Farbabständen, Kantendistanzen und Lage ist das zweite Maß die Nullreferenz. Bei Anteilen gilt die Unsicherheit in Prozentpunkten. **† bedeutet ungeprüft**, die Zahl ist ein Suchhinweis. Ein Strich bedeutet ungeprüft ohne belastbare Zahl. Keine Gesamtampel. Die Karte zählt vorhandene Einträge exakt, ihre Vollständigkeit bleibt unbekannt.

| Eigenschaft | Füssen Wohnviertel | Füssen Altstadt | Ettal | München | Neuschwanstein |
|---|---:|---:|---:|---:|---:|
| Lagefehler (m) | – | 0 / 0 ±0,36 | – | 0 / 0 ±0,36 | – |
| Dachfarbe (RGB-Norm) | 9,08 / 0 ±5 | 12,35 / 0 ±5 | 9,55 / 0 ±5 | 10,3 / 0 ±5 | 16,12 / 0 ±5 |
| Dachtreffer (%) | 75,68 / 100 ±15,54 | 64,22 / 100 ±20,42 | 69 / 100 ±15,5 | 75,11 / 100 ±19,98 | 40,3 / 100 ±21,64 |
| Solarverdacht (Dächer) | 2 / 0 ±2† | 19 / 0 ±19† | 1 / 0 ±1† | 22 / 69 ±69† | 4 / 0 ±4† |
| Straßenbreite (m) | 7,5 / 7,5 ±0,5† | 7 / 8 ±0,5† | – | – | – |
| Straßenhelligkeit (0–255) | 163,36 / 189,66 ±8 | 142,67 / 177,62 ±8 | – | – | – |
| Straßenfarbton (RGB-Norm) | 5,18 / 0 ±5 | 6,06 / 0 ±5 | – | – | – |
| Hof und Einfahrt (%) | 68,35 / 58,24 ±24,37† | 71,71 / 65,69 ±5,79† | – | – | – |
| Grün am Haus (%) | 37,83 / 42,14 ±10,6† | 36,05 / 35,17 ±10,23† | – | – | – |
| Rasenverdacht (%) | 3,91 / 20,28 ±3† | 1,97 / 16,63 ±3† | – | – | – |
| Gehölzverdacht (%) | 33,92 / 21,86 ±12,11† | 34,08 / 18,54 ±11,6† | – | – | – |
| Lücken im Grün (%) | 62,17 / 57,86 ±10,6† | 63,95 / 64,83 ±10,23† | – | – | – |
| Wiese am Rand (%) | 3,79 / 43,11 ±7,6† | 50,52 / 37,81 ±18,3† | 34,69 / 35,97 ±5,11† | 0,17 / 11,05 ±4,97† | 17,01 / 48,34 ±5,76† |
| Wald am Rand (%) | 86 / 31,18 ±18,71† | 39,97 / 15,97 ±7,62† | 62,91 / 45,77 ±5,91† | 54,65 / 27,48 ±7,69† | 77,53 / 36,52 ±9,68† |
| Kronendurchmesser (m) | 5,38 / 4 ±2,69† | 5,1 / 4 ±2,55† | – | – | – |
| Büsche separat (%) | – | – | – | – | – |
| Waldkante (m) | 48,97 / 0 ±31,9† | 20,4 / 0 ±23,14† | 26,5 / 0 ±30,84† | 5,59 / 0 ±5,23† | 15,03 / 0 ±16,37† |
| Grün an Heckenlinien (m) | 288 / 256,5 ±459† | 134 / 67 ±191,5† | 149,5 / 167,5 ±255,5† | – | – |
| Hecke je Grundstück (m) | – | – | – | – | – |
| Autos am Rand (/100 m) | 4,53 / 2,67 ±5,72† | 3,53 / 1,78 ±4,84† | – | – | – |
| Autos im Hof (Stück) | 521 / 313 ±772† | 439 / 280 ±678† | – | – | – |
| Türkisflächen (Stück) | 0 / 2 ±2† | 0 / 3 ±3† | 0 / 0 ±1† | 0 / 2 ±2† | 0 / 1 ±1† |
| Kartierte Becken (Objekte) | 0 / 0 ±0† | 0 / 0 ±0† | 0 / 0 ±0† | 0 / 0 ±0† | 1 / 1 ±0† |
| Verwertbare Dachpaare | 444 | 710 | 100 | 438 | 67 |

## Was die Werte tragen

- Raster 0,5 m je Pixel. Nordorientierte Quadrate mit 700 m Kantenlänge. Die vier Weltmitten werden wie im Paket aus UTM auf zehn Meter gerundet. Karten aus 2D-WKB, Löcher bleiben frei. Der Kameraabstand von 2.700 m liefert die radiale Korrektur der Dachmitte um Abstand zur Bildmitte × Höhe / (2.700 − Höhe). Für die fehlende Höhe bleibt sie aus. Keine Verformung zur Verbesserung des Ergebnisses.
- Nur einen eindeutigen globalen Versatz per Phasenkorrelation korrigieren. Bis zwei Meter frei, darüber zählt nur der Überschuss. ±0,36 m entspricht der halben Pixeldiagonale. Ein unklarer Peak bedeutet unbekannte Lage. Die Farben erhalten einen gemeinsamen Helligkeitsfaktor aus dem Median der Verhältnisse außerhalb von Dach und Fahrbahn. Keine Farbanpassung je Haus.
- Dachkerne beginnen 1,5 m innerhalb der Kontur und brauchen noch 12 m². Helle Teilmenge ohne ausgebrannte Pixel, Median je Kanal, RGB-Summe auf 300 normiert. Abstand 15 entspricht rund 10,6 gegenläufigen Einheiten in zwei Kanälen. Das ist eine Prüfschwelle für etwa ein Zehntel der neutralen Kanalstärke, keine Wahrnehmungsnorm. Die Treffertoleranz folgt aus der halben Spannweite der Anteile bei 10 und 20. Solarverdacht zählt nur dunkle blaue Teilflächen. Schatten liefern zu viele Fehlalarme für eine Solarstatistik.
- Straßen alle fünf Meter mit einem 2,5 m langen Streifen abtasten. Erste Farbgrenze ab zwei Metern beidseits der Achse, Breiten von 4 bis 14 m. Die Helligkeit stammt aus dem Mittelstreifen. Die Straßenbreite reagiert auch auf Schatten oder einen andersfarbigen Mittelstreifen. Für die drei Kontrollorte fehlen Fahrbahnachsen im Paket. Dort bleiben Straßen, Autozählung und straßenbereinigte Gartenwerte offen.
- Am Haus zählen freie Flächen im 15-m-Ring. Je ausgewiesenem Wohnhaus getrennt für die Hofprobe, insgesamt für den Garten. Im Wohnviertel 137, in der Altstadt 133 nutzbare Wohnhäuser. Fehlende Nutzungsangaben werden nicht ergänzt. Struktur entsteht aus der relativen Helligkeitsstreuung über 5,5 m. Ein glatter grüner Fleck ist keine gesicherte Wiese. Strukturiertes Grün kann Busch oder Baum sein. Kronendurchmesser sind einbeschriebene Kreise. Der Waldrand nutzt Flächen über 40 m von Häusern und einen beidseitigen nächsten Kantenabstand. Die Heckenprobe zählt sichtbares Grün bei kartierten Linien. Ohne Parzellen keine Meter je Grundstück.
- Fahrzeuge sind Kontrastflecken mit passenden Hauptachsen. Unter Bäumen, neben Schatten und auf farbigem Belag bleiben beide Zählungen ungeprüft. Der Nenner für Straßenrand umfasst nur Wohnstraßen. Das Hofmaß erkennt keine Besitzgrenzen. Becken zählen getrennt als Karte und als kompakte türkise Flecken im Gartenumfeld, Suchradius zum Kartenobjekt 5 m. Gegenprobe in Neuschwanstein mit einem Kartentreffer. Kupfer, Glas und Schirme sind mögliche Verwechslungen.
- Unsicherheiten sind Empfindlichkeiten, keine Konfidenzintervalle. Mediane verwenden die robuste Streuung der Paardifferenzen mit Untergrenze für Raster und Helligkeitsreste. Grün und Breite variieren die Trennschwellen. Die Objektzählungen erhalten als Warnung mindestens die Größenordnung ihres eigenen Werts. Unbekannte Auslassungen können größer sein. Die zehn Prüfstellen ordnen Abweichungen relativ zu 15 Farbeinheiten, 25 Prozentpunkten Hofanteil oder 50 Helligkeitsstufen und ergänzen abweichende Becken. Mindestabstand 20 m. Diese Reihenfolge ist eine Suchhilfe.

## Eingepflanzte Fehler und Kontrolle

Jedes Ausgangsbild des Wohnviertels wurde einzeln gegen seine manipulierte Kopie geprüft. Die Werte sind absichtliche Änderungen gegenüber sich selbst. Beide Ausgangsbilder wurden zusätzlich direkt verglichen. Alle fünf Luftbilder gegen sich selbst ergaben null Differenz bei allen auswertbaren Eigenschaften und 100 % Dachtreffer. Ungeprüfte Werte bleiben ungeprüft.

| Eingriff und Messgröße | Luftbild | Zeichnung |
|---|---:|---:|
| Unverändert, abweichende Werte | 0 | 0 |
| 7 % heller, abweichende Werte | 0 | 0 |
| 2 m versetzt, abweichende Werte | 0 | 0 |
| 5 m versetzt, Überschuss in m | 3 | 3 |
| Alle Dächer grau, Treffer in Prozentpunkten | -58,42 | -77,9 |
| Straßen quer gestreckt, Breite in m | 3,5 | 3,5 |
| Mittelstreifen dunkler, Helligkeitsstufen | -60,89 | -44,14 |
| Mittelstreifen blauer, Farbabstand | 16,54 | 22,89 |
| Struktur am Rand entfernt, Waldindikator in Prozentpunkten | -10,92 | -67,86 |
| Gartengrün ersetzt, Grün in Prozentpunkten | -42,14 | -37,57 |
| 200 helle Testautos, zusätzliche Kandidaten pro 100 m | 3,88 | 3,74 |
| Ein Testbecken, zusätzliche Türkisflächen | 1 | 1 |

**Nicht vollständig getrennt.** Die künstlichen Autos sind 4 × 2 m große helle Rechtecke. Auf rund 4,79 km Wohnstraße ergeben sie in der Differenz etwa 186 bzw. 179 weitere Kandidaten. Das belegt Empfindlichkeit, keine absolute Zählgenauigkeit. Beim Abdunkeln der Mitte blieb die Breitenänderung nach Trennung der Messstreifen null. Bei Verdopplung quer zur Straße steigt der Median um 3,5 m. Die Messung unterschätzt die volle Aufweitung und verändert auch angrenzende Garten-, Hecken- und Autosignale. Der Test druckt alle Nebeneffekte aus. Neu gepflasterte Flächen können selbst Kontrastobjekte erzeugen und das Gartenkriterium für Becken verletzen. Ein Ergebnis mit diesen Hinweisen darf keine automatische Freigabe auslösen.

**Laufzeit und Grenzen.** Einzelne Aufrufe einschließlich Einlesen, JSON und lokaler SVG. Die Zeit bezieht sich auf diesen Rechner und schwankt mit der Auslastung. Werte in Sekunden, Reihenfolge wie in der Tabelle. 6,58 / 6,45 / 5,2 / 3,74 / 3,81. Der höchste gemessene Prozessspitzenwert lag bei rund 382 MiB. Für diese Umgebung wurden die JPEGs vorab lokal verlustfrei als dekodierte RGB-Daten in P6-PPM geschrieben. Der Python-Zugriff auf OpenCV fehlt. Daher lief der echte Vergleich mit der eingebauten PPM-Eingabe und der Test mit `--ppm`. Direkter JPEG-Aufruf über OpenCV und dessen Laufzeit bleiben ungeprüft. Nur NumPy, SciPy, PyArrow und für JPEG OpenCV, dazu Python-Standardbibliothek. Keine Netzaufrufe. Der Patch ließ sich auf leerer Basis anbringen und rückwärts prüfen. Beide Dateien wurden mit der Arbeitsfassung verglichen.

Quellen sind das bereitgestellte private Paket, die Ortsbeschreibungen zu Teil 36 und 38 sowie die genannten Programmstellen. Bayerische Vermessungsverwaltung, DOP20, CC BY 4.0, verändert. Kartendaten © OpenStreetMap-Mitwirkende und Overture Maps Foundation, ODbL. Keine Ortsdateien, Ausschnitte oder Koordinaten in dieser Übergabe.
