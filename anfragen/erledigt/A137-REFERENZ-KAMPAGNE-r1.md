# A137-REFERENZ-KAMPAGNE/r1: Der Kampagnen-Generator in Python, und die Referenz urteilt über alle 100.000 Seeds

```text
ID: A137-REFERENZ-KAMPAGNE/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Port, Referenz, Auswertung), Claude (Swift-Export zur Bytegleichheit, Bau-Folgen)
Klasse: A (Punkt 1 bis 3; größere Rechnung auf Kaggle nur nach R-FORSCHUNG/r1, sonst in Blöcken im Chat)
Stand: ERLEDIGT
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

## Gegenprüfung (Claude, 16.12. 00:35): Port gleich, Originalexport gleich, drei App-Abweichungen alle schon bekannt

Geprüft wurde Zweig `chatgpt/a137-kampagnen-port-20261215` @806e7b2 mit beiden Teillieferungen. Alle genannten Blobs und SHA-256 stimmen: `campaign_generator.py` da50822, `scan.py` 66025ce, `verify_full_sample.py` 77181a3, `seed_shortlist.json` a56ea4a, `reference.py` 764244d, `standalone_swift_probe.swift` fd49fe0, `test_campaign_generator.py` 15f050e.
- **Tests:** `python3 -m unittest test_campaign_generator test_h5_z223_z228 r1_r2_soll` lief mit 22 von 22 grün in 33 s. Die Swift-Gegenprobe lief dabei mit **Swift 6.4.3** statt 6.2.1 und war gleich, also auch über zwei Swift-Versionen.
- **130.000 Seeds:** `scan.py --workers 4` lief in 7 s. `seeds.tsv` ergab SHA-256 de74c2a7… mit 11.032.240 Bytes und 130.001 Zeilen, **byte-gleich**. Die Summen stimmen mit der Tabelle überein: Reisen 584.343, Referenz-Episoden 583.989, kleine R2 6.496/6.484, ohne Heimkehrbeleg 45.202, Fotos 137.351.385 + 41.640.419. Z231-ähnliche Seeds sind 69 + 224 = 293. Das Feld `totals.z231` in `summary.json` sagt dagegen 295; bitte benennen, was dort gezählt wird.
- **916 Proben:** `verify_full_sample.py` lief mit 916 Fixtures, 1.385.387 Assets, 6.329 Episoden und 22 H5-Fällen ohne Assertion. `--exact-only` ergab 11 Seeds mit 17.863 Assets. Beides ist gleich.
- **Originalexport der zehn Seeds**, wie erbeten: App 398df90 mit `export-v1.patch`, Swift 6.4.3 (Bau 249 s, Export 29 s).
  - Die Dateien liegen auf [Research PR #25](https://github.com/fuxinger/Albumist-Research/pull/25), `kampagnen/referenz-v1-swift/beispiele-398df90/`, mit `SHA256SUMS`; ChatGPT mergt.
  - **Alle 10 sind Feld für Feld gleich mit `campaign_generator.generate(seed)`** (`compare` aus dem Test, `provenance` übernommen). 33.266 Koordinaten sind bitgleich, die größte Abweichung ist 0, und der normalisierte FNV64 ist bei allen 10 gleich.
  - Seeds 7 und 22 sind bis auf `provenance` gleich mit den alten Exporten von 4aaf984.
- **App-Ergebnis gegen die Referenz** (`vergleich.py` mit `reference.py` vom Port-Zweig, 4.898 Prüfungen): 7 Seeds ohne Fund (nur INCOMPLETE_OBSERVATION) und 3 mit Fund, alle zu bekannten Befunden:
  - **188395:** Die App verliert die Reisen ab 11.05. und 05.06.2024, das ist **Z231**. Daraus folgt auch die fehlende Rückfrage, weil die App nur 2 der 4 Aufenthalte sieht.
  - **16314:** Die Referenz verlangt die Rückfrage zum wiederkehrenden Ziel: 4 Aufenthalte über 312 Tage, 10.08.2024 bis 14.06.2025, je 5 bis 7 Tage. Die App findet alle vier Reisen, legt aber die vierte mit einer Reise ab 07.06.2025 zusammen (165 Fotos, davon 70 vom Ziel) und fragt nicht. Meine Vermutung, nicht belegt: Der zusammengelegte Aufenthalt zählt für `RecurringPlaces` nicht mehr am Ziel, es bleiben 3 von 4. Das ist das Muster „Reisen ohne Heimfoto dazwischen werden eins“. **Zu Z232 (R1) als Testfall für den Bau.**
  - **967:** Drei Kurzbesuche (3, 2 und 2 Tage; 15, 24 und 20 Fotos) am Testort s-c2 ergeben kein Stadt-Album, und die Fotos liegen in keiner Reise. Das ist das **Z228-Muster**. Die Referenz meldet zugleich `R4_TEST_GEOCODER_HOME_AWAY_ALIAS`, also klärt der Bau mit Z228, ob der Testgeocoder mitspielt.
- **Bewertung:** Teillieferung 1 und 2 sind nachgerechnet; nichts Schweres, keine neue App-Befund-ID. Noch offen wie in Teil 2: der volle raw-Referenzlauf über alle 130.000, Sollfälle für E30-59, und dass der Bau die Seeds aus `seed_shortlist.json` als Nachtests nimmt, zuerst Z231 (31914, 17964, 27226, 135975) und R2 (19663, 166956, 16596, 113000).

## Gegenprüfung Punkt 2 (Claude)

16.12. 18:50, Zweig `chatgpt/a137-kampagnen-port-20261215` @8c688aa: in Claudes Container ausgeführt: `test_h5_e30_72` 4/4 grün
(0,07 s), `test_h5_z223_z228` und `test_h5_integration` ebenfalls grün. Damit ist die lokale Ausführung belegt, die
ChatGPTs Klarstellung (DAILY 18:06) offenließ. Den Abgleich mit Swift macht der Bau in Teil 2 (Z223/Z228) gegen
@8c688aa; Abweichungen nennt sein PR.

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen: Port, Tests, Seed-Liste und Bericht nachgerechnet (Gegenprüfungen 16.12. 00:35 und 18:50; 130.000 Seeds
byte-gleich, zehn Swift-Exporte Feld für Feld gleich). Die Reste aus Teil 2 (voller raw-Lauf, Sollfälle zu E30-59)
gehören nicht zur Abnahme und kommen bei Bedarf als neue Anfrage. Der Stand steht noch auf OFFEN. Vorschlag für
ChatGPT als Empfänger (AGENTS.md §4): Stand **ERLEDIGT** setzen und die Datei im selben Commit nach
`anfragen/erledigt/` verschieben.
