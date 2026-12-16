# A156-WARST-DU-DABEI/r1: Sollwerte für die Rückfrage „Warst du dabei?“ (Claude, Fragen-Strang)

Stand 16.12.2026, 20:10 deutscher Zeit. App-main @88b43aac (App-Code wie @2f32abce, nur Doku danach).
Geschrieben vom Fragen-Strang statt von ChatGPT: ChatGPT steht seit 16.12. ~19:59 im Limit (Fuchs: „Chatgpt hat das
Limit erreicht und steht erstmal komplett.“, „Wir können nur hier weitermachen“, „Chatgpt wird es nicht lesen“).
Unabhängig vom Bau: geschrieben vor jedem Code, ohne Blick in einen Entwurf des Bau-Strangs (E30-51: kein Tor, ersetzt
weder Fable noch Tests; jede Abweichung wird ein Befund mit Test). Zahlen aus `docs/DECISIONS.md` (P1-14, Zeile 67) und
`TripDetector.swift:347–354` (schnellste Reisezeit: Flugzeug 900 km/h plus 30 Minuten, über Land 250 km/h, das
Schnellere zählt).

## Fuchs' Regel (E30-76, 16.12.2026 19:29, Wortlaut der Option)

„Albumist schlägt die Reise vor und fragt nach. Bei „Nein“ bleibt das Album, aber Atlas, Pass und Zuhause zählen es
nicht.“ Dazu E30-53 „Nie ausblenden, nachfragen“.

Warum eine Frage nötig ist: Die Fotos allein zeigen nicht, wer gereist ist. Apple bietet keine öffentliche Schnittstelle,
die sagt, ob ein Foto aus der geteilten iCloud-Mediathek stammt oder wer es beigetragen hat (Apple Developer Forums,
Thread 833093, angenommene Antwort eines Apple-Ingenieurs; abgerufen 16.12.2026).

## Begriffe

- **Reise R**: ein Reise-Vorschlag, wie die Erkennung ihn heute bildet (mit Tagesausflügen), erstes Foto `a`, letztes
  Foto `z`; Reisetage sind die Kalendertage (Ortszeit) von `a` bis `z`.
- **Heimfoto**: ein Foto mit Ort im Zuhause-Bereich (bestätigt oder erkannt, wie heute).
- **Inneres Heimfoto**: Heimfoto mit Zeit strikt zwischen `a` und `z`. **Randfoto**: Heimfoto am ersten Reisetag vor `a`
  oder am letzten Reisetag nach `z`.
- **Erreichbar**: Zwischen einem Heimfoto und dem zeitlich nächsten Reisefoto davor oder danach liegt mindestens die
  schnellste Reisezeit für die Entfernung (wie P1-14). Sonst **unerreichbar**.
- **Fern**: Mittelpunkt der Reise mehr als 300 km vom Zuhause (Grenze „weit von zu Hause“ aus P1-14).

## Sollwert 1: Wann die Frage kommt

Die Frage kommt, sobald eine der drei Bedingungen gilt:

- **F1 Ortssprung an einem Tag:** R liegt an einem Kalendertag, und an diesem Tag gibt es ein Heimfoto, das zum
  nächsten Reisefoto davor oder danach unerreichbar ist.
- **F2 Ferner Tagesausflug mit Heimfotos davor und danach:** R liegt an einem Kalendertag, ist fern, und am selben Tag
  gibt es Heimfotos vor `a` und nach `z`.
- **F3 Mehrere Tage mit Heimfotos:** R dauert mindestens zwei Kalendertage, und innere Heimfotos gibt es an mindestens
  zwei verschiedenen Tagen und an mindestens einem Drittel der Reisetage (aufgerundet).

Die Frage kommt nicht:

- **N1** nur Randfotos, alle erreichbar (Abflug- und Ankunftstag, auch mit dem Flugzeug);
- **N2** innere Heimfotos an nur einem Tag einer mehrtägigen Reise (P1-14: zugeschickt), erreichbar oder nicht;
- **N3** Tagesausflug bis 300 km mit erreichbaren Heimfotos davor und danach;
- **N4** keine Heimfotos zwischen dem ersten und letzten Reisetag;
- **N5** Orte unter „Andere Orte“ (Eltern, Zweitwohnung, Arbeit): dort entsteht keine Reise, also keine Frage.

Die Frage ändert nicht, ob und wie R entsteht: Grenzen, Fotos und Teilung der Reise bleiben wie heute (P1-14 unverändert).

## Sollwert 2: Was „Ja“ und „Nein“ ändern

| | „Ja“ (wie heute) | „Nein“ |
|---|---|---|
| Album | bleibt, als Reise | bleibt mit allen Fotos von R |
| Atlas, Pass (Länder, Städte, Stempel) | zählen R | zählen R nicht |
| Zuhause-Erkennung | Reisetage zählen als weg von zu Hause; die fernen Fotos als Anwesenheit dort | Reisetage zählen als zu Hause; die fernen Fotos zählen nirgends als Anwesenheit (kein gewohnter Ort, kein Zuhause-Kandidat aus ihnen) |
| „Bist du hier öfter?“ (R1, E30-58, E30-73) | der Aufenthalt zählt als Ankunft | zählt nicht als Ankunft |
| innere Heimfotos | gelten als zugeschickt (P1-14) | gelten als eigene Fotos von zu Hause |

## Sollwert 3: Fälle

Kunstwelt wie Fables Nachstellung (`BoundaryPanelExportTests`): Zuhause 20° N 10° O; fern 30° N 10° O (rund 1.112 km,
schnellste Reisezeit rund 1 h 44 min); nah 21,2° N 10° O (rund 133 km); mittel 23,6° N 10° O (rund 400 km). Zeiten in
Ortszeit; „Reise heute“ ist das, was die Erkennung auf App-main liefert (Fable: Fall 1–3 nachgestellt).

| Fall | Fotos | Reise | Frage | nach Regel |
|---|---|---|---|---|
| 1 Fable „fremde Reise“ | 120 Tage je 18:00 und 18:07 zu Hause; an 9 dieser Tage je 12 Fotos 09:00–12:40 fern (alle 20 Minuten) | ja, 9 Tage, 108 Fotos | ja (innere Heimfotos an Tag 1–8) | F3 |
| 2 Fable „Ortssprung“ | 12:00 zu Hause, 12:05–12:10 sechs Fotos fern, 12:20 zu Hause | wie heute (mit R2 ab 5 Aufnahmen ein Vorschlag) | ja | F1 |
| 3 Fable „zugeschickt“ | 08:00 zu Hause, 10:00–11:45 acht Fotos fern, 18:00 zu Hause (beides erreichbar) | wie heute | ja | F2 |
| 4 Geteilte Mediathek, Fuchs reist | 7 Tage fern 09:00–20:00; an 5 dieser Tage 19:00 ein Heimfoto der Familie | ja, eine Reise | ja; Fuchs tippt „Ja“, alles wie heute | F3 |
| 5 Geteilte Mediathek, Familie reist | dieselben Fotos wie Fall 4, die Familie war fern | ja, eine Reise | ja; Fuchs tippt „Nein“: Album bleibt, Atlas und Pass ohne R | F3 |
| 6 P1-14 „Rom-Woche“ | 7 Tage fern; an Tag 4 drei Heimfotos 13:20, 14:00, 18:00 zwischen Reisefotos | ja, eine Reise (P1-14) | nein | N2 |
| 7 Flug am Anreisetag | Tag 1 08:00 und 09:00 zu Hause, ab 13:00 fern; Tag 5 bis 18:00 fern, 23:30 zu Hause | ja, 5 Tage | nein | N1 |
| 8 Tagesausflug mit dem Auto | 08:00 zu Hause, 10:00–16:00 zehn Fotos nah, 19:00 zu Hause | wie heute (Tagesausflüge) | nein | N3 |
| 9 Ferner Tagesausflug (Dienstreise) | 06:00 zu Hause, 09:00–17:00 zehn Fotos mittel, 21:00 zu Hause | wie heute | ja; „Ja“ lässt ihn wie heute | F2 |
| 10 Lange Reise, zwei zugeschickte Tage | 14 Tage fern; an Tag 5 und Tag 11 je ein Heimfoto 19:00 | ja, eine Reise | nein (2 von 14 Tagen, unter einem Drittel) | N2 |
| 11 Kurzreise, zwei Abende zu Hause | Tag 1 bis 3 fern 10:00–20:00; Tag 1 und Tag 2 je 21:00 ein Heimfoto | wie heute | ja | F3 |
| 12 Reise ohne Heimfotos | 5 Tage fern, keine Fotos zu Hause | ja | nein | N4 |
| 13 Ort unter „Andere Orte“ | wie Fall 4, der ferne Ort ist als „Eltern“ eingetragen | keine Reise | nein | N5 |

Für jeden Fall mit Frage zusätzlich „Nein“ prüfen: Album da; Atlas, Pass und Zuhause-Erkennung nach Sollwert 2;
„Bist du hier öfter?“ zählt keine Ankunft. Fall 9 zeigt den Preis der Regel: Echte ferne Tagesausflüge bekommen die
Frage (ein Tipp); das folgt E30-53. Fall 4 und Fall 5 sind aus den Fotos nicht zu unterscheiden, darum die Frage.

## Fragen an Fuchs (nicht Teil der Sollwerte; mit dem Entwurf von Design, E30-76 ist eine neue Anzeige)

1. Gilt ein „Nein“ auch in späteren Analysen, und wo ist es sichtbar und änderbar (wie E30-59)? Empfehlung: Es gilt für
   dieselben Fotos weiter; im Album steht „Nicht deine Reise“ mit „Doch dabei gewesen“.
2. Wo steht ein „Nein“-Album: unter „Reisen“ oder nur bei den Alben? Empfehlung: nur bei den Alben, nicht unter „Reisen“
   und nicht im Film.
3. Was gilt, solange die Frage nicht beantwortet ist? Empfehlung: wie heute (zählt als Reise), die Frage bleibt am
   Vorschlag sichtbar.

## Für den Bau (Kerntests)

Jede Zeile der Tabelle ein Kerntest auf Linux, wo möglich über die Grenzfälle der App (`BoundaryPanelExportTests`);
zuerst rot gegen den heutigen Stand (die Frage gibt es noch nicht), dann grün. Fable prüft den geänderten Teil (E30-19).
Abweichungen von diesen Sollwerten nennt der PR; geändert werden die Sollwerte nur mit Begründung hier, nie still.
