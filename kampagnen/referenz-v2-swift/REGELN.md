# Teil 11: ChatGPTs Regeln R-M4b, R-M6, R-M7, R-M8 und die G3-Welten gegen die echte App (A148)

Stand 17.12.2026. Schließt an Teil 10 an (`WELTEN.md`): Dort liefen ChatGPTs Testwelten durch die App, hier ChatGPTs vier
Regeln aus `properties_r2.py` und die neuen G3-Welten. ChatGPT hatte die Regeln nur gegen Attrappen geprüft. Nur
ausgedachte Daten (`data_class=synthetic`, Orte `s-…`).

## Was hier liegt

- `regeln.py`: baut mit ChatGPTs eigenem Code (gepinnt, `properties_r2.py` @b61339ea) die Regelwelten (Lücke 0, 1, 2,
  3, 4 und 8 Tage, mit und ohne Heimfoto dazwischen, Ziel benannt oder namenlos: 24 Welten) und die 18 G3-Welten. Für
  saubere Welten kommen die Abwandlungen dazu: R-M4b (Kamerauhr um 1, 2, 11 und 23 Stunden verschoben) und R-M8
  (spiegeln, drehen, eine Reise weg, alles doppelt, Heimfotos dazu). Die App rechnet alles über `WorldExportTests`
  (App-PR #173), ein Swift-Lauf je Uhrzeit; bewertet wird mit ChatGPTs Code.
- `test_regeln.py`: 8 Tests ohne Swift mit erfundenen Beobachtungen, je grüner und roter Fall.
- `g3/`: G3 „Alles liegt am selben Punkt“ von einem Agenten, der den App-Code nicht gelesen hat (E30-51): Generator,
  33 Tests, Bericht mit den offenen Fragen Q1–Q7 (`g3/BERICHT.md`).
- `laeufe/2026-12-17-regeln/`: Bericht, Beobachtungen der App, Logs. Die Eingaben fehlen mit Absicht: Sie entstehen
  gleich neu, ihre Prüfsummen stehen in den Beobachtungen (`fixture_sha256`).

## Was der Prüfer der App zugesteht

ChatGPTs Regeln urteilen nur, wenn der Aufrufer bestätigt, dass die Welt sauber ist: Zuhause bestätigt, Orte benannt,
Reisezeit machbar, keine Serien. `regeln.py` bestätigt nur, was es selbst geprüft hat; sonst heißt es „nicht gemessen“
mit Grund. Die App liest die Uhrzeit aus der Zeitzone des Ortes. Die erfundenen Orte bekommen darum im Eingang der App
eine feste Zone aus ihrem Versatz (`Etc/GMT…`); ChatGPTs Bewertung sieht die Rohdaten unverändert.

## Lauf (App b56f1d6e = main 4355a101 plus Tests, ChatGPT b61339ea, Referenz v1 8c688aa0)

42 Welten, 405 Fälle, fünf Swift-Läufe (31 s, dann je 5 s), zusammen 62 s im Container. Zweimal gerechnet: alle 465
Urteile gleich.

| Regel | bestanden | nicht gemessen | Fund |
|---|---|---|---|
| G3 | 18 | 0 | 0 |
| R-M4b (Uhr verschoben) | 132 | 0 | 0 |
| R-M6 | 33 | 9 | 0 |
| R-M7 | 19 | 22 | 1 |
| R-M8 (Abwandlungen) | 132 | 99 | 0 |

**Der eine Fund (R-M7, `rm-luecke3-ohne-benannt`):** zwei verschiedene weit entfernte Ziele, dazwischen drei ganze Tage
ohne Foto und kein Heimfoto. Die App macht zwei Reisen, E30-69 (2) sagt eine. Das ist derselbe Fall wie G2 Lücke 3 in
Teil 10: Die App trennt nach 72 Stunden, der Wortlaut zählt Kalendertage. Regelfrage für Fuchs, kein belegter
App-Fehler; kein Foto geht verloren.

## Nicht gemessen, mit Grund

- R-M7, 6 Fälle `ORT_AUF_OFFLINE_KARTE_BENANNT`: ChatGPTs „namenloser“ Ort liegt bei 30° N, 20° O. Die Offline-Karte der
  App kennt dort einen Bezirk, also legt die App zu Recht ein Ortsalbum an. ChatGPTs Fund steht im Bericht unter
  `chatgpt_findings`, zählt aber nicht.
- R-M7, 16 Fälle: ChatGPTs eigener Code misst dort nicht (gleiches Ziel mit kurzer Lücke, Welt nicht genau genug).
- R-M6, 9 Fälle: alles G3-Welten, deren Wahrheit Unentschiedenes mit Absicht offen lässt (Q1–Q7); ChatGPTs Regel
  braucht eine vollständige Einteilung.
- R-M8, 99 Fälle: 36× schiebt die Abwandlung (Reise weg, Heimfotos dazu) eine Lücke oder einen Abstand über eine
  Schwelle, dann sagt die Regel nichts voraus; 30× ist danach (oder schon in der Grundwelt) eine Strecke zwischen zwei
  Fotos in der Zeit nicht zu schaffen (ChatGPTs `verify_travel`); 22× ist nach Spiegeln oder Drehen ein Ort offen;
  11× „alles doppelt“: Doppelte sind keine eigenständigen Aufnahmen (E30-58 R2).
- G3: Alle 18 Welten bestehen alles Entschiedene. Unentschiedenes zählt der Bericht als unbekannt (Fragen Q1–Q7 in
  `g3/BERICHT.md`). Den Länderordner benennt die App offline nach den Koordinaten; die erfundenen Länder lassen sich
  dort nicht prüfen (6 Welten, `LAENDERORDNER_AUS_KOORDINATEN`).

## Beobachtung ohne Regelverstoß

Ein Zuhause nur mit Fotos tagsüber (12 und 17 Uhr) erkennt die App nicht als Zuhause, weil P1-10 mindestens fünf Abende
zwischen 18 und 7 Uhr verlangt. Sie legt dann „Häufiger Ort in …“ mit allen Heimfotos an. Das folgt der Regel; wie oft
es bei echten Mediatheken vorkommt, soll der YFCC-Lauf zählen.

## Nachrechnen

```sh
git fetch origin chatgpt/a148-vertrag-sollwerte-20261216 chatgpt/a137-kampagnen-port-20261215
mkdir -p /tmp/w && git archive b61339ea9b22200a4fbfd5be57e4c19368d40a8a kampagnen/referenz-v2 | tar -x -C /tmp/w
git archive 8c688aa02a31d3c6ca0f738a5493606a328cb2f5 kampagnen/linux/referenz-v1 | tar -x -C /tmp/w
# App-Checkout ohne lokale Änderungen mit WorldExportTests (App-PR #173), Swift 6.4.3 im PATH
python3 -I kampagnen/referenz-v2-swift/regeln.py --app <app> --chatgpt /tmp/w/kampagnen/referenz-v2 \
  --referenz /tmp/w/kampagnen/linux/referenz-v1 --out <neu> --teile 4
python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p 'test_regeln.py'
python3 -I kampagnen/referenz-v2-swift/g3/run_tests.py
```
