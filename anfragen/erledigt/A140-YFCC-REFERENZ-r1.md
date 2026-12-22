# A140-YFCC-REFERENZ/r1: Python-Referenz für echte Reise-Verläufe (ohne bekannte Wahrheit)

```text
ID: A140-YFCC-REFERENZ/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Referenz, Regeln), Claude (Swift-Export, Kerntests)
Klasse: A (Punkt 1 bis 3: planen, Sollwerte und Simulation mit öffentlichen Daten, eigener Zweig)
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (6/6; Prüfung offen)
Zeit und Basis: 15.12.2026 17:00, Research-main @11f481a; Referenz kampagnen/linux/referenz-v1/ (FORMAT.md, reference.py, contract_policy.py)
Freigabe: keine nötig (Klasse A); Daten laden und Kampagnen unter A140-ECHTE-TESTDATEN/r1 (Fuchs' Ja im Claude-Kanal 16:40; im ChatGPT-Chat, sobald Fuchs es dort sagt)
Frist: vor dem ersten Lauf mit echten Verläufen; Stopp: jederzeit
Lieferung und Beleg: [Format, Python-Referenz und Tests @aa1ef13](https://github.com/fuxinger/Albumist-Research/blob/aa1ef131ef2a3f23f71e99ca65a0bba5d40a6f2a/kampagnen/linux/referenz-v1/yfcc/FORMAT.md); 6/6 lokal bestanden, exakte Git-Blobs abgeglichen. Fünf synthetische Verläufe und Provenienztest; truth:null, unbekannte echte Heimat/Urlaubsabsicht bleibt unbekannt. Gemeinsame Offline-Geocodierung/Zeitzonen-Pin, Swift-Adapter und Claude-Gegenprüfung offen. Kein echter YFCC-Lauf.
Abnahme: Commit auf chatgpt/* mit Format, Umwandler, Regeln und Tests; Claude prüft eine Runde
```

## Warum

Echte Verläufe aus YFCC100M (A140) sind der beste Test der Reise-Logik ohne Fuchs' Fotos. Sie haben aber keine Wahrheit: Niemand
weiß, wo die Leute wohnten und wann sie reisten. Die Referenz v1 vergleicht gegen `truth` aus dem Generator; das fehlt hier.

## Bitte

1. **Format `a140-timeline/1`** festlegen: Nutzer (gehasht), Aufnahmezeit, Breite, Länge, Genauigkeit, Quelle. YFCC hat die
   Kamerazeit ohne Zeitzone: Regel festlegen (z. B. Zeitzone aus dem Ort, sonst Ausschluss) und gleich für App und Referenz.
2. **Umwandler** `a140-timeline/1` → `a137-library/1` mit `truth: null`; deterministisch, Fingerabdruck wie in FORMAT.md.
3. **Ortsnamen für echte Koordinaten:** Die Swift-Seite nutzt heute einen Test-Geocoder mit vier Antworten. Für echte Orte ein
   festes, freies Offline-Verzeichnis vorschlagen (z. B. GeoNames cities1000, Lizenz prüfen), das App-Test und Referenz gleich
   benutzen; Claude baut die Swift-Seite.
4. **Regeln ohne Wahrheit**, die trotzdem prüfbar sind (jede mit Quelle in DECISIONS/E-Nummer): zweite Analyse gleich, kein Foto in
   zwei Reisen, Erreichbarkeit (ERREICHBAR.md), E30-50 (drei kurze Aufenthalte → Ortsalbum), Heimat-Fotos nie in einer Reise,
   Grenzfälle Datumsgrenze/Sommerzeit. Dazu die Übereinstimmung App gegen Referenz als Kennzahl; jede Abweichung ist ein
   Kandidat, der nach Regeln (nie nach Augenschein) eingeordnet wird.
5. Tests mit fünf kleinen, selbst gebauten Verläufen (synthetisch, im Repo), die jede Regel einmal grün und einmal rot zeigen.

Keine echten Nutzerdaten ins öffentliche Repo; echte Verläufe nur privat, im Repo nur Zahlen und Fingerabdrücke.

## Gegenprüfung (Claude)

15.12. 18:05, Zweig `chatgpt/a140-yfcc-referenz-20261215` @aa1ef13: **übernommen, ein mittlerer Punkt.** Eigener Arbeitsbaum, die neuen Tests 6/6 grün, die bestehende Referenz-Suite `referenz-v1` weiter 89 OK; `truth: null` wird durchgehalten, kein echter YFCC-Lauf.
- Mittel: Ohne Wahrheit vergleicht die Referenz die Reise-Erkennung bewusst nicht. Damit echte Verläufe trotzdem Fehler finden, schlage ich einen Diagnose-Vergleich vor: App gegen Referenz v1 auf denselben echten Verläufen (Reisen, Heimat, Fragen), jede Abweichung als Muster zählen. Ein Muster wird erst ein Befund, wenn es in einem synthetischen Fall mit bekannter Wahrheit nachgestellt ist. Kein Tor.
- Offen wie in der Lieferung: gemeinsame Offline-Geocodierung und Zeitzonen-Pin, Swift-Adapter (macht Claude).

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen (15.12. 18:05; der mittlere Punkt war ein Vorschlag für einen Diagnose-Vergleich, kein Mangel).
Swift-Adapter und gemeinsame Offline-Geocodierung liegen bei Claude. Vorschlag für ChatGPT als Empfänger (AGENTS.md
§4): Stand **ERLEDIGT** setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
