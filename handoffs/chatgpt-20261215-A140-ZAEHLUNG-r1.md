# A140-ZAEHLUNG/r1 – Machbarkeit nach Bildthema

15.12.2026 · Metadatenzählung für alle 18 vorgegebenen Zeilen. Alle Q-IDs einschließlich Q5 und der Lizenzfilter wurden gegen [Wikidata](https://www.wikidata.org/w/api.php) geprüft. Keine Bilddateien abgerufen.

| App-Label | Q-ID | Open-Images-Klasse | Commons CC0 | Commons CC BY 4.0 | Q5-Treffer CC0 / BY | CC0 seit 01.09.2025 | OI Val positiv / ohne Personen-Box | OI Test positiv / ohne Personen-Box | 300/300/300 Screening |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| vehicle.car | Q1420 | Car | 4352 | 1968 | 189 / 87 | 2370 | 1074 / 890 | 7972 / 6600 | Kandidat |
| vehicle.bicycle | Q11442 | Bicycle | 667 | 544 | 20 / 5 | 70 | 248 / 84 | 833 / 340 | Kandidat |
| vehicle.airplane | Q197 | Airplane | 447 | 309 | 16 / 18 | 60 | 120 / 85 | 932 / 657 | knapp |
| vehicle.train | Q870 | Train | 1251 | 1249 | 12 / 4 | 192 | 54 / 43 | 282 / 229 | Kandidat |
| vehicle.boat | Q35872 | Boat | 3200 | 496 | 53 / 30 | 196 | 524 / 328 | 1726 / 1098 | Kandidat |
| animal.dog | Q144 | Dog | 5028 | 782 | 20 / 8 | 323 | 434 / 375 | 3452 / 2987 | Kandidat |
| animal.cat | Q146 | Cat | 3702 | 1471 | 1 / 0 | 240 | 107 / 103 | 732 / 702 | Kandidat |
| animal.bird | Q5113 | Bird | 6726 | 684 | 14 / 1 | 99 | 186 / 186 | 1702 / 1682 | Kandidat |
| animal.horse | Q726 | Horse | 5457 | 620 | 29 / 13 | 112 | 78 / 14 | 512 / 97 | Kandidat |
| food.dish | Q746549 | Food | 214 | 116 | 4 / 1 | 57 | 888 / 847 | 7388 / 7018 | Kandidat |
| food.drink | Q40050 | Drink | 101 | 71 | 31 / 17 | 9 | 262 / 209 | 1070 / 892 | Kandidat |
| nature.mountain | Q8502 | Mountain | 2157 | 1781 | 42 / 14 | 205 | 104 / 76 | 956 / 720 | Kandidat |
| nature.lake | Q23397 | Lake | 950 | 1097 | 10 / 6 | 242 | 19 / 16 | 98 / 77 | Kandidat |
| nature.sea | Q165 | Sea | 689 | 655 | 31 / 18 | 154 | 54 / 41 | 264 / 190 | Kandidat |
| nature.forest | Q4421 | Forest | 2246 | 2083 | 38 / 39 | 311 | 6 / 4 | 24 / 19 | Kandidat |
| nature.flower | Q506 | Flower | 12314 | 2349 | 53 / 16 | 376 | 1322 / 1298 | 5687 / 5501 | Kandidat |
| home.furniture | Q14745 | Furniture | 278 | 61 | 5 / 5 | 20 | 0 / 0 | 30 / 24 | nein im gemessenen Pool |
| home.garden | Q1107656 | Garden | 1582 | 396 | 9 / 6 | 101 | 0 / 0 | 0 / 0 | Kandidat |

**Einordnung.** „Kandidat“ bedeutet mindestens 900 Rohkandidaten in einer der beiden Quellen nach Abzug der dort jeweils sichtbaren Personenmarker. „Knapp“ bedeutet mindestens 600 bei optimistischer Addition. „Nein im gemessenen Pool“ bedeutet unter 600 bei dieser Addition. Gemeinsame Dateien und Motivserien können die Rohzahlen senken. Für keine Zeile sind 300 unabhängige Entwicklungs-, 300 unabhängige Test- und 300 unabhängige Negativ-Motivgruppen belegt. Negativ-Motivgruppen wurden hier nicht erhoben. Lebensmittel- und Getränkeklassen sind zudem breiter als die App-Labels; Beispiel „Food“ gegenüber zubereitetem Gericht. Fehlendes Q5 oder eine fehlende Box ist kein Beleg für Personenfreiheit. Neu auf Commons angelegt bedeutet auch nicht neu aufgenommen oder außerhalb des Vortrainings.

## Reproduktion

- Commons Action API: `action=query&list=search&srnamespace=6&srinfo=totalhits&srlimit=1&format=json`. Suchtext: `haswbstatement:P180=<Q-ID> filetype:bitmap haswbstatement:P275=<Lizenz-ID>`, mit Q6938433 beziehungsweise Q20007257. Für Personenschnittmenge `haswbstatement:P180=Q5` anhängen, für den Altersfilter `creationdate:>=2025-09-01` an CC0 anhängen. Datum ist die Anlage der Commons-Dateiseite und damit ein Näherungswert. Kontrolle für Auto/CC0: Zukunftsgrenze lieferte 0, Grenze 2000 den Grundwert. Nach HTTP 429 mit niedrigerer Parallelität vervollständigt. [Commons-Suchoperator](https://commons.wikimedia.org/wiki/Commons:Depicts/en) · [CirrusSearch](https://www.mediawiki.org/wiki/Help:CirrusSearch)
- Open Images: Klassenbezeichner aus der V7-Liste exakt abgeglichen. Je Split eindeutige `ImageID` mit `Confidence=1` für die Klasse zählen und Bilder mit mindestens einer Box für Person, Man, Woman, Boy, Girl oder Human face abziehen. Training nicht ausgewertet: V7-Labeldatei 2.735.816.020 Byte und V6-Trainingsboxen 2.258.447.590 Byte laut Range-Header. Der Auftrag erlaubt bei großen Boxdateien die Beschränkung auf Validation/Test. [Offizielle Downloadseite](https://storage.googleapis.com/openimages/web/download_v7.html) · [Boxabdeckung](https://storage.googleapis.com/openimages/web/factsfigures_v7.html)

| Open-Images-Eingabe | Bytes | SHA-256 |
|---|---:|---|
| [Klassen](https://storage.googleapis.com/openimages/v7/oidv7-class-descriptions.csv) | 501178 | `84a4373a0efb7fd6d93fe19b0e7ceb6c1b855c233d13b9b78a9a33655c9fdce3` |
| [Validation: Labels](https://storage.googleapis.com/openimages/v7/oidv7-val-annotations-human-imagelabels.csv) | 28392297 | `92ddbdfceb3626e044df5e89100b24f6c22a79c1888a4bddd00a6f231d86d56a` |
| [Validation: Boxen](https://storage.googleapis.com/openimages/v5/validation-annotations-bbox.csv) | 25105048 | `d8bbd59410af14835d7733165a7bb8a3f0213981b22dd5077b0b9f7878991ff2` |
| [Test: Labels](https://storage.googleapis.com/openimages/v7/oidv7-test-annotations-human-imagelabels.csv) | 93606939 | `917d3ca8c0a2e09d652fb3148e9264df6117bfcaccf425a60a29b23269487953` |
| [Test: Boxen](https://storage.googleapis.com/openimages/v5/test-annotations-bbox.csv) | 77484237 | `fe22e579b9453875601576859d14ef3304058165de139c66b725e599202bd7b1` |

**Vor dem Freeze:** Klassen wie Getränk sowie Möbel zuerst auf Lizenz, Personenfreiheit, Motivgruppen und brauchbare Negativgruppen prüfen. Für mengenstarke Klassen die Auswahl motivgruppenweise teilen und die 300/300/300-Grenze erst danach zusagen.
