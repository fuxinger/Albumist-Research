# Teil 23.2 · Häuser, Dächer, Straßen und Wasser

## Zuerst beim laufenden Auftrag prüfen

**Das größte gemeinsame Risiko ist ein unvollständiges Quellenverzeichnis.** Im Versuch nahm das Lager eine Gegend mit Straßen, aber ohne Häuser und Wasser ab. Ein zweiter Lauf mit wieder vollständiger Quelle lieferte denselben Fehler. Zuerst die gespeicherten Verzeichnisse je Fassung auf fehlende Gruppen und unvollständige Seiten prüfen. Bei einem Treffer alle daraus versorgten Gegenden eingrenzen, bevor man einzelne Häuser ausbessert.

**Bei den Dächern zuerst die selbst gebauten prüfen.** Für gut vier von fünf bestellten Gegenden kommt mindestens eine solche Quelle infrage. Besonders aussagekräftig sind mehrteilige Umrisse, Häuser am Hang und eng bebaute Höfe. An wenigen Grenzen lohnt sich zusätzlich der direkte Vergleich beider Nachbarpakete.

**Keine Grundlage für eine pauschale Neuberechnung.** Bestätigt ist jeweils das Verhalten des Programms mit kontrollierten Eingaben. Die Auftragslisten zeigen mögliche Einsatzorte. Sie verraten weder den aktuellen Stand des Servers noch die Zahl tatsächlich falscher Pakete. Die Gruppen überschneiden sich. Die Reihenfolge folgt der möglichen Reichweite, soweit diese offline bestimmbar ist. Für die Wirkung im Film ist jeweils angegeben, was ein Zeichner aus den gelieferten Daten machen könnte.

## Bestätigt · Laufende Gegenden

### 1 · Eine abgebrochene Verzeichnisantwort wird dauerhaft als vollständig behandelt

`netz.py:219–225,244–250,319–332` · `overture.py:99–100,115–127,138–140` · `laufen.py:61–69,312–315,335–339,397–400` · `amtlich.py:60–68`

**Probe.** Je eine lokale Parquet-Zeile für Haus, Straße und Wasser. Die simulierten Verzeichnisse für Häuser und Wasser antworteten mit HTTP 200 und kündigten eine weitere Seite an (`IsTruncated=true`). Das XML endete vor dem ersten Dateinamen, ohne Fortsetzungsmarke und ohne Abschluss. Das Programm lieferte für die drei Gruppen 0, 1, 0 Einträge. Nur die Straße stand im ZIP. Mit vollständig antwortender Quelle und demselben Speicher las eine neue Werkstatt das Verzeichnis von der Platte und schrieb ohne eine einzige neue Listenanfrage wieder nur die Straße. Mit frischem Speicher kamen alle drei Schichten zurück. Bei drei defekten Listen entfiel das ganze OSM-Paket. Erwartet wäre in beiden Fehlerfällen eine Wiederholung oder ein offener Auftrag.

**Gegenprobe.** Mit einem Platzhalter für die Naturdatei nahm `aufliste.py:103–118,188–198` beide Fehlerfälle als je eine fertige Gegend ohne Fehler an. Das ist bei wirklich leerer Gegend sinnvoll. `test_a232.py:1607–1616` schützt kurze Dateistücke. Bei einer ganzen Liste vergleicht die Längenprüfung die Antwort mit ihrer eigenen Länge. Auch der Schutz vor abgebrochenen Prozessen greift bei sauberem Programmende nicht. Mit `aufliste.py:563–582,619–623` und einem simulierten eindeutigen Amtstreffer bekam ein zweiter Arbeiter ebenfalls 7 m statt 23 m. Erst ein frisches Amtsverzeichnis brachte 23 m.

**Reichweite, Film und Bestand.** Jede Gegend, die den unvollständigen Teil eines solchen Verzeichnisses benötigt. Es können ganze Ortschaften und Gewässer fehlen. Betroffene Verzeichnisse vollständig aufbauen und nur die davon abhängigen OSM-Pakete neu rechnen. Für selbst gebaute Dächer verwendet `dachlaser.py:96–98,165–167` ein eigenes Verzeichnis im Prozess. Dort bei Verdacht auf leere Hauslisten die Dachaufträge desselben Prozesses gesondert prüfen. Ein tatsächlicher Abriss auf dem Server ist unbelegt.

### 2 · Nach dem Straßenschnitt liegt die Brücke neben dem Fluss

`vektor.py:27,68,78–85,95–99` · `laufen.py:313–315` · `dicht.py:216–241`

**Probe.** Gerade Straße von −0,006° bis +0,006° relativ zur Grenze bei 0,25° Nord. Brücke und Ebene 1 gelten für 40 bis 60 Prozent der Strecke, also von rund −134 bis +134 m. Mit Randzugabe bleiben links −0,006° bis +0,002° und rechts −0,002° bis +0,006°. Nach Packen und Lesen beziehen sich die unveränderten 40 bis 60 Prozent auf die kürzeren Linien. Links liegt die Brücke bei **−312 bis −134 m**, rechts bei **+134 bis +312 m**. Richtig wären links 60 bis 90 und rechts 10 bis 40 Prozent. Beide Intervalle ergeben wieder die ursprüngliche Querung.

**Gegenprobe.** Die Zugabe am Rand ist beabsichtigt. Das Paket bewahrt die Regeln, verliert aber den ursprünglichen Streckenbezug. `pruefen.py:131–152` vergleicht keine Straßenabschnitte.

**Reichweite, Film und Bestand.** Alle Gegenden mit tatsächlich gekürzten Linien und davon betroffenen Teilstreckenregeln. Eine Straße mit überall gleicher Eigenschaft fällt heraus. Nutzt der Zeichner diese Regeln, kann die Brücke über Land liegen und auf dem Wasser fehlen. Betroffene Straßen beider Nachbarn aus der ursprünglichen Linie neu zuschneiden und die Intervalle je Reststück umrechnen. Nur OSM erneuern.

### 3 · Über der Grenze verliert der Kirchturm sein Haus

`overture.py:143–146` · `vektor.py:73–76,102–114` · `laufen.py:313–314` · `dicht.py:210–213,224–229`

**Probe.** Kirche H ohne eigene Höhe, mit Teilen, kein gesondert geführtes Wahrzeichen. Ihr Umriss reicht von −0,00030° bis +0,00010° über die Grenze. Ein vollständig darin liegender 33-m-Turm hat seine Mitte bei +0,00005°. Je ein gewöhnliches Haus bleibt auf jeder Seite als Kontrolle. Nach dem Auspacken steht die Kirche im Westen mit `form_fehlt=true` und ohne Kennung. Im Osten verweist der Turm auf H. Selbst beide Pakete zusammen haben keinen passenden Schlüssel. Schiebt man den Turm auf −0,00005°, bleibt H erhalten und `form_fehlt=false`.

**Gegenprobe.** `LIESMICH.md:33–35` sagt Kennungen für Häuser mit Teilen zu. `test_a232.py:1220–1224,1466–1469` prüft Zuordnung und Kennung, jeweils mit lokal verfügbaren Teilen. Die getrennte Wahl nach den beiden Umrissmitten passiert vorher.

**Reichweite, Film und Bestand.** Nur grenzüberschreitende Gebäude. Die Kennung geht verloren, wenn kein Teil im Hausblock sie benötigt und keine Ausnahme greift. Bei Kirchen kann dann die maßgebliche Form fehlen. Beide OSM-Nachbarn auf verwaiste Verweise prüfen und nur Treffer gemeinsam neu packen. Haus und Teile sollten zusammen zugeordnet werden.

### 4 · Ein schmaler Kanal entfernt das Haus und lässt den Gebäudeteil stehen

`vektor.py:87–103,169–182` · `LIESMICH.md:46–49`

**Probe.** Maschinell erkannter Umriss von 40 × 40 m mit zugespielter amtlicher Höhe 25 m. Darin ein trockener 16-m-Teil von (3, 3) bis (15, 15). Ein zweites Haus ist 10 m hoch. Ein Kanal von x = 19 bis 21 m quert 80 von 1.600 m². Ein einziger Innenpunkt trifft das Wasser. Im Paket bleibt nur das 10-m-Haus, der 16-m-Teil verweist weiter auf das gelöschte Haus. Bei x = 22 bis 24 m bleiben trotz gleicher 5 % Wasser beide Häuser und der Teil.

**Gegenprobe.** Der Filter gegen vermeintliche Häuser auf Wasser ist gewollt. `test_a232.py:1260–1267` prüft einen See und eine Linie. Selbst bei vollständiger Überflutung des Testhauses blieb der Verweis bestehen. Sicher falsch ist die gebrochene Zuordnung. Welcher Wasseranteil das Löschen rechtfertigt, lässt sich daraus nicht ableiten.

**Reichweite, Film und Bestand.** Nur maschinelle Umrisse mit einem Treffer auf einer Wasserfläche. Bei Teilen oder anderweitig belegter Höhe zuerst nachsehen. Im Nahbild können Hauptbau und Anbau auseinanderfallen. Nur auffällige OSM-Pakete mit gemeinsam geprüften Häusern und Teilen erneuern.

### 5 · Die 40-Prozent-Regel lässt eine fremde Höhe gewinnen

`amtlich.py:148–166` · `modelle.py:96–100` · `vektor.py:87–94,117–125` · `haeuser.py:138–143`

**Probe.** Haus mit 10 × 10 m und vorhandenen 8 m Höhe. Zwei amtliche Streifen über die ganze Länge reichen von x = 0 bis 2,5 m und von 0,5 bis 3 m. Ihre Höhen sind 12 und 36 m. Sie decken zusammen nur 30 m². Das Programm addiert 25 + 25 m² und speichert **24 m statt 8 m**. Mit der vereinigten Fläche von 30 m² greift die Grenze und es bleiben 8 m.

**Zweite Probe derselben Regel.** Ein gekreuzter Ring (0, 0), (10, 10), (10, 0), (0, 10), zurück zum Start, hat rechnerisch 0 m², repariert 50 m². Ein Quadrat von (0, 0) bis (1, 1) trifft 0,5 m². Die 1 % reichen für **60 m statt 8 m**, weil nur der Schnitt repariert wird. Mit vorher repariertem Haus bleiben 8 m. Beide Proben wurden bis zur gespeicherten Höhe geprüft.

**Gegenprobe.** `test_a232.py:1082–1088` verwendet getrennte Streifen und gültige Umrisse. Die spätere Höhenwahl vertraut dem amtlichen Treffer. Für die Deckung müssen Zähler und Nenner dieselbe reparierte Geometrie verwenden und jede Fläche nur einmal zählen.

**Reichweite, Film und Bestand.** Nur bei überlappenden Treffern oder defekten Umrissen, wenn dadurch die Auswahl oder Gewichtung kippt. Ein Sprung um 16 oder 52 m verändert die Silhouette. Betroffene OSM-Höhen nachprüfen und gezielt ersetzen. Keine neue Bodenrechnung.

## Bestätigt · Laufende Dachaufträge

Für die Reichweite habe ich mit `dachlauf.py:23–41` die bestellten Rahmen gebildet und mit `lod2.py:800–802` die möglichen Quellen je Rahmen bestimmt. Eine Quelle im Suchgebiet belegt noch kein getroffenes Haus.

**Was nach der Dachrechnung geprüft wird.** `lod2.py:343–345,367–380` übernimmt nur vorhandene Häuser mit Dach. `dachlauf.py:114–135` sammelt die Ergebnisse. Bleibt mindestens eine Fläche übrig, kann das Paket als fertig hinausgehen. Fehlen alle, kann es als `ohne_quelle` enden. `daecher_server.py:52–57` übernimmt beide Zustände. Ein Sollbestand je Haus wird dabei nicht verglichen. Das ist der gemeinsame Weg für die folgenden Dachproben. Für die Fälle 6 bis 10 habe ich die erzeugten Testflächen über `lod2.tabelle` und `dachlauf.einer` bis zum Status und, soweit vorhanden, bis in die wieder ausgelesene Parquet-Datei im ZIP verfolgt. Rahmen und Lieferungen waren vorgegeben. Die Serverübernahme habe ich am Code nachvollzogen.

### 6 · Mehrteilige Umrisse verlieren sämtliche Dächer

`dachlaser.py:165–173,179–190` · `dachbau.py:536–544,566–569` · `lod2.py:371–376`

**Probe.** Auf einem 1-m-Raster ist der Boden 100 m hoch, auf allen drei Quadraten die Oberfläche 110 m. Drei Quadrate mit 10 m Seitenlänge beginnen bei x = 10, 30, 50 und y = 20 m. Die ersten zwei bilden ein gültiges `MultiPolygon`, das dritte steht allein. Ergebnis **ein Dach statt drei**. Nur die Kontrolle kommt durch. Übergibt man die ersten beiden als einzelne Polygone mit derselben Kennung, baut die Funktion drei Dächer.

**Gegenprobe.** Die Beschreibung von `bauen` sieht mehrere Häuser pro Kennung vor. Nach der Reparatur werden jedoch alle Umrisse mit mehr als einem Polygon übersprungen. Der Ersatz für Fehler beim späteren Teilen eines Dachs (`test_dachlaser.py:192–198`) kommt gar nicht zum Zug. Beim Nachbessern auch die spätere Auswahl nach gleicher Kennung über mehrere Lieferstücke prüfen.

**Reichweite, Film und Bestand.** Überall mit selbst gebauten Dächern und mehreren geeigneten Polygonen pro Umriss, auch nach Reparatur. Im Nahbild fehlen alle echten Dachformen dieser Gruppe. Ein vereinfachtes Haus kann laut `LIESMICH.md:72` bleiben. Nur Dachpakete mit solchen Umrissen neu erzeugen.

### 7 · Ein unbebauter Hang besteht die Prüfung auf ein Haus

`dachbau.py:6–7,21,420–424,457,484–493,562–574` · `test_dachlaser.py:92–99`

**Probe.** Raster 40 × 40 Punkte im Meterabstand, Testumriss von (10, 10) bis (30, 30). Auf jedem Punkt sind Oberfläche und Gelände identisch, beide in Metern gleich `100 + 0,4 x` mit x in der Punktmitte. Die gemessene Gebäudehöhe ist also überall null. Das Programm zieht vom mittleren Oberflächenwert 108 m den tiefsten Bodenpunkt 104,2 m ab. Die scheinbaren 3,8 m reichen für **ein Pultdach mit vier Wänden und Boden**. Die beiden Dachkanten liegen bei 105,2 und 112 m. Erwartet sind null Dachflächen.

**Gegenprobe.** Sind beide Felder konstant 100 m, entsteht kein Haus. Auch am Hang ist die Korrektur aus der Umgebung null. Der vorhandene Test prüft geringe Höhe über flachem Boden. Für die Erkennung muss die Oberfläche mit dem Gelände am selben Ort verglichen werden.

**Reichweite, Film und Bestand.** Selbst gebaute Dächer auf geneigtem Grund, wenn zum eingelesenen Umriss kein entsprechender Aufbau in der Messung existiert. Im Nahbild kann eine künstliche Dachkante aus dem Hang ragen. Nur Kandidaten mit geringer örtlicher Höhendifferenz trotz großer Höhenspanne prüfen und bei Bestätigung das Dachpaket erneuern.

### 8 · An der Kilometergrenze verschwindet das Haus im Innenhof

`dachlaser.py:172–190` · `dachbau.py:496–519,547–569,422`

**Probe.** Boden 100 m, beide Flachdächer 110 m, 1-m-Raster. Außenbau von (960, 75) bis (1030, 145) mit Hof von (1000, 99) bis (1022, 121). Darin ein Haus von (1001, 100) bis (1021, 120). Die Umrissmitten bei x = 995 und 1011 m liegen in verschiedenen Kilometerzellen. Im 32 × 32 m großen Fenster des inneren Hauses kennt die Maske nur dessen Umriss. Das umgebende Dach gilt als freier Boden. Die Korrektur zieht 10 m ab, und **eines von zwei Dächern fehlt**.

**Gegenprobe.** Alles um 100 m nach Osten verschoben, ohne die Höhen zu ändern. Jetzt liegen beide Mitten in einer Zelle. Beide Korrekturen sind null und beide Dächer da. `test_dachlaser.py:139–152` prüft Geländeversatz, aber keine verdeckte Nachbarbebauung jenseits der Rechengrenze.

**Reichweite, Film und Bestand.** Nur dichte Bebauung, wo getrennt verarbeitete Nachbardächer die als Boden verwendeten Punkte bestimmen. Ein ganzes Hofdach kann fehlen. Bei auffälligen Korrekturen die Nachbarumrisse im Messfenster mitmaskieren und die betroffenen Dachdateien erneuern.

### 9 · Am Wechsel des UTM-Streifens gehört ein Haus beiden Nachbarn oder keinem

`dachlauf.py:110–118` · `lod2.py:352–353,365–376,818–833` · `LIESMICH.md:69–72`

**Probe.** L-förmiges Haus mit 15 m Höhe an 0° Länge und 52° Nord. Eckpunkte in Metern relativ zur Grenze (−50, 50), (50, 50), (50, 25), (−25, 25), (−25, −50), (−50, −50). Den Ring schließen, um 1 m nach Osten verschieben, x durch `111320 × cos(52°)` und y durch 111320 teilen und zum Ort addieren. Eingabe nach EPSG 27700 umgerechnet. Im Zielsystem 25830 des Westens liegt die zurückgerechnete Kastenmitte 0,541 m westlich der Grenze, im Zielsystem 25831 des Ostens 0,937 m östlich. **Beide nehmen das Haus.** Beide Testpakete meldeten jeweils ein fertiges Haus. Bei gespiegelten y-Werten liegen die Mitten 0,938 m östlich und 0,541 m westlich. **Beide verwerfen es.** Beide Testläufe meldeten `ohne_quelle`.

**Gegenprobe.** Mit 25831 für beide Nachbarn kommt jede Variante genau einmal vor. `test_lod2.py:332–341` prüft Nachbarn im selben Zielsystem. Die Kontrolle gleicher Kennungen wirkt nur innerhalb eines Aufrufs. Die Zugehörigkeit braucht eine gemeinsame, vom Ausgabeformat unabhängige Mitte.

**Reichweite, Film und Bestand.** Gut ein Dutzend bestellte Nachbarpaare mit Streifenwechsel und möglicher gemeinsamer Quelle an der Kante. Nur grenznahe, passend geformte Häuser sind gefährdet. Der Abstand der beiden Mitten entscheidet über das ganze Dach. Fehlende Formen können sichtbar sein, deckungsgleiche Doppelungen können unauffällig bleiben. Bei Treffern die Dachpakete beider Seiten gemeinsam korrigieren.

### 10 · Zwei benachbarte Rechenrahmen behalten das Amtsdach und seinen Nachbau

`lod2.py:366–370,805–813,818–837` · `dachlauf.py:69–78,114–122,129–135`

**Probe.** Zwei Testrahmen beiderseits von 9° Ost bei 48° Nord, beide EPSG 25832. Dasselbe Haus zweimal mit verschiedenen Kennungen, je 20 × 20 m, Boden 100 m. Die amtliche Mitte liegt 0,5 m westlich, Dach 112 m. Die zweite Mitte liegt 0,5 m östlich, Dach 110 m. Die Grundflächen überdecken sich auf 380 von 400 m². Die Auswahl behält links nur das Amtsmodell und rechts nur den Nachbau. Im fertigen ZIP stehen **zwei Häuser statt eines**, mit den beiden unterschiedlichen Dachhöhen.

**Gegenprobe.** Der Innenpunkt des Nachbaus liegt im amtlichen Grundriss. Mit einem gemeinsamen Rahmen enthielt das fertige Paket nur das Amtsmodell, wie in `test_dachlaser.py:321–339` vorgesehen. Bei getrennten Rahmen bekommt der Abgleich immer nur eines der beiden Modelle zu sehen. Der Sammler hängt beide Ergebnisse aneinander.

**Reichweite, Film und Bestand.** In rund zwei Dutzend bestellten Gegenden grenzen innerhalb eines Blocks Rahmen mit denselben möglichen Amts- und Nachbauquellen aneinander. Nur bei tatsächlich doppelt erfassten Gebäuden mit getrennten Mitten. Zwei Dachkanten und um 1 m versetzte Fassaden können sichtbar sein. Zuerst überlappende Modelle verschiedener Herkunft entlang dieser Ränder abgleichen. Nur bestätigte Doppelungen im Dachpaket entfernen.

### 11 · Die Dachdatei nennt die verwendete Bodenquelle nicht

`hoehe.py:221–235` · `dachlaser.py:102–105,149–155` · `dachbau.py:484–492,562–572` · `dachlauf.py:75,87–96` · `paket.py:40–51` · `LIESMICH.md:69–71`

**Probe.** Die simulierte Bodenfunktion lieferte vier Werte von 128,25 m samt Herkunft GEM-15 v2. `_grund` behielt die vier Zahlen und verlor die Herkunft. Die Bodenhöhe geht als Koordinate in Boden und Wände ein. Dann für jede der 27 registrierten Nachbauquellen separat mit Testinhalt einen echten ZIP-Kopf erzeugt und wieder gelesen. **0 von 27** nannten GEM-15 oder Mapterhorn. Bei Verwendung des Testbodens sollte dessen Herkunft samt dem in `quellen.py:235–238` hinterlegten Pflichttext nachvollziehbar sein.

**Gegenprobe.** Der Dachpacker prüft alle ihm gemeldeten Quellen. Die zusätzliche Kontrolle der Geländeteilquellen greift nur bei Höhenebenen. `test_dachlaser.py:289–298` prüft die richtigen Höhenwerte. Ob getrennte Nachweise an anderer Stelle für eine Veröffentlichung ausreichen, wurde nicht rechtlich beurteilt.

**Reichweite, Film und Bestand.** Alle selbst gebauten Dächer, bei denen die verwendete Bodenquelle so ungenannt bleibt. Kein Bildfehler. Bei rekonstruierbarer Herkunft reichen korrigierte Paketangaben. Fehlt der Nachweis, zuerst die tatsächlich verwendete Bodenfassung ermitteln. Keine pauschale Neuberechnung der Geometrie.

## Bestätigt · Separater Auftrag für 3D-Stadtmodelle

### 12 · Ein erfolgreicher Ort verdeckt den Verbindungsfehler des zweiten

`stadt3dlauf.py:42–49,66–82` · `stadtroh.py:31–43` · `zutatlauf.py:18–32` · `funde_server.py:196–203`

**Probe.** Zwei künstliche Orte in einem Block. A liefert ein Netz, B meldet einen Verbindungsabbruch. Mit einem Testpacker schrieb `einer` ein ZIP von 119 Byte und meldete einen Ort. B stand mit dem Fehler unter `ohne`. `lesen` und `urteil` meldeten alles fertig, ein Paket, null Gegenden ohne Ergebnis. Der Fehler müsste zum Nachholen von B führen. A kann bleiben.

**Gegenprobe.** B allein löst denselben Abbruch als `RuntimeError` aus. `test_stadt3dlauf.py:47–72` trennt fehlende Abdeckung und Totalausfall. Die Mischung aus Erfolg und technischem Fehler fehlt. Die spätere Annahme vergleicht Dateivorkommen und Erfolgsmeldung, ohne die Gründe je Ort auszuwerten.

**Reichweite, Film und Bestand.** Nur Blöcke mit mehreren bestellten Orten und Teilausfall. Etwas mehr als die Hälfte der betrachteten Stadtblöcke enthält mehrere Orte. Ob ein Abriss auftrat, ist unbekannt. Das betroffene Wahrzeichen kann in der Nahaufnahme fehlen. Vorhandene Fehlergründe auf technische Ausfälle prüfen, diese Orte nachholen und das Stadtpaket einschließlich eventuell unvollständiger Vorstufe erneuern. Landschaft und normale Dachaufträge bleiben davon unberührt.

## Gegenproben und offene Fragen

- **Schon abgefangen.** In `lod2.py:352–354,383–387,752` ergaben 100 und 130 US-Vermessungsfuß in der Geometrie 30,4801 und 39,6241 m. Die angegebene Höhe von 30 Fuß ergab 9,1440 m. Die Probe betraf den Umrechnungsweg mit `measuredHeight`. Sie sagt nichts über den Höhenbezug jedes einzelnen Lieferanten aus.
- **So gewollt.** Randzugabe für Linien, Ausschluss maschinell erkannter Häuser mitten im Wasser und die vereinfachte Darstellung außerhalb der Dachabdeckung sind für sich genommen keine Fehler.
- **Unklar.** In den beiden älteren Nachbarpaketen gab es Straßenstücke am Schnittrand mit Regeln für Teilstrecken. Ohne Ausgangslinien ist Fund 2 dort nicht beweisbar. Die geprüften Verweise der Gebäudeteile ließen sich in diesen Beispielen auflösen. Aus mehrteiligen Grundrissen allein folgt keine nachgewiesene Dachlücke.
- **Unklar.** Für eine Vertauschung von Rechts- und Hochwert oder eine Verwechslung von Ellipsoid- und Meereshöhe fehlt ein nachgerechneter Fehler mit unabhängig bekanntem Bezug. Die älteren Beispiele sind kein Abnahmetest der aktuellen Fassung.

## Prüfgrenzen und Lesestand

Lokal mit erfundenen Eingaben und simulierten Antworten. Kein Abruf bei den im Programm genannten Diensten, kein Serverlauf, keine Änderung an Programm oder Aufträgen. Der Zeichner lag nicht vor. Die Fallzahlen der Tests sind keine Hochrechnung auf den Bestand.

Die Vektorproben verwendeten die originalen Rechen- und Packfunktionen mit PyArrow, Parquet, ZIP und lokalen GEOS-Operationen. Für die Dachproben kamen unter anderem pyproj, GDAL und OGR zum Einsatz. Fehlende Bibliotheksfunktionen wurden durch lokale Adapter ersetzt, darunter Geometrie- und Rasterzugriffe sowie SciPy für benötigte OpenCV-Operationen. Die Rechenkerne liefen ohne Numba-Beschleunigung. Ein vollständiger Produktionslauf fand nicht statt. **23 ausgewählte vorhandene Tests bestanden** unter diesen Bedingungen. Die übrigen Tests wurden nicht vollständig ausgeführt.

Alle 16 für Teil 2 genannten Programmdateien wurden vollständig gelesen. Für diesen Teil nur auszugsweise oder über Querverweise geprüft wurden `laufen.py`, `dicht.py`, `ablage.py`, `paket.py`, `quellen.py`, `gem.py`, `laser.py`, `hoehe.py`, `gelaende.py`, `gitter.py`, `oberflaechen.py`, `punktwolke.py`, `laserlisten.py`, `netz.py`, `aufliste.py`, `pruefen.py`, `abholen.py`, `aufkaggle.py`, `luftbild.py`, `luftlauf.py`, `daecher_server.py`, `stadtroh.py`, `stadtnetz.py`, `zutatlauf.py`, `zutat_autofrei.py`, `funde_server.py` und `glb.py`. Bei den ergänzend betrachteten Tests blieben `test_a232.py`, `test_aufliste.py`, `test_sehenswert.py`, `test_stadt3dlauf.py`, `test_plateau3d.py` und `test_daecher_server.py` unvollständig gelesen. Große Datenlisten und die übrigen Programmteile waren keine Vollprüfung dieses Abschnitts.
