# A139 klein: Wo hilft Albumist ein eigenes Bild-Modell mehr als Apple?

Fassung 1 · 21.12.2026 · Claude (Fragen-Strang) · **noch nicht eingefroren, noch nichts gerechnet**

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

## Der Weg aus der Sackgasse: ein eigener, vollständig beschrifteter Reise-Satz

r6 suchte fertige Bilder, auf denen alle Themen sicher fehlen. Die gibt es nicht. Wir beschriften sie selbst:

- **Reise-Satz:** rund 1.500 Fotos aus rund 150 echten Reisen öffentlicher Konten (YFCC100M, je Foto CC0, gemeinfrei, CC BY oder
  CC BY-SA), zufällig gezogen, nicht nach Motiv gesucht. So stimmt auch, wie oft ein Motiv auf Reisen vorkommt.
- **Beschriftung:** zwei frische Agenten beschriften jedes Foto unabhängig voneinander für alle Themen aus 1a, 1b und 2 (ja,
  nein, unklar), ohne Ergebnisse irgendeines Teilnehmers zu kennen. Bei Uneinigkeit entscheidet ein dritter. Kein
  Teilnehmer und kein verwandtes Modell beschriftet. Berichtet wird die Übereinstimmung (Kappa) je Thema; unter 0,7 wird
  das Thema nur beschrieben. Zuerst 100 Fotos als Probe, dann die Kosten hochrechnen.
- **Menge für sichere Zahlen:** COCO 2017 samt COCO-Stuff ist je Klasse vollständig beschriftet. Damit bekommen Boote,
  Flugzeuge, Züge, Meer, Berge, Gerichte (in Teilen) und der Alltag 1b Tausende echte Gegenbeispiele. Nur Bilder, deren
  Lizenzfeld gewerbliche Nutzung erlaubt (4, 5, 7, 8; 6 vorher klären).
- **Zweite Meinung:** Open Images V7 (bestätigte und abgelehnte Labels, 21.12. gezählt). Abgelehnt sind dort nur wenige und
  schwere Fälle, zum Beispiel Berge 1.769 / 139, Seen 426 / 164, Meer 2.923 / 662, Sonnenuntergang 210 / 73. Nur beschreibend.
- **Störer (2):** Belege aus CORD v2 (CC BY 4.0), dazu freie Fotos von Tickets, Speisekarten und Schildern (Commons, je Datei
  geprüft). Gegenbeispiele sind die normalen Fotos des Reise-Satzes. FUNSD und SROIE bleiben draußen (Lizenz).
- **Bestes Foto (3):** Paare aus derselben Reise und demselben Ort. Das Urteil geben Menschen: Fuchs wählt einmal blind rund
  60 Paare (etwa fünf Minuten, freiwillig). Als Menge dazu KonIQ-10k (menschliche Noten, Lizenz vorher prüfen). Urteile
  von Agenten zählen hier nur als Hinweis.
- **Fast gleiche (4):** Serien aus dem Reise-Satz (gleicher Ort, wenige Minuten Abstand), von den zwei Beschriftern als
  „dasselbe Motiv“ oder „anderes“ markiert. INRIA Holidays als zweite Quelle, falls die Lizenz es erlaubt.
- **Suche (5):** 60 Reise-Anfragen, deutsch und englisch, vor dem Lauf festgelegt; richtig ist, was die Beschriftung sagt.

Im öffentlichen Repo stehen nur Kennungen, Lizenz, Prüfsummen und Werte. Keine Bilder, keine Konten, keine Wege. Keine Fotos von
Fuchs. Menschen auf den Fotos bleiben drin, weil Reisefotos so aussehen; das Ergebnis wird mit und ohne Menschen gezeigt.

## Die Teilnehmer

Alle bekommen dieselbe Datei: lange Seite 512 Punkte wie die Vorschau in der App (`VisionAnalyzer.swift`).

| Arm | Was | Lizenz für die App (Matrix vom 15.12.) |
|---|---|---|
| **A1** | Apple, genau wie Albumist heute | vorhanden |
| **A2** | Apple-Labels mit gelernter Zuordnung (logistischer Kopf); für 3 Ästhetik plus Kopf | vorhanden, 0 MB |
| **A3** | Apples Bild-Fingerabdruck, mit Kopf oder als Abstand (Aufgabe 4) | vorhanden, 0 MB |
| **B** | SigLIP2 B/16, Text (mehrsprachig) und Kopf | Apache 2.0 |
| **C** | MobileCLIP v1, Text (nur Englisch) und Kopf | erlaubt mit Hinweis; MobileCLIP2 ist verboten |
| **D** | DINOv2 S oder DINOv3 S mit Kopf, ohne Text | Apache 2.0 oder Meta mit Hinweis „Built with DINOv3“ |

A2 und A3 sind wichtig: Vielleicht ist nicht Apple schwach, sondern unsere Regel. Das ließe sich ohne ein einziges Megabyte
verbessern. Vor dem Einfrieren einmal nachsehen, ob es Ende 2026 ein besseres kleines Modell mit passender Lizenz gibt.
Apples Sprachmodell mit Bildern (iOS 27) wird im Kurzbeweis auf Verfügbarkeit geprüft; geht es auf dem Mac der Bau-Strecke
nicht, steht das als Lücke im Bericht.

## So wird gemessen

1. Jede Quelle fest teilen: **Entwicklung** 50 %, **Prüfteil** 50 %, Startwert „A139-klein-1“. Reise-Satz nach Konto geteilt, damit
   nie Fotos derselben Person auf beiden Seiten liegen. Köpfe und Schwellen entstehen nur auf der Entwicklung.
2. Je eigenem Modell und Aufgabe wird auf der Entwicklung **eine** Variante gewählt.
3. Schwellen so setzen, dass auf der Entwicklung nicht mehr Fehler entstehen als bei A1 im selben Thema.
4. Der Prüfteil wird **einmal** gerechnet, nach dem Einfrieren.
5. Gepaarter Bootstrap mit 10.000 Ziehungen, im Reise-Satz über Konten, in COCO über Bilder. Drei eigene Modelle, darum
   98,3-%-Intervalle je Modell.
6. Aufgabe 1 zählt nur als gewonnen, wenn Reise-Satz und COCO in dieselbe Richtung zeigen.

## Wann was gilt (vor dem Ergebnis festgelegt, je Aufgabe)

| Urteil | Bedingung im Prüfteil | Folge |
|---|---|---|
| **Eigenes Modell lohnt sich** | mindestens 10 Punkte besser als A1, untere Grenze über 5; besser als der beste Apple-Kopf, untere Grenze über 0; bei 1 und 2 falsche Fotos höchstens +1 je 1.000 (obere Grenze); bei 1 kein Thema mit gesichertem Verlust über 5 Punkte | großer Test samt Größe, Tempo und Akku auf dem iPhone; Fuchs entscheidet |
| **Apple mit besserer Regel** | A2 oder A3 erfüllt dasselbe gegen A1, kein eigenes Modell schlägt sie | Verbesserung ohne eigenes Modell als Vorschlag an Fuchs |
| **Apple reicht** | obere Grenze des Gewinns aller eigenen Modelle unter 5 Punkten | erledigt |
| **Unklar** | alles andere | genau das berichten, mit der fehlenden Menge |

Aufgabe 4 hat heute keinen Stand in der App. Dort gilt: Schafft A3 bei 95 % richtigen Paaren mindestens 80 % der Paare, reicht Apple.
Ein eigenes Modell muss mindestens 10 Punkte mehr finden. Ob COCO für „+1 je 1.000“ genug Gegenbeispiele hat und der
Reise-Satz für 5 Punkte reicht, zeigt Schritt 3; sonst werden Menge oder Grenze **vor** dem Einfrieren geändert, danach nie.

## Ablauf

1. **Kurzbeweis** (CLAUDE.md Regel 8): 200 Bilder. Ein Mac der Bau-Strecke rechnet Apple, höchstens 10 Minuten und nur bei leerer
   Warteschlange; Kaggle rechnet die eigenen Modelle. Zu klären: Läuft Vision in der Mac-VM, sind die Werte bei Wiederholung
   gleich, welches macOS, Zeit je Bild. Dazu die Beschriftungs-Probe mit 100 Fotos.
2. **Mengen und Lizenzen** je Quelle zählen. Ein Thema braucht im Prüfteil mindestens 40 richtige Fotos im Reise-Satz oder 300 in
   COCO, sonst wird es nur beschrieben. Diese Liste steht vor dem Einfrieren fest.
3. **Regel durchspielen** mit erfundenen Armen (deutlich besser, gleich, schlechter): Jeder Fall muss richtig eingeordnet werden.
4. **Unabhängige Prüfung:** ein frischer Opus-Agent auf max prüft Plan, Code, Beschriftung und Kurzbeweis blind, eine Runde.
5. **Einfrieren:** Commit mit Prüfsummen von Bildlisten, Teilung, Beschriftung, Suchanfragen, Modellgewichten und Code.
6. **Hauptlauf:** Apple auf dem Mac, eigene Modelle auf Kaggle. Alles kostenlos, die Bau-Strecke hat auf den Macs Vorrang.
7. **Nachrechnen:** ein zweites, unabhängig geschriebenes Skript rechnet alle Kennzahlen aus den Rohwerten nach.
8. **Bericht:** eine Seite für Fuchs in Alltagssprache („Von 100 Strandfotos findet Apple X, das Modell Y“), Rohwerte je Bild im Repo.

## Was dieser Test nicht sagt

- Nichts über Akku, Tempo und Größe auf dem iPhone. Das kommt erst, wenn sich ein Modell lohnt.
- Apple läuft hier auf macOS, nicht auf iOS. Ohne iPhone in der Bau-Strecke lässt sich der Unterschied nicht messen.
- Eigene Modelle könnten COCO- oder Flickr-Bilder aus dem Training kennen. Das hilft ihnen; ein knapper Gewinn zählt darum nicht.
- YFCC-Fotos sind von 2004 bis 2014 und oft mit richtigen Kameras gemacht, nicht mit einem iPhone von heute.
- Beschrifter können gemeinsam irren. Darum die Übereinstimmung je Thema und COCO als zweites Standbein.
