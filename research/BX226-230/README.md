# BX226–230 – Fotointelligenz: Teilcheckpoint
Stand 2026-12-09. Vorheriger Master BX225 geprüft (43/43), historischer Pin 6b3646546a98bddc542591f2c8f9427b814389b4 (1220/1220). Vorarbeiten BX04, BX38, BX43–50, BX61–65 und BX216–220 berücksichtigt; keine Wiederholung als neue Evidenz. Die Vision-Baseline klassifiziert lokale Vorschauen und berechnet optional Ästhetik; im gelesenen historischen VisionAnalyzer wird kein FeaturePrint zurückgegeben (bereits BX61 dokumentiert). Native Ausführung nicht verfügbar. Die ältere App-Reise-/Foto-Intelligenz ist nicht als beste Technologie bestätigt.

- [Modelle und Quellen](MODELS.md)
- [Benchmarkvertrag](BENCHMARK.md)
- [Vorregistrierter Versuch](PREREG.md)
- [Ergebnisse und Gegenprobe](RESULTS.md)
- [Reproduktionscode](probe.py), [unabhängige Metrikprüfung](crosscheck.py), [168 Entscheidungszeilen](decisions.csv)

**Status: Teilcheckpoint, keine abgeschlossene Modellselektion.** Die 53-Pakete-Roadmap und alle ursprünglichen Mandate/Owner-Freigaben bleiben gültig. BX231–235 offen; BX236–240 hat vorgezogenen Teilversuch BX229, nicht doppelt zählen. Vollständige 840 Paarwert-Zeilen, Modellkoeffizienten, Eingabehashes und Logs sind in BX230 Masterarchiv / BX229/results.json (SHA256 8fd2a5b9daa5299f4e4e64874cf219b8cc0097c4c9ebcfd449a38b704ab8ba8f) und BX230/crosscheck.json enthalten. Keine Daten oder Gewichte aus privaten Bibliotheken hochgeladen. Kein App-Repo-Write, keine neue CI, keine zusätzliche kostenpflichtige Inferenz. Historischer BX145-Hashkonflikt offen.

Reproduktion lokal mit Python 3.13.5, OpenCV 4.13.0, sklearn 1.8.0, skimage 0.26.0, NumPy 2.3.5 und Pillow 12.3.0:
```sh
python probe.py results_repro.json
python crosscheck.py results_repro.json crosscheck_repro.json
```
Lokale Eingabebild-Hashes vor Vergleich mit dem archivierten Manifest abgleichen. Laufzeit nicht als iPhone-Messung interpretieren. Die drei reproduzierbaren Arbeitsdateien (Code/Code/CSV) sind per Git-Blob-ID byteidentisch gegen die lokalen Originale geprüft. Die erste, an JSON-Serialisierung gescheiterte Ausführung bleibt im Master archiviert.

Ergänzung: [Kompakte Evidenzablage](evidence/README.md) mit Original-Prüfmanifest, Eingabe-Fingerabdrücken und Modellparametern. Keine neue Ausführung oder Abnahme.
