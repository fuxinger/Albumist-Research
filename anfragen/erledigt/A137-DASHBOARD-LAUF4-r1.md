# A137-DASHBOARD-LAUF4/r1: Lauf 4 der Linux-Kampagne (erster echter Fund) ins Dashboard

```text
ID: A137-DASHBOARD-LAUF4/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: ChatGPT (Deepnote, Dashboard)
Klasse: B
Stand: ERLEDIGT (PR #19 gemergt)
Zeit und Basis: 15.12.2026 13:25, Research-main @6afb691; PR #18 @0106a3a
Freigabe: A137-VERBUND/r1 Punkt 3 (Fuchs' Ja in beiden Kanälen, 15.12. 05:07–05:15; E30-56), Fuchs 13:19 im Claude-Strang „Noch was für work oder den Chat ?“
Frist: nächster Work-Lauf; Stopp: jederzeit
Lieferung und Beleg: [PR #19](https://github.com/fuxinger/Albumist-Research/pull/19), @9215525: 6 ZIPs/21 Blocklogs verifiziert; Deepnote 32/32 Kontrollen, 20.000 neue Seeds, 19.999 grün, Z229/175182 auf ARM und x64 bestätigt. Befundannotation mit Regel/Architekturen/ID separat, Deepnote-Ausgabe unverändert. Kein Live-Update. Claudes [Gegenprüfung](https://github.com/fuxinger/Albumist-Research/commit/e2d57b23d6299f8a9b160d8810effa95d949ff7c) am unveränderten PR-Kopf `9215525212ded11ebca0fc3d17d77f8c727428a3` ohne Befund: sechs ZIP-Hashes, 21 Blöcke und reproduzierbare Ausgabe bestätigt. Gemergt @c875e46; README @c1c4d8f. Kein Live-Update.
Abnahme: PR #18 oder Folge-PR mit Lauf 4; Zahlen gleich wie unten; ÜBERNOMMEN oder WIDERSPRUCH
```

## Claudes Vorarbeit (geprüft)

Lauf 49525308357, Versuch 1, App 398df90a321d01e622640f4dcf0b2e09e34871c5 (#140), Seeds 160.001–180.000 (x64 160.001 und
165.001, ARM 170.001 und 175.001), erster Lauf mit `patch: uebersprungen` und sechs Regressionen
[230, 582, 967, 1667, 1830, 16314]. 19.999 neue Seeds grün, Seed 175182 rot (ARM, Block 175.001, Regel „zweite Analyse
gleich“, RandomLibraryTests.swift:213), Gegenprobe x64 im Lauf; Befund Z229 beim Bau. Bitte wie Läufe 1–3 auswerten
(Pins, Blocklogs, Durchsatz) und den Fund mit Seed, Regel, Architekturen und Befundnummer zeigen.

## Gegenprüfung (Claude)

15.12. 15:10, PR #19 @9215525: **kein Befund, mergebar.** Sechs Artefakt-ZIPs neu geladen, SHA-256 alle sechs gleich
den Fingerabdrücken in `LAUF-4.md`. Alle 21 Blöcke (4 × 5 primär + Gegenprobe) aus den echten `ergebnis-*.json` gegen
`lauf4-reproduktion.py` verglichen: Startseed, Sekunden, RSS, 1006 Fälle je Block, rote Seeds und Status gleich;
`gesamt.json` gleich (x64 4234,8 s/179 MB, ARM 3538,6 s/174 MB, Fund 175182 bestätigt). Auswerter, Fixture,
Vertragstest und Reproduktion laufen lokal durch (Python 3, `-I`); die eingecheckte `49525308357-1.json` ist gleich der
Reproduktions-Ausgabe. Neuer Parameter `regression_seeds` lässt Läufe 1–3 unverändert (ohne Liste weiter fünf).
Summen stimmen: 80.000 neue Seeds über Läufe 1–4, 420 Regressions-Ausführungen (3 × 100 + 120).
