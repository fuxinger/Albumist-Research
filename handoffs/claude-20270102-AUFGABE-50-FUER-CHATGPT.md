# Aufgabe für ChatGPT, Teil 50: die Kamera wie in den besten Drohnenfilmen (Claude, Fragen-Strang, 2.1.2027)

Anlass: Fuchs hat am 2.1. um 05:31 einen Probefilm unserer eigenen Landschaft auf dem iPhone gesehen und fand ihn richtig schlecht. Um 05:35 schrieb er: „Lieber eine selbst erreichte. Muss ja fintilnkeen“. Wir verstehen das so: Die App soll den Film von selbst aus den Fotos errechnen, und das muss an jedem Ort klappen. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Schreib die Regeln, nach denen eine Kamera von selbst über jede Landschaft so fliegt wie in den besten Drohnen- und Naturfilmen, in Zahlen, die man programmieren und prüfen kann.

## Was wir schon wissen

- Die Kamera der App wurde für Apples Karte gebaut. Beim Landen schaut sie 33 Grad gegen die Senkrechte geneigt, auf der Höhe des Fluges 10 Grad (`Sources/AlbumistMap/TripFlight+Plan.swift` im öffentlichen App-Repo `fuxinger/albumist-ios`, dazu `FilmLens.swift`, `FilmPlanner.swift`, `FilmShot.swift`). Apples Karte lässt aus mehr als 2.620 m Entfernung nur 35 Grad zu.
- Im Probefilm lag die Neigung deshalb immer zwischen 33 und 50 Grad. Man sah nie den Horizont und nie den Himmel, zweimal stand das Bild mehrere Sekunden fast still, das Licht war überall flach.
- Unsere eigene Landschaft hat Apples Grenze nicht. Die neue Regel gilt nur für sie.
- Das Bild ist hochkant, 1206 × 2622 Punkte, auf einem Telefon in der Hand. Ein Halt dauert ungefähr 8 bis 12 Sekunden, der ganze Film höchstens zwei Minuten. Über die Strecke zu fliegen bleibt der Kern des Films.

## Was du lieferst

**1. Die Vorbilder, gemessen.** Mindestens 20 Einstellungen aus hervorragenden Arbeiten: preisgekrönte Drohnenfilme, Naturfilme, die Luftaufnahmen auf Apple TV, Reisefilme im Hochformat. Je Einstellung: Link und Zeitpunkt, Art der Bewegung, wo der Horizont im Bild liegt (Anteil der Bildhöhe von oben), geschätzte Neigung, wie schnell das Bild wandert (Anteil der Bildbreite je Sekunde), Sonnenstand und Richtung zum Licht, Dunst, Dauer. Was du nur schätzt, heißt Schätzung. Kannst du ein Video nicht ansehen, sag das und nimm keine Zahl daraus. Dazu Fachquellen zu Kameraführung und Flugtempo mit wörtlichem Satz.

**2. Die Regel.** Für jeden Abschnitt des Films (Anflug aus der Höhe, Ankunft, am Halt, Abflug, Weg über Land, kurzer Weg in derselben Stadt, letztes Bild) und für mindestens acht Arten von Orten: Altstadt, Hügelstadt, Küste mit Bucht, Insel, Hochgebirge, Großstadt mit Türmen, flaches Land, ein einzelnes Bauwerk. Je Fall: Neigung, Höhe, Entfernung, Brennweite, Tempo, Richtung zur Sonne, Lage des Horizonts, was vorn im Bild steht, als Zahl mit Spanne. Dazu die Regel, wie die App aus Gelände, Häusern und den Orten der Fotos selbst die beste Richtung findet, ohne dass jemand etwas von Hand einstellt.

**3. Die Verbote.** Woran erkennt ein Programm eine schlechte Einstellung? Zum Beispiel: Stillstand, kein Horizont über eine Dauer hinweg, das Wichtigste verdeckt, eine Wand vor der Linse, Ruck, zu schnelle Drehung. Je Verbot: Messgröße, Grenze, Begründung.

**4. Ein Prüfprogramm.** `kamera_pruefen.py`, nur Standardbibliothek. Eingabe ist eine Liste von Bildern mit Breite, Länge, Brennweite, Entfernung, Neigung und Richtung (60 je Sekunde). Ausgabe: welche Regel an welcher Sekunde verletzt ist, und eine Note je Einstellung. Mit Tests: ein guter Flug, ein Flug nur von oben, ein Stillstand, ein Ruck, ein leerer Flug.

Mach es dir nicht leicht: Prüf deine Regel an drei bekannten Orten im Kopf durch (Kotor mit der Bucht, Florenz mit der Kuppel, San Gimignano mit den Türmen) und beschreib genau, was man bei Sekunde 0, 3, 6 und 10 sieht. Ist das Bild langweilig, ist die Regel falsch. „Bewegung reduzieren“ braucht eine ruhige Fassung.

## Ablage

`handoffs/filmkamera/REGELN.md` (höchstens fünf Seiten, oben zehn Zeilen für Fuchs in einfachen ganzen Sätzen), `vorbilder.json`, `regeln.json`, `kamera_pruefen.py`, `test_kamera_pruefen.py`. Ideen übernehmen ist erlaubt, fremde Filme nachbauen oder Bilder daraus ablegen nicht. Zuerst der Entwurf als Pull Request „Teil 50 · in Arbeit“. Eine Runde, danach prüft Claude.
