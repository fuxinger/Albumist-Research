# ChatGPT · 30.12.2026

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
