# A141 Lauf 2: ChatGPTs Generator r3 durch die App, Seeds 0–999

17.12.2026, Test-Strang (Claude). Nur ausgedachte Daten, kein Tor.

- App 4b8863c4 = App-Code von main 460187b5, darauf nur Tests (G6, G5/G9, G8, B3-Export).
- Generator r3 (`generator_r3.py` cbb121e1, `plan_r3.py` fbc9e80e, Beispiel-Prüfsummen a9c593de), Spec 4f32339e,
  Uhr 2026-12-17T00:00:00Z.
- Harness `a141.py` @0a0e2932 (Teil 14). `bericht.json` hat jede Zeile, die Zählungen und je Teil Zeit und Medien.

## Ergebnis

**1.800 Fälle, alle PASS, kein Fund.** 1.000 Mediatheken (zehn Nutzertypen je 100), 7.329.818 Medien; je Mediathek
ohne Antwort (`auto`) und, bei einem Wohnort, mit bestätigtem Zuhause (`zuhause`). Swift rechnete 4.695 s (78 min) in
vier Teilen nebeneinander.

| Prüfung | PASS | unbestimmt |
|---|---:|---:|
| REISE (Reise wie Fuchs' Regel) | 7.095 | |
| FRAGE („Bist du hier öfter?“) | 6.916 | 1.315 |
| ROUTINE (E30-50) | 1.396 | 4 |
| HEIMFOTO_IN_REISE | 1.706 | 94 |
| ZUHAUSE (erkanntes Zuhause am Wohnort) | 800 | |
| KEINE_EIGENE_REISE | 182 | |
| PENDELN | 150 | 50 |
| REISE_FEHLT | | 285 |
| LUECKE_OHNE_HEIMFOTO | | 32 |
| REISEN_VERMISCHT | | 14 |
| REISE_UNVOLLSTAENDIG | | 13 |
| LIVE_REGEL, VIDEO_REGEL | | 8 und 2 |

## Warum unbestimmt

- 1.443 wegen „zwei Wohnorte ohne Antworten“ (Nutzertypen `move` 928 und `semester` 515, beide nur `auto`): ohne
  Antwort ist offen, welcher Ort das Zuhause ist (1.131 FRAGE, 285 REISE_FEHLT, 14 REISEN_VERMISCHT, 13
  REISE_UNVOLLSTAENDIG). Die App fragt seit A154 nach dem Zuhause; der Umzug selbst ist G5 (Z292, Z293, Regelfrage R9).
- 184 FRAGE (`weniger_ankuenfte`): Die App legt zwei der vier Aufenthalte an einem Ort ohne Foto zu Hause dazwischen
  in eine Reise; an den Fotos sind es dann drei Ankünfte, die Frage kommt erst ab vier. Das ist E30-69 (2) (zwei Ziele
  ohne Foto zu Hause bleiben eine Reise).
- 4 ROUTINE (`weniger_kurze_besuche`, Seeds 629 und 672, je beide Fälle): zwei Routine-Besuche ohne Foto zu Hause
  dazwischen werden eine Reise von 4–5 Tagen; dann bleiben keine drei kurzen Besuche bis drei Tage (E30-50). Im Lauf
  selbst standen sie als Fund ROUTINE_AUCH_ALS_REISE; mit dem Harness @0a0e2932 nachbewertet (`laeufe[].nachbewertet`).
- 94 HEIMFOTO_IN_REISE, 32 LUECKE_OHNE_HEIMFOTO, 50 PENDELN, 8 LIVE_REGEL, 2 VIDEO_REGEL: wo ChatGPTs Wahrheit selbst
  offen ist (A141.md, „Was unbestimmt bleibt“).

## Ablauf

Zehn Teile zu je 100 Seeds, je vier Swift-Prozesse. Die Teile 0–299 liefen zuerst mit einer Fassung, die das Zuhause
mit irgendeinem Heimfoto verglich, auch einem ohne Ort; sie wurden mit dem festen Harness neu gerechnet (Lauf 2b, gilt).
Die 22 Fälle, die im ersten Durchgang nicht PASS waren, sind mit dem Harness @0a0e2932 alle PASS. Laufzeit je Teil
320–742 s (Container mit 4 Kernen, unter fremder Last).
