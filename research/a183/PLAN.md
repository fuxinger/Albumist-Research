# A183: Findet Albumist mehr richtige Fotos je Album, ohne ein einziges Foto neu zu lesen?

Fassung 2 · 23.12.2026 · Strang „Bilderkennung gegen Apple auswerten“ · Auftrag Fuchs 23.12., 01:31: Tipp „Ja, vorbereiten“ (E30-122): „Ich lerne sie mit mehr
Fotos und zeige dir vorher und nachher je Album. In die App kommt sie erst mit deinem Ja.“

Grundlage ist der Modelltest A139 (`research/a139/klein`): Apples Bilderkennung reicht, aber unsere Regel ist zu streng. Heute kommt ein Foto erst ins Album, wenn eins
von wenigen Labels mindestens 0,8 hat. Von 100 Waldfotos findet Albumist so 2, von 100 Architekturfotos 4.

**Stufe 1 (dieser Plan):** eine neue Regel nur aus den Werten, die Albumist je Foto schon speichert (Labels ab 0,1, „sicher“, `isUtility`, Ästhetik). Kein Foto wird neu gelesen,
kein Akku, kein Netz. **Stufe 2** (Apples Fingerabdruck dazu, jedes Foto noch einmal lesen) wird nur als Ausblick gemessen, nicht vorgeschlagen.

## Die Regel (`albumregel.py`, `regel.json`)

Je Album eine kleine Tabelle: rund 5 bis 95 Labels mit je einem Gewicht, dazu das höchste der heutigen Labels und eine Achse. Die Summe über der Schwelle heißt „gehört ins Album“.
Bäume und größere Modelle wurden an den alten Fotos probiert und bringen kaum etwas dazu („Vorproben“).

Gleiche Form für die **Störer-Regel** (Schilder, Dokumente, Tickets, Belege, Speisekarten: schlechtes Titelbild, nicht in den Film).

## Die Fotos

| Menge | Woher | Zahl | Wofür |
|---|---|---|---|
| Reisefotos A139 | 300 YFCC-Konten, von zwei bis drei Beschriftern beschriftet | 2.997 | Lernen, Überkreuz-Probe, Schwellen |
| COCO, Störer-Sammlung | aus A139 | 33.832 | Lernen |
| Open Images | Prüf- und Testteil, Labels von Menschen bestätigt oder verneint, höchstens drei Fotos je Fotograf und Motiv (`oi_liste.py`) | 7.869 | Lernen, falls es hilft |
| Reisefotos ohne Beschriftung | 300 weitere YFCC-Konten | 2.998 | Lernen über einen Lehrer, falls es hilft |
| **Prüfteil, Reisen** | **200 neue YFCC-Konten**, je zehn zufällige Fotos einer Reise | **1.997** | falsche Fotos, gefundene Fotos häufiger Motive |
| **Prüfteil, seltene Motive** | je rund 50 Bilder für elf Motive aus Open Images, andere Fotografen als beim Lernen | **541** | gefundene Fotos seltener Motive |

- Der Prüfteil von A139 ist verbraucht und zählt hier zum Lernen. Der neue Prüfteil besteht aus den Konten 301 bis 500 derselben zufälligen Reihenfolge (`ziehen.py`).
- **Niemand auf beiden Seiten, soweit bekannt.** Reisekonten und Fotografen sind je Quelle getrennt. Zwischen den Quellen half ein Abgleich der Fotonummern: 297 Lernfotos von Menschen, die auch
  im Prüfteil fotografierten, fallen vor dem Lernen weg, dazu 101 von Menschen aus den beschrifteten Reisefotos, damit niemand in zwei Falten steht (`ausschluss.py`, `ausschluss.tsv`).
  Nur 7.456 von 36.422 Fotografen ließen sich zuordnen; einzelne Überschneidungen können bleiben.
- Kopien mit gleichen Bildpunkten sind entfernt; fast gleiche Fotos (Fingerabdruck-Abstand höchstens 0,40) fallen vor dem Lernen weg, immer auf der Lernseite (`sammeln.py nahe`).
- **Beschriftung** nach den unveränderten Regeln von A139, blind und gemischt, bevor ein Apple-Wert vorlag: der erste sah alles, ein zweiter ein Drittel, ein dritter entschied
  286 von 23.140 Feldern. Kein Ja stand gegen ein Nein, Kappa je Motiv 0,85 bis 1,0. 100 untergemischte Fotos aus A139 bekamen dieselbe Beschriftung wie damals (2.561 von
  2.600 Feldern, kein Ja gegen Nein). **Sehenswürdigkeiten und Architektur**, die in A139 kein Urteil trugen, bestehen jetzt die Probe gegen Menschen: 14 von 14 und 13 von 14
  bestätigte Fotos gesehen (das vierzehnte „unklar“), je 1 von 10 verneinten als ja. In A139 zählte dafür ein einzelnes Label wie „Gebäude“, das nur sagt, dass irgendwo eins steht.
- Alles CC BY, CC BY-SA oder ohne bekannte Rechte. Im Repo stehen nur Kennungen, Adressen, Lizenzen, Prüfsummen und Werte. Keine Fotos von Fuchs.

## Lernen (`lernen.py`), sieht den Prüfteil nie

1. Kandidaten sind Labels, die auf mindestens 15 Reise- oder COCO-Fotos gespeichert wären. Eine L1-Dämpfung wählt je Album wenige aus, eine zweite Rechnung gewichtet nur diese neu.
   Ein Reisefoto zählt so viel wie fünf COCO-Bilder.
2. Alles fünffach überkreuz; ganze Konten bleiben zusammen, auch beim Lehrer.
3. „Unklar“ (klein, im Hintergrund, nicht sicher) lernt mit Gewicht 0,3 als „gehört nicht ins Album“.
4. **Welche Fotos beim Lernen helfen,** entscheidet die mittlere Präzision auf den beschrifteten Reisefotos, für alle Alben mit mindestens 40 richtigen gemeinsam: Open Images mit Gewicht 0, 1 oder 3;
   Reisefotos vom Lehrer (alle 1.303 Labels und Fingerabdruck) mit Gewicht 0 oder 2,5. Gewählt wird die einfachste, die höchstens 0,5 Punkte unter der besten liegt.
5. **Die Schwelle** ist die kleinste, die überkreuz alles einhält:
   - höchstens **2 falsche je 1.000 Reisefotos** ohne das Motiv, bei den elf seltenen Motiven (Seen, Sonnenuntergang, Gerichte, Flugzeuge, Züge, Tiere, Zweiräder) höchstens **1 je 1.000**.
     Albumist legt ein Album ab 15 Fotos und 2,5 je 1.000 an: Darunter macht eine Regel aus Fehlern allein in der Regel kein Album.
   - höchstens 2 falsche je 1.000 COCO-Bilder ohne das Motiv
   - **höchstens 2 von 100 Bildern jedes anderen COCO-Motivs** (mit mindestens 100 Bildern), damit nicht Hunde das Album „Katzen“ füllen; bei Pferden dasselbe für Kühe
   - mindestens 60 von 100 Reisefotos im Album zeigen das Motiv klar; ist das nicht zu erreichen, kommen weniger als zehn hinein
6. **Störer:** überkreuz höchstens 20 je 1.000 gute Reisefotos verloren (heute sind es 53). Jede Art zählt nach der Wurzel ihrer Zahl, sonst entscheiden die vielen Schilder allein.

## Prüfen (`pruefen.py`), genau einmal

Verglichen wird die neue Regel mit der App von heute, je Album, mit 99-%-Intervallen aus 10.000 Ziehungen über ganze Konten, weil 20 Alben nebeneinander stehen. Fehlt mehr als 1 % der
Prüffotos, wird nichts gerechnet; ein vorhandenes Ergebnis überschreibt das Programm nicht, und es hält die Prüfsummen von Regel und Werten fest.

**Ein Album wird zum Umstellen vorgeschlagen, wenn alles zutrifft** (vor dem Ergebnis festgelegt):

| Bedingung | Neun häufige Motive | Elf seltene Motive |
|---|---|---|
| findet mindestens 10 von 100 richtigen Fotos mehr, untere Grenze über 0 | auf den Reisefotos | auf Reisefotos und dem Satz seltener Motive zusammen (45 bis 80 richtige) |
| falsche Fotos auf den Reisefotos | höchstens 4 je 1.000 | höchstens 2,5 je 1.000 |
| Album stimmt | mindestens 85 von 100 eindeutigen Fotos richtig, oder so gut wie heute | auf den Reisefotos mehr richtige als falsche |
| fremde Motive | – | im Satz seltener Motive höchstens 2 von 100 Fotos ohne das Motiv und höchstens 3 je anderem seltenen Motiv (rund 50) |
| Motiv klar zu sehen, sobald das Album 20 Reisefotos hat | mindestens 50 von 100, oder so gut wie heute | ebenso |

„So gut wie heute“ zählt nur, wenn das Album von heute mindestens 20 Fotos zum Vergleichen hat. Sonst bleibt das Album, wie es ist. Schwellen, Gewichte und Bedingungen ändern sich nach dem Ergebnis
nicht mehr. „Seen“ hat nur 48 richtige Fotos und in den Vorproben kaum Gewinn: Das Album bleibt voraussichtlich, wie es ist.

**Störer:** umstellen, wenn sicher weniger gute Reisefotos als Störer gelten (untere Grenze über 0), höchstens zwei Dokumente, Belege, Tickets oder Speisekarten weniger erkannt werden als heute (24 gibt es) und
alle Störer zusammen nicht seltener. Die neue Regel gilt nur für die Auswahl schöner Fotos (Titelbild, Film). **Von welchen Fotos die App Text liest, bleibt bei der Prüfung von heute.**

**Danach, nur beschreibend:** die Regel mit Fingerabdruck (Ausblick Stufe 2); für Wald, Seen, Sonnenuntergang, Sehenswürdigkeiten, Architektur und Kunst zusätzlich Alltagsbilder: die
neue Regel läuft über die COCO-Bilder, von den gefundenen werden je Motiv bis zu 40 blind beschriftet (für diese Motive hat COCO keine Angaben, sie waren nie Teil des Lernens).

## Mac (`a183-apple.yml`)

Programm und Schritte wie im eingefrorenen Lauf von A139. Vier Teile zu rund 14 Minuten, immer nur ein Mac, erst nach dem Wort des Fragen-Strangs, und vor jedem Teil wartet ein Linux-Rechner, bis kein Auftrag der
App auf einen Mac wartet und höchstens einer läuft. Nach `ende` wird keiner mehr bestellt; ein schon bestellter kann bis rund 45 Minuten danach laufen. Auf jedem Mac dieselben 50 Anker-Bilder:
Weichen sie von A139 ab, wird nicht gelernt. Dazu einmal 1.000 Reisefotos aus A139 auf **macOS 26**: Eine Regel trägt
dort, wenn sich höchstens zwei Fotos oder 10 % ihres Albums ändern; sonst gilt auf iOS 26 für dieses Album die Regel von heute weiter.

## Was dieser Test nicht sagt

- Er misst auf Reisefotos fremder Menschen aus den Jahren 2005 bis 2014 in kleiner Größe, nicht auf Fuchs' Mediathek und nicht auf einem iPhone. Ob das iPhone dieselben Labels liefert wie ein Mac, zeigt
  erst der Selbsttest.
- Er misst Fotos, nicht Alben: Ab 15 Fotos an fünf Tagen und für höchstens acht Motive legt Albumist ein Album an. Findet es mehr, erscheinen mehr und andere Alben.
- Der Satz seltener Motive zeigt von Menschen bestätigte Bilder, oft deutlicher als der Alltag, und stammt aus derselben Sammlung wie die Open-Images-Lernfotos: Der Gewinn kann etwas zu hoch
  ausfallen. Falsche Fotos misst deshalb zuerst der Reise-Satz.
- Videos, gedreht gespeicherte Bilder (5 der 541) und Fotos ohne gespeicherten Ästhetik-Wert sind nicht eigens geprüft; beim Einbau gilt ohne Wert „nicht utility, Ästhetik 0“.
- Zehn weitere Motive der App (Wildtiere, Restaurants, Sport, Veranstaltungen) bleiben unverändert; für sie gibt es keine Beschriftung.
- Alle Beschrifter sind dasselbe Modell. Gegen gemeinsame Irrtümer stehen die Probe gegen Menschen und COCO.

## Vorproben (nur Fotos aus A139, vor jedem neuen Apple-Wert)

- **Heute** findet die App von 100 richtigen Reisefotos: Meer 32, Berge 27, Seen 24, Wald 2, Sonnenuntergang 37, Sehenswürdigkeiten 11, Architektur 4, Kunst 29, Gerichte 9.
- **Größere Modelle** auf denselben gespeicherten Labels, Mittel aus acht Alben, mittlere Präzision und gefunden von 100 bei 2 falschen je 1.000: Gewichtstabelle 83,0 und 56,8, Bäume 83,3
  und 55,5, Zufallswald 84,2 und 56,4, Tabelle und Zufallswald zusammen 84,6 und 59,5. Nur Kunst gewinnt spürbar (36 → 50 bis 55); dafür ein zweites Modell in der App lohnt nicht.
- **Lehrer:** 60 beschriftete und 180 unbeschriftete Konten brachten etwa die Hälfte dessen, was echte Beschriftung bringt (77,6 → 78,9, echt 80,5).
- **Alltagsbilder:** Die Regel der Generalprobe auf 32.112 COCO-Bildern, je Motiv bis zu 40 ihrer Treffer blind beschriftet (ein Beschrifter). Ja / unklar / nein: Wald 28/12/0,
  Sonnenuntergang 31/9/0, Sehenswürdigkeiten 30/4/6, Architektur 29/7/4, Seen 5/6/2, Kunst 14/16/10. Kunst ist im Alltag die schwächste, nimmt dort aber weniger auf als heute
  (5,7 statt 13,5 je 1.000). Mit der endgültigen Regel wird das wiederholt.
- **Strengere Grenzen nach der unabhängigen Prüfung** (Überkreuz-Probe, vorher → jetzt): Hunde im Album „Katzen“ 16 → 2 von 100, Katzen bei „Hunde“ 8 → 2, Motorräder bei „Fahrräder“ 11 → 2. Preis, gefunden von
  100 auf COCO: Katzen 94 → 84, Hunde 72 → 40, Fahrräder 92 → 82, Pferde 93 → 85. Autos: klar zu sehen 41 → 60 von 100 Fotos im Album (heute 78), weil vorher viele nur im Hintergrund standen.
- **Störer:** heute 53 von 1.000 guten Reisefotos verloren, neu 20. Dabei erkannt, heute → neu: Dokumente auf Reisefotos 26 → 24 von 28, Schilder 56 → 78 von 110; in der Sammlung Belege 19 → 19 von 20,
  Tickets 56 → 56 von 66, Speisekarten 42 → 52 von 61, Dokumente 332 → 339 von 356.

## Unabhängige Prüfung

Runde 1, 23.12., 16:04 bis 16:25, frischer Opus-Agent, Denkstufe max, Commit `1cef42f`: zwei schwere Funde in den Entscheidungsregeln (seltene Alben durften überwiegend falsche Fotos enthalten; Hunde
landeten im Album „Katzen“, ohne dass das Urteil es sah), sechs mittlere, elf kleine. Kein Datenleck im Code, Zahlen unabhängig nachgerechnet. Fassung 2 behebt die schweren und mittleren Funde mit
Tests, bevor es einen Apple-Wert des Prüfteils gibt.

Runde 2, 23.12., 16:38 bis 16:48, frischer Opus-Agent, Denkstufe max, nur die Korrekturen (Commit `4c8113d`): nichts Schweres. Drei mittlere Punkte sind danach mit Tests behoben, ohne weitere Prüfung: höchstens 3
Fotos je fremdem Motiv im Urteil (vorher hätten 8 von 51 Hunden im Album „Katzen“ genügt), eine nicht erreichbare Klarheit füllt kein Album mehr, Kühe zählen bei Pferden als verwandt.
Bekannt und so gelassen: Bei sehr seltenen Motiven kann ein kleines Album auf den Reisefotos bis zu 44 von 100 falsche enthalten (5 richtige, 4 falsche) und trotzdem bestehen; überkreuz waren es 6 zu 1
(Pferde) und 16 zu 2 (Motorräder). Raubkatzen bei „Katzen“ sind nicht messbar, es gibt nur drei Fotos.
