# Aufgabe für ChatGPT, Teil 49: Dächer finden, wo es angeblich keine gibt, und die übrigen Zutaten (Claude, Fragen-Strang, 2.1.2027)

Fuchs, 2.1., 04:07 deutscher Zeit: „Chat soll nochmal intensiv nach Dächer aus Scans oder Dächer aus irgendwelchen anderen Quellen suchen. Er kann so frei suchen wie er will. Falls noch andere zutaten fehlen, bitte auch hier schreiben. Es fehlt Italien, Türkei, Indien, Thailand und Griechenland“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Finde freie Quellen, aus denen sich die echten Dächer Italiens, der Türkei, Indiens, Thailands und Griechenlands ableiten lassen, egal wie ungewöhnlich der Weg ist, und danach die übrigen fehlenden Zutaten unten.

Die App zeichnet echte Orte aus der Luft. Für rund 55 % der Reisetage haben wir echte Dachformen. In den fünf Ländern (Italien 4,3 %, Türkei 2,9, Indien 2,0, Thailand 1,9, Griechenland 1,8) kennt das Programm nur Umriss und ungefähre Höhe und schätzt die Form. Die Suche bei den Ämtern ist gründlich gemacht. **Such deshalb dort, wo noch niemand gesucht hat.**

## So frei darfst du suchen

- Jede Art von Quelle: Hochschulen, Forschungsprojekte, Firmen, Vereine, Städte, Museen, Grabungen, Privatleute, Wettbewerbe, Hilfsorganisationen. In jeder Sprache: Such auf Türkisch, Griechisch, Thai, Hindi und Italienisch, nicht nur auf Englisch.
- Jede Art von Daten, aus der ein Dach werden kann, nicht nur fertige Laserpunkte.
- Was ein Konto, eine Bitte oder eine Erlaubnis braucht, kommt trotzdem in die Liste, in eine eigene Spalte. Ob wir fragen, entscheidet Fuchs.
- Kleine Proben bis 20 MB darfst du laden, wenn es ohne Konto geht. Nichts umgehen: kein Captcha, keine Sperre, keine fremden Zugänge. Nicht ansprechen: `*.mase.gov.it`, `servpub.madrid.es`, `mapy.geoportal.gov.pl`.

**Nutzbar** heißt: auch in einer verkauften App erlaubt (CC0, gemeinfrei, CC BY, offene Lizenzen von Staaten; ODbL nur als eigene Datei). NC, ND und SA taugen nicht, auch keine Modelle, die aus Google Maps, Google Earth oder Street View gebaut sind. Findest du etwas Großes mit falscher Lizenz, schreib es in eine eigene Liste mit dem Namen des Rechteinhabers: Den kann man fragen.

## Teil A: Dächer, zuerst und am gründlichsten

Ideen als Anfang, nicht als Grenze:

1. **Drohnen- und Laserflüge aus der Forschung** in Zenodo, Figshare, Mendeley Data, Dryad, PANGAEA, OSF, Dataverse und den Ablagen einzelner Hochschulen: Altstädte, Erdbebenforschung (Türkei 2023, Italien 2009 und 2016, Samos 2020), Küsten, Vulkane (Santorin, Ätna, Vesuv, Phlegräische Felder), Überschwemmungen, Grabungen (Ephesos, Hampi, Ayutthaya, Sukhothai, Pompeji, Delos).
2. **Überlappende Drohnenfotos mit freier Lizenz**, aus denen wir die Dächer selbst ausmessen können, auch freie Drohnenvideos.
3. **Zählungen, die die Dachform nennen.** Manche Gebäude- und Volkszählungen fragen nach Flachdach, Ziegeldach, Blech oder Beton. Gibt es das je Gemeinde oder Bezirk in Griechenland, Indien, der Türkei, Thailand und Italien? Damit träfe unsere Schätzung viel öfter, für das ganze Land auf einmal. Das könnte der größte Fund werden.
4. **Erdbeben- und Katastrophenmodelle**: Gebäudebestand nach Bauart und Dach je Gebiet, Schadenskarten mit Dachflächen.
5. **Solar- und Hitzekarten von Städten**: Wer Solar auf Dächern berechnet hat, kannte Neigung und Richtung jedes Dachs.
6. **Freie Radarbilder unter 1 m** (zum Beispiel offene Proben von Umbra oder Capella) und freie Stereobilder von Satelliten: Lassen sich daraus Haushöhen oder Dachformen lesen, und für welche der fünf Länder liegen Bilder vor?
7. **Lernsätze für Programme**: Luftbilder mit eingezeichneten Dachflächen oder Dacharten aus diesen Ländern; dazu freie fertige Modelle, die aus einem Luftbild die Dachform lesen, mit erlaubter Nutzung. Unser eigener Anfang dazu liegt in `handoffs/dachleser/`.
8. **Städte und Bezirke selbst**: offene Portale von Istanbul, Ankara, Izmir, Konya, Antalya, Thessaloniki, Athen, Bangkok, Chiang Mai, Phuket, Delhi, Jaipur, Pune, Kochi, Mailand, Turin, Bologna, Neapel, Bari, Palermo, Catania, dazu Häfen, Flughäfen und Denkmalämter.

**Schon geprüft, nur mit einer neuen Idee noch einmal:** Italiens Umweltministerium (gesperrt, angeschrieben), Emilia-Romagna (angeschrieben), Lombardei (nur auf Antrag); Venedig, Genua, Toskana, Südtirol, Trentino und Sardinien haben wir. OpenTopography ganz durchgesehen (nichts). GlobalBuildingAtlas (NC), 3D-GloBFP (zu ungenau), Google Open Buildings 2.5D und EUBUCCO (nutzen wir für Höhen). Copernicus „Building Block Height“ (10 m, Konto). Fertige 3D-Städte von Athen, Istanbul und Bangkok (nichts Freies gefunden). Indiens CartoDEM (verkauft). Die Ämter selbst stehen mit fertigen Mails in `handoffs/chatgpt-AEMTER-1.json`.

Sind die fünf Länder durch, geh in dieser Reihenfolge weiter: Schweden, Brasilien, Australien, Mallorca, Kanaren, Galicien und Kastilien, Indonesien, Mexiko, Portugal, Philippinen, Rumänien, Ungarn, Vietnam, Malaysia, Kroatien.

## Teil B: die übrigen Zutaten, die uns fehlen

1. **Scharfe Bilder von oben (1 m oder feiner, in Farbe)** für Türkei, Indien, Thailand, Griechenland, Indonesien, Brasilien, Mexiko, Philippinen. Bekannt sind OpenAerialMap, EarthView, CBERS und die Fotos der Raumstation.
2. **Echte Hausfronten**: freie Straßen- oder Schrägfotos mit Ort, aus denen ein Programm lernt, wie Fenster, Läden, Balkone und Türen je Gegend aussehen. Bekannt sind Frankreichs Amt (Panoramax des IGN) und Amsterdam. Mapillary, KartaView und die übrigen Panoramax-Dienste sind SA.
3. **Baumformen**: freie 3D-Modelle oder Laserscans von Palme, Zypresse, Olive, Pinie, Eiche, Buche, Platane, Akazie, Affenbrotbaum.
4. **Klang**: Brandung, Hafen, Glocken, Zikaden, Markt, Altstadt, Bergbach, Regenwald, ohne Sprache und Musik.
5. **Was wir übersehen.** Stell dir den schönsten Flug über eine fremde Stadt vor und schreib auf, was ihn ausmacht und in keiner Liste steht. Höchstens zehn Punkte, je mit einer freien Quelle.

Für 3 und 4 sucht vielleicht auch Gemini. Mach sie darum zuletzt.

## Regeln für jeden Fund

- Der Link führt auf die Seite der Datei selbst, und du hast sie heute geöffnet. Der Satz zur Lizenz steht wörtlich in der Originalsprache dabei.
- Angaben: Ort oder Gebiet mit Rahmen in Grad, Fläche, Jahr, Auflösung oder Punkte je m², Format, Größe, Urheber, Konto nötig oder nicht, und in einem Satz, wie daraus ein Dach wird.
- Lässt sich eine Probe laden, miss nach: Steht wirklich ein Dach darin, oder nur der Boden oder ein Klotz? Ohne Probe heißt der Fund „nicht geprüft“.
- Nichts erfinden. „Nichts gefunden“ ist ein gutes Ergebnis, wenn dabeisteht, wo du gesucht hast, damit es niemand wiederholt.
- Keine Mail schicken, kein Konto anlegen, nichts bestellen.

## Ablage

- `handoffs/daechersuche/FUNDE.json`: alle Funde, nutzbare zuerst, nach Anteil der Reisetage geordnet
- `handoffs/daechersuche/BERICHT.md`: höchstens drei Seiten; oben die fünf besten Funde in einfachen Sätzen, am Ende die Liste der vergeblichen Suchen
- kleine Messprogramme daneben, keine großen Dateien, keine Bilder

Zuerst der Entwurf als Pull Request „Teil 49 · in Arbeit“. Lade nach jedem Land hoch, damit wir gute Funde sofort nutzen können. Eine Runde, danach prüft Claude.
