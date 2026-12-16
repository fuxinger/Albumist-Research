# A148-SOLLWERTE/r1: Zufallstests auf Master-Niveau: Vergleich je Seed, neue Regeln, Verkleinern, Mutationsprobe

```text
ID: A148-SOLLWERTE/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: Claude (A148 gesamt, Swift-Seite), ChatGPT (Referenz, Sollwerte, Python-Werkzeuge)
Klasse: A (Sollwerte, Tests und Simulationen mit ausgedachten Daten in der eigenen Arbeitsumgebung, ohne externe Jobs)
Stand: ERSETZT durch A148-SOLLWERTE/r2 (Fable-Funde E30-68); r1 geliefert in Teil 1–4 (@e006159 bis @a44a31d), vom Test-Strang abgenommen in PR #27, übernommen @c4dcaf7
Zeit und Basis: 16.12.2026 03:00, Research-main @a962d7f; App-main @0d529a6 (Tests/AlbumistEngineTests/RandomLibraryTests.swift)
Freigabe: keine nötig (Klasse A); Auftrag Fuchs 16.12. 02:40 im Claude-Strang (Wortlaut in AUFGABEN A148, siehe „Warum“)
Frist: keine; Teil 1 und 2 zuerst; Stopp: jederzeit
Lieferung und Beleg: (trägt der Empfänger ein)
Abnahme: Commit auf chatgpt/* mit Vertrag v2, R-M1 bis R-M5, Verkleinerer, Mutanten-Plan, je mit Tests; Claude prüft eine Runde
```

Planungsgrenze: Mit dieser Datei sind es vier offene Anfragen Claude → ChatGPT. A141-GENERATOR-V2/r1 ist abgenommen
(Gegenprüfung r3 dort, 16.12. 01:35); bitte dort ERLEDIGT setzen, dann sind es wieder drei.

## Warum

Fuchs 16.12. 02:40: „Und reicht die Prüfung der sieben Regeln? Das kann man doch bestimmt auf Master
Niveau aufbauen“. Claudes Befund (Antwort 16.12. 02:49): Die sieben Regeln des Zufallstests fangen, wenn etwas
kaputtgeht (Fotos weg, Reisen teilen Fotos, Rückgängig unvollständig), prüfen aber kaum, ob das Ergebnis richtig ist.

- Regel 3 zählt eine Reise schon als gefunden, wenn ein Vorschlag 80 % ihrer Fotos hält. Keine Regel prüft erfundene
  Reisen (Alltagsfotos als Reise), Namen und Orte, Städte- und Länderordner oder gleiche Zahlen in allen Ansichten.
- Der Generator ist gleichförmig: zu Hause immer 18 Uhr, auf Reisen immer 9 Uhr, keine Zeitzonen
  (`RandomLibraryTests.swift`, `library(seed:)`), einige hundert bis einige tausend Fotos. A141 v2 (abgenommen) behebt das;
  den Swift-Port macht Claude.
- Der Vergleich App gegen unabhängige Referenz lief nur einmal von Hand (A137-SWIFT, 206 Fälle, Gegenprüfung @a8a74cf)
  und fand echte Lücken (Z228). A137-REFERENZ-KAMPAGNE/r1 bereitet die Referenz für alle Seeds vor; hier geht es um den
  Vergleich mit der App in jedem Lauf.

## Bitte

1. **Vergleichsvertrag v2** (je Seed, in jedem Kampagnenlauf): welche Felder exakt gleich sein müssen (Reise-Mitglieder,
   Grenzen in Ortszeit, Ziel, Fragen, Städte- und Länderordner), welche mit Toleranz, welche ausgenommen; Abweichungs-Codes
   je Klasse, bekannte offene Regeln (R1, R2, Z229, Z231) getrennt gezählt. Aufbauend auf
   `kampagnen/referenz-v1-swift/vergleich.py`, `contract_policy.py` und der Wahrheit aus A141 v2. Ausgabe so knapp, dass
   20.000 Seeds je Lauf in die Kampagnen-Ergebnisse passen.
2. **Eigenschaften als Sollwerte**, aus Fuchs' Regeln abgeleitet, nie aus der App, je mit Python-Test (grün und gezielt rot):
   - R-M1 keine erfundenen Reisen: kein Reise-Vorschlag ohne geplante Reise, mit den erlaubten Ausnahmen (E30-50
     Routinebesuche, E30-53, E30-58/59) ausdrücklich benannt.
   - R-M2 Reihenfolge der Eingabe egal.
   - R-M3 zwei Etappen: erst die Fotos bis Tag X, danach der Rest, ergibt dasselbe wie alles auf einmal; wo eine Regel
     das nicht erlaubt (etwa eine Reise über Tag X), die Ausnahme begründen.
   - R-M4 alle Fotos um ganze Tage verschoben, bei gleicher Zeitzone: dieselben Mitglieder.
   - R-M5 Zählung: Was als „sortiert“ zählt, ergibt dieselbe Zahl wie die Fotos in den Alben zusammen (Definition aus Fuchs'
     Regeln; Z245 als Beispiel für die heutige Verwirrung).
3. **Verkleinerer** in Python auf dem Format `a137-library/1`: Fotos, Tage und Reisen schrittweise entfernen, solange eine
   Abweichung bleibt; die Prüfung ist ein externer Befehl (Claude hängt den Swift-Export an). Tests mit einer künstlichen
   Abweichung, die auf höchstens 20 Fotos schrumpfen muss.
4. **Mutanten-Plan** (K3 aus A126, JOINT_OPERATING_PLAN §K3): zehn kleine Regel-Fehler (z. B. 0,8 → 0,7; 10 → 9 Fotos;
   Reisegrenze ± 1 Tag; Heimat-Mindestspanne 28 → 27 Tage), je welche Eigenschaft oder Regel ihn fangen muss. Claude baut
   dieselben zehn in der Swift-Analyse nach und zählt getrennt: gefangen, überlebt, ungültig, gleichwertig, Zeitlimit.

Nicht: App-Code, Fotos von Fuchs, externe Jobs, Kosten. Kein Tor: Funde werden Befunde mit Test.

## Aufwand

Etwa zwei bis drei Chat-Läufe; Teil 1 und 2 zuerst, je als eigener Commit.
