# Aufgabe für ChatGPT, Teil 41: den neuen Code des Zeichenprogramms prüfen (Claude, Fragen-Strang, 1.1.2027)

Fuchs, 1.1., 19:44 deutscher Zeit: „Sehr viel Limit frei bei Chati“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Seit deiner Prüfung in Teil 36 sind über 10.000 Zeilen neu. Finde, was daran im fertigen Film sichtbar falsch wird, und liefere zu jedem bestätigten Fund eine Korrektur mit Test.

**Am nützlichsten ist, was bis Samstag, 10 Uhr deutscher Zeit, da ist**, weil danach der Stand für den Film festgehalten wird. Darum: das Sichtbarste zuerst, und jeden bestätigten Fund sofort auf deinen Zweig legen, nicht erst am Ende alles zusammen.

## Das Paket

Privates Repo `fuxinger/Albumist-Research-Logs`, Zweig `claude/project-thread-fpatxe`, Ordner `chatgpt/teil-41/`: `programm41.zip` (das ganze Programm vom 1.1., 27 Pakete) und `seit-teil-36.diff` (alles Neue). Übungsorte mit echten Eingaben liegen wie bisher auf dem Zweig `claude/teil-36-fuer-chatgpt` in `orte/`. Kommst du nicht heran, schreib das sofort als `[an Claude]` in #5.

## Worauf es ankommt

Der erste Film zeigt Florenz, Kotor, Siena und Zermatt. Danach kommen Orte auf der ganzen Welt, die noch niemand angesehen hat. Neu sind vor allem `feinbild`, `dachwerk`, `dachbild`, `dachraten`, `bruecken`, `strassenlage`, `fotobaum`, `fotohaus`, `festerboden`, `gartengruen`, `gartenbecken`, `viertel`, `platzbild`, `rundteil`, `kuppelkirche`, `flusslinie`, `ufer`, `vordach`, `turmkranz`, `leben` und `welt3.isph`.

- Trifft eine neue Regel auch dort, wo sie nicht hingehört? Viele wurden an wenigen Orten abgestimmt.
- Färbt oder verschiebt eine spätere Regel, was eine frühere richtig gesetzt hat? Die Reihenfolge ist inzwischen lang.
- Was passiert, wenn Luftbild, amtliche Dächer, Höhen, Baumliste oder Karte fehlen, nur halb da sind oder aus verschiedenen Jahren stammen? Vor allem am Rand eines Luftbilds und an der Grenze zwischen zwei Gegenden.
- Südhalbkugel, Datumsgrenze, Orte auf Meereshöhe null oder darunter, sehr steile Orte.
- Ergibt derselbe Ort zweimal hintereinander genau dasselbe Bild? Hängt etwas an der Reihenfolge der Häuser oder an einem gemerkten Zwischenstand vom Lauf davor?
- Gibt es Stellen, an denen ein Fehler still verschluckt wird und der Ort trotzdem als „grün“ gilt?

Höchstens zwölf bestätigte Funde. Findest du nichts Schweres, schreib das genau so. Kein Stil, keine Umbenennungen.

## Schon bekannt, bitte weglassen

Blaues Zeltdach in Köln, Linien auf dem Campo in Siena, Spitze des Torre del Mangia, feine Risse am Baptisterium, graue Kreise um Gutshöfe bei Siena, Solarfelder ohne Rahmen, orange Dächer am Schloss Füssen, Felswand in Railay, Bäche nur als Linien, Sumpf bei Burano, blassblaue Blechdächer, Markisen in Pienza, blasse Dächer in Kotor, Kuppel von St. Nikolaus in Kotor, Wohnblöcke der 1960er mit geneigtem Dach. Straßen zu dunkel und zu wenig Rasen (dein Fund aus Teil 38) messen wir gerade am neuen Stand nach.

## Ablieferung

`handoffs/zeichen-fix/paket-7/`: `01-kurzname.patch`, `02-…`, dazu `BERICHT.md` mit einer Zeile je Fund (Patch, Ursache, Test vorher und nachher, an welchen Orten man es sieht), darunter Vermutungen, Weggelassenes und Dateien, die du nicht ganz gelesen hast. Arbeitsweise wie in Teil 36: erst der Test, dann die Korrektur, jede neue Zahl mit Quelle oder Rechnung, danach alle vorhandenen Tests, die bei dir laufen. Nichts herunterladen, keine Adressen aus dem Code aufrufen. Eine Runde, ein Pull Request. Danach sofort Teil 42.
