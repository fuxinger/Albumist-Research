# Teil 49 · Wo sich echte Dächer finden lassen

1. **[Ferrara](https://dati.comune.fe.it/it/dataset/potenziale-solare-edifici/resource/4e392349-84c4-449c-a2e8-63fc3f15da76)** gibt für einzelne Dachflächen Neigung und Richtung an. Im Höhenraster fanden sich 58 geneigte, annähernd ebene Dachstücke. IT-01 bis IT-04.
2. **[Griechenland](https://www.statistics.gr/el/2021-build-tables)** zählt Dächer für 13.586 Siedlungen. In Oia sind 1.029 von 1.030 Dächern flach, in Kalambaka nur 435 von 2.628. GR-01.
3. **[San Pa Tong](https://api.openaerialmap.org/meta/5d0522ab73de290005853a99)** in Thailand zeigt einen Dachfirst im Höhenmodell und im Farbfoto. Zwei Schnitte durch dasselbe Dach ergeben auf beiden Seiten rund 33 Grad. TH-01 bis TH-03.
4. **[Zagreb](https://data.gov.hr/ckan/dataset/zg3d-gradska-cetvrt-donji-grad-2022/resource/76467467-5239-45ef-a6af-c78a2644576a)** liefert in zwei Bezirken mindestens 283 Objekte mit zwei Dachseiten am selben First. Die Höhen stecken im FGDB-Format. Im geprüften GeoJSON von Donji Grad stehen alle Höhenkoordinaten auf 0. HR-01 und HR-02.
5. **[Melbourne](https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/2020-building-footprints)** weist für 11.424 Bauwerkskennungen jeweils eine eindeutige Dachart aus. Bei weiteren 7.091 kommen mehrere Formen vor. AU-01.

## Womit sich der erste Test lohnt

**Italien · 4,3 % der Reisetage.** Ferraras Solarkarte meldet 252.953 Teilflächen. Von 300 abgerufenen Polygonen waren 133 im Höhenausschnitt auswertbar. Bei 125 lag die Fläche im Median mehr als 2,5 m über Grund. 58 davon waren über 10° geneigt und wichen im quadratischen Mittel weniger als 40 cm von einer Ebene ab. Bei 41 dieser 58 Flächen weicht die errechnete Neigung höchstens 5° von der Karte ab. Beide beruhen auf denselben Höhendaten. Für den [Dachleser](../dachleser/BERICHT.md) erst getrennte Häuser als Vergleichsmenge reservieren.

**Türkei · 2,9 %.** Auf Bozcaada sind rote Walm- und Satteldächer sichtbar (SAR-01). In Elbistan verdeckt Schnee Teile der Dächer (FARBE-01). Für Konya sind 1.952 Flugfotos und zehn Passpunktdateien gelistet. Eine Zugangsprüfung verhinderte die Bildprobe (TR-01/02). Die Universität Yıldız nennt 1,7 Milliarden Punkte für Davutpaşa. Hier wäre eine Sondererlaubnis nötig (TRPLUS-01).

**Indien · 2,0 %.** In Singhnagar zeigt ein Farbbild mit etwa 5 cm Rasterweite Dachterrassen (IN-02). In Bhavanipuram liegen Dachflächen rund 6 bis 11 Rastereinheiten über der Straße. Die Zählung von 2011 nennt neun Dachmaterialgruppen für 640 Distrikte. Beide Quellen brauchen eine Rechteklärung (IN-04 und IN-03). Material allein verrät keine Dachneigung.

**Thailand · 1,9 %.** Die beiden Schnitte in San Pa Tong liegen 8,66 m auseinander. Das Geländemodell steigt dort ins Dach. Zum Bestimmen der Gebäudehöhe deshalb zuerst eine freie Stelle auf der Straße prüfen.

**Griechenland · 1,8 %.** Jede der neun Gebietsebenen in Tabelle 9 von 2021 ergibt 4.285.084 Gebäude. Die Anteile helfen beim Schätzen je Ort. Die Zuordnung zu einzelnen Häusern fehlt. Eigene Auswertung und Übersetzung nach [ELSTAT, www.statistics.gr](https://www.statistics.gr/el/2021-build-tables). ELSTAT trägt dafür keine Verantwortung.

Auf den **Philippinen** stützen Farbaufnahmen die gemessenen Profile in Lupang Arenda, Dumaguete und Batad (PH-01 bis PH-06). In Boracay zeigte die Probe nur eine Kante. Portugals Festland und alle neun Azoreninseln haben Laserdaten im Katalog. Die Kacheln blieben ungeprüft.

## Weitere Zutaten

- **Luftbilder.** `bildproben` in [FUNDE.json](FUNDE.json) verknüpft 21 geprüfte Farbaufnahmen mit bis zu 1 m Rasterweite aus allen acht gesuchten Ländern. Das amtliche Bild aus México zeigt zwei rote Dächer, stammt aber von 2007.
- **Fassaden.** Elf verortete Originalfotos aus den fünf Ländern eignen sich als Beispiele. Die größere dänische Schrägbildserie bleibt ungeprüft.
- **Bäume.** 13 geprüfte CC0-Modelle decken alle neun Namen ab. Eichen und Affenbrotbaum nur aus der Ferne zeigen. Bei der Akazie die Bodenplatte entfernen.
- **Klang.** Zwölf Aufnahmen für acht Motive vollständig gehört, davon fünf nur als Vorschau. Beim Marktaufbau nur Sekunde 48–62 verwenden, bei der Straßenbahn in Lissabon 101–124. In diesen Ausschnitten war weder Sprache noch Musik erkennbar. Schnitt am Original kontrollieren (TON-07/09).
- **Sechs Bildideen.** Schneereste am Hang, späterer Blattaustrieb in der Höhe, trübe Zuflüsse, feuchte Ufer, derselbe Wind für Fahnen und Baumkronen sowie spiegelndes Watt. FILM-01 bis FILM-06 nennen je eine Quelle. Noch ohne Datenprobe.

## Stand am 2. Januar 2027

[Quellenliste](FUNDE.json) mit 162 Einträgen. 130 haben laut Quelle offene Lizenzen, davon 102 ein Probenprotokoll. Auch Vorschauen, Dateiköpfe und negative Ergebnisse zählen als Probe. 32 Fälle stehen mit Ansprechstelle in `anfrageliste`. Bei DBT-01, TR-05 und SE-02 fehlt ein belegbarer Lizenztext. Unbelegte Werte bleiben `null`. `zugang_pruefen` verzeichnet gesondert Hürden beim Abruf.

[Übergabeprobe](https://github.com/fuxinger/Albumist-Research/blob/d14b8352466f5d6c9fb8a0f57ba3c7538de5ea9f/handoffs/daechersuche/BERICHT.md) · [Messstand](https://github.com/fuxinger/Albumist-Research/tree/ff922d7bb9162f2685ed30c5894fb34739786ea0/handoffs/daechersuche) · `python3 pruefen.py` kontrolliert die Liste ohne Netz. Ferraras Neigungen, die Zählungen für Griechenland, Indien und Melbourne sowie die Firstpaare in Zagreb erneut geprüft. Keine Anfrage verschickt. Keine Übernahme in die App. Gegenprüfung durch Claude offen. Ein Zuwachs bei den Reisetagen ist bisher unbelegt.

## Suchen ohne belastbares Ergebnis

- ISTAT, TÜİK und Thailands NSO lieferten keine offene Dachformtabelle je Gemeinde. In Umbrien spricht der Typcode für Vordächer, im Piemont fehlen Höhen.
- Sieben Capella-Proben aus allen fünf Ländern zeigen Radarintensitäten. Eindeutige Dachhöhen, frei nutzbare optische Stereopaare und ein fertig einsetzbares Lernmodell blieben aus.
- Kretas angebliches Höhenmodell enthält Farbkanäle. Bei Ios widersprechen sich die Angaben zur Aufnahme. Auf Mallorca ergaben neun Abfragen für Boden und Oberfläche identische Werte.
- Für keines der fünf Länder ist eine freie, landesweite 3D-Dachkarte belegt. Weitere erfolglose Wege je Gebiet, einschließlich der untersuchten Städte, Archive und ausgeschlossenen Bildquellen, stehen unter `gesucht` in [FUNDE.json](FUNDE.json).
