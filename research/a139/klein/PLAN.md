# A139 klein: Wo hilft Albumist ein eigenes Bild-Modell mehr als Apple?

Fassung 2 · 21.12.2026 · Claude (Fassung 1 Fragen-Strang, Fassung 2 Modelltest-Strang nach den Schritten 1 bis 3) · **noch nicht eingefroren**

Auftrag Fuchs 21.12.: 22:43 „Und ja zum modelltest. Aber auf Profi Niveau“, 22:45 „Modelltest natürlich voll auf Reisen
ausgerichtet und auf alles andere was wir brauchen“ (E30-97, baut auf E30-57 auf). Dieser Plan ersetzt für die erste
Entscheidung das Protokoll r6 (100.000 Fotos, nie eingefroren, weil kein Bild mit belegtem Fehlen aller 23 Themen zu finden
war). Er entscheidet nur, wo sich ein eigenes Modell überhaupt lohnt. An der App ändert sich nichts.

## Fünf Aufgaben, fünf Urteile

| Nr | Aufgabe | So macht es die App heute | Hauptzahl | Gewicht |
|---|---|---|---|---|
| 1a | Reise-Motive: Meer, Berge, Seen, Wald, Sonnenuntergang, Sehenswürdigkeiten, Architektur, Kunst, Gerichte, Boote, Flugzeuge, Züge | Apple-Labels, Album ab 0,8 (`ImageTaxonomy`) | gefundene richtige Fotos, ohne mehr falsche | am höchsten |
| 1b | Alltag: Hunde, Katzen, Pferde, Vögel, Autos, Motorräder, Fahrräder, Blumen | wie 1a | wie 1a | mittel |
| 2 | Störer: Belege, Tickets, Speisekarten, Dokumente, Schilder | `isDocumentLike` und Apples `isUtility` | übersehene Störer, ohne mehr gute Reisefotos zu verlieren | hoch |
| 3 | Bestes Foto für Film und Titelbild | Apples Ästhetik-Wert (`TripPhotos.showingOrder`) | Übereinstimmung mit Menschen im Paarvergleich | hoch |
| 4 | Fast gleiche Fotos einer Reise | gar nicht | gefundene Paare bei 95 % richtigen | hoch |
| 5 | Freie Suche, deutsch und englisch, zum Beispiel „Strand mit Hund“ | feste Begriffe (`QueryParser`, Apple-Labels) | richtige unter den ersten zehn | hoch |

## Die Bilder

r6 suchte fertige Bilder, auf denen alle Themen sicher fehlen. Die gibt es nicht. Darum ein eigener, vollständig beschrifteter
Reise-Satz, und COCO für die große Menge:

| Quelle | Entwicklung | Prüfteil | Wofür |
|---|---|---|---|
| **Reise-Satz** (`reisen_ziehen.py`): YFCC100M, 100 Mio. Zeilen gelesen, 4.278 Konten mit passender Reise, davon 300 Konten gezogen, je eine Reise mit zehn Fotos, zufällig statt nach Motiv; CC BY und CC BY-SA, dazu CC0 und gemeinfrei, wo vorhanden | 100 Konten, 1.000 Fotos | 200 Konten, 2.000 Fotos | 1a, 1b, 2, 5 |
| **Serien** derselben Reisen, je drei Fotos mit höchstens drei Minuten Abstand | 154 Serien | 304 Serien | 3, 4 |
| **COCO 2017 mit COCO-Stuff** (`coco_liste.py`), nur Lizenzfelder 4, 5, 7, 8 | 16.252 | 15.862 | 1a in Teilen, 1b, falsche Fotos |
| **Open Images V7** (`stoerer_liste.py`), von Menschen bestätigt, CC BY 2.0: Beleg 300, Speisekarte 300, Dokument 300, Schild 300, Ticket 68, dazu 600 Bilder ohne Text-Label | 922 | 946 | 2 |

- **Beschriftung des Reise-Satzes** (`BESCHRIFTUNG.md`): frische Agenten beschriften jedes Foto für alle Themen (ja, nein, unklar), ohne
  Ergebnisse irgendeines Teilnehmers zu kennen; kein Teilnehmer und kein verwandtes Modell beschriftet. Der erste Beschrifter sieht
  alle Fotos, ein zweiter unabhängig die Fotos eines zufälligen Drittels der Konten; bei Uneinigkeit entscheidet ein dritter. Kappa je
  Thema; unter 0,7 wird das Thema nur beschrieben.
- **Grund für das Drittel:** In der Probe mit 100 Fotos lag Kappa bei 0,97, kein einziges Ja stand gegen ein Nein. Beide Beschrifter sind
  aber dasselbe Modell; ein zweiter Durchgang findet also kaum gemeinsame Irrtümer. Dafür gibt es die Probe gegen Menschen: 100
  COCO-Bilder, blind beschriftet, gegen die Wahrheit von COCO: von 120 Ja-Feldern 84 ja, 29 unklar, 7 nein; von 1.232 Nein-Feldern
  1 falsches Ja, 5 unklar.
- **Fast gleiche (4):** je Serie drei Paare, von einem Beschrifter als „dasselbe Motiv“ (j), „anderes“ (n) oder unklar markiert, ein
  zufälliges Drittel doppelt. INRIA Holidays ist draußen (Rechte bei INRIA).
- **Bestes Foto (3):** Fuchs wählt einmal blind rund 60 Paare aus Serien. KonIQ-10k ist draußen (keine klare Lizenz). Mit 60 Paaren
  liegt die Unsicherheit bei rund ±13 Punkten: Diese Aufgabe gibt nur einen Hinweis, kein Urteil.
- **Suche (5):** 30 Reise-Anfragen, je deutsch und englisch (`anfragen.json`), festgelegt vor der Beschriftung des Prüfteils; richtig ist,
  was die Beschriftung sagt. Unter fünf richtigen Fotos im Prüfteil fällt eine Anfrage weg.
- CORD, Commons, FUNSD und SROIE entfallen; Open Images hat genug bestätigte Störer mit klarer Lizenz.

Im öffentlichen Repo stehen nur Kennungen, Adressen der Originalquelle, Lizenz, Prüfsummen und Werte. Keine Bilder, keine Konten, keine
Wege. Keine Fotos von Fuchs. Menschen auf den Fotos bleiben drin, weil Reisefotos so aussehen.

## Die Teilnehmer

Alle bekommen dieselbe Datei: lange Seite 512 Punkte wie die Vorschau in der App (`VisionAnalyzer.swift`).

| Arm | Was | Lizenz für die App (Matrix vom 15.12.) |
|---|---|---|
| **A1** | Apple, genau wie Albumist heute | vorhanden |
| **A2** | Apple-Labels mit gelernter Zuordnung (logistischer Kopf); für 3 Ästhetik plus Kopf | vorhanden, 0 MB |
| **A3** | Apples Bild-Fingerabdruck, mit Kopf oder als Abstand (Aufgabe 4) | vorhanden, 0 MB |
| **B** | SigLIP2 B/16, Text (mehrsprachig) und Kopf | Apache 2.0 |
| **C** | PE-Core S-16-384 (Meta, 2025), Text (nur Englisch gelernt) und Kopf | Apache 2.0 |
| **D** | DINOv2 S mit Kopf, ohne Text | Apache 2.0 |

A2 und A3 sind wichtig: Vielleicht ist nicht Apple schwach, sondern unsere Regel. Das ließe sich ohne ein einziges Megabyte
verbessern.

- **MobileCLIP ist draußen:** Auch v1 trägt auf Hugging Face inzwischen Apples Lizenz „exclusively for Research Purposes“ (Fassung 8e8a8083, geprüft
  21.12.2026). Das widerspricht der Matrix vom 15.12.; Ersatz ist PE-Core S. DINOv3 verlangt eine Anmeldung, darum DINOv2.
- **Neuere Modelle** (Suche 21.12.2026): TIPSv2 B/14 und EmbeddingGemma 2 gibt es, beide sind noch nicht im Test. Lohnt sich ein eigenes
  Modell, kommen sie in den großen Test.
- **Apples Sprachmodell mit Bildern** geht auf den Macs der Bau-Strecke nicht (`deviceNotEligible`). Das bleibt eine Lücke.

## So wird gemessen (`auswerten.py`, `regel.py`)

1. Jede Quelle fest teilen, Startwert „A139-klein-1“; im Reise-Satz nach Konto, damit nie Fotos derselben Person auf beiden Seiten
   liegen. Köpfe und Schwellen entstehen nur auf der Entwicklung.
2. **Köpfe:** logistische Regression je Thema auf Reise-Satz und COCO zusammen, Dämpfung aus drei Stufen, alles fünffach überkreuz mit
   Konten als Einheit, für jeden Teilnehmer gleich. Unter zehn Ja-Fotos auf der Entwicklung gibt es keinen Kopf.
3. **Eine Variante** (Text oder Kopf) je eigenem Modell und Aufgabe, gewählt auf der Entwicklung.
4. **Aufgabe 1:** Schwelle je Thema so, dass auf der Entwicklung nicht mehr falsche Fotos entstehen als bei A1. Der Gewinn kommt bei 1a aus
   dem Reise-Satz, bei 1b aus COCO; falsche Fotos und Verluste je Thema kommen immer aus COCO, weil 2.000 Reisefotos „+1 je 1.000“ nicht
   belegen können. Beide Quellen müssen in dieselbe Richtung zeigen.
5. **Aufgabe 2:** Apples `isUtility` hält auch viele gute Reisefotos für Störer (im Kurzbeweis 11 von 100). Darum gilt hier: Jeder Teilnehmer
   darf im Prüfteil genau so viele gute Reisefotos verlieren wie A1; verglichen werden die gefundenen Störer, jede Art gleich schwer.
   Die Grenze wird in jeder Bootstrap-Ziehung neu gesetzt. Die 600 Bilder ohne Text verhindern, dass ein Kopf nur die Sammlung erkennt.
6. **Aufgabe 4:** Ähnlichkeit zweier Vektoren, Schwelle auf der Entwicklung für 95 % richtige Paare.
7. **Aufgabe 5:** A1 sucht wie `Search.swift` heute (Treffer müssen alle Begriffe erfüllen, sichere Kategorien zuerst). A2 kombiniert die Köpfe
   der Begriffe, B und C vergleichen den Suchtext mit dem Bild.
8. Der Prüfteil wird **einmal** gerechnet, nach dem Einfrieren. Gepaarter Bootstrap mit 10.000 Ziehungen, im Reise-Satz über Konten,
   sonst über Bilder oder Anfragen; drei eigene Modelle, darum 98,3-%-Intervalle.
9. Nur beschreibend dazu: gefundene Fotos bei 5 falschen je 1.000, auch für Apples rohe Labels. Die Schwelle 0,8 der App ist sehr streng
   (Kurzbeweis: 17 von 84 richtigen Themen gefunden, kein falsches); diese Zahl zeigt, was dahinter liegt.

## Wann was gilt (vor dem Ergebnis festgelegt, je Aufgabe)

| Urteil | Bedingung im Prüfteil | Folge |
|---|---|---|
| **Eigenes Modell lohnt sich** | mindestens 10 Punkte besser als A1, untere Grenze über 5; besser als der beste Apple-Kopf, untere Grenze über 0; bei 1 und 2 falsche Fotos höchstens +1 je 1.000 (obere Grenze); bei 1 kein Thema mit gesichertem Verlust über 5 Punkte | großer Test samt Größe, Tempo und Akku auf dem iPhone; Fuchs entscheidet |
| **Apple mit besserer Regel** | A2 oder A3 erfüllt dasselbe gegen A1, kein eigenes Modell schlägt sie | Verbesserung ohne eigenes Modell als Vorschlag an Fuchs |
| **Apple reicht** | obere Grenze des Gewinns aller eigenen Modelle unter 5 Punkten | erledigt |
| **Unklar** | alles andere | genau das berichten, mit der fehlenden Menge |

Bei Aufgabe 2 entfällt „+1 je 1.000“ (gleich viele Verluste, siehe oben), Aufgabe 3 bekommt kein Urteil. Aufgabe 4 hat heute keinen Stand in der App. Dort gilt: Schafft A3 bei 95 % richtigen Paaren mindestens 80 % der Paare, reicht Apple.
Ein eigenes Modell muss mindestens 10 Punkte mehr finden. Nach dem
Einfrieren wird nichts mehr geändert.

## Ablauf

1. **Kurzbeweis: erledigt.** Apple auf einem Mac (Lauf 50912360001): 200 Bilder, 0,25 s je Bild, zweimal gerechnet und einmal einzeln, alle Werte
   auf die letzte Stelle gleich, macOS 27.0.1, 1.303 Labels. Eigene Modelle auf Kaggle (GPU) und auf GitHub-Linux (Lauf 50917231704, rund 0,4 s je
   Bild); gerechnet wird auf GitHub-Linux, weil sich die Werte von dort abholen lassen. Beschriftungs-Probe siehe oben.
2. **Mengen und Lizenzen: erledigt.** Ein Thema braucht im Prüfteil mindestens 40 richtige Fotos im Reise-Satz oder 300 in COCO, sonst wird es nur
   beschrieben. In COCO erreichen das Meer 690, Berge 369, Gerichte 989, Boote 319, Flugzeuge 492, Züge 527, Hunde 476, Katzen 471, Pferde
   428, Autos 986, Motorräder 374; nicht Vögel 264, Fahrräder 280, Blumen 178. Welche Themen im Reise-Satz reichen, zeigt erst die
   Beschriftung; die Grenze 40 steht fest.
3. **Regel durchgespielt: erledigt.** `regel_probe.py`: Mit 75 Konten im Prüfteil wurde „alle gleich gut“ nie erkannt, mit 200 Konten sind 70 von
   72 Fällen richtig; darum 200. `probe_auswerten.py` rechnet die ganze Auswertung mit erfundenen Rohwerten und eingepflanztem Sieger durch.
4. **Unabhängige Prüfung:** ein frischer Opus-Agent auf max prüft Plan, Code, Beschriftung und Kurzbeweis blind, eine Runde.
5. **Einfrieren:** Commit mit Prüfsummen von Bildlisten, Teilung, Beschriftung, Suchanfragen, Modellgewichten und Code.
6. **Hauptlauf:** Beschriftung, Apple auf Macs (acht Teile, höchstens zwei Macs zugleich, 50 gleiche Anker-Bilder auf jedem), eigene Modelle auf
   GitHub-Linux. Alles kostenlos, die Bau-Strecke hat auf den Macs Vorrang. `zusammen.py` prüft Prüfsummen, Fassungen und Anker.
7. **Nachrechnen:** ein zweites, unabhängig geschriebenes Skript rechnet alle Kennzahlen aus den Rohwerten nach.
8. **Bericht:** eine Seite für Fuchs in Alltagssprache („Von 100 Strandfotos findet Apple X, das Modell Y“), Werte je Bild und Teilnehmer im Repo.

## Was dieser Test nicht sagt

- Nichts über Akku, Tempo und Größe auf dem iPhone. Das kommt erst, wenn sich ein Modell lohnt.
- Apple läuft hier auf macOS, nicht auf iOS. Ohne iPhone in der Bau-Strecke lässt sich der Unterschied nicht messen.
- Eigene Modelle könnten COCO- oder Flickr-Bilder aus dem Training kennen. Das hilft ihnen; ein knapper Gewinn zählt darum nicht.
- YFCC-Fotos sind von 2004 bis 2014 und oft mit richtigen Kameras gemacht, nicht mit einem iPhone von heute.
- Beschrifter können gemeinsam irren. Darum die Übereinstimmung je Thema und COCO als zweites Standbein.
