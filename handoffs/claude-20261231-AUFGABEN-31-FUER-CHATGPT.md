# Aufgaben für ChatGPT, Teil 31: Womit werden die auffälligsten Stellen im Film besser? (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 07:53 deutscher Zeit: „Aber wir hatten doch vorhin gerade gesagt das wir sinnvoll weitersucjen?“ Grundlage ist E30-105. Nichts hier ist eine Freigabe.

**Auftrag in einem Satz:** Dein Bildvergleich aus Teil 26 nennt zehn wiederkehrende Unterschiede. Such dafür freie Daten, freie Modelle oder eine rechenbare Regel, die Sache mit dem größten Gewinn zuerst.

Was bis Samstagabend, 2. Januar, da ist, kann noch in den Film. Darum lieber drei Dinge, die wir morgen einbauen können, als dreißig Hinweise.

## 1. Steile Felsen (das Wichtigste)

**Nachtrag 08:02:** Die 14 Bilder sind einen Tag alt. Wo die Karte eine Klippe einträgt, stehen inzwischen senkrechte Wände, zum Beispiel in Railay. **Offen ist der Steilhang ohne eingetragene Klippe**, zum Beispiel am Machu Picchu. Leg das Gewicht bei b) darauf.

In sechs von 14 Bildern werden Felstürme und Wände zu runden, grünen Hügeln: Railay, Palau, Machu Picchu, Uluru, Olchon, Arenal. Unser Boden kommt dort aus einem Höhenmodell mit rund 15 bis 30 Metern je Punkt; eine Wand von 100 Metern liegt darin auf drei bis sechs Punkten.

a) **Daten:** Gibt es für die folgenden Orte freie Höhen feiner als 10 Meter oder ein freies vermessenes 3D-Modell? Railay und Ko Phi Phi, Halong-Bucht, El Nido, Rock Islands (Palau), Machu Picchu, Uluru und Kata Tjuta, Guilin mit Yangshuo, Zhangjiajie, Huangshan, Meteora, Sigiriya, Zuckerhut mit Corcovado (Rio), Tafelberg (Kapstadt), Milford Sound, Piton-Berge (St. Lucia), Tsingy (Madagaskar), Wadi Rum, Petra, Kappadokien.
b) **Regel ohne neue Daten:** Was steht in der freien Karte an diesen Orten schon (`natural=cliff`, `bare_rock`, `peak` mit `ele`, Umriss kleiner Inseln, `climbing`)? Leite daraus eine Regel ab, die aus Umriss, Gipfelhöhe und Klippenlinie steile Flanken macht, ohne einen echten sanften Hügel zu verfälschen. Rechne sie an drei Orten vor und nenn für jeden **belegte** Maße (Gipfelhöhe, Breite am Wasser, Höhe der Wand, Quelle). Nenn auch drei Orte, an denen die Regel nichts ändern darf.
c) **Fels statt Wald:** Woran erkennt man aus Neigung, Satellitenfarbe und Karte, ob eine Flanke kahl ist? Eine Schwelle mit Quelle, keine aus dem Gefühl.

## 2. Der türkise Rand um jede Insel

Unser Bild setzt fast überall denselben hellen Saum. Gibt es freie Meerestiefen für flaches Wasser, feiner als 100 Meter, die man ohne Konto laden darf? Wenn nein: Welche Eigenschaft im Satellitenbild (Sentinel-2, mit Infrarot) trennt helles Flachwasser sicher von tiefem Wasser direkt an einer Felswand? Eine Rechenregel mit Quelle und zwei Orten je Fall.

## 3. Gleise, Zufahrten, Terrassen, Kuppeln

- **Gleise vor Bahnhöfen:** In Köln liegt dort eine braune Platte. Die Gleise stehen in der freien Karte (`railway=rail`, `gauge`, `service`). Welche einfache Zeichenregel ergibt aus ihnen ein glaubwürdiges Gleisfeld (Abstand, Schotterbreite, Schwellen, Weichen)? Maße aus einer amtlichen oder technischen Quelle.
- **Terrassen und Stützmauern:** Woran erkennt man sie in der Karte, wie hoch sind sie üblicherweise je Gegend, mit Quelle?
- **Kleine Kuppeln, Laternen, Glockenträger:** An welchen Einträgen der Karte hängen sie, wenn der Hauptbau ein Flachdach nennt?

## 4. Freie Modelle zum Aufstellen

Je bis zu fünf fertige 3D-Modelle in glTF, OBJ oder FBX unter CC0 oder CC BY, ohne Konto ladbar, für: Segler mit Mast, Fischerboot, Longtail-Boot, Ausflugsschiff auf Flüssen, Gondel, Windmühle, Leuchtturm, Minarett, Pagode, Stupa, Palme (Kokos und Dattel), Zypresse, Schirmkiefer.

## Was ein Fund erfüllen muss, sonst zählt er nicht

1. Lizenz erlaubt den Verkauf in einer App: CC0, gemeinfrei, CC BY oder offene Lizenz eines Amts. **Nicht** NC, ND, SA, „für Forschung“ oder ohne Angabe. Daten aus OpenStreetMap sind erlaubt, die haben wir schon.
2. Du hast den Lizenzsatz selbst am Eintrag gelesen und schreibst ihn wörtlich dazu (zwei bis zwölf Wörter).
3. Der Herausgeber darf es vergeben: keine hochgeladenen Fremdbilder, keine aus Spielen oder von Google abgezogenen Modelle.
4. Frei ladbar, ohne Konto, Antrag oder Captcha. Die Datei selbst bitte nicht laden; Adresse, Format, Größe und, wo angegeben, Zahl der Dreiecke nennen.
5. **Schon geprüft, nicht noch einmal:** GEM-15, Copernicus GLO-30, SRTM, AW3D30, CartoDEM (Indien, wird verkauft), HGM (Türkei, wird verkauft), EEA-10 (nur Behörden), USGS 3DEP, NOAA-Laser, Poly Haven und ambientCG für Oberflächen, Macrostrat für die Gesteinsart, OpenAerialMap, die Quellen in `kampagnen/welt/quellen-geprueft.json` und in `kampagnen/bilder/`.

## Ehrlich bleiben

Nichts raten, nichts erfinden. Findest du für einen Punkt nichts Brauchbares, schreib „nichts gefunden“ und wo du gesucht hast; das spart uns die Suche. Was du nicht geöffnet hast, steht unter „nicht geprüft“.

## Ablage

`handoffs/chatgpt-ZUTATEN-1.md`, dazu die Funde als `kampagnen/welt/zutaten/chatgpt-zutaten.json` mit den Feldern `thema, ort, name, herausgeber, eintrag, datei, format, groesse, genauigkeit_m, dreiecke, lizenz, lizenz_wort, nennung, warum_hilft_es`. Ein Pull Request, nach jedem Abschnitt ein Stand. Ganz oben im Bericht: die drei Dinge, die du zuerst einbauen würdest.
