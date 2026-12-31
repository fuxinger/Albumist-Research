# Paket 2 · Alben und Verlauf

Basis ist `fuxinger/albumist-ios` auf `8bfc135fde63dec5198f8ace01e45556e5db7a66` (main, PR 329).

| Patch | Fund 24.2 | Testdatei und Test | Für den Nutzer | Swift |
|---|---|---|---|---|
| `01-leeres-album.patch` | 7 | `AlbumMemoryGapTests.swift` · `emptyExtensionKeepsTheOriginalAlbum` | Leeres „Rom“ bleibt entfernbar. | nicht übersetzt |
| `02-warteliste.patch` | 8 | `InFlightAlbumsTests.swift` · `unreadableUndoIsKeptUntilItCanBeRead` | Lesefehler lässt Rücknahme offen. | nicht übersetzt |
| `03-teilkopie.patch` | 9 | `AlbumMemoryGapTests.swift` · `partialCopyAcceptsMissingAlbumOfKnownChange` | Paris kehrt neben Rom zurück. | nicht übersetzt |
| `04-rueckgabe.patch` | 10 | `AlbumMemoryGapTests.swift` · `verifiedReturnSurvivesDeletionBeforeFinalization` | „+2“ bleibt erhalten. | nicht übersetzt |
| `05-neuaufbau.patch` | 11 | `RebuildRestoreTests.swift` · `rebuildRestoresCurrentCopyWithEarlierDatabaseBesideIt` | Neue Kopie zählt. | nicht übersetzt |

## Zusätzliche Tests in derselben Datei wie der jeweilige Haupttest

- 7 · `emptyExtensionLeavesAnotherRomeAlone` lässt „Privat/Rom“ mit beiden Fotos bestehen.
- 8 · `unreadableUndoDoesNotClaimAnotherRome` prüft die geschützte Kennung und das zweite Album nach einem defekten Journaleintrag.
- 9 · `partialCopyIgnoresAnotherParisWhileOriginalIsMissing` wartet auf die ursprüngliche Kennung, obwohl ein anderes „Paris“ dieselben Fotos hat.
- 10 · `verifiedReturnDoesNotClaimAnotherFamilyAlbum` schützt „Privat/Familie“. `unverifiedReturnClaimsNothing` prüft die fehlende Bestätigung.
- 11 · `rebuildDoesNotAdoptAnotherRomeFromEarlierDatabase` lässt ein gleichnamiges Album trotz eines alten Eintrags zu dieser Kennung in Ruhe.

## Prüfung und Grenzen

Die Tests unter `Tests/AlbumistEngineTests` und `Tests/AlbumistStoreTests` entstanden jeweils vor der Änderung. Keine App-Texte geändert.
Alle zehn Ausgangsdateien stimmen laut Git-Blob-ID mit dem genannten Commit überein. Alle fünf Patches in Reihenfolge vom App-Hauptordner aus anwenden.
Lokal waren `git diff --check` und für jeden Patch `git apply --check --index --whitespace=error-all` erfolgreich.
Nach dem Anwenden entsprach der resultierende Git-Baum der bearbeiteten Teilkopie.

Swift fehlt. Kein Test wurde ausgeführt. Alle fünf Fälle sind enthalten. Besonders für 9 bis 11 steht die Gegenprobe am Ausgangsstand aus.
Bleibt ein Haupttest dort grün, den betreffenden Patch weglassen. Bei 8 ist die Entscheidung aus der App in den Store gezogen.
Für den Vorher-Test bei 8 zuerst die bisherige Behandlung von Lesefehlern als `.drop` in die neue Funktion übernehmen.

- 7 · Eine leere, verbuchte Ergänzung liefert keinen Eintrag. Der Ersatz für ein eigenes leeres Album darf dann wieder entstehen.
- 8 · Der Test macht genau einen echten Leseversuch im Arbeitsspeicher mit ungültigem Inhalt und stellt den ursprünglichen Inhalt sofort wieder her.
- 9 · Die Teilkopie enthält die gemeinsame Auftragskennung, aber nur Rom. Beim Einlesen und Aufräumen zählt auch die Albumkennung.
- 10 · Nur bestätigte Zugänge in ein bestehendes Album zählen. Der Test endet nach dem letzten Journaleintrag vor der Verbuchung.
- 11 · Sind beide Dateien vorhanden, entsteht vor dem Verschieben eine leere Datei `.albumist-rebuild`.
  Sie überbrückt auch einen Abbruch vor dem Öffnen der neuen Datenbank. Die nächste Pfadwahl mit bestehender aktueller Datei räumt sie weg.
  Schlägt das Schreiben der Markierung fehl, unterbleibt das Verschieben. Die frühere Datenbank bleibt samt ihren Begleitdateien am bisherigen Ort.

Keine Änderung am Datenbank- oder Sicherungsformat. Keine Änderung am App-Repository, kein CI-Lauf.
