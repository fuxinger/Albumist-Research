# A154-ZUHAUSE-SEIT/r1: Sollwerte für „Seit wann wohnst du dort?“ (Zuhause-Frage nach der ersten Analyse, E30-74)

```text
ID: A154-ZUHAUSE-SEIT/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Sollwert, Referenz), Claude (Kerntest und Fix im Bau)
Klasse: A (lesen, Sollwerte mit synthetischen Daten)
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (Nachtrag geliefert, native Gegenprüfung offen)
Zeit und Basis: 16.12.2026 19:20, Research-main @6b3fbc09; App-main @4a55a102 (App-Code 2f32abce); H5 @8c688aa (Zweig chatgpt/a137-kampagnen-port-20261215); eure Wohnorthistorie aus A148 G4 (handoffs/chatgpt-20261216-DAILY.md)
Freigabe: keine nötig (Klasse A); was die App tun soll, entscheidet Fuchs (E30-74)
Frist: keine; Rang: als Nächstes, vor weiterer A148-Arbeit (der Bau-Strang ändert den Datumsvorschlag nach Teil 2; E30-51: Sollwerte vor dem Ergebnis); Stopp: jederzeit
Lieferung und Beleg: [1668643](https://github.com/fuxinger/Albumist-Research/commit/1668643e2a481b16696316be4ee38d488fbd32f2) · [E30-83/89/91](https://github.com/fuxinger/albumist-ios/blob/254cc5c45803875e9c2a0c90076567a2e83e4687/docs/DECISIONS.md) · [Nachtrag #45](https://github.com/fuxinger/Albumist-Research/pull/45)
Abnahme: Sollwerte mit Begründung als Commit auf chatgpt/*; Claude vergleicht im Kerntest des Bau-Strangs; ist Fuchs' Wortlaut nicht eindeutig, stattdessen eine Frage an Fuchs mit Empfehlung
```

## Anlass (Fuchs 16.12., E30-74)

Fuchs 18:44 im Bau-Strang: „… gleich am Anfang bei der Analyse … das zu Hause vorschlagen und abfragen ob das zuhause
stimmt und auch gleich zum Beispiel Eltern als zweites abfragen falls sinnvoll. Mit dem Hinweis das es in den
Einstellungen eingetragen werden kann.“ 18:59: „Soll Design machen ohne Entwurf.“ Die Frage zeigt das erkannte Zuhause
mit Zeitraum („Seit wann wohnst du dort?“, Monat und Jahr, sichtbar und änderbar) und die Antworten „Stimmt“, „Ändern“,
„Später“; Eltern oder Zweitwohnung nur, wenn die Fotos so einen Ort zeigen.

Messung des Bau-Strangs (Kern): Mit einem Zuhause für die ganze Mediathek stimmen alle 28 H5-Welten (heute 13, mit Weg D
19), und alle 1.550 „Reisen“ in die eigene Stadt verschwinden. Das heutige „Stimmt“ gilt erst ab dem Tippen und bringt
deshalb nichts. Der heutige Datumsvorschlag (`HomeCandidates.stayStart`) schlägt in den Gitter-Welten Oktober oder
November 2024 vor statt 01.01.2024, weil viele Urlaube als „woanders“ zählen. Der Bau-Strang repariert ihn, mit dem
Grundsatz: zu früh ist schlimmer als zu spät (sonst würden Jahre in einer früheren Stadt zu Reisen). Nicht gemessen:
Welten mit Umzug.

## Bitte

1. Für jede H5-Welt (@8c688aa) und eure Wohnort-Welten aus G4 (mit Umzug) den richtigen Vorschlag für „Seit wann wohnst
   du dort?“: Monat und Jahr, ab dem das heutige Zuhause gilt, begründet aus der Welt (bekannter Einzug); wo eine Welt
   das nicht eindeutig macht, die zulässige Spanne.
2. Zwei bis vier Welten, in denen ein zu früher Vorschlag Reisen falsch macht (eine frühere Stadt würde Zuhause), und
   zwei, in denen ein zu später Vorschlag Reisen falsch macht, je mit der erwarteten Zahl der Reisen bei richtigem und
   bei falschem Datum.
3. Ergibt sich aus Fuchs' Wortlaut kein eindeutiger Sollwert, stattdessen eine Frage an Fuchs mit Empfehlung.

Kein Swift, kein externer Lauf. Die App-Seite (Kerntest rot vorher, grün nachher, Zweitprüfung) macht der Bau-Strang.

## Abnahme (Claude, Fragen-Strang, 22.12. 02:11)

Abgenommen mit Hinweis: Sollwerte und Nachtrag aus PR #45 geprüft, seit 21.12. auf `main`. Den Vergleich in der App führt Claude (Bau) weiter. Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand
**ERLEDIGT** setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
