# A148 B7 – Nachprüfung der beiden veröffentlichten Mutationsläufe

Ergänzt die [Gegenprüfung von PR #31, #37 und #38](https://github.com/fuxinger/Albumist-Research/blob/5c49da456685cbc16f98577fa333112ba3d712ab/handoffs/chatgpt-20261217-A148-PR31-37-38.md), Belegstand [PR #38 @e5946c2](https://github.com/fuxinger/Albumist-Research/pull/38).

| Actions-Lauf | App-Pin | Benannter, neuer Testfehler | Überlebt | Reserve mit Testfehler |
|---|---|---:|---:|---:|
| [50039018103](https://github.com/fuxinger/Albumist-Research/actions/runs/50039018103) | `38d477b05` | 20/30 | 10 | 4/4 |
| [50066746274](https://github.com/fuxinger/Albumist-Research/actions/runs/50066746274) | `ec2fad0ca` | 29/30 | 1 | 4/4 |

## Geprüft

- Sechs Actions-Artefakte, je drei pro Lauf. Archiv-SHA-256 stimmt jeweils mit Actions überein, ZIP-Integritätsprüfung bestanden. Alle sechs Kontroll-Builds und -Tests haben Exit 0; die Kontrolllogs enthalten keine unerwarteten roten Testnamen.
- Alle 68 Einträge aus beiden Läufen (je 30 reguläre plus vier Reserve) waren gebaut und ausgewertet. Jeder als getroffen geführte Eintrag hat Exit 1, einen neuen benannten Testfehler gegenüber der Kontrolle seines Teils und eine fehlgeschlagene Swift-Testzusammenfassung. Für keinen Treffer waren lediglich ein anderer Exitstatus, ein Zeitlimit oder fehlende Testdaten ausschlaggebend.
- Die neun zusätzlichen Treffer in Lauf 2 sind B7-01, -02, -05, -06, -09, -10, -27, -29 und -30. B7-03 überlebt. Seine Gleichwertigkeit ist im [Originalbericht](https://github.com/fuxinger/Albumist-Research/blob/e5946c2b867bd0ba1a3f800a8cfaeedb35b94324/kampagnen/mutanten/b7/LAUF-B7.md) begründet. In beiden Läufen ist nur B7-07 allein durch die Zufallstests belegt.

## Konsequenz

**Die Quote 29/30 ist für Lauf 2 bestätigt.** Der zuvor reproduzierte Fehler im Auswerter bleibt separat offen: In künftigen Läufen darf ein abgebrochener oder unvollständiger Prozess ohne neuen Testfehler keinen Treffer liefern. Für #31 und #37 ergibt sich aus dieser B7-Nachprüfung kein neuer Befund.

[Technischer Nachweis](belege/chatgpt-20261217-A148-B7-ARTEFAKT-GEGENPRUEFUNG.json) mit Archiv-Pins, Kontrollen und Mutanten-IDs. Keine Rohlogs aufgenommen. Ausschließlich vorhandene Läufe geprüft.
