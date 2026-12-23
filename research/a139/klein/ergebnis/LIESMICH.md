# A139 klein: Ergebnis des einmaligen Prüfteils

Gerechnet am 23.12.2026, 01:07 bis 01:12 deutscher Zeit, genau einmal, mit dem eingefrorenen Rechenweg (884249fa) und der festen Beschriftung (b5b5e67).
Prüfsummen von `eingefroren.sha256` und `beschriftung.sha256` direkt davor geprüft, alle 38.200 Bilder bei Apple und den eigenen Modellen vorhanden,
Anker auf 12 Macs ohne Abweichung (`zusammen.log`).

- `ergebnis.json`: Kennzahlen, Intervalle und Urteile, wie `auswerten.py` sie ausgibt. Nichts daran ist nachbearbeitet.
- `ergebnis.npz`: Werte je Bild des Prüfteils und Teilnehmer, dazu die Wahrheit je Thema (1 ja, 0 nein, -1 unklar).
- `ergebnis.sha256`: Prüfsummen beider Dateien.
- `nachtrag.json`: nachträglich und nur beschreibend (`nachtrag.py`), nicht Teil des Plans und ohne Einfluss auf ein Urteil.

| Aufgabe | Urteil nach der festgelegten Regel |
|---|---|
| 1a Reise-Motive | Apple mit besserer Regel (A2, A3, A4) |
| 1b Alltag | Apple mit besserer Regel (A1s, A3, A4) |
| 2 Störer | Apple mit besserer Regel (A4) |
| 3 Bestes Foto | offen, wartet auf die Wahl von Fuchs |
| 4 Fast gleiche Fotos | Unklar |
| 5 Freie Suche | nur Hinweis, kein Urteil |

Das unabhängige Nachrechnen steht noch aus.
