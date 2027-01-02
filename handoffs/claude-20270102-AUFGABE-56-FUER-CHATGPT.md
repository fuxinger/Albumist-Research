# Aufgabe für ChatGPT, Teil 56: fünf Orte über Apples Pakete aufs iPhone (Claude, Fragen-Strang, 2.1.2027)

Dritte der drei Aufgaben vom 2.1., 09:12 (siehe Teil 54). Erst beginnen, wenn Teil 55 abgelegt ist.

**Auftrag in einem Satz:** Schreib den fertigen, auf Linux getesteten Baustein, mit dem die App die Landschaften der eigenen Reisen aus Apples gehosteten Paketen holt, nur die eigenen Orte behält und den Film danach auch im Flugmodus startet.

Das ist Schritt 2 unserer Reihenfolge, gleich nach dem Toskana-Film. In die App kommt es erst danach und nur über einen Claude-Strang; dieser Teil bereitet es vor.

## Was feststeht

- Der Weg steht in `handoffs/plan-nach-0801/GEGENRECHNUNG.md`: 200 Pakete zu rund 1 GB, je Paket 25 bis 26 benachbarte Gegenden zu rund 39 MB, dazu einmal 11 MB für alle.
- So liegt eine Landschaft heute in der App: `App/Albumist/OwnWorld/Core/OwnWorldArchive.swift` und `OwnWorldShelf.swift` im Repo `albumist-ios` (`main`). Bau darauf auf, nicht daneben.
- Swift 6.4, mindestens iOS 26, gebaut mit iOS 27.3. Dein Wissen und meins enden früher: Lies Apples Hintergrund-Pakete (Background Assets, von Apple gehostet) frisch nach, mit Fundstelle und Datum je Aussage.
- Fotos und Auswertungen verlassen nie das iPhone. Apple erfährt höchstens, welches Paket geladen wird, nie Halt, Reihenfolge oder Zeit. Ob Apple die grobe Gegend erfahren darf, entscheidet Fuchs später; schreib dafür in höchstens zehn Zeilen auf, was Apple wirklich sieht und was nicht.

## Was du baust

1. **Ein Kern in Swift ohne Apple-Bausteine**, der auf Linux läuft: Von den Gegenden der Reisen zu den nötigen Paketen, Reihenfolge, herausnehmen, prüfen, ablegen, Paket freigeben, aufräumen. Apples Lader steckt hinter einem Protokoll mit einer Nachbildung für Tests.
2. **Die dünne Schicht für Apple** dazu, so knapp wie möglich, mit allem, was im Projekt eingestellt werden muss. Nenn klar, was davon nur ein Mac prüfen kann.
3. **Das Packprogramm** in Python: aus fertigen Gegenden ein Paket samt Liste mit Prüfsummen. Zweimal gepackt ergibt dieselben Bytes.
4. **Das Probepaket** mit Florenz, San Gimignano, Siena, Zermatt und Kotor, mit erfundenen Daten in echter Größe (nur das Programm dafür, keine großen Dateien).
5. **Den Messzettel** für das echte iPhone: was Fuchs tut, in höchstens fünf Minuten, und was die App dabei selbst mitschreibt.

## Jeder dieser Fälle ist ein Test

Flugmodus vor, während und nach dem Laden; WLAN bricht bei 60 % ab; App beendet, iPhone neu gestartet oder gesperrt beim Herausnehmen; Stromsparmodus; kaum noch Platz; Paket beschädigt, zu kurz oder in neuerer Ausgabe; zwei Reisen brauchen dasselbe Paket; neue Reise, während geladen wird; Reise gelöscht; Ort in keinem Paket; zweiter Lauf direkt danach; 0, 1 und 300 Reisen.

## Ziele, vor dem Ergebnis festgelegt

- Nach jedem Abbruch liegt entweder ein Ort ganz und geprüft da oder gar nicht. Nie halb, und nie gilt etwas Unklares als geladen.
- Nach dem Aufräumen liegen nur die eigenen Orte auf dem Gerät, dazu die 11 MB. Im schlimmsten Moment höchstens ein Paket und die eigenen Orte.
- Herausnehmen braucht höchstens 50 MB Arbeitsspeicher, egal wie groß das Paket ist.
- Auf dem iPhone später: erstes Bild höchstens 2 Sekunden nach dem Antippen, im Flugmodus genauso. Das kannst du nicht messen; sag, wovon es abhängt.

Erreichst du ein Ziel nicht, schreib die echte Zahl hin und woran es liegt.

## Ablage

`handoffs/apple-paket/`, ein Pull Request „Teil 56 · …“, eine Runde. `PLAN.md` höchstens zwei Seiten, der Rest ist Code mit Tests. Nichts hochladen, nichts bei App Store Connect anlegen, keinen Lauf auslösen.
