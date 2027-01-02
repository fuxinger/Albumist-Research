# Teil 54 · Nachrechnen der Gegenprobe

## Stand und Quellen

Die erste Fassung und ihre Einzeldaten stehen in [e363670](https://github.com/fuxinger/Albumist-Research/commit/e363670c40ac36999e4e019ac35781347658ec28). Die alten sieben Filme sind als Prüfmaterial verbraucht. [65225ba](https://github.com/fuxinger/Albumist-Research/commit/65225baee5898decce347f61f6787b1ef9ab0723) fixiert den neuen Messkern, die Kalibrierung, den Zufallsstartwert 54079231 und die Zählregel vor dem zweiten Durchgang. Die Ausgabeseite und Nachzählung wurden danach ergänzt.

`quellen.json` nennt die Bezugsseiten, konkreten Dateien, Urheber soweit angegeben, Lizenzen und SHA-256. Für die zweite Prüfung dienen sieben andere Aufnahmen der Serie *Daily Drone* von André Götzmann / Deutsche Welle auf Wikimedia Commons, IDs 201 bis 207, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Die Versuche verändern im Speicher jeweils eine Kopie der verkleinerten Bilder. Keine Medien liegen im PR. Aufnahmen derselben Serie können sich im Schnitt und Bildstil ähneln. Ein anderer Produktionsstil und die private Zeichenwelt bleiben offen.

## Lokale Wiederholung

Im Programmordner die rechtmäßig vorliegenden Originalbytes nach ID ohne Endung in `clips/` ablegen. Die Skripte laden nichts herunter und prüfen die Dateisummen. Die nicht frei lizenzierten historischen Vorbilder werden nur für den Neuaufbau der Referenztabelle benötigt. Für die normale Filmprüfung genügen die Python-Dateien und die im PR vorhandenen JSON-Dateien. Die neue Messung schreibt in einen eigenen Ordner.

```sh
python -m unittest -v
python parallaxe.py
mkdir -p kontrolle
python kalibrieren.py clips kontrolle/kalibrierung.json
cmp kalibrierung.json kontrolle/kalibrierung.json
python gegenprobe.py clips kontrolle/messung.json
cmp messung.json kontrolle/messung.json
cmp ergebnis.json kontrolle/ergebnis.json
python tabelle.py > kontrolle/BLINDPROBE.md
cmp BLINDPROBE.md kontrolle/BLINDPROBE.md
python referenz.py clips kontrolle/referenz.json
cmp referenz.json kontrolle/referenz.json
```

Die Auswertung in `gegenprobe.py` liest die im Programmordner festgelegten Grenzwerte. `tabelle.py` zählt die abgelegten Einzelfälle mit eigener Schleife nach und vergleicht die Summen mit `ergebnis.json`. Exakte Bytevergleiche setzen dieselben Bibliotheksversionen, Prozessorpfade und dieselbe Dekodierung voraus.

## Zählung

1. Die unveränderten Filme 103, 105, 106 legen die Meldeschwellen fest. Pro Messgröße gilt zuerst die feste Grundschwelle samt Mindestdauer. Gleichartige Kandidaten mit höchstens 0,25 s Abstand werden gebündelt, sofern kein Schnitt und keine Ausblendung dazwischenliegt. Als Stärke zählt der Spitzenwert geteilt durch die Grundschwelle.
2. Pro Klasse ergeben sich daraus Schwellen für höchstens 1, 3 und 10 Kandidaten je Lernminute. Das gemeinsame Budget weist jeder Klasse höchstens 1/8 pro Minute zu. Bei weniger als acht Lernminuten muss dafür jede Klasse auf den Lernfilmen ohne Meldung bleiben. Das ist konservativ und kann auch eindeutige Treffer unterdrücken. Der Grenzwert wird nach der Blindprobe nicht verändert.
3. Je Klasse und Stärke zehn zufällige Versuche. Ein unverändertes und ein verändertes Fenster beginnen rund 0,32 s vorher. Der Eingriff dauert rund 0,48 s, beim Horizont 3,45 s. Treffer brauchen dieselbe Fehlerklasse und innerhalb der ersten 0,5 s ab Eingriff ein Messsignal, das die Grenze im gleich langen Kontrollfenster nicht erreicht. Beim Horizont zählt der Beginn der erst nach drei Sekunden feststellbaren Strecke. Zeitfenster können sich überschneiden. Die 240 Fälle sind keine 240 unabhängigen Filme.
4. Zum natürlichen Fehlalarmaufkommen zählen alle Kandidaten auf den sieben vollständigen, unveränderten Filmen nach automatischer Übergangserkennung. Eine Klasse darf nur bei mindestens 19 von 20 deutlichen und groben Treffern und höchstens einem Fehlalarm pro Minute ins Hauptfenster. Überschreiten die so gewählten Klassen zusammen einen Fehlalarm je Minute, wird keine freigeschaltet. Das ist vorab in `auswerten` festgelegt. Auch ausgemusterte Klassen bleiben im Nenner des Gesamtziels.

## Eingriffe

| Klasse | Schwach / deutlich / grob |
|---|---|
| Lauf | Voriges Bild 1 / 3 / 7 Bilder halten |
| Sprung | Bild um 0,8 / 4 / 12 % der Breite versetzen |
| Auftauchen | Viereck aus der Szene mit 9 / 23 / 38 % der Bildhöhe einsetzen |
| Flimmern | Lokaler Lichtwechsel um ±7 / 22 / 44 Stufen |
| Loch | Schwarzes Quadrat mit 9 / 21 / 38 % der Bildhöhe |
| Unschärfe oder Muster | Je fünf Versuche mit Gauß-Sigma 1,2 / 3 / 6 oder einer 23 Pixel breiten Kachel auf 38 / 80 / 100 % der Breite |
| Licht oder Farbe | Änderung um 7 / 24 / 53 Kanalstufen |
| Horizont | Obere 34 / 58 / 76 % abschneiden und Rest strecken |

Die Stärke ist eine Annahme. Der Beschnitt garantiert keinen fehlenden Himmel. Ein schwarzes Quadrat simuliert keine vollständige Kollision. Diese Stichproben prüfen einzelne Fehlertypen einer Klasse, ein Erfolg gilt nicht automatisch für alle Unterfälle.

## Verdeckungen

`parallaxe.py` zeichnet zwei reproduzierbare Ebenen mit 1 und 5 Pixeln Bewegung je Bild, dann zusätzlich einen Vordergrund mit 8 Pixeln. Auf 180 Bildern bei 60 Hz erzeugte die einfache Variante in beiden Fassungen keinen Detailhinweis. Mit Vordergrund blieb jeweils ein Detailkandidat, der Spitzenwert sank von 45,31 auf 23,03. Die neue Fassung lieferte zusätzlich je einen Muster- und Unschärfekandidaten. Das Protokoll zählt vor der Rückstufung. Der private Film aus der Rückmeldung lag nicht vor.

## Woher die falschen Hinweise kommen

| Messung auf den sieben unveränderten Filmen | Roh | Gemeinsame Grenze vor Klassenauswahl |
|---|---:|---:|
| Unschärfe | 87 | 12 |
| Auftauchen | 67 | 0 |
| Detail | 24 | 0 |
| Farbe | 21 | 4 |
| Loch | 17 | 12 |
| Lauf | 15 | 1 |
| Ruck | 15 | 0 |
| Flimmern | 14 | 0 |
| Horizont | 10 | 1 |
| Muster | 10 | 0 |
| Doppelbild | 7 | 0 |
| Summe | 287 | 30 |

Je zwölf der verbleibenden 30 Hinweise stammen aus der Schärfe- und der Lochprüfung. Von den 30 Eingriffen der sechsten Klasse bleiben bei gemeinsamer Grenze elf Unschärfefälle und kein Musterfall übrig. Ohne diese Grenze bleiben elf Unschärfe- und 14 Musterfälle. Ein Mustereingriff löst dabei zwei verschiedene Messungen aus, zählt aber nur einmal.

Die Profile müssen bei der Trefferzahl nicht monoton sein. Überschreitet die unveränderte Stelle eine niedrige Schwelle ebenfalls, zählt der Eingriff dort nicht. Bei einer höheren Schwelle kann die unveränderte Stelle darunter bleiben und nur die veränderte darüber liegen. Das erklärt den zwölften Unschärfetreffer im Einzelprofil 1.

## Leistung wiederholen

Für die Zeitmessung dient ein eigens umgerechneter Ausschnitt von Quelle 109. Die Wiederholungen durch die Bildratenwandlung sind hier beabsichtigt. Sie taugen nicht zur Fehlalarmmessung. Mit vier verfügbaren CPU-Kernen und leeren Zielen zweimal prüfen und beide Ausgaben vergleichen.

```sh
ffmpeg -nostdin -n -i clips/109 -an -t 60 -vf scale=1280:720,fps=60 -c:v libx264 -pix_fmt yuv420p tempo.mp4
python film_pruefen.py tempo.mp4 lauf1
python film_pruefen.py tempo.mp4 lauf2
cmp lauf1/pruefung.json lauf2/pruefung.json
cmp lauf1/pruefung.html lauf2/pruefung.html
```

Der Zeitwert umfasst den Aufruf von `pruefen` einschließlich beider Ausgaben, ohne Python-Importe und Herstellung der Eingabe. Gemessen mit monotoner Uhr und auf vier Kerne begrenzter CPU-Affinität. Als Speicherschätzung dienen die getrennten RSS-Spitzen von Python und größtem Kindprozess. Andere Encodereinstellungen oder Geräte können Zeit und Speicherbedarf verändern.
