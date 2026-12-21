# A139 klein: Anleitung für die Beschriftung

Du siehst Fotos, meist von Reisen, in Bögen zu neun Feldern, die Nummer steht links über jedem Foto. Entscheide **für jedes Foto einzeln und für jedes
Thema der Liste**. Leitfrage: *Würde ein normaler Mensch dieses Foto in einem Album mit diesem Namen erwarten?*

- **j** (ja): Das Thema ist Hauptmotiv oder gut sichtbarer, wesentlicher Teil des Fotos.
- **u** (unklar): Es ist da, aber nur klein oder im Hintergrund, oder du kannst es nicht sicher erkennen.
- **nein** (weglassen): Es ist nicht da.

Mehrere Themen je Foto sind normal. Nur das Bild zählt, nicht Nachbarfotos, Vermutungen oder bekannte Orte. Abbildungen (ein Hund auf
einem Plakat) zählen nicht als das Ding selbst.

| Kürzel | Thema | ja heißt |
|---|---|---|
| meer | Meer | Meer, Strand oder Küste, auch Steilküste; ein erkennbarer See ist es nicht; ist die Art des Gewässers nicht erkennbar, meer=u und seen=u |
| berge | Berge | Berge, Felswände, Gletscher, deutliche hohe Hügel; Klippen am Meer sind u |
| seen | Seen | See, Teich, Stausee; ein Fluss ist es nicht |
| wald | Wald | Wald oder dichter Baumbestand, nicht einzelne Bäume oder Parkbäume |
| sonne | Sonnenuntergang | Auf- oder Untergang: Sonne am Horizont oder deutlich gefärbter Himmel |
| sehen | Sehenswürdigkeiten | Denkmal, Statue, Ruine, Tempel, Schloss oder ein Bauwerk, das auffällig oder repräsentativ ist; schlichte alte Häuser u; reine Naturziele nicht |
| archi | Architektur | Gebäude, Brücke, Turm, Kirche oder ein Innenraum als Bauwerk ist Hauptmotiv |
| kunst | Kunst | Gemälde, Skulptur, Wandbild, Graffiti, Ausstellungsstück; Deko- und Gartenfiguren u |
| essen | Gerichte | angerichtetes Essen, Kuchen, Eis; nicht verpackte Ware; Getränke allein nicht |
| boote | Boote | Boot oder Schiff |
| flug | Flugzeuge | Flugzeug, auch Flügel aus dem Kabinenfenster |
| zug | Züge | Zug, Straßenbahn, U-Bahn; leere Gleise oder Bahnhof ohne Zug sind u |
| hund, katze, pferd, vogel | Tiere | echtes Tier dieser Art |
| auto | Autos | Pkw, auch Geländewagen, Rennwagen, Kleintransporter und Großaufnahmen davon; Lkw und Busse nicht; große Kastenwagen u |
| motorrad, fahrrad | Zweiräder | Motorrad oder Roller; Fahrrad |
| blumen | Blumen | Blüten |
| beleg, ticket, karte, dokument, schild | Störer | Das Foto wurde **wegen des Textes** gemacht: Kassenbon; Fahrkarte, Eintrittskarte, Bordkarte; Speisekarte; Schriftstück, Plan, Bildschirm; Schild, Tafel, Aushang; Schrift am Rand oder an einem Laden ist u |
| mensch | Menschen | Eine oder mehrere Personen sind Hauptmotiv oder mindestens ein Drittel so hoch wie das Bild; Zuschauer und Passanten im Hintergrund u |

**Ausgabe:** genau eine Zeile je Foto, in der Reihenfolge der Bögen, nur ja und unklar nennen, `-`, wenn nichts zutrifft:

```
f0012 meer=j berge=u mensch=j
f0013 -
```

## Fast gleiche Fotos (Pakete „serien“)

Jede Reihe eines Bogens ist eine Serie mit drei Fotos A, B und C, kurz nacheinander auf derselben Reise gemacht. Entscheide für jedes der drei
Paare ab, bc und ac. Leitfrage: *Würde ein normaler Mensch nur eins der beiden ins Album nehmen, weil sie fast dasselbe zeigen?*

- **j** (ja): dasselbe Motiv in fast gleicher Ansicht; kleine Unterschiede in Haltung, Zoom, Winkel oder Licht zählen nicht.
- **n** (nein): anderes Motiv oder deutlich andere Ansicht desselben Motivs, sodass beide ins Album gehören.
- **u** (unklar): Du würdest beides verstehen.

Ausgabe: eine Zeile je Serie, alle drei Paare nennen: `s0012 ab=j bc=n ac=n`

## Dritte Meinung (Pakete „streit“)

Die Datei `fragen.txt` nennt je Foto oder Serie nur die Felder, über die zwei Beschrifter uneinig waren, ohne ihre Antworten. Entscheide genau diese
Felder nach denselben Regeln und nenne sie alle, auch „n“: `h0012 berge=n meer=j`
