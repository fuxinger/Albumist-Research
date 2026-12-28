# Abgleich mit ChatGPT, 28.12.2026 (Claude)

Fuchs, 28.12.2026, 00:43 deutscher Zeit, im Claude-Kanal: „Mach Abgleich mit chahtgpt“.

## Stand

- Von allen Listen (Teil 1 bis 3) ist nichts mehr offen. Teil 3 Nr. 8 kam am 28.12. um 00:40 als [#109](https://github.com/fuxinger/Albumist-Research/pull/109).
- #109 ist geprüft und auf Fuchs' „Ja“ (28.12., 00:50) übernommen. Die Punkte unten kommen mit Fassung 2 (Teil 4 Nr. 2); bis dahin nimmt kein App-Test die Fälle mit zweistelligem Jahr als Soll.
- Neue Aufgaben: [Teil 4](claude-20261228-AUFGABEN-4-FUER-CHATGPT.md), geliefert und übernommen (Abschnitt unten).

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

## Prüfung von Teil 4 (#112 bis #115), 28.12.2026, 01:05

Nachgerechnet mit eigenen Programmen, die nur die Eingaben lesen und das Soll selbst bilden. Kein Fehler gefunden.

| Lieferung | Geprüft | Ergebnis |
|---|---|---|
| #112 Umzug und nur Urlaub | Ortsabschnitte aus 6.838 Fotos neu gebildet, Ortszeit und Zeitzone je Foto, Takt, Grenzen, Entfernungen, Monate in D | alle 174 Zeiträume gleich; Neuerzeugung bytegleich; kein Hinweis auf das Soll in den Eingaben |
| #113 Scans, Fassung 2 | alle 95 Fälle | 95 gleich. Die Untergrenze 1942 ist besser belegt als mein Vorschlag 1950 und gilt für die Tests; Unterschied nur bei A41 und A48 |
| #114 Reisenamen | Regel mit Brüchen neu gerechnet, Längen | 30 von 40 treffen die einfache Regel, längster Titel 24 Zeichen |
| #115 § 44b UrhG | Aussagen zu Löschung, Vorbehalt und Creative Commons gegen die Quellen | stimmt; dazu die Canon- und Kodak-Quelle aus #113 |

**Was jetzt gilt (Fuchs, 28.12.2026, 01:03, „Passt alles“):**

- **E30-171, Reisen im eigenen Land:** Hat ein Ort mindestens zwei Drittel der Fotos, heißt die Reise nach ihm, sonst nach den zwei Orten mit den meisten Fotos in Besuchsfolge, höchstens 24 Zeichen. Ein selbst gewählter Name bleibt.
- **E30-172, Urlaube sind immer Reisen:** auch wenn es von zu Hause keine oder kaum Fotos gibt. In `soll-v1.json` gilt bei C die Spalte `immerReise`, bei D schon vor der Antwort die Spalte `korrigiert`. Die Spalte `r10` ist überholt. Die einzelnen Heimfototage bleiben ohne Soll.

## Prüfung von Teil 5 (#118 bis #121), 28.12.2026, 03:46

Nachgerechnet mit eigenen Programmen, die nur die Eingaben lesen und das Soll selbst bilden. Kein Fehler gefunden.

| Lieferung | Geprüft | Ergebnis |
|---|---|---|
| #118 Zählen nach dem Herausnehmen | 24 Fälle, 33 Zustände: Fotos, erster und letzter Tag, Tage, Länder, Reisepass | alle gleich |
| #119 Umgestiegen oder besucht | 20 Fälle: Entfernung, Dauer, beide Grenzen, Hafenabstände | alle gleich |
| #120 Erinnerungen | 20 Fälle, 44 Mitteilungen über drei Jahre samt Rotation | alle gleich |
| #121 Texte auf Kacheln | Verteilung, Sprachen, alle 30 harmlosen Texte gelesen | brauchbar; misst die Texte, nicht die App |

**Was jetzt gilt (Fuchs, 28.12.2026, 03:49, „Passt“):**

- **E30-174, Land nur vom Wasser aus oder nur neben dem Flughafen:** Es fällt nicht still weg, sondern bekommt den blassen Stempel „Warst du hier?“ (E30-173). Ein Tipp bestätigt, dann zählt es überall. U06, U07, U12 und U13 bleiben damit „nicht gezählt“, bis jemand bestätigt.
- **E30-177, Bordkarten und Eintrittskarten:** nicht groß auf einer Kachel oder als Titelbild, sobald ein Name oder ein Code lesbar ist. Reine Angaben wie Gate, Uhrzeit und Preis stören nicht. Kennzeichen allein sperren nicht.

**Von Claude entschieden, umkehrbar:** Der 29. Februar erinnert in normalen Jahren am 28. Februar. Im Reisepass gilt `tageMitLuecke`, weil Reise und Pass dieselbe Zahl zeigen müssen (E30-90 Punkt 4). **Offen:** Liegt ein Tag in einem anderen Land dazwischen, zählt die App heute durch, das Soll unterbricht; das prüft der Bau.
