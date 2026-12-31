# Teil 30 · Zehn Kandidaten für fehlende Linux-Tests

App-Stand 31.12.2026: [main bf72f55f](https://github.com/fuxinger/albumist-ios/commit/bf72f55f311299f6952024f146c037dcff7d57ad). Research-Auftrag: [Teil 30](claude-20261231-AUFGABEN-30-FUER-CHATGPT.md).

CLAUDE.md, die Code-Karte, die Zuordnung zum Testplan und die unten verlinkten Nachbartests wurden abgeglichen. Die drei Pakete aus Teil 28 sind ausgenommen. Die Änderungen unten sind gedachte Fehler. **Nicht übersetzt.** Swift fehlt in dieser Umgebung. Basislauf und Lauf mit jeweils genau einer Änderung stehen aus. Die Aussage zur Lücke ist auf die gelesenen Nachbartests begrenzt.

Die Swift-Dateien gehören in die gleichnamigen Zielverzeichnisse unter App-Repo Tests/. Sie verwenden synthetische IDs, Zeiten und lokale Testhelfer. Kein Photos-Zugriff, kein StoreKit und kein App-Code gehören zu dieser Lieferung.

## Alben, Rücknahme und Neustart

### 1 · Nach Uhrkorrektur zählt weiter die gespeicherte Reihenfolge

In [AlbumRemovals.swift:14](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistCore/Planning/AlbumRemovals.swift#L14) entscheidet bei vorhandener Liste der gespeicherte Vorgänger, ob ein Entfernen nach einem Plan lag. Ein Fehler wäre, immer auf die Uhrzeit zurückzugreifen. Wird die Uhr zwischen zwei Vorgängen zurückgestellt, kann eine alte Zuordnung beim nächsten Rückgängig Fotos festhalten, die aus dem Album genommen werden sollten. [TwoPlansOneAlbumTests.swift:149](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/TwoPlansOneAlbumTests.swift#L149) prüft frische Aktionen in üblicher Zeitfolge und unterscheidet den gespeicherten Vorgänger daher nicht von der Uhrzeit.

**Test** removalJournalOrderWinsWhenTheClockGoesBack in AlbumChangeGapTests.swift. Mit gespeichertem Vorgänger bleibt nur „kept“. Der Altfall ohne Liste verwendet die Uhrzeitregel.

### 2 · Nach unklarer Rücknahme beide Schreibschritte nennen

In [UndoRemainder.swift:70](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistCore/Execution/UndoRemainder.swift#L70) sammelt das Ergebnis die noch vorhandenen, nicht eindeutig zurechenbaren Fotos je Album. Eine Zuweisung anstelle der Vereinigung würde bei zwei Blöcken nur den letzten Block stehen lassen. Die Rückmeldung würde dann einen Teil der Fotos verschweigen, die in einem fremden Album geblieben sind. [UndoHardeningTests.swift:163](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/UndoHardeningTests.swift#L163) prüft einen unklaren Schreibschritt für „Sommer“. Der breitere Vergleich in [UndoCampaignTests+Expected.swift:109](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistEngineTests/UndoCampaignTests+Expected.swift#L109) wertet aus, was die Kampagnenfälle als unklar hinterlassen.

**Test** anUncertainUndoNamesBothWritesToTheSameAlbum in AlbumChangeGapTests.swift. Eine Zeile für das bestehende Album, mit beiden unklaren Fotos, ohne das verschwundene und ohne das eigene Foto.

### 3 · Bei „Nur Erledigtes behalten“ auch den zweiten leeren Ordner erkennen

In [LeftEmptyAlbums.swift:56](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistCore/Execution/LeftEmptyAlbums.swift#L56) wiederholt der Code die Auswahl, damit neu aufgenommene Unterordner beim Elternordner mitzählen. Ein Durchgang von außen nach innen würde nur das Album und seinen direkten Ordner erfassen. Der Nutzer behielte dann einen leeren, vom abgebrochenen Vorgang angelegten Oberordner. Die Szenarien in [InterruptionWaysOutTests.swift:416](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistEngineTests/InterruptionWaysOutTests.swift#L416) prüfen diesen Abschluss mit direkten Albumkindern im Soll ([InterruptionWaysOutTests.swift:448](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistEngineTests/InterruptionWaysOutTests.swift#L448)), während [UndoKeptFolderTests.swift:164](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/UndoKeptFolderTests.swift#L164) die verwandte Rückgängig-Logik prüft.

**Test** keepingAnInterruptedPlanFindsAllItsNowEmptyAncestorFolders in AlbumChangeGapTests.swift. Album und beide leeren Ordner gehören zur Auswahl. Ein eigenes Album im äußeren Ordner erhält diesen Ordner.

### 4 · Eine neue Vorschau kann nach einer alten Übergabe wieder veralten

In [PlanFreshness.swift:26](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistCore/Planning/PlanFreshness.swift#L26) löscht das Bauen eines neuen Plans auch das Merkmal der alten Übergabe. Ohne diese Zuweisung bliebe die neue Vorschau nach zwischenzeitlichen Änderungen fälschlich frisch. So kann der Nutzer einen überholten Plan mit alten Albumentscheidungen ausführen. [PlanFreshnessTests.swift:12](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/PlanFreshnessTests.swift#L12) baut neu ohne vorherige Übergabe und [PlanFreshnessTests.swift:34](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/PlanFreshnessTests.swift#L34) setzt eine nicht angenommene Übergabe über einen anderen Einstieg zurück.

**Test** aNewPreviewAfterHandoverCanBecomeStaleAgain in AlbumChangeGapTests.swift. Die neu gebaute Vorschau wird mit der nächsten Änderung wieder veraltet.

### 5 · „Fehlendes erneut versuchen“ bleibt beim letzten abgeschlossenen Ergebnis

In [RetryPlanner.swift:80](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistCore/Planning/RetryPlanner.swift#L80) kommen nur abgeschlossene Versuche als Grundlage einer Wiederholung infrage. Lässt eine Änderung auch einen laufenden Versuch zu, überdeckt dieser das letzte brauchbare Ergebnis. Der Nutzer sähe möglicherweise eine falsche Restmenge, weil die laufende Wiederholung ihre Änderungen noch nicht abgerechnet hat. [RetriesBesideOthersTests.swift:63](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/RetriesBesideOthersTests.swift#L63) prüft eine zurückgenommene Wiederholung mitten in einer Kette und [RetryPlannerTests.swift:16](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/RetryPlannerTests.swift#L16) baut aus einem abgeschlossenen Ergebnis eine Wiederholung.

**Test** unfinishedRetriesDoNotHideTheLastSettledResult in AlbumChangeGapTests.swift. Das Kind in Arbeit übernimmt erst nach Abschluss. Das Ergebnis mit Teilfehlern zählt bis dahin weiter.

## Zugehörigkeit von Fotos zu Ort und Album

### 6 · Eine Ortsentscheidung gilt auch bei exakt neun gemeinsamen Fotos von zehn

In [DecidedPlaces.swift:80](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistCore/Proposals/DecidedPlaces.swift#L80) zählt genau 90 Prozent Übereinstimmung noch als gleicher Vorschlag. Ein striktes Größer-als an dieser Stelle verliert die bisherige Entscheidung am Rand. Ein verworfener Ortsvorschlag kann erneut auftauchen, nachdem ein einziges Foto weggefallen ist. [DecidedPlacesTests.swift:32](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/DecidedPlacesTests.swift#L32) prüft identische oder sehr ähnliche Gruppen und [DecidedPlacesTests.swift:50](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/DecidedPlacesTests.swift#L50) deutliche Abweichungen, jeweils ohne die exakte Grenze.

**Test** exactlyNineOfTenPhotosCarryThePlaceDecisionOn in PlaceAndTripGapTests.swift. Neun von zehn übertragen die Entscheidung. Acht von zehn übertragen sie nicht.

### 7 · Eine Vorschau zählt ein Foto einmal pro Album

In [PlanReviewFacts.swift:103](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistCore/Planning/PlanReviewFacts.swift#L103) sammelt die Vorschau Fotos eines Albums ohne Überschneidungen zwischen Schreibblöcken. Ein schlichtes Anhängen aller IDs würde ein Foto doppelt in derselben Vorschau zeigen. Die Zielvorschau könnte damit zu viele Fotos für ein Album ankündigen, obwohl dasselbe Foto in einem zweiten Album weiterhin einmal erscheinen soll. [PlanReviewFactsTests.swift:56](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/PlanReviewFactsTests.swift#L56) prüft drei disjunkte Blöcke und [PreviewPickerTests.swift:213](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/PreviewPickerTests.swift#L213) die Eignung von Fotos für die Kachel, jeweils ohne überlappende Blöcke.

**Test** thePreviewCountsAnOverlappingPhotoOnlyOncePerAlbum in AlbumChangeGapTests.swift. „Rom“ zeigt a, b und c genau einmal und behält seinen letzten Schritt. „Reise“ zeigt b als eigenes Mitglied.

### 8 · Ein Foto am Heimatflughafen zählt im Land, aber nicht als eigene Reise

In [CountryPhotos.swift:69](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistCore/Places/CountryPhotos.swift#L69) zählt der Länderbericht nur Reise-IDs von Fotos, die nicht als zu Hause markiert sind. Ohne diese Bedingung würde eine Reise-ID am Startflughafen die Zahl der Reisen im Heimatland erhöhen. Der Nutzer sähe dann zwei Reisen in einem Land, obwohl dort nur eine tatsächlich stattgefunden hat. [CountryPhotosTests.swift:64](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistCoreTests/CountryPhotosTests.swift#L64) prüft die Deduplizierung der Reise-IDs, setzt für seine Fotos aber nie atHome.

**Test** photosAtHomeDoNotIncreaseTheCountryTripCount in PlaceAndTripGapTests.swift. Beide Fotos bleiben im Länderbericht enthalten. In die Reisezahl geht nur der Besuch ein.

## Fortschritt und der folgende Lauf

### 9 · Der zweite Lauf beginnt mit eigener Zeitschätzung

In [AnalysisDisplay.swift:387](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistEngine/AnalysisDisplay.swift#L387) verwirft der Reset auch das alte Arbeitsvolumen und den Geschwindigkeitsfaktor. Würde der Reset stattdessen nur den Leerlauf markieren, blieben Messwerte oder Arbeitsvolumen der alten Analyse verfügbar. Bei einer neuen, viel kleineren Analyse könnte daraus eine falsche Restzeit entstehen. [AnalysisDisplayTests.swift:149](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistEngineTests/AnalysisDisplayTests.swift#L149) setzt denselben Lauf nach einer Pause fort und [AnalysisDisplayTests.swift:396](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistEngineTests/AnalysisDisplayTests.swift#L396) testet den Reset der Balkenanimation statt des Schätzers.

**Test** aSecondAnalysisDoesNotInheritTheFirstAnalysisEstimate in ProgressGapTests.swift. Der erste Lauf liefert eine Endzeit, der zweite startet ohne altes Volumen, Messrate und Schätzung.

### 10 · Ein Abstand von genau fünf Sekunden ist noch eine Messung

In [AnalysisDisplay.swift:360](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Sources/AlbumistEngine/AnalysisDisplay.swift#L360) wird erst ein Abstand über der erlaubten Grenze als Unterbrechung gewertet. Ein Größer-gleich an dieser Stelle würde eine genau an der Grenze eintreffende Fortschrittsmeldung verwerfen. Ein regelmäßig alle fünf Sekunden meldender Schritt könnte so keine verlässliche Restzeit anzeigen. [AnalysisDisplayTests.swift:100](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistEngineTests/AnalysisDisplayTests.swift#L100) verwendet halbe Sekunden zwischen den Meldungen, [AnalysisDisplayTests.swift:173](https://github.com/fuxinger/albumist-ios/blob/bf72f55f311299f6952024f146c037dcff7d57ad/Tests/AlbumistEngineTests/AnalysisDisplayTests.swift#L173) prüft eine lange Unterbrechung.

**Test** progressAtTheMaximumSampleGapStillCounts in ProgressGapTests.swift. 20 neue Einträge nach genau fünf Sekunden ergeben vier Einträge pro Sekunde. Nach sechs Sekunden gilt der Wert noch nicht.

## Abgrenzung und Abnahme

Für Kauf und Wiederherstellung liefere ich keinen zusätzlichen Fall. Die konkreten Kandidaten in diesem Bereich sind bereits im [dritten Paket von Teil 28](app-fix/paket-3/BERICHT.md) dokumentiert. Das lässt die übrige Kaufabdeckung offen. Für direkte App-Oberflächen und für das Beenden eines Hintergrund-Tasks beim nächsten Lauf liefert dieser PR ebenfalls keine zweite Variante der bestehenden Prüfungen.

Gegenprobe je Test: Die unveränderte Basis zuerst mit den neuen Swift-Funktionen prüfen. Dann jeweils nur die beschriebene Änderung in einer getrennten Arbeitskopie anwenden. Als neu bestätigt gilt ein Fall erst, wenn die Basis den neuen Test besteht, die bestehenden Tests unter der Änderung grün bleiben und der neue Test rot wird. Einen bereits anderswo erkannten oder am unveränderten Stand roten Fall aus der Liste nehmen.

- [AlbumChangeGapTests.swift](testluecken/AlbumistCoreTests/AlbumChangeGapTests.swift)
- [PlaceAndTripGapTests.swift](testluecken/AlbumistCoreTests/PlaceAndTripGapTests.swift)
- [ProgressGapTests.swift](testluecken/AlbumistEngineTests/ProgressGapTests.swift)
