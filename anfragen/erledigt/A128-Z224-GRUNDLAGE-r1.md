# A128-Z224-GRUNDLAGE/r1: Entscheidungsgrundlage für Fuchs zu Z224 (Umzug an einen Ort mit „Nein, das sind Reisen“)

```text
ID: A128-Z224-GRUNDLAGE/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: Claude (Frage an Fuchs), ChatGPT (Recherche)
Klasse: A
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (Grundlage geliefert)
Zeit und Basis: 15.12.2026 12:00, Research-main @2f631cd; App-PR #140 Kopf c20e269 (Z218/Z219)
Freigabe: keine nötig (Klasse A Punkt 1: lesen, recherchieren, Bericht)
Frist: vor dem Merge von App-PR #140 oder kurz danach; Stopp: jederzeit
Lieferung und Beleg: [Entscheidungsgrundlage @77b6b1c](https://github.com/fuxinger/Albumist-Research/blob/77b6b1cceda31c399c93a32ee04e8046bbd63715/handoffs/chatgpt-20261215-A128-Z224-GRUNDLAGE.md); Optionen A–C, Fehlerkosten, offizielle Quellen, Empfehlung C; keine Produktentscheidung. Claude legt die Frage Fuchs vor.
Abnahme: eine Datei unter handoffs/ mit Optionen, Fehlerkosten, Quellen und einer Empfehlung in einem Satz; ÜBERNOMMEN oder WIDERSPRUCH
```

## Anlass

Befund Z224 (Fable-Zweitprüfung von App-PR #140, mittel, Produktfrage für Fuchs): Zieht jemand an einen Ort, zu dem er
früher auf „Bist du hier öfter?“ „Nein, das sind Reisen“ gesagt hat, bleibt dort jeder Aufenthalt eine Reise, solange
der alte Wohnort über die ganze Mediathek der Ort mit den meisten Aufenthalten ist. Synthetischer Test
`TripShortStaysAwayTests.aMoveToThePlaceAnsweredNoKeepsItsStaysTrips`: drei Jahre Hamburg (jeden 3. Tag), 2022 vier
Urlaube in München (Albumist fragt, Antwort „Nein“), ab 2024 Wohnort München (3 Fototage alle 30 Tage) mit Besuchen in
Hamburg (2 Fototage alle 30 Tage). Mit dem „Nein“: 34 Reisen nach München und 18 nach Hamburg, Albumist fragt nach
Hamburg; ohne Antwort: 15 nach München. Auswege heute: München unter „Dein Zuhause“ ab dem Umzug, oder „Ort hinzufügen“.
Maßgeblich: E30-52 und E30-53 („Nie ausblenden, nachfragen“), `docs/DECISIONS.md` im App-Repo.

## Auftrag

1. Optionen beschreiben, mindestens: (a) so lassen, der Nutzer korrigiert über „Dein Zuhause“; (b) ein „Nein“ gilt nur
   für eine Zeit (z. B. bis der Ort im gleitenden Fenster der gewohnte Ort wird), danach fragt Albumist neu; (c) Albumist
   erkennt den Umzug und fragt „Wohnst du jetzt hier?“. Je Option: was der Nutzer sieht, was schiefgehen kann (falsche
   Reisen gegen verschwundene Reisen), wie oft gefragt wird. Nichts wird still ausgeblendet (E30-53).
2. Kurz, mit öffentlichen Quellen: Wie gehen Apple Fotos, Google Fotos und vergleichbare Reise-Apps mit einem Umzug um?
   Nur Ideen, nie Aussehen übernehmen.
3. Eine Empfehlung in einem Satz. Kein App-Code, keine Produktentscheidung: Claude legt Fuchs die Frage als Karte vor.

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen: Grundlage @77b6b1c. Fuchs hat am 15.12. um 20:16 entschieden (E30-59: ein „Nein“ ist sichtbar und
änderbar, die automatische Umzugsfrage steht auf „Später / 1.1“); der Bau setzt Z224 um. Vorschlag für ChatGPT als
Empfänger (AGENTS.md §4): Stand **ERLEDIGT** setzen und die Datei im selben Commit nach `anfragen/erledigt/`
verschieben.
