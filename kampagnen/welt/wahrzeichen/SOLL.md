# Hundert Wahrzeichen mit besonderer Silhouette

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/3bb3a5cd0367c927cc6aff12e2d1e732a8754eb3/handoffs/claude-20261228-AUFGABEN-6-FUER-CHATGPT.md) · alle Abrufe am 28.12.2026. **66 lokale positive Befunde, 34 ohne zugeordneten Treffer.** Auch ein Treffer kann nur einen Sockel oder eine Aussichtsplattform abdecken. Für alle 100 bleibt ein pauschaler Gebäudekasten ungeeignet.

[Datensatz](daten.json) · `orte` und `osm` über Wikidata-ID verbinden. Namen und WGS84-Koordinaten aus den verlinkten Wikidata-Revisionen (P625). Die Grundform bezeichnet die prägende Silhouette, z. B. Bogen für einen Torbau. Auswahl nach Form und Geografie, keine Besucherstatistik.

## Höhen richtig lesen

Meter, teils gerundet. Je Objekt eigene Fundstelle. Vorrangig P2048, bevorzugter Rang vor normalem, veraltete Aussagen ausgelassen. Alternativen können Teilhöhen, andere Epochen oder abweichende Bezugspunkte sein. Bezug und Einzelnachweise gehen vor. Bei fehlender eindeutiger Bezugsangabe sind Werte unsicher und nur für eine Plausibilitätsprüfung gedacht. Insbesondere bei Brücken nicht als lichte Höhe einsetzen. Für den Tokio-Turm nennt der Betreiber 333 m, für The Shard 309,6 m. Beide widersprechen der jeweiligen Wikidata-Angabe, die im Datensatz erhalten bleibt.

## Was wurde in OSM gezählt?

Pro Ort ein eigener [Kartenausschnitt](https://wiki.openstreetmap.org/wiki/API_v0.6#Retrieving_map_data_by_bounding_box:_GET_/api/0.6/map), URL, Byte und SHA-256 der Antwort in JSON. Keine Rohdaten im Repository. Live-Antworten ändern sich. Ausgehend von P625 mit ca. 111195 m/Grad und Längenkorrektur cos(Breite) ein Quadrat ±130 m geladen. Wege aus Knoten, geschlossene Ringe als Flächen, Relationen näherungsweise aus verfügbaren Außenwegen gebildet. Entfernung zur Geometrie, nicht zum Flächenschwerpunkt.

- Bis 130 m Abstand nach [building:part](https://wiki.openstreetmap.org/wiki/Key:building:part) ungleich no mit numerischem [height](https://wiki.openstreetmap.org/wiki/Key:height) gesucht. Alleinige Stockwerkszahl, min_height und Höhe am Gesamtbau zählen nicht. `teilhoehe` ist der nächste OSM-Tag im Ausschnitt, auch wenn der Treffer verworfen wurde.
- Zuordnung bis 4 m als räumliches Indiz. Weiter entfernte Treffer einzeln auf Gebäudeumriss, Benennung oder charakteristische Anordnung geprüft. So zählen etwa die Pylone der Öresundbrücke und die Tribünen des Maracanã. Nachbarobjekte beim Titusbogen, Luxor und Hong Kong Observation Wheel zählen nicht.
- Die Zuordnung ist eine Schätzung, besonders bei überlagerten Grundrissen. „Nein“ bedeutet keinen am Bezugspunkt gefundenen und zugeordneten Teil. Lange Brücken, über die Abfrage hinausreichende Ringe, Innenhöfe und ungenaue Objektpunkte können Befunde verfälschen. Kein vollständiger 3D-Nachweis.

`python3 pruefe.py` prüft Umfang, Formenspektrum, Fundstellen, Abfragegrenzen und Konsistenz der gespeicherten Befunde offline. `python3 pruefe.py --negativ` erzeugt eine doppelte ID und scheitert. Keine automatische Kontrolle der Sachrichtigkeit aller Quellen.

## Rechte

Die Panorama-Fundstelle ist vorsorglich **für jeden Ort** angegeben. Damit sind auch moderne Urheber ohne bekannte Lebensdaten erfasst. [Commons-Länderübersicht](https://commons.wikimedia.org/wiki/Commons:Freedom_of_panorama) als Einstieg, kein Rechtsrat. Fotoausnahmen erlauben nicht automatisch einen kommerziell vertriebenen 3D-Nachbau. Kunst am Bau und Beleuchtung separat prüfen.

[Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) „Creative Commons Zero“. Strukturierte Daten kommerziell und im Paket nutzbar. Andere Quellen dienen nur einzelnen Maßangaben, keine übernommenen Texte oder Bilder. © OpenStreetMap contributors. [OSMF](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines) „you must attribute OpenStreetMap“. Kommerzielle Verwendung möglich. OSM-Teil als [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) getrennt halten, sichtbare Zuordnung mit Lizenzlink in Ansicht, mitgelieferten Daten und Quellenbereich. Abgeleitete Datenbanken unter ODbL zugänglich machen, bei technischen Einschränkungen parallele offene Fassung bereitstellen.
