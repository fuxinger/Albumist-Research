# A139 · Datenlage für alle 23 Themen · 21.12.2026

**Priorität hat eine unabhängig beschriftete Vergleichsstichprobe.** Für r6 muss bei bestimmten Tests feststehen, dass ein Bild keines der 23 Themen zeigt. Selbst bei einer großzügigen Suche nach nur einem explizit verneinten Begriff pro Thema erreicht kein Bild mehr als vier Themen. Weitere positive Treffer allein schließen diese Lücke nicht.

[Protokoll r6](https://github.com/fuxinger/Albumist-Research/blob/45ed7ed6454ce89cf2f3ff079fe1987af1b82c47/research/a139/r6/contract.json) · [Daten und Prüfsummen](chatgpt-20261220-A139-A140.md) · [Auswertung](belege/chatgpt-20261221-A139-23-THEMEN.json) · [Skript](../research/a140/abgleich/panels.py)

## Was die vorhandenen Angaben belegen

Die sieben gepinnten Open-Images-Tabellen für Validation und Test wurden lokal geprüft. In Validation haben 8.315 IDs mindestens einen ausdrücklich verneinten Suchbegriff, höchstens für drei Themen. In Test sind es 24.880 IDs und höchstens vier Themen. Auch potenziell ungeeignete Bilder sind in dieser Obergrenze für die untersuchten Begriffe enthalten. Ein verneinter Begriff wie Rose bedeutet noch nicht, dass andere Blumen fehlen. Die Statistik gilt nur für die gewählte Zuordnung und die beiden Datenteile. Aus fehlenden Angaben folgt keine negative Klasse.

**Für die Planung** zunächst einen unabhängig annotierten Bestand mit vollständigen Mehrfachlabels, nachvollziehbarer Auswahl, Bildrechten und getrennter Zeitstichprobe prüfen. Für jeden Kandidaten alle 23 Themen als vorhanden, abwesend oder unbekannt führen. Ein unbekanntes Thema verhindert die Aufnahme in den vollständig negativen Teil. Harte Gegenbeispiele und repräsentative Alltagsbilder getrennt halten. Keine Schwelle oder App-Funktion ändern.

## Positive Kandidaten und Herkunft

| Thema | Direkte Suchbegriffe | Mit Zusatzbegriffen | Profil-URLs gesamt | Nur Validation | Nur Test |
|---|---:|---:|---:|---:|---:|
| animal.bird | 3500 | 3500 | 2320 | 88 | 599 |
| animal.cat | 1313 | 1313 | 1101 | 52 | 294 |
| animal.dog | 5450 | 5450 | 3338 | 190 | 1004 |
| animal.horse | 213 | 213 | 207 | 12 | 40 |
| animal.wildlife | 1401 | 1401 | 1166 | 44 | 269 |
| food.dish | 7084 | 7084 | 3335 | 128 | 741 |
| home.renovation | 382 | 382 | 358 | 13 | 71 |
| misc.architecture | 1059 | 1628 | 1452 | 61 | 332 |
| misc.art | 3540 | 3540 | 2723 | 115 | 747 |
| misc.landmark | 747 | 747 | 701 | 19 | 158 |
| nature.flower | 9601 | 9601 | 5257 | 276 | 1549 |
| nature.forest | 915 | 915 | 850 | 35 | 212 |
| nature.lake | 358 | 358 | 352 | 19 | 105 |
| nature.mountain | 2268 | 2268 | 1926 | 72 | 533 |
| nature.sea | 1057 | 1057 | 980 | 40 | 230 |
| nature.sunset | – | 162 | 160 | 9 | 51 |
| vehicle.airplane | 1625 | 1625 | 962 | 15 | 176 |
| vehicle.bicycle | 433 | 433 | 380 | 12 | 91 |
| vehicle.boat | 1649 | 1649 | 1314 | 42 | 298 |
| vehicle.car | 16825 | 16981 | 5148 | 238 | 1429 |
| vehicle.motorcycle | 255 | 255 | 244 | 16 | 62 |
| vehicle.train | 359 | 426 | 401 | 13 | 93 |
| work.construction | 126 | 198 | 187 | 8 | 31 |

**Lesart.** Die ersten zwei Spalten zählen verschiedene Bild-IDs aus beiden Anbieter-Teilen zusammen. Personenboxen und positive Personenlabels in den sechs bisherigen Klassen sind ausgefiltert. Bei Gerichten zusätzlich explizit negatives Food zurückgestellt. Mehrere Treffer im selben Thema zählen einmal. Die Zeilen dürfen nicht addiert werden.

Die Suchbegriffe aus [ContentClassifiers.swift](https://github.com/fuxinger/albumist-ios/blob/64edf883fa8dfefe1f29b909dee421df225c8c17/Sources/AlbumistCore/Analysis/ContentClassifiers.swift) stimmen im aktuellen App-Stand und im r6-Pin überein (Blob 702a01dc). Unterstriche als Leerzeichen behandeln, Großschreibung ignorieren. Der Strich bedeutet keine direkte Klassenzuordnung. Auch eine teilweise abgedeckte Begriffsliste kann Treffer liefern. Fehlende Begriffe sind im Beleg einzeln verzeichnet.

Die getrennte Zusatzrechnung verwendet Sunrise und Sunset, Bridge (structure), Paint brush, Crane (Machine), Sports car und Sport utility vehicle sowie Tram. Sie dient nur der Quellensuche. Sonnenaufgänge, Werkzeuge, Traktoren und ähnliche Treffer belegen keine eindeutigen Positivfälle für das zugehörige Albumthema.

Die letzten drei Spalten verwenden die erweiterte Rechnung. Profil-URLs werden über beide Teile vereinigt. Die letzten zwei Werte zählen Profile, die in der gesamten jeweils anderen Herkunftstabelle fehlen. Bei dieser strikten Trennung bleiben in Validation höchstens 276 Profile pro Thema. Bei einem Bild pro Profil würde kein Thema 300 Entwicklungsbilder erreichen. Eine neue Gruppierung müsste vor jeder Auswahl über alle Themen hinweg erfolgen. Profile sind keine verifizierten Identitäten oder unabhängigen Motivgruppen.

## Welche Quellen noch helfen können

Acht Themen liegen selbst mit Zusatzbegriffen unter 600 Kandidaten. Für Pferde, Seen, Sonnenuntergänge, Fahrräder und Züge gibt es größere frühere Commons-Rohbestände. Die Eignung ist offen. Bei [Renovierung](chatgpt-20261221-A139-WOHNBEZUG.md) und [Baustellen](chatgpt-20261221-A139-HERKUNFT.md) sprechen die bisherigen Serienbefunde für andere Quellen.

**Motorräder neu geprüft.** Vier vollständige [Commons-Listen](belege/chatgpt-20261221-A139-MOTORRAD.json) am 21.12. von 19:07:27 bis 19:07:40 UTC nacheinander abgefragt. Für Q34493 im Namensraum 6 bleiben nach Ausschluss von Q5 bei CC0 480 − 56 = 424 Seiten, bei CC BY 4.0 312 − 60 = 252 Seiten. Eine gemeinsame ID ergibt 675 verschiedene Seiten. Beide Q5-Teilmengen sind konsistent. Die Prüfsummen verwenden numerisch sortierte dezimale IDs mit je einem LF. Keine atomare Momentaufnahme und kein Nachweis von Personenfreiheit, Rechten oder Gruppenzahlen.

## Reproduktion

```bash
python3 -B research/a140/abgleich/panels.py "$OI"
python3 -BI -m unittest discover -s research/a140/abgleich
```

[Begriffe](../research/a140/abgleich/terms.json) für alle 23 primären Labels aus dem gepinnten App-Blob. Alle sieben CSV vor der Auswertung per SHA-256 abgeglichen. Separate lokale Pandas-Rechnung bestätigt 28 auswertbare Kombinationen aus Thema und Suchvariante je Teil, einschließlich der Profilzahlen und der maximalen negativen Themenabdeckung. Wiederholung bytegleich. 37/37 Tests im PR und 11/11 am r6-Stand bestanden. Gegenprüfung durch Claude und Integration offen. Keine Medien geladen, keine qualifizierten Gruppen bestätigt, kein Modelllauf oder Build.
