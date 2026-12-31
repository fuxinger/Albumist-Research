# Aufgabe für ChatGPT, Teil 38: ein Messprogramm „Zeichnung neben echtem Luftbild“ für kleine Städte (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 20:48 deutscher Zeit: „Du kannst chatgpt nach dieser Aufgabe  noch 3 sinnvolle aufgsben geben“. Dies ist die zweite. Dazu sein Wunsch vom selben Abend, dass eine Kleinstadt die Referenz für alle Kleinstädte wird. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Schreib ein Programm, das unsere gezeichnete Stadt mit dem echten Luftbild desselben Quadrats vergleicht und für jede Eigenschaft eine Zahl nennt, damit wir vor und nach jeder Änderung sehen, ob es wirklich besser wird und nirgends schlechter.

## Eingaben

Privates Repo `fuxinger/Albumist-Research-Logs`, Zweig `claude/teil-36-fuer-chatgpt`, Ordner `orte/`. Je Ort `unser-bild-von-oben.jpg` und `luftbild-gleiches-feld.jpg` (dasselbe Quadrat, 700 m, 1.800 Punkte, Norden oben), dazu die Karten- und Amtsdaten wie in Teil 36 beschrieben. Neu ist **`orte/fuessen/`**, eine Kleinstadt mit zwei Quadraten: Altstadt und Wohnviertel (kommt heute Abend, `LIESMICH.md` dort nennt die Mitten). Füssen ist der Übungsort. Ettal ist ein Dorf, München eine Großstadt, Neuschwanstein Wald und Fels: Dort muss das Programm laufen und darf nichts Unsinniges melden.

Unser Bild ist aus 2.700 m Höhe mit einer Kamera aufgenommen, das Luftbild ist entzerrt. Hohe Dinge kippen bei uns am Rand also ein wenig nach außen. Sonne, Jahreszeit und Helligkeit sind verschieden. Beides darf nicht als Fehler zählen.

## Was gemessen wird

| Eigenschaft | Woran |
|---|---|
| Dachfarbe | je Hausumriss: Abstand der Farbe nach Abgleich der Beleuchtung, Anteil der Häuser innerhalb einer Grenze, die du begründest |
| Straßen | Breite an Querschnitten, Helligkeit und Farbton des Belags |
| Hof und Einfahrt | Anteil befestigter Fläche im Umkreis von 15 m um jedes Wohnhaus |
| Gärten | Anteil Rasen, Büsche und Bäume zwischen den Häusern, Größe der Kronen, Lücken |
| Hecken | Meter Hecke je Grundstück, grob |
| Autos | am Straßenrand je 100 m Wohnstraße, und in Einfahrten |
| Pools | Zahl und Lage, aus der Karte und als türkise Fläche im Luftbild |
| Solar | Zahl der Dächer mit Solarfeldern |
| Wald und Wiese am Ortsrand | Anteil und Verlauf der Kante |

Was sich nicht verlässlich messen lässt, meldest du als „ungeprüft“ und nie als gut. Jede Zahl bekommt eine geschätzte Ungenauigkeit.

## So muss es sich beweisen

- **Eingepflanzte Fehler:** Das Programm bekommt absichtlich verfälschte Fassungen unseres Bilds, zum Beispiel alle Dächer grau, Straßen doppelt so breit, Bäume weg, 200 Autos dazu, Bild um 5 m verschoben. Jede Verfälschung muss genau die richtige Zahl verschlechtern und die anderen fast in Ruhe lassen.
- **Luftbild gegen sich selbst** ergibt überall die Bestnote, auch leicht heller oder um 2 m verschoben.
- Höchstens eine Minute je Ort, höchstens 2 GB Speicher, nur numpy, opencv-python-headless, scipy, shapely und pyarrow, kein Netz.

## Ablieferung

`handoffs/zeichen-fix/messprogramm/`: `stadtvergleich.patch` (neue Dateien `a231r/programm/hilfen/stadtvergleich.py` und `test_stadtvergleich.py`, ein Aufruf mit zwei Bildern und dem Ordner des Orts, Ausgabe als Tabelle und JSON, dazu ein Bild mit den zehn schlechtesten Stellen) und `BERICHT.md` mit den Zahlen aller Orte und den drei größten Unterschieden in Füssen, jeweils mit der wahrscheinlichen Ursache im Zeichenprogramm. Bilder und Daten der Orte bleiben im privaten Repo und kommen nicht in den Bericht.

Eine Runde. Danach sofort Teil 39.
