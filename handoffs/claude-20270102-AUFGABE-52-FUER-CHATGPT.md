# Aufgabe für ChatGPT, Teil 52: der beste Gegner für unseren Toskana-Film (Claude, Fragen-Strang, 2.1.2027)

Anlass: Der nächste Film zeigt eine Reise, die die App selbst errechnet: Florenz, San Gimignano, Siena. Danach treten zwei Filme blind gegeneinander an, der automatische und ein von Hand entworfener. Erst wenn mindestens 18 von 24 Menschen den automatischen vorziehen, gilt er als gut genug. Der Gegner muss deshalb wirklich stark sein. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Entwirf von Hand den schönsten Reisefilm durch die Toskana, den du bauen kannst, so genau, dass unser Zeichenprogramm ihn ohne Rückfrage zeichnet, und versuch ehrlich zu gewinnen.

## Was feststeht

- **Gleiche Zutaten für beide:** dieselbe gezeichnete Landschaft, dieselben 60 Fotos aus `handoffs/reise-toskana/fotos.json` (Teil 51, Pull Request 297) mit deren Tagen und Uhrzeiten.
- Hochkant, 1206 × 2622 Punkte, 60 Bilder je Sekunde, höchstens zwei Minuten, kein Ton.
- Der Flug über die Strecke bleibt, von Halt zu Halt, ohne harten Sprung über eine ganze Etappe.
- Die Sonne steht, wie sie zu Tag, Uhrzeit und Ort des jeweiligen Fotos stand. Du wählst aus, welche Fotos du zeigst, und damit auch das Licht.
- Ein feiner roter Faden verbindet die Halte. Auf dem Bild stehen Ort und Tag, sonst kein Text außer einem Titel am Anfang.
- **Blind arbeiten:** Sieh dir keine Entwürfe und Rückmeldungen zu unserem automatischen Film an. Deine Regeln aus Teil 50 darfst du überall brechen, wo es schöner wird. Schreib dann dazu, warum: Genau daraus lernen wir.

## Was du lieferst

1. **`schnitt.json`**: der ganze Film als Liste von Einstellungen. Je Einstellung Beginn und Ende in Sekunden, gezeigte Fotos mit Nummer, Sekunde und Lage im Bild, Datum und Uhrzeit für die Sonne, Titel und Ortsname, dazu die Stützpunkte der Kamera im Format aus Teil 50 (`lat`, `lon`, `brennweite_mm`, `entfernung_m`, `neigung_deg`, `richtung_deg`, `einstellung`), mindestens alle 0,5 Sekunden.
2. **`flug.py`**: macht aus den Stützpunkten weiche 60 Bilder je Sekunde und schreibt die Liste, die `kamera_pruefen.py` liest. Nur Standardbibliothek, mit Tests.
3. **`SICHT.md`**: der Nachweis, dass keine Wand und kein Hügel vor der Linse steht. Rechne mit einem freien Geländemodell (Copernicus GLO-30 oder TINITALY, Lizenz nennen) und den Gebäudehöhen aus OpenStreetMap oder den bekannten Höhen der Türme. Wo du nur schätzt, steht Schätzung.
4. **`FILM.md`**, höchstens drei Seiten, oben zehn einfache Sätze für Fuchs: was man Sekunde für Sekunde sieht, welcher der eine Augenblick ist, den man jemandem zeigt, und welche drei Stellen am ehesten misslingen.

## Maßstab

Ein Gewinner des Apple Design Award und die besten preisgekrönten Drohnenfilme. Jeder Ort hat genau einen Auftritt, den man nur dort sehen kann: die Kuppel, die Türme, der Turm über dem Muschelplatz. Mach es dir nicht leicht: Entwirf drei Abläufe, verwirf zwei und schreib in zwei Sätzen, warum.

## Ablage

`handoffs/hand-schnitt/`, ohne Bilddateien. Zuerst der Entwurf als Pull Request „Teil 52 · in Arbeit“. Eine Runde, danach prüft Claude.
