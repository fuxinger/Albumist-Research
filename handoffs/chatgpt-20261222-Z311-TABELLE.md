# Z311 · Abgleich der 3.268 Flughafenpositionen

**Abruf 22.12.2026.** [Original und Public-Domain-Hinweis](https://ourairports.com/data/) · [Felder](https://ourairports.com/help/data-dictionary.html) · [CSV](https://davidmegginson.github.io/ourairports-data/airports.csv) · [gelesene Tabelle](https://github.com/fuxinger/albumist-ios/blob/4bb228f23dc83957234c5ac0bbdfb03aedfa0e54/Sources/AlbumistMap/AirportTable.swift).

| Stand mit unveränderlichem Download | SHA-256 der CSV-Rohbytes | groß | mittel | eindeutige Punkte |
|---|---|---:|---:|---:|
| [17.12.2026](https://raw.githubusercontent.com/davidmegginson/ourairports-data/81d033370f5aaf2130c10bcfc39dd6637626d4f0/airports.csv) | b5fc2447cbf57fcf6ab90c8008ccfa7af33d0bd995d0cd0d17d0ab13e0fbb363 | 1149 | 2120 | 3268 |
| [21.12.2026](https://raw.githubusercontent.com/davidmegginson/ourairports-data/d32002aba4b648439ab082868681c7bd71e57f79/airports.csv) | 5f4bdad6f2efd9f188621b24601785694409fca297d22d5e0b14cb5a34dbbe2a | 1149 | 2120 | 3268 |

Der aktuelle Download hatte 12.791.109 Bytes, 86.585 Datenzeilen und Last-Modified 21.12.2026 02:54:02 UTC. Bytevergleich mit dem zweiten Link identisch. Der erste Link entspricht dem in der Tabelle genannten Tag. Die identische damalige Eingabedatei ist ohne historische Build-Prüfsumme nicht bewiesen.

**Rechenweg.** CSV mit Kopfzeile lesen, scheduled_service gleich yes und type gleich large_airport oder medium_airport. Breite und Länge jeweils mit 1000 multiplizieren und zur nächsten ganzen Zahl runden. Die Paare aus packed nach Leerraum und Komma trennen. Zunächst mit Wiederholungen, dann in beiden Richtungen als Mengen vergleichen. Beide CSV-Fassungen haben dieselbe Häufigkeit für jedes gerundete Paar. Die Tabelle enthält 3.268 verschiedene Paare. Weder fehlende noch zusätzliche Punkte.

**Einziger Unterschied bei der Häufigkeit.** Die Quelldatensätze CYEG (1717, 53.3097 / −113.580002) und CA-1291 (610367, 53.3097 / −113.58, ausdrücklich als Duplikat von YEG bezeichnet) ergeben beide 53310,−113580. Die Tabelle enthält den Punkt einmal. Das erklärt den Unterschied vollständig. Für diesen Stand kein Anlass zur Datenkorrektur.
