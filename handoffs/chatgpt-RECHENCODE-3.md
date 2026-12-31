# Teil 23.3 · Scharfe Bilder, Zutaten und Betrieb

## Was jetzt auf dem Server zählt

**Ich würde den Lauf weiterrechnen lassen und vor der Übernahme drei Dinge abgleichen.** Der wichtigste Unterschied ist der zwischen „geprüft leer“ und „nie gerechnet“.

| Wo zuerst nachsehen | Was auffällt | Was dann genügt |
|---|---|---|
| Laufende Gegenden | Zu einer Landschaft fehlt der Abschluss der Häuserrechnung. Oder die gespeicherte Prüfsumme passt nicht mehr zu den Bytes. | Erst die beiden Teilberichte und die rückgelesenen Dateien abgleichen. Fehlende Schichten nachholen, intakte Kopien behalten. |
| Dachaufträge | Bericht und tatsächlich gesicherte Dachdateien widersprechen sich. Offene Aufträge haben ihre Versuche schon verbraucht. | Bestand je Gegend abgleichen, Abbrüche vom Fehler der einzelnen Gegend trennen. Nur die Lücken wieder einreihen. |
| Anschließende Luftbilder | Bestellte Halte fehlen im Prüfbericht oder haben kein nachweisbar scharfes Bild. | Erst die benötigten Nachbarn bereitstellen. Dann gezielt die Bildpakete der betroffenen Halte ergänzen. |

**Kein Beleg für einen flächigen Schaden.** Die beiden Grundlisten enthalten jeweils eindeutige Gegenden und überschneiden sich nicht. Sie zeigen weder den aktuellen Arbeitsstand noch die Abbrüche. Die Reihenfolge unten folgt zuerst dem laufenden Auftrag, dann der möglichen Reichweite. Ein großer Kreis möglicher Fälle sagt wenig über die Häufigkeit des Auslösers. Filmwirkungen sind aus den Ausgabedaten abgeleitet. Der Zeichner lag nicht vor.

## Bestätigt · Laufende Gegenden

### 1 · Ein falscher Dateiausschnitt macht aus 7 Metern 65 Meter

`netz.py:210–225,241–250`, `overture.py:52–57,121–140`, `vektor.py:86–94`, `laufen.py:312–315`

**Probe.** Zwei künstliche Häuser mit 7 und 65 m Höhe in je einer Zeilengruppe einer Parquet-Datei, ohne Wörterbuch und Kompression. Nur das erste liegt im Ausschnitt. Für dessen Höhenfeld waren Bytes 676–752 angefordert. Die simulierte Antwort meldete HTTP 206 und ausdrücklich Bytes 1699–1775. Beide Felder sind 77 Bytes lang. Nach einer Anfrage lag im fertig gepackten und wieder gelesenen Häuserarchiv genau ein Haus mit **65 m**.

**Gegenprobe.** Bei 76 Bytes fragt der Leser zweimal und speichert 7 m. Bei richtiger Antwort sofort 7 m. `test_a232.py:1704–1714` prüft Länge und Dateiende. Die Anfangsadresse bleibt ungeprüft. Ein widersprechender Bereich müsste genauso zur Wiederholung führen. Eine spätere Prüfsumme bestätigt auch die falsch zugeordnete Höhe.

**Reichweite und Film.** Jede Gegend mit Teilabrufen über diesen Leser kommt infrage, aber nur bei falscher, gleich langer und noch lesbarer Antwort. Keine solche echte Antwort belegt. Die um 58 m überhöhte Silhouette wäre sichtbar. **Bestand** nur bei konkretem Widerspruch das betroffene Paket erneuern. Aus der fertigen Prüfsumme allein ist der Fehler nicht erkennbar.

### 2 · Nach einem unterbrochenen Start genügt die Landschaft allein

`aufliste.py:103–117,187–197,420–422,584–588,609–616,669–671`

**Probe.** Eine Gegend für Landschaft und Häuser. Der erste simulierte Arbeiter hinterließ seinen Abschluss und ein gültiges ZIP von 110 Bytes. Vor dem Anlegen von `osm-1` löste der Test einen Abbruch aus. Beim Neustart meldete das Lager **1 fertig, 0 offen**, obwohl der Häuserarbeiter nie gestartet war. Richtig wären 0 fertig und 1 offen. Die Anzahl vorhandener Unterordner bestimmt, wie viele Abschlüsse erwartet werden.

**Gegenprobe.** Schon ein leerer Ordner `osm-1` ohne Bericht hält die Gegend offen. Mit beiden Abschlüssen kommen beide Dateien an. Ein ausdrücklich erfolgreiches, leeres Häuserergebnis darf ohne ZIP enden. `test_aufliste.py:155–160,496–528` deckt leere Ergebnisse, alte ungeteilte Ablagen und Abbrüche nach dem Start beider Teile ab. Die gesonderte Serverprüfung liefert Messwerte zur Ansicht und fordert keinen Abschluss des fehlenden Arbeiters. Die Dauer des Zeitfensters im echten Betrieb ist unbekannt.

**Reichweite und Film.** Nur abgebrochene Starts, bei denen der erste Teil fertig werden konnte und der zweite Ordner fehlt. Gebäude, Straßen und Gewässer können zusammen fehlen. **Bestand** bei Landschaften ohne Häuserdatei den Bericht der Vektorrechnung auf ein ausdrücklich leeres Ergebnis prüfen. Wo er fehlt, die Vektoren prüfen und gegebenenfalls alleine nachrechnen.

### 3 · Der Versand bestätigt eine andere Fassung als der Rechenbericht

`aufliste.py:135–152,193–211,347–380`, `abfluss.py:99–153`, `LIESMICH.md:167–170`

**Probe.** Zwei gültige ZIPs zu je 110 Bytes einsammeln. Danach das Landschafts-ZIP durch ein anderes gültiges mit gleicher Länge ersetzen, den Bericht unverändert lassen und das Lager neu öffnen. Der Versand an einen lokalen Testspeicher las **4 von 4 Dateien gleich** zurück, setzte `fort` und löschte die lokale Kopie. Das anschließende Abholen scheiterte mit Code 3. Erwartet war der Stopp vor Freigabe und Löschung.

**Gegenprobe.** Vor dem Einsammeln fiel derselbe Tausch auf. Unverändert endete auch das Abholen mit 0. Der Neustart vergleicht die Länge, der Versand vergleicht mit den gerade vorgefundenen Bytes und das Abholen mit der ursprünglichen Prüfsumme. `test_abfluss.py:64–89` sichert die beiden letzten Vergleiche jeweils für sich ab.

**Reichweite und Film.** Nur bei einer Veränderung zwischen Einsammeln und Versand. Der Tausch war absichtlich herbeigeführt. Dass der Server ihn selbst auslöst, ist nicht belegt. Das geprüfte Abholen blockiert die weitere Verwendung, etwa für Luftbilder. Ein falsches Filmbild ist damit nicht bewiesen. **Bestand** gegen die ursprünglichen Summen prüfen, passende Kopie wiederherstellen und nur bei Verlust neu rechnen.

## Bestätigt · Laufende Dachaufträge

### 4 · Nach einem Abbruch können Dachbericht und ausgelieferte Datei einander widersprechen

`daecher_server.py:41–62,65–87,102–121`

**Probe.** Ein künstlicher Auftrag mit einem Haus. Den Lauf direkt nach dem Verschieben des 110 Byte großen ZIPs unterbrechen, noch vor dem ersten Speichern des Stands. Der zweite Rechenversuch meldet im Test `ohne_quelle`. Der Versand nimmt trotzdem das alte ZIP aus dem Ordner mit. Ergebnis **1 Datei statt 0**, Bericht ohne Quelle, Rückgabe 0. Auch die Umkehrung gelang. Nach erfolglosem Versand die einzige wartende Datei entfernen und neu starten. Lokal und im Testspeicher liegen 0 Dateien, der Server meldet 0 offen und Erfolg.

**Gegenprobe.** Beim normalen Ablauf stimmen Datensatz und Bericht überein. `test_daecher_server.py:43–57,89–96` prüft eine fehlende Datei bei der ersten Übernahme und das Aufheben nach Versandfehler. Beim Neustart entscheidet der Stand, was zu rechnen ist, und allein der Ordner, was hinausgeht. Erforderlich ist die Übereinstimmung beider mit den schon gesicherten Lieferungen.

**Reichweite und Film.** Alle Dachserien mit solchen Resten oder Verlusten. Ein Abbruch allein beweist noch keinen Widerspruch. Alte oder fehlende Dachformen können den Umriss in der Nahaufnahme ändern. **Bestand** pro Gegend die tatsächlich gesicherte Fassung zuordnen. Nur ohne passende Kopie nachrechnen.

### 5 · Zwei Abbrüche verbrauchen beide Versuche einer nie gestarteten Gegend

`luftlauf.py:141–151,187–190`, `dachlauf.py:166–169`, `daecher_server.py:43–61,111–121`

**Probe.** Drei wartende Aufgaben A, B, C. A meldet im Test 18.500.000.001 Bytes Ausgabe, nur als Zähler. Die echte Warteschlange bricht B und C ab. Beim nächsten Lauf erreicht B dieselbe Grenze. C hat jetzt **0 Starts, 2 verbrauchte Versuche**. Der Server meldet 2 fertig, 1 offen, 0 weitere Versuche. Richtig wären 0 verbrauchte Versuche für C. Zwei simulierte Prozessabbrüche mit Rückgabe −9 vor dem ersten Ergebnis sperrten sogar alle drei aus.

**Gegenprobe.** Bei zwei ausdrücklichen Zeitmeldungen blieb der Zähler auf 0. `test_luftlauf.py:120–124` erkennt die volle Ausgabe, `test_daecher_server.py:59–67` schützt nur die Zeitmeldung. Der gemeinsame Platzfehler erreicht die einzelnen Einträge nicht. **Der Gesamtlauf zeigt hier korrekt einen Fehler**, die automatische Fortsetzung verliert aber C.

**Reichweite und Film.** Der gesamte wartende Rest eines betroffenen Auftrags kann ausfallen. Wo echte Dächer fehlen, bleiben einfachere Häuser. **Bestand** fertige Dächer behalten, nur offene Einträge ohne belegten individuellen Fehlversuch wieder freigeben.

## Bestätigt · Luftbilder im Anschluss an die laufenden Gegenden

### 6 · Am Außenrand springt eine gerade Kante um zwei Bildpunkte

`luftbild.py:45,559–570,681–682,700–705,767,779–790,897–901`, `luftlauf.py:67–74`

**Probe.** Fiktiver Halt bei 8° Ost und 47,8° Nord, Standardringe. Die gewählte Kachel liegt auf Stufe 14 in der südlichsten Reihe ganz im Westen. In ihrer Mitte liegt eine senkrechte Helligkeitskante von 0,06 auf 0,26. Alle Zeilen sind identisch. Bei 3,209 m je Punkt den zugelassenen Versatz von 6,4 m nach Osten vorgeben. In der letzten Zeile hat das Luftbild schon Gewicht 0. Trotzdem liefert der Leser in Spalte 254 dort **0,21470 und direkt darunter 0,03891**. Die Kante knickt um zwei Punkte ab.

**Gegenprobe.** Ohne Versatz beträgt der größte Sprung im selben 24 Punkte breiten Fenster 0,000032 statt 0,17579. Der Außenring blendet zur verschobenen Satellitenfarbe über. Direkt daneben liest das Programm wieder die unverschobene Farbe. `test_luftbild.py:727–740` prüft Ausblendung und Versatz einzeln. Am Rand müssen beide Seiten dieselbe unverschobene Unterlage erreichen.

**Reichweite und Film.** Jede Luftbildgegend mit nennenswertem Versatz und kontrastreicher Kante am äußeren Übergang. Die Verteilung der Versätze fehlt. Wege oder Feldränder können beim Überflug sichtbar abknicken. **Bestand** nur auffällige Außenkacheln nachrechnen. Das Satellitenpaket bleibt.

### 7 · Ein fehlender Nachbar streicht einen Halt dauerhaft aus dem Bildauftrag

`funde_server.py:41–64,99–100,208–230,301–307`, `bilder_stueck.py:11–18`, `luftlauf.py:198–207`

**Probe.** Zwei künstliche Halte auf 0,25° Nord, einer bei 0,08° West und einer bei 0,001° Ost. Beide gehören zum Bildauftrag westlich des Nullmeridians. Nur der westliche Boden ist zuerst verfügbar. Die Auswahl zählt einen fehlenden Halt, der Aufrufer verwirft die Zahl. Ergebnis **1 von 2 Halten, fertig**. Stand speichern, neu laden und den östlichen Boden hinzufügen. Kein zweiter Aufruf. Mit frischem Stand und beiden Böden entstehen 2 von 2.

**Gegenprobe.** Nur den östlichen Halt bestellen. Zweimal ohne seinen Boden gibt zwei verbrauchte Versuche und danach ebenfalls keinen Aufruf mehr. `test_luftlauf.py:159–164` prüft die Auswahl samt Fehlzahl. `test_funde_server.py:129–144` hat beide Böden zur Verfügung. Beim Teilverlust steht schon im ersten Anlauf `fertig` statt eines erkennbaren Restauftrags. Erwartet ist ein wartender Eintrag je fehlendem Halt.

**Reichweite und Film.** Fast jeder zweite mögliche Bildauftrag aus beiden Grundlisten braucht mindestens einen Nachbarblock. Dafür wurden die ausdrücklich ausgenommenen Aufträge entfernt und die tatsächlichen Haltekoordinaten erneut ins Raster eingeordnet. Bei einem Teil liegt der benötigte Nachbar sogar außerhalb beider Listen. Ob dieser Boden anderweitig vorliegt, ist offen. Im Film kann gerade am Halt die scharfe Umgebung fehlen. **Bestand** bestellte und geprüfte Halte abgleichen und nur die betroffenen Bildpakete ergänzen.

### 8 · Kein scharfes Bild am Halt, trotzdem meldet die Prüfung volle Versorgung

`luftquellen.py:32–36,55–60,98–102,158–160,238,335–340`, `luftbild.py:693–724,757–774,787–803`, `luftlauf.py:63–74`

**Probe.** Fiktiver Halt bei 8° Ost und 48° Nord. Zwei lokale Bildlieferanten, der zweite vollständig. Die künstliche Satellitenfarbe folgt in allen Kanälen dem Muster `0,10 + 0,05 × cos(2πx/45) × sin(2πy/26)` mit globalen Punktkoordinaten der jeweiligen Stufe. Die passenden sRGB-Bilder erreichen grob 0,999 Übereinstimmung. Auf Stufe 16 liefert der erste ausschließlich Fehlertext als erfolgreiche Antwort. Der Kachelleser verwirft ihn wie eine leere Aufnahme. Das Paket enthält 31 Kacheln auf Stufe 15, 20 auf Stufe 14 und **0 von 40** auf Stufe 16. Ergebnis `fertig` und 0 unversorgte Halte. Fehlt die Schärfemessung, setzt die Auswahl dafür 100 % an.

**Gegenprobe.** Mit gültigem ersten Bild entstehen 40 feine Kacheln und gemessene 100 %. Mit einer Lücke von 299 × 299 Punkten um den Halt bleiben 40 teilweise gültige Kacheln und gemessene 0 % am Halt. Der zweite Lieferant wird für die Feinstufe **kein einziges Mal** aufgerufen, weil die Namen schon belegt sind. Wieder 0 unversorgte Halte. Der andere Kartenleser meldet denselben Fehlertext korrekt als Lesefehler. `test_luftbild.py:603–623,916–918` erfasst andere Fälle. Erwartet ist nachgewiesene Deckung am Halt oder ein offener Rest.

**Reichweite und Film.** Rund die Hälfte aller gelisteten Bildgegenden hat mindestens eine Quelle mit dem geprüften Bilddecoder, etwa jede siebte mehrere Lieferanten. Ausfälle und echte Lücken sind unbekannt. Das Zentrum kann trotz voller Kachelliste grob bleiben. **Bestand** fehlende oder zu niedrige Messungen am Halt prüfen und gezielt die Feinstufe ergänzen.

### 9 · Ein zweiter Rechenthread lässt einen 25,5 m breiten Strand verschwinden

`luftbild.py:393–418,471–474,504–515,775–790`, `test_luftbild.py:352–360,419–441`

**Eigene Probe.** 700 × 700 gültige Punkte à 0,85 m, keine Bäume und keine Bebauung. In jeder Zeile ab Spalte 0 Land mit RGB (100,100,96), ab 350 Sand (188,185,173), ab 380 Wasser (34,56,66). Die grobe Wasserkarte beginnt bei 350. Die Satellitenfarbe beträgt links (0,13, 0,13, 0,12), ab 350 (0,02, 0,04, 0,05). Steigungen jeweils 1, Aufhellung 0,4. Zwei frische Python-Prozesse auf demselben Rechner, vor dem Import einmal `OPENBLAS_NUM_THREADS=1` und einmal `OPENBLAS_NUM_THREADS=2`.

| Messung | 1 Thread | 2 Threads | Soll |
|---|---:|---:|---:|
| Eigener Sandstreifen, Wasserpunkte in Zeilen 30–669 und Spalten 355–374 | 0 | 12.800 | 0 |
| Vorhandener Ufertest, falsche Punkte je Zeile | 0,4071 | 2,3843 | unter 1,5 |
| Vorhandener Hafentest, höchster Wasserwert auf dem Steg | 0,00007 | 1,00000 | unter 0,3 |
| Vorhandener Strandtest, höchster Wasserwert im Kies | 0,025 | 1,00000 | unter 0,3 |

Die Güteprüfung akzeptiert beide Rechnungen trotz der unterschiedlichen Uferlinie. In Zeile 350, Spalte 365 wird aus (0,337, 0,334, 0,302) die Wasserfarbe (0,020, 0,040, 0,050). Die Entscheidung verändert also die ausgegebene Farbe.

**Ursache isoliert.** Bei den drei vorhandenen Tests waren Merkmale, Gewichte, Zielwerte und linke Matrix gleich. Die rechte Seite `(X * G).T @ Y` in Zeile 405 wird mit einfacher Genauigkeit aufsummiert. Im Hafentest wechselte ihr fünfter Eintrag von 0,5000047 auf 0,4997847. Im selben Prozess wurde nur diese rechte Seite ausgetauscht, alles Weitere mit einem Thread berechnet. Das ließ alle drei Tests kippen. Ergebnis der neun ausgewählten Tests mit dem Original war 9 bestanden gegenüber 6 bestanden.

**Gegenprobe.** Doppelte Genauigkeit vor den Matrixprodukten allein ließ noch einen Schiffstest scheitern. Die Zusammenhangsprüfung kann die Hafenregel wieder aufheben. In einer reinen Kontrollrechnung mit doppelter Genauigkeit und erneut angewandter Hafenregel nach Zeile 417 bestanden alle neun Tests bei beiden Einstellungen. Im eigenen Sandstreifen blieben beide Male 0 Wasserpunkte. Das belegt einen Auslöser und einen Ansatz zur Korrektur. Die Konfiguration der beiden ursprünglichen Rechner und die Wirkung auf andere Küsten sind offen.

**Reichweite und Film.** Gemischte Land-Wasser-Ausschnitte, in denen die gelernte Trennung zum Einsatz kommt. Die Anzahl instabiler Ufer ist unbekannt. Strand, Steg und Schiffsfarbe können großflächig kippen. **Bestand** Küsten und Häfen mit zwei Rechenvarianten vergleichen, nur bei sichtbaren Fehlern Bild und Ufermaske erneuern.

## Bestätigt · Weitere Serveraufträge

### 10 · Die Reihenfolge im Archiv entscheidet über ein Viertel der Baumartenkarte

`zutat_baumart.py:28–50,66–70,94–106,116–121`, `funde_server.py:196–203`

**Probe.** Zwei künstliche GeoTIFFs in EPSG:3035 mit je 10.000 × 10.000 Punkten à 10 m. Westkante 4.000 km, Nordkanten 3.040 und 2.940 km. Die nördliche Datei `uly_3040.tif` enthält Lärchen, die südliche `part_b.tif` Fichten. Ziel ist das Testfenster 264/174 auf Stufe 9, ausgegeben auf Stufe 13. Steht die gut benannte Datei zuerst, bekommt die andere die Zeile −2. Die Auswahl überspringt sie und speichert den falschen Index. Ergebnis **49.713.500 Punkte Lärche und 17.395.364 ohne Angabe**.

**Gegenprobe.** Nur die ZIP-Reihenfolge umkehren und den Index frisch aufbauen. Nun werden die Dateiköpfe gelesen und alle fehlenden Punkte sind Fichte. Die Lärchen bleiben gleich. Beide Varianten melden Erfolg. `test_zutat_meer.py:130–155` prüft Namen und den Rückgriff auf Dateiköpfe. Ein einziger zutreffender erster Name genügt im Programm, um alle weiteren ungeprüft zu übernehmen. Die spätere Lageprüfung sieht nur die ausgewählten Kacheln.

**Reichweite und Film.** Betroffen sind Gegenden in einer Spalte mit gemischten Namen, wenn eine ausgelassene Zeile in die Gegend fällt. Mehr als die Hälfte der bestellten Baumartengegenden schneidet mehrere Quellzeilen. Ob ein echtes Archiv gemischte Namen enthält, ist offen. Im Test fehlen auf 25,92 % der Fläche die Angaben zur Baumart. Die Darstellung hängt von der Ersatzwahl des Zeichners ab. **Bestand** verdächtige Spaltenindizes anhand der Dateiköpfe erneuern und nur betroffene Baumartenpakete neu bauen.

### 11 · In England überlebt der Fertigvermerk das einzige Bild

`england.py:174–178,216–231,294–299,320–328`, `funde_server.py:75–79,259–275,289–290,297–299,322–328`

**Probe.** Ein erfundener Ort, 8 × 8 gültige Bildpunkte, eine wartende TIFF-Datei im simulierten Arbeitsspeicher. Den Stand sichern, vor dem Versand nur den flüchtigen Ordner entfernen und neu öffnen. Der Server korrigiert seinen eigenen Bestand von 1 auf 0. Die gesonderte Ortsliste behält aber den Fertigvermerk. Ergebnis im nächsten Lauf **0 offen, 0 neue Bilder, 0 Anfragen**. Richtig wäre ein offener Ort.

**Gegenprobe.** Auch drei simulierte Lesezeitüberschreitungen mit verkürzter Wiederholungsfolge hinterlassen einen Vermerk, diesmal bei 0 von 64 Punkten und ohne Datei. Die danach verfügbare Antwort wird nie angefordert. Eine simulierte Ablehnung mit HTTP 429 lässt den Ort offen, der nächste Versuch liefert ein Bild. `test_england.py:176–193` prüft Wiederholung und Ablehnung. Die beabsichtigte Mindestdeckung für das Schreiben eines Bildes sagt nichts über den Verlust einer bereits geschriebenen Datei aus.

**Reichweite und Film.** Nur englische Orte mit verwaistem Vermerk oder erschöpften Abrufversuchen. Eine Gegend kann mehrere Orte haben. Dort kann die hochaufgelöste Aufnahme fehlen. **Bestand** Ortsvermerke gegen gesicherte Dateien und Fehlergründe prüfen, ausschließlich fehlende oder ungeklärt leere Orte wieder öffnen.

## Bestätigt · Getrennter Notebook-Betrieb

### 12 · Bei 0 von 2 Gegenden lautet das abschließende Urteil „alles fertig“

`laufen.py:186–192,355–388,419–426`, `aufkaggle.py:113–126,158–168,190–207`, `reihe/reihe.py:229–253`, `LIESMICH.md:119`

**Probe.** Zwei Gegenden mit Landschaft und Häusern, ein Arbeiter, eine Minute Restzeit. Die Startprüfung verlangt anfangs zwölf Minuten. Der Bericht hält korrekt 0 fertig und 2 offen fest. Der Arbeiter endet regulär wegen Zeitablaufs. Die leere Prüfliste besteht, das abschließende Urteil und die Warteschlange melden beide **fertig**. Dieselbe Folge bei gesetzter Stoppdatei. Richtig wäre ein verwendbares Teilergebnis mit zwei offenen Gegenden.

**Gegenprobe.** Zwei reine Häuseraufträge ergeben mit normaler Zuteilung 2 von 2. Bleibt die Datei für die Zuteilung des zweiten Auftrags leer, wie bei einem Abbruch zwischen Anlegen und Beschriften, entsteht nur 1 von 2. Der Bericht meldet sogar 0 offen und wieder Erfolg. Mit eingetragenem Besitzer entstehen wieder 2 von 2. `abholen.py:48–49` zählt ausdrücklich offene Einträge. `test_a232.py:1785–1792,2077–2096` prüft den Neustart mit Besitzer und Messungen für vorhandene Dateien. Deshalb muss die Vereinigung aller nachweisbaren Abschlüsse mit der Bestellung verglichen werden.

**Reichweite und Film.** Jeder solche Notebook-Auftrag kann einen ganzen Rest verlieren. Der direkte Serverlauf der Grundlisten hat einen anderen Abschluss. Fehlende Landschaft kann im Film eine ganze Gegend betreffen, falls keine ältere Fassung vorliegt. **Bestand** die Bestelllisten gegen tatsächliche Ergebnisse einschließlich ausdrücklich leerer Schichten prüfen. Nur die Differenz nachholen.

## Was bereits greift und was offen bleibt

- **Schon abgefangen.** Eine zu kurze Teilantwort wird erneut angefordert. Ein gegenüber dem Versand verändertes Paket fällt beim Rücklesen auf. Ein fehlendes, noch unversandtes Bild wird im allgemeinen Serverstand wieder geöffnet. Die Befunde 1, 3 und 11 beschreiben jeweils die Stelle, an der dieser Schutz nicht mehr reicht.
- **So gewollt.** Ein geprüft leeres Vektorergebnis braucht kein eigenes ZIP. Ein nach zwei Versuchen noch lückenhaftes Luftbild darf erkennbar als `nachholen` übernommen werden (`funde_server.py:225–226`). Das ist von der stillen Kürzung in Fund 7 zu unterscheiden.
- **Unklar.** Weder die echte Häufigkeit auf dem Server noch die Konfiguration der beiden ursprünglichen Testrechner ist aus den Auftragslisten abzulesen. Ein konkreter Schaden im fertigen Film lässt sich ohne Zeichner und betreffende Pakete nicht beziffern.

## Mein Urteil über das gesamte Rechenprogramm

Die folgenden Einschätzungen beziehen sich auf alle drei Prüfungen, einschließlich [Boden, Farbe und Klassen](https://github.com/fuxinger/Albumist-Research/pull/221) und [Häuser, Dächer, Straßen und Wasser](https://github.com/fuxinger/Albumist-Research/pull/223). Sie sind meine fachliche Bewertung.

### Schulnote in fünf Sätzen

Ich gebe dem Rechenprogramm eine **3+**. Die Verbindung von Gelände, echten Dachformen und farblich angeglichenen Nahaufnahmen aus freien Quellen ist seine größte Stärke. Die getrennten Pakete machen es möglich, einen schlechten Hang oder ein fehlendes Dach gezielt zu ersetzen. Für die Abnahme wiegt schwer, dass ausgerechnet ein ganzer Hang, eine Häusergruppe oder der wichtigste Halt fehlen kann, während der Auftrag grün ist. Für eine Zwei müsste ich mich darauf verlassen können, dass jeder bestellte Teil entweder geprüft vorliegt oder sichtbar offen bleibt.

### Was ich genau so behalten würde

- **Die Trennung von Landschaft, Vektoren, Dächern und Bildern.** Eine bessere Dachform soll nie einen erneuten Satellitenlauf verlangen. Die kleinen, getrennt lesbaren Bildkacheln passen dazu.
- **Die Abstufung nach Entfernung.** Die Kamera braucht am Halt ein anderes Bild als hoch über der Strecke. Die feinste Aufnahme dort einzusetzen und außen weich auszublenden ist die richtige Idee.
- **Die Tests an konkreten Motiven.** Das Paar aus hellem Schiff und schmalem Steg ist mehr wert als ein durchschnittlicher Fehlerwert für einen ganzen Hafen. Es zeigt, was eine Verbesserung bewahren muss.
- **Rücklesen und eigenes Prüfen.** Die Kontrolle der tatsächlich übertragenen Bytes hat im Versuch einen echten Zweck erfüllt. Auch die Unterscheidung zwischen „leer“ und „nie gerechnet“ in `zutatlauf.py:18–32` würde ich übernehmen. Bei zwei Bestellungen und nur einem ausdrücklich leeren Ergebnis meldete sie genau eine Lücke.

### Was ich weglassen würde

| Weglassen | Was es kostet |
|---|---|
| Doppelte Buchführung über fertige Pakete im Sonderlauf und im Versand | Jeder Sonderlauf braucht eine kleine Übersetzung seiner Ergebnisse in eine gemeinsame Liste. Ein einzelnes Programm kann danach den Gesamtabschluss nicht mehr alleine bestimmen. |
| Weitere Farbregeln für einzelne Orte, solange sich dieselbe Küste je nach Rechner ändert | Manche schwierige Bucht bleibt zunächst weniger schön. Dafür lässt sich die nächste Korrektur an denselben Bildern verlässlich beurteilen. |
| Neue flächendeckende Zutaten für Gegenden, die auf keiner geplanten Reise aus der Nähe vorkommen | Spontane Fahrten abseits der geplanten Strecken haben zunächst weniger lokale Details. Bereits gerechnete Zutaten würde ich behalten. |

### Zehn Verbesserungen nach Nutzen für den Film

Meine Schätzung gilt je Änderung für eine Person einschließlich kleiner Gegenproben. Die Laufzeit neuer Produktionsaufträge ist darin nicht enthalten. Die Reihenfolge bewertet den sichtbaren Gewinn. Den Abgleich der laufenden Lieferungen würde ich unabhängig davon sofort vorziehen.

| Rang | Änderung und erwarteter Gewinn | Aufwand | Risiko |
|---:|---|---:|---|
| 1 | Fehlenden Boden, fehlende Klassen und ungültige Nullhöhen unabhängig an einer zweiten Landmaske prüfen. Ganze Hänge und Inseln bleiben erhalten. | 2–3 Tage | Mittel. Echte Wattflächen und tiefe Senken dürfen nicht aussortiert werden. |
| 2 | Quellenverzeichnisse erst nach der letzten vollständigen Seite freigeben, Teilantworten gegen die angeforderten Positionen prüfen. So fällt kein Ort wegen einer einzigen schlechten Antwort aus. | 1–2 Tage | Gering. Strengere Prüfung lässt mehr Aufträge zunächst offen. |
| 3 | Je Halt die benötigten Bodenpakete und den Anteil scharfer Bildpunkte im zentralen 200-m-Quadrat festhalten. Nur fehlende Flächen aus der zweiten Aufnahme ergänzen. | 1–2 Tage | Mittel. Beim Mischen können neue Farbgrenzen entstehen. |
| 4 | Benachbarte Landschaften an identischen Weltpunkten vergleichen und für den gemeinsamen Rand dieselbe Bildauswahl und Höhenglättung verwenden. Das verhindert sichtbare Streifen quer zur Fahrt. | 3–5 Tage | Hoch. Eine andere Bildauswahl kann gute Nachbarflächen verändern. |
| 5 | Uferrechnung numerisch stabilisieren und an Schiff, Steg, Kies und Strand mit mehreren Threadzahlen abnehmen. | 1–2 Tage | Mittel. Eine pauschal stärkere Hafenregel kann helle Strände übermalen. |
| 6 | Dächer aus mehreren Umrissen vollständig verarbeiten und am Hang die Höhe über dem örtlichen Gelände prüfen. Das schützt die Silhouette dicht bebauter Orte. | 2–4 Tage | Hoch. Kleine Anbauten können mit Gelände verwechselt werden. |
| 7 | Häuser und Gebäudeteile vor dem Zuschnitt fest einander zuordnen. Überlappende Dachquellen und Projektionsstreifen gemeinsam prüfen. Türme behalten ihr Gebäude, doppelte Dächer entfallen. | 3–5 Tage | Hoch. Nachbarn müssen dieselben Zuordnungen verwenden. |
| 8 | Am äußeren Luftbildrand den Versatz auf null zurückführen und den Übergang auf beiden Seiten lesen. Wege laufen ohne Knick weiter. | 4–8 Stunden | Mittel. Ein zu kurzer Übergang erzeugt Doppelkonturen. |
| 9 | Brücken und andere abschnittsweise Straßeneigenschaften beim Schnitt auf die Restlänge umrechnen. Die Brücke bleibt über dem Wasser. | 1–2 Tage | Mittel. Mehrere getrennte Reststücke brauchen jeweils eigene Intervalle. |
| 10 | Für jeden Auftrag Soll, Ergebnis und rückgelesene Fassung zusammenführen. Neustarts dürfen nur tatsächlich begonnene Versuche zählen. Damit erreichen die berechneten Details auch den Film. | 2–4 Tage | Mittel. Alte Berichte können einen zusätzlichen Bestandsabgleich erfordern. |

### So würde ich heute neu anfangen

**Mit einem Server, ohne Budget und bis zum 7. Januar würde ich zuerst eine vollständige Reise bauen.** Den Bestand würde ich als lesbare Eingabe weiterverwenden. Neue Quellen würde ich in dieser Frist nicht einführen. Für jede verwendete freie Quelle würde ich Fassung, zulässige Nutzung und erforderlichen Herkunftstext mit der betroffenen Schicht verbinden. Ungeklärte Quellen blieben draußen.

1. **Am ersten Tag die Fahrt festlegen.** Aus Strecke, Halten und größter sichtbarer Entfernung entsteht eine Liste der benötigten Gegenden samt Nachbarn. Überall entlang der Fahrt müssen Boden, Grundfarbe und Vektoren zusammenpassen. Die engen Umkreise der Halte bekommen zuerst Dächer und Luftbilder.
2. **Jede Gegend aus einem größeren Ausschnitt berechnen.** Eine gemeinsame Regel bestimmt die Lage der Bildpunktmitten. Beide Nachbarn rechnen einen überlappenden Rand mit denselben Quellfassungen und schneiden erst danach zu. Häuser erhalten vorher einen eindeutigen Besitzer. Der Leser findet auch Teile, die über die Grenze ragen.
3. **Eine dauerhafte Auftragsliste auf dem Server führen.** Eine kleine lokale Datenbank reicht. Ein Eintrag verbindet Gegend, Schicht, Fassung, erforderliche Nachbarn und bestellte Halte. Ein Arbeiter schreibt in eine neue Datei und prüft das gelesene Ergebnis. Erst wenn die gesicherte Kopie zur ursprünglichen Prüfsumme passt, löst sie die letzte gute Fassung ab. Ein Abbruch lässt die frühere Fassung nutzbar.
4. **Die restliche Rechenzeit nach gemessenem Durchsatz vergeben.** Zuerst eine Küste, eine Stadt und einen Berghang als zusammenhängende Nachbarpaare prüfen. Danach Grundlücken entlang der Reise schließen, dann Nahaufnahmen, zuletzt optionale Zutaten. Wie viele weitere Gegenden der Server schafft, würde ich erst aus diesen Laufzeiten ableiten.
5. **Den 6. Januar für Abnahme und Übergabe freihalten.** Aus dem gesicherten Bestand ohne Zwischenspeicher die Reise erneut einlesen. Grenzstreifen, Ufer, Halte und Hausumrisse als zusammenhängende Ausschnitte vergleichen. Eine Liste mit verbleibenden Lücken und der letzten brauchbaren Fassung gehört zur Übergabe. Ohne Zeichner bleibt die eigentliche Filmabnahme offen.

## Prüfgrenzen und Lesestand

Ausschließlich lokale Nachrechnungen mit eigenen Eingaben, temporären Dateien und simulierten Dienstantworten. Kein Abruf bei den im Programm genannten Stellen, kein Produktionslauf, keine Änderung an den gelieferten Dateien. Alle eigenen Testfelder, Orte und Zahlenbeispiele sind künstlich. Die groben Reichweiten aus den Listen beschreiben mögliche Einsatzorte.

- 22 ausgewählte vorhandene Tests für Versand, Dachserver und weitere Serveraufträge bestanden. Der Kalenderstopp war dabei neutralisiert. Den Test mit echter Prozessbeendigung habe ich ausgelassen. Weitere 26 ausgewählte Zutatentests bestanden, teilweise mit lokalen Adaptern.
- Für die neun Bildtests liefen die betreffenden Originalfunktionen isoliert mit NumPy 2.3.5, OpenBLAS 0.3.30 und System-OpenCV 4.10 über eine lokale Schnittstelle. Die im Projekt festgelegten Paketversionen standen hier nicht vollständig zur Verfügung. Die Kontrollvarianten liefen nur im Arbeitsspeicher.
- Bei den Betriebsproben waren Arbeiter, externe Ablagen und Antworten lokal nachgebildet. Für Fund 1 wurden echte Parquet-Dateien und der Paketleser verwendet. Bei 6 blieb die Tonwertumrechnung erhalten, die Bildkompression entfiel. Bei 7 war die eigentliche Bildrechnung ersetzt, bei 8 der Farbabgleich und die Kompression. Bei 10 las GDAL die künstlichen GeoTIFFs, gezählt wurde vor der Bildkompression. Bei 11 waren Bildleser und TIFF-Ausgabe nachgebildet. Keine vollständige Ausführung der gesamten Testsammlung.
- Alle 35 in Teil 3 verlangten Programmdateien einschließlich der 14 Zutatenmodule wurden vollständig gelesen. Für diesen Teil nur auszugsweise oder über Querverweise geprüft wurden `laufen.py`, `abholen.py`, `dachlauf.py`, `overture.py`, `vektor.py`, `pruefen.py`, `gitter.py`, `bild.py`, `klassen.py`, `quellen.py`, `ausschnitt.py`, `paket.py`, `dicht.py`, `stadt3dlauf.py`, `reihe/reihe.py` und `a136/zwischenstand.py`. Bei den ergänzend betrachteten Tests behandle ich `test_a232.py`, `test_aufliste.py`, `test_luftbild.py`, `test_luftlauf.py`, `test_luftszenen.py` und `test_uferlinie.py` als teilweise gelesen. Auftrags- und Datenlisten wurden gezielt ausgewertet, nicht vollständig gelesen.
