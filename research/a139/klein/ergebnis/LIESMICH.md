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

## Unabhängig nachgerechnet

Der Fragen-Strang hat am 23.12.2026 mit eigenem Programm nachgerechnet (`../nachrechnen/ERGEBNIS.md`): alle Urteile bestätigt, Punktwerte von 1a, 1b, 2 und 4
gleich, Intervalle höchstens rund 2 Punkte anders. Nicht nachgerechnet sind bei Aufgabe 5 die Suche der App (A1), A1s und A2.

Beim Lesen zu beachten:

- Aufgabe 2 mittelt über Ticket, Dokument und Schild; das steht nicht in `PLAN.md`. Zählt man alle Störer zusammen, erfüllen auch A2 und A3 die Bedingung.
- Bei Aufgabe 1 gilt die Grenze für falsche Fotos für Reise-Satz und COCO zusammen; das steht nur unter „Was dieser Test nicht sagt“. Je Quelle gerechnet erfüllt auch A1s
  bei 1a die Bedingung.
- Bei Aufgabe 5 fallen Fotos mit unklarem Thema aus der Reihe; das steht nirgends im Plan.
- Bei null oder einem erlaubten falschen Foto springen die Zahlen je Thema stark. Mit neu gelernten Köpfen sinkt der Vorsprung von SigLIP2 vor der besten Apple-Regel bei 1b von
  18 auf minus 3 Punkte. Belastbar ist „Apple mit besserer Regel, ein eigenes Modell ist nicht gesichert besser“, nicht ein einzelnes Thema und nicht, welche Apple-Regel die beste ist.
