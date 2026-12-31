# Paket 3 · Kauf, Analyse und Fortschritt

Basis ist `fuxinger/albumist-ios` auf `8bfc135fde63dec5198f8ace01e45556e5db7a66`. Alle zehn Kaufbefunde aus Teil 24.3 sind auf diesem Stand nachvollziehbar. Die Linux-Tests zum Kauf liegen in `Tests/AlbumistCoreTests/`.

| Patch | Fund | Linux-Test mit Datei und Name | Änderung für den Nutzer | Übersetzt |
| --- | --- | --- | --- | --- |
| `01-vorschaureihenfolge.patch` | 24.3 Nr. 1 | `PurchaseRulesTests.swift` · `firstFreeTripsFollowThePreviewEvenWhenTheNewestIsSmallest` | „Die ersten 2“ behält Wien und Paris in der angezeigten Reihenfolge. Rom bleibt offen. | nicht übersetzt |
| `02-kaufanfrage.patch` | 24.3 Nr. 2 | `PurchaseRulesTests.swift` · `pendingApprovalIsNotAStandingStatus` | Die Kaufanfrage wird einmal erklärt. Beim erneuten Öffnen verschwindet der Hinweis. Neuere Fehler bleiben stehen. | nicht übersetzt |
| `03-aktueller-preis.patch` | 24.3 Nr. 3 | `PurchaseRulesTests.swift` · `reopeningAStoreOfferReplacesTheLaunchPrice` | Beim Öffnen lädt der Knopf den aktuellen Preis. Eine alte Antwort überschreibt ihn nicht. | nicht übersetzt |
| `04-wiederherstellung.patch` | 24.3 Nr. 4 | `PurchaseRulesTests.swift` · `restoreProgressNeverAnnouncesAPurchase` | VoiceOver unterscheidet Wiederherstellung und Kauf. | nicht übersetzt |
| `05-gratiszahlen.patch` | 24.3 Nr. 5 | `PurchaseRulesTests.swift` · `settingsWaitForBothCountsEvenAfterTheStoreAnswered` | Beide Restzahlen erscheinen erst nach dem Einlesen beider Zähler und der Gerätekennung. | nicht übersetzt |
| `06-belegpruefung.patch` | 24.3 Nr. 6 | `PurchaseRulesTests.swift` · `aReceiptThatCannotBeCheckedDoesNotMeanNoPurchase` | Scheitert die Belegprüfung, empfiehlt die App eine erneute Wiederherstellung. Nur ein tatsächlich fehlender Beleg führt zum Kontohinweis. | nicht übersetzt |
| `07-kauf-erneut-pruefen.patch` | 24.3 Nr. 7 | `PurchaseRulesTests.swift` · `aMissingSecondListNeedsConfirmationUnlessThePurchaseWasRevoked` | Eine plötzlich leere Liste wird einmal nachgeprüft. Ein ungelöster Widerspruch bleibt offen. | nicht übersetzt |
| `08-filmstart.patch` | 24.3 Nr. 8 | `PurchaseRulesTests.swift` · `aPaidFilmNeedsNeitherFreeCount` | Ein bereits bezahlter Film wartet auf keinen Gratiszähler. Ein bezahlter Albumplan wartet weiter auf seine Albumzählung. | nicht übersetzt |
| `09-spaete-antwort.patch` | 24.3 Nr. 9 | `PurchaseRulesTests.swift` · `aLateCancellationCannotClearANewerRestoreResult` | Die letzte Aktion bestimmt die Meldung. Bestätigte Käufe werden weiter verarbeitet. Bei Zeitüberschreitung erscheint ein Hinweis. | nicht übersetzt |
| `10-einzelrueckgabe.patch` | 24.3 Nr. 10 | `FreeAlbumSingleUndoTests.swift` · `replayedRemovalAppliesToTheLateCopyAndSurvivesRelaunch` | Die verspätete Kopie berücksichtigt die Rückgabe von Rom. Auch nach erneutem Start sind neun von zehn Plätzen belegt. | nicht übersetzt |
| [11-aufnahme.patch](11-aufnahme.patch) | 24.1 Nr. 5 | `AlbumistEngineTests/PreviewRankFactsTests.swift` · `aRecordingNeverBecomesARecentThumbnail` | Ein Bildschirmvideo fällt aus „Gerade angesehen“ heraus. Normale Filme bleiben. | nicht übersetzt |
| [12-original.patch](12-original.patch) | 24.1 Nr. 6 | `AlbumistEngineTests/PipelineTests.swift` · `aSecondPassWithoutPermissionKeepsTheMissingOriginalVisible` | Das fehlende Original bleibt beim zweiten Lauf sichtbar, nach erfolgreichem Lesen geht der Zähler auf null. | nicht übersetzt |
| [13-hintergrund.patch](13-hintergrund.patch) | 24.1 Nr. 7 | `AlbumistEngineTests/BackgroundTimeGateTests.swift` · `aRunningTaskFromBeforePauseDoesNotPromiseMoreTime` | Nach einer Pause gilt die Hintergrundzusage ausschließlich für den zugehörigen Lauf. | nicht übersetzt |
| [14-gegenprobe.patch](14-gegenprobe.patch) | 24.1 Nr. 8 | `AlbumistEngineTests/TextFailureTests.swift` · `theOnlyScreenshotCannotFinishWithNoTextAndNoControl` | Scheitert die letzte Gegenprobe wie bei einem einzigen Screenshot, bleibt die Analyse offen. | nicht übersetzt |
| [15-jahr.patch](15-jahr.patch) | 24.1 Nr. 9 | `AlbumistEngineTests/DiskFullPlanTests.swift` · `aFailedWriteNeverPublishesTheRequestedYear` | Die Anzeige wechselt erst zum neuen Jahr, wenn es sich speichern ließ. | nicht übersetzt |
| [16-fotofrist.patch](16-fotofrist.patch) | 24.1 Nr. 10 | `AlbumistCoreTests/PhotosDeadlineTests.swift` · `aSilentLocalFallbackIsNotAFileFailure` | Bleibt die lokale Ersatzanfrage still, gilt Fotos als nicht erreichbar. Das Bild bekommt keinen Dateifehler. | nicht übersetzt |
| [17-sperrbild.patch](17-sperrbild.patch) | 24.1 Nr. 11 | `AlbumistEngineTests/AnalysisDisplayTests.swift` · `aPauseWithoutANewReportTakesPrecedenceOverEarlierSuccess` | Nach Pause und Fehler überstimmt die Pause den alten Erfolg auf dem Sperrbildschirm. | nicht übersetzt |

### Neue App-Texte

| Patch | Deutsch | Englisch |
| --- | --- | --- |
| 04 | Kauf wird wiederhergestellt | Restoring purchase |
| 05 | Wird geprüft … | Checking … |
| 09 | Der App Store antwortet noch nicht. Bitte prüfe deinen Kauf später erneut. | The App Store hasn’t replied yet. Please check your purchase again later. |

06 und 07 verwenden bei der Wiederherstellung zusätzlich den bestehenden Satz „Der Kauf konnte nicht bestätigt werden. Tippe auf „Kauf wiederherstellen“ oder versuche es später noch einmal.“ / “The purchase couldn’t be verified. Tap “Restore Purchase” or try again later.”

### Gegenproben und Grenzen

Die zehn Patches lassen sich am genannten Stand nacheinander mit `git apply` anwenden. Der Git-Index stimmt anschließend mit dem erarbeiteten Stand überein. `git diff --check` ist sauber. Swift fehlt, daher **nicht übersetzt** und kein beobachteter Rot-Grün-Lauf. Die lokalen Sprachprüfungen fanden auf dem gelesenen Ausschnitt keine fehlenden Übersetzungen. Die Gesamtprüfung meldet 18 nicht zuordenbare Ausnahmen für lange Hinweise im unvollständigen Dateisatz.

Weitere Prüfungen im Patch nutzen `PurchasePriceSourceTests.swift` sowie im App-Ziel `PurchaseStoreKitTests.swift`, `PurchasesKeychainTests.swift` und `PurchasesFilmsTests.swift`. Am Gerät bleiben die Reihenfolge der VoiceOver-Ansagen, der tatsächliche Preiswechsel, der Kontowechsel und widersprüchliche Store-Antworten zu prüfen. Bei 03 wird beim Wiederöffnen aktualisiert. Ein über den Preiswechsel hinweg ständig sichtbares Blatt hat keinen eigenen Timer. Bei 08 wurde der geschilderte Fall einer bereits bestätigten Vollversion behandelt. Bei 10 bleibt eine weitere Unterbrechung vor Eingang der verspäteten Kopie ein Risiko, weil die Vormerkung nur im Speicher liegt. Das Datenformat bleibt unverändert.

Keiner der zehn nummerierten Kaufbefunde wurde ausgelassen. Die zusätzliche unbestätigte Frage zum Abschluss eines Belegs bleibt außerhalb des Auftrags.

### Prüfung der Analyse

Die neuen Tests 11, 12 und 14 rufen die Analyse direkt auf. 12 zählt mit ausbleibendem Download zweimal eins und nach erlaubtem, erfolgreichem Lesen null. 14 lässt die bisherige Behandlung einer unbeantworteten Fotos-Anfrage unangetastet und fängt den bislang verworfenen Rückgabewert `.fails` bei der letzten Gegenprobe ab. Der Einzeltest muss auch beim zweiten Versuch ohne Fehler bis zum Ende kommen.

13, 15, 16 und 17 prüfen den Entscheid aus der App in den Linux-Modulen. Für die Vorher-Probe die bisherige Entscheidung in dieselbe Schnittstelle einsetzen. Eine fehlende Funktion ist kein fachlich roter Test. Bei 15 wirft der Schreibaufruf im Test einen Fehler. Bei 16 gilt die Änderung ausschließlich für die lokale Ersatzanfrage. Die 30 und 180 Sekunden bleiben bestehen. 17 nutzt das Pausensignal, während der alte Bericht für die Zusammenfassung erhalten bleibt.

Auf dem iPhone offen bleiben der genaue Zeitpunkt der Anzeigen, sehr rasches Umschalten zwischen Jahren und die Reihenfolge echter Rückrufe von Fotos und iOS. 11 bis 17 bringen keine neuen App-Sätze. Teil 24.1 Nr. 12 bleibt wie vorgegeben außen vor.

### Stand und Reihenfolge

Alle Patches in diesem Paket sind auf `8bfc135fde63dec5198f8ace01e45556e5db7a66` in aufsteigender Nummernfolge anwendbar. Auch der gemeinsame Durchgang durch alle drei Pakete mit `git apply --whitespace=error` war auf den lokalen Ausgangsdateien erfolgreich. Der Sprachkatalog ließ sich dabei ohne doppelte Schlüssel lesen. Swift fehlt, alle Tests sind nicht übersetzt und nicht ausgeführt.
