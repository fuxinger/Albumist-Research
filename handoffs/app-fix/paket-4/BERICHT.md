# Teil 39 · Reisen, Orte und Zuhause

Geprüfter Stand von `fuxinger/albumist-ios` auf `main` ist `95c06e0adfb17dfcfa469268af4e1de478ed542f`. Alle Beispiele sind erfunden. Nur Vorschläge für Patches in diesem Paket. Am App-Repository, an bestehenden Alben, an Texten und Karten wurde nichts geändert.

**Ergebnis** – Bei fünf der sechs Meldungen lässt sich mindestens eine konkrete Fehlentscheidung nachrechnen. Z866 hat zwei getrennte Ursachen in verschiedenen Programmteilen. Z750 ist teilweise eingegrenzt. Für Z740 liegt der Schutz schon vor. Keine Aussage über die vier konkreten Reisen der echten Mediathek.

**Prüfstand** – Hier fehlen `swift` und `swiftc`. Das bedeutet für jede Zeile unten, dass Rot und Grün die erwarteten Ergebnisse der beigefügten Swift-Tests sind. Kompilierung, Linux-Suite und Prüfung mit der echten Mediathek stehen aus. Die Rechnung mit `python3 nachrechnung.py` lief durch. Sie bildet gezielt die Entscheidungen nach, ohne die App auszuführen. Die sieben Diffs ließen sich einzeln, nacheinander und in umgekehrter Reihenfolge auf die unveränderten Quelldateien anwenden und wieder entfernen. `git diff --check` blieb sauber. Sechs Diffs ergänzen Tests. Nur der siebte, getrennte Referenzabgleich zu Z741, berührt bestehende Testlogik. Keine alte Zusicherung wurde entfernt.

| Fall | Erwartet rot auf dem Ausgangsstand | Erwartet grün mit Patch |
|---|---|---|
| Z866 F13a | Die reine Spiegelprobe vergleicht zwei verschiedene Abende | Gleiche Reisegruppen in der kontrollierten Probe in beiden Richtungen |
| Z866 regelmäßige Orte | Ein regelmäßiger Ort im Osten, keiner im Westen | Ein Ort auf beiden Seiten mit denselben Tagen |
| Z738 | Eine Kopie kostet einen der beiden Halte oder versetzt dessen Punkt | Beide Halte behalten ihre Punkte, auch mit einer weiteren Kopie |
| Z740 | Kein neuer Fehler im untersuchten Vergleich belegt | Vorhandener Test deckt 55 von 58 ab, Zufallsfall 29 offen |
| Z741 | Das Fensterfoto zählt als Bodenfoto | Nach belegtem 40-Minuten-Halt nur noch vielleicht im Flug |
| Z747 | 30 Bilder kippen drei Abstimmungen | Die Serie hat überall eine Stimme |
| Z750 | Zwei Teile der neuen Wohnung verhindern gegenseitig ihre Erkennung | Beide gehören zur Wohnung, ein eigener Nachbar bleibt sichtbar |

## Z866 · Sonnenzeit in F13a

`Z866-f13-sonnenzeit.patch` mit `SelfCheckDetectionTests.aMirrorComparesTheSameEveningOfACommute`.

Die Kette von `LibraryRuleTests.turnedWorld` führt über `SelfCheckDetection.difference`, `TripDetector.analyse` und bei der Zeitregel über `HabitualArea` zu `Evenings.add`. Sie ruft dabei die spätere Erkennung regelmäßiger Orte nicht auf. Die Abendregel verwendet UTC-Stunde plus Längengrad geteilt durch 15. Die Spiegelung ändert diese Eingabe, obwohl alle Abstände gleich bleiben.

80 Tage in UTC. Jeden Morgen um 05:00 Uhr ein Foto in A bei 1° Breite. An den letzten 40 Tagen zusätzlich fünf Fotos in B bei 2° Breite zwischen 16:30 und 16:34 Uhr. Beide Orte liegen auf 15° Ost. A und B haben je 40 Tagespunkte. B kommt einmal neu hinzu, danach sind beide täglich vertreten. Es fehlen die vier getrennten Rückkehrwochen für `WeeklyReturns`. Der tägliche Wechsel erreicht die 60 Tage für einen weiteren Alltagsort ebenfalls nicht.

- Ost ergibt in B 17:30 bis 17:34 Uhr. Nur B zählt an diesen Abenden. Mit 68 halben Tagen Wechselkosten ergeben sich am Ende 79 zu 90 halbe Tage. Der Wohnort wechselt nach B. Am Wechseltag zählen beide, danach reichen einzelne Morgenfotos in A jeweils nicht für fünf Aufnahmen.
- West ergibt 15:30 bis 15:34 Uhr. Ohne Abendbeleg zählen beide Orte. A gewinnt mit 158 zu 90. Die fünf B-Fotos reichen täglich, die Unterbrechung seit dem Morgenfoto dauert über zehn Stunden. Das vereinfachte Modell liefert 40 statt 0 Tagesreisen. Dies ist eine Prognose für das erfundene Beispiel.
- Nur beim Vergleich mit einer gedrehten oder gespiegelten Welt erhält die Abendberechnung den ursprünglichen Längengrad. Geprüft wird weiterhin der verschobene Ort. Die App mit echten Eingaben, die Tagesgrenze, die Reihenfolge der Fotos und die Zeitverschiebungsprobe bleiben unverändert. Kein abweichendes Foto wird aus dem Ergebnis entfernt. Der Test verlangt ausdrücklich verschiedene Rohbefunde, gleiche kontrollierte Vergleiche in beiden Richtungen und einen unveränderten zweiten Ausgangslauf.

**Grenze** – Der Patch korrigiert die Bedingung des Vergleichs. Er macht die Wahl des Wohnorts bei echten, unterschiedlichen Sonnenzeiten nicht gleich. Das ist eine bewusste Trennung. Vor Übernahme F13a mit den 57 Mediatheken und der alten Konfiguration wiederholen. Zeigt die betroffene Mediathek `HomeRule.photoDays`, scheidet dieser Weg für ihren Unterschied aus. Auch die vier Abweichungen 49 gegenüber 45 und die Datierung auf eine konkrete Änderung sind offen. Die zusätzliche Zuordnung der Längengrade braucht bei der Weltprobe Speicher proportional zur Zahl der Fotos.

## Z866 · Eigener Fehler beim Pendeln

`Z866-spiegelung.patch` mit `RegularPlacesTests.aFortnightlyCommuteSurvivesReflection` und `theMiddleOfAnEvenHomeSampleMirrorsToo`. Separat anwendbar, weil der Weg über `RegularPlaces.found` von F13a getrennt ist.

Zehn Besuche im Abstand von 14 Tagen, jeweils mit einer Nacht und Rückkehr nach Hause. Die ersten sechs wechseln am Äquator zwischen 0,982° und 1,018°, die letzten vier liegen bei 1,134°. Das 5-km-Raster liefert für die ersten beiden Punkte dieselbe Spalte 20, gespiegelt −20. Der Fehler liegt hier nach der Rundung. Das obere der zwei mittleren Elemente ist ostwärts 1,018° und westwärts −0,982°. Zur zweiten Zelle sind das 12.898,6 und 16.901,7 Meter. An der 15-km-Grenze werden aus 127 Tagen zwei Abschnitte von nur 71 und 43 Tagen. Keiner erreicht die 120 Tage.

Der Mittelwert beider mittlerer Koordinaten ergibt ±1° und auf beiden Seiten 14.900,1 Meter. Vier Besuche am selben Punkt reichen. Bei 1,160° bleibt die zweite Zelle draußen. Bei gleich vielen Tagen entscheidet der erste Besuch über die Reihenfolge der Zellen. Eigene Probe dafür mit fünf und fünf Besuchen, dem ersten Punkt der zweiten Zelle bei 1,140° und den übrigen bei 1,131°. Die Probe wiederholt die Erkennung nach dem negativen Fall.

Dieselbe Wahl des oberen Mittelpunkts stand in `HomeCandidates.center` und in den Tagespunkten von `ProposalEngine.regularDestinations`. Auch sie nutzen den gemeinsamen Median. Bei zwei mittleren Längengraden über der Datumsgrenze vermeidet er den Umweg über Greenwich.

**Weitere Kanten** – Die 5-km- und 75-m-Zellen in `RegularPlaces.Cell` runden symmetrisch. Das Heimraster in `HomeCandidates` rundet ab. Exakte Grenzen und Gleichstände zwischen verschiedenen Heimzellen sowie Gleichstände an der Auswahl der zwölf stärksten 75-m-Zellen bleiben gesonderte Risiken. `GeoCell` verwendet ebenfalls Abrunden. Der Suchindex prüft Distanzen nach, `HomeDays.near` nutzt dagegen die Zellmitte. Die Rundung in `TripDetector.photoFreeDays` betrifft die Uhr. Gerundete Ortskennungen wurden beibehalten. Keine allgemeine Garantie für alle Drehungen, Pole oder Orte beiderseits der Datumsgrenze. Bei geraden Stichproben können sich auch vorhandene rechnerische Mittelpunkte verschieben. Identität und Zweitlauf mit bekannten Orten deshalb mitprüfen.

## Z738 · Mehrfach geladenes Bild

`Z738-kopien.patch` mit `TripGeometryTests.aReloadedPictureCannotMoveOrRemoveAStop`.

Ein Weg mit Aufnahmen bei 0, 2.800 und 4.300 Metern sowie ein zweiter Halt 50 km weiter. Auf der verwendeten Kugel ist das dritte Foto 2.896,7 Meter von der laufenden Mitte entfernt. Mit der doppelten Null werden es 3.362,9 Meter. Der dritte Punkt scheidet aus und die zwei übrigen Motive unterschreiten das Minimum von drei. Bei 0, 1.500 und 2.800 Metern fällt kein Halt weg, aber der Punkt mit den meisten Nachbarn im Kilometerkreis springt durch eine Kopie von 1.500 auf 0.

Nur eigenständige Bilder gründen und verschieben Gruppen. Kopien kehren über die ursprüngliche Quellnummer zu ihrer Gruppe zurück. Für den Tagespunkt und den Punkt über mehrere Tage zählen sie einmal. Der Test prüft beide Reihenfolgen, eine zweite Kopie und wieder den ersten Zustand. Die Fotozahl im Halt schließt die Kopien ein.

**Grenze** – Ist das Original an diesem Tag gar nicht zur Ortsbestimmung zugelassen, etwa wegen einer Flugzuordnung, erzeugt die Kopie keinen eigenen Halt. Namen, Titelbild, Reihenfolge bei gleichen Aufnahmezeiten und die Auswahl des Ziels nach Fotozahl können weiterhin auf zusätzliche Dateien reagieren. Die Filmfreigabe selbst ist separat auf dem Gerät zu prüfen.

## Z740 · Abgewählter Ort

Kein Patch. In `DecidedPlaces.isOfAPlace` steht bereits `.frequentPlace`. `almostSame` verlangt mindestens 90 % der größeren Menge. 55 gemeinsame von 58 Bildern ergeben 94,83 %, 9 von 10 genügen exakt, 89 von 100 scheitern. `DecidedPlacesTests.theSamePhotosUnderAnotherName` prüft bereits den ersten Übergang.

Wichtig für die Gegenprobe ist Zeile 235 in `DecidedPlacesRunTests.swift`. `inRandomLibraries` läuft nur mit 1 bis 16. Fall 29 braucht einen eigenen lokalen Aufruf von `try await inRandomLibraries(29)` in dieser Testsuite. Nach Ablehnen, Umbenennen, erneutem Einlesen und einer weiteren Kopie sowohl die offenen als auch die abgewählten Vorschläge prüfen. Mit 55 von 59 bleibt die Grenze erfüllt, mit 55 von 62 unterschritten. Weder der echte Fall noch ein Zweitlauf der Datenbank sind hier verifiziert.

## Z741 · Rückflug nach Aufenthalt

`Z741-flughafen.patch` mit `AirborneFilterTests.aReturnAfterFortyMinutesDoesNotGroundAWindowPhoto`.

Ein Fensterfoto ohne vorheriges Abflugfoto, 333,5 km in 30 Minuten zum Flughafen und 556 km zurück in insgesamt 100 Minuten ab Ankunft. Die erste Strecke übersteigt 400 km/h und die Rückstrecke 200 km/h. Der Umweg löst bislang das Veto gegen ein mögliches Flugfoto aus. Zwischen Hin- und Rückflug können jedoch zwei frische Positionen am Boden liegen. Die Probe verschiebt die zweite um rund 22 m.

Nur bei der einseitigen Prüfung `mayBeInFlight` entfällt das Veto nach mindestens 2.400 Sekunden innerhalb von 3 km mit zwei zeitlich getrennten Positionsbestimmungen. Die Flugbestätigung bleibt unverändert. Vorwärts und rückwärts, nach 2.399 Sekunden, mit eingefrorener Position, ohne zweites Bild sowie bei Wiederholung prüfen. Das Fensterbild darf nur bei belegtem Halt in `maybeInFlight` landen. Die Flughafenbilder bleiben Bodenfotos.

**Getrennt** – `Z741-referenz-separat.patch` bildet die Ausnahme in der unabhängigen langsamen Vergleichsrechnung von `AirborneFilterTests+Reference.swift` nach. Die alte Referenz kennt das 40-Minuten-Kriterium nicht und würde diesen Fall gegenteilig beurteilen. Erst den neuen Verhaltenstest mit dem Hauptpatch beurteilen, dann die Referenz getrennt prüfen. Es wurde kein Fehlschlag einer bestehenden Testsuite beobachtet. Ein langer Aufenthalt mit nur einem Foto oder durchgehend identischem GPS-Punkt bleibt absichtlich unentschieden. Die Auswirkung auf eine Länderkarte wurde nicht am Gerät beobachtet.

## Z747 · Serie vor dem Umzug

`Z747-serien.patch` mit `HomeAlbumTests.aBurstOnAVisitBeforeMovingIsOneVote`.

Zwölf einzelne Aufnahmen an sechs Abenden zu Hause und eine Serie mit 30 Bildern bei einem Besuch vor dem Umzug. Der Anteil wechselt von 12/42 auf 12/13. Dreißig unabhängige Aufnahmen bleiben dreißig. Dieselbe Gewichtung gilt für den Alltagsanteil und die Tabelle des gewählten Heimumkreises. Im zweiten Beispiel entfällt auf eine kleine Ortschaft mit dieser Serie und zwei entfernten Bildern ein Anteil von 32/44, nach Korrektur 3/15. Im Heimradius sind es 1/13 und nur eine von drei Aufnahmen dieses Ortes. Beide Kriterien sind dann verfehlt.

Die Zuordnung erfolgt mit `LibraryProfile.sharedShots`. Die Mediathek enthält weiterhin 44 Dateien. Der Test vergleicht außerdem eine einzige Aufnahme, umgekehrte Eingabereihenfolge und 30 unabhängige Auslösungen. Bei widersprüchlichen Ortsbezeichnungen derselben Serie entscheidet für die Ortstabelle deterministisch die kleinste zulässige Bildkennung. Bei abweichenden Ortsdaten ist das ein Kompromiss. Der normale Vorschlagsweg übergibt das Profil. Wer isoliert einen `HomeContext` mit leerem Profil erzeugt, hat keine Gruppenzuordnung. Gemischte Heimkennzeichen innerhalb derselben Serie und große Mediatheken weiter prüfen.

## Z750 · Zwei Teile einer neuen Wohnung

`Z750-umzug.patch` mit `HomeAlbumTests.theTwoHalvesOfANewFlatCannotVetoEachOther`.

Die alte Wohnung liegt weit entfernt. Am neuen Wohnort sind zwei Gruppen rund 100 m auseinander, beide an zehn Abenden fotografiert. Zehn ist weniger als zweimal zehn. Damit scheiden beide im Wettbewerb aus, bevor `joiningSplitHomes` sie verbinden kann. Bei mindestens 80 % gemeinsamen Abenden **in beiden Richtungen** und höchstens 200 Metern behandelt der Abendvergleich die zweite Gruppe als Teil derselben Wohnung. Ohne weitere Konkurrenz gilt weiter die strengere Hälfte aller Abende. Die Tagesausnahme für ausdrücklich gewählte Wohnungen bleibt unberührt.

Bei zehn bzw. acht gemeinsamen Abenden werden beide Teile berücksichtigt. Bei sieben von zehn oder 250 Metern bleiben die beiden unklaren Vorschläge bestehen. Ein Wiederholungslauf und ein bereits gewählter Teil sind im neuen Test enthalten. Für benannte und bestehende Alben gilt weiterhin der Schutz in `withoutHome`.

**Teilbefund** – Der Fall erklärt nahe, fast deckungsgleiche Gruppen. Eigenständige Ortsalben kleiner Nachbarorte ohne diese Abendbelege sind damit nicht allgemein gelöst. Ein pauschales Ausblenden könnte Park, Café oder Arbeitsplatz treffen. Zwei unabhängige Nachbarn mit nahezu identischen Abenden bleiben ein Risiko. Vor Übernahme die Umzugstests mit abweichenden Abenden und mit einem zweiten Durchlauf nach Wahl, Ablehnung oder Benennung prüfen.

## Gegenprobe unter Linux

Jeden Hauptpatch zunächst auf einem sauberen Stand nur mit seinem neuen Test anwenden. Den Namen aus dem jeweiligen Abschnitt verwenden. Beispiel für den Kopienfall im App-Arbeitsbaum mit der Paketablage in `$PAKET`.

```sh
p="$PAKET/Z738-kopien.patch"
git apply --check "$p"
git apply --include='Tests/**' "$p"
swift test --filter aReloadedPictureCannotMoveOrRemoveAStop
git apply --include='Sources/**' "$p"
swift test --filter aReloadedPictureCannotMoveOrRemoveAStop
```

Danach die betroffenen Suiten zusammen mit den bisherigen Fällen, `LibraryRuleTests`, `DecidedPlacesRunTests` einschließlich des gesonderten Falls 29 und der gesamten Linux-Suite prüfen. Für die langsame Flugreferenz den getrennten Diff berücksichtigen. Keine Freigabe zum Einbau aus den Modellrechnungen allein.
