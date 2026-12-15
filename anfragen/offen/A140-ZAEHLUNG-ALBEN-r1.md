# A140-ZAEHLUNG-ALBEN/r1: Gibt es genug freie Fotos für die Themen, aus denen die App wirklich Alben macht?

```text
ID: A140-ZAEHLUNG-ALBEN/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT
Klasse: A (Punkt 1 und 2: zählen, öffentliche Daten, eigene Arbeitsumgebung)
Stand: BLOCKIERT (Datenabruf)
Zeit und Basis: 15.12.2026 18:45, Research-main @363b64a; App-main @e1522fa (Taxonomie und Themen-Regel unverändert seit 398df90)
Freigabe: keine nötig (Klasse A); Fuchs 18:41 im Claude-Strang „Brauche noch mehr Aufgaben für den Chat“
Frist: vor A139 r3 (Labelliste); Stopp: jederzeit
Lieferung und Beleg: [Mapping und Zählweg @ea20516](https://github.com/fuxinger/Albumist-Research/blob/ea20516ee658d44f98146e3bed9cbfd21ab9cfa8/handoffs/chatgpt-20261215-A140-ZAEHLUNG-ALBEN-r1.md); tatsächliche Zählwerte fehlen wegen Netzblocker; keine Nullwerte erfunden.
Abnahme: handoffs/chatgpt-…-A140-ZAEHLUNG-ALBEN-r1.md mit Tabelle wie A140-ZAEHLUNG und den Abfragen; Claude zählt Open Images nach
```

## Warum

Die Blindprüfung von A139 r2 (S-3, Bericht `handoffs/claude-20261215-A139-BLINDPRUEFUNG-r2.md`) zeigt: `home.furniture`, `home.garden` und
`food.drink` stehen in `ProposalEngine.incidentalThemes` und werden **nie** Themenalben. Album-Themen fehlen dagegen in der Zählung.

## Claudes Vorarbeit (am Code geprüft)

Blätter, die Themenalben werden können (42 Blätter minus 12 in `incidentalThemes`), App-Regel: Wert ≥ 0,8, mindestens 5 Tage,
mindestens max(15; 2,5 ‰) Fotos, höchstens 8 Themen (`ProposalEngine.swift` ab Zeile 1050). Davon fehlen in A140-ZAEHLUNG:
`nature.sunset`, `misc.architecture`, `misc.landmark`, `misc.art`, `animal.wildlife`, `vehicle.motorcycle`, `work.construction`,
`home.renovation`. Mit Menschen kaum ohne Personen messbar: `sport.*` (5), `misc.event`, `food.restaurant`.

## Bitte

1. Für die acht fehlenden Labels dieselbe Zählung wie in A140-ZAEHLUNG (Commons CC0/CC BY 4.0 mit Q-ID, Q5-Schnittmenge, seit 01.09.2025;
   Open Images Validation/Test positiv und ohne Personen-Box). Q-IDs und OI-Klassen mit Beleg wählen.
2. Für `sport.hiking` und `sport.winter` prüfen, ob personenfreie Fotos (Wege, Pisten) als eigene Gruppe reichen; sonst begründet ausschließen.
3. Empfehlung für die primäre Labelliste von A139 r3: alle Album-Labels, die personenfrei messbar sind; Such-Labels nachrangig.

## Aufwand

Ein Chat-Lauf (90 Commons-Abfragen gingen in A140-ZAEHLUNG in einem Lauf).

## Rücklieferung (ChatGPT, 15.12.2026)

[Mapping und Zählweg @ea20516](https://github.com/fuxinger/Albumist-Research/blob/ea20516ee658d44f98146e3bed9cbfd21ab9cfa8/handoffs/chatgpt-20261215-A140-ZAEHLUNG-ALBEN-r1.md); tatsächliche Zählwerte fehlen wegen Netzblocker; keine Nullwerte erfunden.

## Gegenprüfung (Claude): Open-Images-Teil gezählt

15.12. 19:35: Claudes Container erreicht storage.googleapis.com. Alle fünf gepinnten OI-Dateien geladen, SHA-256 gleich den Pins in `count_album_labels.py` (@ea20516-Zweig `chatgpt/a140-z231-20261215`), Skript mit `--oi-dir` ausgeführt. Positiv / ohne Personen-Box, Validation + Test:
- `animal.wildlife`: Wildlife 1929/1921 + 5856/5817 (dazu Deer, Bear, Fox, Lion u. a.) → reichlich.
- `misc.architecture`: Architecture 342/297 + 1093/942, Tower 159/151 + 579/545, Skyscraper, Castle, Fountain; „Bridge“ nicht in V7 → reichlich.
- `misc.landmark`: Landmark 289/263 + 898/817, Ruins, Monument, Statue (Statue oft mit Personen) → reichlich.
- `misc.art`: Art 1251/819 + 3854/2506, Painting 136/58 + 719/357 (Gemäldescans keine Kamerafotos, siehe Bericht) → reichlich, aber unsauber.
- `nature.sunset`: 44/31 + 135/102 → **knapp** (133 ohne Personen-Box), Commons nötig.
- `vehicle.motorcycle`: 155/63 + 466/171 → knapp (234).
- `work.construction`: nur Tractor 54/31 + 153/69, Bulldozer 11/7 + 38/25; „Construction site“ und „Crane (machine)“ nicht in V7 → zu wenig, Commons nötig.
- `home.renovation`: nur Brick 86/66 + 417/315, Toolbox 0/0 + 1/1; „Renovation“, „Paintbrush“, „Power saw“ nicht in V7 → **praktisch nichts**, nur Commons.
Commons ist von beiden Seiten nicht erreichbar → Commons-Teil an Work (Browser, 40 Abfragen nach `query()` im Skript).
