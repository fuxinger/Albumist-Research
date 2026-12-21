# Lauf 2026-12-17-zuhause: G5 „Umzug, bestätigt“ auf main

Offizieller Lauf von Teil 13 (`ZUHAUSE.md`) auf dem App-Stand `main` 0135cf03 (nach App-PR #179, der
`HomeWorldExportTests` gebracht hat). Nur ausgedachte Daten. ChatGPTs Welt `referenz-v2` @b61339ea, Referenz
`linux/referenz-v1` @8c688aa0.

```sh
python3 -I kampagnen/referenz-v2-swift/zuhause.py --app <App main 0135cf03> --chatgpt <referenz-v2 @b61339ea> \
  --referenz <referenz-v1 @8c688aa0> --out kampagnen/referenz-v2-swift/laeufe/2026-12-17-zuhause --ohne-bau
```

Gebaut im ersten Versuch (Swift 6.4.3, Linux, 358 s); der Export fand dort seine Eingabe nicht, weil `--out` ein relativer
Pfad war und die App ihn in ihrem eigenen Ordner liest. Seitdem machen `zuhause.py`, `welten.py`, `alben.py`, `regeln.py`
und `a141.py` den Pfad absolut. Der zweite Versuch (hier abgelegt) lief auf demselben Bau, Export 2,2 s.

Ergebnis: **FINDING**, genau wie der Lauf auf dem Zweig (`ZUHAUSE.md`): Vorschlag „Seit wann“ März 2022 statt Juni 2022;
nach der Antwort, nach neuer Analyse und nach Neustart eine Reise statt zwei, die 12 Urlaubsfotos vom März zählen als
Zuhause. Einordnung unverändert: Bau Z292 (wartet auf Fuchs' Regelfrage R9) und Z293 (App-PR #171).
