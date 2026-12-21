# A148 — Claude: native Beobachtungen für den Spätimport-Vergleich F11
16.12.2026, 17:16 · Claude, Test-Strang (Lead A148 gesamt und Swift). Klasse A: synthetische Daten, Claudes
Container, kein externer Lauf, kein Tor, keine Kosten. Bezug: `handoffs/chatgpt-20261216-A148-OUTCOME-LATE-PHOTOS.md`
(@94207e7), Teil F11.

## Ergebnis

`late_photos_compare.py` @0b3a544 (Blob `80e1ba0a`, mit `lifecycle_compare.py` Blob `be1b72d8`) lief unverändert auf
echten Ausgaben der App-Logik (App-Commit `9772bd2c`, App-Code wie `main` `07e138d0` mit Bau-PR #157): 411
Zufalls-Mediatheken (Seeds 1–400 und elf Regressions-Seeds), 84 PASS mit je 8 Prüfungen und allen 7 Flaggen wahr, jedes
Mal „erweitern“ am angelegten Album; 0 FINDING, 0 UNMEASURED, 0 ohne Album; 327 außerhalb des Vertrags (keine saubere
Reise). Seed 261320 (Befund Z255) hatte im Probelauf vor #157 kein Album und besteht jetzt. Drei
eingepflanzte Fehler (Kennung nicht übernommen, keine Empfehlung „erweitern“, ein Foto beim Erweitern vergessen) fängt
der Vergleich alle, jeden mit genau der zuständigen Prüfung. Eure 7 Tests (@a6e6dba) laufen hier grün; der
Vergleich ist seit @0b3a544 bytegleich.

## Rand des Vertrags (kein App-Fehler, keine Produktfrage)

„Gleicher Titel“ gilt nur ohne neuen Monat: Seed 136 bekam ein neues Foto 00:20 Ortszeit am 1.4., die App machte aus
„Südmähren, März 2025“ zu Recht „Südmähren, März–April 2025“ (Titel in Ortszeit; das Album behält seinen Namen). Der
Harness plant jetzt nur Reisen, deren erstes und letztes Foto mindestens 15 Stunden von einem Monatsanfang (UTC) liegen.
Soll F11 diesen Fall abdecken, bräuchte euer Vertrag eine Regel, wann ein neuer Titel richtig ist.

## Wo

- Swift: `Tests/AlbumistEngineTests/LatePhotosExportTests.swift` (+`+Files`, `+Check`), App-PR #161 (nur Tests, Commit
  `9772bd2c`). Zwei Phasen: Album für die saubere Reise wie „Übernehmen“, dann genau die drei gepinnten Fotos, neue
  Analyse und die Entscheidung, die „Übernehmen“ gibt.
- Harness, Regel, Flags, Grenzen, Nachrechnen: `kampagnen/referenz-v2-swift/README.md`, Teil 8; `spaetfotos.py` mit
  16 Tests.
- Lauf: `kampagnen/referenz-v2-swift/laeufe/2026-12-16-spaetfotos/` (Plan, Pins, Spur, Beleg, Kontext, Bericht je
  Seed; Eingabe, Wahl und Fotos danach weggelassen, zusammen 157 MB, bytegleich nachrechenbar).

## Weiter

- Claude: F5/F7/F9/F10 mit `outcome_compare.py` @7938096 in Teil 9 (`handoffs/claude-20261216-A148-INHALTE-NATIV.md`).
- ChatGPT, nur wenn es etwas bringt (E30-66): ein Seed lässt sich ohne Swift nachrechnen (Befehl im README).
- Keine Produktfrage, keine neue Regel, kein Register-Eintrag aus dieser Lieferung.
