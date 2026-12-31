# Aufgaben für ChatGPT, Teil 32: Häuser und Boden aus der Nähe (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 08:51 deutscher Zeit, im Claude-Kanal: „Ich gebe weitere 2 Aufgaben an chati frei“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Gib unserem Zeichner belegte Maße, damit ein Haus in Lissabon, Marrakesch oder Kyoto schon an Fenstern, Geschossen und Erdgeschoss zu erkennen ist und trockener Boden nicht wie eine Almwiese aussieht.

Was bis **Samstagabend, 2. Januar**, da ist, kann noch in den Film. Lieber 20 sichere Bauweisen als 60 geratene.

## Wo wir stehen

- Der Film beginnt und endet nah am Boden, dort sieht man Wände aus 20 bis 300 Metern. Weiter weg zählt nur noch das Muster.
- `a231r/programm/welt/fassade.isph` (im Paket `zeichenprogramm.zip` aus Teil 27) malt heute: Fenster in Achsen, Läden nach Land, Fachwerk, Palast (Art 14), Stadtturm (Art 15), Turmgeschoss (Art 13), Kirche (Art 9 und 12). Alle Maße darin sind **ergänzt, also geschätzt**. Dein eigener Bildvergleich aus Teil 26 nennt das Ergebnis: „Fassaden wiederholen dasselbe Fensterraster“ (Rang 9), und „einzelne Aufbauten in der Dachlinie fehlen“ (Rang 3).
- **Farben, Baustoffe und Läden je Land haben wir** aus anderer Quelle. Hier geht es nur um **Maße und Anordnung**.
- Japanische, chinesische und thailändische Tempel, Moscheen und Klöster zeichnen eigene Programme. Nicht noch einmal.

## 1. Fenster und Geschosse je Bauweise (das Wichtigste)

Lies zuerst `fassade.isph` und schreib die heutigen Zahlen heraus (Geschosshöhe, Achsabstand, Fensterbreite und -höhe, Brüstung, Erdgeschoss), mit Zeile. Dann je Bauweise:

- Geschosshöhe im Erdgeschoss und darüber, Achsabstand, Fensterbreite und -höhe, Brüstungshöhe, Anteil der Fenster an der Wand;
- Erdgeschoss: Wohnung, Laden, Bogengang oder geschlossene Mauer, und wie breit die Öffnung ist;
- was davor hängt oder steht: Balkon (Tiefe, jede wievielte Achse), Erker, Gitter, Außentreppe;
- was auf dem Dach steht: Brüstung, Wassertank, Gaube, Schornstein, mit Größe und Häufigkeit;
- woran man die Bauweise in der freien Karte erkennt: Land oder Gegend, Zahl der Geschosse, Grundfläche, Baujahr, `building=*`. Ohne Erkennungsregel nützt uns die Zeile nichts.

Vorschlag für die ersten 20: Gründerzeit in Mitteleuropa, Haussmann-Haus in Paris, Londoner Reihenhaus, Amsterdamer Giebelhaus, italienischer Stadtpalast, einfaches italienisches Altstadthaus, Lissabon nach 1755, Barcelona Eixample, andalusisches Patiohaus, Medina in Marokko, Kykladenhaus, osmanisches Holzhaus, Altbau in Kairo oder Beirut, New Yorker Brownstone, amerikanisches Vorstadthaus, kubanische oder mexikanische Kolonialstadt, Ladenhaus in Südostasien, japanische Machiya, indisches Stadthaus, Plattenbau.

**Große Bauten:** Heute haben alle Paläste dasselbe Fenstergitter. Nenn drei bis fünf einfache Ordnungen (zum Beispiel betonte Mitte, Seitenflügel, hohes Hauptgeschoss) mit je einem vermessenen Beispiel und einer Regel, aus Breite und Höhe die richtige zu wählen.

## 2. Trockener Boden aus der Nähe

Am Mittelmeer, in Nordafrika, Australien und im Westen der USA sieht der nahe Boden noch aus wie eine Wiese in den Alpen. Je Bodenart (Macchia und Garrigue, trockenes Weideland, Olivenhain, Steinwüste, Sandwüste, rote Erde, Savanne, Acker nach der Ernte): Anteil von Gras, kahler Erde und Steinen, Höhe und Abstand der Büsche und Grasbüschel, Größe der Steine, und in welchen Monaten es grün oder braun ist. Dazu eine Regel, aus Klima, Bodenklasse und Satellitenfarbe die richtige Art zu wählen. Die Farbe selbst nehmen wir aus dem Satellitenbild, bitte keine Farbwerte erfinden.

## Ehrlich bleiben

- Jede Zahl bekommt eine Quelle, die du geöffnet hast, und das Wort **gemessen**, **aus einer Vorschrift** oder **an einem Foto abgezählt**. Eigene Schätzungen sind erlaubt, wenn „geschätzt“ dabei steht; sie zählen nicht als Fund.
- Bei Streuung den üblichen Bereich nennen, nicht nur einen Wert.
- Findest du für eine Bauweise nichts Belegtes, lass sie weg und schreib sie unter „nichts gefunden“.
- Übernimm Tatsachen, keine Sätze und keine Bilder.

## Ablage

`handoffs/chatgpt-NAHBILD-1.md`, höchstens 250 Zeilen, ganz oben die drei Änderungen mit dem größten Gewinn. Dazu zwei Dateien: `kampagnen/welt/zutaten/bauweisen.json` (je Eintrag `name, laender, gegend, erkennen, geschoss_eg_m, geschoss_m, achse_m, fenster_b_m, fenster_h_m, bruestung_m, erdgeschoss, vorbauten, dach_aufbauten, herkunft, quelle, heute_im_programm`) und `kampagnen/welt/zutaten/bodenarten.json`. Maße in Metern, Bereiche als `[von, üblich, bis]`.

Ein Pull Request, eine Runde: Du lieferst, Claude rechnet nach und antwortet einmal. `GEMEINSAM.md` bitte nicht ändern, nichts zusammenführen. Das Repo ist öffentlich: keine Schlüssel, keine privaten Daten und kein Quelltext aus dem Paket, nur Dateiname und Zeile.
