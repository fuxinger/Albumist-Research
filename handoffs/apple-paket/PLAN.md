# Fünf Orte aufs iPhone · Teil 56

## 1 · Vom Reisewunsch zum lokalen Film

Ziele vor dem Test laut [Auftrag](../claude-20270102-AUFGABE-56-FUER-CHATGPT.md) und [Gegenrechnung](../plan-nach-0801/GEGENRECHNUNG.md) vom 02.01.2027. Nur vollständige eigene Orte, 11 MB gemeinsam, höchstens ein angefordertes Paket zugleich, maximal 50 MB RAM beim Herausnehmen. Auf dem Gerät später vom Tippen bis zum ersten Bild höchstens zwei Sekunden, auch offline.

**Bauen.** Nur intern geprüfte Welten verwenden, denn die Seite enthält ausführbaren Inhalt. Ein Eingabeordner enthält `common.bin`, `gruppen.json` (etwa `{"gruppe-a":["florenz","siena"]}`) und je ID eine gleichnamige ZIP-Datei mit gespeicherten Dateien, z. B. `florenz.zip`. Erforderlich sind index.html und paket.json mit positiver nummer unter einem gemeinsamen Ordner oder direkt im ZIP. Nur einfache ASCII-Pfade, keine Links, versteckten Namen, Schreibvarianten oder reservierten Namen. Das ist absichtlich enger als der Einzelimport.

```sh
python3 pack.py probe eingabe ausgabe
python3 pack.py pack eingabe zweite-ausgabe
diff -qr ausgabe zweite-ausgabe
bash test.sh
```

Frische Zielordner verwenden. Bei Fehler den gesamten Ausgabestand verwerfen. Für reale Eingaben nur den zweiten Befehl verwenden. `probe` erzeugt Florenz, San Gimignano, Siena, Zermatt und Kotor mit synthetischen Inhalten. `gross` ergänzt 21 Testorte. Die Seite benennt den Ort, sie rendert keinen Film.

**Vertrag.** ZIP-Prüfsummen kontrolliert der Packer. Er sortiert Orte und Dateien und schreibt O W P A C K 0 1 ohne Leerzeichen, danach die Rohdaten. Pro Apple-ID nur die zugehörige .bin aus Apple/ verwenden. Bundle/ kommt als Ordner mit der App, inklusive 11 MB gemeinsamer Datei, kleinem Routenkatalog und getrennten Dateilisten. Diese signierten Ressourcen bilden die Vertrauensbasis. Keine Listen aus dem Download übernehmen. Katalog und Nutzdaten gemeinsam versionieren. Eine abweichende Fassung wird abgewiesen, auch wenn sie neuer ist. Vor Rollout Kompatibilität alter Clients planen [4,6].

**Ablauf.** Ein WorldPacks pro eigenem, von Backups ausgenommenem Unterordner in Application Support. Niemals den bisherigen Regalordner als Wurzel einsetzen. Unbekannte Einträge hier werden gelöscht. Vor jedem Abgleich die aktuellen Reisen lokal in Gebiets-IDs übersetzen, aktive Reise zuerst. `await store.replace(trips)`, dann `try await store.sync()`. Bei Änderung während eines Downloads replace erneut aufrufen. Ein laufender Abgleich liest die Auswahl nach jedem Warten neu. Bei busy keinen zweiten Lader starten. Nach Abbruch, Entsperren, Netzrückkehr und Neustart vom aktuellen Reisestand neu abgleichen.

Das erste fehlende Gebiet bestimmt das nächste Paket. Ein lokaler Vermerk vor dem Öffnen sichert das Freigeben auch beim Neustart. Erst nach erfolgreichem remove wird ein weiteres Paket angefordert. Das System verwaltet seine eigenen Kopien [4]. Bei unbestätigter Freigabe bleibt der Vermerk stehen. Der Filmzugriff ist unabhängig davon. 32 MB Reserve zusätzlich zu Paket und fehlenden Orten sind eine Heuristik.

## 2 · Prüfen und einbauen

Größe, Kennung und SHA-256 des ganzen Pakets prüfen. Nur die gewünschten Dateien in 256-KiB-Blöcken in _stage schreiben, dabei und beim Rücklesen SHA-256 prüfen. Das Regalverzeichnis aus der geprüften Beschriftung ableiten. Erst nach erfolgreicher Regalprüfung den ganzen Ordner auf demselben Volume umbenennen. Bei Neustart Reste entfernen und lokale Dateien erneut prüfen. Kein Versprechen über physische Schreibreihenfolge bei Stromverlust. Bei Lesefehlern ohne eindeutigen Defekt abbrechen. Löschen und Versionswechsel erst nach Schließen betroffener Filmansichten anstoßen.

**App-Anschluss.** Grundlage sind OwnWorldArchive und OwnWorldShelf im App-Stand `59714f5d`. Keine zweite lokale Datenbank. Das Paket wird nie als riesiges Einzel-ZIP an load übergeben. ShelfIndex verwendet die Sicherheitsgrenzen des Archivs, die vorhandenen Typen, package() und die Startadresse. Pro Ort entsteht das gewohnte `<id>/welt/verzeichnis.json`. `try await store.page(id)` vor dem Öffnen prüft alle Bytes ohne Netz. Im bestehenden abgeschotteten Schemahandler packedAnswer mit `await store.sharedFile` verwenden. Nur die genaue Adresse `welt://insel/_common.bin` ergänzt die lokale Dateiliste. Netzsperre beibehalten.

[Mac-Einrichtung und datierte Quellen](APPLE.md) · [Messwerte und iPhone-Zettel](MESSZETTEL.md)

**Datenschutzentscheidung für Fuchs**

- Dieser Adapter fordert bei Apple nur eine Paket-ID an. Einzelne Halt-IDs, Fotos, Auswertungen und Reisezeiten bleiben lokal.
- Die Zuordnung zu einer groben Gegend kann aus dem Paket erkennbar sein. Der Anbieter kann Abrufzeit, Reihenfolge und Verbindungsdaten beobachten.
- Die Abruffolge kann die Reiseroute andeuten. Sie verrät keine gesicherte Besuchszeit. Welche Metadaten Apple speichert, ist hier ungeprüft.
- Keine Ortsschlüssel in Messungen. Vor der ersten echten Anforderung entscheidet Fuchs über die grobe Ortsinformation.
