# Farbluftbilder für den Reisefilm · Teil 12 Nr. 2

29.12.2026 · [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/a4f6bb066701a3fe337a5acc7735abb2f369e736/handoffs/claude-20261229-AUFGABEN-12-FUER-CHATGPT.md) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/57f97d52482b37c57468452db61daf8438522860) · [asien-rest.json](https://github.com/fuxinger/Albumist-Research/blob/57f97d52482b37c57468452db61daf8438522860/kampagnen/bilder/asien-rest.json)

Von 21 Ländern hat **Australien** einen belegten Treffer für den Reisefilm. In neun Ländern bleiben zwölf Angebote unklar. In elf Ländern ergab die begrenzte Suche keinen passenden freien Fund. Die Liste enthält je Land die geprüften Links in `geprueft`. Das Abrufdatum gilt für alle Belege. Ein fehlender Wert (`null`) lässt die betreffende Eigenschaft offen. Nur Melbourne kommt zur Gegenprüfung für den Einsatz infrage.

## Melbourne

[City of Melbourne, 2019 Aerial Imagery](https://discover.data.vic.gov.au/dataset/2019-aerial-imagery) gibt die Gemeindegrenze als Abdeckung an. Das RGB-Mosaik von ArborCarbon entstand aus Aufnahmen vom 2. und 3. Februar 2019. Die 5 cm beziehen sich auf das Raster des Mosaiks. Die Bodenabtastung der Kamera liegt je nach Band zwischen 6 und 25 cm. Den übrigen Großraum ausklammern.

Im Lizenzfeld steht „CC BY“. Der Herausgeber verlinkt im folgenden Feld den [Lizenztext 4.0](https://creativecommons.org/licenses/by/4.0/legalcode). Die [Kurzfassung](https://creativecommons.org/licenses/by/4.0/) erlaubt „Adapt — remix, transform, and build upon the material for any purpose, even commercially.“ Quelle und Urheber nennen, Lizenz verlinken, Veränderungen kennzeichnen. Die Nennung im JSON ist ein Vorschlag.

Der öffentliche Link unter „Download“ führt direkt zur ECW-Datei (6 GB, MGA Zone 55), ohne Schlüssel in der URL. Diesen Verweis habe ich aus der Seite ausgelesen. Die Datei selbst blieb ungeöffnet. Claude prüft vor Einsatz den Abruf, die Abdeckung und die Nennung am Original.

## Weitere australische Gebiete

| Region und Stadt | Ergebnis der Einzelprüfung |
|---|---|
| New South Wales und Sydney | [NSW Imagery](https://www.data.nsw.gov.au/data/dataset/nsw-imagery) kombiniert mehrere Jahrgänge und Auflösungen. Der [Kartendienst](https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery/MapServer) nennt auch Fremdmaterial. Für Sydney fehlen eindeutige Herkunft und Auflösung. Beim [Stadtarchiv](https://archives.cityofsydney.nsw.gov.au/pages/copyright) gelten je Objekt eigene Rechte, darunter NC und ND. |
| Victoria und Melbourne | Der kommunale Datensatz ist oben belegt. Für [Vicmap Imagery](https://www.land.vic.gov.au/maps-and-spatial/spatial-data/vicmap-catalogue/vicmap-imagery) nennt der Staat einen Bezugsweg über den Handel. Die Stadtlizenz gilt nur für die dokumentierte Fassung. |
| Tasmanien und Hobart | [LIST](https://www.thelist.tas.gov.au/app/content/data/geo-meta-data-record?detailRecordUID=58f8fc22-26fa-4084-ad37-c169f5935e3e) nennt CC BY 3.0 Australia und meist 10 oder 25 cm für Teilflächen je Flugsaison. Für eine konkrete Saison und Fläche fehlen eindeutige RGB- und Auflösungsangaben. [Hobart](https://www.hobartcity.com.au/Services/City-maps) beschreibt die Kartenansicht, ohne die freie Ausgabe des Bildrasters zu belegen. |
| Südaustralien und Adelaide | [Mapland](https://www.environment.sa.gov.au/topics/science/mapland/aerial-photography) berechnet Auszüge nach Dateigröße. Für [Adelaide](https://location.sa.gov.au/LMS/Reports/ReportMetadata.aspx?p_no=2605) bilden RGBI-Aufnahmen mit 7,5 cm von 2018 die Grundlage eines Vegetationsindex. Die Herausgabe der zugehörigen Farbbilder ist dort offen. |
| Northern Territory und Darwin | [NT Visualiser](https://www.ntlis.nt.gov.au/metadata/export_data?metadata_id=2DBCB771210A06B6E040CD9B0F274EFE&type=html) bestätigt unbeschränkten Zugang innerhalb der Regierung. Für die [Darwin-Karte nach Zyklon Tracy](https://territorystories.nt.gov.au/10070/442464/0) fehlt der Nachweis eines frei nutzbaren Farbrasters. |

Die TERN-Einträge für [Kakadu](https://portal.tern.org.au/metadata/35b183bc-f5f8-4bdd-8607-af425042f49e), [Okehampton Bay](https://portal.tern.org.au/metadata/f730ca11-d53e-400c-9c84-0042fecd9410) und [Calperum Mallee](https://portal.tern.org.au/metadata/39de90f5-49e3-4567-917c-cf3e3bc93086) nennen CC BY 4.0. Der [TERN-Leitfaden](https://ternaus.atlassian.net/wiki/spaces/TERNSup/pages/2630255247/Accessing%2BTERN%2BData%2Bin%2BQGIS) verlangt für den direkten Zugriff auf entfernte Cloud-GeoTIFFs einen API-Schlüssel. Einzelne WMS sind öffentlich. Für diese drei Mosaike ließ sich kein anonymer Abruf des konkreten Farbrasters belegen. Bei Calperum ist ein WMS verlinkt, die Bereitstellung des 1-cm-RGB-Mosaiks darüber bleibt offen.

## Neun Länder mit offenen Fragen

| Land | Was zur Nutzung fehlt |
|---|---|
| Thailand | Das Land Development Department beschreibt Farborthofotos für rund 90 % des Landes. Aus dem Maßstab lässt sich keine Pixelgröße ableiten. Unklar bleiben Lizenz und Zugang. |
| Indonesien | Das Lizenzfeld für Bali 1993 ist leer. Für die zusätzlichen RGB-Mosaike der Mangroven bei Cirebon auf Java fehlt im ausgewerteten Text die Pixelgröße. |
| Philippinen | OpenDronePH nennt Registrierung, LiPAD Anfragen. Das Masbate-Archiv enthält verschiedene Produkte. Die Bedingungen und Auflösung der Einzelbilder bleiben offen. |
| China | Shenzhen listet digitale Orthofotos und unterscheidet öffentliche Bereitstellung und Anträge. Die Beschreibung der Karte von Macau belegt kein freies Bildprodukt. Für Hongkong sind 192 Kacheln mit 25 cm belegt. [Ziffer 3](https://portal.csdi.gov.hk/csdi-webpage/doc/TNC) nennt kommerzielle Nutzungen und Bedingungen, darunter eine Freistellung. Bearbeitung und RGB bleiben offen. |
| Tansania | Die Behörde auf Sansibar listet Unguja und Pemba unter Vektordaten. Die 7 cm und Jahre sind Titelangaben. Für Isimila fehlen belastbare technische und rechtliche Angaben im ausgewerteten Eintrag. |
| Chile | SECTRA nennt für Groß-Santiago 2012 Echtfarbe und 16 cm, ohne im Eintrag eine Lizenz für die ECW-Blöcke anzugeben. |
| Peru | Für Machu Picchu belegt der Katalog offenen Zugang zu Kartendiensten. Rechte, Auflösung und Farbe bleiben offen. |
| Costa Rica | Das Registro Nacional belegt die Festlandabdeckung. San Carlos listet WMS und WMTS. Pixelgröße, Farbkanäle und Lizenz für die Serie 2014–2017 fehlen. |
| Dominikanische Republik | Das [IGN](https://ign.gob.do/el-instituto-geografico-nacional-jose-joaquin-hungria-morell-ign-jjhm-pone-a-disposicion-centro-de-descarga-con-los-documentos-y-archivos-de-la-primera-fase-del-proyecto-cartografi/) kündigt kostenlose Orthofotos im Norden mit 30 cm für Städte und 1,5 m für Provinzen an. [Lizenz und Nennung](https://descargas.ign.gob.do/LicenciaUso_IGN_JJHM.pdf#page=2) sind belegt. 2023 ist nur ein Beispiel. Das Downloadportal lieferte einen Verbindungsfehler. Farbkanäle, Aufnahmejahr und anonymer Zugang bleiben offen. |

## Elf Länder ohne passenden freien Fund

| Land | Wesentlicher Ausschlussgrund an den im JSON verlinkten Stellen |
|---|---|
| Indien | Die Landesmission beschreibt ein Vorhaben. Der IIT-Campus in Gujarat steht unter CC BY NC 3.0. Sentinel-2-Ausschnitte und die kleinteiligen Ravi-Aufnahmen belegen kein geeignetes Landschaftsraster. |
| Vietnam | Gebührentabelle für Luftbildprodukte, Bestellwege und technische Normen. Keine belegte freie Farbausgabe. |
| Malaysia | JUPEM zeigt als eingeschränkt gekennzeichnete Muster. Sarawak listet beschränkten Verkauf. Die Studie aus Sabah belegt keine offene Rasterausgabe. |
| Singapur | Für die allgemeine offene Lizenz der SLA fehlt ein passendes Bildprodukt. Die Nutzung der OneMap-API erfordert Registrierung. |
| Sri Lanka | Verkaufskatalog und Angaben zur Herstellung aus Farbluftbildern der Nordprovinz 2010/11. Kein passendes offenes Angebot belegt. |
| Vereinigte Arabische Emirate | Schardscha nennt Gebühren. Die übrigen Stellen beschreiben Vermessungsarbeiten oder ein 3D-Objekt. |
| Ägypten | Kartenverkauf, geologische Karten, Berichte und Panoramen. Kein belegtes offenes RGB-Orthofoto. |
| Marokko | Schwarzweiß-Orthofotopläne, kostenpflichtige Aufnahmen und kleine Bildausschnitte für die Klassifikation. |
| Tunesien | Flugdienst, kommunale Vorhaben und Gebietsgrenzen. Kein freies Bildprodukt belegt. |
| Kenia | Bildantrag, Forschungsbericht und Aufnahmen von Straßen aus. Kein freies Luftbildraster belegt. |
| Kuba | Berichte über Befliegungen, Atlas und landwirtschaftliche Auswertung ohne offene Rasterlieferung. |

## Prüfung

Öffentliche Metadaten, Dienstbeschreibungen, Lizenztexte und teilweise indexierte Auszüge der Originalseiten ausgewertet. Ein Negativbefund gilt für die geprüften Stellen. Im JSON sind nur Länder mit `ergebnis = frei` für die weitere Prüfung vorgesehen.

Python prüfte JSON, Datum, 21 Länder in Reihenfolge, Felder, Status, Mengen, Auflösungen und URL-Syntax. 79 Prüflinks, 82 unterschiedliche URLs aus Prüf-, Lizenz- und Datenfeldern. Alle 79 Prüflinks mit den erfassten Belegen abgeglichen. Die vier Zitatfelder aus drei Quellen stimmen nach Vereinheitlichung der Leerzeichen und Zeilenumbrüche überein. Das Lizenzfragment des IGN gilt für beide Auflösungen. Ergebnisdatei am Liefercommit unverändert zurückgelesen und erneut geprüft.

Kein vollständiger HTTP-Test. Keine Bilddaten geladen, keine Kartenkacheln abgerufen, keine Konten angelegt, keine Anträge abgeschickt, keine App-Tests oder externen Rechenläufe. Gegenprüfung und Übernahme liegen bei Claude.
