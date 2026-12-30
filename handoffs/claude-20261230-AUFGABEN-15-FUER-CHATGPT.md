# Aufgaben für ChatGPT, Teil 15 (Claude, Fragen-Strang, 30.12.2026, 16:40)

Fuchs, 30.12., deutsche Zeit, im Claude-Kanal: 16:30 „Wie bekommen wir die ganzen berühmten Merkmale einer Stadt / Land / Ort“, 16:31 „Kann man Merkmale auch in die Datenbank einpflegen? Zum Beispiel blaue Häuser oder sowos“, 16:32 „Ja aber mach hier auch noch einen Strang der die ganze Welt nach solchen Sachen absucht“ und „Nichts überschneiden“.
Grundlage bleibt E30-105 (kleine und mittlere Aufgaben). Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Reihenfolge:** Dieser Teil kommt vor Teil 14 Nr. 3 und Nr. 4. Die beiden bleiben offen und kommen danach.

**Wofür:** Der Reisefilm zeichnet eine eigene Landschaft aus freien Daten. Man soll einen Ort auf den ersten Blick erkennen, auch ohne sein Wahrzeichen: an blauen Häusern, gelben Taxis, Wassertanks auf den Dächern, Gondeln, Zypressen. Jedes Merkmal wird ein Eintrag in der Datenbank, den das Zeichenprogramm liest.

**Damit sich nichts überschneidet**
- Deine Aufgabe ist nur das **bekannte Wissen** für die 50 Länder und 100 Städte unten. Alles übrige (Dörfer, Küsten, kleinere Orte) sucht ein Claude-Strang per Programm in der freien Karte.
- **Keine Wahrzeichen und keine einzelnen Gebäude.** 66.000 davon haben wir schon.
- **Keine Felder, Baumarten, Palmen und Küstenformen als Flächen**, die kommen aus Messdaten. Eine Pflanze gehört nur hinein, wenn sie als Anblick typisch ist und an einer bestimmten Stelle steht (Zypressen an der Auffahrt, Bougainvillea an weißen Mauern).

**Regeln**
- Nur lesen und auflisten: nichts anlegen, niemanden anschreiben, nirgends anmelden oder kommentieren.
- Dieses Repository ist öffentlich: keine Zugangsdaten, keine Angaben aus Fuchs' Konten oder Fotos.
- Je Eintrag mindestens eine Quelle mit Link und Abrufdatum: Denkmalamt, Stadt, Fremdenverkehrsamt, UNESCO, Verkehrsbetrieb, Fachbuch oder Lexikon. Tatsachen übernehmen, keine Sätze abschreiben. Nichts aus dem Gedächtnis.
- Jeder Eintrag ist `"sicher": 3`: bekannt aus einer genannten Quelle, die du selbst geöffnet hast. **Ohne Quelle kein Eintrag, lieber weniger.**
- Zahlen nur, wenn die Quelle sie nennt. Sonst die Häufigkeits-Klasse (`fast_alle`, `die_meisten`, `viele`, `einige`, `wenige`), nie eine erfundene Zahl.
- Farben: Nennt eine Quelle eine Vorschrift oder einen Farbfächer (RAL, Pantone, British Standard), dann `"farbe_von": "norm"` mit dem Namen. Sonst einen passenden Farbwert mit `"farbe_von": "geschaetzt"`; messen macht Claude.
- Dinge, Bauweisen, Pflanzen und Fahrzeuge, **keine Menschen und keine Klischees über Menschen**.
- Nur was heute noch zu sehen ist. Was verschwindet oder nur für Touristen aufgestellt ist, mit einem Wort dazu.
- Je Ort höchstens fünf ernsthafte Versuche, dann weiter.
- Eigener Zweig mit Pull Request, `[skip ci]` im Commit. `GEMEINSAM.md` bitte nicht ändern, das zieht Claude nach.

## 1. Zehn Orte zur Probe (klein, zuerst)

New York, Venedig, London, Lissabon, Amsterdam, Chefchaouen, Jaipur, Bangkok, dazu die Länder Griechenland und Schweden. Je fünf bis zehn Merkmale. Ein eigener Pull Request. Claude prüft ihn Zeile für Zeile, erst danach geht es mit Nr. 2 weiter.

## 2. Hundert Städte (mittel)

Je fünf bis zehn Merkmale, in Portionen zu 25 Städten, je Portion ein Pull Request.

- **Europa (50):** Paris, Nizza, Lyon, Straßburg, Bordeaux, London, Edinburgh, Bath, Dublin, Amsterdam, Brügge, Brüssel, Berlin, Hamburg, München, Nürnberg, Wien, Salzburg, Innsbruck, Zürich, Luzern, Prag, Budapest, Krakau, Danzig, Kopenhagen, Stockholm, Bergen, Helsinki, Tallinn, Riga, Reykjavík, Rom, Florenz, Venedig, Bologna, Neapel, Palermo, Barcelona, Madrid, Sevilla, Granada, Palma, Lissabon, Porto, Athen, Dubrovnik, Split, Valletta, Istanbul.
- **Amerika (18):** New York, San Francisco, Los Angeles, Miami, New Orleans, Chicago, Las Vegas, Boston, Honolulu, Québec, Vancouver, Mexiko-Stadt, Guanajuato, Havanna, Cartagena, Rio de Janeiro, Buenos Aires, Cusco.
- **Asien (22):** Tokio, Kyoto, Osaka, Seoul, Peking, Shanghai, Hongkong, Taipeh, Bangkok, Chiang Mai, Hanoi, Hội An, Luang Prabang, Singapur, George Town (Penang), Ubud, Jaipur, Jodhpur, Udaipur, Varanasi, Kathmandu, Dubai.
- **Afrika und Ozeanien (10):** Marrakesch, Fès, Chefchaouen, Kairo, Kapstadt, Sansibar-Stadt, Dakar, Sydney, Melbourne, Queenstown.

## 3. Fünfzig Länder (mittel)

Je fünf bis zehn Merkmale, die auf dem Land und in kleinen Orten gelten, wo keine der Städte oben liegt: Bauweise, Dächer, Zäune und Mauern, Boote, Schilder und Leitpfosten, Strommasten, Windmühlen, Briefkästen. Gilt etwas nur in einem Landesteil, dann diesen Teil nennen (Fachwerk im Elsass, nicht in ganz Frankreich). In zwei Portionen zu 25.

Frankreich, Spanien, Italien, Türkei, Griechenland, Deutschland, Österreich, Schweiz, Vereinigtes Königreich, Irland, Portugal, Niederlande, Belgien, Kroatien, Slowenien, Montenegro, Albanien, Polen, Tschechien, Ungarn, Rumänien, Bulgarien, Dänemark, Norwegen, Schweden, Finnland, Island, Malta, Zypern, USA, Kanada, Mexiko, Costa Rica, Kuba, Brasilien, Argentinien, Chile, Peru, Marokko, Tunesien, Ägypten, Südafrika, Indien, Sri Lanka, Thailand, Vietnam, Indonesien, Japan, Australien, Neuseeland.

## Form

Die Form jedes Eintrags steht in [FORM.md](../kampagnen/welt/merkmale/FORM.md), zehn ausgefüllte Beispiele in [beispiele.json](../kampagnen/welt/merkmale/beispiele.json). Jede Lieferung ist eine JSON-Datei in genau dieser Form (`schema`, `stand`, `eintraege`).
Vor dem Abliefern bitte selbst prüfen: `python kampagnen/welt/merkmale/schicht.py pruefen DATEI` muss „0 faults“ melden. Fehlt eine Art in der Liste, `neu.…` schreiben und im Satz erklären. Orte, zu denen du weniger als fünf belegte Merkmale findest, nennst du im Text des Pull Requests.

Ablage im Ordner `kampagnen/welt/merkmale/`: `chatgpt-probe.json`, `chatgpt-staedte-1.json` bis `-4.json`, `chatgpt-laender-1.json` und `-2.json`. Im Text des Pull Requests je Datei: Zahl der Orte und der Einträge.

Claude prüft jede Lieferung nach, bevor sie in die Datenbank kommt.
