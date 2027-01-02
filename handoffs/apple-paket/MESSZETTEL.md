# Teil 56 · Messzettel vom 02.01.2027

## Fuchs · höchstens fünf Minuten

Vorbereitetes Testgerät mit lokalem Testpaket, echter Filmseite, einer Probereise mit fünf Orten und eingeschalteter lokaler Messung. Der synthetische HTML-Text allein prüft nur die Dateiauswahl. Wenn die Vorbereitung fehlt, keinen Gerätewert eintragen.

| Zeit | Handgriff | Worauf achten |
|---|---|---|
| 0–1 min | Probereise öffnen und Bereitstellen antippen. | Bei fünf fertigen Orten weiter. Nach einer Minute ohne Abschluss „noch nicht geladen“ festhalten, nicht auf den Filmstart anrechnen. |
| 1–2 min | Florenz starten, zurück, dann Siena starten. | Erstes Landschaftsbild, kein Ladebild. |
| 2–3 min | Flugmodus an, WLAN aus. App schließen und neu öffnen. | Alle fünf Orte bleiben bereit. |
| 3–4 min | Dieselben Starts wiederholen, dann Kotor öffnen. | Kein Download, richtige Landschaft, jeweils höchstens 2 s. |
| 4–5 min | Probereise entfernen, Bestand prüfen, Funkzustand wiederherstellen. | Ohne weitere Reise kein Ortsordner mehr. Gemeinsame Datei bleibt. |

**Messung im Gerätebuild.** Mit eingebundenem Adapter und event-Hook entstehen lokale Signposts für OpenPack, ExtractionBegin/End, AreaCommitted, Released und FilmVerified. Der App-Strang muss zusätzlich direkt beim Tippen `PackProbe.mark("Tap")` und einmal nach dem ersten tatsächlich präsentierten Landschaftsbild `PackProbe.mark("FirstFrame")` setzen. Kein Ersatz durch HTML-Ende oder Seitenladen. Je Durchgang nur eine Wiedergabe. Bei Fehler statt FirstFrame eine feste Fehlermarke. In Instruments die Zeitdifferenzen, Spitzenverbrauch, freien Speicher vor/während/nach Freigabe und Zahl der vorhandenen Ortsordner erfassen. Keine Ortsnamen, Fotos oder Reisedaten protokollieren. Ersten Kaltstart gesondert bewerten. Prüflesen, belegter Actor, Start von WebKit, Decodierung und GPU bestimmen die Latenz. Geräteergebnis offen.

## Lokale Gegenmessung · Linux x86_64

Debian, Python 3, Swift 6.3 RELEASE im Sprachmodus 6 mit -O, libssl-dev, gcc/binutils. `bash test.sh` im Verzeichnis, rund 4 GB Platz vorsehen. Keine Apple-Dienste, keine echten Reisen, keine Übertragung. Das Skript vergleicht jeweils zwei Ausgaben einschließlich Listen byteweise, prüft die Zustände und misst je Größe einen eigenen Prozess per ru_maxrss × 1024. Die Zeit für sync enthält Prüfen, Herausschreiben und Freigabe im Testlader, keine Netzzeit. Offline bis zum Lesen der geprüften Startdatei, kein Bild.

| Variante | Bytes Paket | Zielorte | Peak RSS Bytes | sync s | Offline HTML ms |
|---|---:|---:|---:|---:|---:|
| Linux-Ersatzindex | 195.000.008 | 5/5 | 23.973.888 | 1,494 | 88,8 |
| Linux-Ersatzindex | 1.014.000.008 | 5/26 | 24.133.632 | 1,627 | 49,5 |
| App-Regal | 195.000.008 | 5/5 | 23.973.888 | 1,414 | 52,7 |
| App-Regal | 1.014.000.008 | 5/26 | 23.777.280 | 2,109 | 60,0 |

Zweiter Durchgang mit `bash test.sh -D ALBUMIST_OWNER <Archiv.swift> <Regal.swift> <Testtypen.swift>` und unveränderten OwnWorldArchive.swift und OwnWorldShelf.swift aus dem in PLAN.md genannten Stand. Nur die externen Typen für Reise, Draufsicht, genaue Enden, Landungen, Faden und Fotos waren lokale Testdoppel. Kein vollständiger App-Build. Je fünf Orte 195.000.682 Bytes inklusive Regalindizes plus 11.000.000 gemeinsame Bytes und kleine Kataloge. Keine Kopie des Gesamtpakets im Regal. Alle gemessenen Prozesse unter 50.000.000 Bytes. Kein universeller Grenzwert für andere Kataloggrößen, Geräte, Hintergrunddienste oder Datenträger-Caches.

**Nachweis.** Die SHA-256 der beiden synthetischen Pakete sind in Reihenfolge von klein nach groß

```text
584ab581666cf98d926d0b75305a4ddaa56e6baf56a73a9df9fd59f7d31ea2fa
b5f05e92be7365dab00f16699a876fbb52f7057da6e6b2dd4ca43fa5873da5bb
```

**Alle simulierten Fälle bestanden.** 0/1/300 Reisen (300 mit gemeinsamem Ort), unbekanntes Gebiet, gemeinsame Pakete und geänderte Auswahl beim Öffnen, paralleler Aufruf, Löschen, direkter zweiter Durchgang, offline davor, Verbindungsabbruch bei 60 %, offline danach, Sparmodus, Platzmangel, Sperre und Fehler beim Herausschreiben. Prozess ohne Aufräumen beendet und mit demselben Verzeichnis neu gestartet. Freigabefehler mit Wiederaufnahme vor dem nächsten Paket. Falsche Ausgabe, zu kurz, geändertes Byte, falsche Einzelprüfsumme, Pfadwechsel, fehlende und gleich groß beschädigte lokale Datei. Sperre, Neustart und Netz sind Modelle der Gerätezustände. Ein echter iPhone-Neustart, Speicherbereinigung durch iOS und echte Funkwechsel bleiben Gerätetests.
