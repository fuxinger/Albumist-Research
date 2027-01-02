# Drohnen-Test · zweiter Zwischenstand

Alle 50 großen Ziele wurden recherchiert. 100 Bildnachweise. An 48 Zielen gibt es mindestens zwei Belege, darunter bei Agra nur historische Ansichten. Ein Blick für Stone Town, keiner für Hội An. Weitere Nachsuche und Lose in Arbeit. Kein echter Blindversuch und keine Ortsfreigaben.

Die lokale Prüfung umfasst 25 bestandene Tests unter Python 3.12.16, NumPy 2.3.5 und Pillow 13.0.0. Zusätzlich zur ersten Fassung sperrt fehlender oder verfehlter Kontrollnachweis die Freigabe. Die Kameraangaben sind Schätzungen. Auf den gesichteten Ansichten waren keine Personen identifizierbar. Originale vor Gebrauch in voller Auflösung prüfen.

## Lokaler Ablauf

Python 3.11 mit NumPy und Pillow. Kein Netz. Die Versuchsleitung holt die lizenzierten Originale getrennt, prüft sie bei voller Auflösung und bewahrt Zuordnung und Startwert getrennt vom Testgerät auf. Die Zahlen unten dienen als Aufrufbeispiel. Einen eigenen geheimen Startwert vorab festlegen.

```bash
python3 -m unittest -v test_drohnentest
python3 drohnentest.py risiko
python3 drohnentest.py mischen zeichnungen fotos plan.json lauf --seed 4701
python3 drohnentest.py pruefen zeichnungen fotos plan.json lauf --seed 4701
python3 drohnentest.py auswerten zeichnungen fotos plan.json lauf antworten.json --seed 4701 > ergebnis.json
```

Optional bei allen drei Bildbefehlen dieselben Maße mit `--format 1080 1920` übergeben. Die Auswertung wiederholt die Integritätsprüfung. Nur die namenlosen Bilder aus `lauf/blind` in einem einheitlichen Betrachter zeigen. Keine Listenansicht, keine Eigenschaften, keine Namen der Orte. Alle übrigen Ausgaben bleiben privat. Die Antwortdatei ist eine JSON-Liste. Sicherheit 0 heißt geraten und 100 völlig sicher. Beispiel einer einzelnen Antwort mit fiktiver Kennung und geratenem Ortsnamen.

```json
[{"pruefer":"P01","id":"000001.png","echt":false,"sicherheit":82,"grund":"Fenster wiederholen sich","ort":"Porto"}]
```

### Bildvorbereitung und Blindsatz

Die Zuordnung ist eine JSON-Liste mit genau einem Paar pro unabhängiger Ansicht. Beispiel mit frei erfundenen Dateinamen.

```json
[
  {"ort":"Fès","alias":["Fez"],"blick":"Nordhang","foto":"f01.jpg","zeichnung":"z01.png","geprueft":true},
  {"ort":"Fès","alias":["Fez"],"blick":"Westhang","foto":"f02.jpg","zeichnung":"z02.png","geprueft":true}
]
```

- Die Dateien stehen relativ zum jeweiligen Quellordner. `blick` muss pro Ort eindeutig sein, sonst gilt bei fehlendem Feld die laufende Zeilennummer. `alias` ist optional und wird vorab festgelegt. Eine umbenannte Kopie zählt nicht als neuer Blick. Ähnliche Bildserien derselben Szene muss die Versuchsleitung selbst aussortieren.
- `geprueft` darf erst nach Sichtvergleich auf `true` gesetzt werden. Nach EXIF-Drehung müssen im mittigen Zielfenster die Kamera, der Maßstab, der Horizont und mindestens drei über das Bild verteilte Landmarken zusammenpassen. Zusätzlich Motiv, Wetter, Saison, Sonnenstand, Lizenz, sRGB, Bildrechte, keine erkennbaren Personen, Datumsstempel, Wasserzeichen, Rahmen oder sonstigen Aufschriften kontrollieren. Es gibt keine automatische Kameraregistrierung oder Texterkennung. Bei unsicherer Zuordnung neu rendern oder das Paar dokumentiert zurückstellen.
- Der Ausschnitt nimmt in beiden Gruppen exakt die mittleren Zielpixel. Bei ungeradem Überschuss fällt rechts bzw. unten ein Pixel mehr weg. Zu kleine Quellen werden nur in der Vorprobe ganzzahlig per Pixelwiederholung vergrößert und sperren die Abnahme. Keine Verkleinerung, kein Glätten, keine Schärfung, kein Farbabgleich. Unpassende Farbräume vorab klären. Der Export verwirft Farbprofile und setzt sRGB voraus. Er sortiert transparente und mehrteilige Bilder aus. Ein Heuristiktest sucht gleichfarbige gegenüberliegende Ränder und kann auch bei gleichmäßigem Hintergrund anschlagen.
- Der Export schreibt verlustfreie RGB-PNGs mit derselben Kompressionsstufe, neutralen Nummern und gleichem Änderungszeitpunkt. Nur den Inhalt von `blind/` zeigen. Schlüssel, Startwert, Zuordnung, übrige Dateiattribute, Dateigrößen und Prüfausgaben bleiben bei der Versuchsleitung. Vor dem Zeigen und vor der Auswertung lokal mit denselben Quellen, demselben Plan, Startwert und Softwarestand verifizieren. Die Prüfung vergleicht auch die Namen, die einzelnen Dateibytes und den gesamten neu berechneten Schlüssel. Ein Austausch aller Originale samt Schlüssel lässt sich so nicht ausschließen.
- Die Selbstprüfung meldet einseitig konstante Ursprungsgrößen und unterschiedliche konstante Größen. Am Blindsatz klassifiziert sie jede Kennzahl einzeln und alle zusammen nach dem jeweils näheren Klassenmittel, standardisiert nur am Trainingssatz. Beim Lernen bleibt der ganze geprüfte Ort draußen, bei nur einem Ort das ganze Blickpaar. Gleichstand zählt halb. Ab 80 % Trefferquote gibt es eine Sperre. Zusätzlich zur Gesamtprüfung wiederholt sich der Vergleich innerhalb jedes Ortes ab zwei Blickpaaren. Verdeckte Kontrollen zählen hier nicht mit. Nur ein Paar genügt nicht zum Trainieren. Die Schwelle ist eine vorsichtige Vorwarnung, kein Signifikanztest. Bei wenigen Bildern können Zufallstreffer sperren. Umgekehrt beweist ein unauffälliger Test keine Ununterscheidbarkeit. Bei einer Warnung Ursache untersuchen und die Szene verbessern. Kein nachträgliches Glätten oder Herausnehmen schwerer Fälle.

### Was die Bildwerte bedeuten

`key.json` enthält unter `hinweise` die Werte einzeln und die Differenz Zeichnung minus Foto je Ansicht. Die Zahlen dienen der Fehlersuche.

- Licht und Schatten sind das hellste und dunkelste Viertel nach gewichteten RGB-Werten, einschließlich Gleichständen. Helligkeit und HSV-Sättigung liegen zwischen 0 und 1. Der Farbton ist ein nach Sättigung gewichteter Kreismittelwert. Bei sehr schwachem Farbsignal bleibt er leer. Differenzen verwenden den kürzeren Winkelweg.
- Die mittlere absolute Helligkeitsänderung zum Nachbarpixel und der Kontrast je Bilddrittel beschreiben die Feinheit. Unten, Mitte und oben sind nur bei geeigneter Schrägsicht eine Annäherung an nah bis fern. Bei Senkrechtaufnahmen gibt es diese Zuordnung nicht. Das 10. Perzentil des dunkelsten Farbkanals oben kann mit Dunst steigen, ebenso bei hellem Himmel oder Schnee.
- Der größte positive normierte Gleichlauf der Laplace-Kanten bei horizontalen und vertikalen Verschiebungen von 8 bis höchstens 64 Pixeln in Viererschritten zeigt Wiederholungen. Regelmäßige echte Fassaden können ebenfalls anschlagen. Der strukturarme Anteil zählt volle 16 × 16-Blöcke mit weniger als 0,02 Standardabweichung der Helligkeit. Himmel und Wasser können absichtlich leer sein.
- Die Herkunftsprüfung nutzt die Bytes der PNG-Datei, den Median der absoluten Laplace-Antwort als Rauschhinweis, den Überschuss der stärksten Achtpixelphase der Kanten als Blockhinweis, die Standardabweichung der Laplace-Antwort als Schärfe und die Zahl verschiedener RGB-Farben. Diese Größen enthalten auch wirkliche Motivunterschiede.

## Wann ein Ort besteht

Zwei bis vier Fotos pro Ort reichen als Fehlersuche. **Damit gibt es keine Freigabe.** Bei zwei unabhängigen Blicken mit je 75 % Wahrscheinlichkeit für die korrekte Zuordnung liegt die Chance für genau einen Treffer schon bei 2 × 0,75 × 0,25 = 37,5 %. Noch hundert Stimmen zum selben Motiv ersetzen keine neuen Motive.

Mein Vorschlag setzt pro Ort mindestens **60 unabhängige Blickpaare, also 60 echte und 60 gezeichnete Ansichten, und zwölf frische Prüfer** voraus. Das ergibt 1.440 Urteile über die Testbilder. Hinzu kommen pro gemischter Sitzung mindestens 24 Kontrollbilder je Person. Für alle 100 Orte wären das mindestens 6.000 echte Blickrichtungen und 144.000 Urteile. Für die Abnahme würde ich deshalb mit den Filmorten anfangen. Die Untergrenze ist eine Planungsentscheidung. Bei starker Streuung braucht es mehr. Eine klare Enttarnung kann bereits in der Vorprobe zum Nachbessern reichen.

Vorab die Orte, Blickrichtungen, Aliasnamen, Bildzahl, Prüfpersonen und Abbruchregeln festlegen. Benachbarte Videobilder, Varianten desselben Fotos und kleine Schwenks zählen als ein Blick. Eine unabhängige Person kontrolliert die Auswahl. Unbenutzte Ansichten für die Schlussprüfung zurücklegen. Keine Person kennt Orteliste, Mischungsverhältnis, Paarung oder erwartete Antworten. Unangekündigt mehrere Orte mischen, auch ähnliche Nachbarorte. Keine Rückmeldung oder Bildsuche, kein Zurückblättern. Bei wiederholten Orten kann Wiedererkennen früherer Bilder das Ergebnis aufblasen. Den Ort deshalb zusätzlich beim ersten Kontakt mit einer separaten Gruppe prüfen. Nach Änderungen nur an frischen Bildern und Personen wiederholen. Keine missliebigen Stimmen streichen.

Eine Zeile je Person und Bild ist Pflicht. Wenn die Person den Ort nicht weiß, schreibt sie „unbekannt“. Die Erkennung nutzt nur vorab erlaubte Namen mit vereinheitlichter Großschreibung, Unicode-Darstellung und Leerzeichen. Eine völlig fehlende Person erkennt das Programm mangels Teilnehmerliste nicht. Die Versuchsleitung gleicht die IDs mit der vorab festgelegten Liste ab. Bei jedem Aufruf müssen alle anwesenden Personen den gesamten Satz bewertet haben. Für viele Orte eignen sich getrennte gemischte Sitzungen mit jeweils eigenem Schlüssel und frischen Personen. Keine Ergebnisse aus überlappenden Sitzungen als unabhängig zusammenzählen.

### Verdeckte Gegenprobe

Wer einfach Münzen wirft und die Ortsnamen kennt, könnte sonst selbst mit 1.440 Antworten die Freigabe schaffen. Deshalb vorab mindestens **zwölf zusätzliche Kontrollpaare** aus separaten Orten mit je einem echten Foto und einer eindeutig mangelhaften, aber plausiblen Zeichnung festlegen. Dafür zwölf verschiedene Blicke verwenden und den Unterschied vorab von einer anderen Gruppe bestätigen lassen. Einzig beim Planeintrag dieser Paare zusätzlich `"kontrolle": true` setzen. Keine Schrift, gestempelten Fotos, absichtlich anders komprimierten Dateien oder sonstigen Tricks. Präsentation, Sichtkontrolle und Antwortformat bleiben gleich. Die 24 Bilder werden verdeckt untergemischt. Ihre Treffer, Ortsnamen und Gründe gehen nicht in die eigentliche Bewertung ein.

Jede Person muss mindestens fünf Sechstel der echten **und** fünf Sechstel der gezeichneten Kontrollbilder richtig zuordnen. Bei zwölf je Klasse trifft reines unabhängiges Raten das mit ((66 + 12 + 1) / 4096)² ≈ 0,0372 % Wahrscheinlichkeit pro Person. Eine verfehlte Kontrolle sperrt die Sitzung. Keine Person nachträglich aussortieren. Kontrollen helfen gegen Unaufmerksamkeit. Sie beweisen weder die Unabhängigkeit der Personen noch schützen sie vor gezielter Absprache. Bei sehr auffälligen Kontrollen kann sich der Maßstab verschieben. Darum realistische Fehler wählen und nicht verraten, dass ein Anteil leichter Fälle feststeht.

### Sperren

Eine Freigabe erfordert alle folgenden Bedingungen. Die Zahlen sind bewusst strenge Vorschläge für diesen Film, keine empirisch bestätigten Wahrnehmungsgrenzen.

- Keine Herkunftswarnung, vollständige Paare, ausreichende Stichprobe. Reale Fotos und Zeichnungen müssen **jeweils** zwischen 45 und 55 % korrekt eingestuft werden. Nur „echt“ liefert zwar insgesamt 50 %, im Einzelnen aber 100 und 0 %.
- Der gesamte Unsicherheitsbereich der Trefferquote liegt strikt zwischen 40 und 60 %. Auch systematisch vertauschte Antworten sind ein Beleg für Unterscheidbarkeit.
- Mindestens 80 % richtige Ortsnamen je Klasse. Die Untergrenze des jeweiligen Bereichs erreicht mindestens 70 %. Erkennt niemand den Ort auf den Referenzfotos, bleibt die Frage offen.
- Jede Person nennt 20 bis 80 % der Bilder echt und liegt strikt zwischen 30 und 70 % Treffern. Ab 120 Bildern verhindern identische Urteilsfolgen verschiedener Personen die Freigabe. Bei mindestens 20 sicheren Urteilen (Sicherheit ab 80) muss deren Trefferquote zwischen 35 und 65 % liegen.
- Keine einzelne Aufnahme wird von allen zwölf oder mehr Personen richtig erkannt oder von mindestens 85 % richtig und sicher eingestuft. Das ist ein absichtlich strenges Veto. Bei 120 Bildern und zwölf vollkommen unabhängigen Ratern mit Münzwürfen gibt es allein mit Wahrscheinlichkeit 1 − (1 − 2⁻¹²)¹²⁰ ≈ 2,89 % mindestens eine einstimmig richtige Zuordnung. Mehr Personen reduzieren dieses Risiko.
- Die Gesamtwertung verlangt alle Orte einzeln und den gemeinsamen Test. Alle Urteile zählen gleich, ein Ort mit vielen Bildern hat im Mittel mehr Gewicht. Freitextgründe sind als Häufigkeiten normalisierter Antworten ausgewiesen. Für vergleichbare Häufigkeiten vorab eine neutrale Liste kurzer Begriffe anbieten und Freitext zulassen.

### Unsicherheit und Fehlfreigaben

Das Programm verwendet für jede Quote eine Näherung für ein 99-%-Intervall. Es addiert die geschätzte Varianz des Mittelwerts über Personen und die über Blickpaare. Bei mehreren Orten bildet es für die Gesamtquote stattdessen Gruppen nach Ort. Eine Gruppe trägt die Summe ihrer Abweichungen vom Gesamtmittel geteilt durch die Bildzahl bei. Die Quadratsumme wird mit G/(G−1) für G Gruppen korrigiert. Der gemeinsame Rest wird dabei eher doppelt gezählt. Der Faktor für den Standardfehler ist 3,2 ab zwölf Personen und zwölf Gruppen, darunter je nach kleinerer Anzahl 4,7 ab fünf, 10 ab drei, 64 bei zwei. Ein Wilson-Intervall mit gleicher Konstante über alle Urteile erweitert das Ergebnis gegebenenfalls. Bei nur einer Person oder Gruppe bleibt der Bereich 0 bis 100 %. Das ist eine Vorsichtsrechnung mit angenäherter Überdeckung. Verwandte Ansichten, abgesprochene Personen und Auswahl nach Sichtung können sie entwerten.

Für die Risikorechnung sei B(n,p) die Summe der Binomialwahrscheinlichkeiten von aufgerundet 0,45n bis abgerundet 0,55n Treffern. Bei m Blickpaaren, r Personen und derselben Trefferchance p in beiden Klassen ist B(mr,p)² die Chance, beide Klassenfenster zu treffen, wenn alle Urteile unabhängig sind. Sind alle Personen je Bild vollkommen einig, bleiben B(m,p)². Teilen auch beide Bilder desselben Blicks dasselbe Trefferereignis, bleiben B(m,p). Das sind **Obergrenzen für die ganze Regel unter den jeweiligen Annahmen**. Vor der Mindestzahl ist eine Freigabe immer ausgeschlossen. Die Rechnung unterstellt keine weiteren Sperren. Die Trefferquote allein bestimmt deren gemeinsame Wahrscheinlichkeit nicht.

| Bilder | Personen | Unabhängig, p = 75 % | Unabhängig, p = 90 % | Je Blick nur ein Ereignis, p = 75 % | Je Blick nur ein Ereignis, p = 90 % |
|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 0,140625 | 0,0324 | 0,375 | 0,18 |
| 8 | 3 | 0,00161 | 2,41 × 10⁻⁷ | 0,211 | 0,0486 |
| 120 | 12 | 4,63 × 10⁻⁶² | 1,54 × 10⁻²⁵⁷ | 0,000592 | 3,13 × 10⁻¹² |
| 120 | 24 | 4,28 × 10⁻¹²¹ | 9,96 × 10⁻⁵¹² | 0,000592 | 3,13 × 10⁻¹² |
| 200 | 12 | 1,94 × 10⁻¹⁰¹ | 5,10 × 10⁻⁴²⁷ | 0,0000109 | 2,15 × 10⁻¹⁹ |

Alle Werte sind Wahrscheinlichkeiten zwischen 0 und 1. `risk_table()` summiert in ganzen Zahlen und gibt die Endwerte als Dezimaltexte aus, damit selbst winzige Werte erhalten bleiben. Bei 120 Bildern und zwölf Personen ist unter der dritten Annahme der Wert für 75 % rund ein Fall in 1.688. Bei 100 Orten ergibt die Summenabschätzung höchstens 5,93 % für mindestens einen solchen Fensterdurchgang. Bei 200 Bildern pro Ort sinkt diese Schranke auf rund 0,11 %. Daher würde ich für eine große Schlussabnahme **100 Paare pro Ort** einplanen. Abhängigkeit auch zwischen Blicken oder eine leichtere, vorselektierte Teilmenge können die Risiken erhöhen. Keine dieser Modellzahlen belegt bereits Fotoqualität.
