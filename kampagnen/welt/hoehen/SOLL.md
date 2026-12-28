# Haushöhen für 40 Reiseziele

Alle Quellen am 28.12.2026 abgerufen. [UN Tourism, International Tourism Highlights, Ausgabe 2025](https://mekongtourism.org/wp-content/uploads/2026/05/2026-international-tourism-highlights-2025-edition.pdf) · regionale Tabellen, Spalte 2019, absteigend. Das letzte gemeinsame Vorpandemiejahr vermeidet fehlende neuere Werte etwa für die VAE. Hongkong und Macau nicht separat gezählt. Taiwan als eigenes statistisches Ziel. Unterschiedliche Reihen (TF Touristen, VF Besucher, TCE Gäste in Gemeinschaftsunterkünften) schränken Vergleiche ein. Kein aktuelles Beliebtheitsranking.

**Entscheidung** für eine Kauf-App einschließlich offline weitergegebener Pakete. Ja gilt für nutzbare Einzelobjekte oder passende Rasterwerte unter den unten genannten Auflagen. Nein bedeutet keine verlässliche Einzelhöhe, selbst wenn eine kommerzielle Nutzung erlaubt ist. Auswahl nach Dachdetails, dann Einzelobjekt, Raster und zuletzt Quartiermittel. Kein weltweiter Vollständigkeitsanspruch. Stand und Genauigkeit der ausgewählten Quelle siehe Kürzel, landesweite Fehler unbekannt, wo der Herausgeber keinen passenden Wert nennt. Die Links führen zum Download oder zur Dateiauswahl. Keine App-Freigabe.

Die Spalte Google folgt ausschließlich der [2.5D-Länderfrage des Herausgebers](https://sites.research.google/gr/open-buildings/temporal/). Vollständige Codeliste in [daten.json](daten.json), Druckfehler „V GB“ zu VGB normalisiert. Kein Beleg für einzelne Kacheln. EU-% aus [Tabelle 1](https://www.nature.com/articles/s41597-023-02040-2), vor Lizenzfilter, gerundet. Der Prozentsatz beschreibt erfasste Einträge, keine Landesabdeckung. GHS als Reserve für alle Länder, Urban Atlas nur nach Prüfung des Stadtumrisses.

**Ausschlüsse und Versionsfallen**

- [GlobalBuildingAtlas](https://github.com/zhu-xlab/GlobalBuildingAtlas) „CC BY-NC 4.0 height maps“. Höhen und LoD1 aussortieren. Die offene Polygonvariante hilft dafür nicht. [Code](https://github.com/zhu-xlab/GlobalBuildingAtlas/blob/main/LICENSE) „MIT License with Commons Clause Restriction“ ist keine Datenlizenz.
- [Microsoft, ältere Diskussion](https://github.com/microsoft/GlobalMLBuildingFootprints/issues/130) „alongside ODbL“ gegenüber [aktuellem README](https://github.com/microsoft/GlobalMLBuildingFootprints) „CDLA Permissive 2.0“. Ein Nutzerbeitrag belegt keine Lizenz. Keine Übertragung auf Altdateien. [EUBUCCO Downloads](https://eubucco.com/data/download/v0.1) „ITA_1-OTHER-LICENSE-CC-BY-NC“ trotz offener Hauptdateien.
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) „even commercially“. Hinweise im Quellenbereich und im jeweiligen Paket mitliefern. Vor Druck oder Vertrieb die Lizenz der konkreten Datei prüfen, insbesondere bei gemischten Quellen. Keine NC- oder ND-Datei übernehmen.

`python3 pruefe.py` prüft Zuordnung, Reihenfolge und Länderabgleich. `python3 pruefe.py --negativ` behauptet fälschlich Google-Abdeckung für Marokko.

| Rang | Ziel | Google | EU-% | Download | Ja/Nein | Begründung |
|---:|---|---|---:|---|---|---|
| 1 | France | nein | 98 | [F](https://www.data.gouv.fr/datasets/bd-topo-r) | ja | Gebäudehöhe, Nullwerte ausschließen. |
| 2 | Spain | nein | 95 | [E](https://eubucco.com/data/download/v0.1) | ja | Gefüllte Höhen nutzen, Definition pro Quelle prüfen. |
| 3 | United States of America | nein | – | [M](https://bfppub.blob.core.windows.net/%24web/2026-11-12/dataset-links.csv) | ja | Nur belegte Treffer, −1 und Lücken verwerfen. Lokale Höhenquote offen. |
| 4 | China | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 5 | Italy | nein | 69 | [E](https://eubucco.com/data/download/v0.1) | ja | Gefüllte Höhen nutzen, Definition pro Quelle prüfen. Abruzzen gesperrt. |
| 6 | Türkiye | nein | – | [M](https://bfppub.blob.core.windows.net/%24web/2026-11-12/dataset-links.csv) | ja | Nur belegte Treffer, −1 und Lücken verwerfen. Lokale Höhenquote offen. Release 28.02.2025 nennt Türkei, Höhenanteil unbekannt. |
| 7 | Mexico | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 8 | Thailand | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 9 | Germany | nein | 66 | [D](https://geodaten.bayern.de/opengeodata/OpenDataDetail.html?pn=lod2) | ja | Dachform in Bayern. Sonstige Länder einzeln prüfen. |
| 10 | United Kingdom | nein | – | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. |
| 11 | Austria | nein | 7 | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. |
| 12 | Japan | nein | – | [J](https://front.geospatial.jp/plateau_portal_site/) | ja | Nur abgedeckte Kommunen nach Archivprüfung. |
| 13 | Greece | nein | 5 | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. |
| 14 | Malaysia | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 15 | Portugal | nein | 4 | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. |
| 16 | Russian Federation | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 17 | Canada | nein | – | [M](https://bfppub.blob.core.windows.net/%24web/2026-11-12/dataset-links.csv) | ja | Nur belegte Treffer, −1 und Lücken verwerfen. Lokale Höhenquote offen. |
| 18 | United Arab Emirates | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 19 | Poland | nein | 100 | [E](https://eubucco.com/data/download/v0.1) | ja | Gefüllte Höhen nutzen, Definition pro Quelle prüfen. |
| 20 | Netherlands | nein | 100 | [N](https://3dbag.nl/en/download) | ja | Rekonstruierte Dachflächen statt Blockhöhe. |
| 21 | Viet Nam | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 22 | India | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 23 | Saudi Arabia | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 24 | Korea, Republic of | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 25 | Croatia | nein | 1 | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. |
| 26 | Hungary | nein | 3 | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. |
| 27 | Indonesia | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 28 | Denmark | nein | 0 | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. |
| 29 | Czechia | nein | 8 | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. Prager Sonderdatei nicht einmischen. |
| 30 | Singapore | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 31 | Ukraine | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 32 | Morocco | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 33 | Egypt | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 34 | Taiwan Pr. of China | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 35 | Switzerland | nein | 100 | [S](https://www.swisstopo.admin.ch/de/landschaftmodell-swissbuildings3d-3-0-beta) | ja | Dachgeometrie, Betastand. |
| 36 | Ireland | nein | 13 | [U](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download) | nein | Nur im abgedeckten Stadtkern und als Blockhöhe, keine Dachform. |
| 37 | South Africa | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 38 | Australia | nein | – | [H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH) | nein | Nur Quartiermittel. Kein belastbarer Objektbestand in dieser Auswahl. |
| 39 | Tunisia | ja | – | [G](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1) | ja | Als Näherung am Grundriss, nur getrennte Dachflächen. Keine Hochhäuser extrapolieren. |
| 40 | Belgium | nein | 100 | [E](https://eubucco.com/data/download/v0.1) | ja | Gefüllte Höhen nutzen, Definition pro Quelle prüfen. |

### G · [Google Open Buildings 2.5D](https://console.cloud.google.com/storage/browser/open-buildings-temporal-data/v1)

2016–23, jährlich · 0,5 m Raster, effektiv 4 m, 0–100 m relativ. MAE 1,5 m nur in Nordamerika, Europa und Japan evaluiert. Keine lokale Fehlergarantie. „CC BY-4.0“ Urheber und Quelle, Lizenzlink, Änderungen und vorhandene Hinweise in der App und im Paket, keine einschränkende Weitergabe. Wahl statt ODbL dokumentieren. Sentinel-2-Hinweis übernehmen. [Beleg 1](https://sites.research.google/gr/open-buildings/temporal/) · [Beleg 2](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_Research_open-buildings-temporal_v1)

### E · [EUBUCCO](https://eubucco.com/data/download/v0.1)

v0.1 · Publikation 2023 · Grundriss, Höhe je Objekt. Variable Definition. Tabelle 1 misst Füllgrad des Feldes im Bestand, keine Meterfehler. „Open Data Commons Open Database License (ODbL) v1.0“ Nur ODbL-Hauptdatei. EUBUCCO und Quellen nennen, ODbL verlinken, Ableitung unter ODbL maschinenlesbar anbieten. Abruzzen NC entfernen. Prag BY-SA separat auslassen. [Beleg 1](https://dev-docs.eubucco.com/latest/license/) · [Beleg 2](https://www.nature.com/articles/s41597-023-02040-2) · [Beleg 3](https://opendatacommons.org/licenses/odbl/1-0/)

### M · [Microsoft Global ML Building Footprints](https://bfppub.blob.core.windows.net/%24web/2026-11-12/dataset-links.csv)

Index 12.11.2026 · Polygonmittel in m, −1 fehlt. Keine einheitliche Höhenfehlerzahl im README gefunden. Confidence gilt dem Grundriss. „CDLA Permissive 2.0“ Mit Daten und Änderungen vollständigen CDLA-Text beilegen. Nur für diese Ausgabe. [Beleg 1](https://github.com/microsoft/GlobalMLBuildingFootprints) · [Beleg 2](https://cdla.dev/permissive-2-0/)

### H · [GHS-BUILT-H](https://human-settlement.emergency.copernicus.eu/download.php?ds=builtH)

R2023A, Bezugsjahr 2018 · 100 m, mittlere Nettohöhe ANBH. Keine Einzelhausgenauigkeit. Zellenmittel. „Creative Commons Attribution 4.0 International (CC BY 4.0)“ Urheber und Quelle, Lizenzlink, Änderungen und vorhandene Hinweise in der App und im Paket, keine einschränkende Weitergabe. JRC-Datenzitat übernehmen. [Beleg 1](https://human-settlement.emergency.copernicus.eu/GHSLhowToCite.php) · [Beleg 2](https://human-settlement.emergency.copernicus.eu/ghs_buH2023.php)

### U · [Urban Atlas Building Block Height](https://land.copernicus.eu/en/products/urban-atlas/building-height-2012?tab=download)

2012 · 10 m Raster, Stadtkerne von 870 Städten. Blockmodell, lokale Validierung prüfen. Keine garantierte Objektgenauigkeit. „full, open and free access“ Copernicus Land Monitoring Service, Produkt, Bezugsjahr und Bearbeitung sichtbar nennen. [Beleg 1](https://land.copernicus.eu/en/data-policy)

### D · [LoD2 Bayern](https://geodaten.bayern.de/opengeodata/OpenDataDetail.html?pn=lod2)

laufend, wöchentlich aktualisiert · 3D-Gebäude mit generalisiertem Dach. BKG für Deutschland überwiegend 1 m, in Bayern bei generalisierten Dächern auch >1 m. „CC BY 4.0“ Urheber und Quelle, Lizenzlink, Änderungen und vorhandene Hinweise in der App und im Paket, keine einschränkende Weitergabe. Bayerische Vermessungsverwaltung nennen. [Beleg 1](https://gdz.bkg.bund.de/index.php/default/digitale-geodaten/sonstige-geodaten/3d-gebaudemodelle-lod2-deutschland-lod2-de.html)

### F · [IGN BD TOPO](https://www.data.gouv.fr/datasets/bd-topo-r)

Spezifikation 3.5, 2025 · Gebäudevektor, hauteur. 0 kann unbekannt sein. Kein pauschaler vertikaler Fehler angesetzt. „Licence Ouverte / Open Licence version 2.0“ IGN, Quelle, letzte Aktualisierung angeben, Bearbeitung kennzeichnen. [Beleg 1](https://geoservices.ign.fr/sites/default/files/2025-08/DC_BDTOPO_3-5.pdf#page=78) · [Beleg 2](https://www.data.gouv.fr/pages/legal/licences/etalab-2-0)

### N · [3DBAG](https://3dbag.nl/en/download)

laufender Download, lokaler Stand variabel · Gebäudeteile bis LoD2.2. Rekonstruktion, kein einheitlicher Meterwert belegt. „CC BY 4.0“ Urheber und Quelle, Lizenzlink, Änderungen und vorhandene Hinweise in der App und im Paket, keine einschränkende Weitergabe. 3DBAG, 3D geoinformation research group und 3DGI nennen. [Beleg 1](https://docs.3dbag.nl/en/copyright/) · [Beleg 2](https://docs.3dbag.nl/en/schema/layers/)

### S · [swissBUILDINGS3D](https://www.swisstopo.admin.ch/de/landschaftmodell-swissbuildings3d-3-0-beta)

3.0 Beta · 3D-Vektor mit Dach. ±30–50 cm in Lage und Höhe laut swisstopo. „Eine Quellenangabe ist Pflicht.“ © swisstopo in Darstellung und Weitergabe. Eigene Nutzungsbedingungen. [Beleg 1](https://www.swisstopo.admin.ch/de/nutzungsbedingungen-kostenlose-geodaten-und-geodienste)

### J · [PLATEAU](https://front.geospatial.jp/plateau_portal_site/)

Stadt und Jahr je Archiv · CityGML, LoD je Teilgebiet. Keine landesweit einheitliche Höhenzusage belegt. „CC BY4.0、ODC BY、ODbL“ Nur kommunale CC-BY-4.0-Ausgabe nach Prüfung der Einzeldatei. Urheber und Quelle, Lizenzlink, Änderungen und vorhandene Hinweise in der App und im Paket, keine einschränkende Weitergabe. [Beleg 1](https://www.mlit.go.jp/plateau/faq/)
