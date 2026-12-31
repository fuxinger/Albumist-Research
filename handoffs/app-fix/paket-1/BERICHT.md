# Paket 1 · Alltag und Datenschutz

Grundlage ist `fuxinger/albumist-ios` auf `main` bei `8bfc135fde63dec5198f8ace01e45556e5db7a66`. Die sieben Fälle aus 01 bis 07 sind auf diesem Stand noch vorhanden.

| Patch | Fund | Linux-Test unter Tests/ | Was sich ändert | Swift |
|---|---|---|---|---|
| `01-zuschnitte.patch` | 24.1 Nr. 1 | `AlbumistEngineTests/ChangedPhotosOnlyTests.swift` · `editsDoNotPromiseNewPhotos`, dazu `AlbumistCoreTests/StringCatalogTests.swift` · `countVariesByPlural` | Zwei Änderungen an bekannten Fotos heißen im Prüfergebnis „2 Fotos analysiert“. Das gilt auch beim gleichzeitigen Nachholen von Themen. | nicht übersetzt |
| `02-bilder.patch` | 24.1 Nr. 2 | `AlbumistEngineTests/PaperCoverTests.swift` · `textCountsImagesIncludingThreeReceipts` und `AlbumistCoreTests/StringCatalogTests.swift` · `countVariesByPlural` | Drei Belegfotos ergeben drei Bilder, mit zehn Screenshots dreizehn. Überschrift, Detailansicht und Zähler passen dazu. | nicht übersetzt |
| `03-ladepause.patch` | 24.1 Nr. 3 | `AlbumistEngineTests/AnalysisDisplayTests.swift` · `quickCheckNamesTheWaitBeforeAndAfterFiveSeconds` | Bei 8 % ohne Strom steht der Ladehinweis vor der Suche. Dasselbe gilt für Hitze. Nach der Pause kehrt die Suche zurück. | nicht übersetzt |
| `04-reisealbum.patch` | 24.1 Nr. 4 | `AlbumistCoreTests/RingDefinitionTests.swift` · `tripAlbumCoversTheThemeButLeavesTheSuggestion` und `AlbumistCoreTests/SortedMeaningSourceTests.swift` · `explanationsSayAllItsAlbums` | Im Fall C8 sind fünf von sieben Fotos sortiert. Nur die beiden Fotos von zu Hause bleiben offen. Der Strandvorschlag bleibt erhalten. | nicht übersetzt |
| `05-lokale-kopie.patch` | 24.2 Nr. 1 | `AlbumistCoreTests/RestoreCardWordsTests.swift` · `historyNamesTheLocalCopyAndOnlyAPossibleDeviceBackup` | Die Zeit gehört ausdrücklich zur Kopie auf dem iPhone. Ob das Gerät sie ins Backup aufgenommen hat, bleibt offen. | nicht übersetzt |
| `06-kopierfehler.patch` | 24.2 Nr. 2 | `AlbumistStoreTests/SafetyBackupRestoreFailureTests.swift` · `aFailedWriteWarnsUntilANewerCopySucceeds` und `AlbumistCoreTests/RestoreCardWordsTests.swift` · `failureReachesHistoryAndOverviewWithoutAnEarlierCopy` | Startseite und Verlauf warnen bis zum nächsten gelungenen Schreiben. Das Datum der letzten Kopie bleibt stehen. Ein Neuaufbau verspricht keine vollständige Wiederherstellung. | nicht übersetzt |
| `07-offene-alben.patch` | 24.2 Nr. 3 | `AlbumistStoreTests/SafetyBackupRestoreFailureTests.swift` · `waitingForAlbumsWarnsEvenWhenTheSecondStartRestoresNothing` und `AlbumistCoreTests/RestoreCardWordsTests.swift` · `copyWarningFollowsTheAlbumWaitEvenWithoutARestoreCard` | Solange die Zuordnung der Alben aussteht, bleibt die Lücke nach einem Neustart und nach „OK“ sichtbar. Die geschützte Kopie bleibt unverändert. | nicht übersetzt |
| [08-ortswahl.patch](08-ortswahl.patch) | 24.2 Nr. 4 | `AlbumistCoreTests/PrivacyChoicesTests.swift` · `aFailedWriteDoesNotReviveOnlinePlacesAtLaunch` | Ortsabfragen bleiben nach fehlgeschlagenem Schreiben beim nächsten Start aus. Der Speicherfehler wird angezeigt. | nicht übersetzt |
| [09-icloud-aus.patch](09-icloud-aus.patch) | 24.2 Nr. 5 | `AlbumistCoreTests/PrivacyChoicesTests.swift` · `decliningCloudAfterEnablingItSurvivesALateRestore` | Ein ausdrückliches Aus für iCloud überlebt den verspäteten Import. Unberührte Vorgaben lassen die gesicherten Werte zurückkehren. | nicht übersetzt |
| [10-erneut-lesen.patch](10-erneut-lesen.patch) | 24.2 Nr. 6 | `AlbumistStoreTests/SafetyBackupCopyRulesTests.swift` · `aRetryThatMovesAnUnreadableCopyReloadsTheChoicesBeforeAnalysis` | Nach dem Weglegen einer unlesbaren Kopie liest auch der zweite Versuch die geschützte Auswahl vor dem Weiterlaufen ein. | nicht übersetzt |

### Geänderte Sätze in beiden Sprachen

Die Zahlen und die Uhrzeit sind Beispiele. Für 01 und 02 stehen Einzahl und Mehrzahl im Katalog.

| Patch | Deutsch | Englisch |
|---|---|---|
| 01 | Beim Prüfen 1 Foto analysiert. / Beim Prüfen 2 Fotos analysiert. | Analyzed 1 photo in this check. / Analyzed 2 photos in this check. |
| 01 | Beim Prüfen 1 Foto analysiert und 1 weiteres für die neuen Bereiche angesehen. / Beim Prüfen 2 Fotos analysiert und 3 weitere für die neuen Bereiche angesehen. | Analyzed 1 photo and looked at 1 more for the new areas in this check. / Analyzed 2 photos and looked at 3 more for the new areas in this check. |
| 02 | Text auf Bildern wird gelesen | Reading text in images |
| 02 | Text auf Bildern lesen | Read text in images |
| 02 | von 1 Bild / von 13 Bildern | of 1 image / of 13 images |
| 04 | Nur gewählte Bereiche zählen. Für Reisen und Themen zusammen reicht das passende Reisealbum. | Only selected areas count. For trips and themes together, the matching trip album is enough. |
| 05 | Deine Entscheidungen, Alben und der Verlauf als Kopie auf dem iPhone. Zuletzt gesichert: 31.12.2026, 18:00. Das nächste Backup kann die Kopie enthalten. | Your decisions, albums and history. Last saved on this iPhone: Dec 31, 2026, 6:00 PM. Your next backup may include them. |
| 06 | Die Kopie auf dem iPhone ist nicht aktuell. Neue Änderungen können fehlen. | The copy on this iPhone is out of date. Recent changes may be missing. |
| 06 | Albumist prüft die Kopie. Neuere Änderungen können fehlen. Fotos, Alben und Kauf bleiben. | Albumist checks the copy. Recent changes may be missing. Your photos, albums and purchase stay as they are. |
| 07 | Solange Albumist auf die Alben wartet, kommen neue Entscheidungen nicht in die Kopie. | While Albumist waits for the albums, new decisions stay out of the copy. |

### Abgrenzung und Prüfung

- 01 und 05 ändern nur die Aussage der Texte. 01 behält die vorhandene Zahl für vollständige Analysen bei. 02 lässt die Vorausberechnung und die Bildauswahl unberührt. Der zusätzliche Mac-Test `App/AlbumistTests/AlbumistAppTests.swift` · `unitsFollowTheStepWithSingular` prüft die neue Einheit. 03 verwendet die vorhandenen Lade- und Hitzehinweise.
- 04 gilt bei gezählten Reisen und Themen und nur mit bestätigter Zuordnung zum Reisealbum. Ein bloßer Plan oder dasselbe Thema zu Hause genügt nicht. Orts- und Monatsalben bleiben unverändert. Die Monatsregel in T2-F2 widerspricht dem älteren Sollwert `SortedCountReference+Cases.swift`, C08. Der Auftrag nennt hier den Themenfall C8. Beide Referenzen bleiben unangetastet.
- 06 speichert nur ein zusätzliches Ja/Nein-Merkmal in den lokalen App-Einstellungen, damit die Warnung einen Neustart übersteht. Ein regulärer Dateipfad als Elternordner erzwingt im Test den Schreibfehler, ohne die vorherige Kopie anzutasten. Volle iPhone-Speicher und das Verhalten von iOS bei einem Abbruch des Prozesses sind am Gerät zu prüfen. Für den kürzeren Hinweis beim Neuaufbau entfällt die bisherige Ausnahme für lange Texte.
- 07 zeigt die Lücke. Keine zweite Sicherungsdatei und keine Änderung am Sicherungsformat. Der Test wechselt die Sprache erst nach dem zweiten Start. Erst nachdem die Zuordnung gelingt, wird die neue Kopie in eine leere Datenbank zurückgelesen.
- 01–07 lokal der Reihe nach mit `git apply --check --index` und `git apply --index` im Hauptordner einer frischen Teilkopie geprüft. Kein Unterschied zu den erstellten Änderungen. Katalog, Pluralformen und Textverweise auf den beteiligten Dateien statisch geprüft. Keine Aussage zu einem erfolgreichen Swift-Lauf.

### Was die letzten drei Tests abdecken

- 08 simuliert den misslungenen Schreibvorgang mit dem unveränderten alten Datensatz und öffnet die lokalen Einstellungen neu. Die Analyse übernimmt Änderungen weiter vor dem Datenbankschreiben. Der Fehlerpfad meldet den vorhandenen Systemfehler und stößt aus dieser Funktion keine Kopie des alten Werts an.
- 09 speichert bei der Änderung in den Einstellungen nur die Namen ausgeschalteter Schalter als lokale Sperre. Nur erfolgreich gespeicherte, weiterhin aktuelle Zustimmungen lösen sie. Die Kopie und das Datenbankformat bleiben gleich. Beim Start und nach dem Einlesen hat die Sperre vor der Übergabe an die Analyse Vorrang. Unberührtes Aus und ausdrücklich gewähltes Aus haben in der alten Datenbank denselben Wert. Vergangene Entscheidungen lassen sich daraus nicht rekonstruieren.
- 10 deckt das Verschieben einer unlesbaren Kopie und das Ausbleiben eines lesbaren Einstellungswerts ab. Während des erneuten Ladens wartet eine angeforderte Analyse. Erst dann darf die Warteschlange anlaufen.

Auf dem iPhone offen bleibt der Abbruch direkt zwischen Antippen und dauerhafter Speicherung. Auch lokale Einstellungen können bei einem sofortigen Prozessende verloren gehen. Sie überstehen keine vollständige Löschung der App. Für 08 bis 10 gibt es keine neuen Texte. Bei neu herausgezogenen Funktionen für die Gegenprobe zuerst die bisherige Entscheidung einsetzen. Ein fehlender Funktionsname allein beweist keinen Fehler.

Der Quelltexttest in `SafetyBackupWiringTests.swift` verlangt in 10 nun zusätzlich das Warten während des erneuten Ladens und die Freigabe nach dem Lesen.

### Stand und Reihenfolge

Alle Patches in diesem Paket sind auf `8bfc135fde63dec5198f8ace01e45556e5db7a66` in aufsteigender Nummernfolge anwendbar. Auch der gemeinsame Durchgang durch alle drei Pakete mit `git apply --whitespace=error` war auf den lokalen Ausgangsdateien erfolgreich. Der Sprachkatalog ließ sich dabei ohne doppelte Schlüssel lesen. Swift fehlt, alle Tests sind nicht übersetzt und nicht ausgeführt.
