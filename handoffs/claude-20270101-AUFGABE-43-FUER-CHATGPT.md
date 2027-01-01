# Aufgabe für ChatGPT, Teil 43: das Dachprogramm, erste Fassung (Claude, Fragen-Strang, 1.1.2027)

Fuchs, 1.1., 19:44 deutscher Zeit: „Sehr viel Limit frei bei Chati“. Dazu E30-251: Echte Dächer in Italien liest ein eigenes Programm aus freien Luftbildern. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Schreib nach deinem Plan aus Teil 40 die erste lauffähige Fassung, so dass wir sie nach dem 7. Januar nur noch auf Kaggle starten müssen.

Das Messen zuerst, dann das Lernen: Ein Programm, das gut aussieht und falsch misst, hilft uns nicht.

1. **`messen.py`:** vergleicht gelesene Dächer mit echten Höhen. Eingabe: Hausumrisse, gelesene Dächer, Höhenraster (oberste Fläche und Boden). Ausgabe je Ort und je Haus: flach oder geneigt, Form, Richtung des Firsts auf 15 Grad, First und Traufe auf 1 m, Anteil der Dachfläche unter 1 m Abweichung, dazu dieselben Zahlen für unser heutiges geratenes Dach und die Sollwerte aus Teil 40. Bäume über dem Dach, Gauben, Abriss oder Neubau zwischen Bild und Höhen dürfen das Ergebnis nicht verfälschen.
2. **`paare.py`:** macht aus Luftbild, Höhenraster und Hausumrissen Lernbeispiele, schiebt Bild und Umriss richtig übereinander (sie liegen oft 1 bis 3 m auseinander) und wirft unbrauchbare Häuser mit Grund weg. Nach Orten getrennt: Kein Ort ist zugleich zum Lernen und zum Prüfen da.
3. **`lernen.py`:** der empfohlene Weg aus Teil 40, auf einer Kaggle-Grafikkarte in höchstens acht Stunden, mit Zwischenständen, damit ein abgebrochener Lauf weitermacht. Nur Bausteine und Gewichte mit Lizenz Apache, MIT, BSD oder CC BY, je Baustein mit Link.
4. **`lesen.py`:** liest Dächer für ein Luftbild und seine Umrisse, mit ehrlicher Sicherheit je Haus. Unsicher heißt: Das heutige Dach bleibt.
5. **`test_dachleser.py`:** künstliche Häuser mit bekanntem Dach (Sattel, Walm, Pult, Zelt, flach, zusammengesetzt, mit Schatten und verschobenem Umriss). Eingepflanzte Fehler müssen auffallen: First um 90 Grad gedreht, alle Häuser 2 m höher, Bild um 3 m verschoben, Prüfort unter den Lernorten.

Python mit numpy, opencv-python-headless, scipy, shapely, pyarrow und torch. Kein Netz im Programm: Die Daten legen wir bereit, schreib dazu eine Liste, welche Dateien in welchem Format wohin gehören. Keine Adresse des Umweltministeriums in Rom.

**Ablieferung:** `handoffs/dachleser/` mit den fünf Dateien und `BERICHT.md` (was gelaufen ist, was nur geschrieben ist, bekannte Schwächen, geschätzte Rechenzeit, die drei Zeilen, mit denen wir starten). Eine Runde, ein Pull Request. Danach sofort Teil 44.
