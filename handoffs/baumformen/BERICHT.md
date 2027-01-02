# Teil 60 · Wie weit trägt die Kronenform?

**Die Platane erfüllt beide Formziele.** Von 20 Arten haben neun mindestens zehn Fotoansichten verschiedener Bäume im Freistand. Ziel waren zwölf. Bei diesen neun beträgt der mittlere absolute Fehler über die 48 Prüfbäume **0,1094 Kronenradien**. Gefordert waren höchstens 0,08. Die Spanne der natürlichen Formen ist groß. Bei der Pinie etwa schwankt der Kronenbeginn in der Prüfhälfte zwischen 30 und 63 Prozent der Baumhöhe (P10 bis P90).

[Blatt mit 20 Umrissen](umrisse.svg) · [Rohmessungen und Bildnachweise](messungen.json) · [Profile](profile.json) · [Prüfwerte](werte.json) · [Einbau und Nummern](ANLEITUNG.md)

## Prüfung an zurückgehaltenen Fotos

| Art | Lernen / Prüfen | Fehler | Außerhalb P10–P90 | Treffer |
|---|---:|---:|---|---:|
| Zypresse | 6 / 5 | 0,1370 | keine | 1 |
| Pinie | 6 / 5 | 0,1225 | keine | 2 |
| Olive | 6 / 6 | 0,1068 | keine | 2 |
| Steineiche | 6 / 6 | 0,1249 | keine | 0 |
| Dattelpalme | 5 / 5 | 0,1029 | Breite/Höhe | 1 |
| Platane | 6 / 6 | **0,0702** | keine | 2 |
| Linde | 5 / 5 | 0,0823 | keine | 0 |
| Waldkiefer | 5 / 5 | 0,1165 | Schwerpunkt | 1 |
| Birke | 5 / 5 | 0,1269 | Breite/Höhe, Ansatz | 0 |

Jeder Prüfbaum wird dem nächstgelegenen der 20 Profile nach dem Mittel der 32 absoluten Radiusdifferenzen zugeordnet. Gleichstand geht an den ersten Eintrag. **9/48 (18,75 %) gegenüber 5 %** bei Gleichverteilung. Einschließlich der kleineren Stichproben mit geschätztem Vergleichsprofil sind es 13/58 (22,4 %). Die frühere Zahl von 326/360 maß die Wiedererkennung eigener Modellvarianten. Ich habe sie ebenso wie die 336 seitlichen Treffer, 2.134.416 Dreiecke und 29.750.344 Byte am alten Stand reproduziert. Das rechtfertigt keine Aussage über echte Bäume. Der Einwand aus [#8](https://github.com/fuxinger/Albumist-Research/pull/8#issuecomment-8304751514) trifft zu.

## Was gemessen wurde

126 manuell abgelesene Fotoansichten, davon 124 im offenen Stand einschließlich Straße, Park und Plantage. Wald ist separat erfasst, mit je einem Beleg für Fichte und Tanne. Dort bleiben alle Profile geschätzt. Pro Bild ein ausgewählter Baum. Sichtbar gleiche Motive wurden ausgesondert. Aufnahmeort, Saison und Blickwinkel sind ungleich verteilt. Artangaben stammen aus Bildbeschreibung oder Commons-Kategorie, einzelne Zuordnungen und der Stand sind unsicher. Verdeckte Randbereiche, die Bodenlinie und der Übergang zu Einzelästen sind teils nur näherungsweise ablesbar. Eine sichere Identifikation aller Individuen ist ohne Inventarnummern nicht möglich.

Bei 200 Einheiten Bildbreite habe ich Wipfel, Kronenunterkante und Boden sowie zehn Breiten an den Mitten gleich hoher Kronenstreifen mit einem Hilfsraster geschätzt. Die 32 Stützwerte sind interpoliert. Die Fotospanne beschreibt die Streuung der Lernbäume, keine Messgenauigkeit. Das Bild ist eine Projektion. Ein schlanker Baum nahe der Kamera kann breit erscheinen. Die Aufteilung wurde bei der Erweiterung der Stichprobe je Gruppe mit demselben Startwert neu erzeugt. Zwischenstände wurden eingesehen. Die Prüfung ist explorativ.

Die Nachweise führen zu den jeweiligen Commons-Dateiseiten mit Urheber und Lizenz. Nur CC BY, CC0 und gemeinfreie Bilder wurden herangezogen. Keine Bilder übernommen. Beim [deutschen Laserdatensatz](https://doi.org/10.1594/PANGAEA.942856) schließt CC BY-SA die Verwendung in dieser Auswahl aus. Die Datenpakete aus [Spanien](https://zenodo.org/records/6962717), [Tallo](https://zenodo.org/records/6637599) und dem [US-Stadtbaumarchiv](https://www.fs.usda.gov/rds/archive/catalog/RDS-2016-0005) ließen sich hier nicht als auswertbare Reihen abrufen.

## Zeichnen

Der lokale Test vergleicht den Baumstrahl der Originalfassung mit dem geänderten Zeichner. Für Nummer 0 stimmten Treffer, Tiefe, Normale, Kennung und Laubtiefe bei sieben Formen mit und ohne Nahlaub byteweise überein. Das sind 129.024 Strahlenpaare. Die ersten fünf Formen ändern sich mit passender Artnummer. Palmen behalten ihre Wedel.

Bei der ersten Implementierung waren es rund 7 % Mehrzeit. Nach dem Wegfall doppelter Formberechnung und der Begrenzung auf den Kronenbereich ergab die Schlussmessung ohne Nummer 108,01 → 103,56 ms (−4,12 %), mit Nummer 76,40 → 76,69 ms (+0,38 %). Jeweils Median von elf abwechselnden Durchgängen nach einem Aufwärmpaar, 184.320 Strahlen pro Durchgang. Die absolute Dauer schwankt. Die 5-%-Grenze hielt in dieser lokalen Stichprobe. Kein Nachweis für ganze Filmbilder, gemischte Waldbestände oder die Leistung auf dem iPhone. Wegen der dünnen Waldstichprobe empfehle ich zunächst einen Sichtvergleich mit ausdrücklich zugeordneten Einzelbäumen.
