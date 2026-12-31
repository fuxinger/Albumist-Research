# Zeichencode 2 · Häuser, Dächer und Bauwerke

**Für den Marokkofilm würde ich zuerst einen Schrägflug über eine Moschee mit freistehendem Minarett und dann über ein ummauertes Lehmviertel ansehen.** Am selben Bau kann der Zeichner dem Gebetssaal fünf Kirchenfenster und dem Minarett eine Glockenstube geben. In der zweiten Probe verlieren 25 bewohnte Häuser gemeinsam ihre Dächer, obwohl die Schutzregel für Altstädte alle 25 richtig erkennt.

Grundlage ist E30-105. Die zwölf Befunde sind nach geschätzter Verbreitung geordnet. Für „an fast jedem Ort“ fehlt mir der Beleg. Die Ortsnamen bezeichnen konkrete Prüfziele. Im Paket fehlen die Landschaften und der fertige Film. Bei gleicher Reichweite haben die Beispiele für Marokko doppeltes Gewicht. **Bestätigt** heißt hier, dass die angegebene Eingabe den beschriebenen Fehler auslöst. Ob die betreffende Karte vor Ort genau diese Eingabe liefert, bleibt offen. Die Häufigkeiten sind keine Messwerte.

Ich habe ausgewählte Originalfunktionen und Rechenschritte mit NumPy 2.3.5 und SciPy isoliert ausgeführt, darunter die Dachwahl, beide Namensprüfungen, die Dichtezählung, die Fassadenwahl und die Fehler mit leeren Listen. Für die Klosterregel habe ich die räumlichen Treffer der unten beschriebenen Rechtecke vorgegeben. Flächen, Abstände und Dreiecke sind geometrisch nachgerechnet. Kein kompletter Bildlauf, keine Downloads, keine Änderung am Programm.

**So kommen die Beispiele ins Bild.** `ort.py:52,130–135,188–194` setzt den aktiven Hauszeichner ein. Erst kommen Hausregel, Türme, Ruinen und Festungen, danach das Zeichnen. `dachwerk.py:561–648` behandelt Teile, Modelle, Tempel, Klöster, 3D-Stadt und amtliche Dächer. Soweit jeweils nicht anders angegeben, rechne ich mit gültigen oberirdischen Einzelhäusern im Nahbereich ohne zusätzliche Teile, Sondermodell, amtlichen Ersatz oder besondere Fassadenangaben.

**Grenze der Selbstprüfung.** `pruefung.py:125–145,240–246,310–352` prüft unter anderem Hausmitten im Wasser, unbekannte Nummern der Höhenquellen, Bildhelligkeit und Verdeckung. Sie vergleicht weder die Nutzung und Höhe vor und nach einer Regel noch erhaltene Dachflächen und freie Durchfahrten. Ein einzelner bestandener Test bedeutet deshalb noch kein grünes Gesamturteil. Die folgenden Gegenproben benennen jeweils die Stelle, die den Fehler verhindern könnte.

## 1 · Rabat und Salé, Hafen am Bou-Regreg · an vielen Küsten · **bestätigt**

**Ein großes Haus steht ohne Plattform im Wasser.** `zutaten.py:43–49,533–543` speichert die Ebene `gebaeude` vor Ort als `building.parquet`. `anleger.py:71–92` fragt weiter nach `gebaeude`. `regeln.py:114–120` und `welt/bauplan.py:12–17` verwenden den Namen wörtlich. Ein frisch erzeugter Ort liefert daher hier null Häuser.

**Probe.** Ein Gebäude von 20 × 30 m liegt vollständig im Hafenbecken, mit mindestens 3,5 m Wasser ringsum, Bebauungswert 0,8 und ohne anderen Steg. 600 m² sind mehr als 200 m² und mehr als die geforderten 70 % von 600, also 420 m². Die vorgesehene Plattform wäre 27 × 37 = **999 m²** groß. Tatsächlich entstehen **0 m²**.

**Gegenprobe.** `ufer.py:292–294`, `anleger.py:95–112,115–122` und `dachwerk.py:1113–1119` reichen nur die gefundenen Decks weiter. Die Bootshausregel in `dachwerk.py:211–225` endet unter 420 m². Bei einer tatsächlich nassen Hausmitte und 299 weiteren zählenden Häusern an Land ergibt die Wasserprüfung 1/300 = 0,00333. Die Schranke von 0,004 in `pruefung.py:321–324` bleibt eingehalten. Als Test sollte ein frisch angelegter Ort genau ein Deck liefern.

## 2 · Marrakesch, Gebetssaal am Rand der Medina · an einer Handvoll Orte · **bestätigt**

**Fünf Spitzbogenfenster über fast die ganze Wandhöhe.** `regeln.py:1673,1683` sieht für die Klasse `mosque` Typ 5 vor. In `dachwerk.py:483–486` hat die allgemeinere Angabe `subtype=religious` Vorrang. Ein 30 × 20 m großer Saal mit Flachdach und freier 30-m-Front erhält bei 11 m Höhe Typ 5, bei 12 m Höhe Typ **9**. Seine 600 m² überschreiten die zweite Schwelle von 300 m².

`dachwerk.py:1079–1094`, `welt/welt3.isph:336–339` und `welt/fassade.isph:52–61,69` führen das bis zur Wand aus. 30/6,2 gerundet ergibt fünf Fensterachsen. Die Öffnungen reichen von 0,17 × 12 = 2,04 m bis 0,87 × 12 = 10,44 m. Das sind **8,40 m hohe Kirchenfenster**. Ohne den allgemeinen Untertyp greift bei denselben Maßen Typ 5.

**Gegenprobe.** `kloster.py:122` verschont Moscheen bei der Kuppelwahl. `tempel.py:279–284` schützt hier lediglich Tempel und Schreine. `wahrzeichen.py:233–244` lässt Typ 9 stehen und `amtlich.py:177–183` kann ihn sogar erneut setzen. Für diese Probe muss die ausdrückliche Angabe „Moschee“ bei beiden Höhen Vorrang behalten.

## 3 · Marrakesch, Minarett neben dem Gebetssaal · an einer Handvoll Orte · **bestätigt**

**Das ausdrücklich bezeichnete Minarett wird zum Glockenturm.** `kloster.py:10,14–15,102–119` sucht in 3 m Abstand um religiöse Bauten über 500 m². Neben den Saal aus Probe 2 kommt ein eigenständiges, 6 × 6 m breites, 30 m hohes Haus der Klasse `minaret`, Abstand 2 m, Dach unbekannt. 36 liegt zwischen 12 und 260. 30 ist größer als 22 und als 2,4 × √36 = 14,4. Die Regel schreibt `bell_tower` und in Marokko ein Pyramidendach mit 0,7 × 6 = **4,2 m** Höhe.

**Gegenprobe.** `dachwerk.py:235,249–251,622–627,669` schützt den Turm vor der Kleinhausregel, übernimmt anschließend aber die neue Klasse. `regeln.py:1678` schaltet nur die Zwiebelhaube ab. `dachwerk.py:484–485,808,970–972` und `welt/fassade.isph:52–58` ergeben Typ 12 mit Glockenstube unter dem Helm. Bei 4 m Abstand bleibt in dieser Probe Typ 5. Ein bekanntes Minarett muss diese Klasse auch bei 2 m Abstand behalten.

## 4 · Imlil, Terrassen am Hang · an einer Handvoll Orte · **bestätigt**

**Der Berg schneidet durch das Dach.** `welt/rendern.py:144–155` liefert die Höhe an jedem Eckpunkt, `welt/haeuser.py:64–66` die vier Kanten. Für ein 16 × 8 m großes Haus mit 4 m Höhe und ausdrücklich flachem Dach steige das gezeichnete Gelände entlang der 16 m gleichmäßig von 0 auf 12 m. Die vier Eckwerte sind 0, 0, 12, 12.

`dachwerk.py:818,833–837,891–897` legt die Dachfläche auf den Mittelwert 6 plus 4 = **10 m**. Talseitig hat das eingeschossige Haus eine 10 m hohe Wand, bergseitig liegt das Dach 2 m im Boden. Ab 16 × 10/12 = 13,33 m schneidet das Gelände die Fläche. **2,67 × 8 ≈ 21,3 m² Dach verschwinden.**

**Gegenprobe.** In der Mitte eines normalen Hausplatzes würde die Einebnung helfen. Die Testmitte liegt 5.095 m östlich des Nahpunkts. Das Haus reicht von 5.087 bis 5.103 m und liegt noch im 5.200-m-Hausradius (`dachwerk.py:556,570–577`). Die Einebnung in `welt/gelaende.py:55–59,93` endet wegen des 40-m-Rands bei 5.080 m. Ein zweites Haus im Zentrum hält die Hausplatzstatistik gültig. Die Wahl der nächsten Geländestufe aus `regeln-aus-den-zehn-orten.md:189` liefert hier schon alle vier richtigen Höhen. `dachwerk.py:823–832` korrigiert Brücken und Ladenbögen. Ein normales Hanghaus braucht eine Terrasse oder einen abgestuften Baukörper. Die höchste Bodenprobe darf die Dachfläche nicht durchstoßen.

## 5 · Ouarzazate, Unterkunft mit „Kasbah“ im Namen · an einer Handvoll Orte · **bestätigt**

**Ein Akzent genügt für fünf erfundene Türme.** `festung.py:11–22` liest die Gebäudeklasse, wertet sie aber beim Ausschluss von Hotels nicht aus. Testhaus 30 × 30 m, Klasse `hotel`, Untertyp leer, ohne Dachform und Geschosszahl, geschätzte 8 m aus Quelle 5. Die Originalmuster liefern für „Hotel Kasbah“ keinen Treffer, für „Hôtel Kasbah“ und „Riad Kasbah“ jeweils einen Festungstreffer. Bei Untertyp `commercial` greift der Ausschluss wieder.

`festung.py:34–44,63–99` entfernt das Hotel. Aus 900 m² folgen 5,5 + 0,11 × 30 = **8,8 m Ringmauer**. Alle vier rechten Ecken liegen über 20 m auseinander. Es entstehen vier Türme von 11,4 m und innen ein 6 m breiter Bergfried von 13,8 m. Erwartet ist in beiden Schreibweisen ein Hotel ohne ergänzte Wehrbauten.

**Gegenprobe.** `regeln.py:36–43` zählt Quelle 5 als Schätzung, `ruinen.py:52–56` lässt das klassifizierte Hotel stehen. Später kommt die Festung über `mauern.py:48–50,77–86` ins Bild. Selbst ein deckungsgleiches Modell rettet die Probe nicht sicher. Bei 900/900 m² Deckung würde `modelle.py:214–221` das Haus verdrängen. Die ausgelagerten Mauern erhalten in `dachwerk.py:1101–1103,1125–1129` neben dem Modell nur dessen Farbton. Bei einem 8 m hohen Modell ragt der ergänzte Bergfried 5,8 m darüber hinaus.

## 6 · Fès, große Hofmoschee · an einer Handvoll Orte · **bestätigt**

**Das Gebäude findet sich selbst als Kirche und wird dadurch zum Kloster.** `kloster.py:14–28,89–103` erhält genau einen Umriss mit `subtype=religious` und Klasse `mosque`. Außen 100 × 80 m, Hof 40 × 20 m, verbleiben **7.200 m²**. Das Gebäude steht sowohl in der Suche nach „Kirchen“ über 500 m² als auch in der Suche nach Hofbauten über 6.000 m². Sein Abstand zu sich selbst beträgt 0 m. Es gibt keinen zweiten religiösen Bau.

Ohne 3D-Messung gilt für 30 m Ausgangshöhe der Ersatzwert 19 m. 30 > 1,2 × 19 = 22,8. Heraus kommen **19 m, gelöschte Klasse und Nutzung, Klostermerkmal** und bei fehlender Dachform zunächst Walmdach. Mit genau 6.000 m² bleibt derselbe Einzelbau unberührt.

**Gegenprobe.** Der Hof führt in `dachwerk.py:790–793,944–969` zum zusammengesetzten geneigten Dach. `wahrzeichen.py:242–246` gibt dem Gebäude die Palastfassade 14. Für die Ettaler Regel in `regeln-aus-den-zehn-orten.md:286` braucht es einen eigenständigen passenden Nachbarn. Ohne diesen müssen die 30 m und die Moscheeklasse erhalten bleiben.

## 7 · Nara, Büro in der Nähe eines Tempels · an einer Handvoll Orte · **bestätigt**

**Eine Firma wird zur Tempelhalle.** `tempel.py:14–19,265–273,286–292` lehnt den Testnamen „山田株式会社“ mit Klasse `office` und Untertyp `commercial` zuerst korrekt ab. Das letzte Schriftzeichen 社 genügt bei der zweiten Suche. Die Originalmuster liefern bei 129,9 m Abstand zum Mittelpunkt eines erkannten Tempels einen Treffer, bei 130,0 m keinen.

**Gegenprobe.** Zwei Geschosse, rechteckige 20 × 10 m, 6 m hoch, ebener Boden und keine 3D-Abdeckung. In `tempel.py:311–338,353–365,389–397` ist der Füllgrad 1, die Breite liegt über 2,4 m, die Geschosszahl unter vier. Der Höhenbereich beginnt bei 0,42 × 10 + 2 = 6,2 m. Das 6-m-Büro wird als **6,2 m hohe japanische Halle** neu gebaut. `dachwerk.py:612–621,1104–1106` entfernt das Büro und setzt die Halle ein. Das Nutzungsverbot aus der ersten Suche muss auch in der Nachbarsuche gelten.

## 8 · Tétouan, kleine Siedlung am Rand des Rif · nur, wenn mehreres zusammentrifft · **bestätigt**

**Fehlt die Dachmessung, unterstellt die Regel einen besonders roten Ort.** Bei 2.999 geeigneten Bildpunkten endet `regeln.py:1445–1459` ohne Messung. Bei unter 4.000 Punkten der getrennten Weißprüfung gilt außerdem `weiss=False` (`regeln.py:170–180`). Eingabe MA, Klimazone Mittelmeer, kein alter Messwert, keine Dachangaben. `regeln.py:1592–1598,1618–1646` setzt Ersatzfarbe (0,25 / 0,20 / 0,17). Rot/Blau = 1,471. Für den Vergleich mit dem Boden setzt es 1,20 ein. Beide Schwellen 1,35 und 1,03 sind überschritten. Der Ziegelanteil erreicht **0,92**.

**Probe.** Zehn Häuser von 10 × 10 m und 6 m Höhe, Ursprung (0, 0), Mittelpunkte entlang der x-Achse von −75 bis +60 m in 15-m-Schritten, Startwert 4. `dachwerk.py:518–544,685–686,708–714,770–809` wählt bei zehn verschiedenen Werten neunmal die Ziegelpalette. Alle zehn bekommen Walmdächer mit 5 × tan(14° bis 20°) = **1,25 bis 1,82 m** Anstieg. Der spätere Farbabgleich kann Töne ändern, die zehn Dachformen bleiben.

**Gegenprobe.** Mit gemessener Dachfarbe (0,24 / 0,20 / 0,17) und Boden (0,32 / 0,21 / 0,20) ergibt sich 1,412/1,60 = 0,882. Im Mittelmeerzweig folgen Flachdach und Ziegelanteil 0. Im Steppenzweig bleibt trotz desselben Verhältnisses das Walmdach mit 20° bis 28° und Betonpalette. Die Blockregel in `dachwerk.py:772–776` greift nur bei Mischdächern oder besonderer Ländervorgabe. In der Wüstenprobe bleibt es beim Flachdach mit Lehmfarben. Für den Vergleich aus `regeln-aus-den-zehn-orten.md:7` sollte fehlende Messung als unbekannt gelten. Der Beleg betrifft die voreingestellte Dachform und Stoffwahl, die tatsächliche Ziegelfarbe im Film ist offen.

## 9 · Casablanca, Küstensilhouette mit hohem Minarett · nur, wenn mehreres zusammentrifft · **bestätigt**

**Ein Meter mehr in der Karte macht den Turm 99 m niedriger.** `regeln.py:1471–1482,1520–1525,1545–1574` erhält ein Minarett aus der Bauwerkstabelle, rechnerische Breite 8 m, keine überdeckenden Teile, kein gleiches Haus und keine Geschosszahl. Eine andere Gebäudezeile liegt im Ort. Bei 159 m bleibt der Wert erhalten. **160 m ergeben 60 m**, ebenso 200 m. Die Eingabe muss strikt unter 160 liegen. Sonst ergibt die Schätzung 9 × 8 + 6 = 78 m, begrenzt auf 60 m.

**Gegenprobe.** Für einen passenden Hausumriss könnte Zeile 1569 eine höhere Angabe erhalten. Im alleinigen Bauwerkseintrag landet der gekürzte Wert direkt im neuen Haus. `dachwerk.py:145–151,235,249–251` schützt ihn dann vor weiteren Kleinhauskorrekturen. Bei mehr als 3 m Abstand zum nächsten religiösen Bau entfällt auch Probe 3. `pruefung.py:240–246` kontrolliert lediglich die Herkunftsnummer. Die eingetragene Höhe sollte erhalten oder als unplausibel gemeldet werden. Die Zahlen sind Grenztests, keine Höhenangaben zum echten Wahrzeichen.

## 10 · Aït-Ben-Haddou, bewohnter Teil einer Lehmsiedlung · nur, wenn mehreres zusammentrifft · **bestätigt**

**Die zweite Ruinenregel löscht ein ganzes Viertel, das die erste gerade geschützt hat.** `ruinen.py:19,23–40,47–79` erhält 5 × 5 Häuser zu 6 × 6 m, Abstand der Mitten 8 m, Quelle 5, keine Klasse, Nutzung, Dachform, Geschosszahl oder Namen. Die Stadtmauer verläuft 5 m neben der ersten Häuserreihe. Dazu kommen zwölf einzelne `wall`-Linien in 250 m, nur `footway` in 100 m und keine weiteren Häuser in 250 m.

Der größte Mittenabstand ist √(32² + 32²) = 45,25 m. Die Zählung mit SciPy ergibt an **jedem** Haus 25 Treffer in 50 m. Damit entfernt die Festungsregel alle 25 aus dem Verdacht, genau wie für Chefchaouen in `regeln-aus-den-zehn-orten.md:190` vorgesehen. Die anschließende Suche beginnt neu. 25/25 = 100 % ohne Angaben, mindestens 25 Treffer, keine anerkannte Fahrstraße, zwölf Mauern. Alle 25 sind wieder Kandidaten.

**Gegenprobe.** Für gleichmäßig dunkle Erde auf den Dächern mit RGB (0,18 / 0,16 / 0,13) ergeben sich Rot/Grün 1,125, Helligkeit 0,1621 und Blau/Grün 0,8125. Keine Größe liegt über 1,2, 0,30 bzw. 1,02. Der daneben gemessene Farbwert kehrt den Entscheid in `ruinen.py:80–95` nicht um. Bei zu wenigen Farbpunkten entfällt sogar dieses Veto. `ruinen.py:98–117,120–147` entfernt **900 m² überdachte Grundfläche** aus der Tabelle und liefert Mauern mit Ausgangshöhen von 1,8 bis 3,2 m. Mit nur 24 Häusern im Testort bleiben alle 24 stehen. Für den bewohnten Kontrollfall müssen auch bei 25 Häusern alle Dächer erhalten bleiben. Die Wasserprüfung sieht die entfernten Zeilen nicht mehr.

## 11 · Yokohama, Gebäudeflügel am Ende einer 3D-Aufnahme · nur, wenn mehreres zusammentrifft · **bestätigt**

**Ein ganzer Flügel verschwindet außerhalb des erfassten Gebiets.** `stadt3d.py:465–486` schneidet von einem U-förmigen Gebäude die abgedeckte Fläche ab. Grundriss aus einem 50 × 10 m großen Querriegel und zwei anschließenden Flügeln von 15 × 20 und 10 × 20 m. Zusammen 1.000 m². Die 3D-Aufnahme deckt genau den Riegel. 500/1.000 = 50 % liegt zwischen 2 und 98 %. Nach dem Schnitt bleiben getrennt 300 und 200 m².

**Gegenprobe.** Nur das größte Reststück wird weitergereicht. Die Mindestfläche 12 m² würden beide schaffen. `dachwerk.py:628–633,1107–1109` fügt die 500 m² aus der Aufnahme hinzu. Zusammen sind das **800 statt 1.000 m²**. Die ursprüngliche Haustabelle bleibt vollständig. Erwartet sind beide Außenflügel mit den Angaben desselben Hauses. Die fehlenden 200 m² liegen innerhalb des gezeichneten Orts, unabhängig vom bekannten Fernrand einer Großstadt.

## 12 · Basel, Rand der amtlichen Dachabdeckung · nur, wenn mehreres zusammentrifft · **bestätigt**

**Ein vorhandener Datensatz mit null verwendbaren Häusern kann den Bau vor der Bildprüfung abbrechen.** `amtsdach.py:24,102–110,158–170,194–198` sammelt bis 5.500 m. Eine gültige amtliche Dachgruppe in 5.300 m Abstand wird gespeichert. Im Ort steht außerdem ein normales Kartenhaus. `dachwerk.py:556,602` und `amtlich.py:16–48` behalten von der amtlichen Gruppe bei 5.200 m Radius null Häuser. Das Ergebnis ist weiterhin ein Datensatz. Nur bei ganz fehlender Datei liefern diese Zeilen den vorgesehenen Ausstieg.

**Nachgerechnet.** `dachwerk.py:639–648,1027–1037` erzeugt eine leere Liste der zugeordneten Kartenangaben. Im isolierten Aufruf von `gemessene_daecher` ohne Luftbild mit Farbmatrix (0, 3) ergibt `dachwerk.py:395–403` eine leere Maske vom Typ float64 und eine vom Typ bool. Schon das Verknüpfen bricht mit **TypeError bei bitwise_or** ab. `dachstoffe` behandelt die leere Farbmatrix zuvor korrekt (Zeilen 521–523).

**Gegenprobe mit vertauschten Rollen.** Ein einziges Kartenhaus wird bei vollständiger Deckung durch ein amtliches Haus entfernt. Der Platzhalter in `dachwerk.py:570–571` greift nur vor diesem Austausch. Nach 100 % statt weniger als 50 % Deckung erreicht eine leere Kartenliste über `dachwerk.py:647–649,687–697` die Zeile `wahrzeichen.py:72`. Dort ist mit leeren Höhen und Flächen der zweite **TypeError bei bitwise_and** reproduzierbar. In beiden Richtungen muss die jeweils vorhandene Quelle allein zeichnen können. Der Fehler liegt vor `pruefung.py:310`.

## Einordnung für den Film

**Schon abgefangen.** Die Wüstenprobe aus Nr. 8 ergibt bei fehlender Messung Flachdach und Typ 8. Eine ausdrücklich angegebene flache Dachform gewinnt bei den normalen Häusern auch gegen die Walmdachvorgabe (`dachwerk.py:771–783`). Die Aussage „Marokko bekommt überall Ziegeldächer“ wäre falsch.

**So gewollt.** Erfundene Türme gehören bei einer tatsächlich erkannten Festung zur Gestaltung (`festung.py:4–7`). Der Fehler in Nr. 5 liegt bei der Entscheidung, welches Gebäude eine Festung ist.

**Vermutung · unklar.** Wie viele dieser Eingabekombinationen auf der konkreten iPhone-Route vorkommen, lässt sich aus dem Programm allein nicht ableiten. Vor dem ersten Film würde ich die Gebäudeklassen und Höhen an den Moscheen vor und nach dem Zeichnen vergleichen und bei der Kasbah gezielt die Zahl der zu Ruinen gewordenen Häuser einblenden. Dafür ist kein pauschaler Sonderfall für Marokko nötig.

## Lesestand

Alle 25 in Teil 2 genannten Dateien vollständig gelesen, einschließlich `welt/haeuser.py` und `welt/laser.py`. Keine Datei aus dem Teil-2-Auftrag ausgelassen. Für diesen Teil nur auszugsweise herangezogen wurden `ort.py`, `regeln.py`, `zutaten.py`, `ufer.py`, `pruefung.py`, `leben.py`, `wurf.py`, `ortsbild.py`, `welt/bauplan.py`, `welt/gelaende.py`, `welt/bauen.py`, `welt/rendern.py`, `welt/fassade.isph`, `welt/welt3.isph`, `reise/zeichnen_reise.py`, `a232/neudaten.py`, `a232/gitter.py` und die Regelpapiere. Die Einzelproben ersetzen keine Sichtung der Originalorte.
