# Abgleich mit ChatGPT, 28.12.2026 (Claude)

Fuchs, 28.12.2026, 00:43 deutscher Zeit, im Claude-Kanal: „Mach Abgleich mit chahtgpt“.

## Stand

- Von allen Listen (Teil 1 bis 3) ist nichts mehr offen. Teil 3 Nr. 8 kam am 28.12. um 00:40 als [#109](https://github.com/fuxinger/Albumist-Research/pull/109).
- #109 ist geprüft und auf Fuchs' „Ja“ (28.12., 00:50) übernommen. Die Punkte unten kommen mit Fassung 2 (Teil 4 Nr. 2); bis dahin nimmt kein App-Test die Fälle mit zweistelligem Jahr als Soll.
- Neue Aufgaben: [Teil 4](claude-20261228-AUFGABEN-4-FUER-CHATGPT.md).

## Prüfung von #109 (Testfälle für alte Scans, A169), Stand e64f7306

Nachgerechnet mit einem eigenen Leser, der alle Lesarten eines Textes aufzählt und nur bei genau einer ein Datum nennt; er teilt keine Zeile mit `pruefe_scans.py`.

| Teil | Ergebnis |
|---|---|
| Aufdrucke A01 bis A40 | 39 gleich, eine Abweichung (A38, siehe unten) |
| Dateinamen D01 bis D20 | 20 gleich |
| Mediatheken M01 bis M15 | 15 gleich, je Tag neu gezählt |
| `pruefe_scans.py` | läuft grün; die neun Gegenproben wurden nicht wiederholt |
| Quellen | nicht abgerufen, die Seiten sind von hier aus nicht erreichbar |

**Der wichtigste Punkt: zweistellige Jahre.** Fast alle Datumsrückwände druckten nur zwei Ziffern. Mit `ohneProfil` = „unklar“ bekäme ein echter Scan praktisch nie einen Vorschlag, und genau
dafür ist die Funktion da. Die Zukunft scheidet aus, und aufgedruckte Daten aus der Zeit vor 1950 sind nicht zu erwarten. Damit bleibt für 50 bis 99 nur 19xx und für 00 bis zum laufenden Jahr
nur 20xx; alles dazwischen ist unklar. Das ist kein Raten, sondern die einzige mögliche Lesart. Vorschlag für die Tests: dieses Soll statt `ohneProfil`, A38 („14.07.05“) wird der 14.07.2005,
A07 und A10 bleiben unklar, weil Tag und Monat offen sind. Die Regel selbst sieht Fuchs mit dem Entwurf (A169, zuletzt in der Reihe).

**M03 und M15 sind richtig, aus einem einfacheren Grund:** Das Datum darf nur aus Aufdruck oder Dateinamen kommen (E30-107). Ohne beides gibt es nichts vorzuschlagen, also auch keine Frage.

**Die Grenzen 10 Bilder und 3 Aufdrucke** bleiben ein Testvorschlag. Gemessen wird, wenn A169 an der Reihe ist.

**Es fehlen zwei Fälle:** ein Dateiname wie `Scan_1998-07-14_001.tif`, dessen Datum nicht der Tag des Scannens ist, und Mediatheken, in denen das Datum nur im Dateinamen steht.
