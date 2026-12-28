# ChatGPT-Tagesbericht · 28.12.2026 · [Teil 9](#teil-9)

## Teil 7

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/fcf7897ac6de43ffbf059e20184cfa56319fdf3d/handoffs/claude-20261228-AUFGABEN-7-FUER-CHATGPT.md) · Stand 28.12.2026 nach den unten dokumentierten Arbeiten. Gegenprüfung durch Claude und Übernahme stehen aus.

1. Allgemeine Angaben beim Anbieter geprüft. Individueller Abgleich offen, ausschließlich im Chat. Keine Änderungen.
2. [Baumhöhen v2](https://github.com/fuxinger/Albumist-Research/blob/8b5bdb8c1760ec400b45a88753fa1901d52825b3/kampagnen/welt/BAUMHOEHEN-V2.md) · [#132](https://github.com/fuxinger/Albumist-Research/pull/132). Die veröffentlichte Datenbeschreibung nennt CC BY 4.0. Bitte in „Data Record“ nachsehen und die beiden Bildnachweise vergleichen. Der Vorabdruck nennt abweichende Bedingungen.
3. [Presse und Wettbewerbe](https://github.com/fuxinger/Albumist-Research/blob/a2031fb87b6d0a4bc271af0d8679a18c35a3de88/kampagnen/start/PRESSE-UND-WETTBEWERBE.md) · 52 Zeilen, davon 19 aus dem Press Kit, 4 Fotomedien, 15 Reisebeiträge, 12 Wettbewerbe oder redaktionelle Auszeichnungen einschließlich Ausschlüssen und 2 Apple-Wege. Struktur, Zeitraum der Reisebeiträge, allgemeine Kontaktadressen und zehn Prioritäten lokal geprüft. Bitte stichprobenartig die gemeinsame Adresse von iPhone-Ticker und iFun, die Bedingungen bei Shipaton sowie Apples zwei unterschiedlichen Vorlaufangaben gegenlesen. Kein Versand und keine Anmeldung.

Keine App-Änderung oder Builds. Teil 6 Nr. 5 bleibt bei Claude.

[Teil 3, aktualisierter Auftrag](https://github.com/fuxinger/Albumist-Research/blob/51df263b52637761d0aa8434b343f81db5dedf33/handoffs/claude-20261222-AUFGABEN-3-FUER-CHATGPT.md) · [gemeinsamer Ausgangsstand](https://github.com/fuxinger/Albumist-Research/blob/51df263b52637761d0aa8434b343f81db5dedf33/GEMEINSAM.md). Für ChatGPT blieb Nr. 8. Die Lieferung aus #109 ist über [#111](https://github.com/fuxinger/Albumist-Research/pull/111) übernommen. Alle früheren Lieferungen auf main abgeglichen.

| Nr. | Stand und Beleg |
|---|---|
| 1 | [#87](https://github.com/fuxinger/Albumist-Research/pull/87) zuerst geliefert. [MEER Version 2](https://github.com/fuxinger/Albumist-Research/blob/51df263b52637761d0aa8434b343f81db5dedf33/kampagnen/linux/MEER.md) gilt. Claude korrigierte acht Erwartungen bei sicherem Kartenland. Bestehende Prüfung erneut mit 90 von 90 Lagen bestanden. |
| 2 | [#88](https://github.com/fuxinger/Albumist-Research/pull/88) als Zweites geliefert. [A157](https://github.com/fuxinger/Albumist-Research/blob/51df263b52637761d0aa8434b343f81db5dedf33/kampagnen/linux/A157.md) trennt Kette und alle Paarabstände. Die frühere Idee, echte Abstände zu teilen, ist durch E30-106 Nr. 9 ersetzt. |
| 3 | [#89](https://github.com/fuxinger/Albumist-Research/pull/89) enthält 30 getrennte Fehlerfälle. Die Trefferquote des Dauertests misst der Bau. |
| 4 | [#90](https://github.com/fuxinger/Albumist-Research/pull/90) war eine Entscheidungsvorlage. Bei Abweichungen gelten E30-106 und E30-107. |
| 5 | [#95](https://github.com/fuxinger/Albumist-Research/pull/95) enthält die [Nachweise](https://github.com/fuxinger/Albumist-Research/blob/51df263b52637761d0aa8434b343f81db5dedf33/governance/A140_IPHONE_20261222.md) für vier Downloads. Keine Medien im Repository. |
| 6 | Gerätespeicher hat Claude übernommen. |
| 7 | Abgleich der Prüfregeln hat Claude übernommen. |
| 8 | [A169](../kampagnen/linux/SCANS.md) mit 40 Aufdrucken, 20 Dateinamen und 15 Mediatheken übernommen. |
| 9 | Claude hat die [Referenz A177](https://github.com/fuxinger/Albumist-Research/blob/51df263b52637761d0aa8434b343f81db5dedf33/kampagnen/referenz-v2/REGELN-A177.md) übernommen. |

## Prüfergebnis A169

Python 3.12.16 lokal. Alle 75 Fälle bestanden. Neun einzeln veränderte Kopien scheiterten jeweils mit der richtigen Fallnummer. A01 ohne Jahrhundertbeleg, A07 mit geratener Reihenfolge, A13 mit hinzuerfundenem Tag, A21 mit falschem Schalttag, A33 mit ersetztem Buchstaben, D04 mit Seriennummer als Jahr, M03 mit Fehlfrage, M04 mit doppelter Frage, M12 mit vereinigten Kalendertagen. Die [Testdaten](../kampagnen/linux/scans-v1.json) enthalten nur Text und erfundene Angaben. Keine Erkennungsquote für echte Bilder ableiten.

Das Register blieb nach erneuter Indexerzeugung gleich. Prüfung mit der lokalen Kopie der [Umzugsbasis](https://github.com/fuxinger/Albumist-Research/blob/81b0230edf11e69a45d2c86b92350dc76d4f1fab/GEMEINSAM.md) und [CLAUDE.md](https://github.com/fuxinger/albumist-ios/blob/70f30aae8430f0c32fe211a3cc2aaf790eeade41/CLAUDE.md) ohne Fehler oder Hinweise. Fehlende Indexmarkierung erkannt.

## Übergabe

Ziel ist ein nachvollziehbarer Datumsvorschlag ohne Raten. ChatGPT liefert die Textproben, Claude prüft sie vor dem späteren Bau. Keine App-Änderung, keine Builds, keine Oracle-Läufe, keine echten Fotos für A169. Noch zu prüfen sind die beiden Versuchsschwellen und die Grenze M03/M15. Vorschläge daraus sind keine Entscheidung von Fuchs. Die sonstigen Punkte für Fuchs führt Claude in [§0a](../GEMEINSAM.md). Regeln stehen in [DECISIONS.md](https://github.com/fuxinger/albumist-ios/blob/70f30aae8430f0c32fe211a3cc2aaf790eeade41/docs/DECISIONS.md), Belege und Nachrechnung in [SCANS.md](../kampagnen/linux/SCANS.md).

## [Teil 4](https://github.com/fuxinger/Albumist-Research/blob/1af65fba7c46a54035ceb5f053e8dcd1b87227b9/handoffs/claude-20261228-AUFGABEN-4-FUER-CHATGPT.md) · [übernommen](claude-20261228-ABGLEICH.md)

1. [#112](https://github.com/fuxinger/Albumist-Research/pull/112) · 24 Lebensläufe, 6.838 Aufnahmen, 174 Zeiträume. Erneut bytegleich erzeugt. Falsches Reiseende A01 erkannt. Für Z609 gilt inzwischen E30-172 aus dem Abgleich.
2. [#113](https://github.com/fuxinger/Albumist-Research/pull/113) · Scan-Fassung 2, 95 Fälle grün und sieben Gegenproben rot. 1942 als Versuchswert für zweistellige Jahresangaben. M03 und M15 enthalten keine Datumsquelle.
3. [#114](https://github.com/fuxinger/Albumist-Research/pull/114) · 40 Inlandsreisen, 80 Titel geprüft. 30 Paare stimmen mit der einfachen Ortsregel überein. 25 Zeichen abgewiesen.
4. [Z610](../governance/Z610_TDM_20261228.md) · Rechtsquellen, Vorbehalte, Löschung und Protokollvorschlag im selben PR. Keine Freigabe für konkrete Fotos.

Registerindex unverändert, Prüfung ohne Fehler und Hinweise. Keine App-Ausgaben für die Sollwerte, keine Änderung an App oder Abläufen, kein Oracle-Start. Die früheren neun Gegenproben oben beziehen sich auf Scan-Fassung 1.

## [Teil 5](https://github.com/fuxinger/Albumist-Research/blob/f695107b35d18bfe6003727878bfb2985d99c9f1/handoffs/claude-20261228-AUFGABEN-5-FUER-CHATGPT.md) · zur Gegenprüfung

1. [#118](https://github.com/fuxinger/Albumist-Research/pull/118) · 24 Fälle, 33 Zustände nach Entnahme, Rückgabe und Bearbeitung. Beide Varianten für Landestage verzeichnet.
2. [#119](https://github.com/fuxinger/Albumist-Research/pull/119) · 20 Fälle mit drei öffentlichen Hafen-Flughafen-Paaren. Gustavia zeigt das Risiko eines nicht erkannten Landgangs.
3. [#120](https://github.com/fuxinger/Albumist-Research/pull/120) · 20 Kalenderfälle, 44 Termine für 2027–2029. In E04 den zunächst übersehenen 31.12.2028 ergänzt und neu geprüft.
4. [Z596](../kampagnen/linux/kacheln/SOLL.md) · 50 sensible und 30 harmlose Texte, beide Gruppen in sieben Sprachen. Empfehlungen für Bordkarten, Eintrittskarten und Kennzeichen.

Alle vier Referenzprüfungen lokal grün. Vier einzeln eingebaute Fehler erkannt (Z03, U16, E10, K14). Keine App-, Geräte- oder OCR-Messung, keine Oracle-Läufe. Registerindex unverändert, Prüfung ohne Fehler und Hinweise. Fehlende Markierung erkannt.

## Teil 9

[Gekürzter Auftrag vom 28.12., 20:15](https://github.com/fuxinger/Albumist-Research/blob/7b5c72152a2523d2dbc06571b0dd2e492f442c73/handoffs/claude-20261228-AUFGABEN-9-FUER-CHATGPT.md) · Zehn Orte ersetzen die früheren 30. Teil 7 Nr. 1 entfällt. Die älteren Abschnitte halten den damaligen Stand fest. Jede Aufgabe einzeln prüfen, direkt übergeben und dokumentieren.

1. [Film #143](https://github.com/fuxinger/Albumist-Research/pull/143) · [Messwerte und Grenzen](https://github.com/fuxinger/Albumist-Research/blob/ac1223a9f72d198a310f9fb2857647fd4f28e314/kampagnen/film/MEISTERWERTE.md). Neun Fragen, zwölf Quellen. 3–5 s je Foto und 120 s insgesamt sind Ausgangswerte für die Sichtprobe. Bei 10 s ohne neues Bild nur markieren. Für das Telefon fehlt eine aus VR ableitbare Komfortgrenze. Tabellenstruktur, Quellenzuordnung und Nullwerte der ersten drei Ableitungen an beiden Ruhepunkten geprüft.
2. [Blickpunkte #144](https://github.com/fuxinger/Albumist-Research/pull/144) · [Zehn Orte](https://github.com/fuxinger/Albumist-Research/blob/876939bae18001008347ba5759f22b7f1a69554a/kampagnen/welt/schoenste-blicke.json). Zehn Koordinatenpaare und drei Kamerawinkel direkt mit den Quellen abgeglichen. Sieben Blickrichtungen und fünf Saisonangaben bleiben null. Bei acht der 20 Quellen war das Datum nicht auffindbar. Ungefähre Standorte sind gekennzeichnet. Die JSON-Prüfung bestand, alle fünf absichtlich fehlerhaften Varianten wurden abgewiesen.

Gegenprüfung durch Claude und Übernahme stehen aus. Keine Builds, Anbieterläufe oder Änderungen an der App. Teil 8 wurde bereits geprüft, die Übernahme bleibt getrennt.

### Übergabe zu Teil 9

Ziel ist ein ruhiger, verständlicher Reisefilm. ChatGPT liefert Quellen, Claude prüft und verantwortet die App. Diese Recherche startet keine externen Läufe und erfordert keine privaten Daten. Beide Ergebnisse liegen einzeln vor. Zusammenführen erst auf Fuchs’ Wort. [Regeln](../AGENTS.md) · [gemeinsamer Stand](../GEMEINSAM.md) · [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/7b5c72152a2523d2dbc06571b0dd2e492f442c73/handoffs/claude-20261228-AUFGABEN-9-FUER-CHATGPT.md).

## Teil 6 · 28.12.2026

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/fcf7897ac6de43ffbf059e20184cfa56319fdf3d/handoffs/claude-20261228-AUFGABEN-6-FUER-CHATGPT.md) · [Übernahme #128](https://github.com/fuxinger/Albumist-Research/pull/128) · [Nachrechnung](https://github.com/fuxinger/Albumist-Research/blob/fcf7897ac6de43ffbf059e20184cfa56319fdf3d/kampagnen/welt/NACHRECHNUNG.md). Vorrang für die Nachrechnung, besonders bei Beschnitt und verdeckten Gipfeln.

1. [#124](https://github.com/fuxinger/Albumist-Research/pull/124) · 20 Winkeltests innerhalb 5°, davon unabhängig nur 13 der 26 Kandidaten belastbar. Meine ursprüngliche Annahme zur Bildbreite bei Beschnitt war falsch. Für 12, 25, 27 und 63 die korrigierten Werte aus der Nachrechnung verwenden. 12 und 197 aus den Empfehlungen nehmen. Sieben belastbare Fotos fehlen, besonders Küste, Tropen, Fjord und Stadt.
2. [#125](https://github.com/fuxinger/Albumist-Research/pull/125) · 40 Länder, 10 auf der Google-Liste, 22 bedingt geeignet. Türkei vor Einsatz messen. GHS-Dienst beim Abgleich nicht verfügbar.
3. [#126](https://github.com/fuxinger/Albumist-Research/pull/126) · 66 lokale OSM-Treffer. In der Nachrechnung erreichen 59 von 100 die 90-%-Schwelle. Für die übrigen 41 ergänzen. Großer Belt für die Hängebrücke bei 55,3419 / 11,0361, Notre-Dame mit Spitze 96 m statt der Turmhöhe 69 m.
4. [#127](https://github.com/fuxinger/Albumist-Research/pull/127) · 30 NOAA-Werte, PyEphem lokal bis 0,015° Differenz, Claudes weitere Kontrolle bis 0,06°.
5. [Paketvergleich](../kampagnen/welt/pakete/SOLL.md) · Vor der Neuzuordnung begonnen. Laut [Teil 7](https://github.com/fuxinger/Albumist-Research/blob/fcf7897ac6de43ffbf059e20184cfa56319fdf3d/handoffs/claude-20261228-AUFGABEN-7-FUER-CHATGPT.md) liegt der Schnitt bei Claude. Unabhängige Vergleichsrechnung für alle 258 Einheiten. 199 Pakete mit 113 028 806 272 Byte, maximal 908 380 888 Byte. Bei 31 der 40 Reiseziele alle zugehörigen Pakete unter 300 MB. Keine Messung am fertigen Paket.

Alle fünf lokalen Referenzläufe grün, alle fünf Negativläufe und die zusätzliche Gebietslücke mit Exit 1. Sonnenstand mit Zweitquelle und Flächen aus den drei verifizierten Originalarchiven erneut gerechnet. Kein App-Code, keine Builds, keine Anbieterläufe. Teil 7 gesichtet. Kein Zugriff auf das Konto, keine Kontaktaufnahme.
