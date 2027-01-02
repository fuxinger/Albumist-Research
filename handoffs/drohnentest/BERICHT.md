# Teil 47 · Wie echt wirkt die gezeichnete Landschaft?

**Stand 2. Januar 2027. Das Prüfprogramm ist einsatzbereit für eine Vorprobe. Kein Ort hat bisher den Blindtest bestanden.** Es lagen weder passende Zeichnungen noch Urteile frischer Menschen vor. Auch das iPhone und bewegte Filmszenen wurden hier nicht geprüft. Selbst ein bestandenes Standbildverfahren beweist keine Fotografie. Es begrenzt, wie sicher die geprüfte Gruppe unter den festgelegten Bedingungen unterscheiden konnte.

Der wichtigste Befund aus der Gegenprobe ist, dass **51,32 % Treffer eine schlechte Prüfung verdecken können**. In der Simulation hatte die Gruppe sogar bei einfachen Kontrollbildern geraten. Sie fiel durch. Bei einer anderen Gruppe waren Ort, Kontrollen und Trefferquote stimmig. Sie bestand. Deshalb gehören verdeckte Kontrollen, unabhängige Ansichten und die Ortserkennung zur Entscheidung.

## Was an Bildern vorliegt

[Auftrag](../claude-20270102-AUFGABE-47-FUER-CHATGPT.md) und [Ziehung](../claude-20270102-LOSE-47.json) sind die Grundlage. [fotos.json](fotos.json) enthält ausschließlich Nachweise und Schätzungen. Der erste Zwischenstand im selben Pull Request enthielt das Programm, die Tests und 20 Bilder zu den ersten zehn Zielen.

| Gruppe | Einträge | Mindestens zwei Bilder | Ein Bild | Ohne Bild | Bildnachweise |
|---|---:|---:|---:|---:|---:|
| Große Ziele | 50 | 48 | 1 | 1 | 104 |
| Erste 50 geeignete Lose | 50 | 43 | 7 | 0 | 93 |
| Zusammen | 100 | 91 | 8 | 1 | 197 |

Die 100 Einträge entsprechen der Vorgabe. Bei räumlichen Überschneidungen wie Paris sind sie keine 100 unabhängigen Regionen. **90 Einträge** haben wenigstens zwei Kandidaten für die heutige Vorprobe. Bei Agra dienen beide Archivbilder nur der Geometrie. Auch zwei verschiedene Dateien können denselben Blick zeigen. Keines dieser Paare ist bereits für die Abnahme registriert.

- **Große Ziele.** In Hội An fehlt eine belastbare Stadtansicht. Die alte Luftaufnahme trägt einen Aufdruck und zeigt Flugzeugteile. Ein Inselbild weit vor der Küste wäre ein anderer Ort. Für Stone Town auf Sansibar ist eine Perspektive belegt. Ein Orthomosaik besteht aus mehreren Blicken und zählt hier nicht. Für Agra mit Taj Mahal fehlen zeitgemäße Perspektiven. Die zwei historischen Wellcome-Aufnahmen zeigen dieselbe Gartenachse, ihre Höhe ist unsicher.
- **Lose.** Alle 90 Rahmen wurden in der vorgegebenen Reihenfolge geprüft. Das erste brauchbare Foto entscheidet über die Auswahl. Rang 50 fällt auf Los 86. Vorher wurden 36 Lose übersprungen. In `lose` stehen die Originalgrenzen, Suchbegriffe, Gründe, `auswahl` und bei Aufnahme der `rang`. Die sechs Bilder zu 87, 88 und 89 sind Reserve. 90 hat keinen gesicherten Treffer. Das Feld `zusatz` dokumentiert fünf ausgeschlossene Beispiele. Reserve und Zusatz zählen in der Tabelle nicht mit.
- **Zweite Bilder fehlen** bei 32 Mount Lyford, 39 Rjasan, 45 Molyvos, 54 Cloud Peak, 72 Arran, 75 Malabo und 86 Annapolis Royal. Die Aussicht bei Konstantinowo liegt bei etwa 45 m. Im Blick von Küçükkuyu kreuzt ein Kabel sogar den mittleren Ausschnitt. Bei Arran fiel ein zweiter Blick wegen einer Person im Vordergrund aus. Die späteren Reserven ändern die Stichprobe nicht.

### Marokko zuerst

Marrakesch hat vier, Fès drei Bildnachweise. Bei Marrakesch liegen zwei Aufnahmen von 2007 nur **18 Sekunden** auseinander. Für eine unabhängige Abnahme würde ich sie zusammen höchstens als einen Flug zählen. Aus dem Jahr 2024 gibt es einen Übergang vom Agdal zur dichten Stadt. Daran zuerst die Geometrie des Beckens, Lücken in den Baumreihen, Schattenrichtung und den Wechsel der Dachfarben prüfen. Beim Blick über M’Hamid die Siedlungskante gegen das offene Land vergleichen. In Fès die beiden südlichen Ansichten mit dem Gegenblick von den Merinidengräbern kombinieren. Die heller werdende Ferne, die Tiefe enger Gassen und der Rhythmus der Dachterrassen sind überprüfbare Hypothesen. Das sind noch keine Befunde am Zeichenprogramm.

### Was vor einem echten Test fehlt

Lizenzen, Urheber und Maße sind den verlinkten Dateiseiten entnommen. Der wörtliche Lizenzsatz steht bei jedem Bild. Für die Zählung wurden nur CC BY und CC0 verwendet. Die Sichtung anhand der verfügbaren Ansichten und Vorschauen schließt erkennbare Menschen oder kleine Schrift in den Originalpixeln nicht sicher aus. Vor der ersten Vorführung jedes Original bei 100 % prüfen und bei Zweifeln ausschließen. Rechtliche Angaben und Zuschreibung getrennt vom Blindsatz verwahren. Datumsfelder können voneinander abweichen. Fehlende Zeiten stehen auf `null`. Kein Hochladedatum als Aufnahmezeit einsetzen.

Bei **152 der 197** Kameraschätzungen ist die Sicherheit gering. Ein GPS-Punkt kann das Motiv bezeichnen. Die geschätzte Höhe bezieht sich bei Hang-, Berg- und Turmblicken auf das abgebildete Gelände. Ein Bergstandpunkt ist kein gemessener Drohnenflug. Für Lose ist der geschätzte Kamerapunkt gegen den Rahmen geprüft. Die Landschaft kann über die Grenze reichen. Vor allem bei Grenzfällen wie Molyvos müssen Standpunkt und Sichtfeld bestätigt werden. Panoramen können eine andere Projektion haben. Alte Aufnahmen, Nachtbilder, Jahreszeiten, widersprüchliche Uhrzeiten und veränderte Bauten sind keine austauschbaren Kontrollen. Vier Originale unterschreiten bereits 1024 × 768 in mindestens einer Achse, bei Dubai, Wien, Hunnebostrand und Dove Lake. Das Hochformat des iPhones gesondert prüfen.

## Was gelaufen ist

**29 Tests bestanden.** Lokal mit Python 3.12.16, NumPy 2.3.5 und Pillow 13.0.0. Die Syntax beider Dateien wurde zusätzlich für Python 3.11 geprüft. Eine 3.11-Laufzeit stand hier nicht bereit. Katalogtest ohne Netz für Losfolge, Grenzen, Lücken, Pflichtfelder, erlaubte Lizenzbezeichnungen und doppelte Dateiadressen. Er kann die Aussagen der verlinkten Seiten nicht selbst prüfen.

Vier weitere Prüfungen an temporären Kopien des Programms ergaben jeweils einen roten Test. Eingepflanzt waren die Herkunft im Namen, ein verbliebenes PNG-Textfeld, Weichzeichnung nur der Zeichnung und eine invertierte Trefferzählung. Der unveränderte Code weist auch veränderte Zeitstempel ab. Beim Test für eingebrannte Datumsangaben erzwingt er eine menschliche Sichtkontrolle. Ein fälschlich bestätigter Datumsstempel kann durchrutschen.

Separater Durchlauf über die Kommandozeile mit 144 künstlichen RGB-Bildern aus Zufallspixeln, 96 × 72 Pixel, 60 Testpaaren, zwölf Kontrollpaaren und zwölf simulierten Prüfpersonen. Mischen und Nachprüfen ergaben dieselben Werte. Jede Variante enthielt 1.728 Antworten einschließlich Kontrollen. Startwert der Bilder 2027, der Mischung 20270102 und der Antworten 47. Die simulierten Antworten prüfen die Auswertung, sie entstehen unabhängig vom Bildinhalt.

| Simuliertes Verhalten | Treffer ohne Kontrollen | Entscheidung |
|---|---:|---|
| Bei Testbildern geraten, Kontrollen und Ort richtig | 50,07 % | Bestanden, Bereich 43,35 bis 56,78 % |
| Auch bei Kontrollen geraten | 51,32 % | Gesperrt |
| Mit 75 % Wahrscheinlichkeit richtig zugeordnet | 77,08 % | Gesperrt |
| Herkunft systematisch vertauscht | 0,00 % | Gesperrt |
| Wie erster Fall, Ort immer unbekannt | 50,07 % | Gesperrt |

Zwei weitere Gegenproben betreffen den Grenzfall. Bei 24.000 Urteilen mit 54 % Treffern schloss das Intervall 50 % aus. Die Prüfung sperrte. Ein zweiter Versuch mit je 50 % Treffern in beiden Klassen fiel ebenfalls durch, weil je nach Ansicht fast alle Personen beide Bilder für echt oder beide für gezeichnet hielten. Die getrennten Unsicherheitsbereiche deckten das auf.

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

Zusätzlich vergleicht der Test die fünf Messwerte innerhalb jedes Blickpaars. Ein kleiner, fast immer gleich gerichteter Unterschied kann zwischen sehr unterschiedlichen Motiven untergehen. Nach Abzug von Gleichständen prüft ein zweiseitiger exakter Binomialtest die Vorzeichen gegen 50 %. Die Warnschwelle ist 0,01 geteilt durch fünf Merkmale. Zusätzlich muss das einzelne Merkmal entweder mindestens 60 % bei ausgelassenen Gruppen erreichen oder in mindestens 75 % aller Paare dieselbe Richtung haben. Bei 20 von 20 positiven Differenzen ergibt sich 2 / 2²⁰ ≈ 0,00000191. Hier schlägt die Gegenprobe selbst bei starker Motivstreuung an. Die Rechnung setzt unabhängige Blicke voraus. Die fünf Vergleiche je Test sind berücksichtigt, die Zahl der geprüften Orte ist nicht korrigiert. Diese Diagnose kann daher auch vorschnell sperren.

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
- Der gesamte Unsicherheitsbereich der Trefferquote liegt strikt zwischen 40 und 60 % und enthält 50 %. So scheitert auch eine kleine, belastbar erkennbare Abweichung. Zusätzlich muss das Intervall jeder Klasse für sich strikt innerhalb von 35 bis 65 % liegen. Sonst könnten stark unterschiedliche Antworttendenzen im Paarmittel verschwinden. Auch systematisch vertauschte Antworten sind ein Beleg für Unterscheidbarkeit.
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

Ist nur bekannt, wie gut Zeichnungen erkannt werden, darf man die Wahrscheinlichkeit nicht quadrieren. Bei unabhängigen Urteilen ergibt schon das Fenster der Zeichnungen allein die Obergrenze B(mr,p) für die Freigabe. Die Ausgabe enthält sie unter `nur_zeichnung75` und `nur_zeichnung90`. Mit 60 Ansichten und zwölf Personen sind das 2,15 × 10⁻³¹ bzw. 3,93 × 10⁻¹²⁹. Bei vollständiger Übereinstimmung innerhalb jeder Zeichnung zählt nur die Zahl der Ansichten, also erneut die beiden rechten Spalten. Diese Rechnung ist für die Planung aussagekräftiger als die winzigen Zahlen für unabhängige Einzelstimmen.

Alle Werte sind Wahrscheinlichkeiten zwischen 0 und 1. `risk_table()` summiert in ganzen Zahlen und gibt die Endwerte als Dezimaltexte aus, damit selbst winzige Werte erhalten bleiben. Bei 120 Bildern und zwölf Personen ist unter der dritten Annahme der Wert für 75 % rund ein Fall in 1.688. Bei 100 Orten ergibt die Summenabschätzung höchstens 5,93 % für mindestens einen solchen Fensterdurchgang. Bei 200 Bildern pro Ort sinkt diese Schranke auf rund 0,11 %. Daher würde ich für eine große Schlussabnahme **100 Paare pro Ort** einplanen. Abhängigkeit auch zwischen Blicken oder eine leichtere, vorselektierte Teilmenge können die Risiken erhöhen. Keine dieser Modellzahlen belegt bereits Fotoqualität.
