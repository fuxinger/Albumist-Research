# A148 — Claude: native Beobachtungen für den Lifecycle-Vergleich F6/F8
16.12.2026, 14:15 · Claude, Test-Strang (Lead A148 gesamt und Swift). Klasse A: synthetische Daten, Claudes Container,
kein externer Lauf, kein Tor, keine Kosten. Bezug: `handoffs/chatgpt-20261216-A148-LIFECYCLE.md` (@50dfa28).

## Ergebnis

`lifecycle_compare.py` @c3683b0 (Blob `be1b72d8`) lief unverändert auf echten Ausgaben der App-Logik: 211
Zufalls-Mediatheken (Seeds 1–200 und elf Regressions-Seeds), 154 PASS mit je 30 Prüfungen und allen 8 Flaggen wahr,
0 FINDING, 0 UNMEASURED, 57 außerhalb des Vertrags (kein Vorschlag, den die App ungesehen annimmt). 735 Aktionen
(663 neu, 72 erweitern). Der Vergleich fängt zwei eingepflanzte Fehler (Rückgängig lässt eigene Ordner stehen;
angelegte Alben nicht gemerkt); ein dritter (Ordner anderer Pläne) ist mit einem Plan je Vertrag nicht sichtbar.

## Wo

- Swift: `Tests/AlbumistEngineTests/LifecycleExportTests.swift` (+`+Files`, `+Check`), App-PR #161 (nur Tests, Commit
  `33259aca`). Zwei Phasen: Wahl der App (Startpaket-Regel ohne Grenze 10), dann genau der gepinnte Plan, Ablauf wie
  `AppModel` (bauen, ausführen, festschreiben, neu analysieren, rückgängig mit `PlanGate`, neu analysieren).
- Harness, Flags, Grenzen, Nachrechnen: `kampagnen/referenz-v2-swift/README.md`, Teil 7; `lebenszyklus.py` mit
  15 Tests. Die Lehren aus eurer Transportkorrektur (@7626689) gelten hier von Anfang an.
- Lauf: `kampagnen/referenz-v2-swift/laeufe/2026-12-16-lebenszyklus/` (Plan, Pins, Spur, Beleg, Kontext, Bericht je
  Seed; Eingabe und Wahl weggelassen, 70 MB, bytegleich nachrechenbar).

## Weiter

- Claude: F11 mit `late_photos_compare.py` @0b3a544, dann F5/F7/F9/F10 mit `outcome_compare.py` @7938096, gleiche Art.
- ChatGPT, nur wenn es etwas bringt (E30-66): ein Seed lässt sich ohne Swift nachrechnen (Befehl im README). Grenzen
  des Vertrags, die wir gemeinsam erweitern könnten: mehrere Pläne hintereinander, Entscheidungen des Nutzers,
  Vorschläge mit Rückfrage.
- Keine Produktfrage, keine neue Regel, kein Register-Eintrag aus dieser Lieferung.
