# Teil 54 · Filmprüfung nach der Gegenprobe

**Keine der acht Klassen erfüllt unter der gemeinsamen Meldegrenze beide Ziele.** Alle Kandidaten erscheinen unter „Unsicher“. Null Meldungen bedeuten hier, dass keine Klasse freigeschaltet ist. Den Film weiterhin vollständig ansehen.

## Was die zweite Blindprobe zeigt

Sieben neue Filme, 411,48 Sekunden unverändertes Material, 240 paarweise geprüfte Eingriffe, neuer Zufallsstartwert 54079231. Die Treffer müssen im Zeitfenster von 0,5 Sekunden liegen. Ziel sind mindestens 152 von 160 stärkeren Fehlern und höchstens eine falsche Meldung pro Minute insgesamt.

| Auswertung | Schwach | Deutlich | Grob | Zusammen deutlich und grob | Fehlalarme je Minute |
|---|---:|---:|---:|---:|---:|
| Alle Kandidaten | 38/80 | 71/80 | 69/80 | 140/160 (87,5 %) | 287 · 41,85/min |
| Gemeinsame Grenze vor Klassenauswahl | 4/80 | 13/80 | 22/80 | 35/160 (21,9 %) | 30 · 4,37/min |
| Als Meldung ausgegeben | 0/80 | 0/80 | 0/80 | 0/160 | 0 · 0/min |

Die gemeinsame Grenze verteilt das Budget gleichmäßig auf acht Klassen. Die drei Lernfilme umfassen nur 153,24 Sekunden. Dadurch muss jede Klasse auf dem Lernmaterial fehlerfrei bleiben. Das kostet viele Treffer, vor allem bei der binären Wiederholungserkennung. Umgekehrt findet die Lochprüfung alle 20 stärkeren schwarzen Quadrate, erzeugt aber 1,75 Fehlalarme je Minute.

**Flimmern ist der aussichtsreichste Einzelfall.** Beim eigenen Lernziel von einer Falschmeldung je Minute trifft die Klasse 20/20 stärkere und 0/10 schwache Eingriffe bei 0,58 Fehlalarmen je Minute. Das ist ein anderes Profil als die gemeinsame Grenze. Ein Wechsel nach Sichtung dieser Zahlen wäre eine Anpassung an die Prüfmenge. [Alle Klassen bei den Lernzielen 1, 3 und 10](BLINDPROBE.md) zeigen die tatsächlichen Raten. [Prüfprotokoll und Nachrechnung](PRUEFUNG.md) beschreiben die Grenzen der Stichprobe.

Die erste Messung bestätigt 130/160 stärkere Treffer und 237 Fehlalarme in 474,28 Sekunden. Von den 7/30 Treffern der sechsten Klasse entfiel nur einer auf Unschärfe, sechs auf Kacheln. In der neuen Rohmessung sind es 11/15 und 14/15. Filme und Eingriffe unterscheiden sich, ein direkter Leistungsvergleich wäre irreführend.

## Einsatz vor Ort

Python 3.12.16, NumPy 2.3.5, OpenCV 5.1 ohne Oberfläche und FFmpeg mit ffprobe 7.1.6. Hoch- und Querformat bis drei Minuten, 30 oder 60 Bilder/s. Die neuen Prüfaufnahmen selbst haben 25 Bilder/s.

```sh
python film_pruefen.py film.mp4 ausgabe --zeitplan zeiten.json --kamera weg.json
```

Beide Optionen sind einzeln weglassbar. Für Fotos und Schrift die gesamte Einblendung angeben, zum Beispiel `{"ausblenden":[[1.2,2.4]],"schnitte":[4.5]}` in Sekunden ab dem ersten Bild, Ende exklusiv. Der Weg folgt Teil 50 mit 60 Einträgen je Sekunde. Harte Schnitte und Helligkeitsblenden werden auch automatisch gesucht. Kurze Blenden, Überblendungen und echte Sprünge können verwechselt werden. Eine bekannte Schnittliste mitgeben.

`pruefung.html` zeigt bis zu zwölf Bildpaare mit Zeit und Grund, unsichere Stellen zum Aufklappen und Zeitmarken je Klasse für die drei Einzelprofile. `pruefung.json` enthält alle Kandidaten, Übergänge und je Messgröße den Vergleich mit 36 gemischten Vorbildern aus Teil 50 und zwölf Ausschnitten aus drei weiteren freien Drohnenfilmen. Ein Maximum steigt oft mit der Filmlänge. Die Referenzen sind kürzer. Ausgaben lokal behalten, für jede Prüfung einen neuen Ordner verwenden.

## Was sich am Bildvergleich geändert hat

Die lange Kante umfasst bis zu 720 Pixel. Dichter DIS-Fluss auf bis zu 240 Pixeln gleicht Bewegungen vor- und rückwärts ab. Widersprüche an Kanten sprechen für Verdeckung. An einem bewegten Zaun bleibt trotzdem ein falscher Detailhinweis. Die Schärfeprüfung verfolgt Flächen über drei Bilder, die Bildzeile dient als grober Ersatz für die unbekannte Tiefe. Fünf Fenster prüfen Wiederholungen. Bei ausgewählten Funden ergänzen bis zu 224 × 224 Originalpixel Schärfe- und Musterwerte, ohne die Entscheidung zu ändern.

**23 Tests bestanden.** Eine Minute H.264 mit 1280 × 720 Pixeln und 60 Bildern/s benötigte auf vier Kernen 52,43 und 64,44 Sekunden inklusive Ausgabe. Die Summe der RSS-Spitzen von Python und größtem Kindprozess blieb pro Lauf unter 152 MiB. JSON und HTML waren bytegleich. Die Zeit- und Speicherziele gelten damit für diese Probe, nicht pauschal für andere Codecs oder Geräte.
