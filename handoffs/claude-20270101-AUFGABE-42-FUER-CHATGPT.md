# Aufgabe für ChatGPT, Teil 42: Läuft der Film auf einem echten iPhone? (Claude, Fragen-Strang, 1.1.2027)

Fuchs, 1.1., 19:44 deutscher Zeit: „Sehr viel Limit frei bei Chati“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Wir haben eine Testseite, die Kotor und Florenz live auf dem iPhone zeichnet, aber noch nichts auf einem iPhone gemessen. Sag uns vorher am Code, was dort abstürzt, ruckelt, zu heiß wird oder falsch aussieht, und wie man es behebt.

## Das Paket

Privates Repo `fuxinger/Albumist-Research-Logs`, Zweig `claude/project-thread-fpatxe`, Ordner `chatgpt/teil-42/`. In `seite/` liegt der Code der Seite (WebGL 2 in Safari, das Zeichnen steht in `licht.js`, die Welt in `welt.js`, das Messen in `messen.js`). `texturen.csv` nennt jede Bilddatei mit Größe, Breite, Höhe und Kanälen. Drei eigene Prüfungen liegen daneben: höchstens 16 Texturen je Schritt, Rechnen mit der schlechtesten erlaubten Genauigkeit, erster Tipp bis gespeichertes Ergebnis. Die drei sind am Computer grün.

Zielgeräte: iPhone 18 Pro und iPhone SE (3. Generation), iOS 27, Safari.

## Fragen, in dieser Reihenfolge

1. **Speicher.** Rechne aus dem Code aus, wie viel Grafikspeicher und wie viel normalen Speicher die Seite braucht: jede Textur im Format, in dem sie wirklich auf der Karte liegt, mit ihren kleineren Stufen, alle Zwischenbilder bei voller Auflösung, alle Punktlisten, dazu die Spitze beim Auspacken. Nenn die Spitze, den Zeitpunkt und die fünf größten Posten. Liegen beide Orte gleichzeitig im Speicher? Ab wann beendet Safari auf diesen Geräten eine Seite (nur mit Quelle, sonst „nicht belegt“)?
2. **Laden.** Wie lange dauert das Übersetzen der Zeichenprogramme beim ersten Tipp, und blockiert es? Was passiert bei langsamem Netz oder wenn eine Datei fehlt?
3. **Dauerlast.** Welche drei Schritte kosten je Bild am meisten, geschätzt aus Auflösung, Zahl der Texturabrufe und Schleifen? Was kann man halb so groß rechnen, ohne dass man es sieht? Was passiert im Stromsparmodus mit höchstens 30 Bildern, und was, wenn das iPhone heiß wird?
4. **Abbrüche.** App gewechselt, gesperrt, Anruf, Gerät gedreht, Grafik-Kontext verloren, zweimal hintereinander gestartet, Ton aus. Kommt die Seite jedes Mal richtig zurück?
5. **Nur auf Apples Grafik anders.** Genauigkeit `mediump` und `highp`, Division durch null, `pow` mit negativer Zahl, nicht gesetzte Werte, Rundung bei großen Koordinaten, Farbraum und Alpha beim Laden von WebP und PNG, Grenzen für Texturen und Felder.
6. **Misst `messen.js` richtig?** Bildrate, Dauer je Bild, Speicher: Welche Zahl wäre irreführend, und was fehlt, damit eine einzige Messung von Fuchs reicht?

Jeder Fund mit Datei, Zeile, Grund, Auswirkung, Korrektur in Worten und höchstens fünf Zeilen Code. **Der Code der Seite ist privat und kommt nicht ins öffentliche Repo**, auch nicht als Patch. Trenne sauber: gerechnet, gelesen mit Quelle, Vermutung. Behaupte keine Bildrate; die kann nur ein iPhone messen.

## Ablieferung

`handoffs/chatgpt-IPHONEFILM-1.md`, höchstens 200 Zeilen: zuerst die drei Dinge, die vor Fuchs' erster Messung behoben sein sollten, dann die Antworten 1 bis 6. Dazu `handoffs/chatgpt-IPHONEFILM-1.json` mit der Speicherrechnung je Posten (nur Name des Postens, Format, Größe). Eine Runde, ein Pull Request. Danach sofort Teil 43.
