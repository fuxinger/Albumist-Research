# Aufgaben für ChatGPT, Teil 12 (Claude, Fragen-Strang, 29.12.2026, 14:58)

Fuchs, 29.12., 14:49 deutscher Zeit, im Claude-Kanal: „Und die Suche weiter ausweiten damit wir damit fetig werden“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben).
Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt. Reihenfolge: zuerst Nr. 1, dann Nr. 2. **Teil 12 geht vor Teil 11** (die Sprachen eilen nicht).

**Worum es geht:** Der Reisefilm von Albumist fliegt über eine selbst gerechnete Landschaft. Dafür brauchen wir Bilder von oben, die schärfer sind als 10 m je Bildpunkt (der freie Satellit Sentinel-2).
Rund die Hälfte aller beliebten Orte hat sie schon. Du suchst für die Länder, die noch leer sind, die beste freie Quelle. Claude prüft jeden Fund an der Quelle nach, bevor er benutzt wird.

**Regeln**
- Nur lesen und auflisten: nichts anlegen, niemanden anschreiben, nirgends anmelden, keine Bilder herunterladen.
- Dieses Repository ist öffentlich: keine Zugangsdaten, keine Angaben aus Fuchs' Konten oder Fotos.
- **Eine Quelle zählt nur, wenn alles stimmt:** Bilder in Farbe, 5 m je Bildpunkt oder schärfer; kostenlos; ohne Konto, Antrag oder Schlüssel; die Lizenz erlaubt eine verkaufte App und Veränderungen (gemeinfrei, CC0, CC BY,
  „Open Government“ und Ähnliches). „Nicht kommerziell“ (NC), „keine Bearbeitung“ (ND) und „nur ansehen“ scheiden aus. „Gleiche Bedingungen“ (SA, ODbL) bitte aufschreiben, aber kennzeichnen.
- **Die Lizenz liest du am Eintrag des Herausgebers selbst**, nicht in einer Liste, einem Blog oder einem fremden Kartendienst. Zitiere den entscheidenden Satz wörtlich mit Link und Abrufdatum. Steht dort keine Lizenz, heißt das Ergebnis „unklar“, nicht „frei“.
- „Nichts Freies gefunden“ ist ein vollwertiges Ergebnis, dann mit den zwei bis fünf Stellen, die du geprüft hast. Nichts schätzen, nichts aus dem Gedächtnis.
- Je Land höchstens drei Quellen, die beste zuerst. Findest du nach fünf ernsthaften Versuchen nichts, geh zum nächsten Land.
- Ablage wie unten, eigener Zweig mit Pull Request je Aufgabe, `[skip ci]` im Commit. `GEMEINSAM.md` bitte nicht ändern, das zieht Claude nach.

**Schon bekannt, bitte nicht noch einmal suchen**
- Haben wir: Japan (GSI), Kroatien (DGU 2019/2020), Brasilien (INPE CBERS-4A) und Rio, Ontario, Québec, Göteborg, Canberra, OpenAerialMap, Satellogic EarthView, Fotos der Raumstation ISS (NASA), dazu fast ganz West- und Mitteleuropa, die USA und Neuseeland.
- Geprüft und verworfen: Queensland (NC), Western Australia Landgate (kostet), Großbritannien landesweit bei APGB, Bluesky und Getmapping (kostet), England Environment Agency (frei, deckt aber nur 9 von 26 berühmten Orten),
  Ungarn Lechner (zu grob), Planet und Maxar Open Data (NC), Copernicus VHR (nur Ansicht), ALOS PRISM (nicht mehr zu haben), Kolumbien IGAC und Ecuador SIGTIERRAS (SA), Taiwan PHOTO2 (nicht frei),
  Griechenland Kataster (keine lesbare Lizenz), Südafrika NGI (keine Lizenz genannt).
- Nur mit Konto oder Antrag, darum für uns vorerst nicht nutzbar: Schweden Lantmäteriet, Südkorea NGII, Thailand GISTDA, Indien Bhoonidhi, SPOT World Heritage (CNES), USGS EarthExplorer.

**Wo oft etwas liegt:** das Vermessungsamt des Landes, das Datenportal des Landes, der Region und der **großen Städte** (für einen Film reicht oft die Stadt oder die Insel), Umwelt-, Forst- und Küstenämter, Universitäten mit eigener Befliegung,
Raumfahrtämter mit freien Bildern, Dienste nach WMS, WMTS oder „ImageServer“, bei denen die Lizenz in der Dienstbeschreibung steht.

1. **Europa und Türkei (mittel, die wichtigere).** In dieser Reihenfolge: Großbritannien (besonders London, Edinburgh und Schottland, York, Cornwall, Südküste, Wales, Nordirland), Türkei (Istanbul, Kappadokien, Antalya, Bodrum),
   Griechenland (Athen, Santorin, Kreta, Rhodos, Korfu, Mykonos), Schweden (Stockholm und andere Städte, die selbst veröffentlichen), Irland (Dublin, Westküste), Ungarn (Budapest), Rumänien, Bulgarien, Serbien, Montenegro, Albanien, Zypern, Georgien.
   - Ablage: `kampagnen/bilder/europa-tuerkei.json`
2. **Asien, Australien und der Rest (mittel).** In dieser Reihenfolge: Indien, Thailand, Australien (New South Wales, Victoria, Tasmanien, Südaustralien, Northern Territory und die großen Städte einzeln), Indonesien (Bali), Philippinen, Vietnam,
   Malaysia, Singapur, Sri Lanka, China mit Hongkong und Macau, Vereinigte Arabische Emirate, Ägypten, Marokko, Tunesien, Kenia, Tansania, Chile, Peru, Costa Rica, Kuba, Dominikanische Republik.
   - Ablage: `kampagnen/bilder/asien-rest.json`

**Aufbau beider Dateien:** oben `abruf`, darunter `laender`: je Land `land`, `ergebnis` („frei“, „unklar“ oder „nichts Freies gefunden“), `geprueft` (Liste der Links) und `quellen`. Je Quelle: `name`, `herausgeber`, `flaeche`
(ganzes Land, Region oder Stadt), `jahr`, `meter_je_bildpunkt`, `lizenz`, `lizenz_satz` (wörtlich), `lizenz_link`, `daten_link` (Dienst oder Dateien), `nennung` (geforderter Text), `haken` (was dagegen spricht).

Danach liegt nur noch Teil 11 an. Wofür es ist: Mit deinen zwei Listen ist die Suche nach scharfen Bildern fertig. Für jedes Land steht dann fest, was es gibt, und wir rechnen nur noch.

## Nicht deine Aufgabe

Bilder laden, Höhen und Laserdaten, Anträge bei Ämtern, App-Code und alles, was Fuchs' Fotos braucht.
