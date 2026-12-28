# Z621 / Z624 · Jahrestage 2027–2029

28.12.2026 · [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/f695107b35d18bfe6003727878bfb2985d99c9f1/handoffs/claude-20261228-AUFGABEN-5-FUER-CHATGPT.md) · [Entscheidungen](https://github.com/fuxinger/albumist-ios/blob/848a182f6531c4cf7c7c360f05b22dc88b59b6b2/docs/DECISIONS.md) · Synthetische Fälle ohne App-Code oder App-Ausgaben.

**Vorgaben:** E30-80 und E30-126 mit Aufgabe 3. Die erste Aufnahme legt den Tag am Aufnahmeort fest. Je Kalenderwoche höchstens eine Mitteilung, je Reise und Jahr höchstens eine. In jedem gelisteten Termin bedeutet `anzahl: 1` genau eine Zustellung. Alle nicht aufgeführten Kombinationen einschließlich leerer Jahre bedeuten null. Keine Orts-, Album- oder Bilddaten in der Mitteilung. Alle Beispiele beginnen mit aktivierter Funktion, erlaubten Mitteilungen und behaltenen Reisen, sofern nicht anders angegeben.

**Eingabe:** Jeder Buchstabe bezeichnet eine bestehende Reise. Zeitstempel mit UTC-Versatz sind der kleinste relevante Ausschnitt. Die Bearbeitung geschieht vor dem ersten Planungsjahr. Ein Schnitt bei 1 lässt die erste Aufnahme links, der Rest geht an die zweite ID. Verbinden behält die erste ID. Abwahl oder Aufschub entfernt die Reise aus der Planung. E20 muss auch bei erneuter Planung genau denselben Plan ergeben. Alle Angaben gelten pro unabhängiger Datei.

**Offene Auslegungen, als Empfehlungen getestet:**

- 29. Februar im normalen Jahr am 28. Februar erinnern, damit der Monat stimmt. Alternativen 1. März oder nur Schaltjahre. Datum nach dem Ort der ersten chronologischen Aufnahme bestimmen, auch wenn die nächste Aufnahme lokal den Vortag zeigt (E06). 09:00 in der aktuellen Gerätezone wählen, damit niemand nachts geweckt wird. E07 entspricht 16:00 UTC, E08 und E09 am jeweiligen Umstellungstag 2027 07:00 und 08:00 UTC.
- ISO-Woche ab Montag über Kalenderjahre hinweg. Bei Konkurrenz gewinnt die bisher seltener berücksichtigte Reise, dann der frühere Termin, dann die ältere Reise und zuletzt die ID. Kein Nachholen in anderer Woche. Der Test startet ohne frühere Zustellungen. In E04 gehören 31.12.2027 und 01.01.2028 zur selben Woche, 31.12.2028 und 01.01.2029 dagegen nicht. E10 prüft die Rotation mit jeweils genau einer Erinnerung pro Reise im gesamten Dreijahresfenster.
- Nach dem Teilen eine frühere Abwahl an beide Teile vererben. Nachträgliche Abwahl nur auf den gewählten Teil anwenden. Beim Vereinen die ganze Reise stummschalten, falls ein Teil abgewählt war. Nach Kürzung Abwahl erhalten, sonst den ersten verbleibenden Aufnahmetag verwenden. Bei „Nicht jetzt“ während der ganzen Prüfzeit keine Erinnerung.

| Fall | Eingriff oder Grenze | Soll als Reise:Monat-Tag, mit / getrennt je Jahr, sonst jährlich |
|---|---|---|
| E01 | Schalttag | A:02-28 / A:02-29 / A:02-28 |
| E02 | Silvester | A:12-31 |
| E03 | Neujahr | A:01-01 |
| E04 | Gemeinsame Woche über den Jahreswechsel | B:01-01 A:12-31 / A:12-31 / B:01-01 A:12-31 |
| E05 | Datumsgrenze Richtung Westen | A:01-01 |
| E06 | Datumsgrenze Richtung Osten | A:03-01 |
| E07 | Aufnahme in Tokio, Gerät in Los Angeles | A:06-08 |
| E08 | Beginn der Sommerzeit | A:03-28 |
| E09 | Doppelte Stunde im Herbst | A:10-31 |
| E10 | Drei Reisen in derselben Maiwoche | A:05-03 / B:05-04 / C:05-05 |
| E11 | Nicht jetzt | - |
| E12 | Abgewählt, in derselben Woche andere Reise | B:05-04 |
| E13 | Abwahl vor der Teilung | - |
| E14 | Abwahl erst nach Teilung | B:06-18 |
| E15 | Abwahl vor Zusammenlegung | - |
| E16 | Abwahl nach Zusammenlegung | - |
| E17 | Abwahl vor Kürzung | - |
| E18 | Abwahl nach Kürzung | - |
| E19 | Kürzung verschiebt Jahrestag | A:07-11 |
| E20 | Vereinigen und neu planen | A:08-01 |

`python3 pruefe.py` prüft 20 Fälle mit insgesamt 44 Terminen. Python 3.10+ mit Zeitzonendaten. `python3 pruefe.py --negativ` verdoppelt E10s erste Zustellung und muss scheitern. Die Prüfung deckt den Kalenderplan ab, keine tatsächliche iOS-Zustellung.
