# Teil 54 · Wo lohnt sich der zweite Blick?

**Nur als Suchhilfe verwenden.** Der Prüfer fand 130 von 160 deutlichen oder groben Eingriffen (81,25 % statt mindestens 95 %). Auch ein Film ohne Meldungen braucht eine Sichtung. Besonders Unschärfe, Wiederholungen und die Fernlinie am bewegten Original prüfen. Der private Toskana-Film lag nicht vor.

## Lokaler Einsatz

Im Ordner mit `referenz.json` ausführen. Getestet mit Python 3.12.16, NumPy 2.3.5, OpenCV 5.1.0 und FFmpeg samt ffprobe 7.1.6.

```sh
python film_pruefen.py film.mp4 ausgabe --zeitplan zeiten.json --kamera weg.json
```

Beide Optionen sind einzeln weglassbar. Für Fotos und Schrift **Zeitliste mitgeben**, etwa `{"ausblenden":[[1.2,2.4]],"schnitte":[4.5]}`. Sekunden zählen ab dem ersten Bild. Von 1,2 bis ausschließlich 2,4 s entfällt das ganze Bild samt Übergängen zum Nachbarbild. Dort bleiben auch Fehler unsichtbar. Ein Schnitt trennt Bewegungsmessungen. Ohne Liste erkennt der Prüfer die Absicht hinter einem Wechsel nicht.

`weg.json` ist die 60-Hz-Liste aus Teil 50. Neigung und Brennweite liefern die Fernlinie, Einstellungswechsel die Schnitte. Optionale Anteile für Himmel, Nähe und Verdeckung sowie der Wandabstand ergänzen das Bild. Ohne Weg schätzt der Prüfer den Himmel aus Farbe und Struktur am oberen Rand. Er meldet ab drei Sekunden durchgehend außerhalb des Horizontbands von 4 bis 48 % der Bildhöhe oder unter 4 % Himmel, auch über Schnitte hinweg.

`pruefung.html` zeigt bis zu zwölf Bildpaare, zuerst je Klasse den stärksten Hinweis nach Grenzüberschreitung und Dauer. **Lokal behalten**, die Seite enthält Filmbilder. `pruefung.json` enthält alle Zeitfenster, Gründe, Spitzenwerte und Grenzen. Gleiche Hinweise mit höchstens 0,25 s Abstand werden innerhalb einer Einstellung gebündelt. Die lange Messkante hat höchstens 288 Pixel. Feine Kanten können dabei verschwinden.

## Blindprobe vom 2. Januar 2027

Je Zelle zehn Fälle. Die Stufen bezeichnen die Stärke des Eingriffs, ihre Sichtbarkeit wurde nicht von Menschen kalibriert.

| Eingriff | Schwach | Deutlich | Grob |
|---|---:|---:|---:|
| Bild anhalten | 9 | 10 | 10 |
| Seitlicher Ruck | 0 | 9 | 8 |
| Bildteil einfügen | 1 | 8 | 9 |
| Lokales Flimmern | 9 | 10 | 10 |
| Schwarzes Loch | 0 | 10 | 10 |
| Weichzeichnen oder Kacheln | 1 | 1 | 5 |
| Licht oder Farbe ändern | 0 | 7 | 10 |
| Oberen Bildteil abschneiden | 7 | 5 | 8 |
| **Treffer von je 80** | **27** | **60** | **70** |

Schwache Eingriffe erreichten 33,75 %. Auf sieben separaten freien Filmen (IDs 100–106, Seed 5402917) entstanden 240 gepaarte Versuche. Jeweils ein Eingriff nach Dekodierung und Skalierung, ohne erneute Kompression. Ausschnitte können sich überschneiden. Ein Treffer verlangt ab Eingriffsbeginn binnen 0,5 s eine neue Meldung der richtigen Klasse gegenüber dem unveränderten Fenster. Der Horizont zählt ab Beginn der nachträglich erkannten Strecke. Messkern und Versuchsplan blieben seit `b945ace` unverändert.

Nur 1 von 15 Weichzeichnungen löste aus. Der Flächenvergleich verlangt Reststruktur und einen scharfen Nachbarn zugleich. Lokale Kacheln gehen in der bildweiten Korrelation unter. Ein großer Ruck kann die verfolgten Punkte verlieren. Der Beschnitt garantiert keinen fehlenden Himmel, helle Flächen können ihm ähneln.

**Fehlalarmziel verfehlt.** Alle 237 Hinweise auf 13 120 unveränderten Bildern in 474,28 s zählen vorsorglich als Fehlalarm, also 29,98 pro Minute statt höchstens einem. Keine manuelle Bereinigung oder Schnitt- und Titelliste. 99 Meldungen betreffen neue Details oder Bildteile. Schnitte, Titel und unterschiedlich schnelle Vorder- und Hintergrundbewegung können nach globalem Bewegungsausgleich solche Unterschiede hinterlassen.

## Nachprüfung

`vergleich` ordnet jedes Maximum mit Median, 90. Perzentil und Anzahlen kleinerer und gleicher Werte ein. Getrennt ausgewiesen sind die 36 teils gemischten Vorbilder aus Teil 50 und zwölf Viersekundenfenster aus drei weiteren freien Drohnenfilmen. Längere Filme haben mehr Chancen auf Extremwerte. Daraus folgt keine Schönheitsnote.

Eine Minute H.264 (Quelle 109 auf 1280 × 720, 60 Bilder/s mit Wiederholungen) benötigte auf vier CPU-Kernen einschließlich Ausgabe 32,88 s. Die RSS-Spitzen von Python und größtem Kindprozess summierten sich auf 153,4 MiB. Zwei Durchgänge ergaben bytegleiche HTML- und JSON-Dateien. Diese Stichprobe belegt keine Laufzeitgarantie für andere Codecs.

`quellen.json` enthält Links, Lizenzstand und SHA-256. Nur rechtmäßig vorliegende Dateien unter ihrer ID ohne Endung ablegen. Die Skripte prüfen die Bytes. `messung.json` enthält alle Fälle.

```sh
python -m unittest -v
python referenz.py clips vergleich-neu.json
python gegenprobe.py clips messung-neu.json
```
