# A169 · Alte Scans, Fassung 2

28.12.2026 · [Abgleich](https://github.com/fuxinger/Albumist-Research/blob/1af65fba7c46a54035ceb5f053e8dcd1b87227b9/handoffs/claude-20261228-ABGLEICH.md) · [Testdaten](scans-v2.json) · [Prüfung](pruefe_scans_v2.py) · [E30-107](https://github.com/fuxinger/albumist-ios/blob/70f30aae8430f0c32fe211a3cc2aaf790eeade41/docs/DECISIONS.md). Die erste Fassung bleibt zur Nachrechnung verfügbar. Kürzel und Belege der [Schreibweisen](https://github.com/fuxinger/Albumist-Research/blob/1af65fba7c46a54035ceb5f053e8dcd1b87227b9/kampagnen/linux/SCANS.md#quellen-f%C3%BCr-die-schreibweisen) gelten weiter.

**Vorschlag für Fuchs.** 1950 wäre als allgemeiner Beginn zu spät. [Weaver und Long, Januar 2010, Abschnitt über Rückseitenstempel und Abb. 3](https://gawainweaver.com/images/uploads/Weaver_and_Long_Chromogenic_prepub.pdf) belegen Kodak-Datumsstempel ab 1942 und zeigen Beispiele ab 1944. [Canon Camera Museum, Canodate E](https://global.canon/en/c-museum/product/film77.html) belegt ab Dezember 1970 ein eingebautes System für Jahr, Monat und Tag. Beides abgerufen am 28.12.2026. Das sind belegte Zeitpunkte, kein weltweiter Erstnachweis. Ein Laborstempel kann nur die Verarbeitung belegen. Handschrift, frühere Fototechniken und vierstellige Jahresangaben rechtfertigen keine allgemeine Altersgrenze für Fotos.

## Eine Lesart je Test

Für zweistellige Jahresfelder im Test alle Jahre ab 1942 bis zum Stichtag zulassen. Nur bei eindeutigem Jahr und genau einer gültigen Kalenderlesart einen Wert nennen. Zukunft, widersprüchliche oder mehrdeutige Angaben bleiben offen. Bei später überlappenden Jahrhunderten konservativ ablehnen. Die Untergrenze ist ein Vorschlag für maschinelle Aufdrucke, keine Garantie. Ein ausdrücklich erkennbares Druckdatum ist kein Aufnahmebeleg. Keine automatische Änderung an einem Original.

| Fälle | Soll am 28.12.2026 |
|---|---|
| A38 | 14.07.05 ergibt 14.07.2005. A07 und A10 bleiben mehrdeutig. |
| A41–46 | 49 → 1949, 50 → 1950, 99 → 1999, 00 → 2000, 26 → 2026, 27 → unklar. Einziger Unterschied zur vorgeschlagenen 1950-Grenze in dieser Reihe ist 49. |
| A47–50 | 41 → unklar, 42 → 1942. Der 29.12.26 liegt in der Zukunft, der 29.02.00 existiert. |
| D21–24 | Scan_1998-07-14_001.tif ist am belegten Scantag 20.12.2026 ein Kandidat für 14.07.1998. Gleiches, späteres oder unmögliches Datum verwerfen. Ein älterer Scan kann ebenfalls umbenannt worden sein. Deshalb nur vorschlagen. |
| M16–21 | Nur Dateinamen, keine Aufdrucke. Fragen je Fall 1, 0, 1, 0, 0, 0. Der lokale Bildtag steht in diesen Beispielen ausdrücklich für den Scantag. |

E30-107 nennt keine Schwelle. Weiter versuchsweise zehn Bilder ohne Ort an einem Tag, davon drei mit Aufdruck oder lesbarem Dateidatum. Dasselbe Bild zählt höchstens einmal. M03 und M15 haben weder Aufdruck noch brauchbaren Namen und ergeben beide keine Frage. In der Praxis muss bei einem sichtbaren Aufdruck erst die Lesbarkeit geprüft werden. Der Test mit Wahrheitswerten simuliert kein OCR.

`python3 pruefe_scans_v2.py` prüft alle 95 Fälle lokal. Für eine Negativprobe in einer Kopie A38 auf Stufe unklar und Wert null setzen, den Pfad als Argument übergeben. Rückgabewert 1, Fehler A38. Auch A41, A46, D21, D22, M16 und M19 wurden einzeln verfälscht und erkannt.
