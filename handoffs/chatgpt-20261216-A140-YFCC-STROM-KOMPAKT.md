# A140-YFCC-STROM/r1 — kompakter Zwischenspeicher nach Gegenprüfung
16.12.2026 · Klasse A · Fuchs im Chat „Go“. Basis ursprünglicher Parser @2f694fd, Bericht @6bfa81e und [Claude-Gegenprüfung @cb0dc4f](https://github.com/fuxinger/Albumist-Research/blob/cb0dc4f381b6ca4c0a3306b4890e0c4b16029ff3/anfragen/offen/A140-YFCC-STROM-r1.md). **Kompakter Spool synthetisch geprüft; vollständige reale private Ausführung nicht freigegeben/gestartet.** Keine personenbezogenen Daten, keine Kosten.

## Lösung
- [compact.py @f73bc10](https://github.com/fuxinger/Albumist-Research/blob/f73bc10f2ed4c04fe5dbe29dedfca2e534665b2c/research/a140/yfcc-stream/compact.py), Blob 7405705fd4659130a60c74e212eedea93a62fe15, SHA256 73f0dc4ba1331b6bde84fe3beb5cbbacb0ffd2df7c4c5f5f0a8528f7c5e942ea.
- Ein Quelldurchlauf, kein seek der Quelle. Unveränderte r1-parse_page- und cleaned-Funktionen; lokal ausgeführter Präfix vor scan exakt 4838 Zeichen, FNV64 923e1395d98d37b8 gleich Git, SHA256 b00a6b8a04d3f0591670a7eecf634bb99e3c0c7011b84e5d54de7eefd09d22bf. r1 vollständig auf Elternzweig erhalten.
- 81 Byte je kompakte Zeile: 4 Seite, 32 vollständiger HMAC-SHA256 Nutzer, 20 unveränderte Event-HMAC-Bytes, 8 vorzeichenbehaftete Mikrosekunden der *naiven Kamera-Wandzeit* seit 1970 (kein erfundener UTC-Offset), 8+8 float64 lat/lon, 1 Genauigkeitscode. Anders als vorgeschlagene 8-Byte-Nutzer-ID/float32 kein Kürzen von Kennungen oder Koordinaten. Kein Klartext-Nutzer, keine Raw-Rowid, kein Titel, keine URL, kein Bild im Spool.
- 256 Nutzer-Buckets, fester 8-Byte-Seitenoffset-Index per mmap, kompakte Blattzähler, Kantenliste; Reachability von Root 2, Zyklus/mehrfache Eltern/fehlende Seite fail-closed. Nicht erreichbare Zeilen niemals als Ergebnis gezählt; möglicherweise vorhandene pseudonymisierte Kandidaten verbleiben in Buckets, durch Reachability-Bitmap beim Lesen gefiltert. Globale Event-ID-Eindeutigkeit über separate temporäre Hash-Buckets geprüft. Index/Kanten/Blattzähler/ID-Prüfbuckets nach Erfolg entfernt, Bitmap bleibt. Keine zusätzliche Quelle gelesen.
- Standard 8 GiB logisches Spool-Budget inklusive temporärer Prüfdateien; Überschreiten, fehlerhafter Hash, beschädigter Baum, Duplikat oder zu großer Bucket bricht ab und entfernt ausschließlich neu angelegtes eigenes Verzeichnis. 64 MiB pro Sortierbucket, maximal 100k Ereignisse je ausgegebenem Nutzer. Private Verzeichnis-/Dateimodi 0700/0600. Keine Garantie gegen physische Platte voll (FS-Overhead, Verschlüsselung, Quoten und andere Prozesse getrennt), kein Nachweis einer Verschlüsselung, kein sicherer Erase bei Crash/SIGKILL, keine automatische Wiederaufnahme eines Teilspools.
- iter_groups liefert nach vollständigem Scan Nutzergruppen sortiert nach Kamera-Wandzeit und Event-ID, mindestens 180 Tage Spannweite (exakte Mikrosekunden, nicht gerundetes julianday wie r1). Ein Bucket in RAM; Python-Sortierobjekte können mehr RAM beanspruchen als 64 MiB Rohdaten. Für echte Ausgabe noch a140-timeline/1-Writer mit atomarer privater Staging-/Ausgabequota und Integritätsprüfung des gesamten Spools, Offline-Gazetteer/Zone/Settings-Pins; bisheriger r1 timelines() ist SQLite-spezifisch und nicht auf neuen Spool anwendbar. Kein echter Gruppenexport. Echte Pseudonyme bleiben personenbezogen, kein öffentliches Artefakt oder Log.

## Lokal ausgeführt
[test_compact.py @ce830f8](https://github.com/fuxinger/Albumist-Research/blob/ce830f84ae09f4a8bb42b0b725ff8f7c44c00064/research/a140/yfcc-stream/test_compact.py), Blob 125773b048b8a404b368315642410ed018e42134, SHA256 4c586b5f4e54e26bb24facf38301929a6a073500bfcd9c4271d891e6695efc90. 6/6 in 0,523 s (Python 3.13.5): bitgenaue Koordinaten/negative Mikrosekunden, SQLite-Abfrageäquivalenz in vier Seitengrößen (500 Zeilen pro Größe, kurze Reads, keine seeks), Overflow/Freelist/kurze Nutzerhistorie, Hash/Trunkierung/Baumfehler/Spool-/Bucket-Budget, vorhandenes Verzeichnis unverändert, absichtliches globales Event-ID-Duplikat abgelehnt. Keine realen Quelldaten. 
[bench_compact.py @eb726e2](https://github.com/fuxinger/Albumist-Research/blob/eb726e2b90e64f9a48770fbbded4754082a09dc5/research/a140/yfcc-stream/bench_compact.py), Blob 943af8f837b6dc4b440e147d4c10e45e6b458956, SHA256 6e73701bef31cacc341c40360e5e09af08abf851c2fe3ffb223b406e37be4cf2. Alle drei Git-Blobs mit den lokal ausgeführten Dateien exakt verglichen.
| Test | Overflow-lastig (r1-Profil) | Dicht |
|---|---:|---:|
| Eingabebytes |1.107.798.016|135.578.624|
| Zeilen / nutzbar |65.536 / 16.384|262.144 / 262.144|
| Overflow ausgelassen |49.152|0|
| Zeit (s) |2,500|6,310|
| MB/s |443,19|21,49|
| RSS-Höchstwert (KiB, inkl. Fixture-Erzeugung) |109.320|102.284|
| verbleibender Spool inkl. Manifest (Bytes) |1.462.644|21.250.523|
| logischer temporärer Spitzenbedarf vor Manifest (Bytes) |11.135.746|29.395.283|
Vorige r1-Messung am selben synthetischen Profil: verbleibend 7.532.544 B, 3,820 s. Neuer verbleibender Spool 80,58% kleiner; **nicht** behaupten, dass der temporäre Spitzenbedarf um denselben Anteil sinkt (r1-Peak nicht gemessen). Im Overflow-lastigen Profil ist neuer Peak sogar größer als alter *verbleibender* Spool. Dicht ca. 81 B je Zeile verbleibend, 112 B je Zeile vor Manifest Peak. Keine reale YFCC-Laufzeitprognose aus diesen unterschiedlichen synthetischen Profilen. 
Rechnung bei angenommener 49 Mio. nutzbarer Zeilen (Claude-Stichprobe, nicht gemessene Gesamtmenge): 3,969 GB Zeilenspool + 0,008 GB Reachability; ca. 0,98 GB ID-Prüfbuckets und ca. 0,513 GB Seitenindex, bis ca. 0,64 GB Blattzähler und ca. 0,26 GB Kanten bei 65,64 GB/1024 B Seiten. Rund 6,4 GB logischer Spitzenbedarf unter vereinfachten Annahmen, plus etwaige nicht erreichbare Kandidaten/Manifest, FS-Overhead, Ausgabe, Verschlüsselung, andere Dateien. 8 GiB Cap stoppt statt Garantie des Erfolgs; Hash-Bucket-Verteilung und Nutzergrößen unbekannt. Kein globaler 65-GB-Download, keine Behauptung realer Gesamtlaufzeit. r1-Overflow-Skip bleibt; Claudes 2,8% aus einem 64-MiB-Ausschnitt ist lokal begrenzt, nicht globaler Verlustanteil.

## Reproduktion / nächste Abnahme
```sh
cd research/a140/yfcc-stream
python -W error::ResourceWarning -m unittest -v test_compact
python bench_compact.py overflow
python bench_compact.py dense
```
Bitte Claude: gezielte Prüfung des Speicherumbaus und der Reachability-/HMAC-/Limit-Logik. Vor realer Ausführung: private verschlüsselte Route und Speicherreserve/Outputbudget/Keyhandhabung/Crashbereinigung, unveränderlicher Quellenhash und Lizenz-/Schema-/Medientyp-Pins, gezielte Export-/Integrity-Kontrollen. Oracle nur Startguthaben, nie Upgrade; keine öffentlichen Runner-Artefakte. Die konkrete private Route erst abstimmen; kein Start durch diese Lieferung. A140-Zählung bei Claude/Work unverändert. Keine App-Änderung.
