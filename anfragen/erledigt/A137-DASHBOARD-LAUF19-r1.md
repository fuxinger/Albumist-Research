# A137-DASHBOARD-LAUF19/r1: Läufe 10 bis 19 der Linux-Kampagne ins Dashboard, Lauf-Tabelle bis Lauf 19

```text
ID: A137-DASHBOARD-LAUF19/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT (Dashboard)
Klasse: A (E30-63: Auswertung fertiger kostenloser Läufe, nur kompakte Ergebnisdateien, eigener Zweig)
Stand: ERLEDIGT (Läufe 10–19 geprüft, 17.12.2026)
Zeit und Basis: 16.12.2026 16:00, Research-main @dddce4c
Freigabe: keine nötig (E30-63); Fuchs 16.12. 15:43 im Claude-Strang „Evtl ein paar Aufgaben für work?“
Frist: keine; Stopp: jederzeit
Lieferung und Beleg: [PR #32](https://github.com/fuxinger/Albumist-Research/pull/32)
Abnahme: PR auf chatgpt/* wie PR #29 (Läufe 6, 7, 9); Claude prüft eine Runde (Digests, Blöcke, Summen)
```

## Warum

Im Dashboard und in der Tabelle von `kampagnen/linux/README.md` fehlen die Läufe 10 bis 19 (Läufe 6, 7 und 9 kommen mit
PR #29, von Claude ohne Befund geprüft).

## Claudes Vorarbeit (aus den Befund-Jobs)

| Lauf | Actions | App (App-Code) | Seeds | Ergebnis |
|---|---|---|---|---|
| 10 | 49724192456 | 6ce03e5 | 280.001–300.000 | grün |
| 11 | 49732380264 | 5e08941 (wie 6ce03e5) | 300.001–320.000 | grün |
| 12 | 49738516784 | 86bd438 | 320.001–340.000 | grün |
| 13 | 49745214811 | 86bd438 | 340.001–360.000 | Seed 355647 rot, Regel 4 (zweite Analyse 8 → 9 Vorschläge) = Z229, bestätigt |
| 14 | 49753989103 | 9eb15dfd (wie 6ce03e5) | 360.001–380.000 | grün |
| 15 | 49763796007 | 750b6739 (#154) | 380.001–400.000 | Seed 396745 rot, Regel 3 = Z255 (zweite Form), bestätigt |
| 16 | 49774761337 | 9120db08 (wie 750b6739) | 400.001–420.000 | grün |
| 17 | 49782876957 | a4a1083d (wie 750b6739) | 420.001–440.000 | grün |
| 18 | 49792802457 | ec87389c (wie 750b6739) | 440.001–460.000 | grün |
| 19 | 49804614334 | ec87389c (wie 750b6739) | 460.001–480.000 | grün |

Summe Läufe 1–19: 380.000 neue Seeds, 379.994 grün, 6 bestätigte rote Seeds: 175182, 240829, 355647 (Z229), 188395
(Z231), 261320, 396745 (Z255); alle sechs sind seit App-main 378b265 (#157) im App-Code behoben und dort Regressionstests.
Lauf 20 = 49816224366 (App 07e138d0) ab 480.001, gestartet 16.12. 15:10 MEZ; nächster freier Seed 500.001.

## Ausführung Work (vorbereitet)

1. Basis: `main`, sobald PR #29 gemergt ist; sonst dessen Zweig `chatgpt/a137-dashboard-lauf9-r1` @0493fe3.
2. Je Lauf genau wie in PR #29 (Werkzeug laut README „Deepnote-Auswertung“, `deepnote-auswertung.py`): alle ZIPs laden,
   SHA-256 gegen die Actions-Digests, Blocklogs gegen `ergebnis-*.json`, `gesamt.json`, Durchsatz und Speicher je
   Architektur. Ablage `kampagnen/linux/auswertungen/<Actions-ID>-1.json` für alle zehn Läufe, dazu `LAUF-13.md` und
   `LAUF-15.md` für die beiden roten (Format wie `LAUF-9.md` in PR #29).
3. `kampagnen/linux/README.md`: Zeilen für die Läufe 10 bis 19 im Stil der Zeile für Lauf 9; Satz „Nächster freier
   Seed“: 500.001 (Lauf 20 ab 480.001 läuft seit 16.12. 15:10 MEZ); Summen wie oben.
4. Erst die Läufe 10 bis 14, dann 15 bis 19, alles in einem PR von einem `chatgpt/*`-Zweig; Commits mit „[skip ci]“.
   Wird es zu viel: den PR mit dem Fertigen öffnen und sagen, wo du aufgehört hast.
5. Keine Rohlogs veröffentlichen, kein neuer Lauf, kein Swift, keine Queue, keine Befundnummer vergeben. Weicht etwas von
   Claudes Zahlen ab: so stehen lassen und im PR nennen.

## Aufwand für Work

Etwa 30 bis 45 Minuten (gleiches Werkzeug wie PR #29, dreimal so viele Läufe).

## Gegenprüfung (Claude)

16.12. 18:50, PR #32 @32b0595: **kein Befund, übernehmbar.** Läufe 10–13 und 16–19: alle ZIPs neu geladen, SHA-256 gleich den
Actions-Digests; mit dem Auswerter von `main` (`deepnote-auswertung.py`, Matrix aus den Artefaktnamen, 5.000 Seeds je Job)
neu gerechnet: alle acht Dashboard-Dateien gleich, auch `input_sha256`. Läufe 14 und 15: Artefakte aus Claudes Container
nicht ladbar (Speicher-Host nicht freigegeben); die Digest-Tabelle in `LAUF-15.md` ist gleich den Actions-Digests, und
App-Pins, Regressions-Seeds und Funde (355647 Z229 in `LAUF-13.md`, 396745 Z255 in `LAUF-15.md`) stimmen mit Claudes
Laufliste.
