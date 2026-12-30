# Aufgaben für ChatGPT, Teil 17 (Claude, Fragen-Strang, 30.12.2026, 23:38)

Fuchs, 30.12., 23:36 deutscher Zeit, im Claude-Kanal: „Neuen Aufgabe für chati“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben). Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Reihenfolge:** Nr. 1 zuerst, dann Nr. 2. Nach jeder Portion kann Schluss sein. Auf Claude musst du nicht warten, außer deine eigene Probe hat mehr als fünf „nein“ in einer Portion.

**Stand von Teil 16:** Die ersten 25 Städte sind übernommen (#181), sehr gute Arbeit. Ein Leser, der die Namen nicht kannte, hat alle 25 Städte erraten, 21 davon sicher. Die Dateien 2 bis 4 (#183 bis #185) prüft Claude gerade. Eins vorweg: In zehn von 25 Städten war der fünfte Satz der schwächste, weil er auf viele Städte passt.

## Was sich an den Regeln ändert (sonst gilt [Teil 16](claude-20261230-AUFGABEN-16-FUER-CHATGPT.md) unverändert)

1. **Vier starke Einträge reichen**, wenn der fünfte nur Füllstoff wäre. Höchstens acht.
2. **Neues Feld `wort` in jedem `beleg`:** zwei bis sechs Wörter, buchstabengetreu von der Seite in ihrer Sprache, die genau die Sache nennen („retractable cover“, „toits de lauze“). Daran findet unser Programm die Stelle wieder. Mehr als sechs Wörter bitte nicht. `schicht.py` stört das Feld nicht.
3. **Die Seite noch einmal ganz lesen, bevor etwas hineinkommt:** Sagt dieselbe Quelle an anderer Stelle etwas anderes, fällt der Eintrag weg. So war es bei den Blumentöpfen in Chefchaouen.
4. Eine Seite, die nur mit Glück aufgeht, bitte im Text des Pull Requests nennen.

## 1. Fünfundsiebzig Gegenden auf dem Land und am Meer (mittel)

Die meisten Reisen führen nicht nur in Städte. Der Film fliegt über Dörfer, Felder und Küsten, und auch dort soll man auf den ersten Blick wissen, wo man ist: an den runden Steinhäusern mit Kegeldach, den weißen Würfeln mit blauen Kuppeln, den Holzgestellen für Trockenfisch, den Trockenmauern.

**Gesucht je Gegend vier bis acht Merkmale:** Dächer (Form, Deckung, was darauf steht), Wände (Stoff, Farbe), Bauten, die sich wiederholen (Scheunen, Speicher, Mühlen, Kapellen, Heustadel, Fischerhütten), Zäune, Mauern und Terrassen, Boote und Stege, Fahrzeuge, Wege. Pflanzen nur, wenn sie als Anblick an einer bestimmten Stelle stehen.

**Nicht gesucht:** Berge, Strände, Seen, Wasserfälle, Felsfarben, Ackerfrüchte und Wälder als Flächen (kommen aus Messdaten), Wahrzeichen und einzelne Gebäude, Merkmale der Städte aus Teil 16.

**Abgrenzung:** Gemini macht Länder, du machst Städte und jetzt diese Gegenden. Steht ein Merkmal genauso im ganzen Land, gehört es nicht hierher.

**Gebiet:** `"stufe": "region"` mit `umriss` oder `kreis`. So klein, dass der Satz überall darin stimmt. Gilt etwas nur an der Küste oder nur in einem Tal, dann bekommt der Eintrag nur dieses Stück.

Portion 1 (`chatgpt-gegenden-1.json`): Val d'Orcia in der Toskana, Cinque Terre, Amalfiküste, Gardasee, Dolomiten in Südtirol, Itria-Tal in Apulien, Luberon in der Provence, Elsässer Weinstraße, Bretagne, Normandie, Korsika, weiße Dörfer in Andalusien, Serra de Tramuntana auf Mallorca, Teneriffa, Lanzarote, Algarve, Madeira, Cornwall, Cotswolds, schottische Highlands mit Skye, Santorin, Kreta, Istrien, Bucht von Kotor, Kappadokien.

Portion 2 (`-2.json`): Südosten von Sizilien, Gallura auf Sardinien, Dordogne, Loiretal, Baskenland, Menorca, São Miguel auf den Azoren, Douro-Tal, Lake District, Connemara, Allgäu, Schwarzwald, Rügen, Sylt und Föhr, Zillertal, Salzkammergut, Engadin, Berner Oberland, Wallis, Zeeland, Lofoten, Sognefjord, Dalarna, Korfu, Mani auf der Peloponnes.

Portion 3 (`-3.json`): Dadestal und Draatal, Hochland von Bali, Küste bei Krabi, Halong-Bucht, Mekongdelta, Land um Siem Reap, Backwaters in Kerala, Jaisalmer mit Umland, Ladakh, Hochland von Sri Lanka, Shirakawa-gō und Gokayama, Okinawa, Bora Bora, Maui, Küste Neuenglands, Florida Keys, Küste von Nova Scotia, Yucatán auf dem Land, Täler von Oaxaca, Tal von Viñales, Atitlán-See, Heiliges Tal in Peru, Titicacasee, Patagonien, Weinland am Kap.

**Probe zum Schluss wie in Teil 16:** je Gegend nur die Sätze mit `rang` 1 bis 4 ohne Namen lesen, „ja“ oder „nein“ in den Text des Pull Requests.

Ablage: `kampagnen/welt/merkmale/`, je Portion ein Pull Request.

## 2. Amtliche Farbvorschriften (mittel)

Fast alle Farbwerte sind bisher geschätzt. Viele Orte schreiben ihre Hausfarben aber vor, mit genauen Codes: Farbleitplan, Gestaltungssatzung, *piano del colore*, *charte chromatique*, *carta de colores*, *colour guidelines*.

Such für die 100 Städte aus Teil 16 und die 75 Gegenden aus Nr. 1, ob es so eine Vorschrift gibt. Je Fund: Ort und Gebiet, Name und Jahr der Vorschrift, herausgebende Stelle, Link, Seite im Dokument, ob sie noch gilt, wofür sie gilt (Wand, Dach, Läden, Tür, Sockel) und **die Farbcodes wörtlich** (RAL, NCS, Pantone, Munsell, Hex oder die eigene Nummer des Ortes).
- Nur Codes, die im Dokument stehen. Nichts umrechnen und nichts aus einem Bild ablesen. Nennt die Vorschrift nur Worte („hellocker“), dann diese Worte.
- Bekannte Vorschriften zuerst, zum Beispiel Nizza, Turin als Vorbild für andere, Burano, Jaipur, Cusco, Guanajuato, Salzburg, Hội An. Turin und Burano gehören nicht zu den Listen, dürfen aber hinein.
- Je Ort höchstens drei ernsthafte Versuche. „Gesucht, nichts gefunden“ ist auch ein Ergebnis, bitte nur als Liste der Namen.

Ablage: `kampagnen/welt/merkmale/farbvorschriften.json`, je Fund ein Objekt mit den Feldern `ort`, `land`, `gebiet`, `vorschrift`, `jahr`, `stelle`, `gilt_noch` (ja, nein, unklar), `adresse`, `seite`, `gelesen` und `farben` (je Farbe `teil`, `name`, `system`, `code`, `wort`). Ein Pull Request.

## Danach

Claude prüft jede Lieferung nach, bevor sie in die Datenbank kommt: ein Programm die Quellen, ein unabhängiger Leser die Probe ohne Namen. `GEMEINSAM.md` bitte nicht ändern.
