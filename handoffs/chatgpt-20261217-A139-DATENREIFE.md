# A139 · Mengenabgleich vom 17.12.2026

[Vorbestand mit 15 Commons-Zeilen](chatgpt-20261216-A139-DATENREIFE.md) und [acht nachgereichte Zählungen](https://github.com/fuxinger/Albumist-Research/blob/5e83c2f0377780bf256fb808848f4e1c140db9a9/handoffs/A140-ZAEHLUNG-ALBEN-r2/commons.json) ergeben 23/23 Primärthemen aus [r6](../research/a139/r6/contract.json). Der r6-Vertrag bleibt unverändert. Kein Modelllauf und keine Modellentscheidung.

## Wo mehr Material gebraucht wird

Für 300 positive Entwicklungsgruppen und 300 unabhängige Haupttestgruppen pro Thema sind mindestens 600 geeignete Gruppen nötig. Bereits vor Bereinigung ergeben sich folgende Engpässe.

| Thema | Commons-Rohzahl | Folgerung für A140 |
|---|---:|---|
| Renovierung | 62 | Mindestens 538 fehlen in den direkt gezählten Beständen. Als Erstes passende Szenen suchen. Backsteine und Werkzeugkisten allein reichen nicht. |
| Gericht | 325 | Mindestens 275 fehlen in der direkten Zählung. Die 7.865 allgemeinen Food-Treffer erst auf konkrete Gerichte prüfen. |
| Baustelle | 605 | Bereits sechs Ausfälle bringen diese Quelle unter 600. Traktor und Bulldozer sind keine sicheren Szenenlabels. |
| Wildtiere | 9 | 7.738 direkte Open-Images-Rohkandidaten separat prüfen. Die Commons-Abfrage umfasst nur den Oberbegriff. |

20/23 Themen erreichen bei Commons rechnerisch 600. Bei allen 23 bleibt die Zahl qualifizierter Gruppen unbekannt. Die Lücke bezieht sich ausschließlich auf gezählte direkte Treffer. Null Lücke belegt keine Eignung. Lizenzüberschneidungen, Serien und Mehrfachquellen können den Bestand verkleinern. Fehlendes Q5 ist kein Personenfilter. Neu angelegte Dateiseiten belegen kein Aufnahmedatum. Vor Festlegung des Vergleichs fehlen weiterhin die unabhängigen Gruppen, zeitliche Teilstichprobe, Negative, sensible Untergruppen, Herkunftsbelege und die darauf beruhende Fallzahlplanung.

## Nachrechnung

[Ergebnis je Thema](belege/chatgpt-20261217-A139-inventory.json), sechs lokale Tests einschließlich Gegenproben. Aus diesem Zweig mit dem Commons-Commit im lokalen Git-Objektspeicher ausführen.

```bash
export A140_COMMONS="$(mktemp)"
git show 5e83c2f0377780bf256fb808848f4e1c140db9a9:handoffs/A140-ZAEHLUNG-ALBEN-r2/commons.json > "$A140_COMMONS"
python3 -BI -m unittest discover -s research/a139/r6 -p test_inventory.py
python3 -BI research/a139/r6/inventory.py "$A140_COMMONS" | cmp - handoffs/belege/chatgpt-20261217-A139-inventory.json
```
