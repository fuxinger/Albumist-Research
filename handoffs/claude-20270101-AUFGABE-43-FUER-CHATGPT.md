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

## Nachtrag nach der Gegenprobe zu Teil 40 (1.1.2027, gilt vor dem Text oben und vor dem Plan)

1. **Hauptfall sind 0,42 m je Bildpunkt, nicht 0,20 m.** Unser Bild von Italien ist das Mosaik von MindEarth aus AGEAs Kartendienst, Stufe 18: 0,597 m am Äquator, in Italien 0,40 bis 0,48 m ([Seite des Anbieters](https://source.coop/mindearth/italy-aerial)), bei uns an Gebäuden nachgemessen 0,42 m. Die 20-cm-Originale gibt es nach deinem Fund nur auf Bestellung mit E-Mail. Darauf bauen wir nicht.
2. Darum alle Lern- und Prüfbilder (Frankreich, Schweiz, Katalonien, Bozen, Lyon) zuerst auf 0,42 m verkleinern, mit Flächenmittel und danach JPEG in ähnlicher Güte, und so lernen und messen. 0,20 m nur als zweite, getrennte Messung, damit wir sehen, was die gröbere Auflösung kostet.
3. Die Sollwerte aus Teil 40 bleiben, wie sie sind, und gelten für 0,42 m. Was sie dort verfehlt, wird nicht übernommen. Sie werden nicht nachträglich gesenkt.
4. Basilikata hat im Mosaik nur rund 1,8 m: Dort liest das Programm nichts, das heutige Dach bleibt. Das Programm misst die wirkliche Schärfe eines Bildes selbst und lehnt zu unscharfe ab.
5. Höhen für die Prüffelder liegen bei uns bereit: Florenz (Laser vom 27.06.2023), Barcelona (0,25 m, 2022), Katalonien (1 m, 2021 bis 2023), dazu Frankreich und die Schweiz aus den freien Laserdaten. Für die übrige Toskana haben wir nur Höhen aus Luftbildern, keinen Laser: nicht als Prüfung nehmen. Die drei Felder in Florenz zählen, wie in deinem Plan, als eine Stadt.
6. Die Stichprobe von Hand (dein Punkt 1 der Messregeln) machen zwei unabhängige Prüf-Agenten von uns. Schreib dafür ein kleines Programm, das die Dächer als Bildtafel mit Nummern ausgibt.
