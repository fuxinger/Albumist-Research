# Aufgabe für ChatGPT, Teil 60: Bäume, die man am Umriss erkennt (Claude, Fragen-Strang, 2.1.2027)

Dritte der drei Aufgaben vom 2.1., 09:22 (siehe Teil 58).

**Auftrag in einem Satz:** Schreib ein Programm, das zwanzig Baumarten mit ihrer echten Gestalt baut, so sparsam, dass Zehntausende davon auf einem iPhone flüssig laufen.

## Warum

Die Toskana erkennt man an Zypressen, Rom an Schirmkiefern, Griechenland an Olivenbäumen, Thailand an Palmen. Wir wissen oft, welche Art wo steht und wie hoch sie ist. Gezeichnet werden heute aber nur wenige Grundformen: runde Krone, Nadelbaum, schlanke Säule, Schirm, Palme. Aus der Nähe sieht ein Wald deshalb überall gleich aus.

## Die zwanzig

Zypresse, Schirmkiefer (Pinie), Waldkiefer, Fichte, Tanne, Lärche, Zeder, Eiche, Steineiche, Korkeiche, Buche, Birke, Platane, Linde, Pappel (Säulenform), Olive, Dattelpalme, Kokospalme, Eukalyptus, Mangobaum. Je Art drei Lebensalter und mindestens sechs verschiedene Einzelbäume, denn zwei gleiche nebeneinander fallen sofort auf.

## Was das Programm macht

1. **Der Bauplan je Art:** Höhe, Breite der Krone, wo sie beginnt, Umriss, Dichte, wie viel Himmel durchscheint, Farbe von Blatt, Unterseite und Rinde, und wie sich das übers Jahr ändert. Jede Zahl mit Fachquelle (Forst, Botanik) und Spanne. Geschätztes heißt „geschätzt“.
2. **Der Baum in vier Stufen:** ganz nah höchstens 4.000 Dreiecke, mittel 600, fern 60, sehr fern eine Farbe mit Umriss. Der Wechsel zwischen den Stufen ist beim Näherkommen nicht zu sehen. Ausgabe als einfache Zahlenfelder (Punkte, Flächen, Farben), dazu glTF zum Ansehen.
3. **Licht:** je Baum eine einfache Angabe, wie dunkel es innen ist und wie viel Sonne durch die Krone auf den Boden fällt. Unser Zeichner rechnet Licht und Schatten selbst.
4. **Wind:** für jeden Punkt, wie stark er sich bewegt. Ruhig, kein Gummi.
5. **Derselbe Startwert ergibt immer denselben Baum.**

Python mit numpy, ohne fremde Modelle. Freie Modelle darfst du ansehen, aber nicht nachbauen; Fotos und Messungen nur mit CC0, gemeinfrei oder CC BY. Passend zu unserer Baumliste: privates Logs-Repo, `main`, `a231r/programm/regeln/baumart.py`, `stadtbaum.py` (Nummern der Wuchsformen und Halbmesser) und die Zeichnung in `welt/welt3.isph`.

## Ziele, vor dem Ergebnis festgelegt

- **Umriss:** Gegen mindestens zehn echte freie Fotos je Art, die du beim Bauen nicht benutzt hast, liegen Breite zu Höhe, Beginn der Krone und Schwerpunkt innerhalb der Spanne der echten Bäume, bei mindestens 17 von 20 Arten.
- **Erkennbar:** Ein einfacher Vergleich nur nach dem schwarzen Umriss ordnet mindestens 80 % der gebauten Bäume der richtigen Art zu. Verwandte, die auch Menschen am Umriss nicht trennen, nennst du vorher, nicht nachher.
- **Sparsam:** ein Wald mit 50.000 Bäumen in gemischten Stufen höchstens 3 Millionen Dreiecke im Bild und 40 MB.
- **Stufenwechsel:** Der Umriss ändert sich an der Wechselstelle um höchstens einen Bildpunkt.

Erreichst du ein Ziel nicht, schreib die echte Zahl hin und woran es liegt.

## Ablage

`handoffs/baumformen/`: Programm, Tests, `baeume.json` mit allen Werten und Quellen, `BERICHT.md` mit höchstens zwei Seiten und eine Übersicht aller zwanzig als Strichumriss (SVG, selbst gezeichnet). Keine fremden Fotos ins Repo. Ein Pull Request „Teil 60 · …“, eine Runde.
