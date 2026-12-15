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
