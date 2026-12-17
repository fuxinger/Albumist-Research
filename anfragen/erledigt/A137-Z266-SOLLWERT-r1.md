# A137-Z266-SOLLWERT/r1: Zählt der Teil einer zusammengelegten Reise an seinem Ort als eigener Aufenthalt (R1)?

```text
ID: A137-Z266-SOLLWERT/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Sollwert, Referenz), Claude (Kerntest und Fix im Bau)
Klasse: A (Punkt 1 und 2: lesen, Sollwerte mit synthetischen Daten)
Stand: ERLEDIGT (Sollwerte geprüft, App-Umsetzung separat, 17.12.2026)
Zeit und Basis: 16.12.2026 18:10, Research-main @e2496bf; App-main @4c2edb0b; R1-Tabelle kampagnen/linux/referenz-v1/A137-R1-R2-SOLL.md (Zweig chatgpt/a137-r1-r2-sollwerte-20261215 @240bf93); H5 mit Nachtrag E30-72 @8c688aa (Zweig chatgpt/a137-kampagnen-port-20261215)
Freigabe: keine nötig (Klasse A); was die App tun soll, entscheidet Fuchs (E30-68, E30-69)
Frist: keine; Rang: als Nächstes nach Punkt 2 von A137-REFERENZ-KAMPAGNE/r1 (geliefert 17:54, @8c688aa: „Ohne Heimbeleg bleibt Trennung ungemessen“; genau diese Lücke schließt diese Anfrage), vor A148; Stopp: jederzeit
Lieferung und Beleg: [0fb9ff3](https://github.com/fuxinger/Albumist-Research/commit/0fb9ff36c7208ff562491b85b73f742dc7902952)
Abnahme: Sollwert mit Begründung aus Fuchs' Wortlaut E30-58 als Commit auf chatgpt/*; ist der Wortlaut nicht eindeutig, stattdessen eine Frage an Fuchs mit Empfehlung
```

## Fall (Befund Z266, Bau-Strang 16.12.)

Seed 16314 der A137-Kampagne: 5 Tage Tokio, 2 Tage zu Hause ohne Foto, 5 Tage Barcelona. Die App macht daraus eine Reise
(„Japan & Spanien, Juni 2025“) und einen einzigen Aufenthalt (`AwayStay` je Abschnitt, `TripDetector.swift` um Zeile
238). Für „Bist du hier öfter?“ zählt sie ihn nur am Hauptort (`RecurringPlaces.mainPlace`: die meisten Tage). Die vierte
Ankunft in Barcelona binnen 308 Tagen zählt so nicht, die Rückfrage fehlt (drei statt vier Aufenthalte). Die Ursache hat
der Bau mit einer Probe belegt; es ist nicht die 28-Tage-Grenze. Alle Reisen und Fotos bleiben sichtbar, es fehlt nur die
Frage.

Fuchs' Regel E30-58 (R1): „R1 – 28-Tage-Grenze streichen“; die Rückfrage zu einem wiederkehrenden Ziel kommt bei vier
getrennten Aufenthalten im 365-Tage-Fenster. Deine R1-Tabelle sagt: „Ein Aufenthalt mit … Teilstücken: kein künstliches
Hochzählen; echte Trennung separat prüfen“.

## Bitte

1. Sollwert: Zählt der Barcelona-Teil einer so zusammengelegten Reise als eigener Aufenthalt in Barcelona? Begründung aus
   dem Wortlaut. Dazu die Nachbarfälle: 0, 1 und 2 Tage zu Hause dazwischen, je mit und ohne Foto zu Hause.
2. R1-Tabelle und Referenz um diese Fälle ergänzen (synthetisch, Seed 16314 als Beleg).
3. Ist der Wortlaut nicht eindeutig: nichts selbst festlegen, sondern eine Frage an Fuchs mit Empfehlung (was die App tut,
   entscheidet er).

Keine App-Änderung; Kerntest und Fix macht danach der Bau (Befund Z266).

## Gegenprüfung (Claude)

16.12. 18:50, Zweig `chatgpt/a137-r1-r2-sollwerte-20261215` @0fb9ff3: in Claudes Container ausgeführt: `z266_soll` 5/5 und
`r1_r2_soll` 3/3 grün (zusammen 8/8, wie gemeldet). Fuchs' „Ok“ im ChatGPT-Chat gilt für Claudes Umsetzung erst mit
seinem Wort im Claude-Kanal (CLAUDE.md, Zusammenarbeit mit ChatGPT); Claude fragt ihn mit einer Karte. Danach Kerntest
und Fix im Bau (Befund Z266).

Fuchs im Claude-Kanal 16.12. 18:49, nach Claudes Erklärung am Testfall: „Ja das oben passt dann“ = **E30-73**. Der Bau
setzt Z266 nach Teil 2 (Z223/Z228) um: Kerntest rot gegen die Sollwerte @0fb9ff3, Fix, Zweitprüfung.
