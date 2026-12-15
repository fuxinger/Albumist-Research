# A126/A133 — Testdaten und adaptive Kapazität, 15.12.2026

Fuchs im ChatGPT-Chat: „Ja ok mach. Direkt“; ergänzend „Die Server Auslastung kannst du ja ungefähr schätzen. Darauf aufbauend legst du den Umfang fest“. Umsetzung der lokalen Klasse-A-Vorbereitung; keine neue externe Ausführung oder App-Änderung. A133-Freigabe, K0/r2-Gegenprüfung, Bau-Stopp und Kostenrahmen unverändert.

## Kapazitätsplanung (Schätzung, keine Live-Messung)
Vorhandene VM: 8 CPU-Kerne, 48 GB RAM; keine Vergrößerung vor K0. Ziel 75–85 % CPU über längere Kampagnen, zunächst 6 parallele Swift-Fälle, dann gemessener Vergleich 1/2/4/6; mindestens 1–2 Kerne, 8 GiB RAM und 15 GiB freie Platte für Steuerung/Reserve. 40 GB RAM ist ein Planungsbudget, keine harte Prozessgruppen-Isolation; vorhandene vier Bremsen und Wächter bleiben maßgeblich. Einzelne Massentests allein. K0 zuerst; keine neue Kampagne ohne konkrete Claude-Anfrage und geprüfte Startbedingungen.

| Kampagne | Umfang | Vorläufige Laufzeit |
|---|---:|---:|
| K2 | 30.000 neue Seeds, 30 disjunkte Blöcke à 1.000 | 90–150 min |
| K6 | 200.000 + 200.000 Fälle, 40 Blöcke mit je 5.000 + 5.000; erst nach PR #134 und neuem App-Pin | 40–120 min |
| K5 | 20k/100k Referenz, 200k, 400k nur nach bestandener 200k-Speichergrenze | 15–35 min |
Basis: Claude-Kampagnenplan @3042f24, x86-Messungen und frühere A133-Parallelprüfung. Zeiten ohne Installations-/Wartezeit; ARM-Leistung noch unbekannt. Nach K0 CPU, Wandzeit, Spitzen-RSS, Durchsatz je Fall, Platz und korrekten Seed-Nachweis vergleichen; danach Umfang im jeweils freigegebenen Kampagnenrahmen anpassen. Kein blindes Wiederholen; Abbruchregeln aus Kampagnenplan gelten. Weitere disjunkte Seedbereiche nur nach neuer konkreter Kampagnenanfrage im bestehenden A133-Rahmen. Neue App-Aufträge haben Vorrang, keine Dauerschleife oder neue Automation. Kein zusätzlicher Provider, keine Kosten.

## Testmedien tatsächlich lokal vorbereitet
Generator [generate.py](generate.py), Pillow 12.3.0, ausschließlich geometrische Grafiken und frei erfundener Text. Zwei lokale Erzeugungsläufe mit je 24 RGB-PNGs (960×720), 24/24 pro Lauf dekodiert, keine EXIF/XMP/Kommentar/ICC-Felder laut Pillow, 24 verschiedene SHA256, identische Manifestbytes. Sechs Inhaltsfamilien (Beleg, Ticket, medizinischer Testtext, Karte, Screenshot, textfreies Negativ), jeweils klar/7° gedreht/kontrastarm/unscharf. Manifest enthält Soll-Quelltext und Datei-SHA256; kein behaupteter OCR-/PhotoKit-/Vision-Befund. Reproduktion: python generate.py <neues Verzeichnis> mit vorhandener Pillow-Version; keine Netzabhängigkeit beim Erzeugen. Unterschiedliche Font-/Pillow-/Codec-Versionen können Bytes ändern. Bilder selbst nicht nochmals ins Repo kopiert; lokale Laufquittung und Generator gespeichert.

## Gemeinsamer Bestand
[film_inventory.json](film_inventory.json) referenziert exakt die vorhandenen 22 Filmfotos, App @07cfa17df6fdce7524d2f4817301207b960b1f10, Git-Blobs und dokumentierte Lizenz/Quelle, ohne erneuten Download. Keine erneute automatische Datenschutz-/Gesichtsprüfung, kein SHA256 aus Git-Blob abgeleitet: Status PENDING für neue Nutzung. 21 CC0, 1 als gemeinfrei dokumentiert. Bestehende Filmtests bleiben unberührt. Keine pauschale Aufnahme der historischen 31.902/14.344 Research-Kandidaten. Vor weiterem Einsatz je Datei Rechte/Datenschutz und Prüfsumme nachweisen. Keine manuellen Bild-/Filmsichtungen.

Nächster nativer Schritt bei Claude: nach Bau-Freigabe 24 neue Varianten mit bestehenden DemoLibrary- und Dokumenttests abgleichen; keine Doppelbeschaffung. Native Live-Photo-/HEIC-/HDR-/RAW-/Serien-/Panorama- und Clip-Generatoren auf Mac nach vorhandenen Freigaben; erst echte PhotoKit-/Vision-/AVFoundation-Abnahme. Realistische öffentliche Fotos nur wo Bildinhalt zählt. Keine neuen Workflowstarts oder App-Schreibvorgänge aus diesem Bericht.
