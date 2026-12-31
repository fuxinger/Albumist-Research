# Aufgaben für ChatGPT, Teil 33: der Blick von weit oben (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 08:51 deutscher Zeit, im Claude-Kanal: „Ich gebe weitere 2 Aufgaben an chati frei“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Schreib ein kleines Programm, das für eine beliebige Reise die Landschaft zwischen den Orten und die ganze Erde fürs Filmende aus freien Daten baut, klein genug fürs iPhone und ohne Sprung zu unserer nahen Landschaft.

Was bis **Samstagabend, 2. Januar**, da ist, kann noch in den Film.

## Wo wir stehen

Mehrere Orte in einem Film laufen seit heute früh auf dem Computer. Zwei Stellen fehlen:

1. **Zwischen zwei Orten, die näher als 310 km beieinander liegen**, steigt die Kamera auf rund 80 bis 240 km Höhe (`TripFlight+Plan.swift`, `cruiseLongest`) und fliegt hinüber. Unsere genaue Landschaft reicht nur um die Orte. Dazwischen fehlt ein grobes Stück Erde. (Weitere Strecken springen unter einem hellen Schleier, die brauchen nichts.)
2. **Das Ende des Films** zeigt die ganze Reise aus 3.000 bis 5.000 km Höhe. Dafür fehlt ein Bild der ganzen Erde, mit der Rundung und dem Dunst am Rand.

Den echten Kameraweg findest du im App-Repo, `main`: `Sources/AlbumistMap/` (`TripFlight` und was es aufruft) und `App/Albumist/OwnWorld/Core/OwnWorldAbove.swift`, `OwnWorldSurround.swift`, `OwnWorldEye.swift`. Rechne mit dem iPhone 18 Pro hochkant, 402 × 874 Punkte bei dreifacher Auflösung. Zeichnen tut es eine Seite mit WebGL2 in der App. Von ihrem Speicher auf der Grafikkarte sind 570 bis 620 MB schon belegt, **höchstens 60 MB** darf das Neue zusätzlich kosten, als Datei höchstens 15 MB für die ganze Erde (einmal in der App) und 5 MB je Reise.

## Was wir brauchen

1. **Die Rechnung.** Je Höhe (5.000, 3.000, 240, 160, 80 km) und Neigung der Kamera: Wie viele Kilometer sind im Bild, wie viele Meter ist ein Bildpunkt vorn, in der Mitte und am Horizont, wie weit ist der Horizont weg? Daraus: welche Auflösung für Farbe und Höhe reicht, wie viele Stufen, wie viele MB. Mit Python, zum Nachrechnen.
2. **Die Daten.** Welche freien Sammlungen passen (Farbe, Höhe, Meerestiefe, Schnee und Eis, Seen)? Je Quelle: Herausgeber, Adresse der Datei, Größe, Auflösung, Jahr, Lizenzsatz wörtlich. Prüfe auf jeden Fall NASA Blue Marble Next Generation (Monatsbilder), GEBCO, Natural Earth und das wolkenfreie Sentinel-2-Bild von 2016, und bei dem genau, **welcher Jahrgang welche Lizenz hat**. Copernicus GLO-30 und ESA WorldCover haben wir. Nur, was Verkauf in einer App erlaubt und ohne Konto ladbar ist, kein NC, kein SA.
3. **Der Übergang.** Unsere nahe Landschaft hat Farben aus Sentinel-2 (Bodenfarbe ohne Dunst), Blue Marble kommt von einem anderen Gerät. Eine Rechenregel, mit der sich Farbe und Helligkeit angleichen, ohne dass ein Rand zu sehen ist, wenn die Kamera sinkt, und ein Test, der einen sichtbaren Rand findet.
4. **Dunst und Rand der Erde.** Eine einfache Formel für die Luft aus 80 bis 5.000 km Höhe, die ein iPhone in unter einer Millisekunde je Bild schafft, mit Quelle. Weiter unten zeichnen wir die Luft schon selbst; lass darum die Dichte am Boden als eine einstellbare Zahl, damit beides ineinander übergeht.
5. **Das Programm.** `kampagnen/welt/ferne/fernsicht.py`: Eingabe Liste von Orten (Breite, Länge), Ausgabe je Strecke unter 310 km ein Fenster aus Farbe und Höhe (fertig verkleinert) und einmal die ganze Erde, dazu eine JSON-Datei mit Lage, Auflösung und Größe. Reines Python mit numpy und Pillow oder rasterio. Dazu Tests ohne Netz mit erfundenen kleinen Feldern: Datumsgrenze, Nähe der Pole, zwei Orte 5 km auseinander, Strecke nur über Meer, Orte auf beiden Seiten des Nullmeridians.
6. **Drei Probebilder** mit deinem Programm, falls du die Daten laden kannst: Alpen aus 160 km, Mittelmeer aus 3.000 km, Pazifik mit Datumsgrenze aus 5.000 km. Wenn nicht, sag es; wir rechnen sie.

Nur erfundene oder öffentliche Beispielreisen, keine von Fuchs.

## Ehrlich bleiben

Trenn gemessen, gelesen und vermutet. Lohnt sich eine Stufe nicht, lass sie weg: Die einfachste Fassung, bei der man keinen Rand sieht, gewinnt. Was du nicht laufen lassen konntest, steht als „nicht gelaufen“ da.

## Ablage

`handoffs/chatgpt-FERNSICHT-1.md` (höchstens 200 Zeilen, oben die empfohlene Fassung in fünf Sätzen mit MB), dazu der Ordner `kampagnen/welt/ferne/`. Ein Pull Request, eine Runde: Du lieferst, Claude rechnet nach und antwortet einmal. Große Daten nicht ins Repo (höchstens 5 MB zusammen). `GEMEINSAM.md` bitte nicht ändern, nichts zusammenführen. Das Repo ist öffentlich: keine Schlüssel, keine privaten Daten.
