# Reisefilm · Teil 3 von 3 · Kamera, Zeiten und Fotoauswahl

**Ein extrem flaches Bild kann beim Freistellen einen ungültigen Arrayzugriff auslösen.** Bei einem sehr schmalen Hochformat kann die Tiefenberechnung fast ein GiB für ein Foto brauchen. Beides hängt von den Bildmaßen ab, die die Fotos-App liefert. Bei gewöhnlichen Bildern sind andere Folgen direkt nachvollziehbar. Bei zwei 30 km entfernten Orten kann der 15. Besuch die Abspielmöglichkeit kosten. Über die Datumsgrenze kann der Film die Reise umdrehen.

**15 Befunde nach Schwere, davon sechs hoch.** „Belegt“ heißt, dass die beschriebene Folge unter den genannten Voraussetzungen aus dem Code folgt. „Vermutung“ kennzeichnet eine offene Annahme über das Gerät oder die sichtbare Wirkung. Die Zahlen sind Rechenbeispiele und Testdaten. Die Links führen zum geprüften Stand. Zu jedem Befund lassen sich die Aufrufer und weitere Belege aufklappen.

## 1. Ein extrem flaches Foto kann die App beim Freistellen beenden

[FilmCutout.swift L42–46][q1] · [FilmCutout.swift L124–128][q2]

**Hoch · Indexfehler belegt, Auftreten auf einem iPhone Vermutung.** Der Film bricht bei der Vorbereitung einer Landung ab. Das kann schon vor dem betroffenen Foto passieren.

**Beispiel.** Bei drei regulären Halten erhält die zweite Landung im kombinierten Reisefilm detailliertes 3D. Auf 390 × 844 pt bei dreifacher Bildschirmauflösung ist der letzte verfügbare lokale Kandidat ein sehr schmaler Ausschnitt. Bei 1.536 × 4 Pixeln im ganzen Bild hat die kleine Kopie 384 × 1 Pixel. Angenommen, die ersten 192 Pixel der Kopie sind gleichmäßig schwarz und ab Pixel 192 wechseln Weiß und Schwarz. Die Himmelserkennung übernimmt die gleichmäßige linke Hälfte. Die starken Wechsel rechts wertet sie als Boden. Die einzelne Zeile ist zugleich der untere Rand, der Boden übersteht daher die Bereinigung.

**Ablauf und Gegenprobe.** `FilmPictures` nimmt auch eine unscharfe Vorschau, wenn kein weiterer Kandidat folgt. Ist der Zuschnitt vor dem Öffnen fertig, ruft `startCutout` für diese Landung die Freistellung auf. Die Größenprüfung erlaubt eine Zeile. Eine einheitliche Maske würde vorab ausscheiden, die gemischte erreicht `quality`. Bei x = 192 ist `sky[192]` falsch, also liest `||` den zweiten Operanden `sky[384 + 192]`. Index **576** liegt außerhalb von 0 bis 383. Die Qualitätsentscheidung folgt erst danach. Ob Photos genau einen solchen Streifen liefert, konnte ich nicht am Gerät prüfen.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmShowcase.swift L152–155][q3]
- [FilmProfile.swift L61–65][q4]
- [TripFlightView.swift L197–210][q5]
- [FilmPlayer+Showcase.swift L11–15][q6]
- [FilmPictures.swift L331–339][q7] · [L349–359][q8] · [L366–385][q9] · [L90–91][q10] · [L121–123][q11]
- [FilmPhotoArrivals.swift L23–26][q12]
- [FilmPictureCut.swift L307–314][q13] · [L59–63][q14]
- [FilmCutoutPictures.swift L70–75][q15] · [L20–24][q16] · [L30–33][q17] · [L41–53][q18]
- [FilmPlane.swift L68–72][q19]
- [FilmCutout.swift L61][q20]
- [FilmSkyCut.swift L13–20][q21] · [L28–38][q22] · [L41–69][q23] · [L71–95][q24] · [L143–177][q25]
- [FilmSnapshotGround.swift L25–34][q26] · [L53–80][q27]
- [FilmPlanner.swift L86–88][q28]
- [FilmPass.swift L58–63][q29]

</details>

## 2. Viele Besuche an denselben Orten können den Filmstart auch beim zweiten Mal verzögern

[TripPhotos.swift L197–216][q30] · [FilmJourney.swift L35–42][q31]

**Hoch · Arbeit auf dem Hauptthread belegt, sichtbarer Hänger Vermutung.** Auf „Abspielen“ kann die Karte längere Zeit nicht reagieren. Auch beim zweiten Start entsteht dieselbe Arbeit.

**Beispiel.** Eine zusammenhängende Reise mit 200 Tagen, täglich 250 verschiedenen regulären Fotos, abwechselnd an zwei verschieden benannten Orten im Abstand von 300 km. Beide liegen fern des Wohnorts. Zwischen dem letzten Bild am einen und dem ersten am anderen Ort liegen jeweils mindestens zwölf Stunden. 50.000 Fotos verteilen sich auf je 100 Besuche pro Ort. Für jede Foto-ID prüft `known.contains` nacheinander Listen der Länge 0 bis 99. Das ergibt rechnerisch **247,5 Millionen Vergleiche**. Dazu kommen je fünf Millionen Einträge für Stationsnummern und Foto-IDs, noch vor der zeitlichen Eingrenzung. Schon die Stationsnummern brauchen auf einem 64-Bit-Gerät rund 38 MiB Nutzdaten.

**Ablauf und Gegenprobe.** Die Route darf 200 Punkte behalten. Auch der maximale Zusammenfassungsradius von 250 km trennt die Orte noch. Bei zwei Hauptorten kürzt `collapseHubReturns` keine Besuche. Nach der Ähnlichkeitssuche baut `WorldMapView` den `FilmRequest` synchron auf dem MainActor. `FilmJourney.Choice` ordnet jedes Foto zunächst allen Besuchen seines Orts zu. Erst `scopedPhotos` trennt die Tage. Die Begrenzung der Landungen kommt noch später. Der Cache aus Teil 2, Befund 4, spart nur das frühere Einsammeln der Fotos. Der vorhandene Laufzeittest verteilt 50.000 Fotos auf 300 Stationen ohne dieses Pendeln. Es handelt sich um eine vorübergehende Speicherspitze.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripDetector.swift L247–269][q32]
- [TripGeometryBuilder+Route.swift L70–73][q33] · [L117–136][q34] · [L170–172][q35]
- [MapModel.swift L237][q36]
- [TripFilm.swift L37–39][q37] · [L66–75][q38] · [L179–189][q39]
- [FilmRoundTrip.swift L55–61][q40] · [L166–168][q41] · [L198–208][q42] · [L106–137][q43]
- [FilmStart.swift L246–266][q44]
- [WorldMapView.swift L278–288][q45]
- [FilmRequest+Journey.swift L7–11][q46]
- [FilmJourney.swift L59–71][q47]
- [FilmDirection.swift L186–206][q48]
- [FilmJourneyWorkTests.swift L101–132][q49]
- [WorldMapData.swift L113–129][q50]

</details>

## 3. Die Tiefenberechnung kann für ein einziges Bild knapp ein GiB ansammeln

[FilmDepthWindows.swift L23–39][q51] · [FilmSwingMaker.swift L68–78][q52]

**Hoch · Speicherrechnung belegt, Extremformat und Abbruch durch Speicherdruck Vermutung.** Während der Film läuft, kann die Vorbereitung eines Fotos viel Speicher binden. Mögliche Folgen sind ein ausbleibender Tiefeneffekt oder ein Ende der App durch iOS.

**Beispiel.** Ein regulärer Halt ohne Vorbeifahrt und ohne besondere 3D-Landung. Auf 390 × 844 pt bei dreifacher Bildschirmauflösung ergibt der einzige verfügbare Kandidat ein ganzes Bild von 2 × 1.800 Pixeln. Die Tiefenkopie misst 1 × 900. Das Teilfenster rundet auf 1 × 1. Aus 28 % Überlappung folgen `ceil(899 / 0,72) = 1.249` Schritte. Mit beiden Endpunkten und dem Ganzbild ergeben sich 1.251 Modellaufrufe, teils für identische Positionen. Bei vollständigem Durchlauf sind das **1.251 × 518 × 392 × 4 = 1.016.092.224 Byte** oder rund 969 MiB allein für die Ergebnisse.

**Ablauf und Gegenprobe.** In der Release-Version, bei kühlem Gerät, normaler Bewegung und verfügbarer Grafik- und Modellunterstützung ruft `FilmPictures` auch für ein einzelnes rechtzeitig geladenes Bild `startSwing` auf. `look` kopiert jedes Resultat in ein neues Float-Array. `seen` hält alle bis `joined` fest, auch über die einzelnen Autorelease-Pools hinweg. Erst anschließend verwirft `FilmSwingLayers` Bilder mit Breite oder Höhe bis 40. Ein Abbruch des Auftrags oder ein fehlendes Modellergebnis verkürzt den Durchlauf. Die Zahl ist eine bedingte Spitze und kein dauerhafter Speicherverlust.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripFlightView.swift L197–210][q5]
- [FilmPictures.swift L121–123][q11] · [L331–339][q7] · [L349–359][q8] · [L366–385][q9] · [L90–91][q10]
- [FilmSwingPictures.swift L32–49][q53]
- [FilmSwingMaker.swift L15–21][q54] · [L39–48][q55] · [L96–100][q56] · [L123–136][q57]
- [FilmCutoutPictures.swift L41–45][q58]
- [FilmDepthWindows.swift L7][q59] · [L42–51][q60]
- [FilmSwingLayers.swift L27][q61] · [L41–42][q62]
- [FilmSwingTests.swift L178–183][q63]
- [FilmPictureCut.swift L227–230][q64] · [L307–314][q13]
- [FilmPower.swift L18][q65]

</details>

## 4. Ein zusätzlicher Besuch lässt „Abspielen“ verschwinden

[TripFilm.swift L66–75][q38] · [WorldMapSheet.swift L298–306][q66]

**Hoch · Belegt.** Eine vorher abspielbare Reise lässt sich nur noch als Fotogeschichte öffnen. Die Karte nennt als Grund zu wenige Orte mit genug Fotos.

**Beispiel.** Zwei verschieden benannte Urlaubsorte A und B, 30 km voneinander entfernt und weit weg von zu Hause. Sieben Tage lang jeweils vier eigenständige Fotos um 9 Uhr in A und vier um 15 Uhr in B. Mit diesen 14 Besuchen gibt es einen Film. Vier weitere Fotos in A am achten Tag ergeben 15 Besuche und insgesamt 32 Bilder in A und 28 in B. Damit entfällt der Film.

**Ablauf und Gegenprobe.** Die langsamen Wechsel bleiben in der Route. `TripFilm` beginnt bei 8 km Radius. Weil die Liste mehr als 14 Stationen hat, erhöht die Schleife den Radius auf 11,2, 15,68, 21,952 und schließlich **30,7328 km**. In diesem Schritt fallen sämtliche Besuche in eine Gruppe. `kind` liefert `.photoStory`, die Fotoprüfung behält das Ergebnis. Die Fotospanne liegt über 25 km, daher erscheint die Meldung über fehlende Orte. Karte und Startseite prüfen den Typ vor dem Start. Die eigentliche Filmplanung würde mit 8 km beide Orte unterscheiden und erst später die Zahl der Landungen begrenzen. Der Test für lange Reisen prüft nur die Obergrenze der Stationszahl.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripGeometryBuilder+Route.swift L33–73][q67] · [L117–164][q68]
- [TripFilm.swift L20–28][q69] · [L37–39][q37] · [L60–63][q70] · [L86][q71] · [L100–104][q72] · [L110–136][q73] · [L179–189][q39] · [L139–152][q74]
- [TripPhotos.swift L91–98][q75]
- [WorldMapData.swift L100–104][q76]
- [WorldMapSheet.swift L315–327][q77]
- [WorldMapSheet+Play.swift L53–56][q78]
- [StartTravel.swift L103–105][q79] · [L131–137][q80]
- [FilmRoundTrip.swift L55–61][q40] · [L166–168][q41]
- [FilmDirection.swift L196–206][q81]
- [TripFilmTests.swift L130–136][q82]
- [TripGeometryBuilder.swift L187–198][q83]

</details>

## 5. Über die Datumsgrenze fliegt der Film in die Gegenrichtung

[FilmRoundTrip.swift L74–91][q84] · [TripGeometryTests+DateLine.swift L74–92][q85]

**Hoch · Belegt.** Die reale Reihenfolge ist Tokio → Honolulu. Die erste Landung des Films liegt in Honolulu, die zweite in Tokio. Fotos und Ortsnamen wechseln mit.

**Beispiel aus dem Testbestand.** Vier Fotos in Tokio am 14.06.2023 um 23 Uhr UTC, dort schon 15.06. um 8 Uhr. Sieben Stunden später vier in Honolulu am 15.06. um 6 Uhr UTC, dort noch 14.06. um 20 Uhr. Alle acht sind für den Film geeignet. Die Strecke ist über 6.000 km lang.

**Ablauf und Gegenprobe.** `TripGeometryBuilder` ordnet die Route zeitlich korrekt. Der Test endet mit den Ortsindizes `[0, 1]` und den lokalen Tagen `[15, 14]`. `rawVisits` sortiert anschließend zuerst nach Ortstag und nur bei gleichem Tag nach Routenindex. Damit entsteht `[1, 0]`. Auch `TripFilm` sortiert so. Der große Abstand und die Fotos an beiden Orten erhalten beide Halte. `FilmDirection` behält die Eingabereihenfolge bei. `FilmRequest` übernimmt genau diese Stationen für Flug, Beschriftung und Bilder.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripGeometryBuilder.swift L143–149][q86] · [L168–172][q87] · [L203–205][q88]
- [FilmRoundTrip.swift L55–61][q40]
- [TripFilm.swift L110–123][q89] · [L179–189][q39]
- [FilmJourney.swift L35–42][q31] · [L59–72][q90] · [L125][q91]
- [FilmDirection.swift L116–128][q92] · [L186–198][q93]
- [FilmRequest+Journey.swift L9–23][q94]

</details>

## 6. Zwischen Madrid und Neuseeland verlängert ein Foto die Strecke um fast 40.000 km

[FilmRoundTrip.swift L308–320][q95] · [PinGrouping.swift L240–251][q96]

**Hoch · Rechenfehler belegt.** Die Route führt nach dem ersten Erreichen Neuseelands fast bis Madrid zurück und wieder nach Neuseeland. Die Kamera folgt der falschen Strecke. Wenn die Entfernungszeile erscheint, steht dort im deutschen Zahlenformat „59.990 km“.

**Beispiel.** Je zehn geeignete Bodenfotos am ersten Tag in A bei Madrid (40,4° N, 3,7° W) und am vierten Tag in C in Neuseeland (40,4° S, 176,5° E). Ein einzelnes für die Karte zugelassenes Bodenfoto an Tag drei in B (40,4° S, 176,1° E). A → B misst 19.998,18 km, B → C nur 33,87 km. B hat zu wenige Bilder für einen eigenen Ort, liegt aber im Zeitfenster und über 1.200 m von beiden Halten entfernt.

**Rechnung.** Die Glättung projiziert alle Punkte um A. B und C liegen knapp auf verschiedenen Seiten des Gegenpunkts zu A. In der Projektion haben sie x-Werte von +19.998,17 und −19.998,17 km bei jeweils y = −22,62 km. Die Kurve läuft dadurch fast wieder durch den Ursprung der Projektion. Einer der sieben erzeugten Zwischenpunkte liegt bei 40,1755° N, 3,6907° W. Die acht Teilstrecken ergeben **59.994,38 km statt 20.032,05 km**.

**Gegenprobe.** `FilmProfile` reicht die Zwischenpunkte an `FilmRoute`. Über 600 km entfällt die Straßenanfrage. Weil die Strecke Zwischenpunkte hat, entfernt `FilmPlanner` den vorgesehenen Zeitsprung. `follow` bezieht Weg und Kamera aus dieser Route. `legMeters` gibt deren Länge weiter. Für die Textzeile muss der normale Film mindestens zwei Sekunden Platz finden. Die fehlerhafte Strecke bleibt auch ohne Text bestehen.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [MapModel.swift L228][q97]
- [TripGeometryBuilder+Places.swift L58–61][q98]
- [FilmJourney.swift L140–149][q99] · [L175–199][q100]
- [FilmRoundTrip.swift L295–306][q101] · [L380–394][q102]
- [PinGrouping.swift L266–274][q103]
- [GeoMath.swift L4–14][q104]
- [FilmProfile.swift L57][q105] · [L73–75][q106] · [L137–142][q107]
- [TripFlight+Setup.swift L121][q108] · [L183–192][q109]
- [FilmRoute.swift L36–46][q110] · [L125–129][q111] · [L158–175][q112] · [L195–207][q113]
- [FilmRoadAsk.swift L19][q114] · [L31–37][q115]
- [FilmPlanner.swift L70–72][q116] · [L307–336][q117]
- [FilmBigTrip.swift L70–81][q118]
- [TripFlight+Lines.swift L82–87][q119]
- [FilmStart.swift L146–151][q120]
- [FilmTexts.swift L117–121][q121] · [L141–146][q122]
- [FilmStory.swift L21][q123] · [L82–106][q124]
- [FilmLegLineView.swift L10–29][q125]
- [TripFlight+Jump.swift L88–94][q126] · [L54–57][q127]
- [TripFlight+Plan.swift L50][q128]

</details>

## 7. Liegt das zweite Foto nur in iCloud, können im ersten beide Gesichter fehlen

[FilmPhotoFraming.swift L119–152][q129] · [FilmPlayer+Frame.swift L240–254][q130]

**Mittel · Belegt bei den genannten Gesichtsdaten und fehlender lokaler Vorschau.** Statt der beiden Personen sieht man mehrere Sekunden lang nur die Bildmitte.

**Beispiel.** Drei gleich gut bebilderte Orte mit je vier Fotos. Am mittleren Halt ohne besonderen Höhepunkt ist der Aufenthalt mit 30 Minuten am längsten. Die beiden bestbewerteten Bilder sind Querformate, liegen 20 Minuten auseinander und haben getrennte Schlagwörter und Bewertungen +0,6 und +0,4. Nur das erste ist lokal verfügbar. Im Bild mit 4.032 × 3.024 Pixeln sind zwei gleich große Gesichter erkannt, je 8 % breit, Mittelpunkte bei 10 % und 90 %. Auf 390 × 844 pt bleibt horizontal nur `(390 / 844) / (4 / 3) = 34,66 %`, mittig **32,67 % bis 67,33 %**. Beide Gesichter liegen vollständig außerhalb.

**Ablauf und Gegenprobe.** Die Paarwahl richtet sich nach Metadaten. Für ein geplantes Paar erzwingt `FilmPhotoFraming` den Ausschnitt trotz `stillClipsFace`. Ohne Paar würde es das ganze Foto wählen. `FilmPictures` speichert beides, die Darstellung bleibt aber `fullBleed`. Die lokale Fotosuche lädt nichts aus iCloud nach. Auf der Apple-Karte ohne detailliertes 3D, mit normaler Bewegung und nur einem verfügbaren Bild öffnet sich kein Fächer. `paired` setzt den Paaranteil auf null, der Einzelbildzweig zeigt weiter den Zuschnitt. Der Zeitplan enthält weiterhin 5,5 s für das Paar und 0,4 s Abstand bis zum Schrumpfen.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [PhotoPair.swift L28–39][q131] · [L225–261][q132]
- [FilmDirection.swift L219–227][q133]
- [FilmJourney.swift L96–110][q134]
- [FilmProfile.swift L47–52][q135]
- [TripFlightView.swift L197–209][q136]
- [FilmPictures.swift L263–279][q137] · [L348–359][q138] · [L371–379][q139]
- [FilmPictureCut.swift L179–197][q140] · [L207–212][q141]
- [FilmPhotoFraming.swift L185–211][q142]
- [ThumbnailRequest.swift L194–198][q143]
- [FilmPictures+Buffer.swift L39–44][q144] · [L87–111][q145]
- [FilmPlayer+Frame.swift L155–167][q146]
- [FilmMap.swift L189–195][q147]
- [TripFlight+OpenMap.swift L10–12][q148]
- [FilmPhotoLayers.swift L51–66][q149] · [L78–96][q150]
- [FilmPlanner.swift L285–294][q151]
- [TripFlight+Setup.swift L109–116][q152]
- [FilmPass.swift L58–63][q29]

</details>

## 8. Beim zweiten Besuch stimmen Fotos und Sonnenlicht nicht mehr überein

[FilmRoundTrip.swift L198–208][q42] · [FilmJourney.swift L115–122][q153]

**Mittel · Belegt.** Auf einer Rundfahrt A → B → A kommen die Abendbilder zuerst. Bei der Rückkehr erscheinen die Nachmittagsbilder vor einer abendlich dunklen Karte.

**Beispiel.** Am 15.10.2026 in A bei 48° N, 11° E drei Bilder um 14.00, 14.05 und 14.10 Uhr UTC. Um 16.30 Uhr vier Bilder in B, 30 km entfernt. Wieder in A drei Favoriten um 19.00, 19.05 und 19.10 Uhr UTC. A und B haben verschiedene Ortsnamen. Alle Bilder sind scharf, verschieden, lokal und ohne bevorzugte Sehenswürdigkeit. Gleicher Rang und gleiche Bewertung innerhalb der Serien. Nach der Sonnenrechnung im Code steht die Sonne um 14 Uhr bei **+21,07°**, um 19 Uhr bei **−26,05°**.

**Ablauf und Gegenprobe.** Die drei Besuche bleiben erhalten. `taken` liefert für beide A-Besuche alle sechs Bilder, Favoriten zuerst. Die um je sechs Stunden erweiterten Fenster umfassen beide Serien. Beide A haben gleiches Gewicht, also bekommt das erste A keinen vierten Platz als Höhepunkt. `castUniquePhotos` verbraucht für A1 die drei Abendbilder und lässt für A2 die drei Nachmittagsbilder. `stopMoments` liest dagegen zweimal den ersten Kandidaten der ursprünglichen Liste, jeweils 19 Uhr. Die Bildseite bekommt `journey.best`, die Karte separat `solarAnchors`. Das rechtzeitige Laden aller Bilder ändert diese Zuordnung nicht.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripGeometryBuilder+Route.swift L33–73][q67]
- [TripPhotos.swift L168–181][q154] · [L197–216][q30]
- [FilmRoundTrip.swift L142–152][q155] · [L231–245][q156] · [L122–136][q157]
- [FilmJourney.swift L35–43][q158] · [L81–94][q159] · [L205–209][q160] · [L275–279][q161]
- [FilmDirection.swift L211–214][q162] · [L47–62][q163]
- [FilmLead.swift L14–26][q164]
- [FilmPictures.swift L74][q165] · [L303–316][q166]
- [FilmRequest+Journey.swift L16–23][q167]
- [FilmProfile.swift L48–54][q168]
- [TripFlightView.swift L199–207][q169] · [L234–235][q170]
- [FilmSolar.swift L67–90][q171] · [L121–138][q172] · [L165–176][q173]
- [FilmMap+Light.swift L48–50][q174]
- [FilmPass.swift L58–63][q29]

</details>

## 9. Ein Streckenfoto kann den Punkt eines besuchten Orts um 75 km verschieben

[FilmJourney.swift L140–149][q99] · [FilmRoute.swift L125–136][q175]

**Mittel · Belegt im Routenplan.** Eine Reise zählt drei Orte, aber die Linie läuft am mittleren Ort vorbei. Der zugehörige Punkt liegt auf einem anderen Längengrad.

**Beispiel.** Vier normale Fotos in A (47° N, 10° E) um 8 Uhr. Ein einzelnes Streckenfoto (47,25° N, 10° E) um 10 Uhr. Drei unterschiedliche fotografierte Belege mit GPS in B (47,5° N, 11° E) um 13 Uhr. Vier normale Fotos in C (48° N, 10° E) um 16 Uhr. Alle abseits von zu Hause, keine Screenshots, verschiedene Ortsnamen, keine Straßenantwort. B ist ein anerkannter Ort, aber alle drei Bilder sind als Dokumente eingestuft.

**Ablauf und Gegenprobe.** B hat genug Aufnahmen für einen Kartenort, keine für einen eigenen Fotohalt. Die Regie behält B als Zwischenort. Ohne das einzelne Streckenfoto verläuft die Linie über B. Mit ihm ersetzt die Liste der Streckenfotos die Zwischenorte vollständig. Die drei Belege gehören auch nicht zur Liste der Streckenfotos. `FilmProfile` gibt B noch als Punkt mit. `nearest` legt ihn auf die Linie bei 47,5° N, 10° E, **75,12 km** neben B. Der Film zeichnet so etwa 111,2 km statt der mindestens 186,9 km über B. `placeDots` benutzt die Position auf der Linie.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripGeometryBuilder.swift L274–283][q176]
- [TripGeometryBuilder+Places.swift L58–61][q98]
- [MapModel.swift L228–231][q177]
- [PreviewPicker.swift L62–83][q178]
- [TripPhotos.swift L82–85][q179] · [L154–160][q180] · [L197–216][q30]
- [FilmDirection.swift L116–128][q92]
- [FilmJourney.swift L132–134][q181] · [L173–201][q182]
- [FilmRoundTrip.swift L290–326][q183]
- [FilmProfile.swift L67–75][q184]
- [TripFlight+Setup.swift L121][q108]
- [FilmRoute.swift L51–66][q185]
- [FilmMap+Light.swift L173–185][q186]
- [GeoMath.swift L4–14][q104]
- [FilmFacts.swift L45–51][q187]
- [FilmRequest+Journey.swift L13–17][q188]
- [WorldMapData.swift L122–128][q189]

</details>

## 10. Im Schlussbild kann das letzte Ziel ganz außerhalb des Bildschirms liegen

[FilmRoute.swift L38–41][q190] · [TripFlight+Views.swift L39–54][q191]

**Mittel · Im Projektionsmodell belegt, genaue Darstellung auf dem iPhone Vermutung.** Beim abschließenden Lichtlauf verschwindet das Ziel rechts aus dem Bild, obwohl die ganze Reise in den vorgesehenen Bereich passen würde.

**Beispiel.** Reisefilm mit Buch, 390 × 844 pt. Drei reguläre Landungen auf 21,5° N bei 39,2°, 39,6° und 101,4° E. Wohnorte sind bekannt und weit entfernt. A → B hat eine gültige, annähernd gerade Straßenroute von rund 41 km, für die Rechnung mit den beiden Endpunkten als Antwort. B → C ist ein Fernsprung. Zum Schluss zählt die Kamera drei Halte und **31 zusätzliche Straßenpunkte** auf dem kurzen Abschnitt. Ihr Blickzentrum liegt bei 21,8022° N und 40,9112° E.

**Rechnung und Gegenprobe.** Selbst bei der Maximaldistanz des Schlussbilds von 33.398.766 m berechnet `FilmLens` mit 28,8° Bildwinkel für A, B und C die x-Positionen 186, 188 und **429 pt**. Rechts ist bei 390 pt Schluss. Für denselben Abstand und ein Blickzentrum bei 7° N, 70,3° E sind es 49, 51 und 341 pt bei y ≈ 341 pt. Die Suche verschiebt die genordete Kamera aber nur in Nord-Süd-Richtung. Die Ausweichrechnung setzt das Ziel erst neu, wenn gar kein Punkt sichtbar ist. A und B bleiben sichtbar. Die Titelprüfung passt nur die Höhe des Bildbands an. Der kombinierte Film hält die Kamera während des zwei Sekunden langen Lichtlaufs dort fest.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripFlightView.swift L172–185][q192]
- [FilmRoadAsk.swift L31–48][q193] · [L62–69][q194]
- [FilmRoad.swift L34–52][q195] · [L62–78][q196]
- [FilmPlanner.swift L64–69][q197] · [L129–144][q198]
- [TripFlight+Views.swift L25–34][q199] · [L67–92][q200] · [L265–268][q201] · [L274–286][q202] · [L294–318][q203] · [L143–146][q204] · [L123–134][q205]
- [GeoMath.swift L17–31][q206]
- [TripFlight+Plan.swift L134–139][q207] · [L156][q208] · [L50][q128]
- [FilmShot.swift L179][q209]
- [FilmLens.swift L56–59][q210] · [L103][q211] · [L128–142][q212] · [L155–163][q213] · [L194–217][q214]
- [TripFlight.swift L281–292][q215]
- [FilmEnding.swift L77][q216] · [L103–107][q217] · [L165–184][q218]
- [FilmMap+Light.swift L63–67][q219] · [L250–252][q220]
- [TripFlight+Jump.swift L88–94][q126] · [L54–57][q127]

</details>

## 11. Die Filmsuche kann für Januar 2023 eine Reise aus Januar 2024 anbieten

[TripVoice.swift L204–211][q221] · [TripVoice.swift L220–226][q222]

**Mittel · Belegt für die an die App übergebene Suchanfrage.** Über Siri oder Kurzbefehle kann die richtige Reise aus der Trefferliste verschwinden.

**Beispiel.** Zwei verfügbare, abspielbare Reisen mit deutschen Monatsnamen. Rom vom 5. bis 9. Januar 2023 und Thailand vom 20. Dezember 2023 bis 14. Januar 2024. Die Suche „letzte Reise im Januar 2023“ gibt allein Thailand zurück.

**Ablauf und Gegenprobe.** `TripEntity.entities(matching:)` reicht den Text an `TripVoice`. Die Thailand-Reise liefert getrennt die Wörter Dezember, Januar, 2023 und 2024. `fits` findet beide gesuchten Wörter, obwohl der Januar und das Jahr zu verschiedenen Monaten gehören. „Letzte“ reduziert die Treffer auf das jüngste Reiseende. Nach Auswahl wird die Reise-ID auf Existenz und Spielbarkeit geprüft. Der Zeitraum wird nicht erneut verglichen. Der Fehler betrifft schon den Vorschlag. Eine automatische Wiedergabe ohne Bestätigung ist damit nicht belegt.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripVoiceTests.swift L205–211][q223]
- [TripEntity.swift L56–61][q224] · [L71–84][q225]
- [TripVoice.swift L42–49][q226] · [L195–200][q227] · [L138–146][q228]
- [TripIntents.swift L125–129][q229] · [L138–163][q230]

</details>

## 12. Eine Pause verschluckt den Rest eines laufenden Geräuschs

[FilmSoundDesk.swift L34–46][q231] · [FilmSoundConductor.swift L127–143][q232]

**Mittel · Belegt für einmalige Geräusche.** Nach „Fortsetzen“ läuft die Fahrt im Bild weiter. Das gerade vorbeifahrende Auto ist schlagartig weg.

**Beispiel.** Eine Fahrt auf einer hinterlegten Straße mit einem fünf Sekunden langen Tonfenster. Ein Autogeräusch startet bei Gerätezeit 100,0 s. Nach 0,5 s für 15 s pausieren, Ton eingeschaltet lassen. Mit der im Test angegebenen aufgerundeten Länge von 8,5 s liegt das technische Ende spätestens bei **108,6 s**. Beim Fortsetzen ist es 115,5 s, obwohl erst ein kleiner Teil des Geräuschs abgespielt wurde.

**Ablauf und Gegenprobe.** `FilmSoundConductor.pause` verwirft den Zeitstempel des letzten Bilds. Die normale Pause hält die Audioengine nach 80 ms an. `pause(forgets: false)` behält die Liste der Spieler samt absoluten Ablaufzeiten. Nach dem Fortsetzen liest `FilmSoundMachine` wieder `CACurrentMediaTime()`. `FilmSoundDesk` beendet den Spieler trotz weiter vorgesehener Lautstärke. `done` verhindert einen zweiten Start desselben Geräuschs. Für fortlaufende Hintergrundgeräusche setzt die Tonsteuerung keine solche Frist.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmSoundScore.swift L252–261][q233]
- [FilmSoundDeskTests.swift L9–14][q234]
- [FilmControlsView.swift L20–23][q235]
- [FilmPlayer.swift L199–218][q236]
- [FilmSoundPlayer.swift L164–179][q237] · [L219–227][q238]
- [FilmSoundMachine.swift L86–106][q239] · [L205–220][q240]
- [FilmSoundConductor.swift L109–119][q241]
- [FilmSoundDesk.swift L47–50][q242]
- [FilmSoundBoard.swift L109–116][q243] · [L149–154][q244]
- [FilmTimeline.swift L230–248][q245]

</details>

## 13. Der Film spielt vier Fotogeräusche für einen leeren Halt

[FilmSoundScore.swift L227–243][q246] · [FilmSoundPlayer.swift L208–213][q247]

**Mittel · Belegt bei fehlenden lokalen Bildern.** Der Nutzer sieht nur die Karte, hört aber das Öffnen, Auffächern und Schließen von Fotos.

**Beispiel.** Drei reguläre Halte, normale Bewegung, Ton an. Alle drei Kandidaten des zweiten Halts sind nur in iCloud und haben keine lokale Vorschau. Die Bilder der anderen Halte liegen auf dem Gerät. Ohne besondere Landung plant der Ton relativ zur Kartenöffnung Einsätze bei **0,00 s, 1,35 s und 1,55 s** sowie beim Einklappen. Alle vier Einsätze liegen auch dann im Tonplan, wenn kein einziges Bild eintrifft.

**Ablauf und Gegenprobe.** `FilmSoundPlayer.join` zählt die unveränderlichen Foto-IDs. Die Nullprüfung in `cards` sieht deshalb drei. Die Fotosuche lässt keine Netzabfrage zu, erschöpft ihre Kandidaten und markiert den Halt als fehlend. `FilmPhotoArrivals` entscheidet beim Öffnen auf `.nothing`. Der Spieler hält die Karte sichtbar und unterdrückt die normale Fotoebene. Die Bildentscheidung korrigiert den Tonplan nicht. Bei geladener Tondatei, freien Audiokanälen und pünktlicher Wiedergabe gibt `FilmSoundConductor` die Einsätze frei.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [TripFlightView.swift L197–209][q136]
- [FilmPictures.swift L73–74][q248] · [L303–339][q249]
- [ThumbnailRequest.swift L194–198][q143]
- [FilmPhotoArrivals.swift L30–42][q250]
- [FilmPictures+Arrivals.swift L16–21][q251]
- [FilmPlayer+Frame.swift L155–179][q252] · [L148–151][q253]
- [FilmPhotoLayers.swift L51–66][q149]
- [FilmShowcase.swift L36][q254]
- [FilmStopFan.swift L75][q255]
- [FilmSoundScore.swift L87–95][q256] · [L7–12][q257]
- [FilmSoundConductor.swift L127–143][q232]
- [FilmSoundPlayer.swift L164–179][q237]
- [FilmSoundDesk.swift L43–46][q258]
- [FilmPlayer.swift L255–256][q259]
- [FilmPlayback.swift L61–71][q260]

</details>

## 14. Ein einziges Strandfoto kann die Stadt wie eine Küste klingen lassen

[FilmSoundTrip.swift L30–37][q261] · [FilmSoundPlace.swift L25–33][q262]

**Mittel · Belegt.** Der Film spielt Wellen und Möwen, obwohl die dafür eingebaute Mindestzahl verschiedener Bilder verfehlt wird.

**Beispiel.** Am ersten Halt einer Reise mit zwei Städten, 48° N, mittags im Juni, gibt es zehn verschiedene Fotos. Eines der drei ausgewählten Bilder hat allein das Merkmal `beach`, die neun übrigen nur `street`. Ton an, keine eigenen Tonaufnahmen. Ein Treffer unter zehn Fotos liegt unter den geforderten zwei Treffern und unter 12 %. Die Rechnung im Film macht daraus **2 von 13 = 15,38 %**.

**Ablauf und Gegenprobe.** `FilmSoundTrip` stellt die drei ausgewählten IDs vor die zehn Stationsbilder, die dieselben IDs schon enthalten. Nur bei der Auswahl der Tonaufnahmen entfernt ein Set die Duplikate. Bei der Motivzählung gilt so ein einzelnes Bild als zwei Belege. `water` hat Vorrang vor dem Stadtgeräusch. Der Szenentest schließt einen einzelnen Treffer unter vielen und einen Anteil von 10 % ausdrücklich aus. Er beginnt erst nach dem Zusammenfügen der Listen.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmRequest+Journey.swift L27][q263]
- [FilmSoundPlayer.swift L22–26][q264] · [L208–213][q247]
- [TripPhotos.swift L197–216][q30]
- [FilmSoundPlace.swift L10–12][q265] · [L54–61][q266] · [L112–119][q267] · [L132–138][q268]
- [FilmSoundScore.swift L87–92][q269] · [L127–134][q270] · [L208–216][q271]
- [FilmSoundPlaceTests.swift L89–94][q272]

</details>

## 15. In der Vorschau zum Teilen fallen zwei Polarstationen auf einen Punkt

[TripPictureRoute.swift L109–117][q273] · [TripPictureRoute.swift L166–172][q274]

**Gering · Belegt für die Vorschau beim Teilen.** Das Reisebild nennt „2 Orte“, zeigt aber nur einen Punkt und keine sichtbare Verbindung.

**Beispiel.** Eine Polarreise mit je vier geeigneten Bildern an zwei Tagen. Beide Stationen liegen fern der Wohnorte auf 0° Länge, eine bei 85° N, die andere bei 86° N. Sie haben keine Ortsnamen. Ihr Abstand beträgt rund **111,2 km**. In der Zeichnung unter dem Foto haben beide den Mittelpunkt (252, 427).

**Ablauf und Gegenprobe.** Beide Koordinaten sind gültig. Drei Fotos genügen jeweils für einen Ort. Bei mehr als 30 km wählt `TripPicture` die Route und zählt zwei Stationen. Die Zeichnung begrenzt beide Breitengrade vor der Projektion auf 84°. Auch nach Skalierung und Rundung sind die Punkte deckungsgleich, die Kurve hat Länge null. Die Teilansicht übernimmt Zahl und Zeichnung getrennt. Das betrifft das vom Nutzer geöffnete Reisebild am Filmende.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [MediaAsset.swift L15–18][q275]
- [MapModel.swift L228–231][q177]
- [TravelCount+Make.swift L186–196][q276] · [L246–247][q277]
- [TripPicture.swift L42][q278] · [L56–59][q279] · [L66–77][q280] · [L101–132][q281] · [L145–161][q282] · [L176–181][q283]
- [TripPictureRoute.swift L47][q284] · [L100–103][q285] · [L142–158][q286] · [L203–217][q287]
- [TripFlightView.swift L136][q288] · [L308][q289]
- [TripShare.swift L64–75][q290] · [L259–272][q291]

</details>

## Welche Daten das iPhone verlassen können

[FilmRoadAsk.swift L31–58][q292] · [FilmRoads.swift L26–49][q293] · [PRIVACY.md L290–308][q294]

Bei einer Online-Karte können Kartenausschnitte und genaue Koordinaten an Apple gehen. Im Beispiel liegen zwei reguläre Halte 51 km auseinander. Nach 20 km gibt es ein zugelassenes Streckenfoto. Alle Wohnorte sind bekannt und weit entfernt, Antworten sind noch nicht gespeichert. Die Auswahl erlaubt für „Umsehen“ bis zu zwei Halte. Für die Straße erzeugt `FilmRoadAsk` hier zwei Anfragen, vom ersten Halt zum Zwischenfoto und von dort zum zweiten Halt. `FilmRoads` setzt die Koordinaten als Start und Ziel in `MKDirections` ein. Die künstlichen Punkte der geglätteten Linie aus Befund 6 verwendet die Straßenanfrage nicht.

Fehlt die Liste der Wohnorte, entfällt die Straßenanfrage. Bei bekannten Wohnorten berücksichtigt sie die Sperrzone von 2 × 7.250 m. Für „Umsehen“ wird der Aufnahmeort eines zugelassenen Fotos oder die Station verwendet. Die Kartenabfragen sind dokumentiert. Im geprüften automatischen Filmablauf fand ich keinen Beleg für einen Upload von Foto- oder Tondateien. Befund 15 betrifft die vom Nutzer aufgerufene Vorschau zum Teilen.

<details>
<summary>Aufrufer und weitere Belege</summary>

- [FilmRoadAsk.swift L14–22][q295]
- [FilmJourney.swift L152–157][q296] · [L115–118][q297]
- [TripPhotos.swift L103–112][q298]
- [MapHome.swift L20][q299]
- [DrawnPhotos.swift L31–41][q300]
- [TripFlightView.swift L172–178][q301]
- [FilmSnapshotGround.swift L25–34][q26] · [L53–66][q302] · [L84–96][q303]
- [FilmRoads.swift L11–16][q304] · [L59–61][q305]

</details>

## Gegenprüfungen und Lesestand

- **Zweiter Film.** Die wiederholte Arbeit aus Befund 2 und die mögliche Speicherspitze aus Befund 3 sind voneinander unabhängig. Im geprüften Rechenkern ist kein zusätzliches dauerhaftes Speicherleck belegt. Beim Schließen werden die Spieler gestoppt, Bildaufträge abgebrochen und Tonpuffer nach dem Ausblenden freigegeben. Die in [Teil 2](https://github.com/fuxinger/Albumist-Research/pull/199) beschriebenen Fälle bleiben davon getrennt. [TripFlightView.swift L345–355][q306] · [FilmPlayer.swift L221–233][q307] · [FilmPictures.swift L213–241][q308] · [FilmSoundPlayer.swift L101–111][q309] · [FilmSoundMachine.swift L116–125][q310]
- **Pause, Anruf, Sperren und App-Wechsel.** Beim Wechsel aus dem aktiven Zustand pausiert die Ansicht. Eine Tonunterbrechung kann ebenfalls die Pause auslösen. Die Filmzeit zieht eine Pause von der laufenden Kartenwartezeit ab. Der Tonfehler aus Befund 12 betrifft eine eigene Frist. Für diese Fälle ist in Teil 3 kein zusätzlicher dauerhafter Stillstand belegt. [TripFlightView.swift L113–118][q311] · [TripFlightView.swift L246–253][q312] · [FilmSoundPlayer.swift L285–309][q313] · [FilmTimeline.swift L230–248][q245]
- **Hitze, Stromsparmodus, fehlendes Netz und iCloud.** Ab Wärmestufe 2 kann der Buchanfang entfallen. Im Stromsparmodus entfällt die Prüfung eigener Aufnahmen. Ohne Straßenantwort bleibt die berechnete Linie. Für die lokale Fotosuche sind die Fälle 7 und 13 relevant. Einen zusätzlichen dauerhaft schwarzen oder grauen Bildschirm konnte ich hier nicht belegen. [FilmPower.swift L6–18][q314] · [FilmOwnSound.swift L186–189][q315] · [FilmSoundListener.swift L25–30][q316] · [FilmRoads.swift L40–55][q317] · [FilmRoute.swift L125–130][q318] · [ThumbnailRequest.swift L194–198][q143]
- **Ein Foto, zwei am selben Ort und Abstand null.** Drei eigenständige Aufnahmen pro Tagesgruppe sind die Untergrenze für einen Ort. Der Film verlangt mindestens zwei verschiedene Stationen. Diese kleinen Reisen erreichen den Flug also nicht. Für die Entfernung null zwischen gültigen Positionen ist hier kein weiterer schwerer Fehler belegt. [MapModel.swift L228–231][q177] · [TripGeometryBuilder+Places.swift L31–61][q319] · [TripFilm.swift L28][q320] · [TripFilm.swift L179–189][q39] · [WorldMapView.swift L271–273][q321]
- **Prüfart.** Statische Prüfung im Team mit vollständiger Lektüre des ausgewählten Codes, gezieltem Gegenlesen weiterer Aufrufer und Tests sowie numerischen Kontrollrechnungen. Kein Swift-, Xcode-, Simulator- oder iPhone-Lauf. Zuerst gelesen wurden `CLAUDE.md` und die einschlägigen Zeilen in `docs/CODEMAP.md`. Der Entwurf für das neue Gesamtkonzept ist ausgeklammert.
- **App-Commit auf `main`** [f819c8096d6ca8f1278625e23cc368ac7f09fc7d](https://github.com/fuxinger/albumist-ios/commit/f819c8096d6ca8f1278625e23cc368ac7f09fc7d)
- **Vollständig gelesen** `Sources/AlbumistMap` mit allen 115 passenden Dateien und 19.437 Zeilen. 84 Dateinamen beginnen mit `Film`, 31 mit `Trip` und keiner mit `Landing`. Alle 115 Datei-Hashes stimmen mit den Git-Blobs dieses Commits überein.
- **Nicht vollständig gelesene Dateien in Teil 3** Keine.

[q1]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmCutout.swift#L42-L46
[q2]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmCutout.swift#L124-L128
[q3]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmShowcase.swift#L152-L155
[q4]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L61-L65
[q5]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L197-L210
[q6]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Showcase.swift#L11-L15
[q7]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L331-L339
[q8]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L349-L359
[q9]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L366-L385
[q10]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L90-L91
[q11]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L121-L123
[q12]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPhotoArrivals.swift#L23-L26
[q13]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictureCut.swift#L307-L314
[q14]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictureCut.swift#L59-L63
[q15]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmCutoutPictures.swift#L70-L75
[q16]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmCutoutPictures.swift#L20-L24
[q17]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmCutoutPictures.swift#L30-L33
[q18]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmCutoutPictures.swift#L41-L53
[q19]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPlane.swift#L68-L72
[q20]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmCutout.swift#L61
[q21]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSkyCut.swift#L13-L20
[q22]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSkyCut.swift#L28-L38
[q23]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSkyCut.swift#L41-L69
[q24]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSkyCut.swift#L71-L95
[q25]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSkyCut.swift#L143-L177
[q26]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L25-L34
[q27]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L53-L80
[q28]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPlanner.swift#L86-L88
[q29]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPass.swift#L58-L63
[q30]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L197-L216
[q31]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L35-L42
[q32]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Trips/TripDetector.swift#L247-L269
[q33]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder+Route.swift#L70-L73
[q34]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder+Route.swift#L117-L136
[q35]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder+Route.swift#L170-L172
[q36]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/MapModel.swift#L237
[q37]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L37-L39
[q38]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L66-L75
[q39]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L179-L189
[q40]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L55-L61
[q41]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L166-L168
[q42]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L198-L208
[q43]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L106-L137
[q44]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStart.swift#L246-L266
[q45]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L278-L288
[q46]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRequest+Journey.swift#L7-L11
[q47]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L59-L71
[q48]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDirection.swift#L186-L206
[q49]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistMapTests/FilmJourneyWorkTests.swift#L101-L132
[q50]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapData.swift#L113-L129
[q51]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDepthWindows.swift#L23-L39
[q52]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMaker.swift#L68-L78
[q53]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingPictures.swift#L32-L49
[q54]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMaker.swift#L15-L21
[q55]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMaker.swift#L39-L48
[q56]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMaker.swift#L96-L100
[q57]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSwingMaker.swift#L123-L136
[q58]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmCutoutPictures.swift#L41-L45
[q59]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDepthWindows.swift#L7
[q60]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDepthWindows.swift#L42-L51
[q61]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSwingLayers.swift#L27
[q62]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSwingLayers.swift#L41-L42
[q63]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistMapTests/FilmSwingTests.swift#L178-L183
[q64]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictureCut.swift#L227-L230
[q65]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPower.swift#L18
[q66]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapSheet.swift#L298-L306
[q67]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder+Route.swift#L33-L73
[q68]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder+Route.swift#L117-L164
[q69]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L20-L28
[q70]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L60-L63
[q71]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L86
[q72]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L100-L104
[q73]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L110-L136
[q74]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L139-L152
[q75]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L91-L98
[q76]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapData.swift#L100-L104
[q77]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapSheet.swift#L315-L327
[q78]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapSheet+Play.swift#L53-L56
[q79]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/Start/StartTravel.swift#L103-L105
[q80]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/Start/StartTravel.swift#L131-L137
[q81]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDirection.swift#L196-L206
[q82]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistMapTests/TripFilmTests.swift#L130-L136
[q83]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder.swift#L187-L198
[q84]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L74-L91
[q85]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistMapTests/TripGeometryTests+DateLine.swift#L74-L92
[q86]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder.swift#L143-L149
[q87]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder.swift#L168-L172
[q88]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder.swift#L203-L205
[q89]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L110-L123
[q90]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L59-L72
[q91]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L125
[q92]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDirection.swift#L116-L128
[q93]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDirection.swift#L186-L198
[q94]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRequest+Journey.swift#L9-L23
[q95]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L308-L320
[q96]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/PinGrouping.swift#L240-L251
[q97]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/MapModel.swift#L228
[q98]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder+Places.swift#L58-L61
[q99]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L140-L149
[q100]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L175-L199
[q101]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L295-L306
[q102]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L380-L394
[q103]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/PinGrouping.swift#L266-L274
[q104]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Geo/GeoMath.swift#L4-L14
[q105]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L57
[q106]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L73-L75
[q107]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L137-L142
[q108]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Setup.swift#L121
[q109]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Setup.swift#L183-L192
[q110]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L36-L46
[q111]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L125-L129
[q112]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L158-L175
[q113]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L195-L207
[q114]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L19
[q115]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L31-L37
[q116]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPlanner.swift#L70-L72
[q117]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPlanner.swift#L307-L336
[q118]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmBigTrip.swift#L70-L81
[q119]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Lines.swift#L82-L87
[q120]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStart.swift#L146-L151
[q121]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/FilmTexts.swift#L117-L121
[q122]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/FilmTexts.swift#L141-L146
[q123]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmStory.swift#L21
[q124]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmStory.swift#L82-L106
[q125]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmLegLineView.swift#L10-L29
[q126]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Jump.swift#L88-L94
[q127]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Jump.swift#L54-L57
[q128]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Plan.swift#L50
[q129]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPhotoFraming.swift#L119-L152
[q130]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L240-L254
[q131]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/PhotoPair.swift#L28-L39
[q132]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/PhotoPair.swift#L225-L261
[q133]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDirection.swift#L219-L227
[q134]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L96-L110
[q135]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L47-L52
[q136]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L197-L209
[q137]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L263-L279
[q138]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L348-L359
[q139]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L371-L379
[q140]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictureCut.swift#L179-L197
[q141]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictureCut.swift#L207-L212
[q142]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPhotoFraming.swift#L185-L211
[q143]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/ThumbnailRequest.swift#L194-L198
[q144]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures+Buffer.swift#L39-L44
[q145]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures+Buffer.swift#L87-L111
[q146]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L155-L167
[q147]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap.swift#L189-L195
[q148]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+OpenMap.swift#L10-L12
[q149]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPhotoLayers.swift#L51-L66
[q150]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPhotoLayers.swift#L78-L96
[q151]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPlanner.swift#L285-L294
[q152]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Setup.swift#L109-L116
[q153]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L115-L122
[q154]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L168-L181
[q155]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L142-L152
[q156]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L231-L245
[q157]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L122-L136
[q158]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L35-L43
[q159]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L81-L94
[q160]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L205-L209
[q161]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L275-L279
[q162]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDirection.swift#L211-L214
[q163]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmDirection.swift#L47-L62
[q164]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmLead.swift#L14-L26
[q165]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L74
[q166]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L303-L316
[q167]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRequest+Journey.swift#L16-L23
[q168]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L48-L54
[q169]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L199-L207
[q170]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L234-L235
[q171]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSolar.swift#L67-L90
[q172]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSolar.swift#L121-L138
[q173]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSolar.swift#L165-L176
[q174]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap+Light.swift#L48-L50
[q175]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L125-L136
[q176]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder.swift#L274-L283
[q177]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/MapModel.swift#L228-L231
[q178]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Proposals/PreviewPicker.swift#L62-L83
[q179]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L82-L85
[q180]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L154-L160
[q181]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L132-L134
[q182]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L173-L201
[q183]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoundTrip.swift#L290-L326
[q184]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmProfile.swift#L67-L75
[q185]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L51-L66
[q186]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap+Light.swift#L173-L185
[q187]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmFacts.swift#L45-L51
[q188]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRequest+Journey.swift#L13-L17
[q189]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapData.swift#L122-L128
[q190]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L38-L41
[q191]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Views.swift#L39-L54
[q192]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L172-L185
[q193]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L31-L48
[q194]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L62-L69
[q195]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoad.swift#L34-L52
[q196]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoad.swift#L62-L78
[q197]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPlanner.swift#L64-L69
[q198]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPlanner.swift#L129-L144
[q199]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Views.swift#L25-L34
[q200]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Views.swift#L67-L92
[q201]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Views.swift#L265-L268
[q202]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Views.swift#L274-L286
[q203]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Views.swift#L294-L318
[q204]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Views.swift#L143-L146
[q205]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Views.swift#L123-L134
[q206]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Geo/GeoMath.swift#L17-L31
[q207]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Plan.swift#L134-L139
[q208]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+Plan.swift#L156
[q209]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmShot.swift#L179
[q210]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmLens.swift#L56-L59
[q211]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmLens.swift#L103
[q212]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmLens.swift#L128-L142
[q213]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmLens.swift#L155-L163
[q214]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmLens.swift#L194-L217
[q215]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight.swift#L281-L292
[q216]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmEnding.swift#L77
[q217]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmEnding.swift#L103-L107
[q218]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmEnding.swift#L165-L184
[q219]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap+Light.swift#L63-L67
[q220]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap+Light.swift#L250-L252
[q221]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripVoice.swift#L204-L211
[q222]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripVoice.swift#L220-L226
[q223]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistMapTests/TripVoiceTests.swift#L205-L211
[q224]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/App/TripEntity.swift#L56-L61
[q225]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/App/TripEntity.swift#L71-L84
[q226]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripVoice.swift#L42-L49
[q227]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripVoice.swift#L195-L200
[q228]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripVoice.swift#L138-L146
[q229]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/App/TripIntents.swift#L125-L129
[q230]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/App/TripIntents.swift#L138-L163
[q231]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundDesk.swift#L34-L46
[q232]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundConductor.swift#L127-L143
[q233]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L252-L261
[q234]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistMapTests/FilmSoundDeskTests.swift#L9-L14
[q235]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmControlsView.swift#L20-L23
[q236]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L199-L218
[q237]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L164-L179
[q238]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L219-L227
[q239]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L86-L106
[q240]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L205-L220
[q241]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundConductor.swift#L109-L119
[q242]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundDesk.swift#L47-L50
[q243]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundBoard.swift#L109-L116
[q244]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundBoard.swift#L149-L154
[q245]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmTimeline.swift#L230-L248
[q246]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L227-L243
[q247]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L208-L213
[q248]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L73-L74
[q249]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L303-L339
[q250]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPhotoArrivals.swift#L30-L42
[q251]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures+Arrivals.swift#L16-L21
[q252]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L155-L179
[q253]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L148-L151
[q254]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmShowcase.swift#L36
[q255]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmStopFan.swift#L75
[q256]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L87-L95
[q257]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L7-L12
[q258]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundDesk.swift#L43-L46
[q259]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L255-L256
[q260]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPlayback.swift#L61-L71
[q261]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundTrip.swift#L30-L37
[q262]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundPlace.swift#L25-L33
[q263]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRequest+Journey.swift#L27
[q264]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L22-L26
[q265]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundPlace.swift#L10-L12
[q266]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundPlace.swift#L54-L61
[q267]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundPlace.swift#L112-L119
[q268]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundPlace.swift#L132-L138
[q269]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L87-L92
[q270]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L127-L134
[q271]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L208-L216
[q272]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistMapTests/FilmSoundPlaceTests.swift#L89-L94
[q273]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPictureRoute.swift#L109-L117
[q274]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPictureRoute.swift#L166-L172
[q275]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Domain/MediaAsset.swift#L15-L18
[q276]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelCount+Make.swift#L186-L196
[q277]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TravelCount+Make.swift#L246-L247
[q278]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPicture.swift#L42
[q279]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPicture.swift#L56-L59
[q280]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPicture.swift#L66-L77
[q281]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPicture.swift#L101-L132
[q282]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPicture.swift#L145-L161
[q283]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPicture.swift#L176-L181
[q284]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPictureRoute.swift#L47
[q285]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPictureRoute.swift#L100-L103
[q286]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPictureRoute.swift#L142-L158
[q287]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPictureRoute.swift#L203-L217
[q288]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L136
[q289]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L308
[q290]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/TripShare/TripShare.swift#L64-L75
[q291]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/TripShare/TripShare.swift#L259-L272
[q292]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L31-L58
[q293]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L26-L49
[q294]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/docs/PRIVACY.md#L290-L308
[q295]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L14-L22
[q296]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L152-L157
[q297]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmJourney.swift#L115-L118
[q298]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripPhotos.swift#L103-L112
[q299]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/MapHome.swift#L20
[q300]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/DrawnPhotos.swift#L31-L41
[q301]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L172-L178
[q302]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L53-L66
[q303]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L84-L96
[q304]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L11-L16
[q305]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L59-L61
[q306]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L345-L355
[q307]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L221-L233
[q308]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L213-L241
[q309]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L101-L111
[q310]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundMachine.swift#L116-L125
[q311]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L113-L118
[q312]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L246-L253
[q313]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L285-L309
[q314]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmPower.swift#L6-L18
[q315]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmOwnSound.swift#L186-L189
[q316]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundListener.swift#L25-L30
[q317]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L40-L55
[q318]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L125-L130
[q319]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripGeometryBuilder+Places.swift#L31-L61
[q320]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFilm.swift#L28
[q321]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapView.swift#L271-L273
