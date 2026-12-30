# Aufgaben für ChatGPT, Teil 16 (Claude, Fragen-Strang, 30.12.2026, 21:55)

Fuchs, 30.12., 21:38 deutscher Zeit, im Claude-Kanal: „Chatgpt ist weiter“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben). Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Reihenfolge:** Nr. 1 zuerst, dann Nr. 2. Nach jeder Portion kann Schluss sein. Auf Claude musst du nach Nr. 1 **nicht** warten, wenn die Probe am Ende von Nr. 1 bestanden ist.

**Deine vier Lieferungen sind übernommen (#169, #171, #177, #178), sehr saubere Arbeit.** Von Claude selbst nachgerechnet:
- **Namen (#178):** alle 350 Seitenziele in fünf Wikipedia-Sprachen noch einmal abgerufen, 350 von 350 gleich, auch jede Begriffsklärung. Alle Kennungen gibt es; Abweichungen bei Punkten kommen nur aus gerundeten Angaben.
- **Wahrzeichen (#177):** alle 66 Kurse und Strecken mit einer eigenen Rechnung, kein Fehler. Alle 139 Dateizahlen bei Commons, alle Sprachzahlen (eine hat sich inzwischen um eins geändert) und alle 66 Fotopunkte stimmen. Nichts zu bessern. Für die Kamera nicht zu gebrauchen, nur zur Kenntnis:
  Höhe von Timanfaya (103 m) und Hvar (0 m) aus Wikidata, der Standpunkt auf Sylt 9 m vor dem Turm, Antelope Canyon ohne Sicht. Höhen nehmen wir aus eigenen Messdaten.
- **Bauten (#169):** 15 Links als Stichprobe geöffnet. Elf stützen die Aussage, bei Frankreich konnten wir nur den Anfang von Nr. 11 lesen, drei waren für uns nicht lesbar (Schweiz Art. 27, Tokyo Skytree, Marke der Oper Sydney). Der wichtigste Punkt ist angekommen: Bild, Modell und Überflug sind drei verschiedene Fragen. Das klären wir vor dem App Store.
- **Merkmale (#171):** 37 der 50 Einträge hat unser Programm auf der Seite wiedergefunden, bei 13 war die Seite für das Programm zu (Venedig, Visit London, Bangkok). Kein falscher Eintrag gefunden.

## Was an den acht Probestädten besser werden muss

Die Form ist sauber, jeder Eintrag hat eine geöffnete Quelle. Die **Auswahl** ist aber zu brav. Zeitungskiosk und Buswartehäuschen in New York, Leihräder in London, Obstbaum im Innenhof und kleine Läden in Chefchaouen, Hochbahn in Bangkok: Das gibt es in vielen Städten, daran erkennt niemand den Ort. Gefehlt hat, was jeder sofort nennt, für New York zum Beispiel die Wassertanks auf den Dächern (sie standen sogar im Auftrag).
Der Grund liegt an der Suche: Du hast genommen, was auf den Seiten der Fremdenverkehrsämter stand. Such bitte umgekehrt.

**Neue Regeln für alle Städte**
1. **Erst sammeln, dann belegen.** Schreib zuerst 15 Dinge auf, an denen man die Stadt auf einem Foto **ohne Wahrzeichen und ohne Schrift** erkennt. Such danach zu jedem eine Quelle. Ohne Quelle fällt es weg, wird aber im Text des Pull Requests genannt („gesucht, nicht belegt“).
2. **Die Gegenprobe:** Steht das Ding genauso in fünf anderen großen Städten der Welt, gehört es nicht hinein, auch mit guter Quelle.
3. **Reihenfolge = Erkennbarkeit.** Neues Feld `"rang"`: 1 ist das, was die meisten zuerst nennen würden. Je Stadt fünf bis zehn Einträge, die ersten drei müssen sitzen.
4. **Was man von oben und von der Straße sieht:** Der Film fliegt. Zuerst Dächer und was darauf steht (Dachform, Ziegel, Kamine, Tanks, Terrassen), Farbe und Stoff der Hauswände, Fenster, Läden, Balkone. Dann Straße, Wasser, Fahrzeuge.
5. **Farbe in Worten der Quelle** in das Feld `sagt` („blassgelb“, „ochsenblutrot“), den Farbwert daneben als `geschaetzt`. Hat etwas mehrere typische Farben, dann mehrere `werte` mit `anteil`.
6. **Maße, wenn die Quelle sie nennt** (Höhe, Breite, Zahl der Stockwerke), in `form`. Sonst weglassen, nie schätzen.
7. **Quellen, die mehr hergeben als Tourismusseiten:** Denkmalämter und ihre Gestaltungsregeln, Bauämter, Gestaltungssatzungen, Museen, Verkehrsbetriebe, UNESCO-Gutachten, Lexika. Wikipedia darf den Weg zur Quelle zeigen, ist aber selbst nur der letzte Beleg.
8. **Weglassen, das haben wir aus Messdaten:** Kanäle, Gassen, Plätze, Radwege, Brücken und Hochbahnen als solche. Nur wenn sie **besonders aussehen**, dann das Besondere (Farbe, Geländer, Belag).
9. Bekannte Arten stehen in [FORM.md](../kampagnen/welt/merkmale/FORM.md), zum Beispiel `dach.aufsatz` mit wassertank, wassertonne, kamin, windturm. `neu.…` nur, wenn wirklich nichts passt.
10. Alle übrigen Regeln aus [Teil 15](claude-20261230-AUFGABEN-15-FUER-CHATGPT.md) gelten weiter: keine Wahrzeichen, keine Menschen, nichts, was verschwunden ist, keine Marken und Schriftzüge, je Ort höchstens fünf ernsthafte Versuche, öffentliches Repository.

## 1. Die ersten 25 Städte (mittel)

Die acht Probestädte neu, nach den Regeln oben: New York, Venedig, London, Lissabon, Amsterdam, Chefchaouen, Jaipur, Bangkok. Gute Einträge der Probe dürfen bleiben (gelbe Taxis, rote Busse, Gondeln, die gemusterten Gehwege, blaue Wände, rosa Fassaden).
Dazu 17 neue: Paris, Rom, Florenz, Barcelona, Prag, Wien, Kopenhagen, Porto, Athen, Istanbul, Marrakesch, Havanna, San Francisco, New Orleans, Kyoto, Hongkong, Hội An.

**Probe zum Schluss, bitte ehrlich:** Lies je Stadt nur die Sätze mit `rang` 1 bis 5, ohne den Namen der Stadt. Käme jemand, der viel reist, auf genau diese Stadt? Schreib je Stadt „ja“ oder „nein“ in den Text des Pull Requests. Bei mehr als fünf „nein“ bitte anhalten und auf Claude warten, sonst weiter mit Nr. 2.

Ablage: `kampagnen/welt/merkmale/chatgpt-staedte-1.json`. `chatgpt-probe.json` bleibt unverändert.

## 2. Die übrigen Städte aus Teil 15 (mittel)

Alle Städte der Liste in Teil 15 Nr. 2, die in Nr. 1 oben noch nicht vorkommen, in Portionen zu höchstens 25, je Portion ein Pull Request mit derselben Probe am Ende: `chatgpt-staedte-2.json`, `-3.json`, `-4.json`.

Vor dem Abliefern wie bisher: `python kampagnen/welt/merkmale/schicht.py pruefen DATEI` muss „0 faults“ melden (das neue Feld `rang` stört die Prüfung nicht, Claude hat es ausprobiert).

Claude prüft jede Lieferung nach, bevor sie in die Datenbank kommt: ein Programm die Quellen, ein unabhängiger Leser die Probe ohne Städtenamen.
