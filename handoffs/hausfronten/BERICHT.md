# Teil 57 · Was Straßenfotos für Hausfronten hergeben

**Keine Freigabe für den Film.** Die Kamera ließ sich bei 4 von 72 Prüfpanoramen ausreichend eindeutig einpassen. Von 167 Wänden blieben sechs für die Messung. Alle fünf ausgegebenen Fensterabstände lagen im Zielbereich. Für 155 weitere vergleichbare Wände fehlte der Wert. Der automatische Baukasten belässt alle 27 Bauweisen beim bisherigen Stand.

## Prüfung an fremden Orten

Vor dem ersten Ergebnis habe ich [Handliste und Verfahren festgeschrieben](https://github.com/fuxinger/Albumist-Research/commit/7ca964d8cebc8c38b92de28563782f02a3dae54c). Die acht Prüforte lieferten weder Entwicklungsbeispiele noch Daten für den Baukasten. Lille 63, Orléans 25, Angers und Toulouse je 18, Montpellier 17, Paris 16, Strasbourg 8, Dijon 2. Die Auswahl bevorzugt lesbare Stadtfronten. Sie repräsentiert weder den jeweiligen Ort noch die Welt.

| Prüfgröße | Ziel | Ergebnis einschließlich Ausfällen |
|---|---:|---|
| Geschosse richtig | ≥90 % | 0/167 = 0 %, keine Zahl ausgegeben |
| Achsabstand innerhalb ±10 % | ≥85 % | 5/160 = 3,125 %. Sieben weitere ohne Vergleichsachse |
| Mittlerer absoluter Breitenfehler | ≤15 cm | 25,1 cm bei 4 Werten, 163 fehlen |
| Mittlerer absoluter Höhenfehler | ≤15 cm | 97,8 cm bei 3 Werten, 164 fehlen |
| Mittleres ΔE₀₀ der Wandfarbe | ≤8 | Keine kalibrierte Vergleichsfarbe. Nicht prüfbar |
| Richtig unter sicheren Fronten | ≥95 % | Keine sicher gemeldet. Quote undefiniert |
| Weniger Fehler an fremden Orten | ≥⅓ | 0 %. Fehler jeweils 31,87 % |

**Grenze der Referenz.** Ich habe Reihen gezählt und typische Öffnungen an einem eingeblendeten Meterraster abgelesen. Dessen Maßstab stammt aus [IGN BD TOPO](https://www.data.gouv.fr/datasets/bd-topo-r), der Katalogrichtung und einer angenommenen Kamerahöhe von 2,4 m. Hand und Programm teilen Kartenfehler. Die Zentimeterwerte messen daher die Abweichung zur Handablesung. Ein unabhängiger Nachweis für 15 cm fehlt. Bei 67 Fronten bewirkt bereits ein Parallelversatz der Wand um 1 m rechnerisch über 15 cm Fehler an einem 1,20-m-Fenster. Das ist eine Empfindlichkeitsrechnung. Der tatsächliche Versatz ist unbekannt.

Von 66 brauchbaren Farbproben im Foto waren drei vergleichbar, im Mittel ΔE₀₀ 6,47. Belichtung und Beleuchtung stecken in beiden Seiten dieses Vergleichs. Eine solche Übereinstimmung belegt keine lichtunabhängige Farbe.

## Wo das Verfahren scheitert

Im Pilot lagen 14 Fronten aus Bordeaux und je eine aus Nantes, Amsterdam und Bologna vor. Nur ein Panorama aus Bordeaux bestand die Lageprüfung. Beim gewöhnlichen Foto aus Bologna scheiterten die Fluchtkanten. Auch ein unabhängiges Referenzmaß fehlt dort. Ein Versuch pro weiterem Ort erlaubt kein Urteil über den Ort.

Im Test scheiterten 30 Panoramen an zu wenig freier Dachlinie, 33 an der Passung oder Suchgrenze und fünf an mehreren plausiblen Lagen. Eine bestandene Prüfung ist noch kein unabhängig bestätigter Kamerastand. Selbst die getrennte Diagnose mit vorgegebener Kataloglage traf nur 8/167 Geschosszahlen und 61/160 Achsabstände. Sprossen und Teilflächen zerlegen Öffnungen. Die Sichtmasken sperren unten ganze Streifen. Damit fehlen häufig die Belege für das Erdgeschoss. Die Diagnose bleibt vom Lernen ausgeschlossen.

**Baukasten.** Nur zwei Pilotfronten lieferten schwache automatische Hinweise. Ab drei verschiedenen Fotos und Evidenz 0,65 je Feld kann eine Gruppe nach Gegend, Altersklasse, Höhe und Breite aktiv werden. Die Evidenz ist eine Heuristik. Für „sicher“ verlangt der Code zusätzlich unabhängige Skala, Tiefen- und Graureferenz. Diese Kombination lag nie vor. Für Frankreich dienen die Tabellenmitten des Haussmann-Hauses als gemeinsame Vergleichsgröße, Alter unbekannt. Die örtliche Zuordnung im Zeichenprogramm wurde nicht nachgespielt. Gemittelt werden relative Absolutfehler von Geschosszahl, Achse, Breite und Höhe erst je Front, dann je Ort, dann über acht Orte.

**Zusatzversuch.** Verwendet man die vorab von Hand gezählten Pilotgeschosse, greifen drei Gruppen bei 114 Prüfhäusern. Der Fehler sinkt auf 27,88 % (relativ 12,52 % besser). In Paris steigt er von 6,72 % auf 13,03 %. Auch dieser Versuch verfehlt das Ziel. Das Programm erzeugt ihn getrennt als `handpilot.json`.

## Was sich nachrechnen lässt

Lokal liefen 38 Tests einschließlich aller elf Störungen, zwei Durchgänge über dieselben 82 Bildquellen im Arbeitsspeicher sowie der Vergleich mit den [heutigen Werten](../../kampagnen/welt/zutaten/bauweisen.json). Im zweiten Durchgang blieb die Messung unverändert. Der endgültige Downloader wurde zusätzlich an einer Quelle pro Ort geprüft. Alle zwölf SHA-256 stimmten. Die [Quellenliste](fronten.json) enthält Rechte, Messpunkte, Masken, Geometrie und Prüfsummen. [Laufdaten](lauf.json) und [Auswertung](ergebnisse.json) enthalten keine Bilder.

Die Sichtprüfung und Masken sind manuell. Grünfilter und Zweitansicht helfen ergänzend. Die Zweitansicht, Tiefenprüfung, Graureferenz und kontrollierte Normalfoto-Entzerrung liefen nur synthetisch. Bei 32 Pixeln/m bleibt die Stoffprüfung unter ihrer Mindestauflösung von 35. Keine sichere reale Aussage zu Stoff, Läden, Balkonen, Gesims, Sockel oder Nutzung unten. Der Adapter ergänzt fehlende Hausangaben. Freie Fenstermaße brauchen noch einen Anschluss im Zeichenprogramm. Kein App-Eingriff, keine Gewichte, kein neuronales Training, kein Kaggle-Lauf.

**Besserer nächster Versuch.** Zuerst pro Front zwei benachbarte Aufnahmen mit gemeinsam sichtbaren Gebäudeecken einpassen. Eine dritte Ansicht für die Kontrolle zurückhalten. Maßstab mit vermessenen Strecken prüfen, unsichere Bereiche per Parallaxe sperren. Geschosse aus Karte oder Amt vorrangig übernehmen. Für die Farbreferenz braucht es kalibrierte Aufnahmen. Erst dann an neuen, vollständig getrennten Orten erneut prüfen.

### Drei Zeilen für Kaggle

Im Ordner `handoffs/hausfronten` des vollständigen Checkouts, mit Internet für Zeile zwei. Jeder Bildabruf läuft einzeln. Nach Abbruch dieselben Befehle mit erhaltenem Arbeitsordner wiederholen. Lokal 149 bzw. 162 Sekunden CPU-Verarbeitung für rund 520 MB Bilddaten im RAM. Mit durchschnittlich 6,47 s je Abruf in der Zwölferprobe sind rund 12 Minuten insgesamt zu erwarten. Die tatsächliche Laufzeit hängt vor allem vom Netz ab.

```bash
python test_hausfronten.py -v
python messen.py fronten.json --ziel /kaggle/working/stand
python test_hausfronten.py --auswerten /kaggle/working/stand/lauf.json --ziel /kaggle/working/stand --kontrolle
```

Offline genügt Zeile drei mit `--auswerten lauf.json`. Getestet mit Python 3.12, NumPy 2.3.5, SciPy 1.17.0 und Pillow 13.0.0. Die Zusatzkontrolle nutzt Shapely, OpenCV, PyArrow und Torch auf der CPU. Geometrie für Amsterdam vereinfacht und umgerechnet aus [© 3DBAG by tudelft3d and 3DGI](https://docs.3dbag.nl/en/copyright/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
