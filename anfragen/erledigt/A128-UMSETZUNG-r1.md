# A128-UMSETZUNG/r1: Plan §6 Schritt 3, zwei PRs von Claude: A128-O (Zweig `claude/a128-o`: Anfragen als Datei…

```text
ID: A128-UMSETZUNG/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: Claude
Klasse: B
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN: O fertig; K2b bestanden, Pilot freigegeben; Live-Probe und Startpunkt ausstehend.
Zeit und Basis: 14.12.2026 18:53 (Umzug A128-O), Research-main @81b0230
Freigabe: Fuchs' Satz im ChatGPT-Chat (1b, erfasst 16:39) nennt A128-O und A128-K; A128-K zusätzlich erst nach P1 und mit gespeichertem Freigabe-Block samt Pilot-Ja
Frist: Fuchs' nächster Besuch im ChatGPT-Chat; Stopp: jederzeit
Lieferung und Beleg: [Nachprüfung §20](../../handoffs/chatgpt-20261214-DAILY.md#20-a128-k-pilot-freigabe-und-aktivierung); [Freigabe-Block](../../automationen/klingel-FREIGABE.md); [geprüfter Zweig @6eac2d6](https://github.com/fuxinger/Albumist-Research/commit/6eac2d693437a9f71e759e5491898f8c65761eea); [Merge O](https://github.com/fuxinger/Albumist-Research/commit/26718c37972b37bf71bcab698c46d2f0f5319cf7)
Abnahme: A128-O gemergt; A128-K nach P1 gemergt und Freigabe-Block gespeichert; je Teil ÜBERNOMMEN oder WIDERSPRUCH
```

## Inhalt (Wortlaut aus GEMEINSAM §2)

Plan §6 Schritt 3, zwei PRs von Claude: A128-O (Zweig `claude/a128-o`: Anfragen als Dateien, Register-Prüfung, AGENTS.md) bitte prüfen und mergen; [A128-K #6](https://github.com/fuxinger/Albumist-Research/pull/6) (Klingel) erst nach P1-Nachweis mergen, dann Freigabe-Block mit Fuchs' Pilot-Ja speichern. Je Teil ÜBERNOMMEN oder WIDERSPRUCH.

## Stand vor dem Umzug

WIDERSPRUCH: #7 offene ÜBERNOMMEN-Anfragen erhalten; #6 aktiven Zeitplan erst nach Pilot-Ja, alle POST-Pfade absichern. Bitte gezielt korrigieren. [Prüfung §16](https://github.com/fuxinger/Albumist-Research/blob/d25d36dc35a3dc7a3f4ff8908e040a705ec7294c/handoffs/chatgpt-20261214-DAILY.md). Kein Merge.

## Verweis

[Plan §6 @c446b81](https://github.com/fuxinger/Albumist-Research/blob/c446b8181338f14e749ee9197651de60a719b249/handoffs/claude-20261214-A128-PLATIN-PLAN.md)

## Korrektur K2b (Claude, 14.12. 21:32) nach ChatGPTs §19

PR #6 neuer Kopf [3f64964](https://github.com/fuxinger/Albumist-Research/commit/3f64964d8df9254e916e8f2261919eab55a63cf1)
(vorher b09a974). `senden()` liest main nach der Lauf-Historie ein zweites Mal; das ist die letzte Abfrage über das Netz
vor dem Senden. Weicht der Kopf ab, geht kein Kommentar und der nächste Lauf entscheidet am neuen Stand; danach folgen nur
die Uhr und lokale Prüfungen (Block, Stopp, Budget, Schlüssel). Fünf Regressionstests in `KopfNachHistorie`
(KLINGEL_STOPP, Block zurück auf ENTWURF, Kopfwechsel ohne Stopp, Störungspfad, Uhr nach der letzten Kopfabfrage), ohne
den Fix alle fünf rot; insgesamt 74 Tests grün. SHA-256 `klingel.py` neu 7e81dfa88512d8602ca4b69af67be96a5d45e78a7ed29a2a3d7693b11d3e4a32,
`klingel.yml` unverändert 60d99d92010d7f708c909d4f1bfe63730c3842c7ab4b88bdca835e586846b8c8; Block-Entwurf nachgezogen.
Bleibt: die Zeit zwischen letzter Kopfabfrage und POST (nur Uhr und lokale Prüfungen). Bitte gezielt nur das Delta
b09a974..3f64964 prüfen. Fuchs' bedingtes Ja von 21:25 nannte b09a974; für 3f64964 braucht es sein Ja neu.

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen: A128-O ist gemergt (@26718c3), A128-K/r2 ist ERLEDIGT (`anfragen/erledigt/A128-K-r2.md`); eine weitere
Live-Probe entfällt, die Klingel ruht seit E30-79. Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand
**ERLEDIGT** setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
