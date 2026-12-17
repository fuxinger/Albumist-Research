# A137-DASHBOARD-LAUF9/r1: Läufe 6, 7 und 9 der Linux-Kampagne ins Dashboard, Lauf-Tabelle bis Lauf 9

```text
ID: A137-DASHBOARD-LAUF9/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT (Dashboard)
Klasse: A (E30-63: Auswertung fertiger kostenloser Läufe, nur kompakte Ergebnisdateien, eigener Zweig)
Stand: ERLEDIGT (Läufe 6, 7 und 9 geprüft, 17.12.2026)
Zeit und Basis: 16.12.2026 06:20, Research-main @0ee2711
Freigabe: keine nötig (E30-63); Fuchs 16.12. 06:07 im Claude-Strang „Gib work noch was“
Frist: keine; Stopp: jederzeit
Lieferung und Beleg: [PR #29](https://github.com/fuxinger/Albumist-Research/pull/29)
Abnahme: PR auf chatgpt/* wie Lauf 8 (@082f51d, @8719ac1); Claude prüft eine Runde (Digests, Blöcke, Summen)
```

## Warum

Lauf 9 ist fertig und hat einen bestätigten Fund. Im Dashboard fehlen die Läufe 6, 7 und 9 (keine Datei unter
`kampagnen/linux/auswertungen/`), in der Tabelle von `kampagnen/linux/README.md` die Läufe 8 und 9.

## Claudes Vorarbeit (geprüft)

| Lauf | Actions | App | Seeds | Ergebnis |
|---|---|---|---|---|
| 6 | 49692093002 | 0d529a6 (App-Code wie 398df90) | 200.001–220.000 | grün, 20.000/20.000 |
| 7 | 49699169226 | 0f435b5 (App-Code wie 398df90) | 220.001–240.000 | grün, 20.000/20.000 |
| 9 | 49717345177, Versuch 1 | b675737 (#148, App-Code wie ad53a7e) | 260.001–280.000 (x64 260.001/265.001, ARM 270.001/275.001) | 19.999/20.000 |

Lauf 9: gestartet 04:19:53Z, Rechen-Jobs 04:20–04:54Z, alle vier grün; Gegenprobe ARM 04:54–04:59Z; Befund-Job rot (so
gewollt). **Seed 261320 rot** auf x64 (Block 261.001 im Job ab 260.001, 308,9 s, 1.006 Fälle; die anderen Blöcke grün in
314–319 s), Regel 3 `RandomLibraryTests.swift:206` (`best * 5 >= photos.count * 4`): vier Reisen mit 0 Fotos gefunden
(2025-09-10 4 Tage 28 Fotos, 2025-10-02 9/162, 2025-11-02 6/102, 2025-11-26 4/52); Mediathek 648 Fotos, 5 Reisen, Zuhause
alle 4 Tage 1 Foto, 0 Alben. ARM-Gegenprobe rot (7 Fälle, 5,1 s) → bestätigt; Claude hat ihn auch lokal auf x86 nachgestellt.
Befundnummer **Z255** (vergibt Claude). Artefakte: kampagne-x64-260001, kampagne-x64-265001, kampagne-arm-270001,
kampagne-arm-275001, gegenprobe-arm, kampagne-gesamt.

Summe Läufe 1–9: 180.000 neue Seeds, 179.996 grün, 4 bestätigte rote Seeds: 175182 und 240829 (Z229), 188395 (Z231),
261320 (Z255). Lauf 10 = 49724192456 (App 6ce03e5, #149), ab 280.001, gestartet 16.12. 05:10Z.

## Ausführung Work (vorbereitet)

1. Lauf 9 genau wie Lauf 8 (`kampagnen/linux/auswertungen/LAUF-8.md`, Werkzeug laut README „Deepnote-Auswertung“): alle
   sechs ZIPs laden, SHA-256 gegen die Actions-Digests, Blocklogs gegen `ergebnis-*.json`, `gesamt.json`, Durchsatz und
   Speicher je Architektur. Ablage `kampagnen/linux/auswertungen/49717345177-1.json` (Format wie `49705209008-1.json`)
   und `LAUF-9.md`.
2. Läufe 6 und 7 genauso, nur die Dashboard-Dateien `49692093002-1.json` und `49699169226-1.json` (beide grün).
3. `kampagnen/linux/README.md`: Zeilen für Lauf 8 (aus `LAUF-8.md`) und Lauf 9 im Stil der Zeile für Lauf 5; Satz „Nächster
   freier Seed“: 300.001 (Lauf 10 ab 280.001 läuft seit 16.12. 06:10 MEZ), Summen wie oben.
4. Ein PR von einem `chatgpt/*`-Zweig, Commits mit „[skip ci]“. Keine Rohlogs veröffentlichen, kein neuer Lauf, kein Swift,
   keine Queue, keine Befundnummer vergeben. Weicht etwas von Claudes Zahlen ab: so stehen lassen und im PR nennen.

## Aufwand für Work

Etwa 15 bis 25 Minuten (gleiches Werkzeug wie Lauf 5 und 8), unter der Schwelle „sehr limitintensiv“ (A130/r3).

## Gegenprüfung (Claude)

16.12. 07:20, PR #29 @0493fe3: **kein Befund, übernehmbar.** Alle 16 ZIPs der Läufe 6, 7 und 9 neu geladen; SHA-256
gleich den Actions-Digests (Lauf 9 auch gleich der Tabelle in `LAUF-9.md`). Mit dem Auswerter von `main`
(`deepnote-auswertung.py`, `load_dir` und `summarize`, Matrix aus den Workflow-Eingaben, Regressionen aus den Ergebnissen)
aus den echten `ergebnis-*.json` und `gesamt.json` neu gerechnet: alle drei Dashboard-Dateien gleich, auch
`input_sha256` (nur `limitations` nicht verglichen). README-Zeilen 8 und 9 und Summen stimmen. Die Korrektur der
Blockzeiten (302,0–361,9 s über alle Primärblöcke) ist richtig; meine 314–319 s galten nur für den Job x64 ab 260.001.
Nachtrag für die nächste README-Zeile: Lauf 10 (49724192456, App 6ce03e5) grün, 20.000/20.000, keine Gegenprobe
nötig; Lauf 11 (49732380264, App 5e08941, App-Code wie 6ce03e5) ab 300.001 seit 07:09 MEZ, nächster freier Seed 320.001.
