# A183: Findet Albumist mehr richtige Fotos je Album, ohne ein einziges Foto neu zu lesen?

Fassung 1 · 23.12.2026 · Strang „Bilderkennung gegen Apple auswerten“ · Auftrag Fuchs 23.12., 01:31: Tipp „Ja, vorbereiten“ (E30-122): „Ich lerne sie mit mehr
Fotos und zeige dir vorher und nachher je Album. In die App kommt sie erst mit deinem Ja.“

Grundlage ist der Modelltest A139 (`research/a139/klein`): Apples Bilderkennung reicht, aber unsere Regel ist zu streng. Heute kommt ein Foto erst ins Album, wenn eins
von wenigen Labels mindestens 0,8 hat. Von 100 Waldfotos findet Albumist so 2, von 100 Architekturfotos 4.

**Stufe 1 (dieser Plan):** eine neue Regel nur aus den Werten, die Albumist je Foto schon speichert (Labels ab 0,1, „sicher“, `isUtility`, Ästhetik). Kein Foto wird neu gelesen,
kein Akku, kein Netz. **Stufe 2** (Apples Fingerabdruck dazu, jedes Foto noch einmal lesen) wird nur als Ausblick gemessen, nicht vorgeschlagen.

## Die Regel (`albumregel.py`, `regel.json`)

Je Album eine kleine Tabelle: rund 5 bis 70 Labels mit je einem Gewicht, dazu das höchste der heutigen Labels und eine Achse. Die Summe über der Schwelle heißt „gehört ins Album“.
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
- Kein Konto und kein Fotograf liegt auf beiden Seiten; Kopien mit gleichen Bildpunkten sind entfernt, ein Lernfoto weicht dabei dem Prüffoto.
  Fast gleiche Fotos zwischen Lern- und Prüfteil (Fingerabdruck-Abstand höchstens 0,40) werden vor dem Lernen entfernt, wieder auf der Lernseite.
- **Beschriftung** nach den unveränderten Regeln von A139, blind und gemischt, bevor ein Apple-Wert vorlag: der erste sah alles, ein zweiter ein Drittel, ein dritter entschied
  286 von 23.140 Feldern. Kein Ja stand gegen ein Nein, Kappa je Motiv 0,85 bis 1,0. 100 untergemischte Fotos aus A139 bekamen dieselbe Beschriftung wie damals (2.561 von
  2.600 Feldern, kein Ja gegen Nein). **Sehenswürdigkeiten und Architektur**, die in A139 kein Urteil trugen, bestehen jetzt die Probe gegen Menschen: 14 von 14 und 13 von 14
  bestätigte Fotos gesehen (das vierzehnte „unklar“), je 1 von 10 verneinten als ja. In A139 zählte dafür ein einzelnes Label wie „Gebäude“, das nur sagt, dass irgendwo eins steht.
- Alles CC BY, CC BY-SA oder ohne bekannte Rechte. Im Repo stehen nur Kennungen, Adressen, Lizenzen, Prüfsummen und Werte. Keine Fotos von Fuchs.

## Lernen (`lernen.py`), sieht den Prüfteil nie

1. Kandidaten sind Labels, die auf mindestens 15 Reise- oder COCO-Fotos gespeichert wären. Eine L1-Dämpfung wählt je Album wenige aus, eine zweite Rechnung gewichtet nur diese neu.
2. Alles fünffach überkreuz; ganze Konten bleiben zusammen, auch beim Lehrer.
3. **Welche Fotos beim Lernen helfen,** entscheidet die mittlere Präzision auf den beschrifteten Reisefotos, für alle Alben gemeinsam: Open Images mit Gewicht 0, 1 oder 3; Reisefotos
   vom Lehrer (alle 1.303 Labels und Fingerabdruck) mit Gewicht 0 oder 2,5. Sechs Möglichkeiten, eine Entscheidung.
4. **Schwelle „fest“:** überkreuz höchstens 2 falsche je 1.000 Reisefotos ohne das Motiv (und höchstens 5 je 1.000 bei COCO, das viel mehr Tiere, Fahrzeuge und Essen zeigt als eine
   Mediathek). Grund: Albumist legt ein Album ab 15 Fotos und 2,5 je 1.000 an; eine Regel darunter macht aus Fehlern allein in der Regel kein Album. **„locker“:** 5 je 1.000, nur zum Vergleich.
5. Störer: überkreuz höchstens 10 je 1.000 gute Reisefotos verloren (heute sind es 53).

## Prüfen (`pruefen.py`), genau einmal

Verglichen wird „fest“ mit der App von heute, je Album. „Unklar“ beschriftete Fotos zählen weder richtig noch falsch, ihre Zahl steht dabei. 99-%-Intervalle, 10.000 Ziehungen über
ganze Konten, weil 20 Alben nebeneinander stehen.

**Ein Album wird zum Umstellen vorgeschlagen, wenn alles zutrifft** (vor dem Ergebnis festgelegt):

- Es findet mindestens 10 von 100 richtigen Fotos mehr als heute, untere Grenze über 0. Gemessen auf den Reisefotos; hat ein Motiv dort weniger als 40 richtige, auf dem Satz seltener
  Motive (mindestens 30).
- Auf den Reisefotos höchstens 5 falsche je 1.000.
- Bei mindestens 40 richtigen Reisefotos: mindestens 85 von 100 Fotos im Album stimmen, oder mindestens so viele wie heute.

Sonst bleibt das Album, wie es ist. Schwelle, Gewichte und Bedingungen ändern sich nach dem Ergebnis nicht mehr.

**Störer:** umstellen, wenn sicher weniger gute Reisefotos als Störer gelten (untere Grenze über 0) und höchstens 5 von 100 Störern weniger erkannt werden als heute.

**Danach, nur beschreibend:** die Regel mit Fingerabdruck (Ausblick Stufe 2); für Wald, Seen, Sonnenuntergang, Sehenswürdigkeiten, Architektur und Kunst zusätzlich Alltagsbilder: die
neue Regel läuft über die COCO-Bilder, von den gefundenen werden je Motiv bis zu 40 blind beschriftet (für diese Motive hat COCO keine Angaben, sie waren nie Teil des Lernens).

## Mac (`a183-apple.yml`)

Programm und Schritte wie im eingefrorenen Lauf von A139. Vier Teile zu rund 14 Minuten, immer nur ein Mac, erst wenn die App keinen braucht, nur nachts. Auf jedem Mac dieselben 50 Anker-Bilder:
Weichen sie von A139 ab, wird nicht gelernt. Dazu einmal 1.000 Reisefotos aus A139 auf **macOS 26**: Liefert das ältere System andere Labels, zeigt derselbe Vergleich, ob die Regel dort
trägt. Trägt sie dort nicht, gilt auf iOS 26 die Regel von heute weiter.

## Was dieser Test nicht sagt

- Er misst auf Reisefotos fremder Menschen aus den Jahren 2005 bis 2014 in kleiner Größe, nicht auf Fuchs' Mediathek und nicht auf einem iPhone. Ob das iPhone dieselben Labels liefert wie ein Mac, zeigt
  erst der Selbsttest.
- Er misst Fotos, nicht Alben: Ab 15 Fotos an fünf Tagen und für höchstens acht Motive legt Albumist ein Album an. Findet es mehr, erscheinen mehr und andere Alben.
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
- **Störer:** heute 53 von 1.000 guten Reisefotos verloren; gelernt rund 10 bei gleich vielen erkannten Störern.
