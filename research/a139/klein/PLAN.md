# A139 klein: Wo hilft Albumist ein eigenes Bild-Modell mehr als Apple?

Fassung 3 · 22.12.2026 · Claude (Fassung 1 Fragen-Strang; Fassung 2 nach den Schritten 1 bis 3; Fassung 3 nach der unabhängigen Prüfung) · **eingefroren mit dem
Commit „A139 klein: eingefroren“**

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
| **Serien** derselben Reisen, je drei Fotos mit höchstens drei Minuten Abstand | – | 458 Serien aus allen Konten (hier wird nichts gelernt) | 3, 4 |
| **COCO 2017 mit COCO-Stuff** (`coco_liste.py`), nur Lizenzfelder 4, 5, 7, 8; „ja“ erst ab 5 % der Bildfläche, darunter unklar | rund 16.250 | rund 15.860 | 1a in Teilen, 1b |
| **Störer-Sammlung** (`stoerer_liste.py`) aus Open Images V7, CC BY 2.0: 1.320 Bilder mit bestätigtem Label Beleg, Rechnung, Speisekarte, Ticket, Dokument oder Schild, dazu 400 ohne Text-Label | 544 | 1.176 | 2 |
| **Menschenprobe** (`menschenprobe.py`): 120 Bilder aus Open Images, bei denen Menschen See, Wald, Sonnenuntergang, Sehenswürdigkeit, Gebäude oder Kunst bestätigt oder verneint haben | – | – | prüft nur die Beschrifter |

- **Beschriftung** (`BESCHRIFTUNG.md`, `beschriftung.py`): frische Agenten beschriften Reisefotos, Störer-Sammlung und Menschenprobe gemischt und in
  zufälliger Reihenfolge für alle Themen (ja, nein, unklar), ohne Ergebnisse, Herkunft oder Teilung zu kennen; kein Teilnehmer und kein
  verwandtes Modell beschriftet. Der erste sieht alles, ein zweiter unabhängig ein zufälliges Drittel (ganze Konten); wo beide uneinig sind,
  entscheidet ein dritter. Ein Thema trägt im Reise-Satz kein Urteil, wenn Kappa unter 0,7 liegt oder die Menschenprobe widerspricht: weniger
  als 9 der 14 von Menschen bestätigten Bilder ja oder unklar, oder mehr als 1 der 6 verneinten ja (`auswerten.py`, `unsicher`).
- **Störer zählen nur nach dieser Beschriftung.** Das Label von Open Images heißt nur „kommt im Bild vor“; die Prüfung fand unter den
  bestätigten Bildern rund ein Drittel, die kein Mensch aussortieren würde (Essen als „Speisekarte“, eine Möwe als „Beleg“). „ja“ ist ein
  Störer, „nein“ bei allen fünf Arten ein gutes Foto, „unklar“ fällt weg.
- **Grund für das Drittel:** In der Probe mit 100 Fotos lag Kappa bei 0,97, kein einziges Ja stand gegen ein Nein. Beide Beschrifter sind
  aber dasselbe Modell; ein ganzer zweiter Durchgang findet gemeinsame Irrtümer nicht. Dafür gibt es zwei Proben gegen Menschen: die
  Menschenprobe oben und 100 COCO-Bilder, schon blind beschriftet (von 120 Ja-Feldern bei 1 % Fläche 84 ja, 29 unklar, 7 nein; von 1.232
  Nein-Feldern 1 falsches Ja, 5 unklar).
- **Fast gleiche (4):** je Serie drei Paare, als „fast dasselbe“ (j), „anderes“ (n) oder unklar markiert, ein Drittel der Konten doppelt.
  INRIA Holidays ist draußen (Rechte bei INRIA).
- **Bestes Foto (3):** Fuchs wählt einmal blind rund 60 Paare aus Serien. KonIQ-10k ist draußen (keine klare Lizenz). Mit 60 Paaren
  liegt die Unsicherheit bei rund ±13 Punkten: Diese Aufgabe gibt nur einen Hinweis, kein Urteil.
- **Suche (5):** 30 Reise-Anfragen, je deutsch und englisch (`anfragen.json`), festgelegt vor der Beschriftung; richtig ist, was die
  Beschriftung sagt. Unter fünf richtigen Fotos im Prüfteil fällt eine Anfrage weg. Viele Anfragen teilen Themen, die Trennschärfe reicht
  nicht für ein Urteil: Diese Aufgabe gibt nur einen Hinweis.
- **Gleiche Größe:** Alle Bilder haben die lange Seite 500 (so liefert YFCC sie; die Vorschau der App hat 512), damit niemand die Herkunft
  an der Größe erkennt. Nicht mehr ladbare Bilder und Kopien mit gleichen Bildpunkten fallen vor dem Einfrieren weg.
- CORD, Commons, FUNSD und SROIE entfallen; Open Images hat genug bestätigte Störer mit klarer Lizenz.

Im öffentlichen Repo stehen nur Kennungen, Adressen der Originalquelle, Lizenz, Prüfsummen und Werte. Keine Bilder, keine Konten, keine
Wege. Keine Fotos von Fuchs. Menschen auf den Fotos bleiben drin, weil Reisefotos so aussehen.

## Die Teilnehmer

Alle bekommen dieselben Bildpunkte, belegt durch Prüfsummen, und sehen das ganze Bild ohne Zuschnitt.

| Arm | Was | Lizenz für die App (Matrix vom 15.12.) |
|---|---|---|
| **A1** | Apple, genau wie Albumist heute | vorhanden |
| **A1s** | dieselben Apple-Labels je Album, nur mit gelernter statt fester Schwelle | vorhanden, 0 MB |
| **A2** | alle 1.303 Apple-Labels mit gelernter Zuordnung (logistischer Kopf) | vorhanden, 0 MB |
| **A3** | Apples Bild-Fingerabdruck mit Kopf, bei 4 als Abstand | vorhanden, 0 MB |
| **A4** | Labels und Fingerabdruck zusammen in einem Kopf | vorhanden, 0 MB |
| **B** | SigLIP2 B/16, Text (mehrsprachig) und Kopf | Apache 2.0 |
| **C** | PE-Core S-16-384 (Meta, 2025), Text (nur Englisch gelernt) und Kopf | Apache 2.0 |
| **D** | DINOv2 S mit Kopf, ohne Text | Apache 2.0 |

A1s bis A4 sind wichtig: Vielleicht ist nicht Apple schwach, sondern unsere Regel. Das ließe sich ohne ein einziges Megabyte
verbessern. Die Schwelle 0,8 der App ist sehr streng: Im Kurzbeweis fand sie 17 von 84 richtigen Themen, kein falsches.

- **MobileCLIP ist draußen:** Auch v1 trägt auf Hugging Face inzwischen Apples Lizenz „exclusively for Research Purposes“ (Fassung 8e8a8083, geprüft
  21.12.2026). Das widerspricht der Matrix vom 15.12.; Ersatz ist PE-Core S. DINOv3 verlangt eine Anmeldung, darum DINOv2.
- **Neuere Modelle** (Suche 21.12.2026): TIPSv2 B/14 und EmbeddingGemma 2 gibt es, beide sind noch nicht im Test. Lohnt sich ein eigenes
  Modell, kommen sie in den großen Test.
- **Apples Sprachmodell mit Bildern** geht auf den Macs der Bau-Strecke nicht (`deviceNotEligible`). Das bleibt eine Lücke.

## So wird gemessen (`auswerten.py`, `regel.py`)

1. Jede Quelle fest teilen, Startwert „A139-klein-1“; im Reise-Satz nach Konto, damit nie Fotos derselben Person auf beiden Seiten
   liegen. Köpfe und die Wahl der Variante entstehen nur auf der Entwicklung.
2. **Köpfe:** logistische Regression je Thema auf Reise-Satz und COCO zusammen, Dämpfung aus drei Stufen, alles fünffach überkreuz mit
   Konten als Einheit, für jeden Teilnehmer gleich. Unter zehn Ja-Fotos gibt es keinen Kopf; dann zählt Text oder A1s.
3. **Eine Variante** (Text oder Kopf) je eigenem Modell und Aufgabe, gewählt auf der Entwicklung in der Quelle der Hauptzahl. C bekommt nur den
   englischen Satz, weil es nur Englisch gelernt hat.
4. **Gleich viele falsche Fotos für alle:** Jeder Teilnehmer darf im Prüfteil genau so viele falsche Fotos zeigen wie A1 im selben Thema;
   verglichen wird, wie viele richtige er dabei findet. Die Grenze wird in jeder Ziehung des Bootstraps neu gesetzt. Fassung 2 setzte sie
   einmal auf der Entwicklung; damit hieß es bei exakt gleich guten Teilnehmern in 11 bis 30 % der Fälle „Eigenes Modell“.
5. **Aufgabe 1:** Der Gewinn kommt bei 1a aus dem Reise-Satz, bei 1b aus COCO; die andere Quelle muss in dieselbe Richtung zeigen. Gibt es dort
   kein Thema mit genug Fotos, steht „Gegenprobe: keine“ im Bericht.
6. **Aufgabe 2:** Die Hauptzahl entsteht nur in der Störer-Sammlung, Störer gegen gute Bilder derselben Herkunft. Gegenprobe sind dieselben
   Störer gegen gute Reisefotos. Beim Lernen wiegen Störer und gute Fotos in jeder Quelle gleich viel. Fassung 2 und der erste Stand von
   Fassung 3 verglichen vor allem mit Reisefotos; damit gewann, wer bloß die Herkunft erkennt (in der Prüfung 40 von 48 Fällen falsch, jetzt 0
   von 48; ein echter Vorsprung von 10 bis 25 Punkten wird in 31 von 48 erkannt).
7. **Aufgabe 4:** Ähnlichkeit zweier Vektoren; die Grenze liegt in jeder Ziehung dort, wo 95 % der gemeldeten Paare stimmen.
8. **Aufgabe 5:** A1 sucht wie die App (Begriffe aus dem echten `QueryParser`, je Sprache; Treffer müssen alle Begriffe erfüllen, die sechs
   sichersten oben, dann nach Datum). A1s reiht nach den Labels, A2 kombiniert Köpfe, B und C vergleichen den Suchtext mit dem Bild.
9. Der Prüfteil wird **einmal** gerechnet, nach dem Einfrieren. Gepaarter Bootstrap mit 10.000 Ziehungen, im Reise-Satz über Konten, sonst
   über Bilder, Serien-Konten oder Leitthemen; drei eigene Modelle, darum 98,3-%-Intervalle.
10. Nur beschreibend dazu: gefundene Reisefotos bei 5 falschen je 1.000 und falsche Reisefotos je Thema.

## Wann was gilt (vor dem Ergebnis festgelegt, je Aufgabe)

| Urteil | Bedingung im Prüfteil | Folge |
|---|---|---|
| **Eigenes Modell lohnt sich** | mindestens 10 Punkte besser als A1, untere Grenze über 5; mindestens 5 Punkte besser als die beste Apple-Regel, untere Grenze über 0; beides auch ohne das Thema mit dem größten Gewinn; kein Thema mit gesichertem Verlust über 5 Punkte; Gegenprobe in dieselbe Richtung, gegen A1 und gegen dieselbe Apple-Regel | großer Test samt Größe, Tempo und Akku auf dem iPhone; Fuchs entscheidet |
| **Apple mit besserer Regel** | A1s, A2, A3 oder A4 erfüllt dasselbe gegen A1, kein eigenes Modell schlägt sie | Verbesserung ohne eigenes Modell als Vorschlag an Fuchs |
| **Apple reicht** | obere Grenze des Gewinns aller eigenen Modelle unter 10 Punkten: ein lohnender Gewinn ist ausgeschlossen | erledigt |
| **Unklar** | alles andere, auch unter drei Themen mit genug Fotos | genau das berichten, mit der fehlenden Menge |

Die Aufgaben 3 und 5 geben nur Hinweise. Aufgabe 4 hat heute keinen Stand in der App; dort gilt zuerst: Findet A3 mindestens 80 % der gleichen
Paare, reicht Apple. Sonst lohnt sich ein eigenes Modell, wenn es mindestens 10 Punkte mehr findet als A3, untere Grenze über 5. Unter 40 gleichen
Paaren oder bei Kappa unter 0,7 bleibt es unklar.

**Wie scharf das trennt** (`regel_probe.py 40 300`, 1a und 1b, zwei Fehlerquoten): Sind alle gleich gut oder ist das eigene Modell nur 3 Punkte
besser als die beste Apple-Regel, hieß es in 0 von 320 Fällen „Eigenes Modell“. 20 Punkte Vorsprung werden in 155 von 160 Fällen erkannt, 30
immer, 10 nur in 50 von 160. Ein kleiner Vorsprung geht also eher unter, als dass ein falscher gemeldet wird; der Bericht nennt darum immer auch
die Zahl mit Intervall. Nach dem Einfrieren wird nichts mehr geändert.

## Ablauf

1. **Kurzbeweis: erledigt.** Apple auf einem Mac (Lauf 50912360001): 200 Bilder, 0,25 s je Bild, zweimal gerechnet und einmal einzeln, alle Werte
   auf die letzte Stelle gleich, macOS 27.0.1, 1.303 Labels. Eigene Modelle auf Kaggle (GPU) und auf GitHub-Linux (Lauf 50917231704, rund 0,4 s je
   Bild); gerechnet wird auf GitHub-Linux, weil sich die Werte von dort abholen lassen. Beschriftungs-Probe siehe oben.
2. **Mengen und Lizenzen: erledigt.** Ein Thema braucht im Prüfteil mindestens 40 richtige Fotos im Reise-Satz oder 300 in COCO, sonst wird es nur
   beschrieben. Ab 5 % Fläche erreichen das in COCO Meer, Berge, Gerichte, Flugzeuge, Züge, Hunde, Katzen, Pferde, Autos und Motorräder; nicht
   Boote, Vögel, Fahrräder und Blumen. Welche Themen im Reise-Satz reichen, zeigt erst die Beschriftung; die Grenze 40 steht fest.
3. **Regel durchgespielt: erledigt**, siehe oben. `probe_auswerten.py` rechnet die ganze Auswertung mit erfundenen Rohwerten; alle vier Fälle
   (eigenes Modell gewinnt, Apple-Regel gewinnt, alle gleich, nur die Herkunft erkannt) werden richtig eingeordnet.
4. **Unabhängige Prüfung: erledigt.** Ein frischer Opus-Agent auf max prüfte Fassung 2 (Commit eeeef4d) blind: sechs schwere und elf mittlere
   Funde. Ein zweiter prüfte nur diese Korrekturen (Commit 97b07ed): fünf schwere behoben, der sechste (Herkunft bei Aufgabe 2) nur halb.
   Darum ist Aufgabe 2 vereinfacht, wie oben beschrieben. `probe_auswerten.py` hat dafür den Fall „herkunft“: Der geprüfte Stand fällt darauf
   herein, der jetzige nicht.
5. **Einfrieren in zwei Schritten:** zuerst Plan, Code, Bildlisten (`bilder.tsv`, `reisesatz.tsv`, `stoerer.tsv`,
   `menschenprobe.tsv`, `coco.npz`), Teilung, Suchanfragen und Modell-Fassungen, alles mit Prüfsummen in `eingefroren.sha256` (Commit
   „A139 klein: eingefroren“); dann die fertige Beschriftung mit Prüfsumme (Commit „A139 klein: Beschriftung fest“). Erst danach wird der Prüfteil
   gerechnet.
6. **Hauptlauf:** Beschriftung; Apple auf einem Mac (zwölf kurze Teile nacheinander, 50 gleiche Anker-Bilder in jedem), eigene Modelle auf
   GitHub-Linux. Alles kostenlos, die Bau-Strecke hat auf den Macs Vorrang. `zusammen.py` prüft Prüfsummen, Fassungen und Anker.
7. **Nachrechnen:** ein zweites, unabhängig geschriebenes Skript rechnet alle Kennzahlen aus den Rohwerten nach.
8. **Bericht:** eine Seite für Fuchs in Alltagssprache („Von 100 Strandfotos findet Apple X, das Modell Y“), Werte je Bild und Teilnehmer im Repo.

## Was dieser Test nicht sagt

- Nichts über Akku, Tempo und Größe auf dem iPhone. Das kommt erst, wenn sich ein Modell lohnt.
- COCO-Labels stammen vom COCO Consortium, die Labels von Open Images von Google (beide CC BY 4.0).
- Apple läuft hier auf macOS, nicht auf iOS. Ohne iPhone in der Bau-Strecke lässt sich der Unterschied nicht messen.
- Eigene Modelle könnten COCO- oder Flickr-Bilder aus dem Training kennen. Das hilft ihnen; ein knapper Gewinn zählt darum nicht.
- YFCC-Fotos sind von 2004 bis 2014 und oft mit richtigen Kameras gemacht, nicht mit einem iPhone von heute.
- Beschrifter können gemeinsam irren. Darum die Übereinstimmung je Thema und COCO als zweites Standbein.
- Zeigt A1 bei einem Thema gar kein falsches Foto unter rund 1.900, kann der wahre Wert trotzdem bis 1,6 je 1.000 betragen; die anderen dürfen
  dann bis zum ersten falschen Foto gehen. Zwischen Apple-Regeln und eigenen Modellen ist das fair, A1 selbst ist leicht benachteiligt. Eine
  neue Apple-Schwelle kommt darum erst nach einer Messung an mehr Fotos in die App.
- Die beste Apple-Regel wird im Prüfteil gewählt; eigene Modelle starten bei Gleichstand dadurch rund 2 bis 4 Punkte zurück. Das ist Absicht.
- Bei Aufgabe 4 steht „mindestens 80 %“ ohne Intervall; der Bericht nennt den Abstand der eigenen Modelle immer dazu.
- Bei Aufgabe 1 gilt die Grenze für Reisefotos und COCO zusammen; die falschen Reisefotos je 1.000 stehen neben dem Urteil.
