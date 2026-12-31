# Teil 23.1 · Boden, Farbe und Klassen

## Was beim laufenden Auftrag zuerst zu prüfen ist

**Im lokalen Test akzeptierte die Serverprüfung eine Gegend mit 50 % offenem Boden.** Das Paket meldete zugleich 100 % Abdeckung des gezählten Landes. Eine fehlende Hilfskarte hatte die Hälfte des Hangs aus der Landzählung entfernt. In einem zweiten Test bekam 80 m hohes Land Wasserfarbe. Die gemeldete Farblücke sank dabei auf null.

| Reihenfolge | In fertigen und neu ankommenden Paketen suchen | Was anschließend zu tun ist |
|---|---|---|
| 1 · Boden | Hoher Wert für `boden_offen` trotz guter GEM-Abdeckung. Daneben ganze Nullquadrate auf Land, auch ohne Warnung. | Erst gegen Landmaske und gröbere Höhe prüfen. Bei echten Lücken Höhe samt Rand ersetzen. |
| 2 · Farbe und Klassen | Klasse 0 deutlich über Meeresniveau, fehlende Farbe über Land, unerwartet viel geschätzte Farbe. | Quellenzustand und Bild prüfen. Nur die betroffenen Schichten nachholen. |
| 3 · Bäume | Baumanteil auf Schnee oder Eis und ganz leere Viertel mitten im Wald. | Bäume auf Eis lassen sich direkt im Paket entfernen. Fehlende Viertel brauchen die Quelle erneut. |
| 4 · Nachbarn | Verschiedene Bildfelder oder unterschiedliche Glättung an derselben Grenze. | Zuerst beide Seiten gemeinsam ansehen. Ein Wechsel der Quelle allein beweist keine sichtbare Naht. |

**Kein Beleg für einen pauschalen Neulauf.** Die Auftragslisten zeigen den Gesamtauftrag. Der aktuelle Bearbeitungsstand fehlt. Die Fälle sind nach möglicher Reichweite geordnet, mit Vorrang für den laufenden Auftrag. Wie viele der noch offenen Gegenden tatsächlich betroffen sind, lässt sich aus den Listen allein nicht zählen.

## Laufender Auftrag · bestätigte Fehler im Programm

Alle nummerierten Fälle sind mit künstlichen Eingaben nachgerechnet. Je nach Fall wurde das Ergebnis einer Funktion, das geschriebene Paket oder zusätzlich die Übernahme geprüft. Die Zahlen in den Proben sind Testwerte. Die Modellrechnung belegt den Fehlerweg, die Häufigkeit im Bestand bleibt offen. Beim Einsammeln prüft `aufliste.py:187–214,665–669` Dateien und Prüfsummen. Die zusätzliche Bodenprüfung gilt für die zweite Liste. Sie prüft keine Bildpunkte. Aussagen zum Film beschreiben die mögliche Wirkung der gemessenen Abweichung. Der Zeichner lag nicht vor.

### 1 · Fehlt GLO-30, kann ein Hang als Wasser aus der Bodenprüfung fallen

`gelaende.py:45–59` · `gem.py:124–133,164–181` · `hoehe.py:199–202` · `aufliste.py:58–59,198–204`

**Probe.** 1.536 × 1.536 Punkte, außen je 512 Rand, alle Punkte zum Ersetzen freigegeben. Die alte Höhe beginnt bei 100 m und steigt je Spalte um 0,125 m. GEM-15 v2 liegt überall 8 m tiefer. Das Hilfsraster GLO-30 entspricht der alten Höhe, links fehlen 768 Spalten. Aus „fehlt“ wird eine ebene Nullfläche. In Zeile 768, Spalte 640 (ab 0 gezählt) bleiben **180 statt 172 m**. Der Wasserfilter verwirft dort die gute Messung. Schon eine Lücke von 20 × 20 Punkten kostet auf diesem Hang alle 400 Werte, bei 19 × 19 bleiben alle erhalten.

**Gegenprobe.** Innen sind 50 % offen, `anteil_land` ist 1,0. Mit diesen Werten im Paketkopf und gültiger Prüfsumme übernahm `einsammeln` das Testpaket. Fehlt links nur GEM bei vollständigem GLO, bleiben ebenfalls 50 % offen, der Landanteil fällt auf 0,5 und dieselbe Prüfung lehnt ab. Mit GEM-Statistik gilt ausschließlich die Grenze von 95 % Landabdeckung, ohne sie die von höchstens 1 % offenem Boden. `test_gem.py:121–129` prüft echtes Meer, `test_aufliste.py:254–267` deckt diesen Widerspruch nicht ab.

**Reichweite und Film.** Jede ausreichend große GLO-Lücke auf zu ersetzendem Land kann den Fehler auslösen. Für die irreführende Quote muss noch anderes Land mitgezählt werden. 8 m Resthöhe können Baumkronen oder Bebauung als Buckel im Boden zeigen. **Bestand.** Nur bestätigte Landlücken und betroffene Ränder neu rechnen. Auch echtes Wasser kann den offenen Anteil erhöhen.

### 2 · Eine unlesbare Klassenkarte kann Land mit Wasserfarbe füllen

`klassen.py:41–61,73–85` · `laufen.py:261–264,273–282` · `farbe.py:620–639` · `abholen.py:38–43`

**Probe.** Als Lesefehler diente die lokal erzeugte GDAL-Meldung zu einem defekten TIFF. „not recognized“ wird wie eine fehlende Meerkachel abgehandelt. Auf 512 × 512 Punkten bleiben alle Klassen 0. Bei 75 m Höhe und Farbe (100, 300, 700) nur links füllt das Programm auch rechts diese Farbe ein. Das Paket enthält keine Klassenkachel und meldet **0 % Wasser, 50 % geschätzt, 0 % Farblücke**. Die Nachprüfung fordert keine Wiederholung an.

**Gegenprobe.** Ein Fehler 503 bricht ab. Mit Klasse 1 bleibt die Lücke bei 50 % und wird gemeldet. In einer zweiten Probe hatte nur die Mitte von 256 × 256 Punkten keine Klasse und keine Farbe, lag aber 80 m hoch, umgeben von Wasser. Die Mitte erhielt die Farbe des Meers. Das Paket wurde übernommen. Die Höhenprüfung für offenes Meer kommt erst nach dem Füllen der Farbe. `LIESMICH.md:41–44` beschreibt diese Schätzung für offenes Meer. `test_a232.py:405–424,1271–1273` prüft die Maske und die Höhenregel getrennt.

**Reichweite und Film.** Überall, wo die Klassenquelle über Land so ausfällt, fehlt die Landart. Bei zusätzlicher Bildlücke und vorhandener Vergleichsfarbe kann Land wie Meer aussehen. **Bestand.** Klasse 0 bei mindestens 2 m Abstand vom Meeresspiegel gezielt prüfen. Fehlende Klassen ersetzen, bei falscher Wasserbehandlung auch Wassermaske und Farbe erneuern. Der geschätzte Anteil allein verrät den Ort nicht.

### 3 · Eine vollständig ungültige Höhenkachel gilt als gemessene Null

`hoehe.py:33–43,53–72,179–202,221` · `test_a232.py:146–157`

**Probe.** Neun künstliche PNG-Kacheln zu 512 × 512 Punkten, in der Mitte nur −32.768, ringsum und in der gröberen Stufe 12 durchgehend 240 m. Im Test war Stufe 14 im Verzeichnis vorhanden, kein zusätzlicher Laser griff ein. Schon beim Lesen wird die Mitte zu 0. Die separate Klassenprüfung lässt sie zugleich als Wald gelten. Der Lauf meldet 100 % Kacheln vorhanden, 0 % Meer oder leer und keinen offenen Boden. Auch nach Packen und Lesen mit JPEG 2000 steht dort **0 statt 240 m**.

**Gegenprobe.** Stufe 12 lieferte einzeln 240 m. Im Lauf wird sie nur bei verbliebenen Fehlwerten oder verworfenen Kacheln angefordert. Der Originaltest verlangt bei ausschließlich ungültigen Werten ausdrücklich Null, prüft aber keine Landlage. Die erzeugten Kennzahlen bestanden die lokale Übernahme. Über Land müsste die gröbere Stufe einspringen oder der Lauf den Ausfall melden.

**Reichweite und Film.** Nur vollständig ungültige, als Datei vorhandene Kacheln über Land ohne wirksame spätere Korrektur. Möglich ist eine quadratische Senke von mehreren Kilometern Breite. **Bestand.** Nullquadrate gegen gröbere Höhe und Nachbarn prüfen. Nur falsche Höhen samt Rand ersetzen.

### 4 · Die Wolkenmaske wählt ein Bildstück, das gar nicht geladen wurde

`farbe.py:169–195,350–360,642–662,709–712,724–748` · `laufen.py:258–266` · `bild.py:51–61` · `paket.py:52–54` · `aufkaggle.py:56–59` · `abholen.py:38–43`

**Probe.** Zwei Masken von 5.490 × 5.490 Punkten. Tag A ist bis Spalte 5.119 geladen und frei, Tag B ab 5.120. Beide gelten in den Zeilen 45–54, Spalten 5.050–5.059 als verdeckt. Das passende Stück ist Nummer 9, gezählt ab 0. Bei 512 Maskenpunkten pro Stück ist das letzte Stück kürzer. Die verkleinerte Karte verteilt dagegen alle elf Stücke gleichmäßig und ermittelt Nummer 10. Die Ersatzwahl sperrt A und nimmt B. Bei Farbwert 900 in A und neutralem Abgleich ergeben sich **20 × 20 schwarze Bildpunkte statt 900 je Kanal**.

**Gegenprobe.** Fragt die Maske an der fraglichen Stelle nach Stück 9, liefern alle 400 Punkte wieder 900. Auf einer Achse weichen 660 von 5.490 Zuordnungen ab. Das ist keine Fehlerquote der fertigen Bilder. `test_a232.py:702–715` verwendet gleich große Stücke. 400 leere Punkte auf 8.192 × 8.192 liegen unter der Meldeschwelle von 0,05 %. Im getrennten Pakettest übernahm der Servercode sogar eine vollständig leere Farbeingabe über Acker mit `farbe_leer = 1`. Die spätere Auswertung würde diesen Extremfall melden. `farbe.py:796–797` stoppt eine aufgerufene Kachel ohne brauchbare Aufnahme, greift aber bei leerer Kachelauswahl nicht.

**Reichweite und Film.** Das betrifft nur stückweise geladene Bilder mit dauernder Verdeckung im falsch zugeordneten Streifen. Andere Aufnahmen, die zweite Jahreszeit oder eine Nachbarkachel können die Lücke noch füllen. In der Probe ist der schwarze Fleck im Quellbild 200 m breit. **Bestand.** Leere Farbflächen über Land suchen und dort nur die Farbe erneuern.

### 5 · Die direkte Baumrechnung lässt Wald auf Eis stehen

`klassen.py:143–161` · `laufen.py:280–296` · `zutat_baumhoehe.py:25–26,38–44`

**Probe.** Für Fassung 2 ein Feld aus 4.096 × 4.096 Baumhöhen von 11 m, darunter ausschließlich Klasse 7. Die direkte Rechnung schreibt auf **allen 262.144 Zielpunkten 11 m und 8/8 Bewuchs** ins Paket. Nach der für dieselbe Quelle beim Nachrüsten angewandten Eisregel müssten beide Werte 0 sein.

**Gegenprobe.** Beim Nachrüsten von Fassung 1 verwirft der Code mit denselben Feldern den gesamten Bewuchs. Bei schon vorhandener Fassung 2 überspringt er die Gegend. `test_zutat_baumhoehe.py:72–86` prüft nur den Weg über die Zusatzdatei.

**Reichweite und Film.** Jede direkt mit Fassung 2 gerechnete Gegend, in der Baumanteil größer 0 auf Klasse 7 fällt. Die Schnittmenge lässt sich im Bestand genau zählen. Bäume auf Schnee oder Gletschern sind möglich, falls der Zeichner sie nicht selbst ausschließt. **Bestand.** Baumhöhe und Anteil dort im vorhandenen Raster nullen und das Paket samt Prüfsumme erneuern. Keine neue Messung nötig.

### 6 · Ein später 404 kann ein Viertel der Baumkarte leeren

`klassen.py:105–117,130,153–161` · `netz.py:217–218,253–257,306–316` · `laufen.py:288–295`

**Probe.** Vier simulierte Dateien der Baumfassung 2 zu je 8.388.609 Bytes, nacheinander gelesen. Alle melden ihre Größe. Von der vierten kommen noch 8.388.608 Bytes, beim letzten Byte der Fehler 404. Die Lesefunktion überspringt das gesamte Viertel und meldet insgesamt Erfolg. Bei konstant 12 m Wald liefern die drei Kontrollpunkte **12 m und 8/8**, der vierte **0 m und 0/8**. `baum_da` wird trotzdem wahr.

**Gegenprobe.** Ein von Anfang an fehlendes Meeresviertel ist vorgesehen und in `test_a232.py:1358–1381` geprüft. Der Fehler hier ist ein 404 nach belegtem Teilabruf. Er müsste den Auftrag offenlassen oder eine Wiederholung auslösen. Für Zeitüberschreitungen gilt dieser Befund nicht.

**Reichweite und Film.** Der getestete Fall setzt diese widersprüchliche Antwort über bewachsenem Land voraus. Ein Viertel kann an einer geraden Grenze kahl werden. **Bestand.** Ganz leere Viertel mit der Waldklasse und, soweit vorhanden, den Abrufmeldungen vergleichen. Bei Ausfall nur die Baumschichten nachholen.

### 7 · Vier leere Ecken schlagen 36 gültige Höhen im Inneren

`satellit.py:128–151,177–186` · `haeuser.py:128–139`

**Probe.** Zwei deckungsgleiche Raster von 10 × 10 Punkten, Ursprung (0, 20), Schritte (2, −2), Hausrechteck von (2, 2) bis (18, 18). Für die Probe das ganze Raster als Lesefenster verwenden. Von 64 Mittelpunkten deckt A die inneren 6 × 6 mit 24 m, B den Rand mit 28 Werten zu 6 m. Alles Übrige ist leer (−99). Die Vorauswahl prüft nur vier Ecken. A erhält 0 Treffer. B gewinnt mit **6 statt 24 m**, obwohl die Regel das Bild mit den meisten gültigen Innenpunkten bevorzugt.

**Gegenprobe.** Als einzige Änderung erhielt `A[9, 9]` außerhalb des Hauses den Wert 24. Nun erkennt die Messung 36 Treffer und liefert 24 m. `test_a232.py:1137–1155` vergleicht eine halbe mit einer vollständigen Abdeckung. Der spätere Höhenvergleich kann das Ergebnis ersetzen, erkennt aber die übergangene Messung nicht.

**Reichweite und Film.** Nur bei Google 2.5D, lückenhafter Deckung und leeren Prüfecken. Ein Unterschied von 18 m erreicht den Film nur, wenn diese Höhe am Ende maßgeblich bleibt. **Bestand.** Bei verdächtigen Objekten die Punkte innerhalb der Umrisse ohne Eckentest neu zählen. Bei Änderung nur die abhängigen Haushöhen aktualisieren.

### 8 · Zwei Nachbarn mischen an der Grenze verschiedene Satellitenbilder

`gitter.py:79–85,112–129` · `laufen.py:77–90` · `block.py:38–53` · `LIESMICH.md:56–57`

**Probe.** Frei gewähltes Nachbarpaar außerhalb der Auftragslisten, Stufe 9, Spalten 265 und 266, Zeile 171. Für den Geometrietest jeden Kandidaten verfügbar setzen. Auf Höhe der Bildzeile 4.096 liegen die Randpunkte beiderseits tief genug in zwei Feldern der UTM-Zonen 31 und 32, dass beide Gewicht 1 hätten. Die Vorauswahl begrenzt Zone 31 auf 3,9° Abstand von ihrer Mitte. Der rechte Block beginnt bereits außerhalb. Bei konstant 1.400 und 1.000 je Kanal folgt **links 1.200, rechts 1.000**. Mit denselben beiden Feldern sind es beidseits 1.200.

**Gegenprobe.** `test_a232.py:102–115` besteht für sieben andere Paare. An 301 Stellen je gemeinsamer Kante habe ich physische Felder nach Projektion und Ecke verglichen. Berücksichtigt wurden nur Felder, in die eine Grenze mehr als 25 m hineinreicht. Im Kontrolllauf mit auf 9° erweiterter Suche verschwanden die festgestellten Auslassungen. Das ist eine Ursachenprobe, keine Empfehlung für eine neue feste Grenze.

**Reichweite und Film.** Mehrere Dutzend West-Ost-Paare sind unter der Verfügbarkeitsannahme Kandidaten. Eine sichtbare Farbkante braucht tatsächlich vorhandene Bilder mit unterschiedlichen Farbtönen. **Bestand.** Erst die verwendeten Felder und Aufnahmen auf beiden Seiten vergleichen. Nur wo die fehlende Beimischung etwas ändert, die Farbe erneuern.

### 9 · Am Wechsel von grobem zu feinem Boden wird derselbe Grat zweimal verschieden geglättet

`hoehe.py:81–85,205–219` · `dicht.py:82–93` · `ausschnitt.py:119–137`

**Probe.** Durchgehender waagerechter Grat, drei Zeilen auf 130 m, alles andere 100 m. Links fehlt die feinere Stufe, rechts ist sie vorhanden. Kein Laser und kein GEM-Gewicht. Beim Glätten verlängert jeder Block seine eigene Entscheidung in den Rand. Am selben Punkt entstehen **120,76 und 130 m**.

**Gegenprobe.** Nach verlustfreier JPEG-2000-Probe mit Schritten von 1/16 m und dem Überblenden über acht Randpunkte beträgt der Anstieg von Position −9 bis +8 noch 9,25 m. Bei genau demselben Quellenwechsel innerhalb eines Blocks sind es über diese Strecke 0,61 m. Die Grenze liegt vor Position 0. `test_a232.py:1481–1499` packt bereits übereinstimmende Ränder. Das Überblenden mildert den Übergang, beseitigt seine Ursache aber nicht.

**Reichweite und Film.** Nur Grenzen mit verschiedener Glättungsentscheidung und entsprechendem Relief. Bei einigen Dutzend Paaren nennt das Verzeichnis nur auf einer Seite eine Quelle feiner als 10 m. Auch innerhalb derselben Quellenliste kann die Abdeckung wechseln. Die tatsächliche Feinabdeckung je Randkachel ist damit offen. Ein Grat kann im Licht an der Blockgrenze abknicken. **Bestand.** Nur auffällige Grenzstreifen beider Seiten mit gemeinsamer Glättungsmaske neu berechnen.

### 10 · Eine neue Insel kann ohne Quellenangabe ins Paket kommen

`gem.py:10,164–181` · `hoehe.py:199–202,214–219,229–230` · `laufen.py:219–223` · `paket.py:45–51`

**Probe.** Auf 1.536 × 1.536 Punkten mit 512 Rand sind alte Höhe und GLO überall 0. Alles darf ersetzt werden. GEM-15 v2 liefert um (768, 768) einen Kegel. Von 17 m an der Spitze nimmt die Höhe um 0,9 m je Rasterabstand ab, bis sie 0 m erreicht. **1.049 Punkte ändern sich.** Die Funktion gibt trotzdem weder Gewichte noch Quellenstatistik zurück, weil zuvor kein Land gezählt wurde. Auf grobem Boden glättet der nächste Schritt die Spitze auf 15,32 m. Mit dem vorgesehenen Schutz blieben es 17 m.

**Gegenprobe.** Ein zusätzlicher, unveränderter Hang von 40 × 40 Punkten genügt, damit Gewicht und Statistik erscheinen. Ohne Statistik fehlt GEM in der Liste der Teilquellen. Die Paketprüfung akzeptiert die vorhandene Grundquelle allein. Auch die lokale Übernahme akzeptiert den errechneten offenen Anteil von 0,39 %. `test_gem.py:193–205` prüft die Inselform, lässt die zwei weiteren Rückgaben außer Betracht.

**Reichweite und Film.** Nur wenn GEM tatsächlich Höhen beiträgt und zugleich im Inneren kein altes, zu ersetzendes Land zählt. Auch ein Block mit ausschließlich amtlich vermessenem sonstigem Land kommt infrage. Die fehlende Quellenangabe ist unsichtbar, die abgeflachte Insel kann sichtbar sein. **Bestand.** Herkunft nachweisen und Angabe samt Pflichttext ergänzen. Höhen nur bei geänderter Form neu rechnen.

## Bestätigte Fehler bei Nacharbeiten und außerhalb der laufenden Listen

### 11 · Beim Tausch der Höhen bleibt eine alte Wasserfläche bestehen

`laufen.py:230–249,273–282` · `klassen.py:73–75` · `test_a232.py:1822–1849`

**Probe.** Für 512 × 512 Punkte liefert die Klassenquelle durchgehend 0. Bei zunächst 0 m Höhe macht der reguläre Lauf daraus Wasser. Nun die mittleren 256 × 256 Punkte auf 12 m anheben. Der reine Höhentausch schreibt die 12 m, behält aber **100 % Wasser**. Eine vollständige Neurechnung mit exakt denselben neuen Höhen ergibt **75 % Wasser**. 65.536 Punkte wechseln dort korrekt zurück zu „unbekannt“.

**Gegenprobe.** Der vorhandene Test fordert bytegleiche Übernahme der übrigen Schichten, wechselt aber von 100 auf 250 m. Beide liegen außerhalb des Bereichs, in dem fehlende Klassen als Wasser ergänzt werden. Genau diese Abhängigkeit fehlt im Schnellverfahren.

**Reichweite und Film.** Nur reine Höhentausche, wenn bei ursprünglich fehlender Klasse der Betrag der Höhe von unter 2 m auf mindestens 2 m wechselt oder umgekehrt. Echtes Wasser der Klasse 8 bleibt gültig. Eine falsche Wasserfläche ist möglich, wenn der Zeichner die Klasse verwendet. **Bestand.** Bei solchen Wechseln ursprüngliche Klassen erneut auswerten, Klassen und Wasseranteil ersetzen. Das fertige Höhenraster bleibt. Aus Klasse 8 allein lassen sich echtes und ergänztes Wasser nicht unterscheiden.

### 12 · Die HRDTM-Zwischendatei verliert hohe Gipfel

`hrdtm.py:93–102` · `laser.py:204–208,240–242,282–288` · `hoehe.py:116–123` · `test_a232.py:317–345`

**Probe.** Drei zulässige Messwerte im selben Raster. Der Schreiber rundet auf Dezimeter und speichert eine vorzeichenbehaftete 16-Bit-Zahl.

| Eingang und Soll beim Lesen | Gespeichert | Tatsächlich gelesen |
|---|---:|---|
| 3.276,7 m | 32.767 | 3.276,7 m |
| 3.276,8 m | −32.768 | leer, identisch mit der Fehlwertmarke |
| 3.500,0 m | −30.536 | leer, vom Höhenfilter verworfen |

**Gegenprobe.** Die Eingangskontrolle lässt alle drei Werte durch. Der Lesefilter verwirft die übergelaufenen Werte. An der Stelle kann Ersatzgelände übrig bleiben, obwohl die Datei vorhanden ist. Der Rastertest prüft die Lage bei viel kleineren Höhen. Der Schreiber ermittelt die Maxima für das Verzeichnis vor der Umwandlung.

**Reichweite und Film.** Eine Handvoll Gebiete dieser Quelle überschreitet laut Maxima die Zahlengrenze. Keines davon steht in den beiden Serverlisten. Wie viel Gipfelprofil tatsächlich fehlt und ob es im Film auffällt, ist ohne die Zwischendateien offen. **Bestand.** Nur betroffene Zwischendateien mit größerem Wertebereich neu erzeugen, die tatsächlich verwendeten Höhen samt Rändern vergleichen und Abweichungen ersetzen.

## Gegenproben und offene Fragen

- **Schon abgefangen bei der vollständigen Prüfung.** Nach dem Ändern eines Bytes bei unveränderter Dateigröße meldete `ablage.py:19–21` die Datei weiter als vorhanden. `ablage.py:43–46` fand die Abweichung. Auch `aufliste.py:194–197` vergleicht beim Einsammeln die Prüfsumme.
- **So gewollt.** Beim Test mit zwei verschiedenen Rechnerkennungen nahm nur die erste den Auftrag an. Die zweite konnte ihn auch über die Umverteilung nicht übernehmen. Dieselbe Kennung durfte nach einem Neustart weiterarbeiten (`laufen.py:186–205`). Für diesen Fall gibt es keinen Beleg für Doppelarbeit.
- **Unklar.** Bei den mitgelieferten Nachbarn stimmten die Aufnahmelisten der gemeinsamen Bildfelder überein. Alle geprüften ZIP-Prüfsummen waren intakt. Im Farbstreifen über die ganze Kante fand sich kein vollständig schwarzer Punkt. Unterschiede an dieser Grenze lassen sich ohne die ursprünglichen Einzelbilder und einen Vergleich im Zeichner keinem Rechenfehler zuordnen. Das Beispiel belegt weder eine sichtbare Naht noch die Fehlerfreiheit anderer Paare.

## Ein gemessener Zeitgewinn

`hoehe.py:209–216` · Wenn die **gesamte** Glättungsmaske einschließlich des benötigten Nachbarrands grob ist, kann das Programm gleich ein Feld aus Einsen anlegen. Laser- und GEM-Gewichte danach unverändert anwenden. Bei gemischtem Rand bleibt die bisherige Berechnung nötig.

Zwei lokale Messreihen mit 9.216 × 9.216 Werten, jeweils einem Warmlauf und fünf Messpaaren. Der bisherige Aufbau dauerte im Median 0,198 und 0,185 Sekunden, die direkte Variante 0,022 und 0,021 Sekunden. Das spart **rund 0,16 bis 0,18 Sekunden je passender Gegend**, sonst 0. Alle 84.934.656 Float32-Werte der Maske waren bitgleich. Vor einer Übernahme auf dem Server auch die fertigen Gewichte und die wieder eingelesenen Höhen mit und ohne Fremdquellen Punkt für Punkt vergleichen. Die Zeitmessung gilt für den einzelnen Rechenschritt auf dem Testrechner.

## Prüfgrenzen und Lesestand

Ausschließlich lokale Nachrechnung. 18 ausgewählte Originaltests aus `test_a232.py` für Raster, Werte, Klassen, Pakete und Sicherung bestanden. Die Gegenbeispiele liefen zusätzlich mit einzelnen Originalfunktionen und verkleinerten Rastern. Fehlende Python-Bindungen und Codecs erforderten teilweise Ersatz durch die Systembibliotheken von OpenCV und GDAL, SciPy, OpenJPEG sowie unkomprimierte Testfelder an der JPEG-XL-Schnittstelle. Für vorhandene Farbbilder kam ein echter JPEG-XL-Decoder zum Einsatz. Abrufantworten und Teile der Dateieingabe waren simuliert. Kein vollständiger Produktionslauf, kein vollständiger Testlauf, kein Zugriff auf den laufenden Server oder die Quelldienste.

Alle 21 für Teil 1 genannten Programmdateien wurden vollständig gelesen. Nur auszugsweise für Gegenproben und Übergänge gelesen wurden `test_a232.py`, `test_gem.py`, `test_laser.py`, `test_mexiko.py`, `test_oberflaechen.py`, `test_punktwolke.py`, `test_aufliste.py`, `test_zutat_baumhoehe.py`, `hrdtm.py`, `laserlisten.py`, `satellitlisten.py`, `pruefen.py`, `abholen.py`, `aufkaggle.py`, `aufliste.py`, `kaggle_auftrag.py`, `netz.py`, `ansehen.py`, `vektor.py`, `haeuser.py` und `zutat_baumhoehe.py`. Große Datenlisten wurden nur für gezielte Auswertungen verwendet. Die übrigen Tests und die weiteren Programmteile gehören nicht zum abgeschlossenen Prüfumfang.
