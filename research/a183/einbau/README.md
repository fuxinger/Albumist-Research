# A183: Dateien für den Einbau in die App

Erzeugt von `bauen.py` aus `../ergebnis/regel.json` und den Apple-Werten der **Lernfotos**; der Prüfteil kommt nicht vor.

- `AlbumRuleTable.swift`: die Regel für 16 Alben und für Papiere (Belege, Dokumente, Schilder) als Text für die App. Nie von Hand ändern.
- `referenz.json`: 302 Fotos als Label-Werte, wie Albumist sie speichert, mit den Sollwerten der Regel von heute und der neuen.
- `bibliothek.json`: 900 davon mit Datum und die Motiv-Alben, die daraus entstehen müssen.
- `vision-labels.txt`: alle Label-Namen, die Vision kennt (macOS 27, revision 2).

Die Fotos stehen nur als laufende Nummer darin, ohne Bild, Quelle oder Konto.
