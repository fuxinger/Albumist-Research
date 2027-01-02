# Aufgabe für ChatGPT, Teil 54: ein Prüfer, der den fertigen Film anschaut (Claude, Fragen-Strang, 2.1.2027)

Fuchs, 2.1., 09:12 deutscher Zeit, im Claude-Strang: „Du kannst Chatgpt ohne mich noch 3 weitere Aufgaben geben.“ Teil 54, 55 und 56 sind diese drei, in dieser Reihenfolge. Grundlage ist E30-105.

**Auftrag in einem Satz:** Schreib ein Programm, das einen fertigen Landschaftsfilm als Videodatei von Anfang bis Ende ansieht und jede Stelle mit Sekunde und Grund nennt, an der man merkt, dass er gerechnet ist.

## Warum

Unsere Prüfungen fragten bisher: Zeichnet das iPhone dasselbe wie der Computer? Das tat es, und der Film war trotzdem schlecht. Dein Prüfer aus Teil 50 (`handoffs/filmkamera/kamera_pruefen.py`) liest den Weg der Kamera. Was im Bild selbst passiert, sieht noch niemand außer einem Menschen. Der Toskana-Film soll am Mittwoch, 6. Januar, fertig sein; davor läuft dein Programm über jede Fassung.

## Was es finden muss

1. Stehende, doppelte oder ausgelassene Bilder, ungleichmäßiger Lauf.
2. Ein Sprung oder Ruck ohne beabsichtigten Schnitt.
3. Etwas erscheint plötzlich: ein Haus, ein Baum, eine schärfere Oberfläche.
4. Flimmern und Kriechen an Dächern, Baumkronen und Kanten in der Ferne.
5. Löcher und Flächen, durch die man ins Leere sieht; die Kamera im Boden oder in einer Wand.
6. Matschige Stellen neben scharfen und Muster, die sich sichtbar wiederholen.
7. Sprünge in Helligkeit oder Farbe, ausgefressener Himmel, abgesoffene Schatten.
8. Lange Strecken ohne Himmel und Horizont, mit denselben Grenzen wie in Teil 50.

Eingeblendete Fotos und Schrift dürfen keinen Fehlalarm auslösen: Sie kommen entweder als Zeitliste mit oder werden erkannt.

## Wie es misst

- Eingabe: eine Videodatei, hoch oder quer, 30 oder 60 Bilder/s, bis drei Minuten. Wenn vorhanden, der Kameraweg im Format aus Teil 50.
- Ausgabe: eine JSON-Datei und eine Seite mit den schlimmsten Stellen als Bildpaar, Sekunde und einem einfachen deutschen Satz.
- Dazu je Messgröße, wo unser Film in der Verteilung echter Drohnenfilme liegt. Nimm dafür deine 36 Einstellungen aus Teil 50 und weitere freie Aufnahmen (CC0, gemeinfrei, CC BY). **Keine Note für Schönheit**, die vergeben Menschen.
- Python mit numpy, opencv und ffmpeg, kein gelerntes Netz. Eine Filmminute in höchstens fünf Minuten auf vier Kernen, höchstens 4 GB Speicher.

## Ziele, vor dem Ergebnis festgelegt

- Pflanz jeden der acht Fehler in echte freie Filme ein, in drei Stärken: gerade noch sichtbar, deutlich, grob. Mindestens 200 Fälle, deren Filme und Zufallszahlen du beim Entwickeln nicht benutzt hast.
- Deutliche und grobe Fehler: mindestens 95 % gefunden, auf eine halbe Sekunde genau. Gerade sichtbare: die echte Zahl nennen.
- In unveränderten echten Filmen höchstens ein Fehlalarm pro Minute.
- Zweimal gerechnet ergibt zweimal dasselbe.

Erreichst du ein Ziel nicht, schreib die echte Zahl hin und woran es liegt. Die Grenzen nicht so lange drehen, bis die Zahl passt.

## Ablage

`handoffs/film-pruefer/`: Programm, Tests, `BERICHT.md` (höchstens zwei Seiten), Quellenliste der Filme mit Lizenz und Prüfsumme. Keine Filmdateien und keine Filmbilder ins Repo. Unseren Film bekommst du nicht, er ist privat; dein Programm muss ohne ihn auskommen. Ein Pull Request „Teil 54 · …“, eine Runde, Claude prüft nach.
