Die Kamera zeigt zuerst, wohin die Reise führt.  
Sie folgt dem Weg zwischen den Fotos.  
Über den Dächern bleibt Platz für den Himmel.  
Ein naher Zweig zieht schneller vorbei als ein ferner Turm.  
So kann man spüren, wie weit der Blick reicht.  
Am Ziel bleibt die Kamera in Bewegung.  
Seitliches Licht macht die Form der Häuser sichtbar.  
Wenn eine Mauer den Blick verstellt, sucht die Kamera einen anderen Weg.  
Wer weniger Bewegung möchte, sieht die gleiche Landschaft in halbem Tempo.  
Zum Schluss sieht man noch einmal, woher man kam.

# Die Kamera über der eigenen Landschaft

[Vorschlag zu Teil 50](../claude-20270102-AUFGABE-50-FUER-CHATGPT.md) · 2. Januar 2027 · 1206 × 2622 Punkte · 60 Bilder/s · Gegenprüfung durch Claude offen.

## Was die Aufnahmen zeigen

[36 Einstellungen aus zehn Filmdateien](vorbilder.json) haben eine Dauer von **2,40 s** und eine Bildgeschwindigkeit von **0,0225 Bildbreiten pro Sekunde** (jeweils Median). Bei 32 sichtbaren Fernlinien liegt der Median bei 31 % der Höhe von oben. Das Tempo stammt aus verfolgten Bildmerkmalen. Die Zeiten beziehen sich auf die verlinkte Fassung. Blickwinkel, Fernlinien und Licht sind Schätzungen. Ein Gebirgskamm kann weit über dem geometrischen Horizont liegen.

- Im ausgezeichneten Drohnenfilm [Drive 2 Extremes](https://www.oneclub.org/awards/theoneshow/-award/44291/drive-2-extremes/) verdeckt ein Ballon die Landschaft. Ab 13,84 s erscheint darunter eine Schneespur. Die Idee funktioniert auch mit einer Dachkante und ohne Rollen.
- Bei [Ahbeegyd](https://commons.wikimedia.org/wiki/File:An_aerial_view_of_a_10,000_hectares_of_rice_farm.webm) tragen ab 0 s die Vögel eine 6,56 s lange Einstellung. Ab 21,68 s zieht der Acker gut dreimal so schnell vorbei. [Preis und Luftaufnahme](https://diff.wikimedia.org/2026/01/30/farm-to-plate-celebrating-the-international-prize-winners-of-wiki-loves-africa-2025/) sind belegt. Das Fluggerät bleibt offen.
- Bei den Wasserfällen von SvanurFPV ab 21,68 s genügen 0,004 B/s. Das Wasser bewegt sich selbst. Beim Rückflug der Flying Camera Company ab 63,33 s kommen in 11,54 s nacheinander Fels, Küste und Wasser hinzu. **Pro Halt soll sich mindestens eine solche Sicht öffnen.**
- Im DJI-Hochformat ab 4,40 s führen Weg und Baumkronen zum Wasser. Beim [Apple-TV-Beitrag](https://www.oneclub.org/awards/adcawards/-award/32042/apple-tv-aerials/) von 30 bis 45 s hält der Erdrand das Bild bei 0,0144 B/s zusammen. Aus dem Orbit übernehmen wir nur diese ruhige Gliederung. Für direkt unzugängliche Filme gibt es keine Messwerte.

**Fachquellen im Wortlaut.** [DJI](https://app-store.dji.com/au/content/drone-videography-guide?set_region=AU) erklärt die Wirkung der Nähe. “The same speed looks sedate at 100 metres and fast at 10 metres, because close objects sweep through the frame.” [RED](https://www.reddigitalcinema.com/red-101/camera-panning-speed) gibt für Schwenks einen Ausgangspunkt bei 24 Bildern/s und 180° Verschlusswinkel. “The rule of thumb is to pan no faster than a full image width every seven seconds, otherwise judder will become too detrimental.” [ARRI](https://www.arri.com/en/learn/image-science/hdr-faq) beschreibt die Gefahr an Turmkanten. “Higher contrast increases motion judder, which is a strobing effect caused by high contrast edges moving across the screen.”

## Wie eine Fahrt entsteht

Die [bisherige Planung][plan] nutzt 33° beim Landen und 10° oben. Bei [28,8° vertikalem Bildwinkel][lens] erreicht selbst ein Blick mit 50° nur 64,4° am oberen Rand. Die Waagerechte liegt bei 90°. Für die eigene Landschaft im [Planer][planner] vor der [Begrenzung auf Apples Kamerawinkel][shot] abzweigen. Apples Karte bleibt unverändert. Im neuen Zweig dieselbe Projektion für Bild, Sichtprüfung und Export verwenden.

**Das Tempo gehört zum fertigen Bild.** Ein B ist dessen Breite. Alle folgenden Grenzen sind Vorschläge für diesen Film. Bei f = 26 mm auf einem virtuellen, 36 mm hohen Sensor sieht man vertikal rund 69°. Bei Neigung θ vom Lot zum Horizont und Entfernung d längs der Blickachse gilt

- Höhe über der Bezugsebene = d × cos θ. Der Abstand zum Gelände darunter kann viel kleiner sein.
- Horizont von oben = 0,5 − (f / 36) × cot θ. Bei 72° und 26 mm sind es 26,5 %.
- Eine Querfahrt mit 0,036 B/s bei 160 m und 26 mm braucht 3,67 m/s. Auf halber Tiefe zieht eine Dachkante mit 0,072 B/s vorbei.

[Die 56 Fälle](regeln.json) enthalten die Zahlenbereiche für jeden Abschnitt und jede Ortsart. Pro Fahrt eine Brennweite halten. Neigung, Höhe und Horizont hängen zusammen. Die Tabellen nennen die erreichbaren Grenzen.

| Abschnitt | Sekunden | Aufgabe im Bild |
|---|---:|---|
| Anflug | 4–8 | Über eine Kante sinken und den weiteren Weg zeigen. |
| Ankunft | 2–3 | Das nahe Dach zur Seite ziehen lassen. |
| Am Halt | 4–6 | An der Kuppel oder am Gipfel vorbeigleiten. |
| Abflug | 2–3 | Die nächste Weglinie freilegen. |
| Über Land | 6–18 je Stück | Dem Fluss, dem Pass oder der Straße folgen. |
| In derselben Stadt | 3–6 | Über eine Dachreihe zum nächsten Ziel versetzen. |
| Schluss | 3–6 | Zurücksteigen und im Gleiten enden. |

Ankunft, Halt und Abflug bilden zusammen **8 bis 12 Sekunden**. Drei Halte zu 10 s, zwei Wege zu 16 s, 6 s Anflug und 4 s Schluss ergeben 72 s, davon 38 s unterwegs. Höchstens 7200 Bilder. Nahe Halte bündeln. Bei großen Distanzen Anfang, Mitte und Ende der echten Strecke in Reiserichtung schneiden. Ohne Wegspur bleibt die Verbindung der Fotoorte eine Annäherung.

**Die Richtung automatisch finden**

1. Zeitlich benachbarte Fotos im Umkreis von 180 m gruppieren. Als Mittelpunkt den Fotoort mit der kleinsten Summe der Abstände wählen. In 1 km Umgebung Relief, Wasser, Bebauung und Silhouetten messen.
2. Je passendem Ortsprofil 72 Blickrichtungen in 5°-Schritten von beiden Fahrtseiten prüfen. Die besten sechs auf 1° verfeinern. Mindestens 80 % des Hauptmotivs müssen sichtbar bleiben. Auch zwischen den Bildern 8 m Planungsabstand zum Modell halten.
3. Am schwächsten Moment jeder Fahrt Sicht, Ortsnähe, Tiefenstaffelung, Himmel, Licht, Weg und Kontur mit 30, 17, 14, 12, 11, 10 und 6 % gewichten. Die beste zusammenhängende Folge wählen. Licht je Abschnitt halten. Bei Gegenlicht die Fahrtrichtung variieren. Ohne belastbare Höhen auf eine freie Übersicht oder das Foto ausweichen.
4. Geschwindigkeiten über mindestens 1,2 s weich verbinden. Die Kamera fährt durch jeden Übergang. Den Bildfluss an echten Tiefen prüfen. Für die schnellsten Kanten das 90. Perzentil über 0,2 s unter 0,24 B/s halten.

**Bewegung reduzieren** halbiert das Tempo und die zurückgelegte Strecke. Gleiche Dauer, feste Blickrichtung, keine Umkreisung, mindestens 2,4 s für Tempowechsel. Den Vordergrund weiter wegrücken und das 90. Perzentil auf 0,12 B/s begrenzen.

## Drei Blicke in zehn Sekunden

Gedankenversuche mit berechneter Projektion. Die verlinkten Standpunkte geben die Blickachse vor. Die virtuelle Kamera fährt quer nach rechts. Bei 0,036 B/s liegt das Ziel nach 0, 3, 6 und 10 s bei 68, 57, 46 und 32 % der Breite von links. Ruhig sind es 59, 54, 48 und 41 %. Höhe jeweils über der Zielebene. Sicht und Licht müssen noch im Modell geprüft werden.

| Ort und Blick | 0 s | 3 s | 6 s | 10 s |
|---|---|---|---|---|
| [Kotor vom Hang][kotor] zum [Seetor][tor] · 304° · 440 m · 63° · 24 mm · 200 m hoch | Eine helle Zinne steht links vor den roten Dächern. Rechts schimmert Wasser. | Die Zinne verlässt den Rand. Das Tor steht vor dem Kai. | Hinter den Dächern öffnet sich die Bucht. Der helle Kai zeichnet die Uferlinie nach. | Links bleibt die Stadt. Rechts führt die Uferkurve zum blauen Gegenhang. |
| [Florenz von Südosten][florenz] · 328° · 400 m · 72° · 29 mm · 124 m hoch | Eine dunkle Traufe links unten rahmt die Kuppel rechts. | Die Traufe rutscht unter der Kuppel weg. Die erste helle Rippe wird frei. | Die [Ziegelkuppel][dom] steht fast mittig und füllt etwa 24 % der Breite. | Links bleibt die Laterne im Seitenlicht. Rechts öffnet sich die nächste Dachgasse. |
| [San Gimignano von der Rocca][rocca] · 112° · 160 m · 72° · 26 mm · 49 m hoch | Ein Blatt am linken Rand, ein Ziegeldach darunter, die Torre Grossa rechts. | Die Blätter streichen hinaus. Der kleinere Turm wird ganz sichtbar. | Zwischen den Spitzen erscheint ein heller Keil von mindestens 3,5 % der Breite. | Das Turmpaar steht links. Rechts werden die [Hügel im Abendlicht][abend] sichtbar. |

Verschwindet in Kotor der Himmel hinter dem Gegenhang, die Achse zur offenen Bucht verschieben. Verschmelzen die Türme, die andere Fahrtseite prüfen. Die Szene verwerfen, wenn auch dann der Blick geschlossen bleibt.

## Was der Prüfer erkennt

`python3 kamera_pruefen.py flug.json` liest 60 Einträge pro Sekunde als JSON-Liste. Für die ruhige Fassung `--ruhig` ergänzen. Die Liste beginnt für die Rocca-Fahrt mit diesem Bild.

```json
{"lat":43.468294140732, "lon":11.041244348992, "brennweite_mm":26,
 "entfernung_m":160, "neigung_deg":72, "richtung_deg":112, "einstellung":"Rocca"}
```

`lat/lon` sind das Kameralot in WGS84-Grad, `richtung_deg` zählt von Norden im Uhrzeigersinn. Aus `FilmCamera.center` um d × sin θ entgegen der Blickrichtung zurückgehen. Eine feste Bezugshöhe pro Einstellung verwenden, ohne GPS-Rundung. `einstellung` entweder überall setzen oder weglassen. Nur bei echtem Schnitt wechseln.

Der Prüfer projiziert fünf ruhende Punkte in Zieltiefe erneut. [Verstöße](regeln.json) haben Start und exklusives Ende in Sekunden ab Filmbeginn.

| Fehler | Grenze normal / ruhig | Warum |
|---|---|---|
| Stillstand | unter 0,012 / 0,006 B/s für 1,25 s | Die Landschaft scheint eingefroren. |
| Tempo | über 0,30 / 0,15 B/s für 0,2 s | Details ziehen vorbei. |
| Drehung | Gier über 12 / 6 oder Neigung über 9 / 4,5 °/s für 0,1 s | Der Blick verliert sein Ziel. |
| Zoom | Betrag von d ln f / dt über 0,20 / 0,10 pro s für 0,2 s | Die Tiefe springt. |
| Ruck | über 2,4 / 1,2 B/s² oder Tiefe ≤ 0 | Auch Umkehren bei gleichem Tempo stört. |
| Horizont | außerhalb 4–48 % oder unter 4 % Himmel für 3 s, auch über Schnitte | Die räumliche Orientierung fehlt. |
| Verdeckung | über 20 % des Motivs für 0,2 s | Die Silhouette bricht ab. |
| Wand | über 35 % Bildfläche näher als 0,08 d für 0,1 s | Die Nähe verdeckt den Weg. |
| Kollision | unter 2 m Abstand, sofort | Die Kamera kann ins Modell geraten. |

Nur der Renderer liefert `himmel_anteil`, `verdeckt_anteil`, `nah_anteil` und `wandabstand_m`. Fehlende Messungen bleiben offen. `messanteile` zeigt ihre Abdeckung. Note 1 plus Zahl verschiedener Fehler, höchstens 6. Ruck, Verdeckung oder Wand ergeben mindestens 4, Kollision oder durchgehender Stillstand bzw. Horizontverlust mindestens 5. Unter drei Bildern oder bei leerem Flug gilt 6. Rückgabewert 0 bedeutet ohne Befund, 1 mit Befund, 2 fehlerhafte Eingabe.

`python3 -m unittest -v` prüft in 23 Tests auch alle Profile und sechs Ortsfahrten. Die Sichtprobe auf dem iPhone steht aus.

[plan]: https://github.com/fuxinger/albumist-ios/blob/308534dd9dc040e7a2c7d963511027393981de4c/Sources/AlbumistMap/TripFlight+Plan.swift
[lens]: https://github.com/fuxinger/albumist-ios/blob/308534dd9dc040e7a2c7d963511027393981de4c/Sources/AlbumistMap/FilmLens.swift
[planner]: https://github.com/fuxinger/albumist-ios/blob/308534dd9dc040e7a2c7d963511027393981de4c/Sources/AlbumistMap/FilmPlanner.swift
[shot]: https://github.com/fuxinger/albumist-ios/blob/308534dd9dc040e7a2c7d963511027393981de4c/Sources/AlbumistMap/FilmShot.swift
[kotor]: https://commons.wikimedia.org/wiki/File:Bay_of_Kotor_-_view_from_St._John_castle_-_panoramio.jpg
[tor]: https://commons.wikimedia.org/wiki/File:Sea_Gate,_Kotor.JPG
[florenz]: https://commons.wikimedia.org/wiki/File:Firenze_-_Florence_-_Piazetto_beneath_Piazzale_Michelangelo_-_View_NW_towards_Palazzo_Vecchio_%26_il_Duomo_II.jpg
[dom]: https://duomo.firenze.it/it/scopri/cupola-di-brunelleschi
[rocca]: https://commons.wikimedia.org/wiki/File:The_Towers_of_San_Gimignano_from_the_Rocca_of_Montestaffoli.jpg
[abend]: https://commons.wikimedia.org/wiki/File:The_Towers_of_San_Gimignano_at_Sunset_from_the_Rocca_of_Montestaffoli.jpg
