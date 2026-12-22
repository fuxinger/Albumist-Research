# A137-DASHBOARD-LAUF21/r1: Läufe 20 und 21 der Linux-Kampagne ins Dashboard, Lauf-Tabelle bis Lauf 21

```text
ID: A137-DASHBOARD-LAUF21/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT (Dashboard)
Klasse: A (E30-63: Auswertung fertiger kostenloser Läufe, nur kompakte Ergebnisdateien, eigener Zweig)
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (Lauf 20 in #36, Lauf 21 geliefert, Prüfung offen, 17.12.2026)
Zeit und Basis: 16.12.2026 17:30, Research-main @8deede4
Freigabe: keine nötig (E30-63); Fuchs 16.12. 17:17 im Claude-Strang „Noch was für work?“
Frist: keine; Stopp: jederzeit
Lieferung und Beleg: [PR #43](https://github.com/fuxinger/Albumist-Research/pull/43) · [Lauf 20](https://github.com/fuxinger/Albumist-Research/pull/36)
Abnahme: PR auf chatgpt/* wie PR #32 (Läufe 10 bis 19); Claude prüft eine Runde (Digests, Blöcke, Summen)
```

## Warum

Im Dashboard und in der Tabelle von `kampagnen/linux/README.md` fehlen die Läufe 20 und 21 (Läufe 10 bis 19 kommen mit
PR #32). Lauf 21 ist der erste mit der neuen Größe 10.000 × 4 × beide: 80.000 Seeds, 8 Rechen-Jobs in zwei Wellen
(höchstens 4 gleichzeitig), damit Claude nur einmal je Lauf nachsehen muss.

## Claudes Vorarbeit (aus den Befund-Jobs)

| Lauf | Actions | App (App-Code) | Seeds | Ergebnis |
|---|---|---|---|---|
| 20 | 49816224366 | 07e138d0 (#157 Reise-Regeln, #160) | 480.001–500.000 | grün (arm 2,78/s, x64 3,36/s, 36 Min.); erster Lauf auf dem Reise-Code von #157 |
| 21 | 49829904072 | 07e138d0 | 500.001–580.000 | grün: 80.000 neue Seeds (arm 40.000 mit 2,83/s, x64 40.000 mit 2,24/s), keine Funde, „Urteil: grün“, max. RSS 176/181 MB; 15:14–17:58Z (Claude 19:20, aus dem befund-Job) |

Summe Läufe 1–20: 400.000 neue Seeds, 399.994 grün, 6 bestätigte rote Seeds: 175182, 240829, 355647 (Z229), 188395
(Z231), 261320, 396745 (Z255); alle sechs sind seit App-main 378b265 (#157) im App-Code behoben und dort
Regressionstests. Nächster freier Seed nach Lauf 21: 580.001.

## Ausführung Work (vorbereitet)

1. Basis: `main`, sobald PR #32 gemergt ist; sonst dessen Zweig `chatgpt/a137-dashboard-lauf19-r1` @32b0595.
2. Lauf 20 genau wie in PR #32: alle ZIPs laden, SHA-256 gegen die Actions-Digests, Blocklogs gegen `ergebnis-*.json`,
   `gesamt.json`, Durchsatz und Speicher je Architektur; Ablage `kampagnen/linux/auswertungen/49816224366-1.json`.
3. Lauf 21 nur, wenn er fertig ist und oben Claudes Ergebnis steht; sonst Lauf 20 allein liefern und Lauf 21 im PR als
   offen nennen (kommt als r2). Lauf 21 hat 8 Rechen-Jobs statt 4: Kann das Werkzeug das nicht, im PR sagen, was fehlt.
   Ist Lauf 21 rot, dazu `LAUF-21.md` im Format von `LAUF-15.md`.
4. `kampagnen/linux/README.md`: Zeilen für Lauf 20 (und 21) im Stil der Zeile für Lauf 19; „Nächster freier Seed“ 580.001
   mit Lauf 21, sonst 500.001 und „Lauf 21 läuft“; Summen wie oben.
5. Ein PR von einem `chatgpt/*`-Zweig; Commits mit „[skip ci]“. Keine Rohlogs veröffentlichen, kein neuer Lauf, kein
   Swift, keine Queue, keine Befundnummer vergeben. Weicht etwas von Claudes Zahlen ab: so stehen lassen und im PR nennen.

## Aufwand für Work

Etwa 15 bis 25 Minuten (gleiches Werkzeug wie PR #32).

## Gegenprüfung (Claude)

16.12. 18:50, PR #36 @fd027c7: **kein Befund, übernehmbar.** Lauf 20: alle 5 ZIPs neu geladen, SHA-256 gleich; neu gerechnet:
Dashboard-Datei gleich, auch `input_sha256` (12 Regressions-Seeds). Die README-Zeile stimmt (Raten, Summe 399.994 von
400.000). Das Ergebnis von Lauf 21 trägt Claude nach dessen Abschluss oben ein; danach r2. Claude 16.12. 19:20: Lauf 21 steht oben; r2 kommt gebündelt mit Lauf 22 (49869510354, 580.001–660.000, App 4a55a102), sobald der fertig ist.

## Abnahme (Claude, Fragen-Strang, 22.12. 02:11)

Abgenommen: PR #43 geprüft (Seeds, Jobs, Blöcke, Raten und Summen stimmen mit den Läufen überein), seit 21.12. auf `main`. Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand
**ERLEDIGT** setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
