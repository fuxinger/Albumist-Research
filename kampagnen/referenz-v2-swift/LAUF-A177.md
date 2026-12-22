# Teil 13: Die fünf Vergleiche mit den neuen Regeln (A177)

Stand 22.12.2026, App `main` 3882334d (App-Code wie 3746b7b0), Referenz und Regeln: `../referenz-v2/REGELN-A177.md`. Nur
Linux, nur ausgedachte Daten, kein Tor. Auftrag: Fuchs, 22.12.2026, 16:06 deutscher Zeit: „Das wichtigste von chatgpt können
wir hier oder in einem anderen Strang übernehmen“.

## Ergebnis

| Vergleich | Umfang | Ergebnis |
|---|---|---|
| Grenzfälle (`grenzfaelle.py --vorschlaege`) | 31 Welten, 125 Prüfungen | keine Abweichung: 24 bestanden, 7 nicht messbar |
| Varianten (`r4_variants.py`) | 14 Profile, je 2 Startwerte (0–13 und 101–114) | keine Abweichung: 20 bestanden, 8 nicht messbar |
| eigene Alben (`alben.py`) | 6 Welten | alle bestanden |
| eigene Empfehlung bei gleichem Namen (`namen.py`, neu) | 5 Welten | 2 bestanden, **3 Abweichungen** (Punkt 16) |
| Anlegen und Rückgängig (`lebenszyklus.py`) | 211 Mediatheken, 155 im Vertrag, je 35 Prüfungen | 127 bestanden, **28 Abweichungen**, alle von einer Art (F-30) |
| späte Fotos (`spaetfotos.py`) | 411 Mediatheken, 84 im Vertrag | alle 84 bestanden |
| Inhalte (`inhalte.py`) | 411 Mediatheken auf 6 Wegen, 2.466 Wege | in 350 Mediatheken keine Abweichung, in **61 Mediatheken F-30**, auf allen sechs Wegen gleich. Der Inhalt selbst ist auf jedem Weg derselbe. Auf fünf Wegen bleiben die Stellvertreter wie im Dezember in 291 von 411 Mediatheken ungemessen |

„Nicht messbar“ bei den Grenzfällen: R10 ohne Antwort auf die Zuhause-Frage (Fuchs nennt keine Zahl), Welten mit
Nutzer-Aktionen (kein Vertrag für die Spur), Welten ohne festen Sollwert für die ganze Reise und die sehr großen Welten,
in denen einzelne Fotos auf der Uhr des Ortes auf einen anderen Tag fallen.

## Die Abweichungen

**1. Punkt 16 (E30-90; Feinheiten T3-F1, T3-F2, T3-F4 in E30-92) ist nicht in der App.** Regel: Ein gleichnamiges Album des
Nutzers wird nur ergänzt, wenn es schon ein Foto dieser Reise hält; sonst entsteht ein neues Album mit den Tagen im Namen.
Die App empfiehlt „ergänzen“ auch, wenn das Album leer ist (`empty`), nur fremde Fotos hält (`collision`) oder in einem
anderen Ordner liegt und nur fremde Fotos hält (`nested`). Hält es ein Foto der Reise oder alle, stimmt die Empfehlung.
Ursache: `AlbumMatcher` folgt noch „Gleicher Name gewinnt“ vom 16.11. In „Dein Startpaket“ landet keiner der drei Fälle
(`isSafeToAcceptUnseen` ist falsch); es betrifft die Empfehlung, die der Nutzer beim Vorschlag sieht.

**2. F-30 (E30-91) ist nicht in der App (bekannt, A175).** Regel: Aus zwei Reisen in dieselbe Stadt wird das Stadt-Album ein
Zusatz bei den Reisen, kein offener Vorschlag, nicht im Startpaket. In 28 von 155 Mediatheken steht es in der Auswahl:

- 21, in denen beide Reisen ganz in der Stadt waren: 12, 14, 16, 42, 66, 67, 76, 94, 98, 100, 115, 126, 127, 128, 129, 139,
  145, 149, 185, 189, 199. Beispiel 12: Album „München“ mit 89 Fotos neben „München, November–Dezember 2025“ (44) und
  „München, April–Mai 2025“ (45).
- 7, in denen mindestens eine der beiden Reisen nur zum Teil dort war: 3, 51, 55, 79, 141, 159, 230. Beispiel 3: „Malcesine“
  mit 75 Fotos aus „Malcesine, März 2025“ (57 von 57) und „Italien & Griechenland, Februar 2024“ (18 von 30). Ob F-30 auch
  das meint, sagt der Wortlaut nicht ausdrücklich.
- Dazu 4 mit drei Reisen (93, 125, 146, 158): nur gezählt, die Frage liegt bei Fuchs.

Der Vergleich „Inhalte“ bestätigt es unabhängig über 411 Mediatheken: 61 mit einem offenen Stadt-Album aus genau zwei Reisen,
darunter dieselben 28. In 51 waren beide Reisen ganz in der Stadt, in 10 (die sieben oben und 299, 329, 371) mindestens eine nur
zum Teil; 7 mit drei Reisen sind nur gezählt. Dazu stehen 90 **Regions**-Alben aus zwei Reisen offen (zum Beispiel
„Katalonien“ in 14). Der Wortlaut sagt „dieselbe Stadt“, darum ohne Urteil.

## Was vorher blind war

- **Inhalte maß seit dem 18.12. nichts mehr.** Ein Umbau im App-Test (App-PR #182: der Test-Geocoder ist jetzt eine
  Vorgabe) ließ den Beleg `same_controlled_geocoder` in allen Wegen falsch werden; das Programm meldete ehrlich
  „ungemessen“, es sah nur niemand hin. `inhalte.py` erkennt jetzt beide Schreibweisen.
- **„Nichts gemessen“ galt bei den späten Fotos als bestanden.** `spaetfotos.py` gab bei null passenden Mediatheken Erfolg
  zurück. Jetzt muss in jedem der drei Programme mindestens eine bestehen (`lebenszyklus.bestanden`).
- **Die Grenzfälle maßen keine Alben.** Der Export kennt nur die Erkennung. `--vorschlaege` schickt dieselben Welten durch die
  ganze Analyse (`WorldExportTests`); erst damit messen R4, R5, R7 und die Grenze von 5 Aufnahmen.
- **Punkt 16 kam nirgends vor.** In allen 155 Mediatheken hatte kein gewählter Vorschlag ein gleichnamiges Album (`witnessed.same_name` 0), und
  in den Album-Welten wählt der Satz selbst. Darum `namen.py` mit eigenem Export (`namen-export.patch`, nicht im App-Repo).
- **F-30 lief bei den Inhalten aus zwei Gründen leer.** Die Prüfung sah nur Alben an, die die App selbst `made_of_trips` nennt,
  und sie kannte die Schreibweise des Exports nicht (`{"placeCollection":{"_0":4}}` statt `placeCollection(locality)`). Der erste
  volle Lauf meldete darum 0 Funde; aufgefallen ist es, weil der Lebenszyklus für dieselben Mediatheken 28 nannte. Jetzt
  entscheiden die Fotos, wie im Wortlaut („aus zwei Reisen in dieselbe Stadt“), und eine unbekannte Schreibweise gilt als
  ungemessen. Das ist die einzige Änderung an der Referenz, die nach dem Blick auf die App kam. Die Beobachtungen des Laufs
  blieben gleich, nur der Vergleich lief neu (`neu_vergleichen.py`, 30 Sekunden statt 33 Minuten).

## Gegenprobe: zwölf eingepflanzte Fehler

Schaltbar über `ALBUMIST_PROBE` (`laeufe/2026-12-22-a177/gegenprobe.patch`), nur in einem Wegwerf-Klon ohne Verbindung zu
GitHub, nie im App-Repo: Die Programme verlangen einen festen Stand, darum gab es dort einen lokalen Commit. Ohne Schalter
liefert dieselbe App dieselben Ergebnisse wie `main`. F-30 steht auch
ohne Fehler in 3 der 10 Mediatheken der Inhalte und zählt unten nicht mit.

| Vergleich | Fehler | Ergebnis |
|---|---|---|
| Grenzfälle | Fotos am Heimatflughafen gehören nicht zur Reise (R4) | gefunden: `home-airport` |
| Grenzfälle | Reise-Album erst ab 6 Aufnahmen (R2) | gefunden in 10 Welten, darunter `five` |
| Grenzfälle | zugeschickte Fotos von zu Hause kommen ins Reise-Album (R5) | gefunden: `multi-target`, `home-evening` |
| Grenzfälle | ein Abend zu Hause teilt eine Reise | gefunden: `home-evening` |
| eigene Alben | das letzte Foto fehlt beim Anlegen | gefunden in 5 von 6 (in `complete` gibt es nichts hinzuzufügen) |
| eigene Alben | neues Album landet oben statt im gewählten Ordner | gefunden in allen 3 Welten mit neuem Album |
| gleicher Name | es wird immer ein neues Album empfohlen | gefunden: `partial` |
| Anlegen und Rückgängig | Rückgängig lässt leere Ordner stehen | gefunden in 4 von 6; die anderen 2 legen keinen Ordner an |
| Anlegen und Rückgängig | das letzte Foto fehlt beim Anlegen | gefunden in 6 von 6 |
| späte Fotos | die Reise bekommt eine neue Kennung | gefunden in 6 von 6 |
| späte Fotos | statt „ergänzen“ wird ein neues Album empfohlen | gefunden in 6 von 6 |
| Inhalte | gelöschte Fotos bleiben in der Analyse | gefunden in 10 von 10 |
| Inhalte | ein Lauf ohne Änderung vergisst die Alben | gefunden in 9 von 10 (in der zehnten gibt es keine Zuordnung) |
| Inhalte | Ortszeit aus der Zone des iPhones | gefunden in 6 von 10 |

Zwei Fehler stehen in zwei Zeilen, weil sie zwei Vergleiche treffen.

## Grenzen

- Ganz blind war die Anpassung nicht: Notizen anderer Stränge im Projektgedächtnis nennen Einzelheiten der App und
  erschienen beim Arbeiten von selbst. Kein App-Code, kein Test und kein Befund wurde vor dem Commit 6b8597b gelesen.
- Paket 3 der App (Z388, Z389, E30-110 Punkt 3) ist in diesem Stand noch nicht enthalten.
- Der Zeitraum im Namen eines neuen Albums wird nur an der Form geprüft; die genauen Tage prüfen die Sollwerte T3 der App.

## Nachrechnen

Befehle wie in `README.md` und `ALBEN.md`, dazu:

```sh
python3 grenzfaelle.py … --vorschlaege
# nur der Vergleicher geändert: fertigen Lauf von inhalte.py ohne Swift neu vergleichen
python3 neu_vergleichen.py --lauf <fertig> --out <neu> --vergleich ../referenz-v2 --comparison-commit <SHA>
# eigene Empfehlung: Wegwerf-Checkout der App, git apply namen-export.patch, dort committen (nie pushen), bauen, dann
python3 namen.py --app <checkout> --chatgpt ../referenz-v2 --referenz ../referenz-v2/v1 --out <neu>
```

Dauer allein auf 4 Kernen: Grenzfälle 25 s, eigene Alben 16 s, Inhalte 33 Minuten; Lebenszyklus 16 und späte Fotos 23 Minuten,
beide nebeneinander gerechnet. Dazu einmal der Bau der App (14 Minuten). Belege in `laeufe/2026-12-22-a177/`; die Rohausgaben
(alle Fotos und Vorschläge je Mediathek) liegen nicht im Repo, weil sie aus App-Stand und Startwert neu entstehen.
