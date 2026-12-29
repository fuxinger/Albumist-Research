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
