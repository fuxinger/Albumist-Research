# Teil 37 · Prüfung der neuen Startseite

Stand 01.01.2027, App-`main` [`c87c49f8`](https://github.com/fuxinger/albumist-ios/commit/c87c49f8f4842a52d3243b38b3693a9f356ba679). Basis sind [PR #335](https://github.com/fuxinger/albumist-ios/pull/335) und [PR #336](https://github.com/fuxinger/albumist-ios/pull/336), die letzten zwölf Commit-Betreffzeilen, die relevanten Projektvorgaben und die unten verlinkten Aufrufpfade. Die bereits korrigierten Bild- und Layoutfehler sind ausgenommen.

## Vier Befunde am Quellstand

### 1. Nach dem Überspringen kann die Fotoarbeit erst anfangen

**Auswirkung und Ursache.** Die animierte Einführung lässt sich verlassen. Der Vorbereitungstask vom Beginn bleibt aber ohne Handle. Beim Überspringen setzt `ends()` die Phase auf `.over`. Das beendet das Warten auf die Seitendaten, überspringt jedoch den anschließenden Foto- und Maskenpfad nicht, wenn das Vorschaubild gerade bereit ist. In `prepares` beginnt die Ladegruppe vor der ersten Phasenprüfung. Auf einer großen Mediathek kann die Vorbereitung noch laufen, während die Startseite bereits bedienbar aussieht.

**Probe.** Im App-Test einen verzögerten Bildlieferanten verwenden und die Einführung überspringen, sobald das erste Vorschaubild bereitsteht. Es sollen danach keine neuen Aufträge der Einführung beginnen. Bereits eingeplante Arbeit darf bei einem kooperativen Abbruch kein weiteres Bild mehr in die Einführung schreiben. Dasselbe beim Abbau der Seite prüfen. Quellpfad belegt, tatsächliche Dauer auf dem Gerät offen.

**Patch 01** bindet den Task an die Seite, bricht ihn beim Überspringen und Verlassen ab und prüft Phase und Abbruch an den asynchronen Übergängen. [VoyageStart.swift:60](https://github.com/fuxinger/albumist-ios/blob/c87c49f8f4842a52d3243b38b3693a9f356ba679/App/Albumist/Voyage/Start/VoyageStart.swift#L60) · [VoyageStory.swift:76](https://github.com/fuxinger/albumist-ios/blob/c87c49f8f4842a52d3243b38b3693a9f356ba679/App/Albumist/Voyage/Start/VoyageStory.swift#L76)

### 2. Die Suche kann ein überholtes Hintergrundbild behalten

**Auswirkung und Ursache.** Die Suche verwendet das weichgezeichnete Bild der zuletzt gesehenen Reise. Die Aktualisierung hängt an der Bild-ID innerhalb der Reiseleiste. Wenn die letzte Reise verschwindet, wird die Leiste entfernt, während der Suchhintergrund in `VoyageRoot` weiterlebt. Auch ein neuer Ausschnitt derselben Bild-ID löst den bisherigen Beobachter nicht aus.

**Probe.** In einer Testmediathek eine Reise anzeigen, den Suchhintergrund prüfen und anschließend die Liste der Reisen leeren. Die Suche soll wieder den schwarzen Grund zeigen. In einer zweiten Probe das Gerät mit derselben Reise drehen und prüfen, dass der neue Ausschnitt übernommen wird. Datenfluss belegt, Anzeige auf dem Gerät offen.

**Patch 02** bindet den Hintergrund an die aktuelle zulässige `VoyagePhoto` auf der Seite und leert ihn bei fehlender Reise oder ausgeblendeter Vorschau. [VoyageStart.swift:195](https://github.com/fuxinger/albumist-ios/blob/c87c49f8f4842a52d3243b38b3693a9f356ba679/App/Albumist/Voyage/Start/VoyageStart.swift#L195) · [VoyageSearch.swift:44](https://github.com/fuxinger/albumist-ios/blob/c87c49f8f4842a52d3243b38b3693a9f356ba679/App/Albumist/Voyage/Start/VoyageSearch.swift#L44)

### 3. Eine überholte Vorschau der Nachbarreise wartet auf fremde Fotoanfragen

**Auswirkung und Ursache.** Die Vorschauen werden nacheinander aktualisiert. Der alte Bildschlüssel wird jeweils erst entfernt, wenn die betreffende Reise in der Schleife dran ist. Solange eine vorherige Anfrage auf den Bildlieferanten oder einen erneuten Abruf wartet, kann ein bereits aussortiertes Bild in der Nachbarreise im Speicher und in der Anzeige stehen.

**Probe.** Zwei synthetische Reisen im Vorschaufenster. Die Bildquelle der ersten Reise im Test anhalten und gleichzeitig die erlaubten Bildschlüssel der zweiten ändern. Die alte Vorschau der zweiten Reise muss beim Eintritt in den neuen Ladeauftrag verschwinden, auch wenn die erste Anfrage noch aussteht. Reihenfolge im Quellcode belegt, visueller Ablauf auf dem Gerät offen.

**Patch 03** bereinigt alle betroffenen Vorschauen und ihre Cache-Einträge vor dem ersten `await`. [VoyagePhotos.swift:88](https://github.com/fuxinger/albumist-ios/blob/c87c49f8f4842a52d3243b38b3693a9f356ba679/App/Albumist/Voyage/Start/VoyagePhotos.swift#L88)

### 4. Eine fehlgeschlagene Metal-Zuteilung kann im Stand erneut angestoßen werden

**Auswirkung und Ursache.** `SilkBundle` kann bei einer fehlgeschlagenen Pufferzuteilung `nil` liefern. Die bisherige Fertigmeldung entfernt den Schlüssel aus der Menge laufender Arbeiten, behält kein Ergebnis und ruft trotzdem `rest()` auf. `rest()` erzeugt das Bild und fordert den fehlenden Schlüssel dort erneut an. Wenn die Zuteilung wiederholt scheitert, wächst daraus im Ruhezustand eine Wiederholung ohne neuen Nutzerimpuls.

**Probe.** In einer Testfassung die Pufferanforderung für genau einen sichtbaren Schlüssel fehlschlagen lassen. Nach der ersten Fehlermeldung im Stand auf weitere Ansätze zählen. Beim erneuten Vordergrundwechsel darf der Schlüssel wieder einmal angefordert werden. Rückkopplung im Quellpfad belegt, Häufigkeit auf dem Gerät offen.

**Patch 04** merkt fehlgeschlagene Schlüssel bis zur nächsten Änderung der Reisefolge oder Rückkehr in den Vordergrund. Ein Fehlschlag fordert kein neues Bild an. [VoyageStrip.swift:185](https://github.com/fuxinger/albumist-ios/blob/c87c49f8f4842a52d3243b38b3693a9f356ba679/App/Albumist/Voyage/Start/VoyageStrip.swift#L185) · [SilkMachine.swift:105](https://github.com/fuxinger/albumist-ios/blob/c87c49f8f4842a52d3243b38b3693a9f356ba679/App/Albumist/Voyage/Silk/SilkMachine.swift#L105)

## Weitere Prüfpfade und offene Gerätemessungen

- **Schalter.** `RootView` wählt `VoyageRoot` nur im Owner-Build bei eingeschaltetem Schalter. `Navigation` ergänzt einen Owner-Zieltyp. Die herkömmliche Suche benutzt weiterhin `SearchInput()` mit `hasOwnField = false`. Die Einstellung ist im Owner-Build sichtbar und wird über die Beobachtung ohne Neustart ausgewertet. Das Diagnosebericht-Feld für die Startseite bleibt im Owner-Build auch bei ausgeschaltetem Schalter vorhanden.
- **Fotos, Alben und Käufe.** Die bearbeiteten Foto- und Maskenpfade lesen lokal. Die Suche und die Albumansichten verweisen auf bestehende Ansichten. `VoyageRoot` zeigt den vorhandenen Kaufdialog über den bestehenden Anfragezustand. Die Prüfung umfasst die neu angeschlossenen Pfade, keine vollständige Prüfung des Kaufdienstes oder aller alten Fotoaktionen.
- **Speicher und Renderzeit.** Auf der Reiseleiste sind höchstens fünf Reisevorschauen in der Ladeanforderung. Einführung und Weltkugel besitzen daneben eigene Bild- und Metal-Puffer. `SilkView.draw` wartet synchron, bis der Metal-Befehl eingeplant ist. Wie lange und wie oft dieser Pfad unter Last blockiert, ist zu messen. Die Prüfung hat keinen Spitzenbedarf bei 48 MP, Panoramen, 50.000 Fotos oder 300 Reisen ermittelt. Speicherwarnung, iCloud ohne Netz, Teilzugriff und Hintergrundwechsel benötigen Geräteproben.
- **Bedienbarkeit und Aussagen.** Die Reise hat beschriftete Vor-/Zurück-Aktionen und die Einleitung einen Ausweg. Die Einleitung wird bei aktivem VoiceOver vom Einstieg aus übersprungen. Die Weltkugel verwendet bei fehlendem Reiseziel höchstens den jeweiligen Landesmittelpunkt als Darstellung. VoiceOver-Reihenfolge, größte Schrift, iPhone SE, Bewegung, Kontrast, Tap-Zahl und die Formulierungen im gesamten Durchlauf wurden auf keinem Gerät abgenommen.

## Nachweise

Die vier App-Dateien für die Patches und die in der Suchprobe gelesene Datei wurden gegen die Git-Blobs von `c87c49f8` abgeglichen. In einer frischen lokalen Kopie ließen sich alle vier Patches in nummerierter Reihenfolge mit `git apply --check` prüfen und anwenden. Vier lokal ausgeführte Quellproben waren unmittelbar vor dem jeweiligen Patch rot und danach grün. Zusammen bleiben sie grün. Jeder Patch enthält außerdem eine Swift-Quellprobe nach dem bestehenden `AppSource`-Muster. Swift stand in der Prüfumgebung nicht zur Verfügung. Swift-Kompilierung, Swift-Tests und iPhone-/Metal-Laufzeit wurden daher nicht ausgeführt.
