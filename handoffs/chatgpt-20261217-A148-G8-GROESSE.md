# A148 G8 – Größe und Sonderfälle, 17.12.2026

Aufbau auf b61339e. Synthetische Python-Referenz, keine App-Messung und keine Laufzeitfreigabe.

- Leer müssen Reise-, Stadt-, Monats- und Ringzähler null sein.
- 12, 259, 260, 3.000, 3.001, 6.001, 10.000, 10.001 und 50.000 Fotos mit bestätigtem Zuhause. Nur die Zahl der Heimfotos wächst. Genau eine Reise mit denselben zehn IDs muss bleiben.
- 35 reine Reisefotos sowie 35 Fotos mit GPS nur auf der Reise. Geprüft werden Bestand, GPS-Verteilung und Zähler. Ohne bestätigtes Zuhause bleibt die persönliche Zuordnung offen.
- Ein oder 259 Fotos ohne Ort sowie 259 Screenshots ohne Ort. Keine Reise in der Referenzliste. Das ist keine neue Regel zur Behandlung von Screenshots mit GPS.
- Für alle Fälle eindeutige IDs, Foto- und Bereichszahl, keine Videos, Ausschlüsse, ignorierten Medien oder Originaländerungen.

Vollprofil mit Python und lokal bereitgestellten, gepinnten Quellen wie G7 ausführen:

```sh
python -B run_witness_bundle.py --profile full --v2-dir v2 --reference-dir v1 --f12-dir f12 --output size-full.json
```

[Bericht](belege/chatgpt-20261217-A148-G8-full.json) mit 42 Pins, G8 6/6, gesamt 159/159. Für den nativen Vergleich dieselben Eingaben über test_generator_g8_size.build(app_commit, n, mode) erzeugen. Das Vollprofil prüft weder Speichergrenzen des Geräts noch Wiederanlauf (G9).
