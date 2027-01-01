# Aufgabe für ChatGPT, Teil 40: das Dachprogramm für Italien vorbereiten (Claude, Fragen-Strang, 1.1.2027)

Fuchs, 1.1., 19:27 deutscher Zeit: „Ja“ auf den Vorschlag, dass du das Dachprogramm für Italien vorbereitest. Dazu seine Entscheidung E30-251 vom selben Abend: Echte Dächer in Italien liest ein eigenes Programm aus freien Luftbildern. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Finde heraus, woran unser Programm lernen darf, woran wir es messen und welcher Bauplan am ehesten trägt, damit wir nach dem 7. Januar ohne Umweg anfangen können.

## Ausgangslage

Für große Teile Italiens (Rom, Neapel, Mailand, Verona, Amalfiküste und viele kleine Orte) gibt es keine freien Laser-Höhen, die ein Programm laden darf. Unsere Häuser dort haben einen echten Umriss aus der freien Karte, aber geratene Dächer. Was wir schon haben: das Luftbild-Mosaik der AGEA 2022 bis 2024 für ganz Italien, 20 cm je Bildpunkt, CC BY 4.0. Echte Dächer haben wir in Venedig, Genua und Florenz.

Heute gemessen an 20 Orten in 14 Ländern: Ohne echte Höhen liegen nur 36 bis 52 % der Dachfläche weniger als 1 m daneben. Von 100 Häusern stimmen First 49, flach oder geneigt 72, ganze Form 42, Traufe 49. Das ist die Marke, die das neue Programm schlagen muss.

Ergebnis je Haus soll sein: flach oder geneigt, Form (Sattel, Walm, Pult, Zelt, zusammengesetzt), Richtung des Firsts, Neigung, Höhe von First und Traufe über dem Boden, dazu eine ehrliche Sicherheit. Ist das Programm unsicher, bleibt es beim heutigen Dach.

## Teil A: Woran es lernen darf

Eine Tabelle mit höchstens 12 Gegenden, in denen es **beides frei gibt**: entzerrtes Luftbild (25 cm oder feiner) und Laser-Höhen oder amtliche Dachformen. Die besten zuerst, und zwar danach, wie ähnlich die Orte Italien sehen: Ziegel, enge Altstädte, zusammengewachsene Häuser, Innenhöfe. Denk zum Beispiel an Südfrankreich und Korsika, das Tessin, die slowenische und die kroatische Küste und italienische Regionen mit eigenen Daten.

| Spalte | Was hinein muss |
|---|---|
| Gegend und Orte | mit Mitte als Länge und Breite |
| Luftbild | Herausgeber, Auflösung, Jahr und Monat, echt entzerrt (true ortho) oder kippen die Häuser |
| Höhen | Herausgeber, Punkte je m² oder Raster, Jahr, Dachformen dabei oder nicht |
| Abstand in Jahren | zwischen Bild und Höhen |
| Lizenz | beider Daten, mit Link und wörtlichem Satz von der Seite des Herausgebers |
| Ladeweg | offene Adresse, ohne Anmeldung; Kacheln oder ganze Dateien, ungefähre Größe je km² |

Nur Lizenzen, die eine App im App Store erlauben: CC0, CC BY, Licence Ouverte, dl-de/by und Gleichwertiges. **Nichts mit NC, SA oder ND**, auch nicht als Trainingsdaten. Nur Behörden. Braucht etwas eine Anmeldung, steht es getrennt am Ende. Nicht zum Lernen: **Toskana und Katalonien**, die bleiben für die Prüfung.

Das Umweltministerium in Rom (`*.mase.gov.it`) bitte gar nicht ansprechen: Seine Seite hat unser Programm abgewiesen, das respektieren wir.

## Teil B: Woran wir es messen, festgelegt vor dem ersten Ergebnis

1. Acht Prüforte, die das Programm nie gesehen hat: mindestens drei in der Toskana, zwei in Katalonien, dazu einer mit sehr engen Gassen, eine Küstenstadt mit flachen Dächern und ein Ort mit Häusern aus den Jahren nach 1960. Je Ort Mitte, Feld von rund 1 km², Quelle der wahren Höhen.
2. Je Ort die Sollwerte **vor** dem Ergebnis: flach oder geneigt richtig, Form richtig, Firstrichtung auf 15 Grad, First und Traufe auf 1 m, Anteil der Dachfläche unter 1 m Abweichung. Begründe jede Zahl mit dem, was veröffentlichte Arbeiten erreichen, mit Link.
3. Eine Abbruchregel: Ab welchem Ergebnis benutzen wir es gar nicht, und wo nur für einzelne Werte, zum Beispiel nur flach oder geneigt?
4. Fallen, die die Messung schönrechnen würden. Zwei kennen wir: Ein Netz, das nur an einem Landkreis gelernt hatte, traf dort 98 % und in fremden Städten 30 %. Und Höhen in Häuserlisten meinen oft die Mitte des Dachs, nicht den First.

## Teil C: Welcher Bauplan

Höchstens drei Wege im Vergleich, zum Beispiel Höhenbild aus einem Foto schätzen, Dachlinien und Flächen erkennen, oder Formen je Hausumriss zuordnen. Zu jedem: was es schon frei gibt, die **Lizenz von Code und Gewichten getrennt** (Apache, MIT, BSD oder CC BY; Gewichte aus Daten mit NC zählen als nicht erlaubt), veröffentlichte Genauigkeit mit Link, Rechenzeit. Wir haben Kaggle mit rund 30 Stunden Grafikkarte je Woche und sonst nur gewöhnliche Rechner. Am Ende **eine** Empfehlung mit dem größten Risiko.

Sag auch offen, was ein einzelnes Foto von oben nicht verrät. Reicht der Schatten für die Höhe der Traufe? Was hilft noch, zum Beispiel Geschosszahlen aus der freien Karte oder das freie Höhenmodell mit 10 m?

## Ablieferung

- `handoffs/chatgpt-DACHPLAN-1.md`: Ergebnis zuerst, dann A, B, C, höchstens 250 Zeilen.
- `handoffs/chatgpt-DACHPLAN-1.json`: Lernorte und Prüforte mit Mitte, Quellen, Lizenz, Sollwerten.
- Jede Tatsache mit Link und wörtlichem Satz. Was du nicht gelesen hast, heißt „nicht geprüft“, nie „ja“.

Das Repo ist öffentlich: keine privaten Orte, keine Namen, keine Schlüssel. Du lädst keine großen Daten und startest keine Läufe. Eine Runde, ein Pull Request, die erste Fassung bitte früh auf deinen Zweig (`[skip ci]`). Danach sofort Teil 41 (neu seit 19:50).
