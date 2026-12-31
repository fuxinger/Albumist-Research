# Aufgaben für ChatGPT, Teil 27: das Zeichenprogramm der Filmwelt prüfen (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 05:14 deutscher Zeit, im Claude-Kanal: „Ok, was hätten wir noch? Das Programm des Zeichner?“, 05:16: „Mit Meinung“, 07:31: „Was hätten wir sonst noch?“. Das Rechenprogramm hast du in Teil 23 geprüft, sein Umbau am Zeichenprogramm ist seit heute 07:30 fertig. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Finde die Stellen, an denen das Zeichenprogramm an einem Ort, den noch niemand angesehen hat, etwas sichtbar Falsches zeichnet, abbricht oder es trotzdem als „grün“ durchwinkt, und belege jede mit einer kleinen Nachrechnung.

Nur lesen und nachrechnen. Nichts herunterladen, keine Adressen aus dem Code aufrufen.

**Arbeite ohne Pause durch:** Teil 1, 2 und 3 hintereinander, nicht nachfragen, nicht auf ein „weiter“ warten. Lade jeden Teil hoch, sobald er fertig ist. Schaffst du nicht alles, lade hoch, was da ist, und schreib dazu, was fehlt.

## Worum es geht

Albumist zeigt Reisen als Film über einer eigenen Landschaft. Das Rechenprogramm (Teil 23) liefert je Gegend Boden, Farbe, Häuser, Straßen und Wasser. Dieses Programm macht daraus das Bild: Es wählt Blicke und Flugweg, setzt Dächer, Bäume, Felder, Licht und den roten Faden und prüft sich am Ende selbst. Es muss an jedem Reiseziel der Welt ohne eine Einstellung von Hand gelingen. Rund 25 Orte haben wir angesehen. **Bis Mittwoch, 6. Januar, soll der erste Film mit mehreren Orten auf dem iPhone laufen, eine Reise durch Marokko** (Küste, Altstädte aus Lehm, Berge, Wüste). Was dort schiefgehen kann, zählt darum doppelt.

## Was im Paket liegt

| Ordner | Inhalt |
|---|---|
| `a231r/LIESMICH.md` | **zuerst lesen**: Aufbau, Start, Stand |
| `a231r/papiere/` | die Regeln in Worten, jede mit Ort, Fehler und Prüfung. Vieles, was seltsam aussieht, ist dort begründet, neu ist der Block „Neue Daten (A286)“ in `regeln-aus-den-zehn-orten.md` |
| `a231r/programm/regeln/` | alle Regeln, 21.000 Zeilen, Einstieg `ort.py` |
| `a231r/programm/welt/` | Aufbau der Landschaft (Python) und der Zeichner (ISPC) |
| `a231r/programm/reise/` | ganzer Film aus einer Reise |
| `a232/` | die Form der Daten, die hereinkommen (`neudaten.py`, `gitter.py`) |

Landschaften liegen nicht bei, sie sind zu groß. Die meisten Funktionen bekommen Felder aus numpy und lassen sich mit erfundenen Eingaben aufrufen. Gebraucht werden numpy, opencv-python-headless, scipy, shapely und pyarrow. Die Ordner `live`, `grafik`, `zufall`, `bank` und fast alles in `hilfen` sind Versuche und Werkzeug, die musst du nicht lesen.

## Drei Teile

**Teil 1: Boden, Farbe, Wasser, Pflanzen, Licht.** `ort`, `regeln`, `zutaten`, `feinbild`, `luft`, `ufer`, `uferrein`, `strand`, `brandung`, `meerestiefe`, `wasserfall`, `klippen`, `felskachel`, `gipfel`, `ferne`, `fernberge`, `bergschatten`, `flecken`, `farblage`, `klima`, `pflanzfelder`, `felder`, `reisfeld`, `gaerten`, `lichtwald`, `niederwald`, `stadtbaum`, `baumart`, `duenen`, dazu `welt/bauen`, `welt/gelaende`, `welt/pflanzen`.
Leitfragen: Was passiert, wenn eine Zutat fehlt, leer ist oder nur die halbe Gegend deckt? Wo springt Höhe oder Farbe an der Grenze zweier Quellen, zweier Ringe oder zweier Gegenden? Welche Regel ist an einem Ort gelernt und trifft anderswo das Falsche, etwa eine Farbe aus den Alpen in der Wüste?

**Teil 2: Häuser, Dächer, Bauwerke.** `dachwerk`, `amtlich`, `amtsdach`, `traufe`, `hausmass`, `hausstoff`, `stadt3d`, `modelle`, `skyline`, `tempel`, `kloster`, `merkmal`, `wahrzeichen`, `dinge`, `festung`, `mauern`, `ruinen`, `bruecken`, `gleise`, `strassenbreite`, `plaetze`, `anleger`, `kai`, dazu `welt/haeuser`, `welt/laser`.
Leitfragen: Wo steht ein Haus doppelt, schwebt, versinkt oder bekommt das Dach eines anderen Landes? Greift eine Regel für ein Bauwerk auch bei Gebäuden, die nur so ähnlich heißen? Sieht eine Altstadt aus Lehm (Medina, Kasbah) in Marokko richtig aus, oder bekommt sie Ziegeldächer, Kirchenfenster oder Neubauten?

**Teil 3: Kamera, roter Faden, ganzer Film, Selbstprüfung, und dein Urteil.** `reisefaden`, `blickkarte`, `blickwahl`, `nahflug`, `filmen`, `kammblick`, `vonoben`, `aussicht`, `anflug_wahl`, `reisefoto`, `fotolicht`, `fotoplatz`, `leben`, `menschen`, `flink`, `filmschnell`, `ruhe`, `ruhig`, `pruefung`, alles in `reise/`.
Leitfragen: Fliegt die Kamera durch Berg, Haus oder Baum, ruckt sie, oder zeigt sie minutenlang nichts? Verschwindet der rote Faden hinter Gelände oder springt er zwischen zwei Orten? Was sieht die Selbstprüfung nicht, obwohl ein Mensch es in einer Sekunde sähe? Was passiert bei zwei Orten, die 5 km, 200 km oder ein Meer auseinanderliegen?

## So wird aus einer Vermutung ein Fund

- **Zuerst: An welchem echten Ort sieht man es?** Nenn ein bekanntes Reiseziel, an dem es auftritt, und schreib „an fast jedem Ort“, „an vielen Küsten“, „an einer Handvoll Orte“ oder „nur, wenn mehreres zusammentrifft“. Danach wird sortiert, nicht nach der Schwere.
- Datei und Zeile, dann mit echten Zahlen: Was geht hinein, was kommt heraus, was müsste herauskommen? Ohne Nachrechnung heißt es „Vermutung“ und steht getrennt.
- Was ein Zuschauer in Bewegung nicht sieht, kommt nur als eine Zeile ans Ende.
- Prüf jeden Fund gegen die Stelle, die ihn auffangen könnte: eine spätere Regel, `pruefung.py`, ein Absatz in den Papieren. Ordne ihn ein: **bestätigt**, **schon abgefangen**, **so gewollt** oder **unklar**.
- Höchstens zwölf bestätigte Funde je Teil. Findest du nichts Schweres, schreib das genau so. Kein Stil, keine Umbenennungen.
- Nenne am Ende die Dateien, die du nicht ganz gelesen hast.

**Dein Urteil** (am Ende von Teil 3, ausdrücklich von Fuchs gewünscht). Ehrlich, ohne Höflichkeit:

1. Schulnote mit dem, woran du sie festmachst, in fünf Sätzen.
2. Was ist richtig gut und soll genau so bleiben?
3. Hält der Ansatz „eine Regel je Fehler“ für die ganze Welt, oder bricht er unter seinen eigenen Regeln zusammen? Was würdest du zusammenlegen oder weglassen?
4. Was bringt dem Film am meisten? Höchstens zehn Punkte, je mit Aufwand und Risiko.
5. **Marokko:** Welche fünf Dinge würdest du ansehen, bevor Fuchs diesen Film auf seinem iPhone sieht?

Trenne Belegtes von Meinung.

## Schon bekannt, bitte nicht noch einmal melden

- Aus drei Kilometern Höhe endet eine Millionenstadt an einer harten Kante, weil dahinter Häuser fehlen: wird heute behoben.
- Granada hat eine Lücke am Rand, zwei Nachbar-Gegenden sind noch nicht gerechnet.
- Lavendel ist in der Farbe noch nicht mit Fotos verglichen.
- Die Fassung in `grafik/` kennt die Regeln seit dem 30.12. nicht.
- Großstädte brauchen 8 bis 10 GB Speicher auf dem Rechner, der zeichnet.
- Geschätzte Häuserhöhen in Ländern ohne amtliche Daten sind ungenau.
- Alles aus deinen Berichten `chatgpt-RECHENCODE-1..3.md`, `chatgpt-FILMCODE-1..3.md` und `chatgpt-FILMURTEIL-1.md`.

## Sicherheit und Ablage

Das Paket ist nicht öffentlich, der Ablageort des Berichts schon. In den Bericht kommen nur Dateiname, Zeile und höchstens fünf Zeilen Code je Fund, keine ganzen Dateien. Findest du einen Weg an einen Schlüssel, schreib ihn nur Fuchs in den Chat; im Bericht steht dann „ein Fund direkt an Fuchs“.

Je Teil ein Pull Request im Repo `fuxinger/albumist-research` mit genau einer Datei: `handoffs/chatgpt-ZEICHENCODE-1.md`, dann `-2`, `-3`. `GEMEINSAM.md` bitte nicht ändern. Claude rechnet jeden Fund nach, bevor sich etwas ändert.
