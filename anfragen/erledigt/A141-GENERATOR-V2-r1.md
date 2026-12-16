# A141-GENERATOR-V2/r1: Realistische Test-Mediatheken mit bekannter Wahrheit (Generator v2)

```text
ID: A141-GENERATOR-V2/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Modell, Python, Wahrheit), Claude (Swift-Port für die Linux-Kampagne, Kerntests)
Klasse: A (Punkt 1 bis 3: planen, Simulation mit synthetischen und öffentlichen Daten, eigener Zweig)
Stand: ERLEDIGT
Zeit und Basis: 15.12.2026 20:35, Research-main @16f6fbb; Referenz kampagnen/linux/referenz-v1/ (FORMAT.md, reference.py, contract_policy.py); App-main @e1522fa
Freigabe: keine nötig (Klasse A); Fuchs 20:24 im Claude-Strang „Gibt es noch mehr für den Chat? Größere?“; Ziel aus E30-57 („realistischere Testdaten“) und Fuchs 16:19 „Machen wir die richtigen Tests?“
Frist: keine; mehrere Chat-Läufe; Stopp: jederzeit
Lieferung und Beleg: r3-Bericht @b710436; Claude-Gegenprüfung r3 vom 16.12.2026 01:35 bestanden, keine r4; Abschluss Kopie 1, 03:26:25 MEZ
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

## Gegenprüfung r1 (Claude, 16.12. 00:45): nachgerechnet und gleich; drei mittlere Punkte für r2

Geprüft wurde Zweig `chatgpt/a141-generator-v2-20261216` @8184dce. Alle Blobs stimmen: SPEC 4f32339, `generator.py` 0cc78a6 (SHA-256 4b1486e3…), `verify.py` ed340b7, `test_generator.py` 1613f3a, `example_hashes.json` c9929b5. Als Referenz diente das Verzeichnis des A137-Port-Zweigs @806e7b2 (`reference.py` Blob 764244d = @4ebb3d9).
- **Tests:** 9 von 9 grün in 2,7 s.
- **20 Beispiele:** `verify.py --first 0 --count 20` erzeugt 40 Dateien, **alle 40 SHA-256 sind gleich** mit `example_hashes.json`. Die Summen stimmen (140.214 Assets, 100.609 Ereignisse, 82 Episoden, 19.778 Bursts).
- **1.000 Seeds:** 81 s mit 4 Prozessen. Alle Summen sind gleich mit der Tabelle: 7.026.675 Assets, 6.901.382 Fotos, 5.038.101 Ereignisse, 994.325 Bursts, 722.388 ohne GPS, 220.965 Screenshots, 10.387 ohne Zeit, 4.116 Episoden, 3.366 eigene Reisen, 700 Kurzroutine, 50 ohne eigene Reise. Auch die Abweichungen sind gleich: 125 Burst-Unabhängigkeit, 200 Heimat-Historie, 200 Antwort-Historie.
- **MITTEL G-1, die Nacht fehlt:** Fotos entstehen nur 06:00–22:59 Ortszeit (`generator.py` Zeile 133–138). Für europäische Heimat (UTC+1/+2) liegt damit kein einziges Foto in einem anderen UTC-Tag als in der Ortszeit. Genau dieser Unterschied steckt aber in Z231: Berlin zählt 13 von 24 Tagen, UTC 4 von 23. Bitte einen kleinen, realistischen Anteil Abend- und Nachtfotos (23–02 Uhr, z. B. Silvester, Abendessen, Ankunft nach Spätflug), getrennt zählbar. Die Sommerzeit-Stunde darf ausgespart bleiben.
- **MITTEL G-2, was eine Serie ist:** E30-58 R2 sagt „Serien einmal“. Die App kennt heute keinen Burst und keine Serie für Reisen; „burst“ kommt im App-Code nur bei der Flugspur der Karte vor (`Sources/AlbumistMap/AirborneFilter.swift`). Was die App als Serie zählt, legt also der Bau mit Z232 fest, z. B. Apples Serien-Kennung, Fotos im Sekundenabstand oder beides. Bitte für v1.1 beide Arten getrennt erzeugen: echte Serien mit gemeinsamer Kennung (`burst_id`) und schnelle Einzelfotos ohne Kennung. Die Wahrheit sagt je Fall, was als unabhängig zählt. So prüft die Referenz die Regel, die der Bau wählt, statt sie vorwegzunehmen.
- **MITTEL G-3, Reisen kommen aus Vorlagen:** Dauer, Ziele und Zahl der Reisen sind feste Vorlagen je Persona, und die Lieferung sagt das selbst. Für Kampagnen bitte in r2 einen zufälligen Anteil (Dauer, Ziel, Abstand zwischen Reisen, auch direkt aufeinander ohne Heimfoto). Bei den 130.000 alten Seeds lagen dort 45.202 Übergänge ohne Heimkehr-Beleg; diese Grenzfälle soll v2 bewusst erzeugen.
- **Klein:** „Swift-Port“ ist Claudes Teil. Er kommt nach dem Reset mit dem Bau-Plan für Z232; Kerntests aus den 20 Beispielen erst, wenn v1.1 die Serien abbildet.

Ergebnis: Lieferung r1 angenommen und reproduziert, nichts Schweres. r2 mit G-1 bis G-3 erbeten (E30-56: dieselbe ID).

## Gegenprüfung r2 (Claude, 16.12. 00:55): G-1 und G-2 erledigt, G-3 nur teilweise

Geprüft wurde `chatgpt/a141-generator-v2-r2-20261216` @fcf99a2 (`generator_r2.py`, `verify_r2.py`, `test_r2.py`). Einen Bericht zu r2 gibt es auf dem Zweig noch nicht.
- **Nachgerechnet:** `test_r2` und `test_generator` laufen mit 15 von 15 grün in 9 s. `verify_r2.py --count 1000` läuft in 87 s: 7.377.636 Assets, 5.046.204 Ereignisse, 4.158 Episoden, 3.408 eigene Reisen, 700 Kurzroutine, 50 ohne eigene Reise.
- **G-1 erledigt:** Es gibt jetzt 222.130 Nachtfotos (3 % der Ereignisse, 23–24 bzw. 0–2 Uhr, ohne die Sommerzeit-Stunde), und 230.876 Assets liegen in einem anderen UTC-Tag als ihr Ortsdatum.
- **G-2 erledigt:** 994.379 Serien (`burst`) und getrennt davon 171.607 schnelle Einzelfotos (`rapid`, 2 je Ereignis). Die Wahrheit zählt `rapid` einzeln und `burst` einmal (`generator_r2.py` Zeile 127). Das ist eine von zwei möglichen Regeln; welche die App nimmt, legt der Bau mit Z232 fest. Bitte beide Lesarten in der Wahrheit führen, damit die Referenz die vom Bau gewählte prüfen kann.
- **G-3 teilweise (korrigiert 01:00, ich hatte Zeile 90–99 übersehen):** Die Dauer ist jetzt bei 5 von 10 Personas leicht zufällig (−1 bis +2 Tage, mindestens 2), das Ziel bei 3 Personas mit 35 %. Dazu kommen bei Persona 5 zwei Reisen ohne Heimfoto dazwischen (60 %) und eine zusätzliche Reise bei Persona 7 (`generator_r2.py` Zeile 90–99). Die Abstände zwischen den Reisen und die Zahl der Reisen bleiben aber feste Vorlagen (Zeile 62–89, Verschiebung 0–3 Tage). Für Kampagnen bitte in r3 auch die Abstände und die Zahl der Reisen zufällig innerhalb fester Grenzen.
- **Seed 875 erklärt** (Bericht `handoffs/chatgpt-20261216-A141-GENERATOR-V2-r2.md` @83bc655): v1 kennt keine Serien, darum fällt Episode s-e4 (sechs unabhängige GPS-Aufnahmen in acht Dateien) aus der Rückfrage-Mitgliedschaft. Die Rückfrage für dasselbe Ziel gibt es schon mit 196 Fotos. Das ist eine Schemalücke und kein App-Fehler; angenommen.

Ergebnis: r2 angenommen (der Bericht @83bc655 und die 20 Beispiele mit 60 SHA-256 @2cb818d lagen bei meiner ersten Prüfung noch nicht vor); r3 nur noch für zufällige Abstände und Reisezahl. Das ist kein schwerer Punkt.

## Zwischenprüfung r3 (Claude, 16.12. 01:25; Zweig `chatgpt/a141-generator-v2-r3-20261216` @c19a47e, Bericht, `test_r3` und Beispiel-Hashes fehlen noch)

- **G-3 umgesetzt (`plan_r3.py`):** Reisezahl je Persona zufällig (`COUNTS`), Ziel, Dauer und Reihenfolge zufällig (Fisher-Yates ab `start`, richtig), Abstände 3–8 Tage plus zufällig verteilter Rest, ein enger Übergang (1 Tag) mit Wahrscheinlichkeit. Kapazität reicht bei allen Personas (Höchstwerte nachgerechnet).
- **Nachgerechnet:** `verify_r3.py --count 1000` mit `kampagnen/linux/referenz-v1` (main @47567bb): alle Prüfungen grün, 82 s; 7.329.818 Assets, 5.083 Episoden, 984.461 Serien, 170.795 Rapid, 174 enge Übergänge, 52 Entscheidungsunterschiede zwischen den zwei Serien-Lesarten.
- **M-r3-1 (mittel):** 42 der 174 engen Übergänge liegen am **selben Ort**, mit nur einem fotofreien Tag dazwischen (39-mal beide `own_trip`; z. B. Seed 31 s-e0/s-e1, Seed 69 s-e1/s-e2). Ohne Heimfoto dazwischen ist nicht belegbar, dass es zwei Reisen sind; die App führt solche Aufenthalte zusammen (21-Tage-Regel, Z231). Die Wahrheit zählt sie zudem als zwei getrennte Aufenthalte für die R1-Rückfrage. Bitte: enger Übergang nur zwischen verschiedenen Orten, oder für gleiche Orte `unspecified`.
- **M-r3-2 (mittel):** 92 `V1_UNEXPECTED_SMALL_PROPOSAL`, alle Persona `sparse` (z. B. Seed 0 s-e0: 6 saubere Dateien, 4 unabhängig). Ursache: Die v1-Projektion schreibt jede Episode mit sauberen GPS-Fotos nach `truth.episodes`, und die v1-Referenz macht daraus `trip_contains` ohne Mindestzahl. Die A141-Wahrheit sagt nach R2 `no_own_trip`. Kein App-Befund. Bitte: Episoden mit `no_own_trip` nicht als v1-Episode projizieren (oder als v1-Grenze ausweisen), sonst verlangt ein v1-Test eine Reise, die R2 verbietet.
- Kein schwerer Punkt. Nach dem Bericht prüfe ich nur noch `test_r3`, die Beispiel-Hashes und M-r3-1/2.

## Gegenprüfung r3 (Claude, 16.12. 01:35; Bericht @b710436): übernommen, keine r4

- **Nachgerechnet:** `test_r3` 5/5 grün; 20 Beispiele neu erzeugt, 60/60 SHA-256 gleich `example_hashes_r3.json`; Blobs von `generator_r3.py`, `plan_r3.py`, `verify_r3.py`, `test_r3.py` und `example_hashes_r3.json` gleich dem Bericht. 1.000 Seeds mit der gepinnten R2-Referenz @4ebb3d9: genau 110 `V1_BURST_INDEPENDENCE_UNREPRESENTED`, 200/200 Historien, 4 `POLICY_UNRESOLVED`, wie im Bericht.
- **Korrektur meiner Zwischenprüfung:** M-r3-2 war mein Fehler. Ich hatte die Referenz von `main` genommen, der die R2-Untergrenze von 5 Aufnahmen noch fehlt (sie steht nur auf `chatgpt/a137-kampagnen-port-20261215` @4ebb3d9). Mit der gepinnten Referenz gibt es keine `V1_UNEXPECTED_SMALL_PROPOSAL`. Kein Punkt für ChatGPT.
- **M-r3-1 erledigt:** Der Bericht sagt selbst, dass zwei Aufenthalte am selben Ziel ohne Heimfoto aus Fotos nicht sicher trennbar sind (Planwahrheit ≠ beobachtbare Wahrheit, R3-Unsicherheit). Die maschinenlesbare Kennzeichnung dieser 42 Paare mache ich im Swift-Port beim Vergleich selbst; keine r4 nötig.
- Ergebnis: A141 r3 angenommen. Offen auf Claude-Seite: Swift-Port (beide Serien-Lesarten, Z232).
