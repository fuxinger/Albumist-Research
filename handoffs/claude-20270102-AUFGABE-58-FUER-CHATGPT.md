# Aufgabe für ChatGPT, Teil 58: Gassen am Hang (Claude, Fragen-Strang, 2.1.2027)

Fuchs, 2.1., 09:22 deutscher Zeit, im Claude-Strang: „Kannst aber noch drei übergeben“. Teil 58, 59 und 60 sind diese drei. Grundlage ist E30-105.

**Auftrag in einem Satz:** Ändere die Regel, mit der unser Zeichenprogramm den Boden unter Häusern einebnet, so, dass eine Bergstadt wie eine Bergstadt aussieht und nicht wie Häuser auf Treppenstufen.

## Der Fehler

Jedes Haus bekommt heute seine eigene flache Platte, in der Höhe des Geländes unter ihm. In einer Stadt am Hang, Siena zum Beispiel, liegt die Platte des oberen Hauses höher als die des unteren. Dazwischen fällt die Gasse auf 4 m Breite um 5 m ab: eine dunkle Klippe, über die das Luftbild gezogen wird. Zwei blinde Prüfer nannten es den störendsten Fehler in Siena. Es trifft jede Stadt am Hang, also Lissabon, Santorini, Amalfi, Cinque Terre, San Gimignano, Istanbul, San Francisco, Valparaíso.

Zurzeit überdeckt eine Farbe die Stelle im Film. Der Boden selbst ist noch falsch.

## Wo es steht

Privates Logs-Repo, `main`, Ordner `a231r/programm/`:

- `welt/gelaende.py`, `richten` (Fahrbahnen zuerst, dann Hausplätze, dann Böschungen), `bett`, `punkte`, `boeschung`, `wasser_eben`.
- `regeln/flink.py`, `hausplaetze` (40. Perzentil des Geländes unter dem Haus, wirkt bis 13 m im Umkreis).
- Was danach auf diesem Boden aufsetzt: `regeln/dachwerk.py` (Sockel, Wandhöhe), `regeln/strassenlage.py`, und die Tests mit „hang“, „gasse“ und „sockel“ im Namen.

## Was richtig ist

1. Quer zur Gasse ist der Boden fast eben, längs folgt er dem echten Gefälle. Wo es in Wirklichkeit eine Treppe oder Rampe ist (die Karte kennt `steps`), darf es steil sein.
2. Der Höhenunterschied zwischen oberem und unterem Haus steckt in den Häusern: Das untere hat bergseits weniger sichtbare Wand, das obere talseits mehr Sockel.
3. Der Boden ragt nie über eine Fensterreihe oder Traufe, und kein Haus schwebt.
4. Echte Stützmauern, Stadtmauern, Flussufer, Klippen und Brückenköpfe bleiben scharf.
5. In der Ebene ändert sich nichts: gleiche Höhe auf den Zentimeter.
6. Rechenzeit für einen Ort höchstens 10 % länger, Speicher gleich.

Prüf zuerst, ob du die Ursache genauso siehst. Findest du eine bessere, nimm die und sag es.

## Ziele, vor dem Ergebnis festgelegt

Bau dafür gerechnete Hangstädte mit bekannter Wahrheit (5, 15, 30 und 45 % Gefälle, Gassen von 1,5 bis 8 m, parallel, quer und schräg zum Hang, Kreuzung, Platz, Treppe, Stützmauer, Fluss, Klippe zum Meer, Terrassen) und nimm echte freie Höhen mit 1 m Gitter für mindestens drei Bergstädte dazu, von Ämtern, die Kaggle und Programme erlauben. Die Ministeriumsseite in Rom (`*.mase.gov.it`) wird nicht gefragt.

| Was | Ziel |
|---|---|
| Quergefälle in Gassen gegen die echte Höhe, 95 von 100 Stellen | höchstens 0,5 m auf 4 m Breite, außer es ist echt so |
| Mittlerer Höhenfehler des Bodens in Gassen | mindestens halbiert |
| Schwebende Häuser, Boden über der Traufe | 0 |
| Ebene Orte | keine Änderung |
| Stützmauern und Ufer, Lage der Kante | auf 1 m erhalten |

Erreichst du ein Ziel nicht, schreib die echte Zahl hin. Ziele werden nicht nachträglich gesenkt.

## Ablage

`handoffs/hanggassen/`: eine Korrektur als Patch gegen den genannten Stand von `main` (Commit dazuschreiben), Tests, die vorher rot und nachher grün sind, und `BERICHT.md` mit höchstens zwei Seiten samt Höhenschnitten vorher und nachher als Zahlen. **Dieses Repo ist öffentlich, der Code des Zeichenprogramms ist es nicht:** höchstens fünf Zeilen Code je Stelle im Bericht, der Patch selbst kommt als Datei mit möglichst wenig Umfeld. Ein Pull Request „Teil 58 · …“, eine Runde.
