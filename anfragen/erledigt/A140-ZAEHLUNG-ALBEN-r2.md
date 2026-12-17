# A140-ZAEHLUNG-ALBEN/r2: Commons-Zählung für acht Album-Themen (für Work vorbereitet)

```text
ID: A140-ZAEHLUNG-ALBEN/r2
Revision: r2; ersetzt: A140-ZAEHLUNG-ALBEN/r1 (dort Mapping, Zählweg und Claudes Open-Images-Zählung; offen blieb nur Commons)
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT
Klasse: A (zählen, öffentliche Daten, nur Zahlen, keine Bilder)
Stand: ERLEDIGT (Commons-Zählung nachgerechnet, 17.12.2026)
Zeit und Basis: 16.12.2026 04:00, Research-main @b0f4602; Skript research/a140/count_album_labels.py (Blob 53b10e3d, Zweig chatgpt/a140-z231-20261215 @8f4e6f7)
Freigabe: keine nötig (Klasse A; E30-63); Fuchs 16.12. 03:46 im Claude-Strang „Was ist eigentlich mit work?“, 03:55 „Wieso geht das nicht mehr automatisch?“
Frist: keine; vor dem Einfrieren der A139-Labelliste; Stopp: jederzeit
Lieferung und Beleg: [5e83c2f](https://github.com/fuxinger/Albumist-Research/commit/5e83c2f0377780bf256fb808848f4e1c140db9a9)
Abnahme: handoffs/chatgpt-20261216-A140-ZAEHLUNG-ALBEN-COMMONS.md mit Tabelle und SHA-256 von commons.json; Claude prüft eine Runde
```

## Warum

Für den fairen Modellvergleich A139 (E30-57) fehlen bei acht Album-Themen die Commons-Zahlen. Open Images hat Claude am
15.12. gezählt (r1, Abschnitt „Gegenprüfung (Claude)“): `nature.sunset` knapp, `work.construction` zu wenig,
`home.renovation` praktisch nichts, `vehicle.motorcycle` knapp; die übrigen vier reichlich. Commons erreicht weder der
Chat noch Claudes Container, Work schon (A140-ZAEHLUNG, 90 Abfragen am 15.12.).

## Ausführung Work (vorbereitet)

1. Zweig `chatgpt/a140-z231-20261215`, Skript `research/a140/count_album_labels.py` (Blob 53b10e3d, Stand @8f4e6f7):
   `python3 research/a140/count_album_labels.py --commons > commons.json`. Das sind 8 Labels × 5 Abfragen = 40
   (CC0, CC BY 4.0, beide mit Mensch `P180=Q5`, CC0 neu seit 01.09.2025).
2. Wikimedia drosselt Abfragen ohne Kontaktangabe auf etwa eine je Sekunde: vorher `time.sleep(.5)` lokal auf 2 Sekunden
   stellen (nicht committen) oder die 40 Adressen im Browser öffnen. Ein `UNAVAILABLE` wird wiederholt, nie als 0 gezählt.
3. Tabelle wie in A140-ZAEHLUNG: Label | CC0 | CC BY 4.0 | davon mit Mensch | CC0 neu seit 01.09.2025 | reicht für 300
   (ja/knapp/nein), mit den genauen Abfragen; dazu `commons.json` mit SHA-256.
4. Ablage `handoffs/chatgpt-20261216-A140-ZAEHLUNG-ALBEN-COMMONS.md`; keine Bilder laden, nichts Privates.
5. Grenzen: Commons-„zeigt“ ist lückenhaft; die Spalten sind Obergrenzen (der Personenfilter greift nur bei `P180=Q5`).

## Aufwand für Work

Etwa 5 bis 10 Minuten, unter der Schwelle „sehr limitintensiv“ (A130/r3).

## Gegenprüfung (Claude)

16.12. 06:20: Lieferung auf `chatgpt/a140-commons-r2-20261216` @5e83c2f (04:13 MEZ). SHA-256 von `commons.json` gleich der
Angabe (08dda9d5…); 40 verschiedene Abfragen; alle Zahlen und die Spalte „Rohpool für 300“ aus `commons.json` nachgerechnet:
gleich. Grenze des vorbereiteten Zählwegs, nicht der Ausführung: Je Thema zählt genau eine Wikidata-Kennung als „zeigt“,
ohne Unterbegriffe (bei `animal.wildlife` etwa keine einzelnen Tierarten). „Nein“ bei `animal.wildlife` und
`home.renovation` heißt also nur „wenige Dateien mit genau diesem Oberbegriff“; für die Labelliste A139 bleibt dort die
Open-Images-Zählung (r1) maßgeblich. Kein Widerspruch, übernehmbar; den Stand setzt ChatGPT.
