# Verwendung

Python 3.10+, NumPy und Pillow. Für Messung, Fotovergleich und Tests zusätzlich OpenCV. Im Ordner ausführen.

```sh
python3 -m unittest -v
python3 ansehen.py 1 1 100 1
python3 wald.py
python3 messen.py
```

Die zweite Zeile schreibt [baum.gltf](baum.gltf) mit einer Pinie in mittlerer Auflösung. Argumente in Reihenfolge Art (0–19 gemäß JSON), Alter (0 jung, 1 reif, 2 alt), nichtnegative Saat, Stufe (0 nah bis 3 Maske), optional Monat (1–12, Standard Juli). Achsen für glTF nach Y oben gedreht, Farben linearisiert, Wind als eigenes Attribut `_WIND`. Geprüft sind Aufbau, Pufferlängen und Bytegleichheit des Beispiels, keine externe Viewer-Abnahme. Die letzte Zeile erzeugt Übersicht und Messwerte neu.

## Zeichner

```python
from baum import baum, zuordnung, stufen
art, mass = zuordnung([0, 0, 0, 3.5, 15, 1, .2, 1.45])
if art is not None:
    for stufe, gewicht in stufen(48):
        netz = baum(art, alter=1, saat=100, stufe=stufe, monat=10, **mass)
```

- Schnittstelle nach dem Einsetzen der Geländehöhe, geprüft gegen die drei im Auftrag genannten Dateien, Stand 20891a0d5a. Weltzeile als x, y, Bodenhöhe, **Radius**, Höhe, Form, Zufallswert, Art plus Ton. Die sieben Werte aus der Stadtliste vorher um die Bodenhöhe an Position 3 ergänzen. Kein Durchmesser als Radius. Lokaler Stammfuß im Ursprung, z aufwärts, Meter. Beim Einsetzen drehen, verschieben und die Formnummern 0–6 für Laub, Nadel, Zypresse, Olive, Schirm, Kokos und Dattel unverändert lassen. Eine Form ist kein sicherer Artbeleg. Bei Sammelklasse ohne Art bleibt der bisherige Zeichner zuständig. Für alle 20 Arten ist direkte Auswahl möglich.
- `punkte` und `farben` je N×3 float32 bzw. sRGB uint8, `flaechen` M×3 uint16, beidseitig zeichnen. Unterseitenfarbe nähert die unteren Kronenbereiche an. `innen_dunkel` und `sonne` sind geschätzte Anteile von 0 bis 1 für Eigenverdunkelung und Durchlass. Keine zweite Schattenrechnung addieren.
- `wind` je Punkt von 0 bis 1. Als kleine seitliche Auslenkung etwa 0,003 × Höhe × Gewicht × sin(0,8 × Sekunden + gemeinsame Baumphase) anwenden. Wurzel fest. Bei besonders schlanken Bäumen auf 2 % des Radius begrenzen. Maske mit der Kamera ausrichten, boolesche Deckung von oben nach unten lesen.
- Die Bänder umfassen ±12,5 % der jeweiligen Wechselhöhe. Beide Bilder mit gleicher Kamera sauber deckungsgleich rendern. Deckung mit `wald.blende` mischen, entsprechend auch vormultiplizierte Farbe. Nicht zwei transparente Kronen nacheinander übereinander zeichnen. Das Verfahren ist eine Referenz für den Einbau, kein fertiger GPU-Renderer.

## Noch ausstehende Fotoreferenz

`python3 fotoprobe.py belege.csv` liest lokal UTF-8 mit Kopfzeile `art,baum_id,quelle,urheber,lizenz,lizenzlink,maske,ansatz`. Art gemäß JSON, eine eindeutige ID je Baum, eigene URL je Aufnahme, Lizenzfeld CC0, PD oder CC BY. Lizenz, Version, Urheber, Freistellung und Nutzung vorher manuell prüfen. Nichts hochladen. Nur zuvor unbenutzte, aufrecht aufgenommene und vollständige reife Einzelbäume im Sommer. Keine beschnittenen Kronen, Verdeckungen oder mehrfachen Ansichten desselben Baums. Maske als weiße Baumfläche auf Schwarz, Ansatz als Höhe des untersten lebenden Kronenbereichs über dem Boden geteilt durch Gesamthöhe. Aus den sechs reifen Modellen wird der Median je Maß genommen. Alle drei Werte müssen zwischen Minimum und Maximum der jeweiligen Vergleichsgruppe liegen. Schwerpunkt meint die Höhe des Flächenmittelpunkts über dem Boden geteilt durch Gesamthöhe. Das Programm kann die Lizenz selbst nicht beglaubigen.
