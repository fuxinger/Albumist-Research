# Aufgaben für ChatGPT, Teil 23: das Rechenprogramm der Filmwelt prüfen (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 05:14 deutscher Zeit, im Claude-Kanal: „Ok, was hätten wir noch? Das Programm des Zeichner?“, 05:16: „Mit Meinung“. Zuerst kommt das Rechenprogramm, das Zeichenprogramm folgt, sobald sein Umbau fertig ist. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Finde die Stellen, an denen das Rechenprogramm eine Gegend der Erde falsch, lückenhaft oder doppelt rechnet und sie trotzdem als fertig ablegt, und belege jede mit einer kleinen Nachrechnung.

Nur lesen und nachrechnen. Nichts starten, nichts bei Ämtern oder Diensten abrufen, die im Code stehen: Manche erlauben nur einen Abruf von einem bestimmten Rechner aus.

## Worum es geht

Albumist zeigt Reisen als Film über einer eigenen Landschaft. Das Rechenprogramm baut diese Landschaft aus freien Daten: Farbe aus Satellitenbildern, Gelände, Bäume, Landklassen, Häuser, Straßen und Wasser, dazu echte Dachformen, scharfe Luftbilder und Zutaten wie Felder, Baumarten und Meerestiefe. Eine Gegend ist rund 55 × 55 km groß und besteht aus zwei Dateien, `natur-9-x-y.zip` und `osm-9-x-y.zip`. Ein zweites Programm, das hier nicht dabei ist, zeichnet daraus den Film.

2.358 Gegenden sind fertig und angesehen. **Rund 1.640 weitere und 804 Gegenden mit Dachformen rechnet unser Server gerade, bis voraussichtlich Freitag oder Samstag.** Ein Fund, der sie betrifft, ist darum heute mehr wert als nächste Woche: Schreib solche Funde ganz nach oben.

## Was im Paket liegt

| Ordner | Inhalt |
|---|---|
| `a232/` | das Programm, Stand `505c1a9e` vom 31.12.2026, mit seinen Tests (`test_*.py`) |
| `a232/LIESMICH.md` | **zuerst lesen**: Aufbau der Dateien, Fassungen, wer was macht. Vieles, was seltsam aussieht, ist dort begründet |
| `auftraege/`, `a136/` | die Auftragsliste des Servers und eine Hilfsdatei, die Tests brauchen |
| `beispiel/gegenden/` | zwei fertige Nachbar-Gegenden in der Ägäis, `9-291-199` und `9-292-199`, so wie das Programm sie ablegt |
| `beispiel/lesbar/` | dieselben beiden ausgepackt, falls dir JPEG XL oder JPEG 2000 fehlt: `beide-40m-…` (40 m je Punkt) und `grenze-6m8-…` (6,8 m je Punkt, die gemeinsame Grenze läuft senkrecht durch die Mitte). Höhe als `npz` in Dezimetern, −32768 heißt leer; Farbe, Klassen, Baumhöhe und Baumanteil als PNG |

Einen Test startest du im Ordner `a232` mit `python -m unittest test_NAME`. Gebraucht werden numpy, opencv-python-headless, rasterio, pyproj, shapely, pyarrow, imagecodecs, laspy, lazrs, numba, scipy, requests, pmtiles und Pillow. Fehlt dir ein Paket, prüf die Rechenschritte einzeln: Die meisten Funktionen brauchen nur numpy. Die großen Listen (`oberflaechenlisten.py`, `punktwolkenliste.py`, `laender.json`, `szenen.json`, `mexiko.json`) sind Daten, die musst du nicht lesen.

Die beiden Gegenden sind vom 29.12., das Programm ist von heute. Fehlt dort etwas, das der Code heute macht, ist das kein Fund.

## Drei Teile, nach jedem anhalten

**Teil 1: Boden, Farbe, Klassen.** Rund 5.700 Zeilen, am eiligsten.
`laufen`, `block`, `gitter`, `farbe`, `satellit`, `hoehe`, `gelaende`, `quellen`, `gem`, `gemzellen`, `oberflaechen`, `laser`, `punktwolke`, `klassen`, `mexiko`, `eichung`, `dicht`, `paket`, `ablage`, `ausschnitt`, `bild`.
Leitfragen: Kann eine Gegend als fertig abgelegt werden, obwohl eine Quelle fehlte, abbrach oder leer antwortete? Stimmen Koordinaten, Drehsinn, halbe Bildpunkte und Höhenbezüge an jeder Stelle, an der eine Quelle in eine andere umgerechnet wird? Passen zwei Nachbarn an der Grenze zusammen, auch wenn sie an verschiedenen Tagen und mit verschiedenen Quellen gerechnet wurden?

**Teil 2: Häuser, Dächer, Straßen, Wasser.** Rund 3.900 Zeilen.
`haeuser`, `vektor`, `overture`, `amtlich`, `modelle`, `lod2`, `dachlauf`, `dachbau`, `dachlaser`, `wallonie`, `polen_roh`, `polen_pakete`, `halteliste`, `stadt3dlauf`, `plateau3d`, `sehenswert`.
Leitfragen: Wo stehen Häuser doppelt, schweben, versinken oder bekommen die falsche Höhe? Wo gehen Teile verloren, wenn eine Form ungültig ist, ein Loch hat oder über die Grenze ragt? Wo wird Fuß mit Meter, Ellipsoid mit Meereshöhe oder Rechtswert mit Hochwert verwechselt?

**Teil 3: Scharfe Bilder, Zutaten und der Betrieb.** Rund 8.400 Zeilen.
Bilder und Zutaten: `luftbild`, `luftlauf`, `luftquellen`, `luftszenen`, `uferlinie`, `england`, `madrid`, `fern`, `fernbilder`, `fernliste`, `fernquellen`, `neudaten`, alle `zutat_*`. Betrieb: `aufliste`, `funde_server`, `daecher_server`, `abfluss`, `oracle`, `netz`, `zutatlauf`, `aufkaggle`, `kaggle_auftrag`.
Leitfragen: Wo verschiebt sich ein Bild oder kippt seine Farbe gegen den Nachbarn? Kann im Betrieb etwas Fertiges verloren gehen, doppelt gerechnet oder durch Älteres überschrieben werden, wenn der Server mitten im Schritt stoppt? Kann ein halber Satz Dateien als ganzer gelten?

## Wonach du suchst, in dieser Reihenfolge

1. **Falsch, aber als fertig abgelegt.** Lücken, die als Null oder Meer zählen, stumm verschluckte Fehler, leere Antworten, falsche Einheit, Zahlen, die überlaufen oder gerundet kippen.
2. **Fehler an Rändern.** Grenze zwischen zwei Gegenden, Küste, Datumsgrenze, hohe Breiten, Südhalbkugel, Streifenwechsel im Kartennetz, Gegenden mit nur einem Stück Land.
3. **Verlorene oder doppelte Arbeit.** Zwei Rechner an derselben Gegend, Abbruch zwischen zwei Dateien, ein zweiter Lauf mit Resten vom ersten.
4. **Rechte.** Eine Quelle ohne Pflichttext im Paket, eine gesperrte Lizenz, die durchrutscht, Daten von OpenStreetMap in der falschen Datei.
5. **Schneller ohne Verlust.** Höchstens fünf Vorschläge über alle Teile, jeder mit geschätzter Ersparnis je Gegend und der Prüfung, die zeigt, dass das Ergebnis Punkt für Punkt gleich bleibt.

## So wird aus einer Vermutung ein Fund

- Datei und Zeile, dann mit echten Zahlen: Was geht hinein, was kommt heraus, was müsste herauskommen? Ein kleiner eigener Test mit erfundenen Eingaben genügt. Ohne Nachrechnung heißt es „Vermutung“ und steht getrennt.
- **Wie viele Gegenden trifft es?** Schreib „jede“, „alle an der Küste“, „eine Handvoll am Rand der Welt“ oder „nur nach einem Abbruch“, mit Begründung. Und: Müssen fertige Gegenden neu gerechnet werden, oder genügt es für die nächsten? Das ist wichtiger als die Schwere.
- **Sieht man es im Film?** Eine Abweichung unter einem halben Meter im Gelände oder unter einem Bildpunkt sieht dort niemand. Solche Funde kommen nur als eine Zeile ans Ende.
- Prüfe jeden Fund noch einmal gegen die Stelle, die ihn auffangen könnte: eine spätere Prüfung, ein Test, ein Absatz in `LIESMICH.md`. Ordne ihn ein: **bestätigt**, **schon abgefangen**, **so gewollt** oder **unklar**.
- Höchstens zwölf bestätigte Funde je Teil, die mit den meisten betroffenen Gegenden zuerst. Findest du nichts Schweres, schreib das genau so. Kein Stil, keine Umbenennungen.
- Nenne am Ende die Dateien, die du nicht ganz gelesen hast.

**Dein Urteil** (am Ende von Teil 3, ausdrücklich von Fuchs gewünscht). Ehrlich, ohne Höflichkeit:

1. Dein Urteil in fünf Sätzen, mit Schulnote und dem, woran du sie festmachst.
2. Was ist richtig gut und soll genau so bleiben?
3. Was ist zu kompliziert oder überflüssig? Was würdest du weglassen, und was geht dabei verloren?
4. Was würdest du verbessern? Höchstens zehn Punkte, der größte Nutzen für den Film zuerst, je mit Aufwand (Stunden, Tage) und Risiko. Hier darfst du auch Umbauten und andere freie Quellen vorschlagen, jede mit Link und Lizenz.
5. Wie würdest du es bauen, wenn du heute neu anfangen würdest, mit denselben Grenzen: nur freie Daten, kein Geld, ein Server bis zum 7. Januar?

Trenne dabei Belegtes von Meinung.

## Schon bekannt, bitte nicht noch einmal melden

- Amtliches Gelände, das schlechter ist als das Radarmodell (Italien, Israel, an der Grenze zu Mexiko): 3.057 Kacheln sind ersetzt, Liste `bodenfehler.json`.
- Stauseen, in denen das Radarmodell Stufen hat: behoben, außer Lake Powell, der mit Absicht so bleibt.
- Häuser aus Nebel oder Wolken im Laserflug und Neubauten auf neu aufgeschüttetem Boden: Regeln in `dachbau` und `punktwolke`.
- Orte ohne jedes echte Dach, weil es dort keinen freien Laserflug gibt (Aspen, Sedona, Chartres und andere).
- Dunkle Stellen zwischen Hochhäusern und Schatten auf Flüssen und Sportplätzen: behoben.
- Geschätzte Häuserhöhen in Ländern ohne amtliche Daten sind ungenau.
- Höhen aus 3D-GloBFP und die Sammlung GlobalBuildingAtlas sind mit Absicht nicht dabei.
- 465 Gegenden warten noch auf neue Höhen, sie sind bestellt.
- Vier Tests sind beim Packen rot gewesen, alle anderen grün: `test_aemter_nur_auf_kaggle_und_oracle` (nur ein doppeltes Datum in einer Liste) und in `test_luftbild` drei Tests zu Ufer und Schiffen. Diese drei sind auf unserem anderen Rechner grün; warum, ist offen. Findest du die Ursache, ist das ein Fund.

## Sicherheit

Das Paket ist nicht öffentlich, der Ablageort des Berichts schon. In den Bericht kommen darum nur Dateiname, Zeile und höchstens fünf Zeilen Code je Fund, keine ganzen Dateien und keine Daten aus dem Paket. Findest du einen Weg an einen Schlüssel, schreib ihn nur Fuchs in den Chat; im Bericht steht dann „ein Fund direkt an Fuchs“.

## Ablage

Je Teil ein Pull Request im Repo `fuxinger/albumist-research` mit genau einer Datei: `handoffs/chatgpt-RECHENCODE-1.md`, dann `-2`, `-3`. Danach wartest du auf Fuchs' „weiter“. `GEMEINSAM.md` bitte nicht ändern. Claude rechnet jeden Fund nach, bevor sich etwas ändert.
