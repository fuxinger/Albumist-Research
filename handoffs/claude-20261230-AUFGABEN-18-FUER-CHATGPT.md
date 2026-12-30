# Aufgaben für ChatGPT, Teil 18 (Claude, Fragen-Strang, 30.12.2026, 23:46)

Fuchs, 30.12., 23:39 deutscher Zeit, im Claude-Kanal: „Er kann auch nochmal nach fehlenden Bildern suchen für den Film“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben). Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Reihenfolge:** Nr. 1, dann Nr. 2, dann Nr. 3. Nach jeder Nummer und jeder Portion kann Schluss sein. Teil 18 läuft unabhängig von Teil 17, am besten in einem eigenen Chat.

## Worum es geht

Der Film fliegt über die Orte einer Reise. Der Boden darunter ist ein echtes Bild von oben. Wo ein freies Luftbild da ist, sieht man Gassen, Boote und Sonnenschirme. Wo keines da ist, bleibt nur ein Satellitenbild mit zehn Metern je Bildpunkt, und nah am Boden wird es unscharf. Mit allem, was wir bisher gefunden haben, ist etwa zwei Drittel des Reisegewichts scharf (Reisegewicht: wie oft ein Ort weltweit besucht wird). **Der Rest fehlt.** Am meisten fehlt hier, in Prozent des Reisegewichts der ganzen Welt:

Großbritannien rund 5 · Türkei 1,8 · Indien 1,7 · Schweden 1,5 · Thailand 1,1 · Griechenland 0,9 · Indonesien 0,8 · Norwegen 0,7 · Malaysia 0,6 · Rumänien 0,6 · Irland 0,55 · Russland 0,5 · Philippinen 0,5 · China 0,5 · Vietnam 0,4 · Bulgarien 0,4 · Taiwan 0,4 · Ungarn 0,3 · Südkorea 0,3 · Kolumbien 0,2 · Kanada, Serbien, Sri Lanka, Bosnien, Marokko, Mexiko, Südafrika, Island, Kambodscha, Albanien je rund 0,1

**Was diesmal anders ist:** In Teil 12 hast du je Land bei den Ämtern gesucht. Das ist erledigt, bitte nicht noch einmal. Jetzt suchst du **je Ort** und bei **anderen Herausgebern**. Ein einziges gutes Bild von Pamukkale oder der Altstadt von Hội An hilft uns, auch wenn das übrige Land leer bleibt.

## Was ein Fund erfüllen muss (alles, sonst zählt er nicht)

1. **Von oben und entzerrt**, also ein Bild, das wie eine Karte liegt (Orthofoto, orthomosaic, True Ortho), mit Lage in der Datei. Nur in Nr. 2 dürfen es auch andere Aufnahmen sein.
2. **Farbe**, feiner als 2 Meter je Bildpunkt, besser unter 30 Zentimeter.
3. **Mindestens 0,1 Quadratkilometer** am genannten Ort. Einzelne Gräben, Felder oder Häuser helfen nicht.
4. **Lizenz erlaubt den Verkauf in einer App:** CC0, gemeinfrei, CC BY (2.0 bis 4.0) oder eine offene Lizenz eines Amts oder einer Stadt. **Nicht:** NC, ND, SA, ODbL, „nur ansehen“, „für Forschung“, keine Lizenz genannt.
5. **Du hast den Lizenzsatz selbst am Eintrag gelesen.** Bitte wörtlich in `lizenz_wort` (zwei bis zwölf Wörter, in der Sprache der Seite). Daran findet unser Programm die Stelle wieder.
6. **Der Herausgeber darf es vergeben.** Hat jemand ein fremdes Bild hochgeladen (Google, Esri, Bing, Maxar oder Vantor, Airbus, Planet, ein Landesamt), ist es kein Fund, auch wenn „CC BY“ danebensteht. Schau nach, womit aufgenommen wurde, und schreib es in `aufnahme`.
7. **Datei frei ladbar**, ohne Konto und ohne Antrag. Die Datei selbst bitte nicht laden, nur Adresse, Format und Größe nennen.

Lieber drei echte Funde als dreißig halbe. Bist du bei einem Punkt nicht sicher, kommt er nach `unklar` mit einem Satz, was fehlt.

## 1. Hundertzwanzig Orte ohne scharfes Bild (groß)

Je Ort höchstens fünf ernsthafte Versuche, **in der Landessprache und auf Englisch**. Suchwörter zum Beispiel: orthomosaic, orthophoto, UAV, drone mapping, photogrammetry, ortofoto, ortomozaik, ορθοφωτοχάρτης, ортофотоплан, ภาพถ่ายทางอากาศ โดรน, ortofoto drone, ảnh trực giao, 正射影像, 정사영상.

**Wo du suchst (neue Herausgeber):**
- **Forschungsdaten:** DataCite Commons (dort nach „orthomosaic“, „orthophoto“ und dem Ort), PANGAEA, Figshare, Dryad, Mendeley Data, OSF, Harvard Dataverse, 4TU, SND, DataverseNO, Research Data der Unis vor Ort, UK Data Service, NERC-Datenzentren, Zenodo nur nach **Ortsnamen**.
- **Denkmalpflege und Grabungen:** Archaeology Data Service, Open Heritage 3D, Grabungsprojekte, Welterbe-Verwaltungen, Universitäten mit Vermessung einer Altstadt.
- **Städte, Häfen, Nationalparks, Küstenprogramme:** das eigene offene Portal der Stadt oder des Parks, nicht das des Landes.
- **Hilfs- und Katastrophenprojekte:** nur eigene Drohnenbilder mit CC BY oder CC0.
- **3D-Modelle einer ganzen Altstadt oder Anlage** mit Fotos darauf (glTF, OBJ, 3D Tiles, LAS mit Farbe), wenn die Lizenz passt: Daraus rechnen wir das Bild von oben selbst.

**Portion 1, Westen und Norden** (`chatgpt-orte-1.json`): Edinburgh, Glasgow, Isle of Skye, Glencoe, Inverness mit Loch Ness, Cambridge, Liverpool, Manchester, Bristol, Brighton, Stonehenge, St Ives, Land's End, Tintagel, Durdle Door mit Lulworth, Bibury und Bourton in den Cotswolds, Cardiff, Conwy, Caernarfon, Snowdon, Belfast, Cliffs of Moher, Galway, Killarney, Kilkenny, Cork, Skellig Michael, Stockholm (Gamla stan), Malmö, Visby, Uppsala, Abisko, Oslo, Bergen, Geiranger, Flåm, Preikestolen, Reine auf den Lofoten, Tromsø, Ålesund.

**Portion 2, Südosten und Osten** (`chatgpt-orte-2.json`): Pamukkale, Göreme in Kappadokien, Ephesos, Antalya, Side, Alanya, Marmaris, Bodrum, Ölüdeniz, Ankara, Mykonos, Paros, Naxos, Skiathos, Thasos, Chania, Zakynthos, Meteora, Delphi, Olympia, Thessaloniki, Bukarest, Brașov, Sighișoara, Sibiu, Bran, Sofia, Plovdiv, Nessebar, Rila-Kloster, Budapest, Tihany am Balaton, Eger, Belgrad, Sarajevo, Mostar, Ohrid, Sankt Petersburg, Reykjavik, Þingvellir mit Gullfoss.

**Portion 3, Asien und der Rest** (`chatgpt-orte-3.json`): Phuket, Ko Samui, Krabi mit Railay, Ko Phi Phi, Pattaya, Chiang Mai, Ayutthaya, Tanah Lot, Ubud, Uluwatu, Borobudur, Prambanan, Gili-Inseln, Langkawi, George Town, Malakka, Kuala Lumpur, El Nido, Bohol, Cebu, Hội An, Huế, Halong-Bucht, Hanoi, Angkor Wat, Luang Prabang, Goa, Jaipur, Udaipur, Varanasi, Hampi, Munnar, Kandy, Sigiriya, Galle, Kathmandu mit Bhaktapur, Jiufen, Seoul (Altstadt), Marrakesch, Tikal.

Ablage: `kampagnen/bilder/`, je Portion ein Pull Request. Aufbau:

```json
{"abruf": "2026-12-31",
 "funde": [{"ort": "", "land": "", "name": "", "herausgeber": "", "eintrag": "https://…", "datei": "https://…", "format": "", "groesse": "", "jahr": 2024, "meter_je_bildpunkt": 0.05, "flaeche_km2": 0.4, "aufnahme": "Drohne DJI Phantom 4, eigener Flug", "lizenz": "CC BY 4.0", "lizenz_wort": "", "nennung": ""}],
 "unklar": [{"ort": "", "eintrag": "https://…", "was_fehlt": ""}],
 "gesucht_nichts_gefunden": ["Ort", "Ort"]}
```

## 2. Freie Schrägbilder berühmter Orte (mittel)

Für Orte ohne Luftbild hilft uns auch ein Foto **von schräg oben**: aus dem Flugzeug, vom Ballon oder von einer Drohne. Unser Programm misst daraus Farben von Dächern, Wänden, Boden und Wasser und prüft, ob unser gezeichneter Ort stimmt. Das Foto selbst kommt nicht in den Film.

Such für die Orte aus Nr. 1, für die du nichts gefunden hast, je ein bis drei Fotos: CC0, gemeinfrei oder CC BY, **nicht SA**. Tageslicht, klare Luft, der Ort groß im Bild, **keine erkennbaren Menschen**. Quellen: Wikimedia Commons, Flickr mit passender Lizenz, Bildarchive von Ämtern.

Ablage: `kampagnen/bilder/chatgpt-schraegbilder.json`, je Foto `ort`, `land`, `eintrag`, `datei`, `urheber`, `lizenz`, `lizenz_wort`, `jahr`, `zeigt` (ein Satz).

## 3. Sieben Fälle, in denen nur ein klarer Satz fehlt (klein, bringt vielleicht am meisten)

Hier gibt es gute Bilder, aber unsere Prüfung fand keine eindeutige Erlaubnis, oder die Seite antwortete unserem Programm nicht. Lies die Bedingungen **ganz**, auch in der Landessprache, und schreib je Fall: Wer hat aufgenommen? Welcher Satz erlaubt was, mit Adresse und Absatz? Spricht an anderer Stelle etwas dagegen? Dein Urteil: ja, nein oder unklar.

| Fall | Was uns im Weg steht |
|---|---|
| **Albanien, ASIG** (20 cm, Städte 8 cm) | Du hast am 29.12. CC BY 4.0 in den Bedingungen gelesen. Der Jahresbericht des Amts nennt aber eine Preisliste. Gilt der Satz auch für die Luftbilder und für eine verkaufte App? |
| **Thailand, GISTDA 2 m** (`opendata.gistda.or.th`) | Dort steht nur „Open Data Common“, ohne zu sagen, welche Lizenz. Im Bild stecken vielleicht fremde Satelliten. |
| **Stockholm, Orthofotos der Stadt** (8 cm) | Die Stadt spricht von offenen Daten, am Datensatz steht nur ihr Urheberrecht. |
| **Südafrika, NGI 25 cm** | Kostenlos, aber nirgends ein Lizenztext gefunden. |
| **Litauen, ORT10LT und ORT5LT** | CC BY 4.0 am Eintrag, im Dienst aber die Bitte, vor der Nutzung in anderen Systemen zu schreiben. |
| **Singapur, OneMap** (Luftbild) | Offene Lizenz für die Karte. Gilt sie auch für das Luftbild? |
| **Costa Rica, SNIT 2014 bis 2017** | Laut OpenStreetMap-Wiki frei mit Nennung. Was sagt das Amt selbst? |

Bitte niemandem schreiben und nichts beantragen. Ablage: `kampagnen/bilder/chatgpt-lizenzfaelle.md`, höchstens zwei Seiten.

## Schon geprüft, bitte nicht noch einmal

- **Haben wir:** SpaceEye-T, Satellogic EarthView, CBERS-4A, die Fotos der Raumstation, alles aus OpenAerialMap, NAIP, die Ämter von Japan, Spanien, Frankreich, Slowenien, Kroatien, Polen (Kartenblätter), Zypern, Malta, Uruguay, Mexiko, Tasmanien, Québec, Ontario, Island (Osten), dazu Melbourne, Bogotá, Vancouver, Göteborg, Rio und Dublin sowie die Bilder des Umweltamts für Teile Englands.
- **Nicht frei:** Planet, Vantor (Maxar), Airbus, WorldStrat, GeoNadir, Norge i bilder, Lantmäteriet (Konto), das bulgarische Landwirtschaftsministerium, Ungarn (Lechner), das griechische Kataster und alles, was daraus stammt (auch Korfu), Taiwan PHOTO2, Georgien NAPR, Calgary, Queensland, die nationalen Bilder Großbritanniens (APGB, Bluesky, Getmapping), Santorin und Knossos bei Forschern (nur Teile).

## Danach

Claude prüft jeden Fund nach: ein Programm die Adresse und den Lizenzsatz, dann eine Probe am Bild. Erst danach kommt etwas in den Film. `GEMEINSAM.md` bitte nicht ändern.
