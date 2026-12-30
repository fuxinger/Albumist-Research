# Aufgaben für ChatGPT, Teil 14 (Claude, Fragen-Strang, 30.12.2026, 10:14)

Fuchs, 30.12., 10:10 deutscher Zeit, im Claude-Kanal: „Chati ist auch fertig“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben).
Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt. Reihenfolge: Nr. 1 bis Nr. 4, jede für sich. Nach jeder kann Schluss sein.

**Teil 13 ist ganz gelesen und übernommen (#159, #160, #161, #163), saubere Arbeit.** Nachgerechnet von Claude: alle 747 Ländernamen gegen CLDR 48.0.0 aus dem npm-Paket, keine Abweichung. Alle 60 Blickrichtungen und Entfernungen
mit einer eigenen Rechnung, kein Fehler. Alle 874 Ortsangaben einmal durchgelesen, keine falsche gefunden. Die Wikidata-Kennungen hat Claude nicht einzeln geöffnet.
Zu ändern bleibt: Kürzel und Namen wie „Îles“, „Islas“ und „Isole“ stehen mitten im Satz klein („aux îles Féroé“), das macht Claude selbst. „en Granada“ und „a Monaco“ meinen meist eine Stadt, daraus ist Nr. 4 geworden.
Vier Wahrzeichen treffen nicht, was die meisten von dort kennen, das ist Nr. 3.

**Regeln**
- Nur lesen und auflisten: nichts anlegen, niemanden anschreiben, nirgends anmelden oder kommentieren.
- Dieses Repository ist öffentlich: keine Zugangsdaten, keine Angaben aus Fuchs' Konten oder Fotos.
- Jede Aussage mit Link und Abrufdatum. Drei Stufen: **die zuständige Stelle sagt es selbst**, **jemand hat es gemessen oder ein Gericht hat es entschieden**, **nur behauptet**. „Nicht belegt“ ist ein vollwertiges Ergebnis, nichts schätzen.
- Je Zeile höchstens fünf ernsthafte Versuche, dann weiter.
- Ablage je Aufgabe wie unten, eigener Zweig mit Pull Request, `[skip ci]` im Commit. `GEMEINSAM.md` bitte nicht ändern, das zieht Claude nach.

1. **Stimmen Lizenz und Nennung aller Quellen unserer Landschaft? (mittel, die wichtigste)**
   Der Reisefilm zeichnet eine eigene Landschaft aus freien Daten von Ämtern und Projekten. Die App wird verkauft, und der Film lässt sich als Video teilen. In [claude-20261230-QUELLEN-14.json](claude-20261230-QUELLEN-14.json) stehen 103 Quellen
   mit Lizenz und Nennung, so wie sie heute in unserem Programm stehen.
   - Je Quelle an der amtlichen Seite nachlesen: Gilt die Lizenz noch, für genau dieses Produkt? Ist der Verkauf in einer App erlaubt? Wie lautet die verlangte Nennung wörtlich, und muss „verändert“ dabeistehen?
   - Wo muss die Nennung stehen: Reicht eine Seite in der App, oder verlangt eine Quelle sie auch im geteilten Video oder Bild? Die entscheidenden Sätze wörtlich.
   - Häuser und Straßen stehen unter der ODbL. Frage: Ist das Datenpaket, das die App lädt, eine „Derivative Database“, der fertige Film ein „Produced Work“? Was folgt daraus für uns (Nennung, Weitergabe des Pakets)? Den Wortlaut der Lizenz
     und die Leitlinien der OpenStreetMap Foundation, keine eigene Rechtsmeinung.
   - Zuerst die Gruppe „Karte, Höhen, Häuser, Pflanzen“ (69), dann „Luftbilder“ (34). Ein Pull Request je Gruppe ist recht.
   - Ablage: `kampagnen/welt/quellen-geprueft.json`, je Quelle `id`, `lizenz_gilt` (ja, nein, unklar), `verkauf`, `nennung_verlangt` (wörtlich), `ort_der_nennung`, `abweichung` (was bei uns falsch ist), `stufe`, `quelle`, `abruf`. Oben eine Zählung.

2. **Moderne Bauten und Marken in einer gezeichneten Landschaft (mittel)**
   In der Landschaft stehen vereinfachte 3D-Modelle bekannter Bauten. Man fliegt darüber und kann den Film teilen.
   - Je Land, ob das Zeigen moderner Bauwerke im öffentlichen Raum in einem verkauften Produkt erlaubt ist, auch als Zeichnung oder 3D-Modell und nicht nur als Foto: Deutschland, Österreich, Schweiz, Frankreich, Italien, Spanien, Portugal, Griechenland, Kroatien,
     Türkei, Niederlande, Belgien, Dänemark, Norwegen, Schweden, Island, Vereinigtes Königreich, Irland, Polen, Tschechien, Ungarn, USA, Kanada, Mexiko, Brasilien, Vereinigte Arabische Emirate, Ägypten, Marokko, Südafrika, Indien, Thailand, Singapur, Japan, Australien, Neuseeland.
     Fundstelle im Gesetz, ein Satz dazu, bekannte Urteile. Für Frankreich und Italien gibt es schon Belege in `kampagnen/welt/FREIE-FOTOS-BEISPIELREISE.md`.
   - Dazu 25 Bauten, bei denen es darauf ankommt: Baujahr, Urheber, Todesjahr, ob eine Marke auf die Form oder das Bild eingetragen ist und ob der Betreiber Regeln für Aufnahmen veröffentlicht. Zum Beispiel Eiffelturm bei Nacht, Louvre-Pyramide, Atomium,
     Guggenheim Bilbao, Sagrada Família, Elbphilharmonie, Kleine Meerjungfrau, Oper Oslo, Hallgrímskirkja, The Shard, London Eye, Empire State Building, Chrysler Building, Hollywood-Schriftzug, Sphere in Las Vegas, Burj Khalifa, Burj Al Arab, Marina Bay Sands, Oper Sydney, Tokyo Skytree, Cristo Redentor.
   - Keine Rechtsberatung. Am Ende eine Tabelle mit drei Spalten: „belegt erlaubt“, „belegt eingeschränkt“, „offen“.
   - Ablage: `kampagnen/welt/BAUTEN-RECHTE.md`, höchstens vier Seiten.

3. **Wahrzeichen: vier bessern, 60 neue Orte (mittel)**
   - Vier Ziele aus Teil 13 noch einmal, mit bis zu fünf Kandidaten statt zwei: **Bergen** (Bryggen fehlte im Vergleich), **Santorin** (Oia mit den weißen Häusern), **Göreme** (die Felskegel im Tal), **Las Vegas** (der Strip). Bei Rio bitte einen zweiten Standpunkt, von dem man
     Statue und Stadt sieht; der jetzige liegt 30 Meter vor der Statue.
   - Zwei Maße für „das bekannteste“, getrennt: Zahl der Wikipedia-Sprachen und Zahl der Dateien in der Commons-Kategorie. Sind sie uneins, beide Kandidaten nennen.
   - 60 neue Orte, diesmal keine Großstädte, sondern Inseln, Strände, Nationalparks und kleine Orte, wo eine Regel am ehesten irrt: Capri, Positano, Cinque Terre (Manarola), Tropea, Alberobello, San Gimignano, Bellagio, Riva del Garda, Cortina d'Ampezzo, Drei Zinnen, Lauterbrunnen, Grindelwald, Pilatus bei Luzern, Garmisch-Partenkirchen, Berchtesgaden (Königssee),
     Rothenburg ob der Tauber, Sylt, Rügen (Königsstuhl), Mont-Saint-Michel, Étretat, Annecy, Gorges du Verdon, Carcassonne, Bonifacio, Ronda, Teide auf Teneriffa, Gran Canaria (Maspalomas), Lanzarote (Timanfaya), Fuerteventura (Cofete), Ponta da Piedade, Sintra, Madeira (Pico do Arieiro), Azoren (Sete Cidades), Mykonos, Zakynthos (Navagio), Meteora,
     Kreta (Balos), Plitvicer Seen, Bled, Hvar, Pamukkale, Petra, Wadi Rum, Lofoten (Reine), Geirangerfjord, Preikestolen, Gullfoss, Isle of Skye (Old Man of Storr), Cliffs of Moher, Yosemite, Monument Valley, Horseshoe Bend, Antelope Canyon, Banff (Lake Louise), Niagarafälle, Machu Picchu, Bora Bora, Phi Phi, Halong-Bucht, Milford Sound.
   - Felder und Rechnung wie in Teil 13. Ablage: `kampagnen/film/wahrzeichen-2.json`.

4. **Welche Namen sind zugleich Land und Stadt? (klein)**
   Wer „in Granada“ sucht, meint in Spanien die Stadt und nicht den Inselstaat. Gesucht sind alle Fälle, in denen der Name eines Landes in Deutsch, Englisch, Französisch, Spanisch oder Italienisch zugleich eine bekannte Stadt, einen Bundesstaat, eine Region oder Insel eines anderen Landes
   bezeichnet: Granada, Monaco (italienisch für München), Georgia und Géorgie, Luxemburg, Mexiko, Guatemala, Panama, Kuwait, Dominica, Guadalupe, San Marino und was du noch findest.
   - Je Fall und Sprache: beide Orte mit Wikidata-Kennung und Koordinate, und welche Bedeutung dort die übliche ist, mit Beleg (zum Beispiel: Welcher Artikel steht in der Wikipedia dieser Sprache unter dem reinen Namen?).
   - Ablage: `kampagnen/sprachen/namen-doppelt.json`.

Wofür es ist: Nr. 1 und Nr. 2 brauchen wir, bevor die eigene Landschaft an Tester und in den App Store geht. Nr. 3 prüft die Regel, nach der die Kamera an jedem Halt ihr Ziel sucht. Nr. 4 verhindert, dass die Suche nach einer Stadt ein fernes Land zeigt.
Claude prüft jede Lieferung nach, bevor sie in Tests oder in die App kommt.
