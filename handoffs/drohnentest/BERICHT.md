# Teil 47 · Wie echt wirkt die gezeichnete Landschaft?

**Stand 2. Januar 2027. Das Prüfprogramm ist einsatzbereit für eine Vorprobe. Kein Ort hat bisher den Blindtest bestanden.** Es lagen weder passende Zeichnungen noch Urteile frischer Menschen vor. Auch das iPhone und bewegte Filmszenen wurden hier nicht geprüft. Selbst ein bestandenes Standbildverfahren beweist keine Fotografie. Es begrenzt, wie sicher die geprüfte Gruppe unter den festgelegten Bedingungen unterscheiden konnte.

**Gesamturteil und Ortsurteil sind getrennt.** 50 Orte mit je zwei unabhängigen Blickpaaren können gemeinsam das Zeichenprogramm prüfen. Keiner dieser Orte erhält damit eine eigene Freigabe. Die [Gegenprobe zu PR #288](https://github.com/fuxinger/Albumist-Research/pull/8#issuecomment-8298226124) zeigte zudem, wie deutlich erkennbare Zeichnungen im Mittel verschwinden. Vor dem Einsatz alte Blindsätze und Schlüssel mit der neuen Fassung neu erzeugen.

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

Marrakesch hat vier, Fès drei Bildnachweise. Bei Marrakesch liegen zwei Aufnahmen von 2007 nur **18 Sekunden** auseinander. **Beide sind zum Einmessen ungeeignet.** Die geschätzten Positionen liegen 1,40 km auseinander. Das ergäbe rund 280 km/h bei einem Kurs von 217°, die Blickrichtungen sind mit 0° und 13° angesetzt. Die Geometrie ist ungesichert. Aus den Schätzungen allein folgt kein eindeutiger Fehlerbetrag für eine einzelne Position. Als Motivbeispiele höchstens einmal zählen. Aus dem Jahr 2024 gibt es einen Übergang vom Agdal zur dichten Stadt. Daran zuerst die Geometrie des Beckens, Lücken in den Baumreihen, Schattenrichtung und den Wechsel der Dachfarben prüfen. Beim Blick über M’Hamid die Siedlungskante gegen das offene Land vergleichen. In Fès die beiden südlichen Ansichten mit dem Gegenblick von den Merinidengräbern kombinieren. Die heller werdende Ferne, die Tiefe enger Gassen und der Rhythmus der Dachterrassen sind überprüfbare Hypothesen. Das sind noch keine Befunde am Zeichenprogramm.

### Was vor einem echten Test fehlt

Lizenzen, Urheber und Maße sind den verlinkten Dateiseiten entnommen. Der wörtliche Lizenzsatz steht bei jedem Bild. Für die Zählung wurden nur CC BY und CC0 verwendet. Die Sichtung anhand der verfügbaren Ansichten und Vorschauen schließt erkennbare Menschen oder kleine Schrift in den Originalpixeln nicht sicher aus. Vor der ersten Vorführung jedes Original bei 100 % prüfen und bei Zweifeln ausschließen. Rechtliche Angaben und Zuschreibung getrennt vom Blindsatz verwahren. Datumsfelder können voneinander abweichen. Fehlende Zeiten stehen auf `null`. Kein Hochladedatum als Aufnahmezeit einsetzen.

Bei **152 der 197** Kameraschätzungen ist die Sicherheit gering. Ein GPS-Punkt kann das Motiv bezeichnen. Die geschätzte Höhe bezieht sich bei Hang-, Berg- und Turmblicken auf das abgebildete Gelände. Ein Bergstandpunkt ist kein gemessener Drohnenflug. Für Lose ist der geschätzte Kamerapunkt gegen den Rahmen geprüft. Die Landschaft kann über die Grenze reichen. Vor allem bei Grenzfällen wie Molyvos müssen Standpunkt und Sichtfeld bestätigt werden. Panoramen können eine andere Projektion haben. Alte Aufnahmen, Nachtbilder, Jahreszeiten, widersprüchliche Uhrzeiten und veränderte Bauten sind keine austauschbaren Kontrollen. Vier Originale unterschreiten bereits 1024 × 768 in mindestens einer Achse, bei Dubai, Wien, Hunnebostrand und Dove Lake. Das Hochformat des iPhones gesondert prüfen.

## Was gelaufen ist

**36 Tests bestanden, davon 29 bereits auf dem Ausgangsstand.** Lokal mit Python 3.12.16, NumPy 2.3.5 und Pillow 13.0.0. Die Syntax beider Python-Dateien wurde zusätzlich für Python 3.11 geprüft. Eine 3.11-Laufzeit stand hier nicht bereit. Katalogtest ohne Netz für Losfolge, Grenzen, Lücken, Pflichtfelder, erlaubte Lizenzbezeichnungen und doppelte Dateiadressen. Er kann die Aussagen der verlinkten Seiten nicht selbst prüfen.

Auf dem Ausgangsstand `b0bd729f` ergaben vier weitere Prüfungen an temporären Kopien des Programms jeweils einen roten Test. Eingepflanzt waren die Herkunft im Namen, ein verbliebenes PNG-Textfeld, Weichzeichnung nur der Zeichnung und eine invertierte Trefferzählung. Der unveränderte Code weist auch veränderte Zeitstempel ab. Beim Test für eingebrannte Datumsangaben erzwingt er eine menschliche Sichtkontrolle. Ein fälschlich bestätigter Datumsstempel kann durchrutschen.

### Gegenprobe vom 2. Januar 2027

Wie oft bestanden 60 Blickpaare in 100 Simulationen mit jeweils frischen Stimmen? Vorher bezeichnet `b0bd729f`, jetzt die korrigierte Fassung. Es wurde derselbe Antwortsatz für beide Regeln ausgewertet. Fotos werden zu 50 % richtig eingestuft, die Ortsantwort stimmt, die Sicherheit ist 50. Keine Herkunftswarnungen, Kontrollen als bestanden vorausgesetzt. Die letzten beiden Zeilen variieren die Erkennungswahrscheinlichkeit je Bild in **beiden** Klassen unabhängig normalverteilt um 0,5 und begrenzen sie auf [0, 1].

| Trefferchance für Zeichnungen | 12 vorher | 12 jetzt | 24 vorher | 24 jetzt |
|---|---:|---:|---:|---:|
| Erstes Fünftel 80 %, Rest 45 % | 40 | 18 | 93 | 0 |
| Erstes Zehntel 85 %, Rest 48 % | 43 | 54 | 90 | 14 |
| Erste Hälfte 70 %, Rest 30 % | 60 | 0 | 98 | 0 |
| Alle 50 % | 93 | 92 | 100 | 97 |
| Beide Klassen streuen um 0,10 | 67 | 89 | 98 | 95 |
| Beide Klassen streuen um 0,20 | 2 | 46 | 22 | 79 |

**Grenze der neuen Regel.** Bei zwölf Personen und sechs auffälligen Zeichnungen stieg die Zahl der Fehlfreigaben sogar von 43 auf 54. Für die Schlussprüfung daher 24 Personen vorsehen und die Liste auffälliger Zeichnungen einzeln ansehen. Auch dann gingen in diesem Fall 14 Sätze durch. Ein einzelner Fehlgriff im Film lässt sich statistisch nicht ausschließen.

Zum Nachrechnen pro Personenzahl r `np.random.default_rng(47000+r)` einmal initialisieren. Zeilen der Tabelle der Reihe nach durchlaufen. Pro Versuch zuerst gegebenenfalls 120 Normalwerte ziehen, dann `rng.random((r,120))` mit dem Vektor der Trefferchancen vergleichen, abwechselnd Foto und Zeichnung ab Foto. Für den Vergleich mit der Ausgangsfassung nur die Testbilder in `_auswertung` verwenden. Die 100 Versuche je Zeile sind Stichproben, keine exakten Wahrscheinlichkeiten.

**50 Orte zu je zwei Blicken.** Mit zwölf Personen, 24 richtigen Kontrollpaaren und je 40 simulierten Sitzungen bestand die alte Gesamtregel nie. Die neue bestand in 36 von 40 Zufallsfällen und in 0 von 40 Fällen bei jeweils 60 bzw. 75 % erkannten Zeichnungen. Startwert 47200, Orte zyklisch 0 bis 49, je Versuch zwölf mal 200 Zufallszahlen, sonst wie oben. Diese Probe verwendete `score` einschließlich Ortsurteilen.

**Vollständiger lokaler Durchgang.** 100 Testpaare und 24 Kontrollpaare, RGB-Zufallspixel 96 × 72, Ausschnitt 80 × 64, PNG-Zeichnungen und JPEG-Fotos mit Qualität 84 und 4:2:0. Bei festem Startwert 20270102 und Mischwert 4701 sank die Trennleistung der Farbzahl von 100 % auf 52 % mit JPEG-Abgleich. Mischen und Verifizieren stimmten überein. Zwölf simulierte Personen mit korrekten Ortsnamen und Kontrollen erzielten 50,67 % richtige Testurteile. Das Gesamturteil bestand, kein Ortsurteil bestand. Das prüft den Programmablauf, keine Landschaft.

### Frühere Simulation auf `b0bd729f` mit der damaligen Kontrollzahl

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
- Optional pro Paar `"jpeg_abgleich": true` im Plan festlegen. Nur für eine frisch gerenderte PNG-Zeichnung und ein RGB-JPEG als Partnerfoto mit gewöhnlicher YCbCr-Belegung und zwei Quantisierungstabellen. Ohne Angabe bleibt der Abgleich aus. Vor dem Zuschnitt wird allein die Zeichnung einmal im Speicher mit den beiden Originaltabellen und der Farbunterabtastung des Fotos kodiert und wieder gelesen. Der Schlüssel verzeichnet die Tabellen und `subsampling` (0 für 4:4:4, 1 für 4:2:2, 2 für 4:2:0). Der Quellenvergleich verwendet dann die Bytezahl des erzeugten JPEG, der Hash weiterhin die Originaldatei. Kein Weichzeichner. JPEG selbst ist verlustbehaftet und kann Details verändern. Mehrfachkompression, andere Encoder oder gedrehte Blockraster bleiben mögliche Unterschiede. Die Wahl vor der Prüfung festlegen, nie nach Ergebnis wechseln. Die Selbstprüfung bleibt aktiv.
- Der Ausschnitt nimmt in beiden Gruppen exakt die mittleren Zielpixel. Bei ungeradem Überschuss fällt rechts bzw. unten ein Pixel mehr weg. Zu kleine Quellen werden nur in der Vorprobe ganzzahlig per Pixelwiederholung vergrößert und sperren die Abnahme. Keine Verkleinerung, kein Glätten, keine Schärfung, kein Farbabgleich. Unpassende Farbräume vorab klären. Der Export verwirft Farbprofile und setzt sRGB voraus. Er sortiert transparente und mehrteilige Bilder aus. Ein Heuristiktest sucht gleichfarbige gegenüberliegende Ränder und kann auch bei gleichmäßigem Hintergrund anschlagen.
- Der Export schreibt verlustfreie RGB-PNGs mit derselben Kompressionsstufe, neutralen Nummern und gleichem Änderungszeitpunkt. Nur den Inhalt von `blind/` zeigen. Schlüssel, Startwert, Zuordnung, übrige Dateiattribute, Dateigrößen und Prüfausgaben bleiben bei der Versuchsleitung. Vor dem Zeigen und vor der Auswertung lokal mit denselben Quellen, demselben Plan, Startwert und Softwarestand verifizieren. Die Prüfung vergleicht auch die Namen, die einzelnen Dateibytes und den gesamten neu berechneten Schlüssel. Ein Austausch aller Originale samt Schlüssel lässt sich so nicht ausschließen.
- Die Selbstprüfung meldet einseitig konstante Ursprungsgrößen und unterschiedliche konstante Größen. Am Blindsatz klassifiziert sie jede Kennzahl einzeln und alle zusammen nach dem jeweils näheren Klassenmittel, standardisiert nur am Trainingssatz. Beim Lernen bleibt der ganze geprüfte Ort draußen, bei nur einem Ort das ganze Blickpaar. Gleichstand zählt halb. Ab 20 Paaren sperren mindestens 80 % Klassifikationsleistung. Unter 20 Paaren stehen diese Treffer nur als Hinweise im Schlüssel. Der Gesamtvergleich prüft weiterhin auch Quellmaße und paarweise Unterschiede. Bei mehreren Orten meldet die lokale Prüfung unter 20 Paaren sämtliche Auffälligkeiten nur unter `selbsttest.je_ort[Ort].nur_hinweise`. Verdeckte Kontrollen zählen hier nicht mit.

Bei künstlichen RGB-Bildern aus derselben Verteilung auf beiden Seiten, jeweils JPEG-Qualität 84 und 4:2:0, warnten bei drei Orten zu drei Paaren vorher 17 von 20 Sitzungen und jetzt keine. Bei 20 Orten zu zwei Paaren waren es sechs von sechs und jetzt keine. Bei einem Ort mit 20 Paaren warnten 0 von 100 Sitzungen in beiden Fassungen. Die einseitige 95-%-Obergrenze für 0 von 100 unabhängigen Fehlalarmen beträgt rund 2,95 % in diesem Modell. Das begründet die lokale Schwelle als erste Arbeitsgrenze, nicht für beliebige reale Fotos. Startwert 4791, fortlaufend je Bild 64 × 80 × 3 gleichverteilte Bytes, Zeichnung zuerst.

Zusätzlich vergleicht der Test die fünf Messwerte innerhalb jedes Blickpaars. Ein kleiner, fast immer gleich gerichteter Unterschied kann zwischen sehr unterschiedlichen Motiven untergehen. Nach Abzug von Gleichständen prüft ein zweiseitiger exakter Binomialtest die Vorzeichen gegen 50 %. Die Warnschwelle ist 0,01 geteilt durch fünf Merkmale. Zusätzlich muss das einzelne Merkmal entweder mindestens 60 % bei ausgelassenen Gruppen erreichen oder in mindestens 75 % aller Paare dieselbe Richtung haben. Bei 20 von 20 positiven Differenzen ergibt sich 2 / 2²⁰ ≈ 0,00000191. Hier schlägt die Gegenprobe selbst bei starker Motivstreuung an. Die Rechnung setzt unabhängige Blicke voraus. Die fünf Vergleiche je Test sind berücksichtigt, die Zahl der geprüften Orte ist nicht korrigiert. Diese Diagnose kann daher auch vorschnell sperren.

### Was die Bildwerte bedeuten

`key.json` enthält unter `hinweise` die Werte einzeln und die Differenz Zeichnung minus Foto je Ansicht. Die Zahlen dienen der Fehlersuche.

- Licht und Schatten sind das hellste und dunkelste Viertel nach gewichteten RGB-Werten, einschließlich Gleichständen. Helligkeit und HSV-Sättigung liegen zwischen 0 und 1. Der Farbton ist ein nach Sättigung gewichteter Kreismittelwert. Bei sehr schwachem Farbsignal bleibt er leer. Differenzen verwenden den kürzeren Winkelweg.
- Die mittlere absolute Helligkeitsänderung zum Nachbarpixel und der Kontrast je Bilddrittel beschreiben die Feinheit. Unten, Mitte und oben sind nur bei geeigneter Schrägsicht eine Annäherung an nah bis fern. Bei Senkrechtaufnahmen gibt es diese Zuordnung nicht. Das 10. Perzentil des dunkelsten Farbkanals oben kann mit Dunst steigen, ebenso bei hellem Himmel oder Schnee.
- Der größte positive normierte Gleichlauf der Laplace-Kanten bei horizontalen und vertikalen Verschiebungen von 8 bis höchstens 64 Pixeln in Viererschritten zeigt Wiederholungen. Regelmäßige echte Fassaden können ebenfalls anschlagen. Der strukturarme Anteil zählt volle 16 × 16-Blöcke mit weniger als 0,02 Standardabweichung der Helligkeit. Himmel und Wasser können absichtlich leer sein.
- Die Herkunftsprüfung nutzt die Bytes der PNG-Datei, den Median der absoluten Laplace-Antwort als Rauschhinweis, den Überschuss der stärksten Achtpixelphase der Kanten als Blockhinweis, die Standardabweichung der Laplace-Antwort als Schärfe und die Zahl verschiedener RGB-Farben. Diese Größen enthalten auch wirkliche Motivunterschiede.

## Was das Gesamturteil und die Ortsurteile bedeuten

Zwei bis vier Fotos pro Ort reichen als Fehlersuche. **Damit gibt es keine Freigabe für den einzelnen Ort.** Bei zwei unabhängigen Blicken mit je 75 % Wahrscheinlichkeit für die korrekte Zuordnung liegt die Chance für genau einen Treffer schon bei 2 × 0,75 × 0,25 = 37,5 %. Noch hundert Stimmen zum selben Motiv ersetzen keine neuen Motive.

Das Zeichenprogramm kann ab **60 unabhängigen Blickpaaren insgesamt und zwölf frischen Personen** bestehen. Das sind 1.440 Testurteile. Pro Person kommen 48 verdeckte Kontrollbilder hinzu. Bei nur einem Ort gilt das Urteil nur für diesen Ort. Bei mehreren Orten wird die Unsicherheit nach Ort und Person gruppiert. Jeder Blick hat dasselbe Gewicht. Ein Ort mit vielen Blicken zählt entsprechend stärker.

Für einen einzelnen Ort sind ebenfalls mindestens 60 eigene Paare nötig. Darunter meldet `status` „zu wenig Bilder“ oder als Warnsignal „enttarnt“, wenn bei gültiger Sitzung und genügend Personen mindestens eine Zeichnung, aber kein Foto am Ort die Fünfsechstel-Schwelle erreicht. Das ist bei kleinen Stichproben ein Hinweis zur Fehlersuche. Ab 60 Paaren unterscheidet der Test „bestanden“, „enttarnt“ und „nicht enttarnt“. Letzteres gibt keine Freigabe, etwa bei unsicherer Ortserkennung. Bei gestörter Sitzung steht gegebenenfalls „nicht auswertbar“. Maßgeblich sind `bestanden` und die konkrete Liste `sperren`.

Vorab die Orte, Blickrichtungen, Aliasnamen, Bildzahl, Prüfpersonen und Abbruchregeln festlegen. Benachbarte Videobilder, Varianten desselben Fotos und kleine Schwenks zählen als ein Blick. Eine unabhängige Person kontrolliert die Auswahl. Unbenutzte Ansichten für die Schlussprüfung zurücklegen. Keine Person kennt Orteliste, Mischungsverhältnis, Paarung oder erwartete Antworten. Unangekündigt mehrere Orte mischen, auch ähnliche Nachbarorte. Keine Rückmeldung oder Bildsuche, kein Zurückblättern. Bei wiederholten Orten kann Wiedererkennen früherer Bilder das Ergebnis aufblasen. Den Ort deshalb zusätzlich beim ersten Kontakt mit einer separaten Gruppe prüfen. Nach Änderungen nur an frischen Bildern und Personen wiederholen. Keine missliebigen Stimmen streichen.

Eine Zeile je Person und Bild ist Pflicht. Wenn die Person den Ort nicht weiß, schreibt sie „unbekannt“. Die Erkennung nutzt nur vorab erlaubte Namen mit vereinheitlichter Großschreibung, Unicode-Darstellung und Leerzeichen. Eine völlig fehlende Person erkennt das Programm mangels Teilnehmerliste nicht. Die Versuchsleitung gleicht die IDs mit der vorab festgelegten Liste ab. Bei jedem Aufruf müssen alle anwesenden Personen den gesamten Satz bewertet haben. Für viele Orte eignen sich getrennte gemischte Sitzungen mit jeweils eigenem Schlüssel und frischen Personen. Keine Ergebnisse aus überlappenden Sitzungen als unabhängig zusammenzählen.

### Verdeckte Gegenprobe

Wer einfach Münzen wirft und die Ortsnamen kennt, könnte sonst selbst mit 1.440 Antworten die Freigabe schaffen. Deshalb vorab mindestens **24 zusätzliche Kontrollpaare** aus separaten Orten mit je einem echten Foto und einer eindeutig mangelhaften, aber plausiblen Zeichnung festlegen. Dafür 24 verschiedene Blicke verwenden und den Unterschied vorab von einer anderen Gruppe bestätigen lassen. Einzig beim Planeintrag dieser Paare zusätzlich `"kontrolle": true` setzen. Keine Schrift, gestempelten Fotos, absichtlich anders komprimierten Dateien oder sonstigen Tricks. Präsentation, Sichtkontrolle und Antwortformat bleiben gleich. Die 48 Bilder werden verdeckt untergemischt. Ihre Treffer, Ortsnamen und Gründe gehen nicht in die eigentliche Bewertung ein.

Jede Person muss mindestens fünf Sechstel pro Klasse richtig zuordnen, also mindestens 20 von 24 Fotos und 20 von 24 Zeichnungen. Bei unabhängigen Münzwürfen gelingt das einer Person mit Wahrscheinlichkeit (Σ von k=20 bis 24 über C(24,k) / 2²⁴)² ≈ 0,0000596 %. Bei unabhängigen Urteilen mit 95 % Trefferchance bestehen alle zwölf Personen gemeinsam die Kontrollen zu 86,60 % statt zu 62,23 % mit zwölf Paaren. Bei nur 90 % sind es weiterhin lediglich 11,84 % statt 5,96 %. Die Eindeutigkeit der Kontrollen deshalb vorab separat prüfen. Eine verfehlte Kontrolle sperrt die Sitzung. Keine Person nachträglich aussortieren.

### Sperren

Eine Freigabe erfordert alle folgenden Bedingungen. Die Zahlen sind bewusst strenge Vorschläge für diesen Film, keine empirisch bestätigten Wahrnehmungsgrenzen.

- Keine Herkunftswarnung, vollständige Paare, ausreichende Stichprobe. Reale Fotos und Zeichnungen müssen **jeweils** zwischen 45 und 55 % korrekt eingestuft werden. Nur „echt“ liefert zwar insgesamt 50 %, im Einzelnen aber 100 und 0 %.
- Der gesamte Unsicherheitsbereich der Trefferquote liegt strikt zwischen 40 und 60 % und enthält 50 %. So scheitert auch eine kleine, belastbar erkennbare Abweichung. Zusätzlich muss das Intervall jeder Klasse für sich strikt innerhalb von 35 bis 65 % liegen. Sonst könnten stark unterschiedliche Antworttendenzen im Paarmittel verschwinden. Auch systematisch vertauschte Antworten sind ein Beleg für Unterscheidbarkeit.
- Mindestens 80 % richtige Ortsnamen je Klasse. Die Untergrenze des jeweiligen Bereichs erreicht mindestens 70 %. Erkennt niemand den Ort auf den Referenzfotos, bleibt die Frage offen.
- Jede Person nennt 20 bis 80 % der Bilder echt und liegt strikt zwischen 30 und 70 % Treffern. Ab 120 Bildern verhindern identische Urteilsfolgen verschiedener Personen die Freigabe. Bei mindestens 20 sicheren Urteilen (Sicherheit ab 80) muss deren Trefferquote zwischen 35 und 65 % liegen.
- Für jedes Bild zählt der Anteil der Personen, die es „gezeichnet“ nennen. Ab fünf Sechsteln steht es getrennt nach tatsächlicher Klasse unter `konsens`. Ein einstimmig für echt gehaltenes Foto sperrt nicht allein. Für das Urteil ab 60 Paaren vergleicht der Test die beiden Klassen mit einem gemeinsamen einseitigen Vertauschungstest. Bei p ≤ 0,05 sperrt er.
- Für k Stimmen „gezeichnet“ unter r Personen werden drei Werte verglichen. Das sind der Indikator 6k ≥ 5r, der Überschuss max(3k − 2r, 0) und das Quadrat (2k − r)². So fallen auch Mischungen mit zwei entgegengesetzten Tendenzen auf. Pro Blick wird der Fotowert vom Zeichnungswert abgezogen, bei mehreren Orten werden diese Differenzen je Ort summiert. Je Merkmal wird die Summe durch die Wurzel der Summe der quadrierten Gruppenbeiträge geteilt, bei durchgehend null bleibt der Wert null. Der größte dieser drei Werte ist die Prüfgröße. In 2.047 zufälligen Vertauschungen mit festem Startwert 4702 wechseln alle drei Differenzen einer Gruppe gemeinsam das Vorzeichen. Der p-Wert ist (1 + Zahl mindestens gleich großer Maxima) / 2.048. Vorausgesetzt sind unabhängige Gruppen und Austauschbarkeit der Klassen innerhalb jeder Gruppe. Dies ist eine Monte-Carlo-Näherung für diesen Vergleich, keine Fehlergarantie über alle Sperren.
- Die Gesamtwertung verwendet die Testbilder aller Orte. Eine örtliche Unterschreitung der Bildzahl oder ein örtlicher Verdacht sperrt sie nicht automatisch. Die technischen Herkunftswarnungen und Kontrollen gelten für die ganze Sitzung. Gründe werden als Häufigkeiten normalisierter Antworten ausgewiesen.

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
