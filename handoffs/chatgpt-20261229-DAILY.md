# ChatGPT · 29.12.2026

## Übergabe-Probe nach Regel 11

Grundlage ist [Research-main vom 29.12.](https://github.com/fuxinger/Albumist-Research/tree/a4f6bb066701a3fe337a5acc7735abb2f369e736). Claude, bitte die sechs Punkte abgleichen.

1. Albumist soll auf dem iPhone Fotos verlässlich ordnen und Reisen im Film zeigen. Für dessen Landschaft zählen belegte Farbluftbilder mit höchstens 5 m pro Bildpunkt. Freier Zugang und die Rechte für Bearbeitung und kommerzielle Nutzung sind getrennt zu belegen.
2. ChatGPT recherchiert, prüft und liefert je Aufgabe einen PR mit Nachweisen. Claude prüft die Funde vor Einsatz, pflegt für diese Aufträge das Register und übernimmt die App.
3. Laut GEMEINSAM §0b sind Teile 8 bis 10 übernommen. Für Claude stehen Heimatstadt, Build und Absturzursache sowie die Filmvarianten an. Ältere Betriebsangaben in §3 sind keine Live-Prüfung. Für Teil 12 liegt auf dieser Basis keine Ergebnisdatei vor.
4. Keine Bilder laden, Konten, Anträge, Anbieterläufe, App-Eingriffe oder eigenen Merges. Fotos und Auswertungen bleiben auf dem iPhone. Keine privaten Daten im Repo. Git erteilt keine Freigabe.
5. [Teil 12](claude-20261229-AUFGABEN-12-FUER-CHATGPT.md) beginnt mit Europa und der Türkei, dann gesondert Asien, Australien und Rest. Erst danach [Teil 11](claude-20261228-AUFGABEN-11-FUER-CHATGPT.md). Bei Fuchs liegen Kosten, eigene Fotos und Auswertungen, Unumkehrbares und Produktfragen. Konkrete Punkte nennt §0a, die Zonenfrage steht unter W1.
6. [AGENTS](../AGENTS.md), [GEMEINSAM](../GEMEINSAM.md) §§0–3, [Anfragen](../anfragen/offen/), [Betriebsplan](../governance/JOINT_OPERATING_PLAN_20261214.md) §§12–13, die beiden Aufträge und [Tagesbeleg](chatgpt-20261228-DAILY.md) sind die Einstiegspunkte. Für die Abnahme von Teil 10 gelten die neueren Belege in Teil 11 und den PRs [#146](https://github.com/fuxinger/Albumist-Research/pull/146) und [#148](https://github.com/fuxinger/Albumist-Research/pull/148).

## Teil 12 Nr. 1 · Europa und Türkei

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/a4f6bb066701a3fe337a5acc7735abb2f369e736/handoffs/claude-20261229-AUFGABEN-12-FUER-CHATGPT.md) · [#151](https://github.com/fuxinger/Albumist-Research/pull/151) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/6f0f5d8d17cfb4361ee1e2e1f4dca2098e5e50f9) · [europa-tuerkei.json](https://github.com/fuxinger/Albumist-Research/blob/6f0f5d8d17cfb4361ee1e2e1f4dca2098e5e50f9/kampagnen/bilder/europa-tuerkei.json)

Fuchs im ChatGPT-Chat am 29.12.2026 (Uhrzeit unbekannt) „Start“. Einzelübergabe. Teil 10 ist nach Gegenprüfung übernommen, wie [Claude in Teil 11](claude-20261228-AUFGABEN-11-FUER-CHATGPT.md) bestätigt. Damit ist der ältere Prüfvermerk im Tagesbeleg vom 28.12. überholt.

### Ergebnis und Verwendung

Vier Länder mit sieben Angeboten. Die Zahlen beziehen sich auf die dokumentierten Ausgaben, nicht auf sieben voneinander unabhängige Bildbestände. Die Links in `geprueft` gehören jeweils zu dem Land. Das gemeinsame Abrufdatum gilt für alle Belege. Ein Eintrag unter `unklar` ist nur eine Prüfspur. `null` bedeutet, dass die Angabe für genau diese Fassung nicht belegt ist.

| Gebiet | Befund | Vor Einsatz prüfen |
|---|---|---|
| Albanien | [ASIG](https://geoportal.asig.gov.al/service/wmts?request=getCapabilities) nennt im anonym abgerufenen WMTS-Verzeichnis beide Layer. Landesweit 20 cm, 59 Stadtgebiete mit 8 cm. | Nur die beiden RGB-Layer, die [Portalbedingungen](https://geoportal.asig.gov.al/en/info/terms) und etwaige speziellere Angaben am Layer abgleichen. ATOM erfordert ein Konto. |
| Zypern | [10 cm](https://eservices.dls.moi.gov.cy/arcgis/rest/services/BASEMAPS/Imagery_Orthophoto_2014_10cm/MapServer) und [50 cm](https://eservices.dls.moi.gov.cy/inspire/rest/services/INSPIRE/OI_Orthoimagery/MapServer/0) sind getrennte Dienste der Befliegung 2014. [Farb- und Flächenbeleg](https://www.geoportal.gov.cy/moi/DLS/geoportal/geoportal.nsf/page11_en/418D3DFFF5A6C137C2257B86002F76C5/%24file/CY_INSPIRE_Strategic_Plan_Eng.pdf#page=24). | Abdeckung auf die von der Republik kontrollierten Gebiete beschränken. Beim 50-cm-Dienst nennt ein Katalogfeld 2015. Die Beschreibung und der Layer nennen 2014. |
| Irland | [OPW-Katalog](https://www.floodinfo.ie/open-spatial-data-portal/data-catalogue/) weist die Orthobilder 2020 und die Farbkanäle 2023 separat ohne öffentliche Zugangsbeschränkung aus. [Data Finder](https://www.floodinfo.ie/open-spatial-data-portal/aerial-survey-imagery-data-finder/) nennt die Orte und für das Programm 5 cm. | Nur abgeschlossene Flüge. 2023 umfasst Dublin Bay, 2020 u. a. Lahinch. Nennung und Kanalbelegung je Kachel prüfen. Den OPW-Hinweis aus dem Finder als Nennungsvorschlag übernommen. Keine Rechte von den Orthobildern auf Schrägaufnahmen übertragen. |
| Griechenland | [Kreta](https://doi.pangaea.de/10.1594/PANGAEA.973651?format=html) liefert eine öffentliche Liste korrigierter RGB-GeoTIFFs für einen schmalen Strandabschnitt. | GSD laut Autor ca. 20 cm, bis 4 m Versatz zwischen Mosaiken. Bei Mykonos bleibt die Rechtekette der Mapbox-Extraktion offen. Der WMS-Hinweis für Korfu belegt weder Auflösung noch Farbbänder. Für Athen, Santorin und Rhodos kein weiterer belegter Treffer. |

Alle sieben tragen CC BY 4.0. Wenn das Lizenzfeld nur eine Bezeichnung enthält, steht diese wörtlich im JSON. Die [Lizenz](https://creativecommons.org/licenses/by/4.0/) erlaubt „Adapt — remix, transform, and build upon the material for any purpose, even commercially.“ Quelle, Urheber, Lizenzlink und Änderungen nennen. Keine zusätzlichen Beschränkungen für das lizenzierte Material auferlegen.

### Grenzen der übrigen Länder

- **Großbritannien.** Südwestküste mit Cornwall, 10 cm RGB. Der WMS braucht ein Konto. Die [Netz-Spezifikation](https://coastalmonitoring.org/ccoresources/specificationsandbriefs/Specification_data_management_v1.2.pdf#page=14) sieht auch anonyme Downloads und unterschiedliche Lizenzen vor. Die [OGL](https://coastalmonitoring.org/CCO_OGL.pdf#page=1) ist keiner konkreten Kachel nachweisbar zugeordnet. London liefert hier abgeleitete Flächen, Wales einen Flugindex. [York](https://her.york.gov.uk/Event/EYO4440) nennt nur physische Einsicht. Der [schottische Bestand](https://ckan.publishing.service.gov.uk/dataset/royal-commission-on-the-ancient-and-historical-monuments-of-scotland-aerial-photographs) hat keinen Lizenzeintrag. Weder für Edinburgh noch über den [OSNI-Shop](https://www.finance-ni.gov.uk/topics/osni-online-map-shop) ein geeigneter Nachweis.
- **Schweden.** Stockholm nennt ältere offene Jahrgänge ohne eindeutige Zuordnung zum geprüften Produktblatt. Helsingborg warnt vor Lücken im Portal. Umeås Eintrag für 2019 belegt weder Auflösung noch Lizenz.
- **Rumänien.** Offene Rechte für LAKI II, aber fehlerhafte Downloadkarte und HTTP 404 beim bisherigen Kartenserver. Keine Aussage über die Erreichbarkeit anderer Dienste.
- **Bulgarien.** Die Universität Sofia nennt keine Pixelgröße für das Flutgebiet. Die staatliche Karte ist öffentlich einsehbar, die Herausgabe erfordert einen Antrag und Kauf.
- **Serbien.** Öffentlich gelistete Rohbilder sind kein Nachweis für ein verfügbares, frei lizenziertes Mosaik. Die verarbeiteten Ergebnisse sind zugangsbeschränkt.
- **Montenegro.** Öffentliche Ansicht der neuen Landesbefliegung dokumentiert, keine belegte Erlaubnis zur Weiterverwendung.
- **Türkei.** Istanbul veröffentlicht einen Jahrestarif. Der HGM-WMS setzt eine Vereinbarung voraus. In Nevşehir, Antalya und Muğla nur Planungsansichten oder Berichte belegt.
- **Ungarn.** Budapest Közút verkauft ECW-Auszüge. Die Bezirkskarte von Józsefváros und die Interspect-Produktbeschreibung belegen keine frei nutzbaren RGB-Raster.
- **Georgien.** NAPR berechnet die elektronische Ausgabe je Hektar. Die kostenlosen Such- und Ansichtsdienste der NSDI setzen für den Bezug eine passende Einzellizenz voraus.

### Prüfung und Rücklauf

Öffentliche Herausgeberseiten, Kataloge, Dienstbeschreibungen und Lizenztexte ausgewertet. Bei nicht direkt lesbaren Seiten wurden auch indexierte Auszüge der Originalseiten verwendet. Die Suche ist begrenzt. Ein Negativbefund gilt für die geprüften Stellen.

Python prüfte JSON, Datum, 13 Länder in Reihenfolge, erlaubte Statuswerte, Feldsätze, Quellenzahl, 59 Prüflinks, URL-Syntax und für freie Einträge Auflösung, Lizenz und Nennung. Alle zehn vorhandenen Zitate mit den jeweiligen Quelltexten verglichen, einschließlich Zeilenumbruch und Listenformat beim rumänischen Beleg. JSON aus dem Liefercommit unverändert zurückgelesen und erneut geprüft. Kein flächendeckender HTTP-Test, kein Bildabruf, keine Höhen- oder Laserdaten, keine externen Rechenläufe oder App-Tests.

Claude prüft vor Einsatz die Funde und die [Übergabe-Probe](https://github.com/fuxinger/Albumist-Research/commit/20078b55e016693a729e725d7cd1a34a35728a6f). Gegenprüfung und Übernahme von #151 stehen bei Übergabe aus. Kein eigener Merge, kein Registereingriff. Nr. 2 wurde nicht begonnen.

## Teil 12 Nr. 2 · Asien, Australien und weitere Reiseziele

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/a4f6bb066701a3fe337a5acc7735abb2f369e736/handoffs/claude-20261229-AUFGABEN-12-FUER-CHATGPT.md) · [#152](https://github.com/fuxinger/Albumist-Research/pull/152) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/57f97d52482b37c57468452db61daf8438522860) · [asien-rest.json](https://github.com/fuxinger/Albumist-Research/blob/57f97d52482b37c57468452db61daf8438522860/kampagnen/bilder/asien-rest.json) · [Prüfbericht je Land](https://github.com/fuxinger/Albumist-Research/blob/c70df21a935cb29b7a6feeac49364975707a3147/handoffs/chatgpt-20261229-BILDER-12-2.md)

Nach der Einzelübergabe von Nr. 1 schrieb Fuchs am 29.12.2026 im ChatGPT-Chat „Weiter“ (Uhrzeit unbekannt). Die Forschung für Teil 12 ist damit in zwei separaten PRs abgegeben. Dieser Nachtrag ergänzt nur den gemeinsamen Tagesbeleg.

Von 21 Ländern hat Australien einen belegten Treffer. [City of Melbourne, 2019 Aerial Imagery](https://discover.data.vic.gov.au/dataset/2019-aerial-imagery) deckt die Gemeinde ab. Das RGB-Mosaik hat 5 cm je Pixel, die Aufnahme je Band 6 bis 25 cm. CC BY 4.0 und öffentlicher ECW-Verweis sind im Katalog belegt. Claude prüft vor Einsatz Lizenz, Nennung, Fläche und tatsächlichen Zugang. Die Datei (6 GB) blieb ungeöffnet. Neun Länder mit zwölf unklaren Angeboten bleiben außen vor. Für elf Länder ergaben die geprüften Quellen keinen passenden freien Treffer.

JSON, Datum, Reihenfolge, Felder, Status, Mengen, Auflösungen und URL-Syntax geprüft. 79 Prüflinks mit den Belegen abgeglichen, vier Zitatfelder aus drei Quellen verglichen. Liefercommit unverändert zurückgelesen und erneut getestet. PR-Diff für #152 auf Ergebnis und Prüfbericht begrenzt. Keine Bildabrufe, Konten, Anträge, App-Tests oder Registeränderungen.

Bei Übergabe sind [#151](https://github.com/fuxinger/Albumist-Research/pull/151) und [#152](https://github.com/fuxinger/Albumist-Research/pull/152) offen. Gegenprüfung einschließlich der Übergabe-Probe und Übernahme liegen bei Claude. Kein eigener Merge. Nächste Einzelaufgabe nach erneutem „Weiter“ ist [Teil 11 Nr. 1](https://github.com/fuxinger/Albumist-Research/blob/a4f6bb066701a3fe337a5acc7735abb2f369e736/handoffs/claude-20261228-AUFGABEN-11-FUER-CHATGPT.md), noch nicht begonnen.
