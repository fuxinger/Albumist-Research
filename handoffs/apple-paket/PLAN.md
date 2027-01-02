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

**Vertrag.** Der Packer prüft ZIP-Prüfsummen und sortiert Orte und Dateien. Auf `OWPACK01` folgen Rohdaten. Je Apple-ID nur die passende .bin aus Apple/ verwenden. Bundle/ kommt mit der App, inklusive abwärtskompatibler common.bin, Katalog und Dateilisten. Diese signierten Ressourcen sind die Quelle für neue Installationen.

**Ablauf.** Ein WorldPacks pro eigenem, von Backups ausgenommenem Unterordner in Application Support. Niemals den bisherigen Regalordner als Wurzel einsetzen. Ohne erste Auswahl liefert sync `selectionKnown == false` und fasst den Bestand nicht an. Lokale IDs der aktiven Reise zuerst an `await store.replace(trips)` geben, dann `try await store.sync()`. Nur `replace([])` meldet ausdrücklich keine Reisen. Änderungen erneut über replace melden. Nach Sperre, Abbruch oder Neustart neu abgleichen.

Das erste fehlende Gebiet hat Vorrang vor Updates. Nur gewöhnliches WLAN oder Ethernet und Einzelzustimmung in der Apple-Schicht erlauben einen neuen Abruf. Ein lokaler Vermerk sichert die Freigabe über Neustarts hinweg. Erst nach erfolgreichem remove ein weiteres Paket anfordern. Systemkopien und Netzwechsel siehe [Apple-Hinweise](APPLE.md). Für den vorübergehenden Ersatz zusätzlich Platz für die neuen Orte und 32 MB Reserve einplanen.

## 2 · Prüfen und einbauen

**Auswahlprüfung.** Kennung und exakte Gesamtgröße prüfen. Die gewünschten Dateien in 256-KiB-Blöcken schreiben, dabei und beim Rücklesen SHA-256 gegen die mitgelieferte Liste prüfen. Fremde Bereiche bleiben ungelesen und werden nie übernommen. Für eine Prüfung einschließlich aller Nachbarorte `audit: .full` wählen. Beide Varianten sind [gemessen](MESSZETTEL.md).

**Ausgaben.** Jeder Ort erhält im selben Staging-Ordner eine eigene Liste mit Orts-ID und lokaler Prüfsumme. Beim Neustart gegen diese Liste prüfen. Eine intakte abweichende Ausgabe bleibt in ready und updates, auch offline. Defekte entfernen, bei unklarem Lesefehler abbrechen. Die Liste erkennt Beschädigung im geschützten App-Speicher, keine gezielte Manipulation von Daten und Prüfsumme zusammen. Die frühere unveröffentlichte Testfassung ohne Liste vor Geräteversuchen neu bestücken.

**Übergabe.** Erst nach vollständiger Prüfung des Ersatzes beide Ordner auf demselben Volume atomar tauschen. Fehlt diese Fähigkeit, bleibt der Vorgänger. Bei Neustart Reste entfernen. Keine Garantie über die physische Schreibreihenfolge bei Stromausfall.

**App-Anschluss.** Stand `59714f5d`. ShelfIndex verwendet die Grenzen von OwnWorldArchive und die vorhandenen Typen von OwnWorldShelf. Pro Ort entsteht `<id>/welt/verzeichnis.json`. Die umfangreichen Prüf- und Kopierschritte laufen außerhalb des Actors. `try await store.page(id)` bindet eine Ausgabe je geöffneter Ansicht. Beim Schließen oder Abbruch `await store.endFilm(id)` und erneut sync aufrufen. Solange die Ansicht offen ist, weder löschen noch tauschen. Im abgeschotteten Schemahandler packedAnswer mit `await store.sharedFile` verwenden. Nur `welt://insel/_common.bin` ergänzt die lokale Dateiliste.

**Datenschutzentscheidung für Fuchs**

- Dieser Adapter fordert bei Apple nur eine Paket-ID an. Einzelne Halt-IDs, Fotos, Auswertungen und Reisezeiten bleiben lokal.
- Die Zuordnung zu einer groben Gegend kann aus dem Paket erkennbar sein. Der Anbieter kann Abrufzeit, Reihenfolge und Verbindungsdaten beobachten.
- Die Abruffolge kann die Reiseroute andeuten. Sie verrät keine gesicherte Besuchszeit. Welche Metadaten Apple speichert, ist hier ungeprüft.
- Keine Ortsschlüssel in Messungen. Vor der ersten echten Anforderung entscheidet Fuchs über die grobe Ortsinformation.
