# Reisefilm · Teil 1 von 3 · Eigene Landschaft

**Vier schwere Befunde.** Eine fehlerhafte Meldung der Webseite kann beim nächsten Öffnen der Diagnose die App beenden. Eine große, formal gültige Route bindet den Hauptthread schon vor dem ersten Bild. Bei „Nochmal“ können zwei vollständige Fotoserien gleichzeitig im Speicher liegen. Ein unterbrochener Paketwechsel kann die installierte Landschaft entfernen.

**Im laufenden Film** fällt besonders der Wechsel zurück zu Apples Karte auf. Bricht die Webseite mitten in einer exakten Landung ab, kommt die Karte zurück. Das bereits geladene Foto fehlt für den restlichen Halt.

Geprüft ist der Beispielfilm im Build mit `ALBUMIST_OWNER` ([OwnWorldStore.swift L8–15][q1]). Seine Bilder kommen aus der gewählten ZIP-Datei. Der Modus benutzt eine erfundene Reise. Die eigentliche Webseite steckt ebenfalls in der ZIP-Datei. Im Repository liegt nur eine Prüfinsel ([OwnWorldSourceTests.swift L98–106][q2]).

**Lesart.** „Belegt“ bezeichnet einen aus dem Code nachvollziehbaren Ablauf unter den jeweils genannten Bedingungen. Alle Zahlenbeispiele sind synthetisch. Wo die Folgen vom iPhone, dem Paket oder dem genauen Zeitpunkt abhängen, sind sie als Vermutung gekennzeichnet. Die Links führen zum geprüften Quellstand.

## 1. Die Diagnose kann nach dem Film wiederholt abstürzen

**Schwer · belegt bei fehlerhafter Paketmeldung.** Die App kann schon beim Anzeigen der Zeile „Diagnose teilen“ abstürzen. Ein Tippen auf „Teilen“ ist dafür unnötig.

Ein einziger Takt bei Filmsekunde 1 mit `speicher = 1e20` in einer schon sichtbaren Landschaft genügt. Die Zahl ist endlich, überschreitet aber `Int.max` auf dem iPhone (9.223.372.036.854.775.807). Das Beispiel setzt eine falsche Zahl aus der Seite voraus. Für die Prüfinsel ist dieser Auslöser nicht zu sehen, sie meldet 8 ([insel.js L71–73][q3]).

- [OwnWorldMessage.swift L47–54][q4] und [OwnWorldMessage.swift L67–70][q5] begrenzen mehrere Zähler, prüfen beim Grafikspeicher aber nur, ob die Zahl endlich ist. [OwnWorld.swift L166–173][q6] übernimmt den Takt in der Phase `shows`. Er liegt innerhalb der ersten 600 Meldungen ([OwnWorldMeasurement.swift L99–106][q7]).
- Beim Schließen speichert [OwnWorld.swift L282–296][q8] die Messung über [WorldMapDiagnostics.swift L22–27][q9] und [WorldMapDiagnostics.swift L78–86][q10] in `UserDefaults`. Der Wert lässt sich als `Double` speichern und wieder laden.
- Beim Anzeigen ruft [DiagnosticShareRow.swift L9–20][q11] über [AppModel.swift L4316][q12] und [WorldMapDiagnostics.swift L33–37][q13] die Textausgabe auf. [OwnWorldMeasurement.swift L116–122][q14] wandelt das Maximum direkt mit `Int($0)` um. Diese Umwandlung bricht ab. Solange dieselbe Messung gespeichert ist, trifft der nächste Aufruf wieder dieselbe Stelle, auch nach einem Neustart.

## 2. Die Routenrechnung blockiert den Hauptthread vor dem Start

**Schwer · Rechenweg belegt, Dauer der Blockade ungemessen.** Nach „Film abspielen“ kann die Oberfläche lange auf keine Eingabe reagieren. Ein Abbruch der App durch iOS ist nicht belegt.

Beispiel mit zwei Halten A (0°, 10°) und B (0°, 10,09°), einer Straße nur aus A und B und 49.996 Einträgen bei `vorbei`, alle auf A. Das sind genau 50.000 Punkte. Ein fehlerhaft wiederholter Messpunkt wird hier besonders teuer.

- [OwnWorldTrip.swift L31–39][q15] lässt den Fall zu. [OwnWorldShelf.swift L108–116][q16] behält die Reise. Die Entfernung beträgt rund 10.007,56 m ([GeoMath.swift L4–13][q17]). Die Straße beginnt und endet genau an den Halten. Der Filter für Abstände unter 0,5 m in [FilmRoad.swift L34–53][q18] gilt nur für die Straße. Die Zwischenpunkte bleiben erhalten.
- [OwnWorldPage.swift L152–158][q19] wartet auf den mit `@MainActor` markierten Store ([OwnWorldStore.swift L10–11][q20]). Nach dem ausgelagerten Bilderladen ruft [OwnWorldStore.swift L113–134][q21] synchron [OwnWorldRequest.swift L29–35][q22] auf. Schon `trip.facts` baut die Route ([OwnWorldTrip.swift L48–57][q23]).
- [FilmRoute.swift L125–136][q24] und [FilmRoute.swift L142–148][q25] suchen für jeden Zwischenpunkt den nächsten Straßenpunkt, auch bei leerer Ortsliste. Mit 10 m Raster ergeben sich 1.001 Intervalle. Die Schrittweite der Suche ist 1, der beste Index stets 0. Allein die grobe Suche in [FilmRoad.swift L92–98][q26] macht **49.996 × 1.001 = 50.045.996 Vergleiche** mit jeweils zwei Entfernungsberechnungen im Quelltext. Die ausgelagerte Flugrechnung in [TripFlightView.swift L182–188][q27] beginnt erst danach.

## 3. „Nochmal“ hält zwei Fotoserien gleichzeitig

**Schwer · Überschneidung belegt, Abbruch durch Speicherdruck eine Vermutung.** Ein Film kann einmal durchlaufen und beim direkten Wiederholen die App unter sehr hohen Speicherdruck bringen. Ein dauerhaftes Speicherleck nach dem Schließen ist damit nicht bewiesen.

Sechs Halte mit je zwei JPEGs à 4 MB passen mit einer 30-MB-Landschaft in die Paketgrenze von 250 MB. Für 4.032 × 3.024 Pixel und vier Byte pro Pixel ergeben sich rechnerisch **558,14 MiB pro Serie und 1.116,28 MiB für zwei**. Jedes Bild ist pro Durchlauf nur einmal gezählt. Der tatsächliche Speicherverbrauch von UIKit wurde nicht gemessen.

- [OwnWorldArchive.swift L28–38][q28] begrenzt die Dateigröße. [OwnWorldShelf.swift L108–116][q16] prüft die Einträge. Keine dieser Prüfungen begrenzt die Pixelzahl. [OwnWorldStore.swift L125–135][q29] liest beim Start jedes Bild erneut und ruft `preparingForDisplay()` ohne Größenlimit auf.
- [OwnWorldRequest.swift L36–48][q30] und [OwnWorldRequest.swift L55–70][q31] halten die Bilder im Auftrag und im Buch. [TripFlightView.swift L316–324][q32] stoppt Spieler und Buch. Auch nach [FilmPlayer.swift L220–234][q33] liegt der bisherige Auftrag noch in `playing` ([OwnWorldPage.swift L45–46][q34]).
- [OwnWorldPage.swift L72–74][q35] und [OwnWorldPage.swift L152–158][q19] ersetzen diesen Auftrag erst, wenn der neue vollständig vorliegt. Auch das Leeren der abgeleiteten Bilder in [FilmPictures.swift L213–231][q36] ändert daran nichts. Die Prüfung des freien Adressraums in [OwnWorld+Film.swift L14–21][q37] erfolgt erst beim Aufbau des Spielers ([TripFlightView.swift L237–243][q38]). Zu diesem Zeitpunkt sind die neuen Bilder bereits geladen.

## 4. Beim Wechsel der Landschaft kann die bisherige Fassung verloren gehen

**Schwer · belegt bei einem Abbruch zwischen zwei Dateivorgängen.** Trotz der Zusage „Die bisherige Fassung bleibt“ kann nach dem Neustart nur Apples Karte zur Auswahl stehen. Die ursprüngliche ZIP-Datei in „Dateien“ bleibt unberührt.

Beispiel mit Fassung 8 und 9. Fassung 9 ist vollständig im Ordner `neu` abgelegt. Die App endet nach dem Löschen von `welt` in Zeile 127 und vor dem Verschieben in Zeile 128. Dann findet die App beim Start weder Fassung 8 noch Fassung 9 als installierte Landschaft.

- [OwnWorldShelf.swift L70–79][q39] und [OwnWorldShelf.swift L117–132][q40] zeigen die beiden Verzeichnisse und die Reihenfolge. Die vorangehende Prüfung aller Dateien schützt vor einem beschädigten Archiv. Zwischen Löschen und Verschieben gibt es keine Rückkehr zur alten Fassung.
- [OwnWorldShelf.swift L142–150][q41] liest ausschließlich `welt/verzeichnis.json`. [OwnWorldStore.swift L29–47][q42] fällt ohne dieses Paket auf Apple zurück. Scheitert das Verschieben mit einem Fehler, räumt [OwnWorldShelf.swift L82–89][q43] zusätzlich `neu` ab. Der Store hält dann noch die alte Beschreibung ([OwnWorldStore.swift L49–61][q44]), aus der [OwnWorldPage.swift L102–105][q45] und [OwnWorldPage.swift L184–192][q46] die irreführende Zusage ableiten.

## 5. Nach einem WebKit-Abbruch fehlt das Foto des laufenden Halts

**Mittel · belegt.** Die Karte und der Ortsname kommen zurück. Das Foto, in das die Kamera gerade hineinfliegen sollte, erscheint für den Rest dieses Halts nicht mehr.

Beispiel mit einem einzelnen, bereits verfügbaren Bild an Halt 0. Die Seite hat die exakte Landung bestätigt, der Spieler hat den Halt begonnen. Eine Sekunde nach `visit.open` endet der Webprozess. Bei Halt 0 sollte die Kamera 1,5 s nach dem Öffnen im Bild stehen und dort mindestens 2,5 s bleiben ([OwnWorldApproach.swift L40–51][q47], [OwnWorldApproach.swift L60–63][q48]).

- Bei einem Halt ohne Vorbeifahrt und ohne `wholeFirst` reicht ein Bild ([FilmPictures+Buffer.swift L228–233][q49], [TripFlight+OpenMap.swift L8–13][q50]). [OwnWorld+Film.swift L42–53][q51] übergibt die exakten Halte. [FilmPlayer+Frame.swift L148–165][q52] setzt `fanShows[0] = true` und trägt 0 in `exactLandings` ein, wenn das Bild verfügbar ist.
- [OwnWorld.swift L338][q53] und [OwnWorld.swift L268–279][q54] rufen den Rückfall in [OwnWorld+Film.swift L30–36][q55] auf. [FilmMap.swift L189–199][q56] leert die exakten Halte der Karte. Die Entscheidung im Spieler bleibt. Selbst das sofortige Neuzeichnen in [FilmPlayer.swift L331–350][q57] scheitert an der Prüfung „schon entschieden“ in Zeile 156 von `FilmPlayer+Frame.swift`.
- [FilmPhotoLayers.swift L49–53][q58] blendet die Einzelkarte aus. [FilmStopFanLayer.swift L32–35][q59] und [FilmStopFanLayer.swift L91–96][q60] zeichnen bei einer exakten Landung nur den Text. Fällt die Seite **vor** der ersten Entscheidung aus, greift dieser Fehler nicht.

## 6. „Fertig“ kann den zweiten Film nicht mehr verhindern

**Mittel · belegt bei überlappender Bedienung.** Im Abspann auf „Nochmal“ tippen, nach 0,25 s auf „Fertig“. Dauert das erneute Laden der Bilder beispielsweise 2 s, schließt sich der Film zunächst und öffnet sich anschließend von selbst.

- [FilmTitles.swift L173–177][q61], [FilmTitles.swift L235–239][q62] und [FilmTitles.swift L275–295][q63] lassen bei vollständig eingeblendeten Knöpfen beide Aktionen zu. [TripFlightView.swift L315–324][q64] stoppt den Spieler und startet die Wiederholung. [FilmPlayer.swift L220–234][q33] nimmt die Knöpfe nicht zurück.
- [OwnWorldPage.swift L152–158][q19] startet eine eigene Aufgabe. Während [OwnWorldStore.swift L125–135][q29] die Bilder lädt, kann [TripFlightView.swift L345–355][q65] den Film schließen. [OwnWorldPage.swift L72–74][q35] setzt `playing` dann auf `nil`.
- Weder das Schließen noch `isStarting` bricht die Aufgabe ab. Der Schalter blockiert nur weitere Starts. Das Ergebnis des noch laufenden Starts setzt `playing` wieder auf einen neuen Auftrag mit eigener ID ([FilmStart.swift L8–10][q66]).

## 7. Das Schlussbuch entfällt trotz rechtzeitigem Bild der eigenen Landschaft

**Mittel · belegt bei ausbleibender Kartenaufnahme.** Der Film springt zum Abspann. Ein Netzausfall ist ein möglicher Auslöser, sofern auch kein brauchbares Kartenbild aus dem Cache kommt.

Beispiel mit bereits geöffnetem Buch am Anfang und geplantem Schlussbuch bei 100 s. Bei 70 s fällt das Netz aus. Ab etwa 78 s beginnt die Vorbereitung. Zwei Apple-Anfragen liefern innerhalb von jeweils höchstens 9 s kein Bild. Die Seite kann ihr eigenes Bild bei 99,6 s erfolgreich liefern und das Buch fehlt trotzdem.

- [TravelBookLayers.swift L68–75][q67] startet die Vorbereitung 22 s vorher ([TravelBookFarewellPlayer.swift L64–67][q68]). [TravelBookFarewellPlayer.swift L94–100][q69] fordert auch bei eigener Landschaft eine Aufnahme an. [TravelBookStill.swift L10–36][q70] begrenzt die Wartezeit.
- Nach dem zweiten Fehlschlag setzt [TravelBookFarewellPlayer.swift L120–138][q71] `problem = "map"` und erreicht `isReady = true` nicht. [TravelBookFarewellPlayer.swift L85–91][q72] verhindert einen erneuten Anlauf.
- [OwnWorld+Film.swift L65–75][q73] übernimmt das lokale Bild ab 0,55 s vor dem Ende. [TravelBookFarewellPlayer.swift L280–282][q74] verlangt trotzdem `isReady`. [TravelBookLayers.swift L81–87][q75] gibt auf und zieht den Abspann vor. Ein unbegrenztes Warten oder ein schwarzes Bild folgt aus diesem Pfad nicht.

## 8. Eine neue Landschaft kann die Fotoentscheidungen der alten übernehmen

**Mittel · belegt bei unterbrochenem Wechsel.** Fassung 9 ist sichtbar installiert. Ein Bild, das bei einem vollständigen Import exakt erkannt würde, bleibt auch bei späteren Starts eine gewöhnliche Fotokarte.

Diesmal endet die App **nach** dem erfolgreichen Verschieben in Fassung 9, aber **vor** `forgetLandings()`. Beispiel mit zwei Paketen mit Modell und Regelstand 2. Fassung 8 hatte keine verwertbaren Höhendaten. Fassung 9 hat gültige Höhen und ein passendes Bild.

- [OwnWorldLandings.swift L28–34][q76] erzeugt für Fassung 8 `noHeights`. [OwnWorldStore.swift L99–109][q77] speichert dieses Ergebnis, weil nur `noNetwork` ausgenommen ist. Es liegt außerhalb von `welt` ([OwnWorldShelf.swift L70–79][q39]).
- Nach [OwnWorldShelf.swift L126–132][q78] laufen erst noch die Rückgabe des Imports und die Behandlung des Backups ([OwnWorldStore.swift L73–87][q79]). Das Löschen der alten Ergebnisse folgt separat in [OwnWorldStore.swift L50–58][q80].
- Beim nächsten Aufruf über [OwnWorldPage.swift L65][q81] findet [OwnWorldStore.swift L90–104][q82] das Modell der neuen Fassung und übernimmt das alte Ergebnis sofort. [OwnWorldShelf.swift L157–161][q83] vergleicht allein den Regelstand ([LandingResults.swift L55–61][q84]). Wegen des alten Fehlers gibt [OwnWorldExact.swift L19–26][q85] keine exakte Landung frei. [OwnWorld.swift L185–191][q86] behandelt das Bild als normale Karte.

## 9. Zwei verschiedene Bildpfade teilen sich dieselben Hilfsdaten

**Mittel · Überschreiben belegt, sichtbare Folge vom Bildformat abhängig.** Beim ersten Bild kann der Übergang ins Foto ausfallen. Bei gleichem Format kommen Farben und Maske des zweiten Bilds in die Rechnung des ersten.

Beispiel mit zwei einzeln als exakt erkannten Fotos in dieser Reihenfolge, `a/b.jpg` mit 1.600 × 1.200 Pixeln und `a_b.jpg` mit 1.200 × 1.600 Pixeln. Der erste Halt hat genug Zeit zum Landen. Beim ersten Film gibt es noch keinen fertigen Übergang im Zwischenspeicher.

- [OwnWorldArchive.swift L66–70][q87] und [OwnWorldArchive.swift L100–104][q88] lassen beide unterschiedlichen Pfade zu. [OwnWorldLandings.swift L37–51][q89] und [OwnWorldLandings.swift L98–107][q90] erzeugen der Reihe nach 256 × 192 und 256 × 341 große Hilfsbilder.
- [OwnWorldExact.swift L107–127][q91] ersetzt jeden Schrägstrich durch einen Unterstrich. Beide Dateien heißen damit `a_b.jpg.foto`. Die zweite überschreibt die erste. Der zusätzliche Schlüssel schützt allein die später berechnete Datei mit Endung `.genau`.
- [OwnWorld+Exact.swift L36–39][q92] findet eine Datei. [OwnWorld+Exact.swift L75–87][q93] und [OwnWorld+Exact.swift L94–97][q94] laden für das erste Bild 341 Zeilen. Bei einer passenden Sicht mit 192 Zeilen verwirft [OwnWorldReveal.swift L43–51][q95] den Übergang. [OwnWorld+Exact.swift L22–28][q96] nimmt diesen Halt beim nächsten Versuch heraus. Die JPEGs im Paket bleiben unverändert.

## 10. An der Datumsgrenze springt die berechnete Kameramitte um eine halbe Erde

**Mittel · Rechenfehler belegt, sichtbares Flackern hängt vom Bildzeitpunkt ab.** Wenn Swift die Linie zeichnet, können Linie und Lichtpunkt für ein Zwischenbild verschwinden. Der Weg ist nur rund 2,22 km lang, etwa von (0°, 179,99°) nach (0°, −179,99°).

Zwei benachbarte Kamerazeilen bei 60 Hz können 179,99995° und −179,99995° enthalten. Nach rund 8,33 ms liegt die Mitte bei ±180°. Swift berechnet **0°**. Der Fehler liegt schon in der Projektion auf dem iPhone.

- [FilmRoad.swift L55–61][q97] und [FilmRoad.swift L74–79][q98] führen den Weg über die Datumsgrenze und geben den Längengrad wieder normiert aus. [FilmRoadRide.swift L26–30][q99] und [FilmShot.swift L85–89][q100] übernehmen ihn als Ziel. [OwnWorldTrack.swift L40–51][q101] speichert die Zeilen. Zwischenzeiten sind möglich ([FilmTimeline.swift L181–199][q102]).
- [OwnWorldTrack.swift L86–102][q103] glättet die Blickrichtung über 360°, mittelt den Längengrad aber unmittelbar. [OwnWorld+Film.swift L47–52][q104] übernimmt diese Mitte. [FilmMap+Road.swift L20–24][q105] und [FilmGroundHold.swift L31–48][q106] projizieren die Linie relativ dazu. Die Normalisierung in [FilmWorldGround.swift L57–65][q107] kommt für die schon falsch berechnete Mitte zu spät. [FilmLens.swift L155–163][q108] verwirft Punkte auf der Rückseite der Erde.
- Der sichtbare Linienfehler betrifft nur die von Swift gezeichnete Linie. Wenn die Webseite sie selbst zeichnet, beendet [FilmMap+Light.swift L50–54][q109] diesen Pfad. Die Prüfinsel rechnet die Kamerazeilen vor der Interpolation in lokale Meter um ([kamera.js L22–36][q110]).

## 11. Die beiden Bildhälften prüfen die Kameraneigung mit umgekehrtem Vorzeichen

**Mittel · widersprüchliche Rechnung belegt, Auswirkung auf reale Fotos eine Vermutung.** Ein passendes Bergfoto kann als unsicher gelten. Dann bleibt es bei der Fotokarte, obwohl die Bergkante des ganzen Bilds gut zur Landschaft passt.

Ein synthetischer Fall nach dem Muster von [LandingRuleTests.swift L50–64][q111] verwendet den Punkt (300 m, −200 m), Augenhöhe 2 m über Grund, 1.024 × 768 Pixel, rund 26 mm, Blickrichtung 75°, Neigung 6°, Rollwinkel 1,5°. Das Telefon meldet 9,7° Neigung, Kompass 92° im lokalen Raster und 5 m Ortsgenauigkeit. Das Bild enthält kein Wasser.

- Die Rechnung für das ganze Bild zieht die gefundene Abweichung ab ([LandingMountains.swift L79–100][q112], [LandingMountains.swift L146–156][q113]). Bei einer Korrektur von +3,5° ergibt auch [LandingCamera.swift L38–41][q114] eine Neigung von **6,2°**. Für beide Bildhälften verwendet [LandingMountains.swift L160–169][q115] dagegen **13,2°**. Eine größere Neigung hebt die Blickrichtung tatsächlich an ([LandingCamera.swift L49–55][q116]).
- Bei einer separaten numerischen Nachrechnung in Python liegen die beiden Richtungen um etwa +5,8° und −5,0° daneben. Der Wert für die Entscheidung lag bei rund 1,82 unter der Schwelle 2,474 ([LandingMountains.swift L181–204][q117]). Mit derselben Neigung wie bei der Gesamtrechnung ergab die Kontrollrechnung rund 3,71. Das sind Näherungen aus der Nachrechnung, keine Ergebnisse eines Swift-Testlaufs.
- [LandingVerdict.swift L112–119][q118] verwendet die Abweichungen für das Urteil. Ohne Wasser entscheidet die Bergregel allein ([LandingVerdict.swift L99–106][q119]). Die Ortsgenauigkeit von 5 m und die Kompassabweichung von 17° liegen innerhalb der Grenzen von 100 m und 25° ([LandingVerdict.swift L44–49][q120], [LandingVerdict.swift L67–78][q121]). Ein unsicheres Urteil schließt [OwnWorldExact.swift L20–26][q122] vom exakten Anflug aus.

## 12. Die teilbare Diagnose übernimmt Freitext aus der Webseite

**Mittel · Übernahme belegt, tatsächlicher Versand bedingt.** Ein Dateiname oder Ort aus dem Landschaftspaket kann im geteilten Bericht stehen. Ein Filmstart allein verschickt diesen Bericht nicht.

Beispiel mit einer einzigen Fehlermeldung der Seite bei Sekunde 12 mit dem Text `bild-17.jpg 48.0100,10.0000`. Die 120-Zeichen-Grenze schneidet daran nichts ab. Für ein ausgeliefertes Paket ist eine solche Meldung nicht belegt.

- [OwnWorldMessage.swift L41–47][q123] übernimmt den Text. [OwnWorld.swift L174–175][q124] und [OwnWorld.swift L269–278][q125] übernehmen ihn als Fehlergrund. Beim Schließen speichert [OwnWorld.swift L282–289][q126] die Messung. [OwnWorldMeasurement.swift L111–115][q127] und [OwnWorldMeasurement.swift L158–161][q128] lassen ASCII-Zeichen ab Code 32 durch. Dateiname und Koordinaten bleiben erhalten.
- [WorldMapDiagnostics.swift L24–37][q129] liefert die Zeile an [AppModel.swift L4314–4330][q130]. Der Bericht soll laut [AppModel.swift L4223–4225][q131] nur Zählwerte und Fehlercodes enthalten. Die Zeile geht trotzdem in den Bericht für [DiagnosticShareRow.swift L9–20][q11] ein. Die reguläre Landungsstatistik liefert dagegen nur Anzahlen und Messwerte ([LandingResults.swift L69–81][q132]).
- Im eigenen Build übernimmt auch [OwnerCheckStore.swift L291–304][q133] diesen Text. [OwnerCheckWork.swift L150–165][q134] lässt ihn im Bericht. Bei eingerichteter und freigegebener Sendefunktion kann er verschlüsselt an das konfigurierte Postfach gehen ([OwnerCheckStore.swift L185–192][q135], [OwnerCheckStore.swift L248–257][q136]). Die Netzsperre der Webseite gilt für diesen nativen Weg nicht.

## 13. Für sichtbare Fotos fehlen die passenden Geräusche

**Leicht · belegt.** Bei eingeschaltetem Filmton, drei Halten und einem Bild am mittleren, regulären Halt fehlen zwei Geräusche. Man hört weder das Öffnen noch das Zurückfallen der Fotokarte. Musik und Umgebungsgeräusche können weiterlaufen.

- [OwnWorldRequest.swift L31–43][q137] setzt die Listen der Mediathek-IDs für jeden Halt auf leer. Das Bild kommt über `given`. [TripFlightView.swift L199–205][q138] und [FilmPictures.swift L98–105][q139] übernehmen beides getrennt. [FilmPictures.swift L291–302][q140] zeigt das mitgelieferte Bild an.
- [TripFlightView.swift L233–239][q141] verbindet Bild und Ton. [FilmSoundPlayer.swift L207–214][q142] zählt nur die IDs und kommt trotz eines Bilds auf 0. Auch die Ausweichliste `shown` ist leer ([FilmSoundTrip.swift L22–27][q143]).
- [FilmSoundScore.swift L87–96][q144] und [FilmSoundScore.swift L227–243][q145] planen bei 0 Bildern keine Kartengeräusche. Bei einem Bild ohne Vorbeifahrt wären es zwei, bei `visit.open` und `visit.fall`.

## 14. Bei rascher Wiederholung kann die erste Messung die zweite überschreiben

**Leicht · belegt bei der genannten Reihenfolge.** In der Diagnose steht der falsche Film. Die Speicherzahl „danach“ kann bereits den nächsten Film enthalten und wie zurückgebliebener Speicher aussehen.

Beispiel mit „Nochmal“ bei 0 s. Nach 2 s beginnt der zweite Spieler. Für die zweite Webseite ist der größte freie Adressbereich nur 200 MB groß. Bei der Schwelle von 256 MB wird der Grund für den Rückfall auf Apple sofort gespeichert. Nach 3 s verschwindet genau diese Angabe wieder.

- [TripFlightView.swift L316–324][q32] stoppt zuerst Film 1. [FilmPlayer.swift L220–234][q33] und [OwnWorld+Film.swift L83–89][q146] führen zu [OwnWorld.swift L282–297][q147]. Der Code speichert die erste Messung sofort. Eine eigene Aufgabe speichert sie drei Sekunden später erneut.
- [OwnWorldMeasurement.swift L30–45][q148] und [OwnWorld+Film.swift L14–25][q149] lehnen bei Film 2 die neue Seite ab. Sie schreiben die zweite Messung und kehren vor dem Erzeugen von `own` zurück. Dadurch speichert dieser Spieler beim Schließen keine weitere Messung der Landschaft.
- [WorldMapDiagnostics.swift L21–27][q150] und [WorldMapDiagnostics.swift L83–86][q151] verwenden für beide denselben Schlüssel. Der verspätete Schreibvorgang prüft nicht, welcher Film inzwischen läuft. Die drei Sekunden beginnen mit dem Schließen des ersten Films, unabhängig von der Dauer der zweiten Vorbereitung.

## 15. Auch mit eigener Landschaft können genaue Haltekoordinaten an Apple gehen

**Gering bei der vorgesehenen Beispielreise · Aufrufe belegt, Netzübertragung im Einzelfall ungemessen.** Der Nutzer kann die eigene Landschaft sehen. Im Hintergrund kann MapKit die Koordinaten aus dem Paket für „Umsehen“ und für Straßen verwenden. Für die vorgesehene erfundene Reise ist das ein dokumentierter Datenweg. Ein Versand von Fotos aus der Mediathek folgt daraus nicht.

Beispiel mit nicht reduziertem Bewegungsmodus, leerem Zwischenspeicher und zwei Halten (48°, 10°) und (48,01°, 10°), rund 1.112 m auseinander. In einem eigenen Release-Build kommen bis zu zwei Anfragen für „Umsehen“ und bei fehlendem Feld `strassen` eine Weganfrage in Betracht.

- [OwnWorldTrip.swift L31–50][q152] prüft den Zahlenbereich der Paketorte. [OwnWorldRequest.swift L40–43][q153] setzt die Liste der Wohnorte auf `[]`. Es gibt keinen Abgleich mit den Wohnorten des Benutzers, denn der Aufrufer geht von einer erfundenen Reise aus ([OwnWorldPage.swift L179–181][q154]).
- [TripFlightView.swift L168–178][q155] fragt schon vor der Auswahl der Straße bei [FilmSnapshotGround.swift L25–34][q156] und [FilmSnapshotGround.swift L46–66][q157] an. [TripFlight.swift L38–58][q158] liefert hier den Paketort. [FilmSnapshotGround.swift L84–96][q159] reicht ihn an `MKLookAroundSceneRequest` weiter. Mitgelieferte Straßen verhindern diese Abfrage nicht.
- Fehlen die Straßen, lässt [FilmRoadAsk.swift L26–45][q160] die leere Wohnortliste passieren. Bei `nil` sperrt die Prüfung alle Wege. Bei aktivierten Straßenanfragen ([FilmRoads.swift L10–16][q161]) gibt [FilmRoads.swift L26–48][q162] die Endpunkte an `MKDirections`. Die WebKit-Regeln in [OwnWorld.swift L128–146][q163] und [OwnWorldShelf.swift L178–188][q164] gelten nur für die Seite. [TripFlightView.swift L194][q165] unterdrückt spätere Flugaufnahmen. Die vorangehenden Anfragen sind davon unabhängig. Die allgemeine Beschreibung der Kartendienste steht in [PRIVACY.md L296–308][q166].

## Prüfgrenzen und Lesestand

Für Pause, Sperre, Anruf, App-Wechsel, Hitze und Stromsparmodus habe ich in diesem Teil keinen weiteren schweren Stillstand und kein dauerhaft schwarzes oder graues Bild belegen können. Die Pause wird an die Seite weitergegeben ([TripFlightView.swift L113–121][q167], [FilmPlayer.swift L198–209][q168], [OwnWorld+Film.swift L79–81][q169]). Wie die konkrete Paketversion auf dem Gerät reagiert, bleibt offen.

Ein nur in iCloud Fotos vorhandenes Mediatheksbild gehört nicht zum Ladeweg dieser Beispielreise. Aus iCloud Drive kann die ausgewählte ZIP-Datei kommen ([OwnWorldStore.swift L73–82][q170]). Beim Filmstart stammen die Fotos aus den lokal abgelegten Dateien. Die Paketprüfung akzeptiert 2 bis 12 Halte und Breiten bis ±85° ([OwnWorldTrip.swift L31–39][q15]). Ein einzelnes Foto ist möglich. Eine Reise mit nur einem Halt oder einem Halt direkt am Pol fällt schon beim Import heraus. Für zwei Halte am selben Ort und Entfernung null ist in diesem Teil kein weiterer schwerer Fehler belegt.

Statische Prüfung mit Gegenlesen der Aufrufer und numerischen Kontrollrechnungen. Kein Xcode-, Swift-, Simulator- oder iPhone-Lauf. Die echten Landschaftspakete lagen nicht vor. Zuerst gelesen wurden `CLAUDE.md` und die einschlägigen Zeilen in `docs/CODEMAP.md`. Weitere Verzeichnisse wurden gezielt für die Prüfung der Aufrufer, Folgepfade und Tests herangezogen.

- **App-Commit auf `main`** [f819c8096d6ca8f1278625e23cc368ac7f09fc7d](https://github.com/fuxinger/albumist-ios/commit/f819c8096d6ca8f1278625e23cc368ac7f09fc7d)
- **Vollständig gelesen** `App/Albumist/OwnWorld` mit 43 von 43 Dateien und 6.041 Zeilen. Alle 43 Datei-Hashes stimmen mit den Git-Blobs dieses Commits überein. Die eingebetteten Referenzdaten in `Core/LandingReferencesData.swift` wurden vollständig dekodiert und auf Vollständigkeit geprüft.
- **Nicht vollständig gelesene Dateien in Teil 1** Keine.

[q1]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L8-L15
[q2]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistOwnWorldTests/OwnWorldSourceTests.swift#L98-L106
[q3]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/.github/film-box/insel/insel.js#L71-L73
[q4]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldMessage.swift#L47-L54
[q5]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldMessage.swift#L67-L70
[q6]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L166-L173
[q7]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldMeasurement.swift#L99-L106
[q8]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L282-L296
[q9]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapDiagnostics.swift#L22-L27
[q10]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapDiagnostics.swift#L78-L86
[q11]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Views/DiagnosticShareRow.swift#L9-L20
[q12]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Model/AppModel.swift#L4316
[q13]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapDiagnostics.swift#L33-L37
[q14]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldMeasurement.swift#L116-L122
[q15]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldTrip.swift#L31-L39
[q16]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldShelf.swift#L108-L116
[q17]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistCore/Geo/GeoMath.swift#L4-L13
[q18]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoad.swift#L34-L53
[q19]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldPage.swift#L152-L158
[q20]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L10-L11
[q21]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L113-L134
[q22]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldRequest.swift#L29-L35
[q23]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldTrip.swift#L48-L57
[q24]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L125-L136
[q25]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoute.swift#L142-L148
[q26]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoad.swift#L92-L98
[q27]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L182-L188
[q28]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldArchive.swift#L28-L38
[q29]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L125-L135
[q30]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldRequest.swift#L36-L48
[q31]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldRequest.swift#L55-L70
[q32]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L316-L324
[q33]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L220-L234
[q34]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldPage.swift#L45-L46
[q35]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldPage.swift#L72-L74
[q36]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L213-L231
[q37]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Film.swift#L14-L21
[q38]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L237-L243
[q39]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldShelf.swift#L70-L79
[q40]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldShelf.swift#L117-L132
[q41]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldShelf.swift#L142-L150
[q42]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L29-L47
[q43]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldShelf.swift#L82-L89
[q44]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L49-L61
[q45]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldPage.swift#L102-L105
[q46]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldPage.swift#L184-L192
[q47]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldApproach.swift#L40-L51
[q48]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldApproach.swift#L60-L63
[q49]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures+Buffer.swift#L228-L233
[q50]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight+OpenMap.swift#L8-L13
[q51]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Film.swift#L42-L53
[q52]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer+Frame.swift#L148-L165
[q53]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L338
[q54]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L268-L279
[q55]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Film.swift#L30-L36
[q56]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap.swift#L189-L199
[q57]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L331-L350
[q58]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPhotoLayers.swift#L49-L53
[q59]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStopFanLayer.swift#L32-L35
[q60]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStopFanLayer.swift#L91-L96
[q61]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmTitles.swift#L173-L177
[q62]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmTitles.swift#L235-L239
[q63]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmTitles.swift#L275-L295
[q64]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L315-L324
[q65]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L345-L355
[q66]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmStart.swift#L8-L10
[q67]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookLayers.swift#L68-L75
[q68]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L64-L67
[q69]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L94-L100
[q70]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookStill.swift#L10-L36
[q71]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L120-L138
[q72]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L85-L91
[q73]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Film.swift#L65-L75
[q74]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookFarewellPlayer.swift#L280-L282
[q75]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Book/TravelBookLayers.swift#L81-L87
[q76]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldLandings.swift#L28-L34
[q77]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L99-L109
[q78]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldShelf.swift#L126-L132
[q79]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L73-L87
[q80]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L50-L58
[q81]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldPage.swift#L65
[q82]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L90-L104
[q83]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldShelf.swift#L157-L161
[q84]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingResults.swift#L55-L61
[q85]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldExact.swift#L19-L26
[q86]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L185-L191
[q87]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldArchive.swift#L66-L70
[q88]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldArchive.swift#L100-L104
[q89]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldLandings.swift#L37-L51
[q90]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldLandings.swift#L98-L107
[q91]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldExact.swift#L107-L127
[q92]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Exact.swift#L36-L39
[q93]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Exact.swift#L75-L87
[q94]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Exact.swift#L94-L97
[q95]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldReveal.swift#L43-L51
[q96]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Exact.swift#L22-L28
[q97]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoad.swift#L55-L61
[q98]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoad.swift#L74-L79
[q99]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadRide.swift#L26-L30
[q100]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmShot.swift#L85-L89
[q101]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldTrack.swift#L40-L51
[q102]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmTimeline.swift#L181-L199
[q103]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldTrack.swift#L86-L102
[q104]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Film.swift#L47-L52
[q105]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap+Road.swift#L20-L24
[q106]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmGroundHold.swift#L31-L48
[q107]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmWorldGround.swift#L57-L65
[q108]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmLens.swift#L155-L163
[q109]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmMap+Light.swift#L50-L54
[q110]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/.github/film-box/insel/kamera.js#L22-L36
[q111]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Tests/AlbumistOwnWorldTests/LandingRuleTests.swift#L50-L64
[q112]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingMountains.swift#L79-L100
[q113]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingMountains.swift#L146-L156
[q114]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingCamera.swift#L38-L41
[q115]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingMountains.swift#L160-L169
[q116]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingCamera.swift#L49-L55
[q117]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingMountains.swift#L181-L204
[q118]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingVerdict.swift#L112-L119
[q119]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingVerdict.swift#L99-L106
[q120]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingVerdict.swift#L44-L49
[q121]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingVerdict.swift#L67-L78
[q122]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldExact.swift#L20-L26
[q123]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldMessage.swift#L41-L47
[q124]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L174-L175
[q125]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L269-L278
[q126]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L282-L289
[q127]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldMeasurement.swift#L111-L115
[q128]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldMeasurement.swift#L158-L161
[q129]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapDiagnostics.swift#L24-L37
[q130]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Model/AppModel.swift#L4314-L4330
[q131]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Model/AppModel.swift#L4223-L4225
[q132]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/LandingResults.swift#L69-L81
[q133]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnerCheck/OwnerCheckStore.swift#L291-L304
[q134]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnerCheck/Core/OwnerCheckWork.swift#L150-L165
[q135]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnerCheck/OwnerCheckStore.swift#L185-L192
[q136]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnerCheck/OwnerCheckStore.swift#L248-L257
[q137]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldRequest.swift#L31-L43
[q138]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L199-L205
[q139]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L98-L105
[q140]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPictures.swift#L291-L302
[q141]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L233-L239
[q142]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/Sound/FilmSoundPlayer.swift#L207-L214
[q143]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundTrip.swift#L22-L27
[q144]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L87-L96
[q145]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmSoundScore.swift#L227-L243
[q146]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Film.swift#L83-L89
[q147]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L282-L297
[q148]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldMeasurement.swift#L30-L45
[q149]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Film.swift#L14-L25
[q150]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapDiagnostics.swift#L21-L27
[q151]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/WorldMapDiagnostics.swift#L83-L86
[q152]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldTrip.swift#L31-L50
[q153]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldRequest.swift#L40-L43
[q154]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldPage.swift#L179-L181
[q155]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L168-L178
[q156]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L25-L34
[q157]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L46-L66
[q158]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/TripFlight.swift#L38-L58
[q159]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmSnapshotGround.swift#L84-L96
[q160]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/Sources/AlbumistMap/FilmRoadAsk.swift#L26-L45
[q161]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L10-L16
[q162]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmRoads.swift#L26-L48
[q163]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld.swift#L128-L146
[q164]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/Core/OwnWorldShelf.swift#L178-L188
[q165]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L194
[q166]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/docs/PRIVACY.md#L296-L308
[q167]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/TripFlightView.swift#L113-L121
[q168]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/Map/World/Film/FilmPlayer.swift#L198-L209
[q169]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorld+Film.swift#L79-L81
[q170]: https://github.com/fuxinger/albumist-ios/blob/f819c8096d6ca8f1278625e23cc368ac7f09fc7d/App/Albumist/OwnWorld/OwnWorldStore.swift#L73-L82
