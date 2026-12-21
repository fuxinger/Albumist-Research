# G3 „Alles liegt am selben Punkt“ – Testwelten mit unabhängigem Sollwert

Stand 17.12.2026. Unter-Agent, nur `/tmp/g3-agent/`, kein Git, kein Swift, kein Netz. Nur ausgedachte Daten
(`data_class=synthetic`, Orte `s-…`). Sollwerte nur aus Fuchs' Regeln (`docs/DECISIONS.md`), dem Fable-Bericht
(`sortly-review/a148-fable/regel-luecken-r1.md`) und ChatGPTs Formaten (`/tmp/t1/v1`, `/tmp/t1/v2`). Nichts unter
`Sources/` oder `Tests/` und keine Swift-Datei gelesen.

## Dateien

- `generator_g3_spread.py`: `build(app_commit, variante) -> (rohbytes, beiwerk)`, `check_world`, `verify`, `compare`.
- `test_generator_g3_spread.py`: 33 Tests (Welten, Zuordnung, Reisezeit, Abstände, Länder, v1-Abgleich, Vergleich,
  falsche Wahrheit).
- `run_tests.py`: Starter für `python -I` (siehe Befund B1).

Ausführen (im Research-Klon; `run_tests.py` packt ChatGPTs gepinnten Code per `git archive` aus und prüft die Pins wie
`regeln.py`): `python3 -I kampagnen/referenz-v2-swift/g3/run_tests.py`, ebenso mit
`uv run --no-project --python 3.9 python -I …`. Der Agent rechnete in `/tmp/g3-agent` mit ausgepackten Kopien.
Ergebnis: **33/33 grün auf Python 3.13.18 (2,6 s) und 3.9.25 (2,8 s).** Alle 18 Welten bauen und prüfen: 0,27 s,
zusammen 784.779 Bytes.

## Aufbau (wie die Vorbilder G1, G4, G10)

- **Rohbytes**: kanonisches `a137-library/1`, lädt mit `reference.load` (v1). Zuhause `s-c-home` in `s-land1`, alle
  Heimfotos des Besitzers bestätigt (`confirmed_home_assets`), Einstellungen: Reisen und Städte an, Monate aus.
- **Beiwerk** (`a148-g3-spread/1`): Ortsregister (Koordinaten, Stadt, Land, Zeitzone, Abstand zu Hause, Abstandsband),
  je Aufnahme ein Ereignis (wer: `s-owner` oder `s-partner`, physischer Ort, Land, Aufenthalt, Ortszeit, UTC),
  Aufenthalte mit Mitgliedern, fotofreien Tagen und Orten, Gruppen, Sollwerte, zitierte Regeln, offene Fragen.
- **v1-Wahrheit trägt nur Entschiedenes**: Episoden nur für Reisen, deren Grenzen eine Regel festlegt; Pendeltage als
  `everyday`-Episoden. Unentschiedene Gruppen (Ausflüge am Rand, Tagesausflüge, Flughafen nahe zu Hause, geteilte
  Heimfotos, Lücke von 4 Tagen) stehen nur im Beiwerk, damit der v1-Vergleich nichts behauptet, was nicht beschlossen
  ist. Test `test_v1_projection_never_claims_more_than_g3` prüft das für jede Welt gegen `reference.reference`.
- **Ziel einer Reise mit mehreren Orten**: Stadt `null`, Land nur, wenn alle Fotos in einem Land liegen; Koordinaten
  des Orts mit den meisten Fotos nur als Markierung. So wird kein einzelner Ort für eine Rundreise vorgetäuscht.
- **`check_world`** prüft ohne Neubau: jedes Foto genau einmal zugeordnet, Ort und Zeit je Foto, Abstände und Bänder
  aus den Koordinaten, Zeitzone je Land, fotofreie Tage, Reise ohne Unterbrechung durch andere Aufenthalte,
  Reisezeit je Person (`generator_r4_checks.verify_travel`, 30 Minuten Puffer), v1-Projektion, und dass **jede
  Soll-Aussage die Bedingung ihrer Regel erfüllt** (eine Reise: höchstens 3 fotofreie Tage und kein erreichbares
  Heimfoto; getrennt: ein ganzer Heimtag mit möglichem Hin- und Rückweg; kein Reisealbum für Pendeln: mindestens drei
  getrennte Tagesbesuche am selben benannten Ort binnen 365 Tagen; Land entschieden nur bei einem Land).
  `verify` = `check_world` + strenger Neubau. `compare` vergleicht beobachtete Reise-Vorschläge (Mitgliederlisten),
  optional Städte-Alben und Länderordner; ohne belegten Kontext `UNMEASURED`, Unentschiedenes nie als Fund.
- **Abstandsbänder (Testdesign, keine Produktgrenze)**: `home` < 1 km, `near` < 25, `edge-30km` 25–35 (um die
  30-km-Grenze, die Fable aus dem App-Code nennt), `region` < 300, `far` ab 300 km (DECISIONS Z. 67 „weit von zu Hause“).

## Varianten

Alle Welten: Zuhause bestätigt (Vorbedingung `home_confirmed_since_first_photo`, E30-74, DECISIONS Z. 191);
Heimfotos des Besitzers in keiner Reise (E30-74 und Fable F3, Bericht Z. 60–63; in v1 `trip_forbidden`).
„R1-Rückfrage“ (Bist du hier öfter?) ist überall unbekannt (E30-58 nennt nur, wann vier Aufenthalte reichen).

| Variante | Welt | Sollwert | Regel |
|---|---|---|---|
| `work-22km` | 302 Fotos: 242 Heim, 60 Arbeit (22 km, `near`) an 30 Pendeltagen, morgens und abends zu Hause | Arbeitsfotos in keinem Reise-Vorschlag. Ortsalbum, Rückfrage: unbekannt (Q1, Q7) | E30-50 (Z. 167): drei kurze Reisen an denselben Ort binnen 365 Tagen → Ortsalbum statt Reisen; gilt der Ort als zu Hause, ist es ohnehin Alltag |
| `work-55km` | wie oben, Arbeit 55 km (`region`) | wie oben | wie oben |
| `outing-29km` | 138 Fotos, ein Ausflug, 12 Fotos, 29 km, Heimfotos am selben Morgen und Abend | Entweder kein Reise-Vorschlag oder genau einer mit allen 12 Fotos und keinem Heimfoto; ob Reise: unbekannt (Q1). Kein Städte-Album für den Ausflugsort | E30-50 „seltenere kurze Reisen bleiben eigene Reisen“, E30-58 R2 (Z. 175); E30-23 (Z. 141, nur bei mehreren Besuchen) |
| `outing-31km` | wie oben, 31 km | wie oben | wie oben |
| `daytrips-80-148km` | 152 Fotos, Tagesausflüge 80 km (10.2.) und 148 km (16.3.), je 12 Fotos | je alles oder nichts; nie im selben Vorschlag; Reise oder nicht: unbekannt (Q1); keine Städte-Alben | E30-50, E30-58 R2; Trennung DECISIONS Z. 67 (ganzer Heimtag dazwischen) und E30-69 (2) (Z. 186) |
| `roundtrip-two-countries` | 192 Fotos; Rundreise 10 Tage: Stop A 24 und B 24 Fotos (`s-land2`, 160 km auseinander), C 32 Fotos (`s-land3`, 180 km weiter) | genau ein Reise-Vorschlag mit genau den 80 Fotos; Länderordner unbekannt (Kandidat „meiste Fotos“ `s-land2`, Q2); keine Städte-Alben für A, B, C | E30-69 (2): keine fotofreien Tage, kein Heimfoto → eine Reise; E30-52/53 (Z. 169/170); E30-23 |
| `airport-legs` | 171 Fotos; 7 Tage 700 km weg; 2 Fotos am Flughafen 24 km von zu Hause auf Hin- und Rückweg, Flughafen am Ziel (18 km vom Ziel) | ein Reise-Vorschlag mit genau den 49 Zielfotos (inkl. Zielflughafen); die 4 Fotos am Heimflughafen: dabei oder nicht unbekannt (Q4), aber nie in einem anderen Vorschlag; Ordner `s-land2`, solange die Reise nur Fotos in `s-land2` hat (sonst unbekannt) | E30-69 (2), E30-52/53; unter 5 Aufnahmen kein eigenes Album: E30-58 R2; Ordner E30-23 |
| `daytrip-from-vacation` | 181 Fotos; 8 Tage Urlaubsort (900 km), am 4. Tag Ausflug 110 km weit (8 Fotos), abends zurück | ein Reise-Vorschlag mit allen 67 Fotos, Ordner `s-land2`; keine Städte-Alben | E30-69 (2), E30-52/53, E30-23 |
| `long-14d` | 192 Fotos; 14 Tage, 1.500 km, `s-land4` (Zeitzone UTC+0), täglich 6 Fotos | ein Reise-Vorschlag mit genau 84 Fotos, Ordner `s-land4`, kein Städte-Album | E30-52/53, E30-69 (2) (keine Lücke), E30-23 |
| `long-21d` | 226 Fotos; 21 Tage, 126 Reisefotos | wie oben mit 126 Fotos | wie oben |
| `gap-1`, `gap-2`, `gap-3` | 162/162/160 Fotos; 3 Tage Foto, 1/2/3 Tage ohne Foto, 3 Tage Foto, gleicher Ort 1.100 km weg, kein Heimfoto dazwischen | ein Reise-Vorschlag mit genau 48 Fotos, Ordner `s-land2`, kein Städte-Album | E30-69 (2) und Fable P2 (Bericht Z. 251–257); siehe Befund B6 |
| `gap-4` | 160 Fotos, 4 Tage ohne Foto | jeder Teil (24 Fotos) ganz in einem Vorschlag, nichts Fremdes darin; eine oder zwei Reisen: unbekannt (Q3) | E30-52/53, E30-58 R2; E30-69 (2) entscheidet nur bis 3 Tage |
| `shared-home-same-day` | 172 Fotos; 7 Tage 700 km weg; am 4. Tag schickt `s-partner` 2 Heimfotos (13:00, 18:00) zwischen Reisefotos (12:00, 15:00) | ein Reise-Vorschlag mit genau den 54 Reisefotos; die 2 geteilten Fotos: dabei oder nicht unbekannt (Q5), nie anderswo; „Warst du dabei?“ unbekannt (A156) | DECISIONS Z. 67 (Heimweg in 1 h unmöglich → teilt nicht), E30-76 (Z. 193: bleibt Reise-Vorschlag) |
| `shared-home-full-day` | 167 Fotos; wie oben, aber der Besitzer macht am 4. Tag kein Foto, `s-partner` schickt 3 Heimfotos 10–19 Uhr | **zwei** Reise-Vorschläge (je 24 Fotos), nie zusammen; geteilte Fotos unbekannt (Q5); physisch war es eine Reise (Q6) | DECISIONS Z. 67, dritte Prüfung: „Rom am Freitag und Sonntag, drei Fotos zu Hause am Samstag 10–19 Uhr sind wieder zwei Reisen“ |
| `border-majority` | 157 Fotos; 6 Tage am Grenzsee: 33 Fotos `s-land2`, ein Nachmittag 8 Fotos 14 km weiter in `s-land3` (andere Zeitzone) | ein Reise-Vorschlag mit genau 41 Fotos; Ordner unbekannt (Kandidat `s-land2`, Q2); keine Städte-Alben | E30-69 (2), E30-52/53, E30-23 |
| `border-tie` | 152 Fotos; 18 Fotos `s-land2`, 18 Fotos `s-land3` | wie oben, Kandidat: keiner (Gleichstand, Q2) | wie oben |

## Offene Fragen an Fuchs

- **Q1 (Umkreis):** Ab welcher Entfernung von zu Hause ist ein Ausflug oder Tagesausflug eine eigene Reise? Die Welten
  haben 29, 31, 80 und 148 km; die 30 km stehen nur im App-Code, nicht in einer Entscheidung.
- **Q2 (Länderordner):** In welchen Länderordner kommt eine Reise mit Fotos in zwei Ländern (Rundreise, Grenzsee):
  das Land mit den meisten Fotos? Und welches bei Gleichstand?
- **Q3 (vier fotofreie Tage):** Ist ein Urlaub am selben Ort mit vier Tagen ohne Foto in der Mitte (kein Foto von zu
  Hause) eine Reise oder zwei? E30-69 legt nur bis drei Tage fest.
- **Q4 (Flughafen):** Gehören Fotos am Flughafen nahe zu Hause (24 km) auf Hin- und Rückweg ins Reise-Album?
- **Q5 (geteilte Heimfotos):** Gehören zugeschickte oder geteilte Fotos von zu Hause, die während der Reise
  entstanden, ins Reise-Album? DECISIONS Z. 67 sagt nur, wann sie die Reise beenden.
- **Q6 (ganzer Tag geteilter Heimfotos):** Ein ganzer Tag mit zugeschickten Heimfotos mitten im Urlaub teilt die Reise
  heute in zwei (DECISIONS Z. 67, dritte Prüfung), obwohl man nie zu Hause war. Bleibt das so, auch mit „Warst du
  dabei?“ (E30-76, A156)?
- **Q7 (Pendeln):** Soll bei täglichem Pendeln zur Arbeit „Bist du hier öfter?“ kommen, oder reicht das Ortsalbum nach
  E30-50? R1 (E30-58) lässt „die übrigen Bedingungen“ offen.

Dazu (keine Frage an Fuchs, für den Harness): Der Schalter „Tagesausflüge“ und seine Werkseinstellung stehen in keiner
Entscheidung; die Ausflugs-Welten verlangen ihn als belegte Vorbedingung (`day_trips_enabled`).

## Befunde (laufend)

- **B1 (Werkzeug):** `PYTHONPATH=… python3 -I -m unittest …` findet keine Module: `-I` ignoriert `PYTHONPATH` und den
  Ordner des Skripts. Deshalb `run_tests.py`, das die drei Pfade selbst setzt. Gilt auch für ChatGPTs Testbefehle,
  falls sie mit `-I` laufen sollen.
- **B2 (v1 kann nicht alles sagen):** v1 verlangt getrennte Episoden in getrennten Reisen und eine Episode in einer
  Reise. „Jeder Teil in einer Reise, Zusammenlegen offen“ (gap-4) lässt sich nicht ausdrücken → dort keine v1-Episode,
  Sollwert nur im Beiwerk. In `shared-home-full-day` meldet die v1-Referenz `R3_TRIP_SEPARATION_NOT_OBSERVED`, weil das
  trennende Heimfoto von `s-partner` stammt und nicht in `home_assets` steht; das ist nur ein Unbekannt, kein Widerspruch.
- **B3 (Wahrheit gegen Regel):** In `shared-home-full-day` war der Besitzer physisch nie zu Hause; die Regel
  (DECISIONS Z. 67) verlangt trotzdem zwei Reisen. Der Sollwert folgt der Regel, das Beiwerk führt beides (Q6).
- **B4:** Die 30-km-Grenze und der Schalter „Tagesausflüge“ stehen in keiner Entscheidung; Fable nennt die 30 km aus dem
  Code. Darum sind alle Ausflüge und Tagesausflüge „alles oder nichts“ plus unbekannt, nicht „ist eine Reise“.
- **B5:** „Ordner des Landes mit den meisten Fotos“ (Fable G3) beschreibt die App, nicht eine Entscheidung; E30-23
  regelt nur Reisen in einem Land. Darum ist der Ordner bei zwei Ländern unbekannt, der Kandidat steht daneben.
- **B6 (eigener Schluss, umkehrbar):** E30-69 (2) spricht wörtlich von zwei weit entfernten Zielen. Für gap-1 bis gap-3
  (gleiches Ziel vor und nach der Lücke) schließe ich: Wenn schon zwei verschiedene Ziele mit bis zu drei fotofreien
  Tagen eine Reise bleiben, dann erst recht dasselbe Ziel. Fable P2 beschreibt die heutige Regel genauso allgemein.
- **B7:** DECISIONS Z. 67 ist ein Prüfbefund (P1-14, 18.11.2026), keine E-Nummer; nach Auftrag zählt `DECISIONS.md` als
  Regelquelle. Das Reisezeit-Modell (900 km/h plus 30 Minuten, über Land 250 km/h) steht dort wörtlich und ist dasselbe
  wie `contract_policy.minimum_hours`.
- **B8 (Abdeckung für andere Regeln):** Die Welten haben drei Zeitzonen (UTC+1, +2, 0) und Grenzorte; nützlich für F10
  (Uhr des Geräts egal) und F4 b/c (genau eine Reise je Vorschlag). Keine Sommerzeit, keine Serien, Videos oder Fotos
  ohne Ort (das ist G7 und G10).
- **B9 (Quellen-Hygiene):** Eine breite Suche in `docs/` zeigte nebenbei Zeilen aus `TEST_PLAN.md` und
  `ALBUM_MATCHING.md` (dort steht „Umkreis (30 km)“). Sie beschreiben die App und wurden **nicht** als Sollwert benutzt.

## Selbst entschieden (umkehrbar)

v1-Projektion nur mit Entschiedenem; Pendeltage als `everyday`-Episoden; Ziel einer Mehr-Orte-Reise ohne Stadt; die
Abstandsbänder; Sollwert in `shared-home-full-day` folgt Z. 67; Schluss B6; `run_tests.py` statt `PYTHONPATH`.

## Nicht gemacht

Kein Swift-Port, kein Swift-Export, kein Lauf gegen die App; die Vorbedingungen (Zuhause bestätigt seit dem ersten
Foto, Schalter Tagesausflüge, Standard-Länderordner, vollständige Vorschlagsliste) muss der Harness belegen.
`docs/KNOWN_LIMITATIONS.md` nicht gelesen. Keine Varianten über mehrere Jahre, keine Rückfragen-Antworten.
