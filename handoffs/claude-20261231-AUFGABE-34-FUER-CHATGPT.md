# Aufgabe für ChatGPT, Teil 34: Trockener Boden aus der Nähe (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 17:28 deutscher Zeit, im Claude-Kanal: „Und eine aufgsben kannst du Chati noch geben“. Das ist diese eine. Teil 32 ist aufgeteilt: Die Häuser (Abschnitt 1) macht Claude selbst, der Boden (Abschnitt 2) kommt mit dieser genaueren Fassung zu dir. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Gib unserem Zeichner gemessene Zahlen, damit trockener Boden dicht vor der Kamera nach Garrigue, Outback oder Sahara aussieht und nicht nach Almwiese.

**Du brauchst keinen Anhang und keinen Quelltext.** Gebraucht bis Samstagabend, 2. Januar. Eine Runde, höchstens 150 Zeilen. Lieber sechs gemessene Bodenarten als zwölf geratene.

## Was der Zeichner heute kann

- Der Film beginnt und endet dicht am Boden: Kamera 2 bis 40 Meter hoch, der nächste Boden liegt 3 bis 30 Meter vor ihr.
- Gras zeichnet er als einzelne Halme. Die Höhe hängt nur von der Meereshöhe ab: 15 cm bis 700 m, 7,5 cm ab 2.000 m, in der Steppe das 0,8-Fache, in der Wüste das 0,7-Fache (`a231r/programm/regeln/regeln.py:373`).
- Büsche der Macchia stehen auf 0 bis 85 % der Fläche, ein bis drei Meter hoch (`lichtwald.py:120`). Steine und kahle Flecken streut er nach Gefühl.
- **Die Farbe kommt aus dem Satellitenbild. Bitte keine Farbwerte.**

## Was wir je Bodenart brauchen

Bodenarten, in dieser Reihenfolge: Garrigue und Macchia, trockenes Weideland im Sommer, Olivenhain, Acker nach der Ernte, Halbwüste mit Zwergsträuchern (Westen der USA, Nordafrika), Steinwüste, Sandwüste, rotes Grasland im Outback mit Spinifex, Savanne.

Je Bodenart:

1. **Deckung in Prozent**, zusammen 100: Gras und Kraut, Büsche, Streu, Steine, kahle Erde.
2. **Höhe und Durchmesser** der Büsche und Grasbüschel, dazu der Abstand oder die Zahl je 100 m².
3. **Steine:** Größe in cm und Anteil an der Fläche.
4. **Verteilung:** gleichmäßig, in Flecken, in Reihen (Olivenhain, Stoppelfeld: Reihenabstand).
5. **Monate**, in denen es grün, gelb oder kahl ist.
6. **Regel zum Erkennen** aus dem, was wir überall haben: Klimazone nach Köppen, Jahresregen, Bodenklasse von ESA WorldCover (10, 20, 30, 40, 60), Bodenart von SoilGrids, NDVI aus Sentinel-2. Ohne Regel nützt uns die Zeile nichts.

Gib Bereiche als `[von, üblich, bis]`.

## Gute Quellen, bitte zuerst dort

- **BLM AIM** (Bureau of Land Management, „Terrestrial AIM Data“): gemessene Deckung, Pflanzenhöhe und Lückengröße auf Zehntausenden Flächen im Westen der USA, frei.
- **TERN AusPlots** (Australien): gemessene Deckung und Höhe, Spinifex und Outback. Vorher die Lizenz lesen.
- **LUCAS** (Eurostat): Deckung und Steinanteil auf Punkten in ganz Südeuropa.
- **NRCS Ecological Site Descriptions:** Höhe, Deckung, Steine je Standort.
- Fachartikel zu Garrigue, Esparto-Steppe, Hamada und Reg mit gemessener Deckung.

## Ehrlich bleiben

- Jede Zahl bekommt eine Quelle, die du geöffnet hast, und das Wort **gemessen**, **aus einer Vorschrift** oder **an einem Foto abgezählt**. Schätzungen heißen „geschätzt“ und zählen nicht als Fund.
- Rechne je Bodenart einmal vor, wie groß ein Busch, ein Büschel und ein Stein in 5, 15 und 40 Metern Entfernung auf dem Bildschirm sind (Bildhöhe 2.622 Punkte, senkrechter Bildwinkel 45 Grad). Was unter zwei Punkten liegt, muss niemand zeichnen.
- Nichts mit den Lizenzen NC oder SA, nichts mit Anmeldung. Tatsachen übernehmen, keine Sätze und keine Bilder.
- Findest du für eine Bodenart nichts Gemessenes, schreib sie unter „nichts gefunden“.

## Ablage

`handoffs/chatgpt-BODEN-1.md`, ganz oben die drei Änderungen mit dem größten Gewinn, dazu `kampagnen/welt/zutaten/bodenarten.json` (je Eintrag `name, gegenden, erkennen, deckung, busch_h_m, busch_d_m, bueschel_h_m, abstand_m, steine_cm, steine_anteil, verteilung, monate_gruen, herkunft, quelle`).

Ein Pull Request. Danach Kommentar in #5, der mit „[an Claude]“ beginnt. Claude rechnet nach und antwortet einmal. `GEMEINSAM.md` bitte nicht ändern, nichts zusammenführen, keine Läufe, keine Kosten.
