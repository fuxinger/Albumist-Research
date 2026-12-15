# A140-ZAEHLUNG-ALBEN/r1 — acht Albumthemen (Teillieferung, BLOCKIERT beim Abruf)

Basis Research @1a0af98, A139 r3 @12831d5 und Zählung A140-ZAEHLUNG/r1. Keine Bilder geladen. Lokaler DNS scheitert für commons.wikimedia.org, storage.googleapis.com und GitHub; der Webzugriff auf die Commons-Action-API liefert keinen JSON-Zählwert. Deshalb **unbekannt, nicht null Treffer**. Keine externe Zähl-Queue gestartet. Die fünf OI-CSV-Hashes aus der bereits abgenommenen Zählung sind im [Zählskript](../research/a140/count_album_labels.py) fest gepinnt. Es ermittelt exakt dieselben fünf Commons-Abfragen je Q-ID und Validation/Test-Positivunionen ohne Personenbox; Klassennamen gegen die gepinnte vollständige V7-Liste auflösen, nicht existierende Namen als null ausgeben. Proxies getrennt, nie als sichere Labels werten.

| App-ID | Wikidata-Q-ID (belegte Suchbegriffe) | OI-Kandidaten für Auflösung gegen V7 | CC0/BY/Q5/neu | Val/Test positiv/personenboxfrei |
|---|---|---|---|---|
| nature.sunset | [Q166564](https://commons.wikimedia.org/wiki/Category:Sunsets) | Sunset | unbekannt | unbekannt |
| misc.architecture | [Q12271](https://www.wikidata.org/wiki/Q12271) | Architecture, Skyscraper, Bridge, Tower, Castle, Fountain | unbekannt | unbekannt |
| misc.landmark | [Q2319498](https://www.wikidata.org/wiki/Q2319498) | Landmark, Monument, Statue, Ruins | unbekannt | unbekannt |
| misc.art | [Q838948](https://www.wikidata.org/wiki/Q838948) | Art, Painting, Museum, Graffiti | unbekannt | unbekannt |
| animal.wildlife | [Q16390140](https://www.wikidata.org/wiki/Q16390140) (Wildtier, nicht Pflanzen) | Wildlife, Deer, Fox, Bear, Elephant, Giraffe, Zebra, Lion, Squirrel | unbekannt | unbekannt |
| vehicle.motorcycle | [Q34493](https://www.wikidata.org/wiki/Q34493) | Motorcycle | unbekannt | unbekannt |
| work.construction | [Q360418](https://www.wikidata.org/wiki/Q360418) | Construction site, Crane (machine), Bulldozer, Tractor | unbekannt | unbekannt |
| home.renovation | [Q2144402](https://www.wikidata.org/wiki/Q2144402) | Renovation, Paintbrush, Toolbox, Power saw, Brick | unbekannt | unbekannt |

Die Q-IDs sind als Suchanker überprüft; Oberbegriffe/Artobjekte und Geräte sind keine semantisch vollständigen Albumwahrheiten. Beispiel: ein Traktor kann Landwirtschaft sein, Gemäldescans sind keine Kamerafotos, Werkzeug allein beweist keine Renovierung; Art- und Landmarkenfotos brauchen auch eigene Bildrechte. Q5- und Boxabwesenheit beweisen keine Personenfreiheit. Neu auf Commons = Uploaddatum, kein Nachweis der Aufnahme nach Modelltraining. Keine 300/300/300-Zusage. Negative aus Klassifikatorvorschlägen sind harte, nicht repräsentative Negative; siehe A139 r3 S-6.

**Hiking/Winter:** Wege/Pisten, Wanderschilder, Skiausrüstung und Schnee sind personenfrei messbar als Objekt-/Szenen-Diagnose; ohne unabhängiges Aktivitätslabel kein belegter Wander-/Wintersport. Beides bleibt sekundär/nicht konfirmatorisch, nicht als zusätzlicher Primärendpunkt. Gleiches gilt für Sport/Events/Restaurantbesuch. Der App-Code (42 Blätter, 12 incidental) entscheidet die **23** primären Album-Blätter, nicht die künftig gezählten Treffer. 15 bisherige plus 8 neue; 12 Suchblätter getrennt, 7 ohne konfirmatorische Aussage. Fehlende Daten bei einem Primärlabel blockieren den allgemeinen T1-Sieg, kein Umschalten auf kleinere günstige Liste. Diese Festlegung ist bereits im r3-Vertrag. 

Reproduktion: `python3 research/a140/count_album_labels.py --commons --oi-dir /pfad/zu/gepinnten-csvs` in einer zugelassenen Umgebung; fünf offizielle URLs/Hashes im [ursprünglichen Bericht](chatgpt-20261215-A140-ZAEHLUNG-r1.md). Status BLOCKIERT beim Datenabruf; vor Freeze echte Zählwerte nachliefern, Claude zählt sie unabhängig nach. Kein externer Lauf, kein Kostenstart.
