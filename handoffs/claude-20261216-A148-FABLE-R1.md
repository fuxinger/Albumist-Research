<!-- Kopie des Berichts der Fable-Runde 1 (E30-68) vom privaten Projektlaufwerk, 16.12.2026 05:40, Claude (Fragen-Strang). Inhaltlich unverändert; nur die Uhr des Zuhauses im Generator heißt hier „Mitteleuropa“. Die Probe-Tests liegen nur auf dem Projektlaufwerk; Pfade dort (sortly-review/…) sind nicht öffentlich. -->

# A148: Fable-Runde 1, fehlende Regeln und Generator-Lücken

Auftrag: Fuchs 16.12.2026 04:27 („Ja, Fable für A148“, E30-68), Fragen-Strang. Höchstens 60 Minuten.
App-main ad53a7e3; Research main 9d78fd6, Zweig chatgpt/a148-vertrag-sollwerte-20261216 @a44a31d.
Die Befunde schreibt Fable laufend unten hinein.


## Fable Runde 1: Start 16.12.2026 04:32 MEZ, eigene Kopie /tmp/fable-a148 @ad53a7e3

Arten: **S** = folgt aus Fuchs' Regeln oder reiner Stimmigkeit (wird gebaut), **P** = neue Festlegung (erst an Fuchs),
**G** = Generator-Lücke, **K** = Schwäche einer bestehenden Regel. Nachgestellt heißt: mit einem Kerntest in meiner Kopie
gerechnet (Probe-Dateien `Tests/AlbumistCoreTests/FableA148CoreProbeTests.swift` und
`Tests/AlbumistEngineTests/FableA148ProbeTests.swift`, nie gemergt; die Texte stehen am Ende dieser Datei).

### F1 (S, nachgestellt, mittel): Jede Reise, die die Erkennung findet, hat am Ende ein Zuhause in den Vorschlägen

- **Regel:** Jede Reise, die die Erkennung gefunden hat und die groß genug ist, ist entweder selbst ein Vorschlag oder ihre
  Fotos liegen ganz im Album eines Vorschlags, das für sie steht. Sonst verschwindet sie still.
- **Was verglichen wird:** je `Trip` der Analyse mit genug Aufnahmen (`settings.trips.minPhotos`, Tagesausflüge nur, wenn sie
  eingeschaltet sind): Es gibt einen Vorschlag mit `id == trip.id` (offen oder abgelehnt), oder einen Platzhalter
  (`StandIn`, `dropped == trip.id`), dessen Album (`suggestion`) unter den offenen oder abgelehnten Vorschlägen ist und
  alle Fotos der Reise mit Ort hält.
- **Beleg:** `ProposalEngine.swift:314` überspringt jeden Routinebesuch als Reise (`regular.outings`); `:396` legt das
  Ortsalbum nur an, wenn der Ort einen Namen hat (`guard …, let name else { continue }`). Hat der Ort keinen Namen (kein
  Land gefunden: offenes Wasser, kleine Insel, Küstensaum der Offline-Karte), gibt es weder Reise noch Ortsalbum.
  Nachgestellt (Kerntest, 0,3 s): ein Tagesausflug an so einen Ort → Vorschlag „Unbekannter Aufnahmeort, 8. März 2025“
  mit 15 von 15 Fotos; **drei** Tagesausflüge im selben Jahr dorthin → **kein Vorschlag, 0 von 45 Fotos, kein Platzhalter.**
  Widerspricht E30-50 („ihre Fotos kommen ins Ortsalbum“, DECISIONS Zeile 167). `LibraryStatus.swift:14` kennt den Fall
  („a routine visit without a place album“) und zählt die Fotos dann nicht mit; sie fehlen also auch im Ring.
- **Welcher Befund:** Z193 (Reisen an denselben Ort wurden gar nicht vorgeschlagen) hätte diese Regel sofort gezeigt, ohne
  dass der Generator die Reise „kennen“ muss. Z228 nicht (dort findet schon die Erkennung nichts).
- **Heutige App:** verletzt die Regel im Fall oben (nachgestellt). Vorschlag zur Korrektur (Bau-Strang, Stufe A, Fable für
  den geänderten Teil): Routinebesuche ohne benennbares Ortsalbum bleiben eigene Reisen.
- **Wie testen:** Swift-Kerntest auf Linux, in `RandomLibraryTests` nach der ersten Analyse (braucht `pipeline`-Zugriff auf
  die Reisen der Analyse; sonst über `MapStoredTrips`/gespeicherte Reisen). Generator: derselbe Ort ohne Namen dreimal im
  Jahr (siehe G-Lücken). Mehrkosten: unter 1 % je Seed (eine Schleife über Reisen und Vorschläge).

### F2 (S, nachgestellt, hoch): Andere Mitternacht, gleiche Reisen („Stunden-Verschiebung“)

- **Regel:** Verschiebt man alle Fotos einer Mediathek um dieselbe Zahl Stunden (1 bis 23), bleiben die Reisen dieselben.
  Wo Mitternacht liegt, darf nicht entscheiden, ob es eine Reise gibt. (R-M4 verschiebt nur um ganze Tage und merkt das nie.)
- **Was verglichen wird:** die Mengen der Reise-Mitglieder (`Trip.geotaggedAssetIDs`) der Kern-Erkennung für die Mediathek
  und für dieselbe Mediathek mit `creationDate + k Stunden`, k mindestens 1 und 2 (das ist die Uhr von Mitteleuropa gegen
  UTC) und ein großer Wert (11). Erlaubte Ausnahme, einzeln zu bewerten: Eine Reise wechselt nur zwischen „kurz“ und „lang“
  (Tageszahl an der Grenze), ihre Fotos bleiben gleich.
- **Beleg (nachgestellt, 407 Seeds × 9 Verschiebungen in 47 s, nur `TripDetector.analyse`):** 406 Seeds bleiben bei
  +1, +2, +5, +7, +11, +17, +23, +24 und +168 Stunden gleich. **Genau ein Seed schlägt an: 188395 (Z231).** Bei +1 h und
  +2 h verschwinden zwei Reisen (200 und 50 Fotos), und 250 Reisefotos gelten als „zu Hause“ (`TripAnalysis.atHome`
  0 → 250). Ohne Verschiebung (UTC) findet die Kern-Erkennung beide Reisen; die ganze Analyse rechnet auf der Uhr des
  Zuhauses (Mitteleuropa, UTC+1/+2) und verliert sie. **Das ist ein neuer Beleg zur offenen Ursache von Z231:** Es ist die Familie
  „Urlaubsort wird Zuhause“ (Z218/Z223/Z228), ausgelöst allein durch die Lage von Mitternacht; nachstellbar im Kern in
  16 ms (Seed 188395, alle Fotos +1 h, `TripDetector(calendar: UTC).analyse`).
- **Welcher Befund:** Z231 (gefangen, mit Richtung der Ursache). Geplanter Mutant M05 (Reiserand um einen Tag) und M09.
- **Heutige App:** verletzt die Regel bei Seed 188395 (nachgestellt), sonst auf 406 Seeds erfüllt.
- **Wie testen:** Swift-Kerntest auf Linux, nur die Kern-Erkennung, nicht die ganze Analyse. Mehrkosten: je Verschiebung
  rund 16 ms je Seed (gemessen: 607 Seeds einmal in 10 s); mit drei Verschiebungen rund 0,05 s je Seed, etwa 10 % der
  heutigen rund 0,5 s. Generator: nichts Neues nötig; mit echten Uhrzeiten (A141 v2) wird die Regel schärfer.
  Auch als Python-Eigenschaft R-M4b für die Referenz sinnvoll (ChatGPT).

### F3 (S, nachgestellt, hoch): Zuhause stimmt (kein Reisefoto gilt als „zu Hause“, kein Alltagsfoto steckt in einer Reise)

- **Regel:** Kein Foto einer geplanten Reise zählt als „zu Hause aufgenommen“, und kein Alltagsfoto von zu Hause steckt in
  einem Reise- oder Ortsalbum.
- **Was verglichen wird:** nach der ganzen Analyse die Fotos, die der Ring als „zu Hause“ auslässt
  (`DerivedLibraryStatus.reasons.notCounted == .home`), gegen die Wahrheit des Generators (Fotos der geplanten Reisen,
  Fotos am Zuhause); dazu `assetIDs` aller Vorschläge gegen die Alltagsfotos.
- **Beleg (nachgestellt, 157 Seeds durch die ganze Analyse, 51 s):** Seed 188395 (Z231, auf main offen): **250 von 804
  Reisefotos gelten als „zu Hause“**; alle anderen Seeds 0. Die heutige Regel 3 sieht dort nur „Reise mit 0 Fotos gefunden“
  und nennt keinen Grund. E30-52 (DECISIONS Zeile 169): „Die Zuhause-Erkennung hält einen Urlaubsort nicht mehr für ein
  Zuhause“.
- **Welcher Befund:** Z231 direkt; Z228 und Z223 (dort gelten alle Fotos des Urlaubsorts als zu Hause) wären mit klarer
  Meldung gefangen worden, auch bei Reisen unter 10 Fotos und wenn Regel 3 mit 80 % zufällig besteht. Mutant M06.
- **Heutige App:** verletzt bei Seed 188395, sonst erfüllt (Alltagsfotos in Vorschlägen: 0 auf 60 Seeds).
- **Wie testen:** Swift auf Linux in `RandomLibraryTests` (eine Zählung über die Fotos, unter 2 % Mehrkosten, braucht einmal
  `DerivedLibraryStatus.derive`); in der Python-Referenz als Teil von R-M1. Generator: liefert die Wahrheit schon
  (`trips[].photos`); nötig ist nur, das Zuhause und die Alltagsfotos in `Library` mitzuführen.

### F4 (K, nachgestellt): Regel 3 („jede Reise wird gefunden“) ist nach oben offen

- **Schwäche:** Regel 3 ist erfüllt, wenn irgendein Reise-Vorschlag 80 % der Fotos hält. Ein Vorschlag, der zwei Reisen
  oder die ganze Mediathek enthält, besteht die Regeln 1 bis 3. Zerschnittene Reisen (80/20) bestehen auch.
- **Beleg (nachgestellt, 60 Seeds):** 13 Vorschläge halten zwei geplante Reisen, zum Beispiel ein Album mit einem Land in
  Europa und einem in Übersee im Namen; Regel 3 bleibt grün. 12 davon ohne Foto von zu Hause dazwischen (nicht belegbar,
  dass es zwei Reisen sind; bekannt aus A141, „Übergänge ohne Heimkehr-Beleg“), 1 mit zwei Heimfotos dazwischen (Seed 22):
  Der Generator setzt die nächste Reise 15 Stunden nach dem Heimfoto auf einen anderen Kontinent; das ist schneller, als
  man fliegen kann, also hält die App das Heimfoto zu Recht für zugeschickt (`TripDetector.minimumTravelTime`). Kein
  App-Fehler, sondern eine Generator-Lücke (siehe G2).
- **Besser:** (a) genau statt 80 %, wo die Wahrheit eindeutig ist (Vertrag v2 sieht das vor); (b) nach oben: jeder
  Reise-Vorschlag hält Fotos aus genau einer geplanten Reise, außer es liegt kein mögliches Heimfoto dazwischen;
  (c) eine geplante Reise liegt in höchstens einem Vorschlag. Auf 60 Seeds heute erfüllt (b mit der Ausnahme, c ganz).
  Mehrkosten unter 1 %.

### F5 (K, gelesen und nachgestellt): Regel 4 („zweite Analyse gleich“) vergleicht nur Kennungen

- **Schwäche:** `RandomLibraryTests.swift:213` vergleicht nur `proposals.map(\.id)`. Die Kennung einer Reise hängt nur an
  ihrem ersten Foto (`TripDetector.swift:420`, `.stable("trip", members.first!.id)`). Ändern sich Mitglieder, Name,
  Ordner, Fotos ohne Ort, Platzhalter (`standIns`) oder zurückgehaltene Orte (`withheld`), merkt die Regel nichts.
  Z250 nennt nur die Titel; es fehlt mehr.
- **Besser:** ganze Vorschläge vergleichen (`Set(again.proposals) == Set(snapshot.proposals)`, dazu `standIns`,
  `dismissed`, `withheld`, `matches`). Z229 wäre so doppelt gefangen worden (Platzhalter 4 → 6, Name der Reise wechselte).
  Heutige App: auf 60 Seeds erfüllt (nachgestellt). Mehrkosten: keine messbaren.

### F6 (K, gelesen und nachgestellt): Regel 6 und 7 prüfen Anlegen und Rückgängig nur halb

- **Regel 6** prüft nur „Fotos des Vorschlags ⊆ Album“. Nicht geprüft: Das neue Album enthält **nur** diese Fotos, heißt
  wie der Vorschlag, liegt im Ordner des Vorschlags (E30-23: Ordner des Landes); Alben des Nutzers, die kein Ziel sind,
  bleiben beim Anlegen unverändert, und einem Ziel-Album werden nur Fotos hinzugefügt (nie entfernt, nie umbenannt, nie
  verschoben; Schutz der Fotos „keine stillen Änderungen“).
- **Regel 7** vergleicht nur Alben (`inventory.albums` lässt Ordner aus, `Collections.swift:78`). Bleibt nach Rückgängig ein
  leerer Länderordner in Fotos stehen, merkt es keine Regel. Sie prüft auch nicht, dass Albumist selbst wieder auf dem alten
  Stand ist: Ring wie vorher, keine gemerkten Alben übrig, dieselben Vorschläge nach der nächsten Analyse.
- **Besser:** alle Punkte oben; dazu „zweiter Lauf direkt nach dem Anlegen“: alles Angelegte gilt als vollständig, ein
  zweites „Alle sicheren übernehmen“ plant nichts (`DecisionLifecycleTests` prüft das nur an einer festen Mediathek).
- **Heutige App:** erfüllt alles auf 60 Seeds (nachgestellt: keine Ordner übrig, Ring nach Rückgängig wie vorher,
  Vorschläge nach Rückgängig gleich, nichts doppelt geplant, neues Album = genau die Fotos, Name und Ordner richtig).
  Mehrkosten: zwei weitere Analysen je Seed, gemessen rund +60 % (47 s statt rund 30 s für 60 Seeds); wer sparen will,
  lässt die Analyse nach Rückgängig nur bei jedem zehnten Seed laufen.

### F7 (S, nachgestellt): Platzhalter stimmen (wichtig für die Zahl „sortiert“)

- **Regel:** Steht ein Album „für“ Fotos, die kein eigenes Album bekommen (`StandIn`), dann gibt es dieses Album unter den
  Vorschlägen (offen, abgelehnt oder zurückgehalten), und es enthält diese Fotos wirklich.
- **Was verglichen wird:** je `standIn`: `suggestion` ∈ Kennungen von `proposals + dismissed + withheld`; `assetIDs` ⊆
  Fotos dieses Vorschlags. Sonst zählt der Ring Fotos als sortiert, die in keinem Album liegen (`LibraryStatus`,
  „standInAlbum“).
- **Beleg:** `ProposalCuration.swift:7`, `LibraryStatus.swift:34`. Z229 (Platzhalter 4 → 6 im zweiten Lauf) und Mutant M10
  hätten hier angeschlagen. Heutige App: auf 60 Seeds erfüllt (nachgestellt). Mehrkosten unter 1 %.

### F8 (S, nachgestellt): Die Zahl „sortiert“ bleibt über den ganzen Ablauf stimmig (ergänzt R-M5)

- **Regel:** (a) Die Gesamtzahl des Rings ändert sich durch Anlegen, Rückgängig und eine weitere Analyse nicht.
  (b) Gesamt = ganz sortiert + teils sortiert + unsortiert + offen; alle Fotos = Gesamt + außerhalb + ignoriert +
  ausgeschlossen. (c) Anlegen senkt „sortiert“ nie. (d) Der Ring direkt nach dem Anlegen (nach `rematch`) ist gleich dem
  Ring nach der nächsten Analyse („keine Zahl springt“). (e) Nach Rückgängig steht der Ring wieder wie vor dem Anlegen.
  (f) Die Liste „Sortiert“ zeigt dieselbe Zahl wie der Ring (DECISIONS Zeile 81).
- **Was verglichen wird:** `DerivedLibraryStatus.derive(…).progress` an fünf Stellen des Ablaufs; für (f)
  `LibraryBuckets` gegen `progress.fully`.
- **Beleg:** DECISIONS Zeilen 81, 82, 98; Z245 („dieselbe Zahl ist in allen Ansichten gleich“). Heutige App: (a) bis (e) auf
  60 Seeds erfüllt (nachgestellt); (f) nicht geprüft. Hinweis für den Bau: Ohne `pipeline.rematch()` nach dem Anlegen steht
  der Ring auf dem alten Stand (so macht es die App in `AppModel`; im Test sonst Fehlalarm).
- **Wie testen:** Swift auf Linux in `RandomLibraryTests`; Mehrkosten: fünf Zählungen, zusammen unter 5 %.

### F9 (S, nachgestellt): Die Vorgeschichte ist egal (ergänzt R-M3)

- **Regel:** Egal, wie die Mediathek entstanden ist, am Ende steht dasselbe wie nach einer frischen Analyse derselben Fotos:
  (a) Fotos kommen später dazu (bis Tag X, dann der Rest: R-M3); (b) Fotos kommen in beliebiger Reihenfolge (iCloud lädt
  nach, erst begrenzter Zugriff, dann voller); (c) Fotos werden gelöscht; (d) die Analyse wird an beliebiger Stelle
  unterbrochen und fortgesetzt (Pause, Sperren, App-Wechsel, Neustart). Dazu: Nach (c) steht in keinem Vorschlag ein Foto,
  das es nicht mehr gibt.
- **Was verglichen wird:** Mitglieder, Name, Ordner und Art jedes Vorschlags und die Platzhalter. Die Kennungen dürfen
  sich unterscheiden: Eine Reise behält ihre alte Kennung, wenn später ein früheres Foto dazukommt (`TripIdentity.swift`).
- **Beleg (nachgestellt, 40 Seeds):** (a) und (c) erfüllt. (d): Nach Pause bei der 3. oder 8. Prüfung heißen Reisen nach
  der Region statt nach der Stadt (18 Fälle in 40 Seeds), und ein Ortsalbum aus zwei Reisen fehlt; Mitglieder gleich.
  Grund ist gewollt: Eine Pause mitten in der Online-Ortsabfrage startet eine Stunde ohne Abfragen
  (`AnalysisPipeline.swift:1852`, `foregroundOnlineCooldown`). Mit einer um drei Stunden vorgestellten Uhr und einem
  weiteren Lauf ist alles gleich (12 von 12). **Kein App-Fehler, aber wichtig für den Bau der Regel:** Der Test muss dem
  Pipeline-Aufruf `now:` mitgeben und die Uhr über die Stunde stellen (`ManualTime` allein reicht nicht), sonst meldet er
  Scheinfunde; dasselbe gilt für R-M2 und R-M3 im Swift-Harness.
- **Welcher Befund:** Mutant M08; Prüfliste Pause, Sperren, Neustart, App-Wechsel, iCloud offline, zweiter Lauf.
- **Wie testen:** Swift auf Linux; je Variante zwei Analysen (rund +60 % je Variante). Vorschlag: je Seed nur eine der vier
  Varianten, vom Seed gewählt; so bleibt es bei rund +60 % statt +240 %.

### F10 (S, nachgestellt): Uhr des Geräts und Reihenfolge der Fotos sind egal

- **Regel:** Dieselbe Mediathek ergibt dieselben Vorschläge, egal in welcher Zeitzone das iPhone gerade ist (Analyse zu
  Hause, zweite Analyse im Urlaub) und in welcher Reihenfolge die Fotos gelesen werden (R-M2).
- **Was verglichen wird:** Mitglieder, Kennungen und Namen aller Vorschläge für `calendar.timeZone` = UTC, Tokio und
  Los Angeles; ganze Vorschläge für gemischte Reihenfolge.
- **Beleg:** Wer reist, analysiert in fremden Zeitzonen; die Analyse wählt die Uhr des Zuhauses selbst
  (`TripDetector.detectedHome`). Heutige App: auf 60 Seeds erfüllt (nachgestellt). Mutant M07. Mehrkosten: eine weitere
  Analyse (rund +30 %); reicht bei jedem fünften Seed.

### F11 (S, nachgestellt): Späte Fotos einer angelegten Reise kommen ins selbe Album

- **Regel:** Kommen zu einer Reise, deren Album schon angelegt ist, Fotos dazu (eines vor dem ersten Foto, eines mittendrin,
  eines danach), bleibt es eine Reise mit derselben Kennung und demselben Namen; Albumist schlägt vor, das Album zu
  ergänzen, und legt kein zweites an.
- **Was verglichen wird:** genau ein Reise-Vorschlag hält alte und neue Fotos; `id` und `title` wie vorher; empfohlene
  Entscheidung `.extendExisting(Album der Reise)`; Zahl der Alben nach dem Anwenden gleich; die drei Fotos im Album.
- **Beleg:** `TripIdentity.swift` (Zweck: „a new id would bring a deleted trip album back“). Heutige App: auf 60 Seeds
  erfüllt (nachgestellt). Mehrkosten: eine Analyse und ein Plan (rund +35 %); reicht bei jedem fünften Seed.

### F12 (S, nachgestellt bis auf den letzten Punkt): Namen, Ordner und Angaben passen zu den Fotos

- **Regel:** (a) Im selben Ordner heißen keine zwei Vorschläge gleich. (b) Jede Reise liegt in „Reisen › Land“ (E30-23).
  (c) Ein Städte-Album gibt es nur bei mindestens zwei Besuchen, nie für den Wohnort (DECISIONS Zeilen 141 und 100).
  (d) Der Zeitraum eines Vorschlags ist genau die Spanne seiner Fotos, das Titelbild ist eines seiner Fotos, die Zahl im
  Grund-Text ist die Zahl seiner Fotos. (e) Fotos ohne Ort (nur „vielleicht“) gehören zu höchstens einer Reise und sind nie
  Bildschirmfotos (Regel 2 prüft heute nur die sicheren Fotos).
- **Beleg:** `ProposalEngine.swift:334` (gleiche Namen), `:265` (Ordner), `TripDetector.swift:233` (Fotos ohne Ort).
  Heutige App: (a) bis (d) auf 60 Seeds erfüllt (nachgestellt), (e) nur gelesen. Mehrkosten unter 1 %.
- **Einschränkung:** Der Test-Geocoder nennt jeden Ort nach dem nächsten von vier festen Orten (siehe G3); bis das behoben
  ist, prüft (c) Besuche über die Koordinaten der Wahrheit, nicht über den Namen.

## Generator-Lücken (G)

Gemeint ist der heutige Swift-Generator (`RandomLibraryTests.library(seed:)`); wo der neue Python-Generator A141 r3 die
Lücke schon schließt, steht es dabei. Jede Lücke nennt die Regel, die erst mit ihr scharf wird.

- **G1 (hoch): Orte ohne Namen und der Test-Geocoder.** Der Test-Geocoder (`Fakes.swift:16–31`) antwortet auf jede
  Koordinate mit dem nächsten von vier festen Orten; eine Reise in eine andere Stadt desselben Landes trägt so den Namen
  des nächsten Festorts, zwei Reisen in verschiedene Städte gelten als „dieselbe Stadt“. Orte ohne jede Antwort (offenes
  Wasser, kleine Inseln, Küstensaum) kommen nie vor. Folgen: Namens-Regeln prüfen Kunstnamen; F1 ist so unerreichbar.
  Nötig: je Ziel ein eigener ausgedachter Name, dazu Ziele ohne Antwort, und derselbe namenlose Ort dreimal im Jahr.
  (A141: Die Referenz nennt den „Testgeocoder-Alias“ schon als Störung; im Swift-Port mit beheben.)
- **G2 (mittel): Keine Reisezeit.** Der Generator setzt eine Reise 15 Stunden nach einem Heimfoto auf einen anderen
  Kontinent (Seed 22). Die App hält das Heimfoto dann zu Recht für zugeschickt und führt zwei Reisen zusammen; die
  „Wahrheit“ des Generators ist hier nicht möglich. Nötig: Zwischen zwei Orten mindestens die Reisezeit
  (`TripDetector.minimumTravelTime`) plus Luft. Bei A141 r3 bitte dieselbe Prüfung in `verify_r3.py` (nicht geprüft).
- **G3 (hoch): Alles liegt am selben Punkt.** Alltagsfotos liegen auf 60 m genau am Zuhause, Reisefotos auf 60 m genau am
  Ziel. Es fehlen: Alltag im Umkreis (Arbeit 20 bis 60 km weg, Ausflüge an der 30-km-Grenze der Erkennung, Tagesausflüge
  bis 150 km), Reisen mit mehreren Orten (Rundreise, Tagesausflug vom Urlaubsort, Fotos unterwegs am Flughafen), Reisen
  über Ländergrenzen (Ordner des Landes mit den meisten Fotos), Tagesausflüge (heute immer 2 bis 9 Tage), Reisen über
  9 Tage, fotofreie Tage mitten in der Reise, Fotos von zu Hause während einer Reise (geteilte Mediathek, zugeschickte
  Bilder; DECISIONS Zeile 67). A141 deckt Pendeln und Wochenendbesuche ab, Rundreisen und Fotos von zu Hause während
  der Reise nach der Spezifikation nicht.
- **G4 (hoch): Nur ein Jahr oder ein Zuhause.** Heute: ein Zuhause für immer, Reisen nur 2024/2025. A141 r3: Umzug,
  Auslandssemester, Ferienhaus, aber nur das Kalenderjahr 2024. Damit sind alle Regeln mit 365 Tagen nur am Rand
  erreichbar: Routine binnen eines Jahres (E30-50: „drei Wochenenden über acht Jahre sind drei Reisen“), die Frage ab vier
  Aufenthalten im 365-Tage-Fenster (E30-58 R1), „länger als ein Jahr weg ist ein Umzug“ (`HabitualArea.maximumSojourn`),
  Reisen über den Jahreswechsel (Name und Jahr). Nötig: Mediatheken über 3 bis 10 Jahre.
- **G5 (hoch): Kein Nutzer.** Nie eine Antwort auf „Bist du hier öfter?“ (Ja, Nein, zurückgenommen: E30-59), nie ein selbst
  gesetztes Zuhause, nie geteilte oder zusammengelegte Reisen („Reise anpassen“), nie abgelehnte Vorschläge, ignorierte
  oder ausgeschlossene Fotos, nie ein von Albumist angelegtes Album in Fotos umbenannt, geleert oder gelöscht, nie andere
  Einstellungen (Länder-Alben an, Städte aus, Tagesausflüge aus, Sprache Englisch, andere Bereiche für den Ring).
  Regeln dazu: Eine Entscheidung überlebt jede weitere Analyse; „Nein, das sind Reisen“ lässt keine Reise verschwinden
  (Z219, Z224, Z226); ein abgelehnter Vorschlag kommt nicht wieder; ein ignoriertes Foto steht in keinem Vorschlag und
  nicht im Ring. A141 führt Antworten und Ignorieren in der Wahrheit; der Swift-Lauf muss sie auch einspielen.
- **G6 (mittel): Alben des Nutzers sind immer harmlos.** Nur „Mein Album i“ mit zufälligen Fotos. Es fehlen: ein Album,
  das genau eine Reise schon enthält (schon von Hand sortiert), ein Album mit dem Namen eines Vorschlags, ein Ordner
  „Reisen“ oder mit einem Ländernamen, Alben in Ordnern, leere Alben, sehr große Alben. Regeln dazu: F6 (nichts am Album
  des Nutzers ändern außer Hinzufügen nach Vorschau), kein zweites Album gleichen Namens im selben Ordner.
- **G7 (mittel): Nur saubere Fotos.** Es fehlen: Fotos ohne Datum, mit Datum 1970 oder in der Zukunft, Ort (0, 0),
  doppelte Fotos, Serien, Videos, Live Photos, Bildschirmfotos mit Ort, Nachtfotos (0 bis 6 Uhr), Zuhause auf der
  Südhalbkugel, an der Datumsgrenze, an einer Landesgrenze (30-km-Umkreis reicht ins Nachbarland), auf einer Insel.
  A141 r3 deckt Serien, Videos, Live Photos, Nacht, fehlende Zeit, Datumsgrenze und Südhalbkugel ab.
- **G8 (mittel): Größe.** Nie leer, nie unter rund 260 Fotos, nie über rund 6.000 (Prüfliste: über 3.000 und 10.000),
  nie nur Reisefotos (Ort nur auf Reisen), nie ganz ohne Ort, nie nur Bildschirmfotos. A141 Persona 8 geht bis 50.000.
- **G9 (mittel): Ablauf.** Immer ein Lauf ohne Störung. Es fehlen je Seed: Pause und Weiter, Neustart mit gespeichertem
  Stand, begrenzter Zugriff, Fotos in beliebiger Reihenfolge, Fehler beim Schreiben (für Anlegen und Rückgängig gibt es
  `UndoCampaignTests` und `SeededFaultTests`, für die Analyse nicht). Regel dazu: F9.

## Fragen an Fuchs (P)

- **P1 (zu F1): Drei kurze Besuche an einem Ort, den die Karte nicht kennt.**
  Einfache Frage: „Du warst dreimal im Jahr für einen Tag an einem Ort ohne Namen auf der Karte (zum Beispiel auf dem
  Wasser oder auf einer kleinen Insel). Heute bekommst du dafür gar keinen Vorschlag. Was soll Albumist tun?“
  Möglichkeiten: (a) drei einzelne Reisen vorschlagen, wie bei einem einzelnen Besuch („Unbekannter Aufnahmeort, 8. März
  2025“); (b) ein gemeinsames Album, das du selbst benennst. **Empfehlung: (a)**, weil es heute schon so für einen
  einzelnen Besuch gilt und nichts Neues braucht. Die Regel „keine Reise verschwindet“ (F1) selbst ist S und wird gebaut.
- **P2 (zu F4): Zwei weit entfernte Ziele kurz nacheinander, ohne Foto von zu Hause dazwischen.**
  Einfache Frage: „Du bist zwei Tage in einer Stadt, machst zwei Tage kein Foto und bist dann sechs Tage in einem ganz
  anderen Land. Ist das für dich eine Reise (ein Album mit beiden Ländern im Namen) oder sind es zwei?“
  Heute: eine Reise, solange höchstens drei Tage ohne Foto dazwischen liegen und nichts zeigt, dass du zu Hause warst.
  **Empfehlung: so lassen** (ohne Beleg nicht trennen; trennen kannst du selbst unter „Reise anpassen“). Mit der Antwort
  wird die Regel „genau eine geplante Reise je Vorschlag“ prüfbar; heute bleiben diese Fälle unbestimmt (bei A141:
  45.202 Übergänge ohne Heimkehr-Beleg in 130.000 Seeds).
- **P3 (zu F2): Darf die Lage von Mitternacht eine Reise kurz oder lang machen?**
  Einfache Frage: „Ein Wochenende mit Fotos bis kurz nach Mitternacht zählt als vier statt drei Tage und ist dann keine
  ‚kurze Reise‘ mehr. Soll die Nacht zum Vortag zählen (wie heute schon bei Fotos vor 4 Uhr am letzten Tag)?“
  **Empfehlung: ja, überall dieselbe 4-Uhr-Regel.** Nur nötig, falls F2 solche Grenzfälle findet; auf 407 Seeds trat keiner auf.

### F13 (S, nachgestellt): Die Welt gedreht oder gespiegelt, eine Reise weniger, mehr Fotos zu Hause, jedes Foto doppelt

- **Regel:** Die Kern-Erkennung findet dieselben Reisen, wenn (a) alle Orte am Äquator oder am Nullmeridian gespiegelt
  oder um 170° bzw. 95° gedreht werden (alle Abstände bleiben gleich; das Zuhause liegt dann auf der Südhalbkugel, in
  Amerika oder genau auf der Datumsgrenze); (b) eine geplante Reise ganz entfernt wird (die anderen bleiben, wie sie
  sind); (c) an jedem Tag ohne Foto ein Foto von zu Hause dazukommt (kein Reisefoto fällt aus den Reisen, kein
  Alltagsfoto kommt hinein); (d) jedes Foto doppelt vorkommt (jede Reise enthält beide Kopien).
- **Was verglichen wird:** die Mengen der Reise-Mitglieder der Kern-Erkennung, je Variante gegen die Grundfassung.
- **Beleg (nachgestellt, 507 Seeds, 55 s für alle sieben Varianten):** heute überall erfüllt, auch über die Datumsgrenze.
  Die Regel kostet je Variante rund 16 ms und deckt Südhalbkugel, Amerika und Datumsgrenze ab, ohne dass der Generator
  sie können muss. (b) und (c) zielen auf die Familie Z223/Z228: Dort hängt es am Anteil der Fototage, ob das Zuhause
  gewohnt ist; mit Zuhause „nur in Abschnitten fotografiert“ (G10) werden sie scharf.
- **Wie testen:** Swift-Kerntest auf Linux; je Seed eine Drehung oder Spiegelung und eine der Varianten (b) bis (d), vom
  Seed gewählt: rund +0,03 s je Seed (+9 %).

### F14 (S, nachgestellt): Eine Entscheidung überlebt „Analyse neu aufbauen“

- **Regel:** Eine Reise, zu der der Nutzer „Nein“ gesagt hat, bleibt nach „Analyse neu aufbauen“ weg, auch wenn ihre
  Kennung aus einem früheren Stand der Mediathek stammt.
- **Beleg (nachgestellt, 40 Seeds):** Kommen Fotos in beliebiger Reihenfolge an, haben in 22 von 40 Seeds Reisen eine
  andere Kennung als nach einer frischen Analyse (gewollt, `TripIdentity`). Die Ablehnung hängt an der Kennung
  (`ManagedAlbumTracker.swift:268`). Nach `resetAnalysis` blieb die abgelehnte Reise in 22 von 22 Fällen weg (die
  Kennungen liegen unter `user.tripIdentities` und überleben). Heutige App: erfüllt.
- **Nicht geprüft:** Was mit solchen Entscheidungen auf einem neuen iPhone geschieht (andere Foto-Kennungen; die
  Sicherung bringt `user.tripIdentities` mit, `SafetyBackup.swift:237`). Mein Kurzversuch „nur die Entscheidungen in eine
  leere Datenbank“ brachte die abgelehnte Reise in 22 von 22 Fällen zurück; das bildet die echte Sicherung aber nicht
  nach und ist deshalb **kein Befund**, nur eine offene Frage für den Bau-Strang.

## G10 (Nachtrag zu den Generator-Lücken)

- **G10 (hoch): Das Zuhause wird immer gleichmäßig fotografiert** (alle 1 bis 4 Tage, gleich viele Fotos, 18 Uhr). Es
  fehlen: Zuhause nur in Abschnitten (drei Tage im Dezember, drei im Juli: Z228), wochenlang kein Foto zu Hause, viele
  Urlaube bei seltenem Zuhause (Z223: jeden 14. bis 30. Tag), ein Urlaubsort mit mehr Fototagen als das Zuhause (Z218).
  Genau dort lagen fast alle Befunde der letzten Tage; DECISIONS Zeile 170 sagt selbst, dass die Zufallsmediatheken
  diese Regel nie erreichen. Dazu fehlen in beiden Generatoren die Nacht der Zeitumstellung (Z190; A141 spart sie
  ausdrücklich aus) und Orte im Grenzsaum oder in strittigen Gebieten (Z229, Z249).

## Bekannte Befunde gegen die Regeln

| Befund | Hätte eine Regel ihn früh gefangen? |
|---|---|
| Z190 (Zeitumstellung) | Nein: Kein Generator erzeugt die Umstellungsnacht (G10). Mit ihr: F2. |
| Z193 (Reisen an denselben Ort fehlen) | Ja, Regel 3 fand ihn; F1 hätte ihn auch ohne Wahrheit gefunden. |
| Z207, Z218, Z219, Z223, Z224, Z226 | Nein: brauchen seltenes Zuhause, viele Urlaube am selben Ort und Antworten des Nutzers (G5, G10). Dann F3 und die Regel „Nein lässt keine Reise verschwinden“. |
| Z228 (drei Kurzbesuche verschwinden) | Mit G10: F3 (Fotos des Besuchsorts gelten als zu Hause) und Regel 3. |
| Z229 (zweiter Lauf anders) | Ja, Regel 4 fand ihn; F5 und F7 hätten Name und Platzhalter gleich mit gezeigt; F10 (Reihenfolge) trifft dieselbe Ursache. |
| Z231 (zwei Reisen fehlen) | Regel 3 fand ihn ohne Grund; **F2 und F3 zeigen die Ursache** (nachgestellt). |
| Z232 (R1, R2) | Über die Referenz (Vertrag v2), nicht über eine Zufallsregel. |
| Z245 (Zahlen passen nicht) | F8 (f), Anzeige selbst nur am Bildschirm. |
| Z249 (Zwischenspeicher der Ortsabfrage) | Nein: braucht Grenzsaum und strittige Gebiete (G10), dann F10. |
| Z250 (nur Kennungen verglichen) | F5. |

## Kosten (gemessen in meiner Kopie, ein Prozess)

- Heute: 66 Seeds in 24,7 s, also rund 0,37 s je Seed.
- Eine Kern-Erkennung allein: rund 0,016 s (607 Seeds in 10 s). Eine ganze Analyse: rund 0,16 s.
- **Billiges Paket (zusammen rund +15 %):** F1, F3, F4, F5, F7, F8 (Zählungen), F12 als reine Prüfungen auf vorhandenen
  Ergebnissen; F2 mit einer Verschiebung und F13 mit zwei Varianten je Seed.
- **Teure Regeln (je rund +45 % wegen einer weiteren Analyse):** F6 (Analyse nach Rückgängig), F9 (vier Varianten), F10,
  F11. Vorschlag: je Seed genau eine davon, vom Seed gewählt; dann rund +45 % statt +300 %.
- Alle Zusatzprüfungen aus F4 bis F8 auf einmal: 60 Seeds in 47,5 s (0,79 s je Seed, rund das Doppelte von heute).

## Korrekturen zu oben (angehängt, nichts überschrieben)

- **F1:** Die Zeile mit dem Überspringen der Routinebesuche ist `ProposalEngine.swift:315` (nicht 314); der bekannte Fall
  steht in `LibraryStatus.swift:14` und `:22`.
- **F2:** „Uhr des Zuhauses“ meint Mitteleuropa (UTC+1/+2); welche der fünf Heimatstädte Seed 188395 hat, habe
  ich nicht nachgesehen. Nachtrag: weitere 1.500 Seeds (1001 bis 2500) mit neun Verschiebungen in 182 s: kein weiterer
  Treffer. Zusammen 1.907 Seeds, ein Treffer (188395).
- **F6:** Die Angabe „rund 30 s für 60 Seeds“ war geschätzt; gemessen siehe „Kosten“.
- **F9:** (b) „beliebige Reihenfolge“ ist nachgestellt (40 Seeds): Mitglieder, Namen, Ordner und Platzhalter gleich; die
  Kennungen unterscheiden sich in 22 von 40 Seeds (gewollt, siehe F14). Der Vergleich darf also nie über Kennungen laufen.
- **P3 ziehe ich zurück:** Es gibt keinen Fall dazu; die 4-Uhr-Regel gilt für den letzten Tag schon
  (`TripDetector.classify`). Bitte nicht an Fuchs geben.
- **Probe-Dateien:** liegen neben diesem Bericht als `FableA148ProbeTests.swift.txt` (Engine) und
  `FableA148CoreProbeTests.swift.txt` (Kern), nicht am Ende dieser Datei.

## Nicht geprüft (Runde 1)

- `TripDetector.swift` ab Zeile 860 (lange Aufenthalte, kurze Aufenthalte weg, Weiterziehen), `Home.swift`,
  `RecurringPlaces.swift`, `TripWorkshop.swift`, `TripTimeline.swift`, `TripMaking.swift`: nicht gelesen. Regeln zu
  „Reise anpassen“ (teilen, zusammenlegen, zurück auf automatisch) und zur Frage „Bist du hier öfter?“ fehlen deshalb.
- Liste „Sortiert“ gegen den Ring (F8 f), Belege nach dem Anlegen (Zahlen der Quittung), Zähler der Gratis-Alben.
- Python-Seite: `properties.py`, `FORMAT.md` und `MUTANTENPLAN.md` gelesen; `contract_v2.py`, `shrink.py`, die Tests und
  der Generator A141 r3 nicht ausgeführt und nicht gelesen (nur die Spezifikation). Kein Mutant gebaut.
- Echte Zeitzonen und Uhrzeiten (kommen mit dem Swift-Port von A141), Mediatheken über 6.000 Fotos, leere Mediathek.
- `docs/KNOWN_LIMITATIONS.md` nicht gelesen; `docs/DECISIONS.md` nur die genannten Zeilen.

## Nachtrag zu F1 (05:12)

Die Regel F1 läuft auch durch die ganze Analyse: Die Reisen der Analyse stehen im Speicher unter `analysis.trips`
(`store.value([Trip].self, forKey: "analysis.trips")`). Probe `everyTripOfTheAnalysisHasAnAlbum`: 207 Seeds (1 bis 200 und
die bekannten Seeds) in 58 s, kein Verstoß. Der heutige Generator erreicht den Fall aus F1 also nicht (G1); der Kerntest
`fableRoutineVisitsToAPlaceWithoutAName` zeigt ihn. Sobald Serien zählen (Z232), muss die Regel die Aufnahmen wie die App
zählen (`LibraryProfile.shots`), nicht die Dateien.

## Abschluss Runde 1

Ende 16.12.2026 05:13 MEZ, Dauer rund 41 Minuten. 14 Funde F (davon 11 S, 3 K), 10 Generator-Lücken G, 2 Fragen P
(P3 zurückgezogen). Verstöße der heutigen App: F1 (namenloser Ort, dreimal im Jahr: kein Vorschlag) und F2/F3 an Seed
188395 (Z231, schon bekannt; neu ist der Beleg zur Ursache). Sonst hielt die App jede geprüfte Regel.
