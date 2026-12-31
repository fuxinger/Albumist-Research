# Aufgaben für ChatGPT, Teil 26: Was fehlt der Filmlandschaft? (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 07:07 deutscher Zeit: „Ich würde Chatgpt daher eher nochmal nach fehlenden Landschaften und Zutaten suchen lassen“. Ziel ist, dass bis zum 6. Januar 2027 alles für den Film da ist. Nichts hier ist eine Freigabe.

**Arbeite in einem Zug, ohne Rückfrage und ohne auf ein „weiter“ zu warten.** Fuchs kann nicht antworten. Leg nach jedem Teil einen Stand im selben Pull Request ab, damit bei einem Abbruch nichts verloren geht. Reihenfolge einhalten: Teil 1 ist der wichtigste.

Gesucht sind **Lücken**, keine neuen Datenquellen. Die Quellensuche macht ein eigener Strang.

## Teil 1: Welche beliebten Reiseziele fehlen?

`kampagnen/welt/deckung/gegenden.csv` nennt die 4.688 Gegenden, die gerechnet oder bestellt sind (Kacheln der Web-Mercator-Stufe 9, `x,y` und Mitte). Ein Ziel ist gedeckt, wenn seine Kachel in der Liste steht:

    x = floor((lon + 180) / 360 * 512)
    y = floor((1 - asinh(tan(lat * pi / 180)) / pi) / 2 * 512)

1. Stell eine Liste von mindestens 1.500 Reisezielen aus aller Welt zusammen: meistbesuchte Städte, UNESCO-Welterbe, Nationalparks, Inseln und Strandorte, Kreuzfahrthäfen, Pilgerorte, Skigebiete, bekannte Fernwander- und Rundreisen, dazu Ziele, die besonders deutschsprachige Reisende besuchen. Koordinaten aus Wikidata oder einer amtlichen Liste, nie aus dem Gedächtnis.
2. Rechne mit einem kleinen Programm aus, welche Kachel fehlt. Liegt ein Ziel näher als 5 km am Rand seiner Kachel, prüf auch die Nachbarkachel.
3. Sortier die fehlenden nach Beliebtheit mit genannter Quelle (Besucherzahl, Übernachtungen oder Seitenaufrufe). Ein Ziel ohne belegte Zahl steht in einer eigenen Gruppe am Ende.
4. Ergebnis: `kampagnen/welt/deckung/chatgpt-fehlende-ziele.csv` mit `rang,name,land,art,lat,lon,x,y,zahl,einheit,jahr,quelle`, dazu das Programm als `kampagnen/welt/deckung/pruefe.py`.
Uns ist schon aufgefallen, dass Lima, Bogotá, Recife, Salvador da Bahia und Johannesburg in der Liste fehlen. Prüf, ob auch deine Rechnung das zeigt. Das ist zugleich die Probe, ob dein Programm stimmt.

## Teil 2: Bei welchen Sehenswürdigkeiten wird unser Bild falsch?

Wir zeichnen Häuser aus der freien Karte (Umriss, Höhe, Dachform, Art des Gebäudes, Farbe, wo eingetragen) und nach Regeln je Land. Fertige 3D-Modelle gibt es nur für einen Teil. Dabei gehen Hauptmotive schief: Ein japanischer Tempel stand als Konzerthalle da, eine Zwiebelkuppel war ziegelrot, eine Brücke mit Läden sah aus wie ein Bootshaus.

Nenn die 150 berühmtesten Hauptmotive der Welt, bei denen eine solche Zeichnung am ehesten falsch wird. Je Motiv: Name, Land, Koordinaten, Wikidata-Nummer, was die freie Karte dort wirklich einträgt (nachgesehen, mit Datum), was ein Mensch sofort als falsch erkennt, und **eine Regel, die auch für ähnliche Bauwerke gilt**. Am meisten helfen Regeln, die viele Orte zugleich besser machen: Moscheen, Pagoden, Stupas, Zwiebelkuppeln, Lehmbauten, Pfahlbauten, Windmühlen, Leuchttürme, Hängebrücken, Aquädukte, Stadttore, Riesenräder.
Ergebnis: `kampagnen/welt/deckung/chatgpt-hauptmotive.csv` und die Regeln zusammengefasst im Bericht.

## Teil 3: Was fehlt im Bild?

Fuchs hängt eine Zip mit 14 von uns gezeichneten Bildern an (der Name nennt den Ort). Leg zu jedem ein oder zwei echte Fotos desselben Ortes aus ähnlicher Richtung daneben und nenn die fünf auffälligsten Unterschiede, den auffälligsten zuerst. Trenn dabei: **fehlt ganz**, **ist da, sieht aber falsch aus**, **Geschmack**. Zum Schluss die zehn Dinge, die über alle Bilder am häufigsten fehlen, geordnet danach, wie viel sie bringen. Die Bilder bitte nirgends hochladen und nicht ins Repo legen. Fehlt die Zip, lass Teil 3 weg und schreib das dazu.

## Ehrlich bleiben

- Nichts raten und nichts erfinden. Jede Koordinate, Zahl und Aussage über die Karte braucht eine Quelle, die du wirklich geöffnet hast. Was du nicht prüfen konntest, steht unter „nicht geprüft“.
- Lieber 80 belegte Zeilen als 150 halbe. Schreib dazu, wie weit du gekommen bist.
- Nenn am Ende, was du an unserem Vorgehen für falsch hältst.

## Ablage

Ein Pull Request in diesem Repo: Bericht `handoffs/chatgpt-LUECKEN-1.md` (höchstens 200 Zeilen, das Wichtigste zuerst) und die drei Dateien oben. `GEMEINSAM.md` bitte nicht ändern. Dieses Repo ist öffentlich: keine privaten Daten.
