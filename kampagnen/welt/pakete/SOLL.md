# Erde in 199 Paketen

[Auftrag und Toskana-Messwerte](https://github.com/fuxinger/Albumist-Research/blob/fcf7897ac6de43ffbf059e20184cfa56319fdf3d/handoffs/claude-20261228-AUFGABEN-6-FUER-CHATGPT.md) · [Zuständigkeit laut Teil 7](https://github.com/fuxinger/Albumist-Research/blob/fcf7897ac6de43ffbf059e20184cfa56319fdf3d/handoffs/claude-20261228-AUFGABEN-7-FUER-CHATGPT.md) · Quellen abgerufen am 28.12.2026. Die Ausarbeitung war vor der Übergabe an Claude begonnen. Sie dient als unabhängige Vergleichsrechnung. Claude behält die Entscheidung über den Schnitt.

**113,029 GB geschätzt**, davon maximal 908,381 MB in Mali. 64 Pakete liegen unter 300 MB. Bei 31 der [40 Reiseziele](../hoehen/daten.json) liegt jedes zugehörige Paket unter 300 MB. Ausnahmen sind USA, China, Russland, Kanada, Indien, Indonesien, Ukraine, Südafrika und Australien. Für sie ist der Zuschnitt ein Kompromiss mit der weltweiten Paketgrenze. Ein Paketplatz bleibt frei. Die Größen sind Modellwerte, keine Messung des ausgelieferten Archivs.

| Größe | Ergebnis |
|---|---:|
| Polygonfläche einschließlich Antarktis | 146 826 381,537 km² |
| Davon mit Straßen- oder Stadtflächen-Indiz | 15 355 613,674 km² |
| Farbe und Höhe bei 20 m | 660 B/km² auf der gesamten Fläche |
| Häuser und Straßen zusätzlich | 1 050 B/km² auf der markierten Fläche |
| Summe, einzeln auf volle Byte aufgerundet | 113 028 806 272 B |
| Größtes Paket bei 10 % Aufschlag | 999 218 977 B aufgerundet |

[Apple, Apple-hosted asset pack size limits](https://developer.apple.com/help/app-store-connect/reference/app-uploads/apple-hosted-asset-pack-size-limits/) nennt 200 Pakete und zusammen 200 GB pro App-Eintrag, plattformübergreifend. Für jedes Paket zählt die größte berücksichtigte Version. Daher vor einer Auslieferung auch frühere aktive Versionen und andere Inhalte der App berücksichtigen. 1 GB je Paket und das Reiseziel von 300 MB sind Planwerte aus dem Auftrag. Dezimale Einheiten. Die 10 % sind ein zusätzlicher Belastungstest. Kompression, Index, Wasserflächen außerhalb der Polygone, überlappende Randkacheln und die tatsächliche Dichte können die Werte verändern. Bei Zusatzdaten auf jedem km² läge das Modell über 250 GB.

## Nachschlagen und Nachbauen

[Alle Pakete](daten.json) enthalten Nummer, Namen, Gebietsliste, Gesamtfläche, geschätzte bewohnte Fläche und Byte. `einheiten` ordnet jedem Natural-Earth-Schlüssel Namen und ungeteilte Referenzfläche in km² zu. Auch kleine und umstrittene Einheiten bleiben im Index. Die Zuordnung ist rein geografisch.

- Eine Liste mit nur einem Schlüssel bedeutet die ganze Einheit. Zusätzliche Zahlen sind West, Süd, Ost, Nord in Grad, WGS84. Erst auf das Land begrenzen, dann auf das Rechteck. Süd- und Westkante eingeschlossen, Nord- und Ostkante bei der Nachbarzelle, +180° auf −180° abbilden. Bei den Polen die äußerste Kante einschließen. Mehrere Einträge werden vereinigt. Maßgeblich sind diese Grenzen, die Namen dienen der Orientierung.
- Kleine Nachbarländer sind gebündelt. Größere Einheiten wurden entlang von Längen- oder Breitengraden nach ungefähr gleicher Datenmenge geteilt. Verwaltungsgrenzen innerhalb der Länder bleiben dabei teils unberücksichtigt. Hawaii hat ein eigenes Paket. Aleuten und Tschukotka überqueren die Datumsgrenze im selben jeweiligen Regionalpaket. Bali bleibt bei Java. Die Kanaren liegen bei Westspanien. Französisch-Guayana liegt bei Suriname, die französischen Antillen bei der Karibik.
- [Natural Earth 1:10 Mio.](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/), Schichten Admin 0 Countries 5.1.1, Roads 5.0.0 und Urban Areas 4.1.0 gemäß den Versionsdateien der ZIPs. Exakte Adressen, Größen und SHA-256 stehen unter `quellen`. Flächen in flächentreuer Zylinderprojektion auf WGS84 mit Bezugsbreite 30°. Zuschnitt nach Projektion. Summe gegen alle 258 ungeteilten Einheiten kontrolliert. Bezugsgröße sind die Polygone dieses Datenstandes, keine amtliche Landflächenstatistik.
- Als Näherung für bewohntes Land zählen 0,05°-Zellen, die eine Straße oder Stadtfläche berühren. Länderzuordnung über den Zellmittelpunkt, Gewicht über geodätische Zellfläche auf WGS84, je Teilgebiet auf dessen Fläche begrenzt. Das erfasst auch Straßen ohne Bewohner und kann Dörfer und kleine Inseln auslassen. [Stadtflächen](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-urban-area/) sind generalisiert und historisch. Ein aktuellerer GHSL-Abruf scheiterte am nicht verfügbaren EU-Dienst. Für die spätere Größenmessung zuerst Mali, Angola und dicht bebaute Reiseziele prüfen.

[Rechte bei Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) „All versions of Natural Earth raster + vector map data found on this website are in the public domain.“ Für diese Geodaten sind Bearbeitung, Kauf-App und Paket möglich. Freiwilliger Herkunftshinweis im Quellenbereich. Keine Aussage über die Lizenzen der späteren Bild-, Gelände- und Gebäudeschichten.

## Lokale Prüfung

- `python3 pruefe.py` prüft Namen, Anzahl, feste Grenzen, Kostensatz, einzelne Größen, Summe und lückenlose Rechteckaufteilung ohne Doppelbelegung je Einheit.
- `python3 pruefe.py --geo ORDNER` prüft außerdem die drei Original-ZIPs mit ihren unveränderten Dateinamen und berechnet alle Flächen neu. Getestet mit NumPy 2.5.5, pyshp 3.2.0, Shapely 2.2.0, pyproj 3.8.0, Rasterio 1.5.2 (GDAL 3.12.2) und affine. Ältere Rasterisierer können Randzellen anders behandeln. In einer Vergleichsrechnung betraf das eine Zelle in Neuseeland.
- `python3 pruefe.py --negativ` setzt ein Paket auf 1 000 000 001 Byte. `python3 pruefe.py --luecke` entfernt einen Streifen aus einem Zuordnungsrechteck. Beide müssen mit Fehlercode 1 abbrechen.
