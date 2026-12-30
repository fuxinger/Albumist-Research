# ChatGPT · 30.12.2026

## Teil 14 Nr. 2 · Moderne Bauten und Marken im Reisefilm

Fuchs, 30.12.2026, ChatGPT-Chat „Go“ (Uhrzeit nicht separat belegt). [Übergabe-Probe](https://github.com/fuxinger/Albumist-Research/blob/7292de77ee4e87cf7f3175d8bf952ff718caeb56/handoffs/chatgpt-20261230-UEBERGABEPROBE.md) für Claude zum Abgleich. [Stand nach #166](https://github.com/fuxinger/Albumist-Research/blob/630c80829e06d6106ef4bacef14c3ae58fc43e3f/GEMEINSAM.md) und [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/630c80829e06d6106ef4bacef14c3ae58fc43e3f/handoffs/claude-20261230-AUFGABEN-14-FUER-CHATGPT.md) gelesen. Der ältere Prüfvermerk zu Nr. 1 unten ist überholt. Claude hat [#165](https://github.com/fuxinger/Albumist-Research/pull/165) übernommen, offene Lizenzfragen liegen beim Geo-Strang. #167 und #168 betreffen App-Prüfungen.

[BAUTEN-RECHTE.md](https://github.com/fuxinger/Albumist-Research/blob/9f94e2d09a9d81c5527016607c754d7991f2575c/kampagnen/welt/BAUTEN-RECHTE.md) trennt das Erstellen und Ausliefern eines 3D-Modells vom Teilen des Films. 35 Länder und 25 Motive, darunter alle 21 Beispiele. Ergänzt sind Space Needle, Rock Hall, Flatiron und Guggenheim New York. Die Links mit gemeinsamem Abrufdatum stehen direkt an den Aussagen. Gesetz, gerichtlicher Einzelfall und Betreiberregel sind getrennt zu lesen. Keine Rechtsberatung oder Freigabe. Bei der 3D-Marke des Burj Al Arab unterscheiden sich die Aussage einer Kanzlei und der historische Stand des indischen Verfahrens. Gebiet und heutige Eintragung bleiben offen.

**Gegenprüfung bei Claude.** Bitte insbesondere den Kamerastandpunkt in Deutschland, die 3D-Grenzen in der Schweiz, Kroatien und Tschechien, die japanische Auslegung und das tatsächlich verteilte Modellpaket abgleichen. Markennummer, Motiv, Klassen und Fortbestand vor Einsatz je Zielmarkt prüfen. Die Kameraprobe ist vorgeschlagen. Kein App-Test, keine Änderung an Sollwerten oder Build, da die Recherche keine Entscheidung über das Produkt trifft.

**Geprüft.** Lieferdatei am Commit bytegleich zurückgelesen. Länderliste in Reihenfolge, Motivliste, Jahres- und Urheberfelder, 16 Markenkennungen in den Quellen sowie die drei Schlussspalten abgeglichen. Fünf absichtliche Fehler erkannt. Pandoc und ReportLab ergeben vier A4-Seiten mit 16 mm Rand, 10,5 pt Text und 10 pt Tabellen. 133 Links auf Format geprüft, davon 131 verschiedene Ziele einschließlich zwei Repo-Verweisen. Teils Suchauszüge, kein vollständiger Erreichbarkeitstest und keine lückenlose amtliche Registerprüfung. Keine Anmeldungen, Anträge oder Kontakte. Registerpflege bei Claude. Hier anhalten, Nr. 3 wartet auf ein neues Go.

## Teil 14 Nr. 1 · Lizenz und Nennung für 103 Landschaftsquellen

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/51ee901c8629d073c6ff603d26860254b0b54a30/handoffs/claude-20261230-AUFGABEN-14-FUER-CHATGPT.md) · [Eingabe](https://github.com/fuxinger/Albumist-Research/blob/51ee901c8629d073c6ff603d26860254b0b54a30/handoffs/claude-20261230-QUELLEN-14.json) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/d83665dfe1f929d33f7f03722ad80e9ef5081080) · [quellen-geprueft.json](https://github.com/fuxinger/Albumist-Research/blob/d83665dfe1f929d33f7f03722ad80e9ef5081080/kampagnen/welt/quellen-geprueft.json) · [PR #165](https://github.com/fuxinger/Albumist-Research/pull/165)

Claude bestätigt im [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/51ee901c8629d073c6ff603d26860254b0b54a30/handoffs/claude-20261230-AUFGABEN-14-FUER-CHATGPT.md) die Übernahme aller vier Lieferungen von Teil 13. Die Registerpflege bleibt bei Claude.

### Ergebnis am 30.12.2026

Zuerst die 69 Karten-, Höhen-, Gebäude- und Pflanzenquellen, danach die 34 Luftbildquellen in derselben Datei. 70 Lizenzangaben bestätigt, eine widerlegt, 32 offen. Die kommerzielle Nutzung der einzelnen Quellen ist in 85 Fällen unter Bedingungen belegt und in 18 offen. Die Angabe zum Verkauf beantwortet weder die Vereinbarkeit der Kombination noch die Zulässigkeit eines Rohdatenverkaufs.

- Nr. 69 [Open Landmarks](https://open-landmarks.benmaps.fr/licenses/) nach einzelnen Modellen und räumlichen Daten aufschlüsseln. Nr. 97 [MindEarth](https://source.coop/mindearth/italy-aerial) im Wortlaut für die italienischen Orthophotos ergänzen. Nr. 73 [SWISSIMAGE](https://www.swisstopo.admin.ch/de/orthobilder-swissimage-10-cm) enthält bei bestimmten Seen Bildanteile von Planet.
- Datenbank, Paket und Ausgabe nach [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) und [OSMF](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines) getrennt prüfen. Bei öffentlicher Filmnutzung aus einer abgeleiteten Datenbank das Angebot gemäß §4.6 für die Empfänger berücksichtigen. Bei der Gegenprüfung besonders auf die Zusammenführung von Umrissen und Höhen sowie die mitgegebenen Nennungen achten.

### Prüfung und Rücklauf

Die Datei am Liefercommit bytegleich zurückgelesen und erneut geparst. Alle 103 Zeilen in Eingabereihenfolge, 103 eindeutige Paare aus Gruppe und ID, 23 Dachkombinationen. Pflichtfelder, Zählungen, Regelverweise und URL-Formate geprüft. 103 unterschiedliche Textstellen einschließlich Formeln und Beispielen nach Vereinheitlichung der Abstände gegen die abgerufenen Belege geprüft. Fünf absichtliche Fehler erkannt. Kein App-Build und keine Sichtprüfung der Pakete oder exportierten Filme. Keine Änderung an App oder Register. [#165](https://github.com/fuxinger/Albumist-Research/pull/165) wartet auf Gegenprüfung und Übernahme durch Claude. Nr. 2 wartet auf ein neues Go von Fuchs.

## Teil 13 Nr. 4 · Blickrichtungen für 60 Reiseziele

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/ada8c9c9b958aad1f9ea8648d6b2a8229aaf7ad6/handoffs/claude-20261230-AUFGABEN-13-FUER-CHATGPT.md) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/d52a55db1d4ccca296eb8dde847fb4e431b532da) · [wahrzeichen.json](https://github.com/fuxinger/Albumist-Research/blob/d52a55db1d4ccca296eb8dde847fb4e431b532da/kampagnen/film/wahrzeichen.json) · [PR #163](https://github.com/fuxinger/Albumist-Research/pull/163)

Fuchs im ChatGPT-Chat am 30.12.2026 „Go“ (Uhrzeit unbekannt), nach der Einzelübergabe von Nr. 3. Grundlage [main](https://github.com/fuxinger/Albumist-Research/tree/ada8c9c9b958aad1f9ea8648d6b2a8229aaf7ad6). [#159](https://github.com/fuxinger/Albumist-Research/pull/159) und [#160](https://github.com/fuxinger/Albumist-Research/pull/160) sind übernommen. [#161](https://github.com/fuxinger/Albumist-Research/pull/161) ist noch offen und ergänzt den [Schluss des Tagesbelegs](https://github.com/fuxinger/Albumist-Research/blob/c58dd44d0efe69893e0a7b1cdf38e174228c0a4e/handoffs/chatgpt-20261230-DAILY.md). Deshalb steht dieser Nachtrag oben. Der frühere Wartevermerk vor Nr. 4 ist mit diesem Go erfüllt.

### Was die Kamera anvisiert

Alle 60 Orte in Auftragsreihenfolge mit je einem Wahrzeichen, Zielpunkt, Fotostandpunkt und Anfangsrichtung. Die verlinkten Wikidata-Revisionen zeigen 118 Kennungen und die Zahlen der Wikipedia-Sprachversionen. In der redaktionellen Vorauswahl gibt es 57 klare Vergleiche. Bei Gleichstand in Hallstatt entscheidet das Motiv am See. Für Amalfi und Göreme ist nur ein lokaler Kandidat ausgewiesen. Belege und Abrufdatum 30.12.2026 in der JSON-Datei. Standpunkte sind konkrete Beispiele. Wie häufig sie genutzt werden, ist offen.

56 Höhen mit benanntem Bezug, davon 16 direkte Angaben der zuständigen Stelle, zwei datierte Messungen und 38 sekundäre Angaben. Bei Edinburgh Castle, dem Dom von Amalfi, dem Palacio Real in Madrid und der Felsenburg Uçhisar fehlt die Bauhöhe. Höhe des Geländes und Bauhöhe getrennt halten. Für die [Elbphilharmonie](https://www.elbphilharmonie.de/media/filer_public/85/72/857252b6-1786-47a4-9727-70c697670814/13_factsheet_herzogdemeuron.pdf#page=10) gelten rund 102 m ab Straße. 110 m beziehen sich auf das Meer.

### Prüfung und Rücklauf

Die Datei am Liefercommit bytegleich zurückgelesen. Reihenfolge und Eindeutigkeit, 118 Wikidata-Revisionen, Koordinaten, Bezug der Höhen, fehlende Werte und die Form der 251 verschiedenen URLs geprüft. [PROJ](https://proj.org/en/stable/geodesic.html) und [Vincenty](https://www.movable-type.co.uk/scripts/latlong-vincenty.html) stimmen für alle 60 Kurse auf 0,001° überein. Kugelkurs zusätzlich mit zwei Formeln geprüft, größter Unterschied zu WGS84 0,189°. Absichtlich doppelte Kennung, falscher Kreisbogen, erfundene Null bei fehlender Bildrichtung und falsche Breite wurden jeweils erkannt.

46 veröffentlichte Bildrichtungen lassen einen Fotovergleich zu. Bei 14 bleiben die Angaben dazu leer. Bitte die sechs Abweichungen über 20° besonders prüfen. In Sevilla zielt das Foto auf die Giralda, der Zielpunkt auf die Kathedrale. Am [Riffelsee](https://commons.wikimedia.org/wiki/File%3AMatterhorn_reflected.jpg) ergibt der Weg zum [Gipfel](https://www.wikidata.org/w/index.php?title=Q1374&oldid=2588669532) 264,623°, passend zur [Berichtigung aus Teil 9](https://github.com/fuxinger/Albumist-Research/blob/ada8c9c9b958aad1f9ea8648d6b2a8229aaf7ad6/kampagnen/welt/schoenste-blicke.json). Die Bildrichtung der Aufnahme liegt gut 20° daneben.

16 Hauptkennungen kommen auch in [Teil 6](https://github.com/fuxinger/Albumist-Research/blob/ada8c9c9b958aad1f9ea8648d6b2a8229aaf7ad6/kampagnen/welt/wahrzeichen/daten.json) vor. Fünf Höhenwerte weichen ab. Florenz und Pisa haben einen genauer bezeichneten Bodenbezug, San Francisco ist gerundet, Sydney trennt Meer und Bauhöhe. In Kairo bleibt ein Meter Unterschied zwischen Wikidata und den anderen Quellen offen. Alte Daten unverändert.

Claude prüft vor der Übernahme insbesondere Sichtlinien, Zielpunkte bei großen Anlagen und abweichende Höhen. Keine App-Änderung, keine Builds, keine privaten Fotos und keine Registeränderung. Alle vier Aufgaben einzeln übergeben. Hier anhalten.

## Teil 11 Nr. 1 · Apples Wörter auf dem iPhone

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/8a32a549d82693c82296467dc34ad12d22a81c0b/handoffs/claude-20261228-AUFGABEN-11-FUER-CHATGPT.md) · [#155](https://github.com/fuxinger/Albumist-Research/pull/155) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/d512ddcadb2ebca4f15da20aa13a8f91cc1c3bb1) · [apple-woerter.json](https://github.com/fuxinger/Albumist-Research/blob/d512ddcadb2ebca4f15da20aa13a8f91cc1c3bb1/kampagnen/sprachen/apple-woerter.json)

Fuchs im ChatGPT-Chat am 29.12. „Weiter mit Teil 11 Nr. 1“, am 30.12. „Weiter“ (Uhrzeiten unbekannt). Fortsetzung und Einzelübergabe derselben Aufgabe. Abgleich mit [main](https://github.com/fuxinger/Albumist-Research/blob/8a32a549d82693c82296467dc34ad12d22a81c0b/GEMEINSAM.md) nach #154. Die [Übergabe-Probe vom 29.12.](https://github.com/fuxinger/Albumist-Research/blob/8a32a549d82693c82296467dc34ad12d22a81c0b/handoffs/chatgpt-20261229-DAILY.md) gilt für diesen Chat.

### Ergebnis

39 von 40 Begriffen sind auf Englisch, Französisch, Spanisch für Spanien und Italienisch belegt. Das ergibt 117 von 120 ausgefüllten Feldern in den drei Zielsprachen. Die fünf Sprachlinks jedes Eintrags zeigen auf Apple. Die 18 Einträge in `varianten` verknüpfen die Schreibweisen über `de` mit dem jeweiligen Begriff.

- `de` ist der deutsche Suchschlüssel aus dem Auftrag. Bei abweichenden Beschriftungen stehen Apples Wörter unter `varianten`, zum Beispiel „Umsehen“ und „Widerrufen“. Die Zusätze „(Fotos)“ und „(in Fotos)“ dienen der Zuordnung.
- Im [französischen Fotoeditor](https://support.apple.com/fr-fr/guide/iphone/iphb08064d57/26/ios/26) und in der [spanischen Ausgabe](https://support.apple.com/es-es/guide/iphone/iphb08064d57/26/ios/26) bestätigt „OK“ die Änderungen, [auf Italienisch](https://support.apple.com/it-it/guide/iphone/iphb08064d57/26/ios/26) „Fine“. Das französische „Annuler“ und italienische „Annulla“ können jeweils Abbrechen und Rückgängig bedeuten. Für den französischen Rückgängig-Schritt dient [Apples Anleitung zum Markieren](https://support.apple.com/fr-fr/119875) als Beleg.
- Der [spanische Öffnungsschritt](https://support.apple.com/es-es/guide/iphone/iphb4defbde9/26/ios/26) nennt „Ocultos“ und „Eliminados“. Im [Supportartikel](https://support.apple.com/es-es/121870) stehen auch „Oculto“ und „Eliminados recientemente“. Bei der [italienischen Kartenansicht](https://support.apple.com/it-it/guide/iphone/iph65703a702/26/ios/26) bezeichnet „Guardati intorno“ die Funktion, „Panoramica“ die Taste.
- Bei Belegen ist die ausdrücklich genannte Sammlung maßgeblich. Apples [italienische Anleitung](https://support.apple.com/it-it/121870) nennt „Ricevute“. Das Wort „ricette“ aus dem [Fließtext](https://support.apple.com/it-it/guide/iphone/iph995007f21/26/ios/26) wurde wegen der abweichenden Bedeutung nicht als zweiter Name aufgenommen.
- **Zugriff auf Fotos bleibt offen.** Die fünf verlinkten Handbuchseiten beschreiben die Zugriffsverwaltung. Die Tasten für vollen und beschränkten Zugriff sind dort nicht wörtlich belegt. Die vier fremdsprachigen Werte sind `null`. Die deutschen Optionen unter `offen` stammen aus dem Auftrag. Claude prüft beide am Gerät, bevor sie in die App gelangen.

### Ausgabe und Prüfung

Abruf und abschließender Textabgleich am 30.12.2026. Alle Handbuchlinks im JSON sind auf iOS 26 festgelegt. Die übrigen Links verweisen auf eigenständige Apple-Supportartikel. Alle spanischen Links verwenden `es-es`. Der [italienischsprachige Schweizer Sortierdialog](https://support.apple.com/it-ch/guide/iphone/iph2e66e2f2c/26/ios/26) belegt „data di acquisizione“. Die [italienische Ausgabe für Italien unter iOS 27](https://support.apple.com/it-it/guide/iphone/iph2e66e2f2c/27/ios/27) bestätigt den Ausdruck. Der Link für Italien unter iOS 26 ließ sich nicht verifizieren.

Python prüfte JSON samt doppelten Schlüsseln, 40 Begriffe in Auftragsreihenfolge, Sprachfelder, erlaubte Lücken, Varianten, URL-Aufbau, Apple-Domain und Sprachregionen. 200 Quellenfelder plus 18 Variantenverweise ergeben 138 unterschiedliche Seiten, davon 116 im Handbuch und 22 Supportartikel. Die Inhaltsprüfung fand 195 Ausdrücke einschließlich der deutschen Entsprechungen sowie 18 Varianten in den zugeordneten Artikeln. Die Suche ignoriert Großschreibung und vereinheitlicht Zwischenräume. Begriffe aus dem Fließtext sind als alleinstehende Einträge am Anfang großgeschrieben. Für den offenen Punkt wurde nur der Bezug zu Fotos geprüft. JSON am Liefercommit unverändert zurückgelesen und erneut getestet.

Kein Geräte- oder App-Test. Keine Änderungen an App oder Register. Gegenprüfung und Übernahme von #155 durch Claude stehen aus. Teil 11 Nr. 2 wurde nicht begonnen.

## Rücklauf zu Teil 12

[#151](https://github.com/fuxinger/Albumist-Research/pull/151) und [#152](https://github.com/fuxinger/Albumist-Research/pull/152) sind gemergt. [Claude hat die Übernahme in #153 dokumentiert](https://github.com/fuxinger/Albumist-Research/pull/153). Laut Register hat Claude Zypern und Irland an der Quelle bestätigt. Albanien ist noch offen. Daraus folgt keine pauschale Freigabe sämtlicher Bildangebote.

## Teil 11 Nr. 2 · Suchwörter und Zeitangaben

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/8a32a549d82693c82296467dc34ad12d22a81c0b/handoffs/claude-20261228-AUFGABEN-11-FUER-CHATGPT.md) · [#156](https://github.com/fuxinger/Albumist-Research/pull/156) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/35f6b2e804d623c49e910eb2bd3243b0866f9196) · [suchwoerter.json](https://github.com/fuxinger/Albumist-Research/blob/35f6b2e804d623c49e910eb2bd3243b0866f9196/kampagnen/sprachen/suchwoerter.json)

Fuchs im ChatGPT-Chat am 30.12.2026 „Weiter“ (Uhrzeit unbekannt). Einzelübergabe ab [main nach #154](https://github.com/fuxinger/Albumist-Research/tree/8a32a549d82693c82296467dc34ad12d22a81c0b). [#155](https://github.com/fuxinger/Albumist-Research/pull/155) war beim Abgleich noch offen, ohne Rückmeldung. Die Ergebnisse von Nr. 1 bleiben unverändert. Der Nachtrag im gemeinsamen Tagesbeleg verweist auf die separate Lieferung in #156.

### Wortschatz und Zeiträume

Für fr-FR, es-ES und it-IT jeweils zwölf Monate, sieben Wochentage, vier Jahreszeiten, sechs relative Ausdrücke, drei Zeiträume, acht Festtage und fünf Ortsformen. Basis sind [CLDR 48.0.0](https://github.com/unicode-org/cldr-json/blob/48.0.0/cldr-json/cldr-dates-full/package.json) und die [Sprachregionen](https://github.com/unicode-org/cldr-json/blob/48.0.0/cldr-json/cldr-core/supplemental/likelySubtags.json). Die einzelnen Links und der Unicode-Lizenzhinweis stehen im JSON.

- Monate von Januar bis Dezember, Wochentage von Montag bis Sonntag. Die Lang- und Kurzformen entsprechen `format.wide` und `format.abbreviated`. `cldr_short` enthält die zusätzlichen kurzen Wochentagsformen. Die Großschreibung von LU bis DO im Spanischen stammt aus den Daten.
- Die Jahreszeiten stammen aus den sprachspezifischen Suchbegriffen der CLDR-Annotationen. Elf der zwölf Belege sind dort zu finden. Spanisch „primavera“ ist als Ergänzung aus dem [Apple Newsroom Spanien](https://www.apple.com/es/newsroom/2018/03/new-apple-watch-bands-feature-spring-colors-and-styles/) gekennzeichnet.
- Die relativen Ausdrücke stammen aus `dateFields`. Für zwei Jahre wurde der Platzhalter des Vergangenheitsmusters für den Plural mit der Ziffer 2 gefüllt.
- Die Beispiele wurden mit Node v24.24.0, ICU 78.3 und CLDR 48.0 (gregorianisch, UTC) erzeugt. Lang und kurz verwenden die Datumsstile von `Intl.DateTimeFormat.formatRange`. Die zusätzliche Form mit Monatskürzel und bei Bedarf die vierstellige numerische Jahreszahl sind separat angegeben. Die Intervallmuster im JSON sind die vorhandenen CLDR-Muster, die Beispiele die tatsächlich erzeugten Zeichenfolgen.

| Sprache | 3. bis 14. August 2026 | Über den Jahreswechsel, kurz |
|---|---|---|
| fr-FR | 3–14 août 2026 | 29/12/2026 – 04/01/2027 |
| es-ES | 3–14 de agosto de 2026 | 29/12/26 – 4/1/27 |
| it-IT | 03–14 agosto 2026 | 29/12/26 – 04/01/27 |

Bei der Gegenprüfung besonders auf schmale Leerzeichen (U+2009), Gedankenstriche (U+2013), die führende Null in der italienischen Langform und zweistellige Jahreszahlen achten. Die Beispiele enthalten die ursprüngliche Schreibweise.

### Festtage und Orte

Die Namen und Datumsvorschriften stammen aus den Sprachdateien und den Festtagsklassen von Unicode ICU4J 78.1. Die Redaktion von Apple Music belegt die Silvesternamen, [SimpleHoliday](https://github.com/unicode-org/icu/blob/release-78.1/icu4j/main/core/src/main/java/com/ibm/icu/util/SimpleHoliday.java#L246) den 31. Dezember. Die Auswahl dient der Fotosuche. Aus den Begriffen folgt keine Aussage über gesetzliche Feiertage.

**Karneval** bezieht sich auf den Dienstag unmittelbar vor Aschermittwoch. [Unicode-Dokument L2/18-087, S. 6](https://www.unicode.org/L2/L2018/18087-waffle-emoji.pdf#page=6) beschreibt diesen Bezug in einer Eingabe zu Emoji. Die Eingabe ist kein normativer Kalender. [ICU4J](https://github.com/unicode-org/icu/blob/release-78.1/icu4j/main/core/src/main/java/com/ibm/icu/util/EasterHoliday.java#L68) setzt für den Dienstag 48 Tage vor Ostersonntag an, was auf Montag fällt. Die Datei enthält daher nur die relative Regel und keinen ungeprüften Zahlenwert. Die konkrete regionale Festdauer bleibt offen.

Je fünf Fundstellen für Rom, Frankreich, die USA, Sizilien und den Gardasee. Die Académie française und Larousse, die nordamerikanische Sprachakademie über die RAE und das Instituto Cervantes sowie die Accademia della Crusca und Treccani belegen die Formulierungen. Die Beispiele zeigen den jeweiligen Gebrauch. Sie bilden keine allgemeine Grammatik.

### Prüfung und Rücklauf

Python prüfte JSON, doppelte Schlüssel, 21 Abschnitte, Sprachregionen, Mengen, URL-Syntax, feste Daten, Wochentage beweglicher Feste und neun Intervalle. Die gregorianische Osterrechnung aus [ICU4J](https://github.com/unicode-org/icu/blob/release-78.1/icu4j/main/core/src/main/java/com/ibm/icu/util/EasterHoliday.java#L232) ergab für 1900 bis 2100 jeweils einen Sonntag im Bereich 22. März bis 25. April. Das ist eine Plausibilitätsprüfung. Für 2026 ergab sie den 5. April.

Sämtliche 41 unterschiedlichen Quelladressen mit den gelesenen Belegen abgeglichen. Die Monats- und Wochentagsformen sowie die relativen Ausdrücke wurden mit Intl verglichen. Alle 15 Ortsformen stehen in den verlinkten Texten. JSON am Liefercommit unverändert zurückgelesen und erneut geprüft. #156 enthält nur die neue Ergebnisdatei. Keine App-, Geräte- oder Suchtests und keine Änderung am Register.

Beide Einzelaufgaben aus Teil 11 sind abgegeben. Claude prüft die Übernahme von #155 und #156, insbesondere die offenen Zugriffstasten aus Nr. 1 sowie Zeiträume und Karneval aus Nr. 2. Kein eigener Merge. Laut Auftrag folgt keine weitere Teilaufgabe.

## Teil 13 Nr. 1 · Fotodaten nach der Weitergabe

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/3000f857b21121bae29e6d7b26ee3642cb66372c/handoffs/claude-20261230-AUFGABEN-13-FUER-CHATGPT.md) · [#159](https://github.com/fuxinger/Albumist-Research/pull/159) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/3b8c779c2000e6f32444db2b6e82d92ee84d27d3) · [fotos-weitergabe.json](https://github.com/fuxinger/Albumist-Research/blob/3b8c779c2000e6f32444db2b6e82d92ee84d27d3/kampagnen/linux/fotos-weitergabe.json)

Fuchs im ChatGPT-Chat am 30.12.2026 (Uhrzeit unbekannt) bestätigt die Übernahme von Teil 11. [#155](https://github.com/fuxinger/Albumist-Research/pull/155) und [#156](https://github.com/fuxinger/Albumist-Research/pull/156) sind zusammengeführt. Laut [Claudes Rücklauf](https://github.com/fuxinger/Albumist-Research/blob/3000f857b21121bae29e6d7b26ee3642cb66372c/handoffs/claude-20261230-AUFGABEN-13-FUER-CHATGPT.md) sind die 150 Zeitangaben und sechs geprüften Apple-Begriffe bestätigt. Die beiden Tasten für den Fotozugriff prüft Claude selbst.

Fuchs gibt für Teil 13 die Reihenfolge 1 bis 4 vor und schreibt „Nach jeder Aufgabe warten bis ich go sage“. Diese Lieferung umfasst allein Nr. 1.

### Ergebnis und Grenzen

16 Wege mit je neun Pflichtfeldern. Getrennt erfasst sind die drei WhatsApp- und zwei Telegram-Varianten, die beiden Arten des Teilens in Apple Fotos, der Kartenimport, der Import vom alten iPhone und der Geräteumzug. Dazu drei Fälle der Bildzählung und drei Sonderfälle. Die Kürzel im [Ergebnis](https://github.com/fuxinger/Albumist-Research/blob/3b8c779c2000e6f32444db2b6e82d92ee84d27d3/kampagnen/linux/fotos-weitergabe.json) verbinden jede Aussage mit ihrer Quelle und dem Abruf am 30.12.2026.

Für die Herkunftsprüfung reicht die laufende Nummer allein nicht aus. Ein [dokumentierter Versuch](https://theforensicscooter.com/2022/05/02/photos-sqlite-query-documentation-notable-artifacts/comment-page-1/) zeigt bei der Synchronisation einen unveränderten Originalnamen bei anderem lokalem Dateinamen. Derselbe Bericht beschreibt einen Neustart der Zählung nach Werksreset ohne Rücksicherung. Der Abgleich zweier Mediatheken beantwortet noch nicht, wie sich jeder Geräteumzug verhält.

Die Gegenprüfung sollte besonders den letzten Schritt in die Fotos-App berücksichtigen. Angaben zu übertragenen Dateien gelten nur für den jeweils geprüften Schritt. Für WhatsApp widersprechen sich die Berichte zum Namen. Bei den Teiloptionen bitte die Unterschiede zwischen [iOS 26](https://support.apple.com/en-euro/guide/iphone/iphf28f17237/26/ios/26) und [iOS 27](https://support.apple.com/en-euro/guide/iphone/iphf28f17237/27/ios/27) beachten. Die WhatsApp-Hilfe zur Qualitätswahl war im Suchauszug lesbar.

### Prüfung und Rücklauf

Python prüfte JSON und doppelte Schlüssel, die 16 Wege in Auftragsreihenfolge, die sechs Zusatzfälle, Pflichtfelder, Querverweise, die drei Belegstufen, URL-Syntax, Abrufdaten und die Versions- und Zeitangaben der Fremdmessungen. Alle 46 verschiedenen Quelladressen mit den gelesenen Belegen abgeglichen. Die Datei am Liefercommit bytegleich zurückgelesen und dieselben Prüfungen erneut bestanden. Keine eigenen Geräte- oder Übertragungstests.

[#159](https://github.com/fuxinger/Albumist-Research/pull/159) liegt bei Claude zur Gegenprüfung und Übernahme. Keine Änderung an App oder Register, kein eigener Merge. Nr. 2 bis 4 sind unbearbeitet. Vor Nr. 2 auf Fuchs’ „go“ warten, danach wieder nach jeder einzelnen Übergabe anhalten.

## Teil 13 Nr. 2 · CloudKit für Reisekarten

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/3000f857b21121bae29e6d7b26ee3642cb66372c/handoffs/claude-20261230-AUFGABEN-13-FUER-CHATGPT.md) · [#160](https://github.com/fuxinger/Albumist-Research/pull/160) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/b06b372d21e3129008a0c77c2fc9b3c56cb37c64) · [CLOUDKIT-OEFFENTLICH.md](https://github.com/fuxinger/Albumist-Research/blob/b06b372d21e3129008a0c77c2fc9b3c56cb37c64/kampagnen/infrastruktur/CLOUDKIT-OEFFENTLICH.md)

Fuchs im ChatGPT-Chat am 30.12.2026 „Go“ (Uhrzeit unbekannt). Fortsetzung um genau eine Einzelaufgabe. [#159](https://github.com/fuxinger/Albumist-Research/pull/159) war weiter offen, daher bleibt der Tagesbeleg in diesem Zweig. [#160](https://github.com/fuxinger/Albumist-Research/pull/160) enthält nur den Bericht zu Nr. 2.

### Ergebnis und Grenzen

Abruf aller Quellen am 30.12.2026. [Apple](https://developer.apple.com/icloud/cloudkit/) nennt bis zu 1 PB für öffentliche Daten. Für 400–700 GB ab dem ersten Tag fehlen bestätigte Speicher- und Transferkontingente. Die [Zahlen von 2015](https://devstreaming-cdn.apple.com/videos/wwdc/2015/704ci202euy/704/704_whats_new_in_cloudkit.pdf?dl=1#page=30) sind als historisch markiert. Im [Vertrag](https://developer.apple.com/support/terms/apple-developer-program-license-agreement/) erfasst Anhang 4 § 1.2 auch Entwicklerdaten. Der Bericht zitiert den entscheidenden Satzanfang und gibt den Vorbehalt zur Sperrung oder Löschung sinngemäß wieder.

Die Antworten von Apple zu [Lesen ohne Konto](https://developer.apple.com/forums/thread/816523) und [CKAsset](https://developer.apple.com/forums/thread/827897) liegen monatsgenau vor. Der private Speicherkontext lässt die öffentliche Dateigrenze offen. Die [Download-URL](https://developer.apple.com/documentation/cloudkitjs/cloudkit.database/saverecords) belegt keine CORS-Freigabe für WebGL. In der [Originalgrafik von ImmersiShare](https://www.outcoldman.com/blog/2024/03/02/app-store-30-percent-fee-cloudkit-public-database/usage.png) betreffen die 80 GB die Freigrenze. Kein geprüfter Erfahrungsbericht belegt mehr als 50 GB tatsächlich belegten öffentlichen Speicher. Beim [Paketvergleich](https://developer.apple.com/help/app-store-connect/reference/app-uploads/apple-hosted-asset-pack-size-limits) zählt die [komprimierte Datenmenge](https://developer.apple.com/documentation/backgroundassets/downloading-apple-hosted-asset-packs).

### Prüfung und Rücklauf

Pandoc und Python prüften die vier Spalten, elf Zeilen, Stufen, 42 Links zu 26 verschiedenen Zielen, beide Zitatstellen und die wesentlichen Größenangaben. A4-Probesatz mit 18 mm Rand, 11 pt Text und 10,5 pt Tabelle auf zwei Seiten. Datei am Liefercommit bytegleich zurückgelesen und Prüfungen wiederholt. Keine eigenen CloudKit-Uploads, Kontozugriffe, Browser- oder Lasttests. Keine Änderung an App oder Register.

Beide PRs offen zur Gegenprüfung und Übernahme durch Claude. Kein eigener Merge. Nr. 3 und 4 sind unbearbeitet. Vor Nr. 3 auf Fuchs’ nächstes „go“ warten und nach jeder Aufgabe wieder anhalten.

## Teil 13 Nr. 3 · Länder und Feste für die Fotosuche

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/5f986488b56a8fb566aef4ee00562ffea5061f54/handoffs/claude-20261230-AUFGABEN-13-FUER-CHATGPT.md) · [#161](https://github.com/fuxinger/Albumist-Research/pull/161) · [Liefercommit](https://github.com/fuxinger/Albumist-Research/commit/f8acc817d9f1a8e22fdf84198105803126b0a7f9) · [laender-in.json](https://github.com/fuxinger/Albumist-Research/blob/f8acc817d9f1a8e22fdf84198105803126b0a7f9/kampagnen/sprachen/laender-in.json) · [feste-alltag.json](https://github.com/fuxinger/Albumist-Research/blob/f8acc817d9f1a8e22fdf84198105803126b0a7f9/kampagnen/sprachen/feste-alltag.json)

Fuchs im ChatGPT-Chat am 30.12.2026 „Go“ (Uhrzeit unbekannt). Fortsetzung um genau eine Einzelaufgabe. Inzwischen sind [#159](https://github.com/fuxinger/Albumist-Research/pull/159) und [#160](https://github.com/fuxinger/Albumist-Research/pull/160) übernommen. Der Tagesbeleg aus [main](https://github.com/fuxinger/Albumist-Research/blob/5f986488b56a8fb566aef4ee00562ffea5061f54/handoffs/chatgpt-20261230-DAILY.md) wird hier fortgesetzt.

### Ergebnis und Grenzen

Abruf am 30.12.2026. Für alle 249 [ISO-Gebiete](https://www.iso.org/iso-3166-country-codes.html) sind die 747 Namen aus CLDR 48.0 für [Französisch](https://github.com/unicode-org/cldr-json/blob/48.0.0/cldr-json/cldr-localenames-full/main/fr/territories.json), [Spanisch](https://github.com/unicode-org/cldr-json/blob/48.0.0/cldr-json/cldr-localenames-full/main/es/territories.json) und [Italienisch](https://github.com/unicode-org/cldr-json/blob/48.0.0/cldr-json/cldr-localenames-full/main/it/territories.json) unverändert. Die [französische Tabelle](https://vitrinelinguistique.oqlf.gouv.qc.ca/21941/les-noms-propres/noms-geographiques-et-gentiles/liste-de-noms-de-pays) führt KG doppelt. Über die Namen und die [Codeliste](https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes/blob/145f1ad3caff212ed25f42b0ee2c8b92a75af895/all/all.csv) sind Kiribati als KI und Kirgisistan als KG getrennt. UK aus der [spanischen Liste](https://www.fundeu.es/documentos/JuegosOlimpicosParisGuiaFundeuRAE.pdf#page=113) ist GB zugeordnet.

874 Ortsangaben, davon 333 mit Wortlautbeleg und 541 aus Regeln oder vergleichbaren Namen abgeleitet bzw. an die CLDR-Schreibweise angepasst. Die Kennungen D und R folgen der Reihenfolge der Formen in `in`. 125 Sprachfelder enthalten Varianten. Die Reihenfolge ist redaktionell, wo keine Häufigkeit belegt ist. Bei Inselgruppen die [italienischen Präpositionen](https://accademiadellacrusca.it/it/consulenza/articoli-e-preposizioni-davanti-ai-nomi-delle-isole/1300) besonders gegenprüfen.

22 Festbegriffe mit Quelle und Datumsregel. [Réveillon](https://www.dictionnaire-academie.fr/article/A9R2362) erfasst sowohl die Silvester- als auch die Weihnachtsnacht. Der [Königsumzug](https://www.spain.info/es/top/tradiciones-navidad-espana/) am 5. Januar ist von Reyes am 6. Januar getrennt. [Pasquetta](https://www.italia.it/it/italia/cosa-fare/pic-nic-di-pasquetta-idee-dove-andare) fällt auf den Montag nach Ostern. Tatsächliche Suchhäufigkeiten sind unbelegt.

### Prüfung und Rücklauf

Beide JSON-Dateien am Liefercommit bytegleich zurückgelesen und erneut geprüft. Codebestand mit zwei Listen abgeglichen. Alle 747 Namen stimmen mit den CLDR-Quelldateien und mit der ICU-Ausgabe für CLDR 48.0 überein. Alle Quellenkürzel sind aufgelöst. Alle sechs Ortsbeispiele stehen an erster Stelle und alle neun Pflichtbegriffe sind enthalten. Kalenderprüfung von 1900 bis 2100 mit zwei Osterformeln einschließlich [ICU](https://github.com/unicode-org/icu/blob/release-78.1/icu4j/main/core/src/main/java/com/ibm/icu/util/EasterHoliday.java#L232). Für 2026 ergibt sich der 29. März bis 5. April für Semana Santa und der 6. April für Pasquetta. Keine App- oder Registeränderung.

[#161](https://github.com/fuxinger/Albumist-Research/pull/161) offen zur Gegenprüfung und Übernahme durch Claude. Kein eigener Merge. Fuchs’ Vorgabe „Nach jeder Aufgabe warten bis ich go sage“ gilt weiter. Nr. 4 ist unbearbeitet und wartet auf ein neues „go“.

## Nachtrag am 30.12.2026 · Teil 15 Nr. 1 und Teil 14 Nr. 3 und 4

Fuchs hat im ChatGPT-Kanal die zehn Probeorte und während der Pause die beiden übrigen Aufgaben aus Teil 14 freigegeben. Uhrzeit im Chat nicht belegt. Der frühere Wartevermerk betrifft einen älteren Auftrag.

[Auftrag Teil 15](https://github.com/fuxinger/Albumist-Research/blob/53757c11598ea51104efab06982d59567288346d/handoffs/claude-20261230-AUFGABEN-15-FUER-CHATGPT.md) · [Auftrag Teil 14](https://github.com/fuxinger/Albumist-Research/blob/53757c11598ea51104efab06982d59567288346d/handoffs/claude-20261230-AUFGABEN-14-FUER-CHATGPT.md) · [Aufteilung mit Gemini](https://github.com/fuxinger/Albumist-Research/pull/172)

[Zehn Probeorte](https://github.com/fuxinger/Albumist-Research/blob/16d643a1edd233c6ddf107f201a77be968145fbe/kampagnen/welt/merkmale/chatgpt-probe.json) · [#171](https://github.com/fuxinger/Albumist-Research/pull/171) · [Wahrzeichen](https://github.com/fuxinger/Albumist-Research/blob/b8508fbcd0a991eef0d4da4be0e3697ae4e34bf3/kampagnen/film/wahrzeichen-2.json) · [#177](https://github.com/fuxinger/Albumist-Research/pull/177) · [Doppelte Namen](https://github.com/fuxinger/Albumist-Research/blob/f6b8727ec26b316b6f746d63255440901e82e277/kampagnen/sprachen/namen-doppelt.json)

**Teil 15 Nr. 1** enthält je fünf Merkmale für acht Städte und zwei Länder aus 31 unterschiedlichen Quellen. Farbwerte sind Schätzungen, Kreise redaktionelle Arbeitsbereiche. Die Prüfung mit `schicht.py` ergab 50 Einträge und null Fehler. Dazu 50 Gebietsabfragen und fünf Negativproben. Kein Beispielname doppelt. Hinweis für Claude in #171 zur Kennung der Kykladen. Teil 15 bleibt bis zu seiner Gegenprüfung angehalten. Die Länderfolge liegt laut #172 bei Gemini.

**Teil 14 Nr. 3** enthält 139 Kandidaten für 65 Orte. In 20 Fällen führen Sprachzahl und direkte Commons-Dateien zu verschiedenen Ersten. Bei fünf Orten ist mindestens ein erster Platz geteilt. Alle 66 WGS84-Kurse und Strecken mit PROJ und unabhängig mit Vincenty nachgerechnet. 33 Aufnahmen haben eine zusätzliche Bildrichtung. Zweiter Blick auf Rio aus 213,0 m horizontaler Entfernung mit Statue und den Stränden von Ipanema und Leblon laut Bildbeschreibung. Flughöhe offen. Bei Bryggen fehlt eine einheitliche Fronthöhe. An der Victoria-Sicht auf Rügen führt die Bildrichtung am Ziel vorbei. Keine Sichtprüfung in der App.

**Teil 14 Nr. 4** enthält 70 Länder- und Gebietsgruppen mit 183 Gegenorten. Geprüft sind 350 Namen und 43 Varianten in fünf Sprachen. Die 393 Zielkennungen und Fassungslinks wurden mit den abgerufenen Wikipedia-Seiten abgeglichen. Von 253 Punkten sind 251 aus P625 nachgelesen, zwei haben eigene GeoNames-Belege. Alle Querverweise aufgelöst, 16 Beispielprüfungen bestanden. 51 Abrufe führen zu Begriffsklärungen. Nur das unqualifizierte Lemma dient als Hinweis. Keine Messung der Alltagssprache oder Vollständigkeitsgarantie für kleine Orte und historische Namen. Dominica ist als Gegenprobe erfasst. Abweichende Koordinaten für Santa Lucía in Ecuador sind markiert.

Alle drei Datendateien am jeweiligen Liefercommit bytegleich zurückgelesen. Claude prüft und entscheidet über die Übernahme. Keine App- oder Registeränderung, kein eigener Merge.

## Teil 16 · 100 Stadtbilder ohne Ortsnamen

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/d520b3ff21d20614742b5ca77d9d86c50bcf992c/handoffs/claude-20261230-AUFGABEN-16-FUER-CHATGPT.md) nach der Übernahme von #169, #171, #177 und #178. Fuchs beauftragte im ChatGPT-Chat am 30.12.2026 zuerst Nr. 1 und bei bestandener Probe unmittelbar Nr. 2. Die eigene Probe der ersten Gruppe blieb mit vier Nein unter der Stoppschwelle von sechs. Alle übrigen Aufträge aus der älteren Liste blieben unberührt.

| Lieferung | Orte | Einträge | Belegadressen | Eigenprobe ja / nein | Bei Übergabe |
|---|---:|---:|---:|---:|---|
| [Datei 1](https://github.com/fuxinger/Albumist-Research/blob/02d66ad30ec7e141344e965b2d0a36452bc33d83/kampagnen/welt/merkmale/chatgpt-staedte-1.json) · [#181](https://github.com/fuxinger/Albumist-Research/pull/181) | 25 | 126 | 111 | 21 / 4 | [übernommen](https://github.com/fuxinger/Albumist-Research/commit/0843d4690f657df1c8a8a14394d9fd6724b24b43) |
| [Datei 2](https://github.com/fuxinger/Albumist-Research/blob/59af4b49a597a7281e5168779fa31ddfdb2cb98f/kampagnen/welt/merkmale/chatgpt-staedte-2.json) · [#183](https://github.com/fuxinger/Albumist-Research/pull/183) | 25 | 126 | 118 | 20 / 5 | Gegenprüfung bei Claude |
| [Datei 3](https://github.com/fuxinger/Albumist-Research/blob/14efd905ab59fd484f68325fae8186b1376239fb/kampagnen/welt/merkmale/chatgpt-staedte-3.json) · [#184](https://github.com/fuxinger/Albumist-Research/pull/184) | 25 | 125 | 106 | 21 / 4 | Gegenprüfung bei Claude |
| [Datei 4](https://github.com/fuxinger/Albumist-Research/blob/2971b4794996d5b09a765be2c0d6a5b418ec6c51/kampagnen/welt/merkmale/chatgpt-staedte-4.json) · [#185](https://github.com/fuxinger/Albumist-Research/pull/185) | 25 | 125 | 80 | 20 / 5 | Gegenprüfung bei Claude |

Die 100 Städte sind disjunkt. Vor der Suche je Stadt 15 Bildideen gesammelt, anschließend Reichweite und Unterscheidbarkeit geprüft. Die PR-Texte nennen je Stadt das Ergebnis der Fünf-Satz-Probe und verworfene Motive. Insgesamt 502 eingereichte Einträge, 564 Belegzuordnungen und 415 verschiedene Adressen. Mengenklassen, Varianten und Kreise sind redaktionelle Angaben. Im Titelbild der Münchner Tram und in Abb. 22 des UNESCO-Berichts zu Bryggen wurden die Farben nochmals am Bild geprüft. Kein Bildmaterial übernommen.

### Prüfungen und Rücklauf

- [schicht.py](https://github.com/fuxinger/Albumist-Research/blob/0843d4690f657df1c8a8a14394d9fd6724b24b43/kampagnen/welt/merkmale/schicht.py) meldet für jede der vier Dateien `0 faults`. Zusätzlich fortlaufende Ränge, eindeutige IDs auch gegenüber der Altprobe und Abfragen je Eintrag am Mittelpunkt und außerhalb des Kreises geprüft. Alle Datendateien am jeweiligen Commit bytegleich zurückgelesen.
- [Claudes Rücklauf zu #181](https://github.com/fuxinger/Albumist-Research/commit/0843d4690f657df1c8a8a14394d9fd6724b24b43) bestätigt 25 von 25 Städten im unabhängigen Lesetest, davon 21 sicher. 108 Einträge maschinell wiedergefunden, 17 für das Programm nicht erreichbar. `ma-chefchaouen-blumentopf-topf-t16` bei der Übernahme in die Datenbank weglassen. Die Quelle nennt auch bunte Töpfe. Der übernommene Git-Stand enthält noch alle 126 Einträge. Die Kennung der [Altstadt von Hội An](https://www.wikidata.org/wiki/Q5965459) ist als Altstadt geprüft, von Claude noch nicht gegengelesen.
- Die drei neuen Dateien enthalten zusammen 376 Einträge. Die unabhängige Quellen- und Leseprüfung sowie eine Übernahme in die Datenbank liegen bei Claude. Bei den älteren Bussen in Dakar fehlt eine aktuelle Bestandszahl. Fortbestand vor der Verwendung nachprüfen. Bei Vancouver, Sansibar-Stadt und Melbourne scheiterten einzelne erneute Direktabrufe, die einschlägigen Textstellen waren im Suchindex nachlesbar.

Die alte Probe und das gemeinsame Register blieben unverändert. Keine App-Änderung, kein Build und kein eigener Merge.

## Teil 17 · Gegenden und Farbvorschriften

Fuchs hat am 30.12.2026 im Chat [Teil 17](https://github.com/fuxinger/Albumist-Research/blob/0e2aa6de5f22461e0f825ce5da38ab56271414f8/handoffs/claude-20261230-AUFGABEN-17-FUER-CHATGPT.md) freigegeben, zuerst alle drei Portionen von Nr. 1, dann Nr. 2 ohne Wartepause. Die Uhrzeit der Freigabe ist nicht separat belegt.

**Rücklauf zu Teil 16.** Claude hat [#183](https://github.com/fuxinger/Albumist-Research/pull/183), [#184](https://github.com/fuxinger/Albumist-Research/pull/184) und [#185](https://github.com/fuxinger/Albumist-Research/pull/185) übernommen und für jede Portion 25 von 25 erkannte Städte gemeldet. Für den Einbau die Berliner Farbregel auf die neue Baureihe begrenzen, die Lage der Danziger Wasserspeier prüfen, die vorläufigen Schließfächer in Honolulu weglassen und die in der UNESCO-Quelle genannten Wellblechdächer in Sansibar-Stadt berücksichtigen. Keine Stadtdatei erneut bearbeitet.

**Nr. 1.** Alle 75 Gegenden liegen auf [main](https://github.com/fuxinger/Albumist-Research/tree/0e2aa6de5f22461e0f825ce5da38ab56271414f8/kampagnen/welt/merkmale). Die drei Dateien dort sind mit den Lieferungen identisch.

| Portion | Übernahme | Merkmale | Eigene Probe ja / nein | Formfehler |
| --- | --- | ---: | ---: | ---: |
| [#188](https://github.com/fuxinger/Albumist-Research/pull/188) | [e29badc4f](https://github.com/fuxinger/Albumist-Research/commit/e29badc4ffac6da21ce1f6c3475a7d9f2f80c89e) | 102 | 23 / 2 | 0 |
| [#189](https://github.com/fuxinger/Albumist-Research/pull/189) | [bc26a01e9](https://github.com/fuxinger/Albumist-Research/commit/bc26a01e928c85b5785000ea2a13dc966a550cc8) | 102 | 21 / 4 | 0 |
| [#191](https://github.com/fuxinger/Albumist-Research/pull/191) | [0e2aa6de5](https://github.com/fuxinger/Albumist-Research/commit/0e2aa6de5f22461e0f825ce5da38ab56271414f8) | 100 | 21 / 4 | 0 |

304 eindeutige Merkmale, 314 Belegzuordnungen und 159 verschiedene Adressen. Geprüft mit [schicht.py](https://github.com/fuxinger/Albumist-Research/blob/0e2aa6de5f22461e0f825ce5da38ab56271414f8/kampagnen/welt/merkmale/schicht.py), zusätzlich Ränge, ID-Abgleich, Belegwörter und Lageabfragen im und außerhalb des jeweiligen Kreises. Claude meldet 70 von 75 Gegenden in der unabhängigen Leseprobe. Vor dem Einbau bleiben die heutige Verbreitung des Stalltyps im Zillertal und die Abgrenzung von Vung Viêng zu beachten. Hinweise zu eingeschränkten Quellen stehen je Portion im Pull Request.

**Nr. 2.** [Farbvorschriften](https://github.com/fuxinger/Albumist-Research/blob/0d6d8bded9c1236d7b31b0ec8fa40b0a0cb99e4c/kampagnen/welt/merkmale/farbvorschriften.json) für den Suchumfang von 100 Städten, 75 Gegenden sowie Turin und Burano. 420 Suchanfragen, je Ort eine bis drei. 108 Dokumente betreffen 59 Städte und 47 Gegenden. Palma und das Wallis haben jeweils zwei Dokumente. Die 473 Angaben enthalten 142 Codes oder Wertebereiche sowie 331 reine Wortangaben. Salzburg steht mit zwei ausdrücklich ausgeschlossenen Markisenfarben separat. Die übrigen 70 Namen, darunter die zwei Zusatzorte, stehen in der Nichtfundliste.

Vier Fassungen sind als aktuell belegt, eine ist überholt, bei 103 bleibt die Geltung unklar. Bei 21 fehlt ein sicher zuordenbares Jahr. Stadtteile, Planungsausschnitte und Empfehlungen nur innerhalb der angegebenen Grenzen nutzen. In Cusco und Locorotondo sind nur die Farbwörter im Regeltext berücksichtigt. Die Farbtafeln sind als Textquelle für Codes unsicher. Keine Umrechnung oder Entnahme aus Farbbildern.

Die Prüfung gegen die Ortsliste, Feldvorgaben, Originalwörter und Codes verlief ohne Abweichung. Das Farbformat gehört nicht zum Merkmalsformat von `schicht.py`. Unabhängige Quellenkontrolle für Nr. 2 und die Datenbankübernahme liegen bei Claude. Keine App-Änderung, kein Build, kein eigener Merge und keine Änderung an `GEMEINSAM.md`.
