# Reisefilm · Teil 2 von 3 · Über Apples Karte

**Eine Speicherwarnung kann nach dem Schließen des Films wieder große Kartenbilder in den Arbeitsspeicher holen.** Ein zweiter, unabhängiger Fehler kann den Film auf der Startseite unbegrenzt vor dem ersten Bild festhalten. Für diesen zweiten Fall muss die Suche nach der präsentierten Ansicht zweimal scheitern.

**15 Befunde nach Schwere.** Ein sicherer App-Absturz ist nicht belegt. „Belegt“ heißt, dass der Ablauf unter den genannten Bedingungen aus dem Code folgt. Die Zahlenbeispiele sind synthetisch und keine Messungen. Wo eine Annahme über UIKit, Photos, Metal oder das Gerät nötig ist, ist sie als Vermutung gekennzeichnet. Die Links führen direkt zu den geprüften Zeilen.

## 1. Nach dem Schließen lädt die Speicherwarnung Kartenbilder zurück

[FilmSnapshotGround.swift L194–201][q1] · [FilmSnapshotGround.swift L217–226][q2]

**Hoch · Erneutes Laden belegt, ein Abbruch durch iOS ist Vermutung.** Der Film ist weg. Gerade wenn iOS Speicher braucht, steigt der Bedarf wieder. Beim Wechsel in den nächsten Film kann der alte Ausschnitt noch im Speicher liegen.

**Beispiel.** Bei Filmsekunde 12,0 mit ✕ schließen. Ein Ausschnitt von 11,8 bis 12,3 s ist erfolgreich auf den Gerätespeicher ausgelagert, ebenso alle anderen gespeicherten Ausschnitte. Bei 390 × 844 pt, Maßstab 3 und der vorgesehenen Form 1,5 × 1,5 ergibt das 1.755 × 3.798 Pixel. Vier Byte je Pixel ergeben rund **25,4 MiB** für eine Fassung, bei zwei Farbfassungen rund **50,9 MiB**. Das ist eine Größenrechnung ohne Speicherverwaltung und Zwischenbilder.

**Ablauf.** Der Spieler schreibt die letzte Filmzeit. Beim Schließen löscht `rest()` die ausgepackten Bilder und erhöht `round`. Die letzte Filmzeit, der Aufnahmeplan und die JPEGs bleiben erhalten. Eine spätere iOS-Warnung ruft über `AppModel` und `MemoryPressure` im selben Singleton `makeRoom()` auf. Das führt `follow(time)` für die alte Zeit aus. `unpack()` lädt die jetzt wieder fehlenden Bilder mit der **neuen** Rundennummer. Die Prüfung gegen verspätete Antworten lässt sie durch. Ohne laufende Filmuhr wandern sie nicht mehr aus dem Zeitfenster.

**Gegenprobe.** Auch das zweite `rest()` beim Verschwinden lässt die Zeit stehen. Bei fehlgeschlagener Auslagerung löscht `clear()` den Plan. Nach dem regulären Abspann gibt es meist keinen passenden Ausschnitt mehr. Entscheidend ist der Abbruch mitten im Flug mit anschließender Warnung.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmGroundPictures.swift L111–113][q3]
- [FilmLens.swift L95–99][q4]
- [FilmSnapshotGround.swift L332–335][q5] · [L170–172][q6] · [L246–287][q7]
- [FilmSoftPicture.swift L9–22][q8] · [L80–84][q9]
- [FilmPlayer+Frame.swift L124–128][q10]
- [TripFlightView.swift L345–355][q11] · [L125–132][q12] · [L327–335][q13]
- [AlbumistApp.swift L37–41][q14]
- [AppModel.swift L441–446][q15]
- [MemoryPressure.swift L42–64][q16]
- [FilmGroundCover.swift L158–172][q17]

</details>

## 2. Der Film kann vor dem ersten Bild unbegrenzt warten

[TravelBookStage.swift L99–132][q18] · [TravelBookStage.swift L351–366][q19]

**Hoch · Warteschleife belegt, Auftreten der UIKit-Bedingung Vermutung.** Mit „Bewegung reduzieren“ wird ein bereits vorbereitetes Buch als Standbild übergeben. Findet die App den präsentierten Bildschirm bei beiden Versuchen nicht, beginnt der Film auch nach 10 s nicht. Schließen bleibt möglich.

**Ablauf.** Der Finder sucht beim Einhängen ins Fenster und noch einmal im nächsten Task. Bei zweimaligem Fehlschlag erhält `appeared(on:)` den Wert `nil`. Es setzt `hasOpened` und springt in `fail`, bevor `run()` den Bildtakt startet. Das Standbild hält `standing` auf 1. Nur ein laufender Takt würde nach 1,9 s die Blende beginnen. `prepare()` prüft stattdessen alle 30 ms denselben Wert. Die dunkle Fläche liegt über dem Film.

**Gegenprobe.** Die Startseite greift nach 3 s nur bei `!isOpen` ein. Hier gilt bereits `isOpen == true`. Die Grenze von 60 Bildern braucht denselben fehlenden Takt. Ein App-Wechsel setzt die Übergangsanimation ans Ende, lässt `standing` aber unverändert. Ohne vorbereitetes Standbild ist der Anfangswert 0 und die Schleife entfällt.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TravelStageFlight.swift L75–81][q20] · [L94–103][q21] · [L159–171][q22] · [L266–269][q23] · [L172–178][q24]
- [TripFlightView.swift L96–105][q25] · [L149–155][q26]
- [TravelBookCanvasHost.swift L88–106][q27]
- [TravelBookStage.swift L77–84][q28] · [L139–150][q29] · [L171–176][q30] · [L329–336][q31] · [L246–250][q32]
- [TravelBookLayers.swift L31–45][q33]

</details>

## 3. Die Warteanzeige kann einen großen Teil eines Freifilms verbrauchen

[TripFlightView.swift L267–290][q34] · [FilmColdOpenLayer.swift L14–26][q35]

**Hoch · Belegt.** Eine neue Reise kann den letzten freien Platz belegen, obwohl erst gut drei Sekunden Film zu sehen waren. Die Zählregel nennt rund zehn Sekunden tatsächlicher Wiedergabe. Es geht um den freien Platz für eine Reise. Eine Zahlung wird dabei nicht ausgelöst.

**Beispiel.** Ein Platz übrig, Start aus „Deine Welt“, App aktiv, Temperaturstufe 2, zwei reguläre Landungen 51 km auseinander, beide weit von allen bekannten Wohnorten entfernt. Ohne gespeicherte Antworten dauern zwei „Umsehen“-Anfragen je 0,65 s, eine Straßenanfrage 4 s und der Fotopuffer 1,4 s. Das sind rund 6,7 s vor dem Spieler. Bei durchgehend laufendem Zähler bleiben bis zur Prüfung bei rund 10,05 s höchstens 3,35 s mit Spieler. Wer bei 10,2 s schließt, hat den Platz dann bereits verbraucht. Die Route muss für die Autoanfrage geeignet sein.

**Ablauf und Gegenprobe.** Bei dieser Hitze entfällt das Buch. Der Fotoauftakt des normalen Films zeigt ohne Spieler nur eine dunkle Fläche und nach 0,8 s das Ladesymbol. Parallel zur Vorbereitung wertet `watching` einen fehlenden Spieler bereits als laufend, solange keine frühe Pause vorliegt. Das sichtbare Buch, der Hintergrund und `waitsForMap` würden die Uhr ausschalten. Die Kartenwartezeit kann erst der fertige Spieler melden. Späteres Anhalten erhält die schon gezählten Sekunden. Auch wenn die Titelkarte selbst mitzählen darf, liegt hier die Ladefläche darüber.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmWatchClock.swift L3–14][q36] · [L26–39][q37]
- [Purchases.swift L314–332][q38]
- [WorldMapView.swift L276–289][q39]
- [FilmSnapshotGround.swift L16–17][q40] · [L30–34][q41] · [L53–73][q42]
- [FilmRoadAsk.swift L31–39][q43]
- [FilmRoads.swift L9–19][q44] · [L40–55][q45]
- [FilmPictures+Buffer.swift L16–23][q46] · [L172–189][q47]
- [TravelBookBeginning.swift L25–45][q48]
- [TravelBookPlayer.swift L224–228][q49]
- [FilmPower.swift L7–18][q50]
- [FilmProfile.swift L45–66][q51]
- [FilmDirection.swift L99–105][q52]
- [TripFlightView.swift L62–77][q53] · [L104–105][q54] · [L170–180][q55] · [L209–223][q56] · [L237–243][q57]
- [FilmColdOpenLayer.swift L102–116][q58]
- [FilmPlayer.swift L357–360][q59]

</details>

## 4. Der erste Tipp auf eine sehr lange Reise bindet den Hauptthread

[WorldMapData.swift L113–129][q60] · [TripPhotos.swift L64–85][q61]

**Hoch · Arbeit auf dem Hauptthread belegt, sichtbare Dauer Vermutung.** Bei einer großen Reise kann die Kartenliste nach „Abspielen“ stocken, bevor überhaupt der Film erscheint. 50.000 verwendbare Fotos mit Position außerhalb des Zuhauses und 300 Orte ergeben **15 Millionen Distanzvergleiche** zuzüglich Sortierung. Die Geometrietests enthalten Reisen dieser Größenordnung. Die ältere Zeitangabe im Kommentar ist keine Messung des heutigen Codes.

**Ablauf und Gegenprobe.** Direkt in der Liste starten, ohne vorher die Reisedetails zu öffnen. Die Liste kennt den Filmtyp. Ist die Reise im Freifilmregister vorhanden, braucht sie für das Schloss keine Fotozuordnung. Beim Laden der Karte werden im Hintergrund die Fakten gruppiert, die Fotozuordnung bleibt leer. `leaveOutAlike` ruft dann auf dem MainActor synchron `lookedPhotos → photos → TripPhotos.collect` auf. Für jedes Foto durchläuft die Funktion jeden Ort. Die Begrenzung auf eine Sekunde greift erst danach beim Ähnlichkeitsvergleich. Beim zweiten Tipp mit gefülltem Cache entfällt dieser erste Durchlauf.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripGeometryTests+LocalDaysAndSpeed.swift L145–152][q62]
- [WorldMapSheet.swift L175–182][q63] · [L203–210][q64]
- [WorldMapView.swift L98–103][q65] · [L270–288][q66]
- [WorldMapData.swift L18–19][q67] · [L53–68][q68] · [L165–167][q69] · [L145–153][q70]
- [AlikePhotosFinder.swift L45–51][q71]

</details>

## 5. „Bewegung reduzieren“ verdeckt die Karte vier Sekunden lang mit einer leeren Fotofläche

[FilmPlayer+Frame.swift L155–167][q72] · [FilmPhotoLayers.swift L319–335][q73]

**Hoch · Belegt.** Drei Halte ohne eingezeichnetes Zuhause. Am ersten gibt es drei Kandidaten, alle nur in iCloud, lokal auch keine Vorschau. Die beiden anderen Halte haben lokale Bilder. Die Ortsbeschriftung liegt über Dunkelgrau. Die Fläche blendet ab Filmsekunde 3,0 ein, deckt den Bildschirm von **3,6 bis 7,6 s** vollständig und verschwindet bis 8,2 s. Bei weiter fehlendem Bild bleibt ein grauer Fotokreis auf der Karte. Der Film läuft weiter.

**Ablauf.** Die Karte startet den Reisefilm. „Bewegung reduzieren“ wählt daraus `.today`. Der erste Fotopuffer entfällt. Der Abruf gestattet keinen Netzdownload. Die Schleife durchläuft die Kandidaten, prüft die Ersatzvorschau und markiert den Halt als fehlend. Die ruhige Version blendet das Vollbild trotzdem vollständig ein. Ohne Bild zeichnet es `FilmStyle.cover` mit Weißanteil 0,07. Danach bekommt die Markierung den Typ `.photo` und ein leeres Bild.

**Gegenprobe.** Der Schutz, der ohne Foto die Karte sichtbar lässt, gilt nur für `.journey` ohne ruhige Wiedergabe. Auch wenn erstmals bei 3,1 s ein brauchbares Bild ankommt, ist die Entscheidung `.nothing` bei 3,0 s bereits gefallen. Für diesen Halt bleibt dann nur die kleine Darstellung nach der Verarbeitung. Eine rechtzeitig gelieferte Vorschau würde den Fall verhindern.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmRequest+Journey.swift L9–24][q74]
- [FilmProfile.swift L102–104][q75] · [L113–118][q76]
- [TripFlightView.swift L199–210][q77]
- [ThumbnailRequest.swift L194–198][q78]
- [ThumbnailCache.swift L84–96][q79]
- [FilmPictures.swift L303–329][q80] · [L361–369][q81]
- [TripFlight+Plan.swift L170–174][q82] · [L237–244][q83]
- [TripFlight+Today.swift L41–52][q84]
- [FilmStage.swift L41–50][q85]
- [FilmPhotoLayers.swift L50–68][q86]
- [FilmStyle.swift L16][q87]
- [TripFlight+Frame.swift L81–87][q88]
- [FilmMap.swift L213–221][q89]
- [FilmMarkers.swift L49–55][q90] · [L90–99][q91]
- [FilmPlayer.swift L340–349][q92]
- [TripFlight+OpenMap.swift L10–12][q93]
- [FilmPictures+Arrivals.swift L14–22][q94]
- [FilmPhotoArrivals.swift L22–34][q95]

</details>

## 6. Ein grauer Ausschnitt kann sogar die rechtzeitig reparierte Karte überdecken

[FilmSnapshotGround.swift L351–365][q96] · [FilmSnapshotGround.swift L264–286][q97]

**Hoch · Belegt unter den genannten Ladebedingungen.** Im Flug liegt ein grauer Fleck über einer inzwischen vollständig gezeichneten Satellitenkarte. Derselbe Fleck kann bei „Nochmal“ mit gutem Netz wiederkommen.

**Beispiel.** Der Film läuft nach Ablauf der anfänglichen Ladefrist bereits, einige Aufnahmen fehlen noch. Ein Ausschnitt ist neben höchstens sechs anderen fällig und soll ab 20,0 s sichtbar sein und bis 21,0 s reichen. Bei 19,5 s trifft die erste Aufnahme mit 25 % fehlenden Kacheln in der Mitte ein. Der zweite Versuch liefert bei 19,8 s eine vollständige Aufnahme. Es gibt keine andere Aufnahme über der Lücke.

**Ablauf.** Die erste Aufnahme überschreitet die Fehlerschwelle von 1 %. Das Programm entpackt bis zu sieben Bilder ab 0,6 s vor dem Einblenden. Bei positiver Filmzeit beginnt es direkt nach der ersten Lieferung, noch vor der Wiederholung. Die bessere Aufnahme darf die erste nur ersetzen, solange diese weder in Arbeit noch fertig ist. Schon `unpacking` reicht also, um das vollständige Bild zu verwerfen. Der Flug legt das fehlerhafte Bild als `ready` über die Karte, bei ausreichender Flugzeit mit voller Deckkraft. Ob die Live-Karte fertig ist, steuert erst das Ausblenden am Flugende.

**Gegenprobe.** Vor dem Start wartet `isWhole` noch auf die weiteren Aufnahmen. Während des Fluges entfällt diese Bedingung. Bei identischem Aufnahmeplan, Maßstab und Kartentyp bleiben das JPEG und beide verbrauchten Versuche erhalten. Das ist etwa bei gleichem Bildschirm, denselben Fotos, demselben Buchablauf und gespeicherten 3D- und Straßenergebnissen möglich. Die neue Filmnummer löst keinen dritten Versuch aus. Ein geänderter Plan löscht den Bestand.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmTimeline.swift L28–33][q98]
- [FilmBareMeasurement.swift L124–138][q99]
- [FilmGroundCover.swift L158–172][q17] · [L73–86][q100]
- [FilmSnapshotGround.swift L298–310][q101] · [L229–244][q102] · [L291–301][q103]
- [FilmPlayer+Frame.swift L124–136][q104]
- [FilmFlightGroundView.swift L48–80][q105]
- [TripFlightView.swift L181–196][q106] · [L316–337][q107]
- [FilmGroundPictures.swift L118–130][q108]
- [FilmRoads.swift L20–36][q109]

</details>

## 7. Bei langsamem Netz klappt das kurze Buch ohne Reise auf

[TravelBookPlayer+Country.swift L118–127][q110] · [TravelBookScore.swift L149–155][q111]

**Hoch · Fehlende Landschaft und Linie belegt, genaue Helligkeit Vermutung.** Eine bereits gesehene Reise erneut aus der Karte öffnen. Die Doppelseite bleibt ohne Gelände, Namen und aufgestellte Fotos. Statt der leuchtenden Route kann fast die ganze Seite aufleuchten. Der Film kann danach regulär weiterlaufen.

**Beispiel und Zeitrechnung.** Kurzes Buch ohne Startseitenübergang, erster Takt nach 0,5 s, gleichmäßige 60 Hz. Zwei neue „Umsehen“-Anfragen und eine neue Straßenanfrage brauchen zusammen 2 × 0,65 + 4 = 5,3 s. Der Kartenschnappschuss fürs Buch braucht weitere 10 s. Die Arbeit am Gelände beginnt frühestens nach den 5,3 s. Die Frist von 3 s für den Papierersatz beginnt sogar erst nach dem Laden der Fotos. Früheste Ersatzlieferung also bei 8,3 s. Die Buchuhr wartet bei 0,90 s höchstens 6 s. Bei 8,3 s Echtzeit steht sie schon bei rund **1,80 s**. Die Seite nimmt nur bis **1,00 s** neue Inhalte an.

**Gegenprobe.** Auch die spätere echte Karte scheitert an derselben Zeitprüfung für den Vorspann. Das Schlussbuch kann das inzwischen gespeicherte Gelände noch nutzen. Bei Buchsekunde 5,91 ist die Landschaftszeit etwa 4 s. Die Linie ist eingeschaltet, ihre fehlende Textur wird durch Nullen ersetzt. Damit liest der Shader überall Abstand 0 zur Route. „Nochmal“ löscht die Markierung für das kurze Buch, deshalb ist hier das erneute Öffnen über die Karte entscheidend.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TravelBookBeginning.swift L47–62][q112]
- [TripFlightView.swift L149–155][q26] · [L170–196][q113] · [L106–109][q114] · [L316–318][q115]
- [FilmSnapshotGround.swift L53–73][q42]
- [FilmRoads.swift L40–55][q45]
- [TravelBookPlayer+Country.swift L9–42][q116] · [L70–83][q117]
- [TravelBookLand.swift L53–56][q118]
- [TravelBookScore.swift L37–40][q119] · [L58–81][q120]
- [TravelBookOpening.swift L154–162][q121] · [L234–239][q122]
- [TravelBookRenderer.swift L192–195][q123]
- [TravelBookMachine.swift L77–79][q124]
- [TravelBookShader+Scene.swift L343–350][q125]

</details>

## 8. Beim Schwenk kann Metal eine fehlende Vordergrundmaske lesen

[FilmSwingMetal.swift L29–48][q126] · [FilmSwingMetal.swift L94–103][q127]

**Hoch · Fehlende Texturbindung unter der Bedingung belegt, Bildfehler oder GPU-Fehler Vermutung.** Bei Speicherdruck kann das große Foto mit dem Ortsnamen fehlerhaft erscheinen. Ein Absturz ist damit nicht nachgewiesen.

**Beispiel.** Normaler Film, Temperaturstufe 1, Halt mit zwei Fächerbildern, freigestelltem Motiv und vorbereitetem Schwenk. Für eine 900 × 600 Pixel große Maske werden 1.080.000 Byte Bilddaten benötigt. Nur das Erzeugen der RG8-Textur schlägt fehl. Beim Einblenden mit Tiefenanteil 0,5 ist die Vordergrundausgabe verfügbar.

**Ablauf und Gegenprobe.** Der Konstruktor bricht bei fehlender Farb- oder Tiefentextur ab, akzeptiert aber eine fehlende Maskentextur. Die CPU-Maske genügt, damit `FilmSwingMaker` die Bühne für den Namen einrichtet. Der Spieler wählt deshalb den Schwenk. Der Zeichner prüft die **Ausgabe** für den Vordergrund. Er wählt den Shader für beide Ebenen und bindet am **Eingang** 4 den Wert `nil`. Der Shader liest genau dort die Maske. Ohne vorbereitete Bühne oder bei einem schon zu Beginn der Bildverarbeitung zu heißen Gerät entfällt dieser Weg.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmPictures.swift L380–385][q128]
- [TripFlight+OpenMap.swift L10–12][q93]
- [FilmSwingPictures.swift L30–51][q129]
- [FilmSwingMaker.swift L41–62][q130]
- [FilmSwingLayers.swift L27][q131]
- [FilmPlayer+Showcase.swift L58–68][q132]
- [FilmStopFanLayer.swift L56–60][q133]
- [FilmSwingPrintView.swift L19–25][q134]
- [FilmSwingMetal.swift L255–259][q135] · [L195–200][q136] · [L158–164][q137]

</details>

## 9. „Nochmal“ kann nach dem Schließen wieder einen Film starten

[FilmStart.swift L259–272][q138] · [WorldMapView.swift L278–300][q139]

**Mittel · Belegt.** In „Deine Welt“ bei 0 ms „Nochmal“ tippen, bei 250 ms das weiterhin bedienbare ✕. Die Karte kehrt zurück. Ist der erneute Fotovergleich bei 800 ms fertig, öffnet sich derselbe Film wieder.

**Ablauf und Gegenprobe.** Die Reise ist freigeschaltet und die erste Ähnlichkeitsprüfung hatte ihr Zeitlimit erreicht. Darum muss die App sie wiederholen. `again()` stoppt den alten Spieler und startet über `filmsAgain` eine eigenständige Aufgabe. ✕ setzt `playing` auf `nil`. Der Starter gehört weiter der Kartenansicht. Die Aufgabe prüft die Reisedaten und den Kauf, erhält für die unveränderte Reise `.play` und setzt `playing` erneut. `starting` verhindert nur einen weiteren Start. Es gibt keine Prüfung, ob der Nutzer inzwischen geschlossen hat. Bei vollständigem Fotovergleich und sofortiger Freigabe ist das Zeitfenster viel kleiner.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmTitles.swift L275–280][q140]
- [TripFlightView.swift L316–324][q141] · [L345–355][q11]
- [WorldMapView.swift L40][q142] · [L66–76][q143]
- [WorldMapData.swift L145–153][q70]
- [AlikePhotosFinder.swift L14–18][q144]
- [FilmStart.swift L234–243][q145]
- [FilmControlsView.swift L27–36][q146]

</details>

## 10. Das Schlussbuch kann den Hauptthread genau beim Übergang anhalten

[TravelBookFarewellPlayer.swift L278–308][q147] · [FilmSmallerSizes.swift L8–15][q148]

**Mittel · Synchrones Zeichnen und Warten belegt, Dauer Vermutung.** Beispiel bei 60 Hz und Schnitt bei Filmsekunde 80,000. Bei 79,990 ist das Buch noch nicht fertig, bei 79,995 endet das Laden, bei 80,007 trifft das nächste Bild ein. Beim Wechsel zum Buch kann der Film sichtbar stocken.

**Ablauf.** Die letzten 0,55 s vor dem Schnitt sind fürs Zeichnen im Hintergrund vorgesehen. Solange `isReady` falsch ist, beginnt es nicht. Beim nächsten Bild ist der Schnitt vorbei und das Buch bereit. `take()` findet keinen vorbereiteten Entwurf und ruft auf dem MainActor `layNow()` auf. Bei 393 × 852 pt sind das 786 × 1.704 Pixel mit Himmel und Punkten. Für die verkleinerten Texturstufen folgt ein synchrones `waitUntilCompleted()`. Bereits 50 ms Wartezeit entsprächen drei Bildperioden.

**Gegenprobe.** Die Sperre von bis zu 3 s erfasst das bereits laufende Zeichnen und das erwartete Bild der eigenen Landschaft. Das noch laufende Laden des Apple-Schlussbuchs setzt keines der beiden Merkmale. Wäre das Buch auch bei 80,007 noch nicht bereit, würde `giveUp()` den Schnitt auslassen.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmPlayer.swift L255–274][q149]
- [TravelBookLayers.swift L69–92][q150]
- [TravelBookFarewellPlayer.swift L10–15][q151] · [L67][q152] · [L125–138][q153] · [L35–39][q154] · [L86–92][q155]
- [TravelBookStill.swift L33–36][q156] · [L61–73][q157]
- [TravelBookPress.swift L64–67][q158] · [L106–118][q159]
- [FilmTimeline.swift L35–37][q160] · [L185–189][q161]

</details>

## 11. Loslassen hebt die Pause nach dem Abziehen der Kopfhörer auf

[FilmMotion.swift L48–58][q162] · [TripFlightView.swift L340–343][q163]

**Mittel · Wiederanlauf belegt, Tonausgabe über den Lautsprecher abhängig vom Gerät.** Ton an, Film läuft, die App bleibt aktiv. Einen Finger auf dem Foto halten. Nach 180 ms pausiert der Film. Bei 500 ms die Kopfhörer abziehen, bei 900 ms den Finger lösen. Bild und gegebenenfalls Ton laufen ohne Tipp auf „Fortsetzen“ weiter.

**Ablauf und Gegenprobe.** Die Routenmeldung `oldDeviceUnavailable` fordert ausdrücklich eine Pause an. Der Spieler steht aber schon wegen des Fingers. `pause()` kehrt sofort zurück und merkt sich den zweiten Grund nicht. Beim Loslassen führt die Geste `resume()` aus. Sie prüft nur, ob die App aktiv ist. Der Tonspieler kann die Ausgabe wieder starten. Bei ausgeschaltetem Ton fordert die Kopfhörerregel keine Pause an. Die Sonderbehandlung für den Schlussakkord greift während eines regulären Halts nicht.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripFlightView.swift L51–60][q164]
- [FilmSoundPlayer.swift L289–292][q165] · [L303–309][q166] · [L219–228][q167]
- [FilmSoundConductor.swift L229–235][q168]
- [FilmPlayer.swift L199–218][q169]

</details>

## 12. Nach einem Anruf vor dem ersten Buchbild kann der Film stumm bleiben

[FilmSoundMachine.swift L133–160][q170] · [FilmSoundPlayer.swift L163–171][q171]

**Mittel · Fehlender Neustart belegt, Scheitern der Audioaktivierung beim Anruf Vermutung.** Ton an, erster Buchaufbau dauert 1 s. Nach 0,1 s kommt ein Anruf. Die Audiovorbereitung der App war erfolgreich, aber `setActive(true)` der Film-Engine schlägt während der Unterbrechung fehl. Nach 30 s tippt der Nutzer „Fortsetzen“. Der Film läuft bei eingeschaltetem Tonsymbol stumm.

**Ablauf.** Die Tonmaschine setzt sich vor der Aktivierung auf `.playing`. Beim Fehler fehlt `board` und der Beobachter für Änderungen der Engine ist noch gar nicht eingerichtet. Der Fehler wird protokolliert. Alle folgenden Bildaufträge scheitern an `guard … let board`. Die Meldung zum Ende der Unterbrechung löst keinen neuen Versuch aus.

**Gegenprobe.** Normalerweise könnte `goOn()` nach einer Pause die Engine neu bauen. Hier pausiert die App schon das entstehende Buch. Vor dessen erstem Bild wartet der Filmspieler. Ohne sichtbares Buch und ohne Spieler kehrt der Tontakt vor der eigenen Pausenerkennung zurück. Beim Fortsetzen ist `stands` immer noch falsch. Es fehlt der Übergang, der `goOn()` aufruft. Späteres Aus- und Einschalten des Tons kann den Fehler aufheben.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmSoundPlayer.swift L73–88][q172] · [L130–156][q173] · [L285–288][q174] · [L194–205][q175]
- [FilmSoundMachine.swift L58–68][q176] · [L78–82][q177] · [L86–106][q178]
- [TripFlightView.swift L294–303][q179] · [L340–343][q163]
- [TravelBookBeginning.swift L57–62][q180] · [L82–85][q181]
- [TravelBookPlayer.swift L202–218][q182] · [L239–243][q183]

</details>

## 13. Nach „Ton aus“ und „Ton an“ wiederholt sich der Anfang des Videotons

[FilmSoundMachine.swift L226–237][q184] · [FilmSoundDesk.swift L30–50][q185]

**Mittel · Belegt.** Ein Halt hat mindestens 6 s Tonzeit. Die App hat 6 s einer passenden eigenen Aufnahme rechtzeitig angenommen. Eine Welle ist bei Sekunde 1 zu hören, die zweite bei Sekunde 5. Bei +2 s den Ton ausschalten, bei +3 s einschalten. Das Bild läuft weiter. Die erste Welle ist nochmals zu hören, die zweite fehlt.

**Ablauf und Gegenprobe.** Die Aufnahme hat bei 48 kHz 288.000 Samples. „Ton aus“ setzt `startsAnew`. Beim Einschalten leert die Tonmaschine die Spielerliste. Der Tonplan hat für die Aufnahme ein festes Ende bei +6 s. Sobald der Pegel positiv ist, startet der nun freie Spieler die Aufnahme wieder bei Sample 0. Bei +3 s läge die passende Position ungefähr bei Sample 144.000. Die Sperre gegen doppelte Startsignale hilft hier nicht, denn für Töne mit festem Ende genügt der Pegel allein. Die normale Pause ohne Umschalten leert diese Liste nicht.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmControlsView.swift L48–64][q186]
- [FilmSoundPlayer.swift L114–128][q187] · [L174–180][q188] · [L251–262][q189]
- [FilmSoundFiles.swift L7][q190]
- [FilmSoundMachine.swift L86–106][q178] · [L172–183][q191] · [L205–219][q192]
- [FilmSoundScore.swift L195–212][q193]
- [FilmSoundConductor.swift L137–148][q194]
- [FilmSoundBoard.swift L95–104][q195]

</details>

## 14. Bei einer Vorbeifahrt kann das Hauptmotiv aus der Postkarte verschwinden

[FilmPostcardLayer.swift L59–69][q196] · [FilmPictureCut.swift L199–204][q197]

**Mittel · Belegt.** Bei einer Reise mit fünf Orten wird ein Nebenort als Postkarte gezeigt. Bildschirm 390 × 844 pt, einziger Fotokandidat am Nebenort ist ein rechtzeitig geladenes Panorama mit 3.000 × 1.200 Pixel. Der erkannte Motivmittelpunkt liegt bei x = 450, also bei 15 % der Bildbreite. Während die Karte schwebt, sieht man ausgerechnet diesen Teil des Panoramas nicht.

**Rechnung und Gegenprobe.** Für eine Vorbeifahrt wird das ganze Bild aufbewahrt. Der Fokus wird ohne Tiefenanalyse auf den schmalen Bildschirmausschnitt bezogen. Dieser ist 554,5 Pixel breit und beginnt bei x = 172,75. Darin liegt das Motiv korrekt bei 50 %. Die Postkarte verwendet dieselben 50 % jedoch für das ganze Foto. Bei 234 × 162,5 pt sieht man deshalb die Originalpixel **x = 636 bis 2.364**. Das Motiv bei x = 450 liegt außerhalb. Der Fotofächer rechnet den Fokus zurück. Die Postkarte ruft diese Funktion nicht auf.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmPlayer.swift L386][q198]
- [FilmPlayer+Frame.swift L206–211][q199]
- [FilmPictures.swift L331–339][q200] · [L349–359][q201] · [L371–379][q202]
- [FilmPictureCut.swift L233–251][q203] · [L338–345][q204]
- [FilmPostcardLayer.swift L16–37][q205] · [L106–108][q206]
- [FilmBoomerang.swift L96–110][q207] · [L127–128][q208]
- [CoverLoader.swift L118–125][q209]
- [FilmPictures+Buffer.swift L55–61][q210]

</details>

## 15. Beim zweiten Film bleiben Daten des ersten Buchs im Speicher

[StartTravel.swift L196–201][q211] · [TravelBookStage.swift L38–47][q212]

**Gering bis mittel · Doppelte Datenhaltung belegt, sichtbare Verzögerung Vermutung.** Von der großen Startseitenaufnahme aus einen Film mit Buch und rechtzeitig geladener Landschaft ansehen. „Nochmal“ tippen. Bei 100 Reisen mit je 160 ausgewählten Fotos können im zweiten Durchgang zwei Sätze mit je 16.000 Fotoeinträgen samt Zuordnungen bestehen. Jedes Höhenraster umfasst zusätzlich 621 × 451 Float-Werte, rund 1,07 MiB. Auf dem Bildschirm ist nur das neue Buch zu sehen.

**Ablauf und Gegenprobe.** `stop()` schließt das erste Buch und gibt Renderer, Texturen des Geländes und Leinwand frei. Die Startseite übernimmt für den Rückweg dieselbe `stage`. Diese hält das erste Buch weiter stark in `let book`. Darin bleiben `request` mit den Reisen und `opening.country` mit dem Raster bestehen. `begun()` gibt das bereits genutzte Buch nicht mehr heraus. Das zweite Buch baut seine Daten neu aus den Fotofakten auf. Der Befund betrifft Metadaten und Landschaft. Eine Verdopplung von Originalfotos, unbegrenztes Wachstum pro Wiederholung oder ein Leck nach Schließen der ganzen Startseitenansicht ist hier nicht belegt.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TravelStageFlight.swift L94–103][q21]
- [TripFlightView.swift L316–324][q141]
- [FilmPlayer.swift L220–230][q213]
- [TravelBookStage.swift L87–92][q214]
- [TravelBookBeginning.swift L38–62][q215]
- [TravelBookPlayer.swift L52–56][q216] · [L259–279][q217]
- [TravelBookPlayer+Country.swift L118–127][q110]
- [TravelBookRequest.swift L120–126][q218]
- [TravelBookPages.swift L21–32][q219]
- [TravelBookCountry.swift L127][q220]
- [TravelBookRelief.swift L62–72][q221]

</details>

## Welche Daten das iPhone verlassen können

[FilmSnapshotGround.swift L84–96][q222] · [FilmRoads.swift L26–49][q223] · [PRIVACY.md L290–308][q224]

Bei aktivierter Online-Karte kann Apple die angefragten Kartenausschnitte sehen. Hinzu kommen bei geeigneten Halten genaue Koordinaten für „Umsehen“ und für Autofahrten. Beispiel mit zwei regulären Halten 51 km auseinander, ohne Zwischenpunkt, ohne gespeicherte Antworten und weit von bekannten Wohnorten entfernt. Der Film kann zweimal eine einzelne Position für „Umsehen“ und einmal Start und Ziel für die Route an Apple übergeben. Er kann dabei den genauen Aufnahmeort eines Fotos verwenden. Die spätere Prüfung, ob das Bild lokal geladen werden kann, ist keine Voraussetzung dieser Anfragen.

Diese Übermittlung ist dokumentiert. Die Straßenabfrage hat eine eigene Schutzprüfung. Bei fehlender Liste der Wohnorte entfällt sie. Die Sperrzone für Routen beträgt 2 × 7.250 m um die gerundeten Wohnorte. „Umsehen“ wählt Koordinaten gesondert aus den für die Karte zugelassenen Fotopositionen oder weicht auf die Station aus. Im geprüften automatischen Filmablauf fand ich keinen Beleg dafür, dass Foto- oder Tondateien hochgeladen werden. Die vom Nutzer ausgelöste Teilen-Funktion ist davon getrennt.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmRequest+Journey.swift L16–27][q225]
- [TripPhotos.swift L103–112][q226]
- [FilmJourney.swift L115–118][q227]
- [TripFlightView.swift L170–178][q228] · [L136][q229]
- [FilmRoads.swift L59–61][q230]
- [FilmRoadAsk.swift L14–48][q231]
- [MapHome.swift L20][q232]
- [FilmSnapshotGround.swift L46–66][q233]

</details>

## Gegenprüfungen und Lesestand

- Für ein einzelnes Foto oder zwei Fotos am gleichen Ort ohne weitere Stationen scheidet der eigentliche Flug schon bei der Auswahl aus. Die Karte bietet je nach verfügbaren Bildern eine Fotogeschichte oder keine Wiedergabe an. Für Entfernung null, Datumsgrenze und Pole ist in diesem Teil kein weiterer schwerer Rechenfehler belegt. Bei der Datumsgrenze verwenden Linie und Markierung absichtlich verschiedene Längendarstellungen. [WorldMapView.swift L270–281][q234] · [WorldMapSheet.swift L299–305][q235] · [TripFilm.swift L28][q236] · [TripFilm.swift L59–63][q237] · [TripFilm.swift L187–189][q238] · [TripPhotos.swift L88–98][q239] · [FilmRoute.swift L69–82][q240] · [FilmRoute.swift L196–203][q241] · [FilmRoute.swift L221–225][q242] · [FilmMap+Ground.swift L95–110][q243]
- Beim Verlassen der aktiven App pausiert der laufende Spieler. Für Sperren und App-Wechsel ist darüber hinaus kein dauerhafter Stillstand belegt. Der Stromsparmodus allein schaltet den Buchanfang nicht aus. Hitze und knapper Speicher können ihn ausschalten. [TripFlightView.swift L113–118][q244] · [TripFlightView.swift L248–253][q245] · [FilmPower.swift L3–18][q246]
- Statische Prüfung mit Gegenlesen der Aufrufer und numerischen Kontrollrechnungen. Kein Xcode-, Swift-, Simulator- oder iPhone-Lauf. Zuerst gelesen wurden `CLAUDE.md` und die einschlägigen Zeilen in `docs/CODEMAP.md`. Außerhalb des Prüfverzeichnisses wurden Aufrufer, Folgepfade und Tests gezielt nachgelesen. Der Entwurf für das neue Gesamtkonzept ist ausgeklammert.
- **App-Commit auf `main`** [f819c8096d6ca8f1278625e23cc368ac7f09fc7d](https://github.com/fuxinger/albumist-ios/commit/f819c8096d6ca8f1278625e23cc368ac7f09fc7d)
- **Vollständig gelesen** `App/Albumist/Map/World` mit 101 von 101 Dateien und 18.199 Zeilen. Alle 101 Datei-Hashes stimmen mit den Git-Blobs dieses Commits überein.
- **Nicht vollständig gelesene Dateien in Teil 2** Keine.

[q1]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L194-L201
[q2]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L217-L226
[q3]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmGroundPictures.swift#L111-L113
[q4]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmLens.swift#L95-L99
[q5]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L332-L335
[q6]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L170-L172
[q7]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L246-L287
[q8]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSoftPicture.swift#L9-L22
[q9]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSoftPicture.swift#L80-L84
[q10]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L124-L128
[q11]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L345-L355
[q12]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L125-L132
[q13]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L327-L335
[q14]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/App/AlbumistApp.swift#L37-L41
[q15]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Model/AppModel.swift#L441-L446
[q16]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Memory/MemoryPressure.swift#L42-L64
[q17]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmGroundCover.swift#L158-L172
[q18]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L99-L132
[q19]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L351-L366
[q20]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/Start/Stage/TravelStageFlight.swift#L75-L81
[q21]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/Start/Stage/TravelStageFlight.swift#L94-L103
[q22]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/Start/Stage/TravelStageFlight.swift#L159-L171
[q23]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/Start/Stage/TravelStageFlight.swift#L266-L269
[q24]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/Start/Stage/TravelStageFlight.swift#L172-L178
[q25]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L96-L105
[q26]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L149-L155
[q27]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookCanvasHost.swift#L88-L106
[q28]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L77-L84
[q29]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L139-L150
[q30]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L171-L176
[q31]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L329-L336
[q32]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L246-L250
[q33]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookLayers.swift#L31-L45
[q34]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L267-L290
[q35]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmColdOpenLayer.swift#L14-L26
[q36]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Planning/FilmWatchClock.swift#L3-L14
[q37]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Planning/FilmWatchClock.swift#L26-L39
[q38]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Platform/Purchases.swift#L314-L332
[q39]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L276-L289
[q40]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L16-L17
[q41]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L30-L34
[q42]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L53-L73
[q43]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L31-L39
[q44]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L9-L19
[q45]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L40-L55
[q46]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures+Buffer.swift#L16-L23
[q47]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures+Buffer.swift#L172-L189
[q48]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookBeginning.swift#L25-L45
[q49]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPlayer.swift#L224-L228
[q50]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPower.swift#L7-L18
[q51]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L45-L66
[q52]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDirection.swift#L99-L105
[q53]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L62-L77
[q54]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L104-L105
[q55]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L170-L180
[q56]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L209-L223
[q57]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L237-L243
[q58]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmColdOpenLayer.swift#L102-L116
[q59]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L357-L360
[q60]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapData.swift#L113-L129
[q61]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L64-L85
[q62]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistMapTests/TripGeometryTests+LocalDaysAndSpeed.swift#L145-L152
[q63]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapSheet.swift#L175-L182
[q64]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapSheet.swift#L203-L210
[q65]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L98-L103
[q66]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L270-L288
[q67]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapData.swift#L18-L19
[q68]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapData.swift#L53-L68
[q69]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapData.swift#L165-L167
[q70]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapData.swift#L145-L153
[q71]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/AlikePhotosFinder.swift#L45-L51
[q72]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L155-L167
[q73]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPhotoLayers.swift#L319-L335
[q74]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRequest+Journey.swift#L9-L24
[q75]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L102-L104
[q76]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L113-L118
[q77]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L199-L210
[q78]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/ThumbnailRequest.swift#L194-L198
[q79]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/ThumbnailCache.swift#L84-L96
[q80]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L303-L329
[q81]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L361-L369
[q82]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Plan.swift#L170-L174
[q83]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Plan.swift#L237-L244
[q84]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Today.swift#L41-L52
[q85]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStage.swift#L41-L50
[q86]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPhotoLayers.swift#L50-L68
[q87]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStyle.swift#L16
[q88]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Frame.swift#L81-L87
[q89]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap.swift#L213-L221
[q90]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMarkers.swift#L49-L55
[q91]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMarkers.swift#L90-L99
[q92]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L340-L349
[q93]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+OpenMap.swift#L10-L12
[q94]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures+Arrivals.swift#L14-L22
[q95]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPhotoArrivals.swift#L22-L34
[q96]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L351-L365
[q97]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L264-L286
[q98]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmTimeline.swift#L28-L33
[q99]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmBareMeasurement.swift#L124-L138
[q100]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmGroundCover.swift#L73-L86
[q101]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L298-L310
[q102]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L229-L244
[q103]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L291-L301
[q104]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L124-L136
[q105]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmFlightGroundView.swift#L48-L80
[q106]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L181-L196
[q107]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L316-L337
[q108]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmGroundPictures.swift#L118-L130
[q109]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L20-L36
[q110]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPlayer+Country.swift#L118-L127
[q111]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookScore.swift#L149-L155
[q112]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookBeginning.swift#L47-L62
[q113]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L170-L196
[q114]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L106-L109
[q115]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L316-L318
[q116]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPlayer+Country.swift#L9-L42
[q117]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPlayer+Country.swift#L70-L83
[q118]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookLand.swift#L53-L56
[q119]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookScore.swift#L37-L40
[q120]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookScore.swift#L58-L81
[q121]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookOpening.swift#L154-L162
[q122]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookOpening.swift#L234-L239
[q123]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookRenderer.swift#L192-L195
[q124]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookMachine.swift#L77-L79
[q125]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookShader+Scene.swift#L343-L350
[q126]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMetal.swift#L29-L48
[q127]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMetal.swift#L94-L103
[q128]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L380-L385
[q129]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingPictures.swift#L30-L51
[q130]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMaker.swift#L41-L62
[q131]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSwingLayers.swift#L27
[q132]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Showcase.swift#L58-L68
[q133]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStopFanLayer.swift#L56-L60
[q134]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingPrintView.swift#L19-L25
[q135]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMetal.swift#L255-L259
[q136]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMetal.swift#L195-L200
[q137]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMetal.swift#L158-L164
[q138]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStart.swift#L259-L272
[q139]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L278-L300
[q140]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmTitles.swift#L275-L280
[q141]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L316-L324
[q142]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L40
[q143]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L66-L76
[q144]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/AlikePhotosFinder.swift#L14-L18
[q145]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStart.swift#L234-L243
[q146]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmControlsView.swift#L27-L36
[q147]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L278-L308
[q148]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSmallerSizes.swift#L8-L15
[q149]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L255-L274
[q150]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookLayers.swift#L69-L92
[q151]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L10-L15
[q152]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L67
[q153]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L125-L138
[q154]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L35-L39
[q155]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L86-L92
[q156]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStill.swift#L33-L36
[q157]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStill.swift#L61-L73
[q158]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPress.swift#L64-L67
[q159]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPress.swift#L106-L118
[q160]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmTimeline.swift#L35-L37
[q161]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmTimeline.swift#L185-L189
[q162]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMotion.swift#L48-L58
[q163]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L340-L343
[q164]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L51-L60
[q165]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L289-L292
[q166]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L303-L309
[q167]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L219-L228
[q168]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundConductor.swift#L229-L235
[q169]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L199-L218
[q170]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L133-L160
[q171]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L163-L171
[q172]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L73-L88
[q173]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L130-L156
[q174]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L285-L288
[q175]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L194-L205
[q176]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L58-L68
[q177]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L78-L82
[q178]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L86-L106
[q179]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L294-L303
[q180]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookBeginning.swift#L57-L62
[q181]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookBeginning.swift#L82-L85
[q182]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPlayer.swift#L202-L218
[q183]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPlayer.swift#L239-L243
[q184]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L226-L237
[q185]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundDesk.swift#L30-L50
[q186]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmControlsView.swift#L48-L64
[q187]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L114-L128
[q188]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L174-L180
[q189]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L251-L262
[q190]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundFiles.swift#L7
[q191]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L172-L183
[q192]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L205-L219
[q193]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L195-L212
[q194]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundConductor.swift#L137-L148
[q195]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundBoard.swift#L95-L104
[q196]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPostcardLayer.swift#L59-L69
[q197]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictureCut.swift#L199-L204
[q198]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L386
[q199]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L206-L211
[q200]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L331-L339
[q201]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L349-L359
[q202]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L371-L379
[q203]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictureCut.swift#L233-L251
[q204]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictureCut.swift#L338-L345
[q205]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPostcardLayer.swift#L16-L37
[q206]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPostcardLayer.swift#L106-L108
[q207]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmBoomerang.swift#L96-L110
[q208]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmBoomerang.swift#L127-L128
[q209]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/DesignSystem/CoverLoader.swift#L118-L125
[q210]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures+Buffer.swift#L55-L61
[q211]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/Start/StartTravel.swift#L196-L201
[q212]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L38-L47
[q213]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L220-L230
[q214]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStage.swift#L87-L92
[q215]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookBeginning.swift#L38-L62
[q216]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPlayer.swift#L52-L56
[q217]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookPlayer.swift#L259-L279
[q218]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookRequest.swift#L120-L126
[q219]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookPages.swift#L21-L32
[q220]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookCountry.swift#L127
[q221]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelBookRelief.swift#L62-L72
[q222]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L84-L96
[q223]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L26-L49
[q224]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/docs/PRIVACY.md#L290-L308
[q225]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRequest+Journey.swift#L16-L27
[q226]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L103-L112
[q227]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L115-L118
[q228]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L170-L178
[q229]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L136
[q230]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L59-L61
[q231]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L14-L48
[q232]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/MapHome.swift#L20
[q233]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L46-L66
[q234]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L270-L281
[q235]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapSheet.swift#L299-L305
[q236]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L28
[q237]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L59-L63
[q238]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L187-L189
[q239]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L88-L98
[q240]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L69-L82
[q241]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L196-L203
[q242]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L221-L225
[q243]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap+Ground.swift#L95-L110
[q244]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L113-L118
[q245]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L248-L253
[q246]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPower.swift#L3-L18
