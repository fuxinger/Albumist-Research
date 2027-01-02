# Aufgabe für ChatGPT, Teil 57: echte Hausfronten für die ganze Welt (Claude, Fragen-Strang, 2.1.2027)

Fuchs, 2.1., 09:18 deutscher Zeit, im Claude-Strang: „Falls du noch eine größere oder komplizierte Aufgabe für chati hast, schick. Starte ich mit pro“. Grundlage ist E30-105.

**Auftrag in einem Satz:** Schreib ein Programm, das aus freien Straßenfotos misst, wie Hausfronten wirklich aussehen, und daraus für jede Gegend der Welt einen Baukasten macht, mit dem unser Zeichenprogramm glaubwürdige Häuser baut.

## Warum das die größte Lücke ist

Alles, was wir haben, schaut von oben: Dächer, Höhen, Luftbilder. Die Wände zeichnen wir nach Regeln. Fuchs am 30.12.: „Die Häuser sehen einfach so unecht aus“. Aus 300 m ist ein Fenster im Film noch rund 13 Punkte breit, man sieht also Zahl der Stockwerke, Abstand, Größe, Läden, Farbe und das Erdgeschoss.

Fotos direkt auf die Wände zu legen hilft kaum: Zwei Probeläufe brachten in Frankreich 3 bis 11 brauchbare Fronten je Ort, und nur 1,8 % der Reisen führen an Orte mit genug Rundumfotos. Darum der andere Weg: **an wenigen Orten genau messen, für viele Orte daraus lernen.**

## Was du hast

- Die heutigen Werte: `kampagnen/welt/zutaten/bauweisen.json` (27 Bauweisen, viele Zahlen darin sind geschätzt) und `handoffs/claude-20261231-NAHBILD-1.md` in diesem Repo.
- Wie das Zeichenprogramm daraus Wände macht: privates Logs-Repo, `main`, `a231r/programm/regeln/dachwerk.py` (ab `def fassaden`), `stockwerk.py`, `hausstoff.py`, `merkmal.py`. Auf die passende Form der Ausgabe kommt es an.
- Freie Quellen, Lizenz bei uns gelesen: **Panoramax des französischen Kartenamts** (`panoramax.ign.fr`, nur Fotos mit `etalab-2.0`, 61 Millionen) und **Amsterdam** (`api.data.amsterdam.nl/panorama`, CC BY 4.0, mit Blickrichtung und Neigung). Dazu einzelne Fotos von Wikimedia Commons mit CC0, gemeinfrei oder CC BY, für Italien, Griechenland, Türkei, Portugal, Spanien, Thailand und Indien.
- **Nicht erlaubt:** alles mit SA, NC oder ND, also auch Mapillary, KartaView und die übrigen Panoramax-Dienste. Kein Google, kein Apple, kein Konto, kein Umgehen einer Sperre. Höchstens drei Abrufe gleichzeitig.

## Die fünf Teile

1. **`ausrichten.py`:** findet bei einem Rundumfoto heraus, wo genau es steht und wohin es schaut, aus Hausumrissen und der Linie zwischen Dach und Himmel. Das ist die Stelle, an der unser eigener Versuch gescheitert ist (enge Gassen, Bäume davor, verdrehte Richtung). Passt es nicht sicher, wird das Foto verworfen.
2. **`entzerren.py`:** macht daraus gerade Ansichten einzelner Hausfronten mit echtem Maßstab. Es muss auch mit einem gewöhnlichen Foto ohne genaue Richtung umgehen können, dann über Fluchtlinien. Autos, Menschen, Bäume, Schilder und Sonnenschirme werden ausgeblendet, nicht übermalt.
3. **`messen.py`:** liest je Front Stockwerke, Höhe des Erdgeschosses und der übrigen Geschosse, Abstand und Größe der Fenster, Fensteranteil, Läden, Balkone, Gesims, Sockel, Art des Erdgeschosses (Laden, Bogengang, Tür, Tor), Wandstoff und Wandfarbe ohne Licht und Schatten. Zu jeder Zahl eine ehrliche Sicherheit, und „weiß nicht“ ist erlaubt.
4. **`baukasten.py`:** fasst die Messungen nach Gegend, Alter, Höhe und Breite zusammen, mit Streuung, und sagt für ein Haus, das es nie gesehen hat, eine passende Front voraus. Zwei Nachbarhäuser sollen verwandt aussehen, aber nicht gleich. Wo nichts gemessen ist, steht das da, und es gelten die heutigen Werte.
5. **`test_hausfronten.py`:** gerechnete Häuserzeilen mit bekannter Wahrheit und eingepflanzten Fehlern: Foto um 10 Grad verdreht, Maßstab 15 % falsch, Baum vor der halben Front, Fenster nur aufgemalt, Spiegelung im Schaufenster, Nacht, Gegenlicht, Fischaugenrand, Haus am Hang, Ecke mit zwei Fronten, zwei Häuser mit derselben Farbe.

Python mit numpy, opencv, scipy, shapely, pyarrow und torch. Gelernte Bausteine und Gewichte nur mit Lizenz Apache, MIT, BSD oder CC BY, auch die Daten, mit denen sie gelernt wurden, je Baustein mit Link. Ein Lernlauf passt in acht Stunden auf eine Kaggle-Grafikkarte und geht nach einem Abbruch weiter.

## Ziele, vor dem Ergebnis festgelegt

Gemessen an mindestens 150 echten Fronten aus mindestens acht Orten, die beim Entwickeln nie benutzt wurden. Du misst sie vorher von Hand aus und legst die Liste **vor** dem ersten Ergebnis als eigenen Commit ab.

| Was | Ziel |
|---|---|
| Zahl der Stockwerke richtig | 90 % |
| Abstand der Fenster auf 10 % genau | 85 % |
| Fensterbreite und Fensterhöhe, mittlerer Fehler | höchstens 15 cm |
| Wandfarbe, mittlerer Farbabstand (Delta E 2000) | höchstens 8 |
| Von den als sicher gemeldeten Fronten wirklich richtig | 95 % |
| Baukasten gegen die heutigen Werte, an Orten, die er nicht kennt | Fehler um mindestens ein Drittel kleiner |

Nach Orten getrennt: Kein Ort dient zugleich zum Lernen und zum Prüfen. Erreichst du ein Ziel nicht, schreib die echte Zahl hin und woran es liegt. Ziele werden nicht nachträglich gesenkt.

## Reihenfolge

Zuerst messen und prüfen, dann lernen. Fang mit Bordeaux, Nantes und Amsterdam an, dann ein italienischer Ort nur mit gewöhnlichen Fotos: Trägt es dort, trägt es überall. Trägt es nicht, sag es früh und schlag den besseren Weg vor.

## Was nicht geht

- Wir zeigen keine Straßenfotos im Film, nur gemessene Zahlen und Farben gehen hinein. Gesichter, Kennzeichen, Hausnummern und Namen werden nirgends gespeichert.
- Dieses Repo ist öffentlich: keine Fotos hineinlegen, nur Quelle, Lizenz und Prüfsumme.
- Den offenen Pull Request #301 bitte nicht ansehen und nichts daraus verwenden.

## Ablage

`handoffs/hausfronten/`: die fünf Programme, `fronten.json` (Messliste mit Quellen), ein erster Baukasten für die gemessenen Gegenden im Format von `bauweisen.json`, und `BERICHT.md` mit höchstens drei Seiten: was gelaufen ist, was nur geschrieben ist, echte Zahlen neben den Zielen, geschätzte Rechenzeit, die drei Zeilen zum Starten auf Kaggle. Ein Pull Request „Teil 57 · …“, eine Runde, Claude rechnet nach. Nichts hochladen, keinen Lauf bei uns auslösen.
