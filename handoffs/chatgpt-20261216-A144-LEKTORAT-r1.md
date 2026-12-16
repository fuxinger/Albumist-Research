# A144-LEKTORAT/r1 – Lektorat der App-Texte

Teillieferung, 16.12.2026. Grundlage ist [App-main @fbc679f4](https://github.com/fuxinger/albumist-ios/tree/fbc679f4) mit 1.223 Schlüsseln in Localizable, drei in InfoPlist und drei Kurzbefehlsgruppen. Die vollständige Einzelprüfung aller Texte bleibt offen. Der [JSON-Befund](chatgpt-20261216-A144-LEKTORAT-r1.json) enthält ausschließlich bearbeitete Texte und Paketbeispiele.

## Besonders

1. **Aufholen.** „Prüft erst: %@“ oder „Vor dem Fortsetzen: %@“. Die Überschrift erklärt das Fortsetzen anhand der großen Zahl. Die kleine Zeile zeigt die laufende Prüfung früherer Schritte und aktualisiert sich weiter. Bei der Übernahme Z122 und VoiceOver mitprüfen. Die variable Schrittbezeichnung und ihre Zählung bleiben erhalten. [Aufholzeile am App-Pin](https://github.com/fuxinger/albumist-ios/blob/fbc679f4/App/Albumist/DesignSystem/AnalysisText%2BCatchUp.swift)
2. **Geschützte Vorschau.** „Geschützt“ oder „Private Vorschau“. Auf großen Karten Erklärung und Handlung als eigene Kontextzeile, z. B. „Zum Schutz privater Dokumente. Tippe auf die Vorschau, um die Fotos zu öffnen.“ Wenn nur das Album geöffnet werden kann, „Öffne das Album, um die Fotos zu sehen.“ Auf kleinen Kacheln beim kurzen Label bleiben. [Gitter und Platzhalter](https://github.com/fuxinger/albumist-ios/blob/fbc679f4/App/Albumist/Views/AssetThumbnail.swift)
3. **Zwei Zähler.** A „450 von 7.000 Fotos in passenden Alben“ und „9.999 von 10.000 Fotos geprüft“. B „Passende Alben: 450 von 7.000 Fotos“ und „Analyse: 9.999 von 10.000 Fotos geprüft“. Darunter im Ringkontext „Der Ring zählt nur Fotos aus den gewählten Bereichen“ oder „Für den Ring zählen deine gewählten Bereiche“. So benennt jede Zahl ihren eigenen Zweck. Die Auswahl der Bereiche bleibt in den Einstellungen erreichbar, etwa unter „Was im Ring zählt“. [Bereiche und Leermeldungen](https://github.com/fuxinger/albumist-ios/blob/fbc679f4/App/Albumist/Views/LibraryView.swift)
4. **Filter.** A „Noch zu sortieren / Bitte prüfen / Hier ausgeblendet“. B „Zum Sortieren / Du entscheidest / Aus Vorschlägen raus“. Handlungen dazu „Hier ausblenden“ und „Hier wieder anzeigen“. Das lokale „hier“ verdeutlicht, dass keine Ausblendung in der App „Fotos“ erfolgt. Die vorhandene Möglichkeit zum Widerruf bleibt sichtbar. [Filter und Widerruf](https://github.com/fuxinger/albumist-ios/blob/fbc679f4/App/Albumist/Views/LibraryView.swift)

## Glossar und Abweichungen

| Sache | Deutsch | Englisch | Abweichung bzw. Entscheidung |
|---|---|---|---|
| Reise | Reise | trip | „Aus deinen Fotos werden Reisen“ klingt nach Umwandlung. Die Analyse findet Reisevorschläge. |
| Album | Album | album | „Foto einsortiert“ und „Fotos sortiert“ unterscheiden Handlung und Zustand. Bei einer Bestätigung das Zielalbum nennen, wenn der Kontext es hergibt. |
| Film | Film | film | „trip movies“ im Hinweis zur Ortsgenauigkeit weicht davon ab. LaunchTextsTests bindet die Filmmarke mit. |
| Atlas | Reise-Atlas | Travel Atlas | „Atlas öffnen“ verkürzt denselben Namen, als Einzeltitel eindeutiger ausschreiben. |
| Pass | Reisepass | travel passport | A152 ist im Entwurf. Die Benennung mit dem Design-Strang abstimmen. |
| Ort | Ort | place | „Ort“ als unbekannte oder benannte Stelle. Bei „Fotos mit Ort“ präziser „Fotos mit Aufnahmeort“. |
| Stadt | Stadt | city | Konkrete Stadtebene; „Länder und Orte“ verschleiert die Ebenen, wenn nur Städte gemeint sind. |
| Land | Land | country | „Land“ und „Ort“ in Labels nur für die jeweils gezeigte Ebene verwenden. |
| Mediathek | Mediathek | photo library | „Beispiel-Mediathek“ kann wie eine zweite Mediathek wirken. Bei reinen Beispieldaten „Beispielfotos“ verwenden. |
| Vorschlag | Vorschlag | suggestion | Bei der Freigabe den konkreten Vorschlag benennen. |
| Plan | Plan | plan | „Plan wird erstellt“ an der Vorschau erläutern, z. B. „Albumist bereitet die Vorschau vor“. |
| Rückgängig | Rückgängig machen | Undo | „Rückgängig wurde unterbrochen“ und „Rückgängigmachen wurde unterbrochen“ auf eine lesbare Form vereinheitlichen. |

Deutsch mit „du“. Pro Status möglichst eine verständliche Aussage. „App ‚Fotos‘“, „Mediathek“, „Album“ und „Teilen“ folgen Apples Wortwahl. „Freigeben“ für Zugriff verwenden. Englisch folgt „Photos“, „photo library“, „album“ und „share“. Abruf 16.12.2026. [Apple, Deutsch](https://support.apple.com/de-de/guide/iphone/iphc259d0ac7/ios) · [Apple, Englisch](https://support.apple.com/guide/iphone/get-started-with-photos-iphc259d0ac7/27/ios/27)

## Umfang und Prüfgrenzen

- 16 geänderte Katalogschlüssel im Schwerpunktpaket und zwei noch nicht wortgleiche Paketbeispiele. „%@ · gleich fertig“ als bereits vorhandene Zeile unverändert. „Deine Foto-Geschichte“ als sichtbarer Titel gezählt. Die vollständige Zuordnung der Nebenstrings dieser Funktion folgt im nächsten Durchgang.
- Länge und Platzhalter wurden statisch geprüft. Ausgedehntere Erläuterungen sind als Kontextzeilen vorgesehen. Die endgültige Übernahme braucht die Ansicht auf 375 Punkten bei größter Schrift. Der historische Simulator-Screenshot-Job ließ sich über den Logs-Abruf nicht auslesen. UI-Identifikatoren und Quellcode lieferten den verwendeten Kontext.
- Kein Sprachprüfer eingesetzt. Geschützte Datenschutz-/Store-Formulierungen bei der Übernahme mit den zugehörigen Texten und Tests abgleichen. Der Ordner-Rückgängig-Text ist als „Versprechen“ gekennzeichnet.
- Stand nach Schwerpunkt, Glossar und 24 weiteren Änderungsvorschlägen aus einer Deutsch-Stichprobe. Im JSON sind 40 Katalogschlüssel mit Änderungsvorschlägen und zwei Paketbeispiele belegt. Genau eine unveränderte Sperrbildschirm-Zeile und ein ausgeklammerter Foto-Geschichte-Titel sind separat erfasst. Der übrige Katalog ist noch nicht redaktionell abgenommen. Es gibt daher keine Gesamtzahl unveränderter Texte.
- Fortsetzung als r2 ab der restlichen deutschen Einzelprüfung, danach Englisch (einschließlich der offenen Übersetzungen der Deutsch-Stichprobe), Rechteabfrage und Siri. Claude prüft die Stichprobe und übernimmt passende Vorschläge in die App.
