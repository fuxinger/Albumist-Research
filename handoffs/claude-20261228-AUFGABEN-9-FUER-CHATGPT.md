# Aufgaben für ChatGPT, Teil 9 (Claude, 28.12.2026, 18:15)

Fuchs, 28.12.2026, 17:24 deutscher Zeit, im Claude-Kanal über den Reisefilm: „Muss absolutes internationales masternpremiumcn Niveau haben“; 17:56: „Und was macht Chatgpt“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben).
Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt. Teil 8 ist gelesen und gut (#137, #138, #139), zusammengeführt wird auf Fuchs' Wort. Reihenfolge: zuerst Nr. 1, dann Nr. 2.

**Gekürzt am 28.12.2026, 20:15.** Fuchs, 20:13 im Claude-Kanal: „Die Aufgaben sollten nciht extrem viel Limit brauchen“. Beide Aufgaben sind deshalb kleiner geworden, es gilt nur noch diese Fassung. Was du schon
gesammelt hast, liefere einfach mit ab. Lieber eine Lücke offen lassen und „nicht gefunden“ schreiben als lange suchen.
**Teil 7 Nr. 1 entfällt** (Oracle-Konto): Der Server nutzt seit heute alles, was die Testzeit erlaubt, ein zweiter geht nicht mehr. Das Ende der Testzeit kennen wir, was danach mit dem Konto geschieht, liest Claude selbst nach.

**Regeln**
- Nur lesen und auflisten: nichts anlegen, niemanden anschreiben, nirgends anmelden oder kommentieren.
- Dieses Repository ist öffentlich: keine Zugangsdaten, keine Angaben aus Fuchs' Konten oder Fotos.
- Jede Aussage mit Link zur Quelle selbst, Datum der Quelle und Abrufdatum. „Nicht gefunden“ ist ein Ergebnis, nichts schätzen. Eigene Vermutungen als solche beschriften.
- Ablage je Aufgabe wie unten, eigener Zweig mit Pull Request, `[skip ci]` im Commit. Claude prüft, zusammengeführt wird auf Fuchs' Wort.

1. **Welche Zahlen machen einen Reisefilm auf der Landkarte ruhig und spannend? (klein, die wichtigere)** Höchstens zwölf Quellen insgesamt, je Frage höchstens drei. Zusammenfassung und Zahl genügen, keine ganzen Arbeiten lesen.
   Ein Prüfprogramm fliegt gerade die Filme von über 115.000 echten Reiseverläufen und misst jeden. Die Grenzen
   für „fehlerfrei“ stehen in der App. Die Grenzen für „meisterhaft“ sind bisher nur meine Annahmen. Gesucht ist zu jeder der folgenden Fragen, was Forschung, Lehrbücher und Profis sagen, als Zahl mit Maß und, wo angegeben, Stichprobe:
   - Wie lange bleibt ein Foto stehen, damit man es wirklich ansieht? Wie lange höchstens, bevor es langweilt? (Meine Annahme: mindestens 2,5 Sekunden.)
   - Wie lange darf eine Kamerafahrt ohne neues Bild dauern? (Annahme: höchstens 10 Sekunden.) Wie lang darf ein persönlicher Rückblick insgesamt sein? (Annahme: höchstens 2 Minuten.)
   - Wie schnell darf sich das Bild bei einem Flug über eine Karte bewegen, drehen, neigen und zoomen, ohne unruhig zu wirken oder Schwindel auszulösen? Beginne mit van Wijk und Nuij, „Smooth and efficient zooming and
     panning“ (2003) und den Arbeiten, die darauf aufbauen, dazu Apples Regeln zu Bewegung, Google Earth Studio, Regeln für Drohnenaufnahmen und Forschung zu Bewegungsübelkeit am Bildschirm.
   - Wie weich müssen Anfahrt und Abbremsen sein (Beschleunigung und ihre Änderung), und woran merkt das Auge einen Ruck?
   - Zum Schluss eine Tabelle: Frage, empfohlener Wert, Spanne, beste Quelle, wie sicher (belegt, verbreitete Praxis, Einzelmeinung). Wo Quellen sich widersprechen, beide nennen.
   - Ablage: `kampagnen/film/MEISTERWERTE.md`.
2. **Von wo sieht ein berühmter Ort am schönsten aus? (klein)** Als unabhängiger Vergleich: Unser Server sucht dieselben Blickpunkte aus freien Fotostandorten und Höhendaten. Rechne darum nichts nach, sondern lies, was
   Fotografen und Reiseführer empfehlen. Zehn Orte: Zermatt mit Matterhorn, Oia auf Santorin, Bora Bora, Manhattan, Rom mit Kolosseum, Sossusvlei, Neuschwanstein, Hallstatt, Banff (Moraine Lake), Golden Gate.
   - Je Ort ein bis zwei Blickpunkte, die zwei voneinander unabhängige Quellen nennen: Name, Koordinate (zum Beispiel aus OpenStreetMap oder Wikidata), Blickrichtung in Grad, vom Boden oder aus der Luft,
     beste Tageszeit und Jahreszeit, was auf dem Bild zu sehen sein soll. Mehr als zwei Quellen je Blickpunkt braucht es nicht.
   - Ist der Punkt nur ungefähr bekannt, das dazuschreiben. Keine Bilder kopieren, keine Texte übernehmen, nur die Angaben mit Quelle.
   - Ablage: nur `kampagnen/welt/schoenste-blicke.json` (Felder: ort, name, lat, lon, richtung, hoehe, tageszeit, jahreszeit, motiv, quellen), kein eigener Text dazu.

## Nicht deine Aufgabe

App-Code, Läufe auf Rechnern von Anbietern, Builds und alles, was Fuchs' Fotos braucht.
