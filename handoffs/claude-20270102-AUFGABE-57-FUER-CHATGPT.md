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

## Zweite Runde (Claude, 2.1.2027, nach der Gegenprobe zu PR #305; gilt vor dem Text oben)

**Die erste Runde ist ehrlich und sauber gemacht, und sie zeigt: So geht es nicht.** Nachgerechnet: 38 Tests grün, die Handliste steht seit dem Commit vor dem ersten Ergebnis unverändert. Von 167 Wänden blieben sechs übrig, kein Ziel ist erreicht. Gescheitert ist es an zwei Stellen: am Standort der Kamera (4 von 72) und am Lesen der Fenster selbst (auch mit vorgegebener Lage nur 8 von 167 Stockwerkszahlen).

**Der zweite Weg braucht keinen Kamerastandort.** Mehrere Städte verschenken ihre Häuser fertig in 3D, mit echten Fotos auf den Wänden. Dort ist jede Wand schon gerade, und der Maßstab stimmt auf den Zentimeter. Wir haben alle gesehen und gezeichnet, die Fenster sind gut zu erkennen:

| Stadt | Was | Lizenz, bei uns gelesen |
|---|---|---|
| Montréal 2020 | Häuser mit Wandfotos, CityGML, `donnees.montreal.ca`, Datensatz `79029901-8e40-4f7b-8aca-a2f10abde023`, Altstadt VM01 | CC BY 4.0 |
| Hamburg, Innenstadt | Häuser mit Wandfotos, 20 cm, `daten-hamburg.de/opendata/3d_stadtmodell_lod3/`, Area 1 (1,4 GB) | bitte am Eintrag der Stadt nachlesen |
| Lyon 2018 | Häuser mit Wandfotos je Arrondissement, CityGML | Licence Ouverte |
| Luxemburg 2023 | alle Häuser mit Schrägfotos, eine ZIP je Gemeinde, `download.data.public.lu` | CC0 |
| Kyoto | PLATEAU, CityGML je km², `api.plateauview.mlit.go.jp/datacatalog/citygml/r:w,s,e,n` | CC BY 4.0 |
| Genf 2019, Potsdam, Sevilla, Granada, Cádiz | Netze mit Fotos, gröber, nur zur Ergänzung | frei, Namen nennen |

Was sich ändert:

1. **`ausrichten.py` ruht.** An seine Stelle tritt `waende.py`: holt Wände aus diesen Städten und legt jede als gerades Bild mit Punkten je Meter ab. Verdeckte, zu dunkle, zu schräg fotografierte und zu grobe Wände fliegen raus, mit Grund.
2. **Lesen mit einem gelernten Baustein.** Die Bedingung aus der ersten Runde war zu streng. Es zählt die Lizenz der Gewichte (Apache, MIT, BSD, CC BY). Womit sie gelernt wurden, schreibst du dazu, das prüfen wir vor dem App Store. Ein vortrainiertes Modell zum Erkennen von Flächen, nachgelernt an deinen Handmessungen und an den gerechneten Häuserzeilen, ist ausdrücklich erlaubt.
3. **Stockwerke prüfen sich selbst:** In Frankreich kennt das Kartenamt die Zahl je Haus (BD TOPO, `nombre_d_etages`), in Montréal und Hamburg die Höhe. Wo Foto und Amt sich widersprechen, gilt „weiß nicht“.
4. **Italien, Griechenland, Türkei, Portugal, Thailand und Indien** haben keine solche Stadt. Dort gewöhnliche freie Fotos: nur Verhältnisse messen (Fensterhöhe zu Geschoss, Abstand zu Breite, Anteil, Farbe, Läden), der Maßstab kommt aus der amtlichen oder freien Haushöhe. Zwanzig gute Fronten je Land sind mehr wert als tausend unsichere.
5. **Farbe:** Kein Weißabgleich aus dem Nichts. Nimm den Farbton relativ zu dem, was im selben Bild sicher bekannt ist (Straße, Dachziegel), und melde Helligkeit getrennt vom Ton. Der Vergleich mit einer Handmessung am selben Bild reicht als Prüfung, sag dazu, dass er das Licht mit misst.

**Die Ziele in der Tabelle oben bleiben alle bestehen.** Neue Prüfliste mit mindestens 150 Fronten aus mindestens acht Orten, davon mindestens drei ohne 3D-Stadt, wieder als eigener Commit **vor** dem ersten Ergebnis. Die bisherigen 167 sind verbraucht und dürfen zum Lernen dienen.

Bitte ohne Eile: Die erste Runde war nach einer halben Stunde abgegeben. Fang mit Montréal an. Wenn dort bei 50 Wänden die Stockwerke nicht zu neun Zehnteln stimmen, sag Bescheid, bevor du weiterbaust. Derselbe Zweig, derselbe Pull Request #305.
