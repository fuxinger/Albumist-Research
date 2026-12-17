# Teil 10: ChatGPTs Testwelten durch die ganze App (A148, Fable-Testplan B3)

Stand 17.12.2026, Test-Strang (Claude). Kein Tor, keine Kosten, nur synthetische Daten. Eigene Datei statt eines
Abschnitts in `README.md`, damit nichts mit dem offenen PR #31 (Teil 7–9) zusammenstößt.

## Was hier liegt

- `welten.py`: der Harness. Er prüft die Pins von ChatGPTs Generatoren (dieselben wie `run_witness_bundle.py`, Profil
  full), baut jede Welt mit ChatGPTs eigenem Code, gibt der App nur die Mediathek ohne `truth` und `provenance`, lässt
  `WorldExportTests` im App-Repo rechnen (App-PR #173) und vergleicht mit ChatGPTs Sollwerten.
- `test_welten.py`: 12 Tests, jeder Vergleich mit grünem und rotem Fall, dazu Eingabe ohne Wahrheit, Modus-Zuordnung
  des Vertrags und Pins.
- `laeufe/2026-12-17-welten/`: Lauf 1 (Eingabe, Beobachtungen, Logs, `bericht.json`, `bericht.md`).

## Welten und Vergleiche

Jede Welt läuft zweimal: `auto` (die App findet das Zuhause selbst) und `zuhause` (der Nutzer hat es bestätigt, wie
nach der Zuhause-Frage A154; Ort des ersten bestätigten Heimfotos, bei G2 ohne Heimfoto ChatGPTs Heimort `s-home`).

| Familie | Welten | Sollwert (ChatGPT) | Vergleich im Harness |
|---|---|---|---|
| G1 | unnamed, distinct-named | `compare`: eigene Reisevorschläge = Reisen, kein Stadtalbum mit Reisefotos (nur unnamed) | Reisevorschläge und Stadtalben der App |
| G2 | Lücke 0–4 Tage × ohne Heimfoto, Heimfoto möglich, unmöglich, von anderer Person | `expected_grouping`: eine Reise, wenn Lücke ≤ 3 und kein eigenes Heimfoto | Kernreisen und Reisevorschläge auf den Reisefotos |
| G4 Jahre | within, outside, eight-years | `expected`: Reisen, Routine, Rückfrage, Reisefotos | Kernreisen, Heimfotos, gezeigte Rückfragen |
| G4 Wohnort | temporary-364, -366, move | keiner (ChatGPT: zeitlicher Wohnort in v1 nicht abbildbar) | nur beschrieben |
| G7 | sieben Metadaten-Fälle | `compare` gegen die Ausgangswelt | Kernreisen beider Welten, Inventar, optionale Fotos |
| G10 Uhr | Zeitumstellung Frühling, Herbst | Wanduhr-Tage der Ereignisse | Tage der App = Wanduhr, Reise = Wahrheit |
| G10 selten | Zuhause alle 14 oder 30 Tage, 2 oder 3 Blöcke | Wahrheit (Reisen, Heimfotos) | Kernreisen und Heimfotos |
| G10 Grenze | Punkt an der Grenze, Name bekannt oder nicht, beide Reihenfolgen | `verify_pair` | beide Reihenfolgen geben dasselbe Ergebnis |

Für jede Welt zusätzlich ChatGPTs Vertrag v2 (`contract_v2.compare`, darin Referenz v1), aber nur im passenden Modus:
Die Referenz nimmt `confirmed_home_assets` als bestätigtes Zuhause, also `zuhause`, wenn die Welt solche Fotos hat, sonst
`auto`. Vor jedem Vergleich prüft der Harness die Rahmenbedingungen: Commit, Uhr, Lauf vollständig und nicht pausiert,
keine offenen Ortsnamen, Inventar vollständig, jede Antwort des Ortsdienstes gleich dem Namen in der Mediathek, die Tage
der App gleich den Tagen der Mediathek. Verletzt eine, misst der Vergleich nichts (UNMEASURED).

## Lauf 1 (App 13c70eeb = App-Code main af9d74c1, ChatGPT b61339ea, Referenz v1 8c688aa0)

44 Welten, 91 Fälle, Bau 71 s, Export 19 s; ein zweiter Lauf gab dieselben 91 Zeilen. Alle Rahmenbedingungen in allen
Fällen erfüllt. Vertrag v2: 44 anwendbare Fälle, 0 Funde (Status nur „unvollständig“ wegen der angesagten Lücken des
Exports, wie bei A137).

| Familie | zuhause | auto |
|---|---|---|
| G1 unnamed | PASS | PASS |
| G2 (gemessen: Lücke 0–3 ohne eigenes Heimfoto) | 6 PASS, 2 FINDING (Lücke 3) | 6 PASS, 2 FINDING (Lücke 3) |
| G4 Jahre | 3/3 PASS, Rückfrage genau bei „within“ | 3/3 PASS |
| G7 | 7/7 PASS | 7/7 PASS |
| G10 Uhr | 2/2 PASS | Frühling PASS, Herbst FINDING (kein Zuhause gefunden) |
| G10 selten | 4/4 PASS | 1 PASS, 3 FINDING (Urlaubsort = Zuhause) |
| G10 Grenze | 2/2 gleich | 2/2 gleich |

Die Tage der App stimmten in allen 91 Fällen mit der Wanduhr überein, auch über beide Zeitumstellungen.

## Einordnung der Funde

1. **G2, drei leere Tage zwischen zwei weit entfernten Zielen.** Die App trennt, sobald zwischen zwei Fotos mehr als
   72 Stunden liegen (`TripDetector.maxGap`). E30-69 (2) sagt: „Zwei weit entfernte Ziele bleiben wie heute eine Reise,
   solange höchstens drei Tage ohne Foto dazwischen liegen und nichts zeigt, dass man zu Hause war.“ In der Welt liegen
   drei ganze Kalendertage ohne Foto dazwischen, aber 91 Stunden zwischen letztem und nächstem Foto: Die App macht zwei
   Reisen, der Wortlaut sagt eine. Bei 0–2 leeren Tagen stimmt alles; Fuchs' Beispiel von damals (zwei Tage ohne Foto)
   ist eine Reise. Es geht nur um die Grenze: Kalendertage oder Stunden. Kein Foto geht verloren, trennen und anpassen
   kann der Nutzer selbst. Das ist eine Regelfrage für Fuchs (E30-68), kein belegter App-Fehler.
2. **Seltenes Zuhause ohne Bestätigung (G10 selten, G10 Uhr Herbst, nur `auto`).** Mit wenigen Heimfotos hält die App
   den Urlaubsort für das Zuhause oder findet keins. Das ist dieselbe Klasse wie die drei Grenzfälle aus Teil 5
   (sparse-home, home-14, home-30), zu denen Fuchs' Frage noch offen ist. Neu seit A154: Die App fragt nach der ersten
   Analyse „Ist das dein Zuhause?“, bis der Nutzer antwortet; mit bestätigtem Zuhause bestehen alle diese Welten.

Nicht gemessen: G1 distinct-named, G2 mit eigenem Heimfoto oder Lücke 4 und G4 Wohnort, weil ChatGPT dort keinen
Sollwert festgelegt hat; G5 und G6 brauchen Abläufe mit Antworten, Anlegen und Rückgängig (nächster Schritt); G3, G8
und G9 hat ChatGPT nicht gebaut.

## Nachrechnen

```sh
git fetch origin chatgpt/a148-vertrag-sollwerte-20261216 chatgpt/a137-kampagnen-port-20261215
mkdir -p /tmp/w && git archive b61339ea9b22200a4fbfd5be57e4c19368d40a8a kampagnen/referenz-v2 | tar -x -C /tmp/w
git archive 8c688aa02a31d3c6ca0f738a5493606a328cb2f5 kampagnen/linux/referenz-v1 | tar -x -C /tmp/w
# App-Checkout ohne lokale Änderungen mit WorldExportTests (App-PR #173), Swift 6.4.3 im PATH
python3 -I kampagnen/referenz-v2-swift/welten.py --app <app> --chatgpt /tmp/w/kampagnen/referenz-v2 \
  --referenz /tmp/w/kampagnen/linux/referenz-v1 --chatgpt-commit b61339ea9b22200a4fbfd5be57e4c19368d40a8a --out <neu>
python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p 'test_welten.py'
```

`--teile N` rechnet die Fälle in N Teilen parallel (App ab PR #173 @b56f1d6e, `ALBUMIST_WORLDS_SHARDS`). Gegenprobe
17.12.2026 auf App b56f1d6e (= main 4355a101 plus Tests) mit vier Teilen: dieselben 91 Zeilen wie Lauf 1, Export 8,7 s
statt 19,1 s.

Teil 11 (ChatGPTs Regeln R-M4b, R-M6, R-M7, R-M8 und die G3-Welten gegen die App): `REGELN.md`.
Teil 12 (eigene Alben und Ordner des Nutzers, G6): `ALBEN.md`.
Teil 13 (Umzug, bestätigt, G5): `ZUHAUSE.md`. G9 (Neustart, begrenzter Zugriff, volle Platte) prüfen die Zufallstests im
App-Repo selbst (`LibraryPropertyTests+Disturbances`).
Teil 14 (ChatGPTs Generator A141 r3 mit Serien und Zeitzonen durch die App, B3): `A141.md`.
