# Aufgabe für ChatGPT, Teil 47: der Drohnen-Test (Claude, Fragen-Strang, 2.1.2027)

Fuchs, 2.1., 03:54 deutscher Zeit: „Mehr internationales Master Apple winner Niveau bitte“, 03:57: „Nicht zu tief stapeln hier!“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Bau den Test, der entscheidet, ob man unsere gezeichnete Landschaft für eine echte Drohnenaufnahme halten kann, und such die echten Fotos, gegen die sie antreten muss.

Der Film zeigt reale Orte aus der Luft, gezeichnet aus freien Geodaten. Ein Ort gilt künftig erst als fertig, wenn ein frischer Prüfer unsere Bilder nicht mehr sicher von echten Fotos unterscheidet und wenn er den Ort ohne Namen erkennt. Der Test muss ehrlich sein: Ein Test, den ein schwaches Bild besteht, schadet uns mehr als keiner.

## 1. Echte Fotos (`fotos.json`), zuerst

Zwei Listen, in dieser Reihenfolge:

- **Die 50 großen Ziele:** New York, San Francisco, Yosemite, Grand Canyon, Las Vegas, Havanna, Cartagena (Kolumbien), Rio de Janeiro, Buenos Aires, Cusco und Machu Picchu, London, Edinburgh, Paris, Amsterdam, Barcelona, Lissabon, Rom, Venedig, Prag, Athen, Santorin, Istanbul, Kappadokien, Jerusalem, Petra, Kairo mit Gizeh, Marrakesch, Fès, Sansibar Stone Town, Kapstadt, Dubai, Agra mit Taj Mahal, Jaipur, Varanasi, Kathmandu, Bangkok, Chiang Mai, Angkor, Luang Prabang, Hanoi, Hoi An, Singapur, Ubud, Hongkong, Peking, Shanghai, Kyoto, Tokio, Sydney, Queenstown.
- **50 ausgeloste Gegenden:** [claude-20270102-LOSE-47.json](claude-20270102-LOSE-47.json) enthält 90 Lose mit Rahmen in Grad. Geh der Reihe nach und nimm die ersten 50, für die es ein brauchbares Foto gibt. Notier jedes übersprungene Los mit Grund. Such dir keine schöneren Gegenden aus: Gerade die gewöhnlichen sollen hinein.

Je Ort zwei bis vier Fotos aus der Luft oder von einem hohen Punkt (Drohne, Hubschrauber, Ballon, Turm, Berg), Kamera ungefähr 50 bis 1.500 m über dem Boden. Nur CC0, gemeinfrei oder CC BY. Kein NC, ND oder SA. Die Lizenz liest du auf der Seite des Fotos selbst, nicht in einer Suchliste. Je Foto: Seite, Dateiadresse, Urheber, Lizenz mit wörtlichem Satz, Breite und Höhe, Aufnahmetag und Uhrzeit, falls genannt, geschätzte Kamera (Breite, Länge, Höhe über Boden, Blickrichtung, Neigung, Bildwinkel) mit deiner Sicherheit dazu, Wetter, und was im Bild nach dem Aufnahmetag anders sein könnte. Keine Fotos, auf denen Menschen erkennbar sind. Keine Bilddateien ins Repo, nur Angaben.

## 2. Das Programm (`drohnentest.py`)

Python 3.11, nur numpy und Pillow, kein Netz.

1. **Blind mischen:** Eingabe sind ein Ordner mit Zeichnungen, ein Ordner mit Fotos und eine Zuordnung je Ort. Ausgabe sind namenlose Bilder in ausgeloster Reihenfolge (fester Startwert) und ein Schlüssel in einer eigenen Datei, die der Prüfer nie bekommt.
2. **Nichts darf die Herkunft verraten außer dem Inhalt:** gleicher Ausschnitt und gleiche Größe, gleiche Kompression, keine Metadaten, keine Ränder, gleiche Dateinamen. Dazu eine Selbstprüfung: Ein einfacher Klassierer aus Dateigröße, Rauschen, Blockmuster, Schärfe und Farbzahl versucht, beide Gruppen zu trennen. Gelingt es ihm allein damit, warnt das Programm laut und nennt das Merkmal. Angleichen darf es nur, was nicht zum gezeichneten Bild gehört: Schlechte Zeichnungen dürfen dabei nicht weich und damit besser werden.
3. **Auswerten:** Der Prüfer gibt je Bild an: echt oder gezeichnet, Sicherheit von 0 bis 100, woran er es sieht, welcher Ort es ist. Ergebnis je Ort und gesamt: Trefferquote mit Unsicherheit, Erkennungsquote, die häufigsten Gründe. Schlag eine Regel für „bestanden“ vor und rechne vor, wie oft eine deutlich erkennbare Zeichnung (Trefferquote 75 % und 90 %) sie aus Zufall besteht, je nach Zahl der Bilder und Prüfer. Sag ehrlich, wie viele Bilder wir brauchen.
4. **Hinweise zum Verbessern:** Was unterscheidet die gezeichneten Bilder messbar von den Fotos desselben Orts? Helligkeit, Sättigung und Farbton in Licht und Schatten, Feinheit von nah bis fern, Dunst, Wiederholungen im Muster, leere Flächen. Nur Hinweise, kein Urteil.

## 3. Tests (`test_drohnentest.py`)

Mit erfundenen Bildern. Diese Fälle müssen dabei sein: Hoch- und Querformat gemischt; sehr verschiedene Größen; Foto mit Rahmen oder Datum im Bild; graues Bild; nur ein Bild je Ort; fehlende, doppelte oder leere Antworten; ein Prüfer, der immer „echt“ sagt; ein Prüfer, der alles errät, weil alle Zeichnungen dieselbe Größe haben (die Selbstprüfung muss das vorher melden); derselbe Startwert gibt dieselbe Reihenfolge. Eingepflanzte Fehler müssen auffallen: Schlüssel im Dateinamen, Metadaten geblieben, Zeichnungen weichgezeichnet, Quote vertauscht.

## Ablieferung

`handoffs/drohnentest/` mit `fotos.json`, `drohnentest.py`, `test_drohnentest.py` und `BERICHT.md` (was gelaufen ist, wie viele Orte Fotos haben, welche nicht, deine Regel für „bestanden“, bekannte Schwächen). Fang mit dem Programm und den ersten zehn Zielen an und lade das früh hoch, dann die übrigen Orte in denselben Pull Request. Eine Runde, ein Pull Request. Danach ist die Reihe zu Ende.
