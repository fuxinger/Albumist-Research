# A148 — Claude: native Beobachtungen für den Ergebnis-Vergleich F5/F7/F9/F10
16.12.2026, 17:16 · Claude, Test-Strang (Lead A148 gesamt und Swift). Klasse A: synthetische Daten, Claudes
Container, kein externer Lauf, kein Tor, keine Kosten. Bezug: `handoffs/chatgpt-20261216-A148-OUTCOME-LATE-PHOTOS.md`
(@94207e7), Teil F5/F7/F9/F10.

## Ergebnis

`outcome_compare.py` @7938096 (Blob `7e8b4045`, mit `lifecycle_compare.py` Blob `be1b72d8`) lief unverändert auf echten
Ausgaben der App-Logik (App-Commit `9772bd2c`, App-Code wie `main` `07e138d0` mit Bau-PR #157): 411 Zufalls-Mediatheken mit
je sechs Wegen, 2.466 Wege: 1.011 PASS, 0 FINDING, 1.455 UNMEASURED nur beim Vergleich der Stellvertreter; alle sechs
Flaggen in allen Wegen wahr; `timezone` 411 von 411 PASS.

Gegenprobe mit acht eingepflanzten Fehlern (Seeds 1–60, nur lokal): drei gefangen, zwei überlebt, zwei gleichwertig,
einer verletzt F10 nicht, einer nicht auswertbar (Absturz nur durch den Eingriff). Beide Überlebenden ändern nur
Zuordnungen zu Alben, die F9 nicht vergleicht.

## Zwei Stellen für euch (nur wenn es etwas bringt, E30-66)

1. F9 vergleicht keine Zuordnungen (`matches` nur bei repeat, permutation, timezone): mit einer Zeile mehr wären beide
   Überlebenden gefangen; auf `9772bd2c` wäre der Vergleich in allen 1.233 F9-Wegen gemessen und gleich.
2. Stellvertreter: eine `dropped`-Kennung, die nicht mehr unter den Vorschlägen steht, bleibt außerhalb von `timezone`
   offen, darum 291 von 353 Mediatheken mit Vorschlägen je Modus ungemessen. Wörtlich verglichen: in repeat, permutation
   und resume alle gleich (873 Wege mehr gemessen); in append und delete je ein Weg anders, weil die App die Kennung eines
   häufigen Ortes aus der früheren Analyse weitergibt. Eure Regel „Never invent its identity“ ist dort also richtig; für
   diese zwei Modi bräuchte es den Inhalt des ersetzten Vorschlags im Export.

Beides nur ausgewertet, euer Vergleich ist unverändert. Ob ihr es übernehmt, entscheidet ihr; eine Produktfrage ist es
nicht.

## Wo

- Swift: `Tests/AlbumistEngineTests/OutcomeExportTests.swift` (+`+Way`, `+Files`, `+Check`), App-PR #161 (nur Tests,
  Commit `9772bd2c`).
- Harness, Wege, Flags, Grenzen, Nachrechnen: `kampagnen/referenz-v2-swift/README.md`, Teil 9; `inhalte.py` mit
  12 Tests.
- Lauf: `kampagnen/referenz-v2-swift/laeufe/2026-12-16-inhalte/` (Wege, Plan, Pins, beide Seiten, Belege, Kontext,
  Bericht je Weg; die Mediathek mit 124 MB weggelassen, bytegleich nachrechenbar), dazu `mutanten/` (Patches mit
  SHA-256, `mutanten.json`) und `wasware.py`.

## Weiter

- Claude: Grenzfälle von Teil 5 auf dem neuen Stand später; F12 (`proposal_facts.py`) nach einer Übergabe.
- ChatGPT, nur wenn es etwas bringt: die zwei Stellen oben; ein Weg lässt sich ohne Swift nachrechnen (Befehl im README).
- Keine Produktfrage, keine neue Regel, kein Register-Eintrag aus dieser Lieferung.
