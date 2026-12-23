# A139: unabhängiges Nachrechnen (PLAN.md, Ablauf Punkt 7)

Fragen-Strang, 23.12.2026, 01:15 bis 01:24 deutscher Zeit. Stand: Research 30dd992, Zweig claude/project-thread-jqe3hh. Eigenes Programm, nur nach PLAN.md und Rohwerten
geschrieben; `auswerten.py`, `regel.py` und `ergebnis/` lagen bis nach der ersten eigenen Rechnung in einem gesperrten Ordner.

**Ergebnis: alle Urteile bestätigt.** 1a „Apple mit besserer Regel“ (A2, A3, A4), 1b dasselbe (A1s, A3, A4), 2 dasselbe (A4), 4 „Unklar“.

| Geprüft | Ergebnis |
|---|---|
| Wahrheit je Bild und Thema aus `themen.tsv` und `coco.npz` (19.946 Bilder) | 0 Abweichungen |
| Regel der App (Labels, 0,8; Dokumente 0,5 oder „utility“), aus dem App-Code e049e6e abgeleitet, gegen die Rohwerte | 0 Abweichungen |
| 1a, 1b, 4: gefundene Fotos, Gewinne, Gegenproben | auf eine Stelle nach dem Komma gleich |
| 2: Hauptzahl und Gegenprobe | gleich, sobald über Arten gemittelt wird (siehe unten) |
| Intervalle (2.000 bis 4.000 eigene Ziehungen) | höchstens rund 2 Punkte anders, kein Urteil ändert sich |
| 5: SigLIP2 und PE, 28 Suchen, deutsch und englisch | 0 Abweichungen; die Suche der App (A1), A1s und A2 bei Aufgabe 5 nicht nachgerechnet |
| 90 Köpfe aus den Rohwerten neu gelernt (15 Themen, 6 Teilnehmer, eigene Dämpfung und Teilung) | alle drei Urteile bleiben; A4 trägt überall, A2 und A3 wechseln |

## Was der Bericht beachten soll

1. **Drei Festlegungen stehen nicht oder nur versteckt im Plan.** a) Aufgabe 2 mittelt über Ticket, Dokument und Schild (je mindestens 40 Fotos). Zählt man alle Störer
   zusammen, erfüllen auch A2 und A3 die Bedingung; das Urteil bleibt gleich. b) Die Grenze für falsche Fotos gilt bei Aufgabe 1 für Reise-Satz und COCO zusammen; das steht
   nur unter „Was dieser Test nicht sagt“. Rechnet man je Quelle, erfüllt auch A1s bei 1a; Urteil gleich. c) Bei der Suche fallen Fotos mit unklarem Thema aus der Reihe.
2. **Die Zahlen bei null oder einem erlaubten falschen Foto springen.** Bei Autos findet A4 mit dem offiziellen Kopf 49 %, mit meinem 73 %, bei gleicher mittlerer Präzision
   (0,946). Bei 1b schrumpft der Vorsprung von SigLIP2 vor der besten Apple-Regel von 18 Punkten auf minus 3. Belastbar ist nur: „Apples Werte mit einer besseren Regel, ein eigenes
   Modell ist nicht gesichert besser“, nicht welche der Apple-Regeln und nicht einzelne Themen.
3. Ruhiger ist die Zusatzzahl bei 5 falschen je 1.000 Reisefotos (Mittel der fünf Motive): A1s 62,8 %, A4 76,8 %, A3 79,5 %, SigLIP2 85,7 %; die App heute 17,5 % bei rund 1,4 falschen.
4. Nebenbefund für die App (Z429): Fünf der zehn Dokument-Labels in `documentLabels` gibt es bei Apple nicht (paper, letter, text, menu, invoice).
