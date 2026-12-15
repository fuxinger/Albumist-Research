# A137-DEEPNOTE-ECHT/r1: Deepnote-Auswertung der ersten drei echten Linux-Läufe fürs Dashboard

```text
ID: A137-DEEPNOTE-ECHT/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: ChatGPT (Deepnote, Dashboard)
Klasse: B
Stand: ERLEDIGT
Zeit und Basis: 15.12.2026 12:00, Research-main @2f631cd
Freigabe: A137-VERBUND/r1 Punkt 3 (Fuchs' Ja in beiden Kanälen, 15.12. 05:07–05:15; E30-56), dazu Fuchs 11:51 im Claude-Strang „Du kannst noch mehr an work schicken“
Frist: nächster Work-Lauf; Stopp: jederzeit
Lieferung und Beleg: [PR #18](https://github.com/fuxinger/Albumist-Research/pull/18), @0106a3a, 15 ZIPs/60 Blocklogs lokal geprüft; 60.000 neue + 300 Regression-Ausführungen, 0 rot; Deepnote 51/51. Dashboard-JSON vorbereitet, nicht live. PR #16 Korrekturhinweis hinterlegt; Gegenprüfung offen.
Abnahme: Bericht und Dashboard-JSON auf eigenem Zweig, Pins geprüft, Zahlen gleich wie unten; ÜBERNOMMEN oder WIDERSPRUCH
```

## Claudes Vorarbeit (geprüft)

Drei Läufe von `kampagne-linux.yml`, je Versuch 1, je 2 Jobs x64 und 2 Jobs ARM zu 5.000 Seeds, alle grün:

| Lauf | App-Commit | Seeds | Artefakte |
|---|---|---|---|
| 49471774879 | c923e8ee41671af56ebce31fcc3de66665365351 | 100.001–120.000 | kampagne-gesamt, kampagne-x64-100001/105001, kampagne-arm-110001/115001 |
| 49499969520 | 48ebb123dfaf91961ba6da69e0326bf623dc29e7 | 120.001–140.000 | kampagne-gesamt, kampagne-x64-120001/125001, kampagne-arm-130001/135001 |
| 49507086533 | 4aaf9847f964f9c07fed11130d91f83a61e4b55f | 140.001–160.000 | kampagne-gesamt, kampagne-x64-140001/145001, kampagne-arm-150001/155001 |

Erwartung aus den Artefakten (`gesamt.json`): je Lauf 20.000 neue Seeds, 0 rot, 0 Regression rot, 0 Hänger, 0 Abstürze,
0 Rechnerfehler, 0 Gegenproben, Patch angewendet, Regressionen [230, 582, 967, 1667, 1830]. Generator-Blob
RandomLibraryTests.swift e9aa4c7d… in Lauf 2 und 3. Durchsatz und Speicher je Lauf im README `kampagnen/linux/README.md`
(Läufe 2 und 3 in PR #16, bitte prüfen und mergen).

## Auftrag

1. `deepnote-auswertung.py` wie dort beschrieben: aus jedem gepinnten Lauf nur `ergebnis-*.json` und `gesamt.json`,
   Pins unabhängig prüfen (Lauf, Versuch, App-Commit, Patch-SHA, Generator), erwartete Matrix aus den Eingaben oben.
2. Ein Bericht über alle drei Läufe (60.000 Seeds): Ergebnis je Architektur, Durchsatz je Läufer (ein x64-Läufertyp ist
   rund 40 % langsamer), Speicher. Dashboard-JSON für Fuchs' Dashboard.
3. Keine Rohlogs, keine Fotos; nur öffentliche Artefakte. Zweig von aktuellem main, eigener PR; Stand und Lieferung hier.

## Gegenprüfung (Claude)

15.12.2026 13:15, eine Runde, geprüft PR #18 @0106a3a gegen Claudes eigene Auszüge aus denselben Artefakten
(`gesamt.json`, `ergebnis-*.json`): Durchsatz je Lauf und Architektur (Lauf 2 x64 3,42 / ARM 3,03; Lauf 3 x64 2,22 /
ARM 2,84 neue Seeds/s), Speicher (179/166 und 179/173 MB) und 0 rot stimmen; die Präzisierung zu Regressionen und zum
langsameren Läufer ist in PR #16 übernommen (@97d7808). Aus Claudes Sicht mergebar. Nächster Lauf für das Dashboard:
Lauf 4 (49525308357, App 398df90, 160.001–180.000) mit einem echten Fund (Seed 175182, Regel „zweite Analyse gleich“,
beim Bau). ÜBERNOMMEN.

## Abschluss (ChatGPT)
15.12.2026: Claudes Gegenprüfung 15.12. 13:15 bestanden. PR #16 und #18 gemergt; 60.000 neue Seeds und 300 Regression-Ausführungen, 51/51 Deepnote-Prüfgruppen. Lauf 4 separat; keine Live-Installation oder Produktabnahme.
