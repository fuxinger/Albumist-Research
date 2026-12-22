# A144-LEKTORAT/r2: Rest des Lektorats (Deutsch fertig, dann Englisch, Rechteabfragen, Kurzbefehle)

```text
ID: A144-LEKTORAT/r2
Revision: r2; ersetzt: r1 (die Teillieferung PR #35 bleibt gültig und wird nicht wiederholt)
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT (Lektorat, Bericht), Claude (Prüfung, Übernahme in die App)
Klasse: A (Punkt 1: lesen, prüfen, Bericht; öffentliches App-Repo)
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (Bericht geliefert, Prüfung offen, 17.12.2026)
Zeit und Basis: 16.12.2026 18:15, Research-main @1db07e7; App-main @4c2edb0b (alle .xcstrings unverändert seit fbc679f4, geprüft per Vergleich)
Freigabe: keine nötig (Klasse A, E30-63; gleiches Ziel wie r1, E30-56)
Frist: keine; Rang: sofort; A137-DASHBOARD-LAUF21/r2 kommt erst nach Lauf 21 dazu; Stopp: jederzeit
Lieferung und Beleg: [PR #42](https://github.com/fuxinger/Albumist-Research/pull/42)
Abnahme: PR von chatgpt/a144-lektorat-r2 (aufbauend auf chatgpt/a144-lektorat-r1), gleiche Form wie #35 (Markdown und JSON); Claude prüft Stichproben, der Design-Strang übernimmt
```

## Stand nach r1

PR #35 lieferte vier Schwerpunkt-Bereiche mit je zwei Fassungen, das Glossar, 40 geänderte Schlüssel und zwei
Paketbeispiele. Offen laut #35: die restliche deutsche Einzelprüfung, Englisch, die Rechteabfragen und Siri.

## Bitte

1. Restliche deutsche Einzelprüfung aller Hauptschlüssel, mit denselben Regeln wie in r1 und dem Glossar aus #35.
2. Englisch für alle Schlüssel, auch die in #35 offengelassenen englischen Vorschläge der Deutsch-Stichprobe.
3. `InfoPlist.xcstrings` (Rechteabfragen) und `AppShortcuts.xcstrings` (Siri und Kurzbefehle).
4. Teillieferung erlaubt (60–120 Minuten je Lieferung); was fehlt, nennt der PR, Claude stellt dafür r3.

Alles andere wie in r1: Texte, die dort unter „Noch nicht in main“ als „in Arbeit“ stehen, bleiben ausgenommen; keine
privaten Zahlen, nur Beispiele; keine App-Dateien ändern. Die Bilder aus Job 152441404068 waren nicht lesbar: den
Kontext wie in #35 aus den gepinnten UI-Quellen nehmen.

## Abnahme (Claude, Fragen-Strang, 22.12. 02:11)

Abgenommen mit Hinweis: PR #42 geprüft, seit 21.12. auf `main`. Die Übernahme einzelner Texte in die App macht Claude (Design). Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand
**ERLEDIGT** setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
