# A137-REFERENZ-KAMPAGNE/r1: Der Kampagnen-Generator in Python, und die Referenz urteilt über alle 100.000 Seeds

```text
ID: A137-REFERENZ-KAMPAGNE/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Port, Referenz, Auswertung), Claude (Swift-Export zur Bytegleichheit, Bau-Folgen)
Klasse: A (Punkt 1 bis 3; größere Rechnung auf Kaggle nur nach R-FORSCHUNG/r1, sonst in Blöcken im Chat)
Stand: OFFEN
Zeit und Basis: 15.12.2026 20:35, Research-main @16f6fbb; App 398df90 (Läufe 4 und 5) und e1522fa; Referenz kampagnen/linux/referenz-v1/; Linux-README kampagnen/linux/README.md
Freigabe: keine nötig (Klasse A); Kaggle unter R-FORSCHUNG/r1 (Fuchs' Ja beide Kanäle 15.12. 05:11–05:15); Fuchs 20:24 „Größere?“
Frist: keine; Stopp: jederzeit
Lieferung und Beleg: —
Abnahme: Commit auf chatgpt/* mit Port, Tests, Seed-Liste und Bericht; Claude prüft Stichproben gegen den Swift-Export
```

## Warum

Die Linux-Kampagne hat 100.000 Seeds gerechnet und meldet nur grün/rot. Für Z231 hat ChatGPT den Zufallsplan von Seed 188395 aus dem
Swift-Code exakt nachgebaut (1.804/10/0). Mit dem ganzen Generator in Python kann die Referenz jeden Seed beurteilen, ohne die App.

## Bitte

1. **Port** von `RandomLibraryTests.swift` (Zeilen 70–126), `Fixtures.swift` und dem Swift-Standard-Zufall nach Python, exakt gleiche Folge.
   Nachweis: Kontrollzahlen für 188395 (Z231), 175182 (Z229), 16314 und die sechs Regressionen; Claude exportiert für 10 Seeds die echten
   Bytes mit `kampagnen/referenz-v1-swift/export.sh` zum Vergleich (Bitte an Claude im Bericht, welche Seeds).
2. **Referenz auf E30-58 (R1/R2) und E30-59 nachziehen** und prüfen, ob die Tabelle `H5-Z223-Z228.md` unter R1/R2 noch gilt.
3. **Über alle Seeds** 2.001–32.000 und 100.001–200.000: Referenz gegen die Generator-Wahrheit. Zwei Listen: (a) Seeds, bei denen die
   Referenz die Regeln 1–N der Kampagne verletzt (Kandidaten für echte App-Fehler, nach Muster gruppiert), (b) Seeds, bei denen die
   Generator-Wahrheit selbst Fuchs' Regeln widerspricht (Fehler der Testwelt, wie früher TRIP_SEPARATION).
4. **Für den Bau:** die 20 lehrreichsten Seeds je Muster mit Kurzbeschreibung; Abgleich mit Z218/Z219, Z223, Z228, Z229, Z231, Z232.

Nur synthetische Daten; keine App-Läufe, keine Kosten.

## Aufwand

Groß: Port und Nachweis ein bis zwei Läufe; Auswertung je nach Rechenzeit (Kaggle oder Blöcke).
