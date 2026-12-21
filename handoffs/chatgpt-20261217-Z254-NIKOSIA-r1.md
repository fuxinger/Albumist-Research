# Z254-NIKOSIA/r1 – Offline-Grenze an der Ledra-Straße

**Befund.** Die Warnung „Nordzypern“ setzt südlich des Ledra-Übergangs plausibel zu früh ein. Der in der ausgelieferten Karte berechnete Nordrand der Pufferzone schneidet 33,36150° O bei **35,171603° N**. Bis zum kartierten südlichen Kontrollpunkt sind es etwa **326 m** in Nord-Süd-Richtung. Die im Auftrag beobachtete erste endgültige Antwort bei 35,17250° N liegt rund **227 m** südlich desselben Kontrollpunkts. Die Angabe „rund 250 m“ ist als Größenordnung für diese beobachtete Antwort plausibel. Der Kontrollpunkt dient als Ortsbezug, seine Lage definiert keine vermessene Pufferzonengrenze.

## Ortsbezug und Quellen

| Referenz | Breite N | Länge O | Aussage |
|---|---:|---:|---|
| OpenStreetMap, südlicher Kontrollpunkt | 35,17454° | 33,36144° | Ledra Street, Fußgängerübergang |
| OpenStreetMap, nördlicher Kontrollpunkt | 35,17528° | 33,36157° | Lokmacı, etwa 82 m weiter nördlich |
| App, Südrand der Pufferzone am Meridian | 35,155988° | 33,36150° | Punkt aus der ausgelieferten Geometrie |
| App, Nordrand der Pufferzone am Meridian | 35,171603° | 33,36150° | identisch mit der Südkante des Nordzypern-Polygons |

Die beiden OSM-Punkte stammen aus derselben Datenquelle. UNFICYP bestätigt unabhängig den Ledra-Übergang und beschreibt die Pufferzone in Teilen der Altstadt als nur wenige Meter breit. Die unabhängige Feldstudie von Martínez, Madureira und Kukoleca zeigt den Übergang in der Pufferzone in Abbildung 1. Die ausgewerteten UN- und Studienkarten liefern an diesem Meridian keine separat überprüfbaren numerischen Kantenkoordinaten. Auch bei den etwa 82 m zwischen den beiden Kontrollpunkten bleibt deshalb offen, wo genau die beiden Linien der Pufferzone liegen.

Abruf 17.12.2026. [OSM Süd](https://www.openstreetmap.org/node/271051414) · [OSM Nord](https://www.openstreetmap.org/node/6553059561) · [UNFICYP](https://unficyp.unmissions.org/en/about-buffer-zone) · [Feldstudie, Abbildung 1](https://ris.utwente.nl/ws/portalfiles/portal/504948998/madureira_eva.pdf#page=7)

## App-Daten und Reproduktion

- [world.albumistmap am App-Pin fbc679f4](https://github.com/fuxinger/albumist-ios/blob/fbc679f4/Sources/AlbumistWorldMap/Resources/world.albumistmap), Git-Blob `598648c0e5d122f3640c8b194181e1d8d247efba`. SWM1, 4.393 Gebietseinträge, 11.925 Ringe. Der Generator verwendet Natural Earth 1:10m Admin-0 Countries und Admin-1 States and Provinces. Er verlinkt auf den beweglichen Upstream-Zweig, eine exakte Upstream-Ausgabe ist damit nicht aus dem Generator belegbar. Koordinatenraster 0,00001° (rund 1,1 m in Nord-Süd-Richtung), Vereinfachungstoleranz 0,003° (rund 333 m). Das Koordinatenraster beschreibt die Speicherung. Es ist kein Genauigkeitsnachweis. [Generator](https://github.com/fuxinger/albumist-ios/blob/fbc679f4/scripts/worldmap/build_world_map.py) · [Natural Earth](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/) · [Public Domain](https://www.naturalearthdata.com/about/terms-of-use/)
- Die Git-Bytes wurden dekodiert und die Strecken bei 33,36150° O mit den betreffenden Polygonringen geschnitten. Das geteilte Segment von (35,16189° N, 33,31526° O) nach (35,17434° N, 33,37453° O) ergibt 35,171603° N. Nord-Süd-Differenzen sind mit 111.000 m pro Breitengrad angenähert. Der App-Quellcode priorisiert enthaltene Polygone. Er prüft weitere Länder im 1.500-m-Randbereich und setzt bei einem als umstritten bekannten Gebiet eine endgültige neutrale Zuordnung. Der Zahlenvergleich reproduziert die **Geometrie** und plausibilisiert den gemeldeten App-Wert. Ein Swift-Lauf fand hier nicht statt. [OfflineWorldMap.swift](https://github.com/fuxinger/albumist-ios/blob/fbc679f4/Sources/AlbumistCore/Places/OfflineWorldMap.swift) · [DisputedAreas.swift](https://github.com/fuxinger/albumist-ios/blob/fbc679f4/Sources/AlbumistCore/Places/DisputedAreas.swift)
- Die Pufferzone im App-Blob ist auf diesem Nordsüd-Schnitt rund **1,73 km** breit. Das ist die Ausdehnung des groben App-Polygons am Meridian, keine Vermessung der Zone. Dieselbe Datei zeigt in der Umgebung einen Nordrand zwischen 35,16919° N bei 33,35° O und 35,17931° N bei 33,38° O. Das belegt die abgebildete Linienform, noch keinen jeweiligen Fehler gegenüber der Wirklichkeit. Auch andere schmale oder dicht benachbarte Grenzen können durch das vereinfachende Verfahren verschoben oder zusammengezogen werden. Für andere Grenzen wurde kein bestimmter Versatz gemessen.

## Empfehlung

Z254 als bekannte Grenze der Offline-Zuordnung dokumentieren. Im Ledra-Bereich bei widersprüchlicher oder grenznaher Offline-Geometrie „Gebiet unklar“ ausgeben, bis zwei getrennte, genauer belegte Pufferzonenkanten zur Verfügung stehen. Den Effekt mit südlichem und nördlichem Kontrollpunkt, einem Punkt zwischen beiden und Nachbarschnitten prüfen. Für einen späteren lokalen Datenausschnitt zuerst amtliche oder UN-Geometrie mit nachgewiesenen Weitergaberechten suchen. OSM wäre eine Alternative mit Attribution und Prüfung der ODbL-Pflichten für ausgelieferte Datenbanken. Eine höhere Stützpunktdichte allein korrigiert keinen Fehler in der Ausgangsgeometrie. [OSM-Lizenz](https://www.openstreetmap.org/copyright)
