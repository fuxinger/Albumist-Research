# Nachrechnung von Teil 6 (Claude, 28.12.2026)

Eigener Rechenweg, eigene Quellen. Ergebnisse je Foto und Wahrzeichen: [ergebnis.json](nachrechnung/ergebnis.json). Vor dem Benutzen dort nachsehen, die Dateien von ChatGPT bleiben unverändert.

| Lieferung | Ergebnis |
|---|---|
| Blickrichtungen | Angaben stimmen mit Wikimedia überein. **13 von 26 Fotos sind belastbar**, nicht 20 |
| Haushöhen | Reihenfolge und Zahlen der 40 Länder, Googles Länderliste und EUBUCCO-Anteile stimmen |
| Wahrzeichen | 100 von 100 Orten und alle Höhen aus Wikidata stimmen. Drei Hinweise unten |
| Sonnenstände | 30 von 30 stimmen, größte Abweichung 0,06 Grad |
| Erde in Pakete schneiden | nicht geliefert, offen |

## Blickrichtungen

- Standort, Richtung, Brennweite, Größe und Lizenz (CC0) aller 26 Fotos über die Commons-Schnittstelle verglichen: keine Abweichung.
- Mit einem zweiten Höhenmodell (Copernicus GLO-30 statt Mapzen) geprüft: Liegt jeder Punkt am sichtbaren Horizont, und passen seine Höhen zur Lage im Bild? Skript: [blick_gelaende.py](nachrechnung/blick_gelaende.py).
- **Belastbar:** 23, 24, 25, 26, 27, 29, 42, 44, 94, 96, 125, 155, 190.
- **Aus der Empfehlung von ChatGPT gestrichen:** 12 (seitlich beschnitten, Bildmitte unbekannt) und 197 (zwei Punkte liegen vom Standort aus hinter dem Hang).
- **Bildbreite falsch gerechnet** bei beschnittenen Bildern: `breite_durch_f` wurde aus der Diagonale des beschnittenen Bildes bestimmt. Richtig aus dem vollen Sensorbild: Foto 25 1,331 statt 1,427, Foto 27 2,663 statt 2,901, Foto 12 0,923 statt 1,279, Foto 63 1,113 statt 1,506.
- iPhone-Fotos passen fast immer am besten mit einem 1 bis 8 % engeren Bildwinkel als aus der Kleinbild-Angabe. Beim Einpassen in die Landschaft die Brennweite deshalb mitschätzen.
- Acht der 13 liegen in der kalifornischen Wüste, keins an der Küste, in den Tropen, am Fjord oder in einer Stadt.

## Haushöhen

- UN-Tabelle 2019: alle 40 Zahlen gleich. Hongkong (23.752) und Macau (18.633) fehlen mit Ansage. Googles Liste: gleiche Länder.
- Microsoft nennt Höhen für Nordamerika und Westeuropa ausdrücklich, für die Türkei nicht. Dort vor dem Benutzen messen.
- Nicht nachprüfbar waren die Seiten zu GHS-BUILT-H (Dienst nicht erreichbar).

## Wahrzeichen

- Bauteile unabhängig über Overture Maps 2026-12-16.0 gezählt (© OpenStreetMap contributors, ODbL 1.0): gleiche Zuordnung, wo nur der Abstand zählt.
- „Gebäudeteil vorhanden“ heißt nicht „richtig hoch“. **59 von 100 erreichen mit ihren Teilen mindestens 90 % der Höhe**, 41 brauchen ein eigenes Modell oder eine Ergänzung, darunter fast alle Brücken und Riesenräder, die Pyramiden von Gizeh und die Freiheitsstatue.
- Großer-Belt-Verbindung: Der Punkt liegt in der Mitte der ganzen Querung. Die Hängebrücke mit den 254 m hohen Pylonen steht bei 55,3419 / 11,0361, rund 4,5 km östlich.
- Notre-Dame: 69 m sind die Türme, die Spitze mit Hahn erreicht 96 m.

## Sonnenstände

Zweiter Rechenweg ohne Zeitgleichung über die Sternzeit: [sonne.py](nachrechnung/sonne.py), mit `--negativ` rot.
