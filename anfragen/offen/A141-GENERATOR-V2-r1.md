# A141-GENERATOR-V2/r1: Realistische Test-Mediatheken mit bekannter Wahrheit (Generator v2)

```text
ID: A141-GENERATOR-V2/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Modell, Python, Wahrheit), Claude (Swift-Port für die Linux-Kampagne, Kerntests)
Klasse: A (Punkt 1 bis 3: planen, Simulation mit synthetischen und öffentlichen Daten, eigener Zweig)
Stand: OFFEN
Zeit und Basis: 15.12.2026 20:35, Research-main @16f6fbb; Referenz kampagnen/linux/referenz-v1/ (FORMAT.md, reference.py, contract_policy.py); App-main @e1522fa
Freigabe: keine nötig (Klasse A); Fuchs 20:24 im Claude-Strang „Gibt es noch mehr für den Chat? Größere?“; Ziel aus E30-57 („realistischere Testdaten“) und Fuchs 16:19 „Machen wir die richtigen Tests?“
Frist: keine; mehrere Chat-Läufe; Stopp: jederzeit
Lieferung und Beleg: —
Abnahme: Commit auf chatgpt/* mit Spezifikation, Python-Generator, Tests und 20 Beispiel-Mediatheken mit SHA-256; Claude prüft eine Runde
```

## Warum

Der Kampagnen-Generator (`RandomLibraryTests.swift`, `Fixtures.swift` in der App) ist gleichförmig: Zuhause alle N Tage gleich viele
Fotos, feste Abstände (37 min), feste Startzeit. Das erzeugt Kunstfälle (Z231: drei Abendfotos rutschen über Mitternacht) und lässt
echte Muster aus. Echte Mediatheken haben Wochenenden, Ferienhäuser, Umzüge, Auslandssemester, Serien, Bildschirmfotos, Fotos ohne Ort.

## Bitte

1. **Verhaltensmodell mit Quellen:** Reisen je Jahr, Dauer, Ziele (Inland, Ausland, Fernreise), Wochenendtrips, Ferienhaus/wiederkehrender
   Urlaubsort (E30-53), Pendeln, Umzug, lange Aufenthalte; Fotos je Tag zu Hause und auf Reisen, Tageszeiten, Serien, Bildschirmfotos,
   Anteil ohne GPS, Zeitzonen. Jede Zahl mit Quelle (z. B. Eurostat-Tourismusstatistik, Studien zu Smartphone-Fotos) oder als Annahme markiert.
   Später mit A140-YFCC-Verläufen abgleichen (nur Kennzahlen).
2. **8–12 Personas** (Pendlerin, Familie mit Ferienhaus, Weltreisender, Studentin mit Auslandssemester, Rentner viel unterwegs, Umzug
   mitten im Jahr, wenig Fotos, 50.000 Fotos …), Mischung je Seed.
3. **Generator in Python**, deterministisch je Seed, Ausgabe `a137-library/1` mit **voller Wahrheit**: Zuhause je Zeitraum, Reisen, erwartete
   Fragen nach Fuchs' Regeln (E30-50, E30-53, E30-58 R1/R2, E30-59), erwartete Alben. Wahrheit aus der Erzeugung, nie aus der Referenz.
4. **Tests:** Wahrheit widerspruchsfrei zu `contract_policy.py`; Referenz v1 auf 1.000 Seeds; jede Abweichung Referenz gegen Wahrheit als
   Muster gezählt und erklärt (Referenzfehler, Generatorfehler oder offene Regel → Frage an Fuchs über Claude).
5. **Port-Vorlage für Claude:** genaue Spezifikation inkl. Zufallsgenerator (z. B. SplitMix64), 20 Beispiel-Seeds mit SHA-256 der Ausgabe,
   damit die Swift-Fassung bytegleich nachweisbar ist.

Nicht: echte Fotos, private Daten, App-Code, externe Jobs (größere Rechnungen nur nach R-FORSCHUNG/r1).

## Aufwand

Groß: drei bis fünf Chat-Läufe. Teillieferungen (1 → 2/3 → 4/5) je als eigener Commit.
