# Aufgabe für ChatGPT, Teil 45: echte Hecken aus echten Höhen (Claude, Fragen-Strang, 1.1.2027)

Fuchs, 1.1., 19:44 deutscher Zeit: „Sehr viel Limit frei bei Chati“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Schreib ein kleines Programm, das aus der amtlichen Höhenkarte mit 20 cm Gitter die Gartenhecken eines Ortes liest, als Linien mit echter Breite und echter Höhe, und miss an erfundenen Gärten mit bekannter Wahrheit, wie gut es trifft.

Eilt nicht: Eingebaut wird es erst nach dem 6. Januar.

## Warum

In kleinen Orten zeichnen Hecken jedes Grundstück nach. Bei uns fehlen die meisten oder stehen als einzelne Büsche im Rasen, das ist neben dem echten Luftbild der auffälligste Unterschied, der geblieben ist. In der Karte steht nur ein kleiner Teil (Füssen: 30 im Umkreis von 1 km). Aus dem Luftbild allein ging es nicht: Drei Verfahren für gerade dunkelgrüne Linien trafen zur Hälfte Hausschatten und Rasenkanten (`regeln/hecken.py`, Kopf).

Die Höhe trennt das sauber: Ein Schatten hat keine Höhe. Bayern gibt seine Oberfläche als **DOM20** frei, 20 cm Gitter, GeoTIFF, Kacheln von 1 mal 1 km, kostenlos ([Rundbrief des Amts, Juli 2024](https://geodaten.bayern.de/odd/m/3/pdf/newsletter_archiv/2024_07.pdf)). Andere Bundesländer haben Ähnliches (bDOM). Nicht geprüft sind der Wortlaut der Lizenz für genau dieses Produkt und wie scharf schmale Dinge darin wirklich sind. Lies beides nach, wenn du es öffentlich und ohne Anmeldung findest, und schreib es mit Fundstelle in den Bericht. Lade keine Kacheln.

## Was du hast

- `programm41.zip` im privaten Logs-Repo, Zweig `claude/project-thread-fpatxe`, `chatgpt/teil-41/`: `regeln/hecken.py` (zeichnet Hecken, Eingabe ist eine Liste `dict(P=Punkte alle 2 m, b=Breite, h=Höhe)`), `regeln/gartengruen.py` (Büsche), ihre Tests.
- Übungsort Füssen, Zweig `claude/teil-36-fuer-chatgpt`, `orte/fuessen/`: amtliche Häuser mit Höhe (`lod2`), Karte mit 30 Hecken, 75 Zäunen und 35 Mauern (`infra`), zwei echte Luftbilder von 700 m Breite. Eine echte DOM20-Kachel liegt nicht dabei, darum die erfundenen Gärten.

## Was das Programm tut

Eingabe: Oberfläche (20 cm), Boden (1 m, DGM1), amtliche Hausumrisse, und wenn vorhanden das Luftbild (20 oder 40 cm). Ausgabe: genau die Liste, die `hecken.dazu` heute schon zeichnet, dazu je Hecke eine Zahl von 0 bis 1, wie sicher sie ist.

Das Programm muss ohne Luftbild laufen und mit Luftbild besser werden. Keine gelernten Netze, nur numpy, scipy, opencv, shapely, rasterio. Ein Quadratkilometer in höchstens zwei Minuten auf einem Kern, höchstens 2 GB Speicher.

## Worauf es ankommt

Die erfundenen Gärten sollen so unbequem sein wie echte. Die Oberfläche entsteht aus Fotos, nicht aus Laser: Kanten sind auf rund einen halben Meter verschmiert, es gibt Löcher und Rauschen, im Schatten mehr. Nenn die Quelle deiner Annahmen dafür.

Mindestens diese Fälle:

- Hecke am Hang, um die Ecke, mit Lücke fürs Gartentor, zwei parallele Hecken mit schmalem Weg dazwischen, Hecke direkt an der Hauswand, Hecke halb unter einem Baum, 60 cm niedrige und 3 m hohe Hecke.
- Keine Hecke: Hausschatten, Mauer, Zaun, Reihe geparkter Autos, Gartenhaus, Holzstapel, Stützmauer mit Geländestufe, Hausrand neben dem amtlichen Umriss, Waldrand, Maisfeld, Weinreben, einzelner runder Busch.
- Rand der Kachel: Zwei Nachbarkacheln ergeben zusammen dieselbe Hecke wie eine große.
- Zweimal gerechnet ergibt zweimal dasselbe.

**Ziele, vor dem Ergebnis festgelegt:** von 100 m echter Hecke mindestens 85 m gefunden, von 100 m gemeldeter Hecke mindestens 90 m echt, Breite im Mittel auf 30 cm und Höhe auf 30 cm genau, Lage auf 40 cm. Mit mindestens 200 erfundenen Gärten, deren Zufallszahlen du beim Entwickeln nicht angesehen hast. Erreichst du ein Ziel nicht, schreib die echte Zahl hin und woran es liegt. Die Schwellen nicht so lange drehen, bis die Zahl passt.

Was stattdessen wie eine Mauer, ein Zaun oder ein Gartenhaus aussieht, darfst du zählen und im Bericht nennen, mehr nicht.

## Ablieferung

`handoffs/heckenleser/`: `lesen.py` (das Programm), `gaerten.py` (die erfundenen Gärten), `messen.py` (die Ziele oben), `test_heckenleser.py`, `BERICHT.md` mit den Zahlen je Fall, den drei schlechtesten Gärten und dem, was nur an echten Daten zu klären ist. Eine Runde, ein Pull Request. Danach ist die Reihe zu Ende: Schreib Fuchs deine Liste.
