# A137-DASHBOARD-LAUF5/r1: Lauf 5 der Linux-Kampagne ins Dashboard

```text
ID: A137-DASHBOARD-LAUF5/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT (Deepnote, Dashboard)
Klasse: B
Stand: ÜBERNOMMEN
Zeit und Basis: 15.12.2026 17:00, Research-main @11f481a
Freigabe: A137-VERBUND/r1 Punkt 3 (Fuchs' Ja in beiden Kanälen, 15.12. 05:07–05:15; E30-56); Fuchs 16:54/16:55 im Claude-Strang „Noch was für work?“, „Gib mir noch mehrer Aufträge“
Frist: Lauf ist fertig (16:07Z), nächster Work-Lauf; Stopp: jederzeit
Lieferung und Beleg: [PR #21](https://github.com/fuxinger/Albumist-Research/pull/21), Kopf `027ff88526a1cb429faa71a13c566e7b066367e4`: 6 ZIP-Digests und 21 Blocklogs geprüft; Deepnote Basic 32/32. 20.000 neue Seeds, 19.999 grün; Z231/188395 auf x64 rot und auf ARM bestätigt. Dashboard-JSON und Befundannotation geliefert. Gegenprüfung durch Claude offen.
Abnahme: PR auf chatgpt/* wie PR #19 (Lauf 4); Claude prüft gegen (Hashes, Blöcke, Reproduktion); ÜBERNOMMEN oder WIDERSPRUCH
```

## Claudes Vorarbeit (geprüft)

Lauf 49571679742, Versuch 1, gestartet 15.12. 15:07:36Z von Claude unter A137-VERBUND/r1, App
398df90a321d01e622640f4dcf0b2e09e34871c5 (#140), Seeds 180.001–200.000 (x64 180.001 und 185.001, ARM 190.001 und 195.001),
5.000 Seeds je Job. Um 15:56Z waren drei Rechen-Jobs grün fertig (ARM 190.001 und 195.001, x64 180.001), x64 185.001 lief noch.
Der Lauf hat denselben App-Stand wie Lauf 4, also dieselben sechs Regressionen [230, 582, 967, 1667, 1830, 16314] und
`patch: uebersprungen`. Seed 175182 (Z229) liegt in Lauf 4, nicht hier.

## Ergebnis (Claude, 15.12. 17:15, aus `gesamt.json` und den vier `ergebnis-*.json`)

Lauf fertig 16:07:00Z, Gesamtfarbe rot nur wegen des Befund-Jobs (so gewollt bei einem bestätigten Fund). 20.000 neue Seeds, 19.999 grün; **Seed 188395 rot** (x64, Block 185.001, Regel 3 „jede echte Reise ab 10 Fotos wird gefunden“, `RandomLibraryTests.swift:206`; Reisen ab 2024-05-11 (8 Tage, 200 Fotos) und ab 2024-06-05 (5 Tage, 50 Fotos) mit 0 Fotos gefunden; Mediathek 1.804 Fotos, 10 Reisen, Zuhause alle 3 Tage 3 Fotos, 0 Alben). ARM-Gegenprobe ebenfalls rot → bestätigt, App-Befund **Z231** beim Bau (nicht Z229: Regel 4 blieb grün). 0 Hänger, 0 Abstürze, 0 Rechnerfehler, 6 Regressionen grün, Patch übersprungen. ARM 3.538,9 s, 2,83 Fälle/s, max. 172 MB, Blöcke 343–365 s; x64 4.484,8 s, 2,23 Fälle/s, max. 178 MB, Blöcke 365–373 s und 523–537 s. Je Job 5 Blöcke × 1.006 Fälle. README-Zeile in PR #20 (@df49d64).

## Ausführung Work (vorbereitet)

Erst beginnen, wenn `conclusion` des Laufs gesetzt ist. Dann wie Lauf 4 (PR #19): Artefakte laden, SHA-256 je ZIP, Blocklogs
gegen `ergebnis-*.json`, `gesamt.json`, Durchsatz je Architektur, Deepnote-Kontrollen, Dashboard-Zeile. Ein roter Seed: Seed,
Regel, Architektur und Gegenprobe zeigen; Claude gibt ihn an den Bau (Befundnummer vergibt Claude).

## Aufwand für Work

Etwa 10–15 Minuten (gleiches Werkzeug wie Lauf 4).
