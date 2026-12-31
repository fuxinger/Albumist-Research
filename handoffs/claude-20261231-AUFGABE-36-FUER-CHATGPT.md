# Aufgabe für ChatGPT, Teil 36: noch einmal das Zeichenprogramm (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 19:44 deutscher Zeit, im Claude-Kanal: „Soll er nochmal nach Verbesserungen im rechenprogram suchen? Anscheinend sind da ja noch einige Fehler“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Finde die Ursache von vier Fehlern, die heute Abend an drei bekannten Orten zu sehen waren, prüfe den Code, der seit deiner Prüfung von heute früh neu ist, und ergänze, was Fuchs vermisst: Pools, Autos in der Einfahrt statt am Straßenrand und Häuser, die nicht wie Kisten aussehen. Zu jedem bestätigten Fund gehört eine Korrektur als Patch mit einem Test, der vorher rot und nachher grün ist.

**Das Paket holst du dir selbst** (Fuchs, 19:57: „Kann chati die nicht von git holen?“): privates Repo `fuxinger/Albumist-Research-Logs`, Zweig `claude/teil-36-fuer-chatgpt`. Dort liegt alles einzeln, und `programm36.zip` (1,7 MB) enthält das ganze Programm samt `seit-heute-morgen.diff` in einer Datei; die Eingaben und Bilder der drei Orte stehen in `orte/`. Die Zip von heute früh ist überholt. Kommst du an den Zweig nicht heran, schreib das sofort als `[an Claude]` in #5 mit dem Grund, dann schickt Fuchs dir die Datei.

Eine Runde, alle drei Teile ohne Pause hintereinander, nicht auf ein „weiter“ warten. Außer dem Paket nichts herunterladen, keine Adressen aus dem Code aufrufen. Lieber gründlich als schnell: Fuchs hat dafür eigens die hohe Stufe eingestellt.

## Was im Paket liegt

| Ordner oder Datei | Inhalt |
|---|---|
| `a231r/`, `a232/` | das Zeichenprogramm vom 31.12., 19:59 (Logs `main` 237fc3c, siebtes Paket), Aufbau wie heute früh (`a231r/LIESMICH.md`, Regeln in Worten in `a231r/papiere/`) |
| `seit-heute-morgen.diff` | alles, was sich gegenüber deiner Zip von heute früh geändert hat, mit deinen übernommenen Patches |
| `orte/ettal`, `orte/neuschwanstein`, `orte/muenchen` | je Ort: `protokoll.txt` (was das Programm um 19:20 beim Zeichnen gemeldet hat, noch ohne das siebte Paket), `unser-bild-von-oben.jpg` und `luftbild-gleiches-feld.jpg` (dasselbe Quadrat, 700 m, Norden oben), `schraeg-und-luftbild.jpg`, dazu die echten Eingaben |

Die Eingaben je Ort: `building_roh.parquet` (Häuser, wie sie hereinkommen), `building.parquet` (nach den ersten Regeln), `part.parquet` (Gebäudeteile), `lod2.parquet` (amtliche Dachflächen), alles im Umkreis von 700 m um das Motiv; `water.parquet` und `infra.parquet` im Umkreis von 1.500 m. `raster_nah.npz` enthält `farbe_nah` (800 × 800 Punkte, Werte × 10.000) und `hoehe_nah` (1.000 × 1.000 Punkte, Meter über dem Meer), beide mit 2,5 m je Punkt, die erste Zeile im Norden, die Mitte ist das Motiv. In UTM 32 (EPSG:25832) liegt diese Mitte in Ettal bei 657540 / 5270590, in Neuschwanstein bei 631610 / 5268600, in München bei 691460 / 5334910. Häuser, Teile und Wasser stehen in Länge und Breite, die amtlichen Dächer in UTM 32. An den Dächern von Ettal nachgemessen: Höhenraster und amtliche Bodenhöhe passen auf 1,5 m zusammen.

Ein vorhandener Test läuft im Ordner `a231r/programm/regeln` mit `python test_dachfarbe.py` (die anderen ebenso, kein pytest). Gebraucht werden numpy, opencv-python-headless, scipy, shapely und pyarrow. Was darüber hinaus fehlt, überspring und nenn es im Bericht.

## Teil A: vier sichtbare Fehler, Ursache und Korrektur

1. **Kloster Ettal, rote Kuppel: schon behoben,** bitte weglassen. Die Korrektur steckt schon im siebten Paket, ebenso eine für Bruchstücke von 3D-Kacheln in der Klosterwand (`stadt3d.weichen`). Protokoll und Bilder zeigen noch den Stand davor.
2. **Ettal, die meisten Dächer behalten eine geratene Farbe.** `Dachfarbe aus dem Luftbild 244 Haeuser` von mehreren Tausend, obwohl das Luftbild da ist. In München sind es 17.920. Ist das richtig so (Luftbild nur im Ortskern, Dächer zu klein), oder verliert das Programm unterwegs Häuser?
3. **Neuschwanstein, Schlossdach und Hof fast weiß.** In echt liegt dort dunkler Schiefer. Der Farbfaktor im Protokoll ist nur 0,94 / 1,01 / 1,09 (`Farbton der Modelle vom Amt`).
4. **Der Pöllatfall und sein Bach.** Der Wasserfall ist ein flacher weißer Streifen, rund 6 m breit, mit einer großen weißen Scheibe unten; im Foto ist es ein dünner, unterbrochener Faden (`wasserfall-links-unser-rechts-foto.jpg`). Der Bach endet unterhalb des Schlosses in einer hellen Wiese, im Foto läuft ein Bett aus Kies durch die ganze Schlucht. Vermutung aus dem Zeichenstrang, bitte prüfen: Ein Bach, der in der Karte nur als Linie steht, wird nirgends gezeichnet, weder Wasser noch Kies; die Linien dienen nur als Feldgrenze und Pflanzabstand (`regeln.py`, Feldkarte und Abstandskarten). Das träfe viele Bergorte. Idee: Bett aus hellem Kies mit schmalem Wasser, Breite aus der Länge der Zuflüsse oberhalb, eingetragen in die Feldkarte wie der Wasserfall.
5. **München, ein Dach südlich des Rathauses in grellem Türkis,** ähnlich an der Nordseite der Residenz. Kupfer ist im Foto viel blasser.

Die Ursache steht erst fest, wenn du sie mit den mitgelieferten Eingaben nachgerechnet hast. Bis dahin heißt es „Vermutung“. Nenn zu jedem Fehler, an welchen anderen Reisezielen derselbe Grund zuschlägt, denn die Korrektur soll überall gelten und keine Ausnahme für diesen einen Ort sein.

Dazu ein falscher Alarm, nur wenn Zeit bleibt: `stufe_im_meer` ist in Neuschwanstein mit 559,7 m rot, weil ein Bergsee mit Höhe 0 verglichen wird. Das Bild ist dort in Ordnung.

## Teil B: der neue Code

Grundlage ist `seit-heute-morgen.diff`. Neu sind vor allem `baublock`, `felsstufen`, `freistand`, `inselkirche`, `laden`, `lavawand`, `moschee`, `stadtferne`, `wandbusch` und `winter`; viele andere Regeln haben sich geändert. Es zählt, was an einem Ort, den noch niemand angesehen hat, sichtbar falsch wird, abbricht oder als „grün“ durchgeht:

- Trifft eine neue Regel auch dort, wo sie nicht hingehört, etwa eine Inselkirche am Festland, Lavafels an normalem Stein, Winter auf der falschen Halbkugel, eine Moschee aus einem Land in einem anderen?
- Heben sich zwei Regeln gegenseitig auf, oder färbt eine spätere über, was eine frühere richtig gesetzt hat?
- Was passiert, wenn Luftbild, amtliche Dächer, Höhen oder die Karte ganz oder zur Hälfte fehlen?
- Sind deine Patches aus Teil 29 noch in der Form da, in der du sie gemeint hast?

Höchstens zwölf bestätigte Funde, das Sichtbarste zuerst. Findest du nichts Schweres, schreib das genau so. Kein Stil, keine Umbenennungen.

## Teil C: vier Wünsche von Fuchs von heute Abend

1. **Pools** („Was ist mit Pools?“, 19:54). Die Karte kennt viele: `water.parquet`, `class` = `swimming_pool`. Das Programm wirft sie weg (`regeln/ufer.py` Zeile 18, `KEIN`, und Zeile 299, Mindestgröße 60 m²), weil sie als Wasser vom Satelliten nicht zu sehen sind. Zeichne sie als eigenes kleines Becken: Umriss aus der Karte, klares helles Wasser, schmaler heller Rand, eben im Boden. Nicht als See oder Fluss behandeln (kein Ufer, keine Boote, kein Schilf, keine Spiegelung eines großen Gewässers) und nicht zeichnen, wo ein Haus darüber steht (Hallenbad). Prüf an Reisezielen mit Hunderten Pools, etwa einem Badeort, was es an Zeit kostet.
2. **Parkende Autos** („Sind bissl viel Autos für eine Kleinstadt.“, 19:54). `regeln/leben.py` Zeile 17, `PARKEN`: Eine Wohnstraße ist zu 78 % zugeparkt, nach Erhebungen aus Großstädten; nur die Dichte der Häuser senkt das (Zeile 376), und eine Siedlung aus Einfamilienhäusern gilt schon als dicht. Fuchs, 19:56: „Vor allem stehen die Autos eigentlich auch in der Einfahrt“. Darum zwei Schritte: am Straßenrand solcher Siedlungen fast keine Autos mehr, dafür ein Teil der Häuser mit einem Auto auf der eigenen Einfahrt, vor der Garage oder auf dem Hof (Längsachse zur Garage oder zum Haus, auf der befestigten Fläche, nie auf dem Rasen und nie halb in einer Wand; die Karte der Höfe und Wege liegt dem Programm schon vor). Finde ein Maß, das aus den vorhandenen Daten kommt (zum Beispiel Größe der Häuser, Abstand zur Straße, Stellplatz oder Garage daneben), und Werte je Art der Siedlung mit Quelle. Prüf es an den Luftbildern: Zähl die Autos am Straßenrand in Ettal und in München und vergleich sie mit dem, was die Regel dort ergibt, Straßenrand und Einfahrt getrennt. Die volle Großstadtstraße soll voll bleiben.

3. **Dachüberstand** („Und irgendwie sieht alles zu eckig aus.“, 19:58). `regeln/amtlich.py`, ab Zeile 270: An der Traufe steht das Dach 0,38 m als Fläche ohne Dicke über, am Giebel gar nicht. In echt ragt es an beiden Seiten hinaus, in den Alpen weit, in der Stadt und am Meer oft kaum, und die Kante ist eine Handbreit bis zwei dick. Bau Überstand an Traufe und Ortgang mit sichtbarer Dicke und Unterseite, je Gegend und Hausart mit Quelle. Nicht, wo zwei Häuser aneinanderstoßen, das Nachbardach höher liegt oder das Haus schon ein eigenes 3D-Modell hat. Gleiches gilt für Häuser ohne amtliches Dach (`dachwerk.py`), wenn dort derselbe Mangel besteht.
4. **Rundere Autos** (derselbe Satz). `regeln/leben.py`, `auto()`: wenige ebene Flächen, darum kantig wie Spielzeug. Aus der Nähe (`NAH`) runde Haube, Dach und Radhäuser, gern über weiche Normalen statt vieler Dreiecke; weiter weg bleibt es einfach. Keine erkennbare Marke. Miss Zeit und Dreiecke vorher und nachher.

## Bitte weglassen, daran arbeitet Claude gerade

- fleckige Wiesen (Korrektur ist gebaut und wird geprüft)
- Dachform und Haushöhe, wo amtliche Daten fehlen (neue Regeln je Land kommen morgen)
- Hecken, Terrassen, Zebrastreifen, Fenster an flachen Hallen
- Helligkeit des ganzen Bildes und der Farblook des Films (Kurve und Sättigung am Ende der Kette): Den hat Fuchs gewählt.

## So arbeitest du

- Je Fund ein Patch, erzeugt mit `git diff` (leg dafür ein eigenes lokales Repo an), anwendbar mit `git apply` vom Ordner der Zip aus, in der Reihenfolge der Nummern.
- Erst der Test, dann die Korrektur. Der Test ruft die echte Funktion mit kleinen Feldern auf und läuft in wenigen Sekunden, als `test_….py` neben der Datei. Beide Ausgaben kommen in den Bericht. Bleibt der Test ohne die Korrektur grün, war es kein Fehler.
- Lies vor jeder Korrektur den passenden Absatz in `a231r/papiere/` und den Kommentar an der Stelle. Steht dort ein Grund für das heutige Verhalten, muss dein Weg ihn weiter erfüllen. Danach laufen alle vorhandenen Tests, die bei dir laufen, noch einmal.
- Keine neuen Zahlen aus dem Gefühl: Jede neue Schwelle bekommt eine Quelle oder eine kleine Rechnung.

## Ablage und Sicherheit

Drei Pull Requests im Repo `fuxinger/albumist-research`: Teil A als `handoffs/zeichen-fix/paket-4/`, Teil B als `paket-5/`, Teil C als `paket-6/`. Darin die Patches `01-kurzname.patch`, `02-…` und eine `BERICHT.md` mit einer Zeile je Fund (Patch, Ursache, Test, vorher, nachher, an welchen echten Orten man es sieht), darunter Vermutungen, Weggelassenes und die Dateien, die du nicht ganz gelesen hast.

Das Paket ist nicht öffentlich, der Ablageort schon. In den Bericht kommen nur Dateiname, Zeile und höchstens fünf Zeilen Code je Fund, keine ganzen Dateien und keine der mitgelieferten Daten. `GEMEINSAM.md` und die Reihe bitte nicht ändern. Claude wendet jeden Patch an, zeichnet die Orte vorher und nachher und übernimmt nur, was besser aussieht.

Quellen der Daten im Paket: Bayerische Vermessungsverwaltung (www.geodaten.bayern.de, CC BY 4.0, verändert), © OpenStreetMap-Mitwirkende und Overture Maps Foundation (ODbL), Copernicus Sentinel.
