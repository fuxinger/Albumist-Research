# A227: echte Mediatheken als Test (Mac-Teil)

Auftrag: Fuchs 27.12.2026 (E30-163, E30-165). Hier liegt nur Werkzeug. Wer oder was auf den Bildern ist, woher sie kommen, Orte und Zeiten stehen
nirgends in diesem Repository: Der Auftrag für den Mac (`auftrag.enc`) und die Antworten (Artefakt `a227-<Stück>`) sind verschlüsselt, Bilder verlassen
den Mac nicht, und niemand sieht sie an.

- `a227-schloss.yml` macht einmal ein Schlüsselpaar für Aufträge (geheimer Teil nur im Zwischenspeicher von GitHub für diesen Zweig).
- `auftrag.json` nennt nur Stücknummern, wie viele Macs zugleich, das Schloss und das Ende (UTC). Eine Änderung startet `a227-mac.yml`.
- `laden.py` holt Byte-Bereiche aus einem Archiv und nennt die Bilder nur noch nach Nummern.
- `mac_antworten.swift` fragt Apples Bilderkennung dasselbe wie die App. `groesse.tsv`: 140 freie Bilder (Open Images) für den Vergleich der Bildgröße.
- `eigene.enc`: 120 selbst gezeichnete Sprüche, Grüße und erfundene Bildschirmfotos, verschlüsselt, weil in diesem Repository keine Bilder liegen sollen.
- Ergebnisse verschlüsselt mit `schluessel-oeffentlich.txt`; der geheime Teil liegt auf dem Projektlaufwerk.
- Tests: `python3 -m unittest` in diesem Ordner (ohne Netz).
