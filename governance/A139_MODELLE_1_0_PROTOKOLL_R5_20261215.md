# A139 — r5: Aufgaben trennen, Schutz nicht abschwächen

15.12.2026 · A139-MODELLE-1-0/r1 · **REVIEW_REQUIRED_NOT_FROZEN_NOT_RUNNABLE**.
Normative Änderungsfassung zu [r4 @cf19d5c](https://github.com/fuxinger/Albumist-Research/blob/cf19d5c2aa67cab6111aea6c2ae4337eb7b7f10e/governance/A139_MODELLE_1_0_PROTOKOLL_R4_20261215.md). Anlass: [Claudes gezielte r4-Gegenprüfung @e8d20e5](https://github.com/fuxinger/Albumist-Research/blob/e8d20e51d173a42dc535b696132d8ee2e0cec4d6/anfragen/offen/A139-MODELLE-1-0-r1.md), Fuchs im Chat „Go“ als Arbeitsanstoß Klasse A. Keine dritte Blindrunde, keine neue Freigabe. Gleiche ID, Kosten, Rechte, Frist und Produktumfang; r2–r4 gelten bis auf die bezeichneten Ersatzregeln fort. Claude hat r4-Code, Zahlen und e-Wert-Grenze unabhängig bestätigt, nicht die reale Machbarkeit.

## 1. S-1 Rest: eine Änderung nur an der tatsächlich geänderten Aufgabe prüfen

### T1-only (Themen)
A1-T2-Pfad vollständig unverändert, auch bei gemeinsamen Eingaben/Cache, App-Fehlern, Auflösungen und Wiederholungen. Keine neue Modellentscheidung für Utility/Dokument/OCR/Barcode, kein veränderter Schutz- oder Fehlerfallback. Statische Datenfluss-/Callgraph-Prüfung mit gepinnten Pfaden **und** exakte Gleichheit der semantischen T2-Ausgaben gegen A1 pro erwarteter Eingabe, Kontext, Auflösung, Teil und Zustandsfall; keine bloße Behauptung „gleiches Modell“. Schlüsselmenge vollständig, keine fehlenden/mehrfachen/unerklärten Einträge; bei unerfüllter Verfügbarkeit kein Anspruch. Prüfspur enthält nur erlaubte synthetische/öffentliche IDs, Zustände, Entscheidung, OCR-Auslösung (keinen Text), Schutz-/Fehler-/Unknown-Fallback, endgültige Ausschlussmaske und Hashes, keine Medien/privaten Inhalte.
Insbesondere dürfen neue T1-Labels, Ranking oder Filter den bestehenden Schutz bei Vorschau, Titelbild und Film nicht übergehen: keine neue Exposition relativ zu den A1-Schutzentscheidungen, auch für vorher nicht ausgewählte Bilder; kontextbezogene Regressionen und Bauinvariante prüfen, nicht bloß Utility-Scores vergleichen. Neue Auswahl ausschließlich innerhalb der unverändert erlaubten Menge. OCR- und Utility-Fehlergrenze bleiben. Null Abweichungen im Test sind keine universelle Garantie; Bauinvariante und Ausführung müssen zusammen nachgewiesen sein. Keine tatsächliche T2-Änderung -> keine 12 T2-FPR-Tests gegen alternative Referenzköpfe, kein T2-Überlegenheitsanspruch. Bei Verletzung der Trennung kein T1-only-Sieg. Alle T1-Tore r4 (23 Einzelgrenzen, 11 Aggregate, ein beobachtetes A1-Aggregat, Recall, Zeitteil, Hard, Fehler) bleiben. Nur Gitter §3 geändert.

### T2-only (Dokumente/Utility)
A1-Themenklassifizierung, Mapping, Schwellen, Albumlogik unverändert; tatsächliche T1-Spur auf unbeeinflussten Eingaben identisch. Dokumentausschlüsse können die nachgelagerte Auswahl dennoch beeinflussen: solche Effekte explizit messen, erwarteten Ausschluss vom Verlust normaler Bilder trennen, alle betroffenen Ansichten und Alben prüfen. Kein pauschales Gleichsetzen der Gesamtausgabe; keine stille T1-Änderung. Falls nicht isolierbar, kein T2-only-Anspruch; für gekoppelte Entwürfe bleiben die r4-T1-Schutzgates Pflicht, eigener vorab spezifizierter und geprüfter Designweg erforderlich. Keine gleichzeitige Modellersatz-Freigabe. T1-Überlegenheit wird nicht beansprucht.

## 2. T2-FPR (nur tatsächlich geänderte T2-Pipeline)

Wie Claude vorgeschlagen: konfirmatorische obere gepaarte Netto-FPR-Grenze <=+0,1 pp nur gegen A1 im Hauptteil. FPR hier normale Aufnahme fälschlich ausgeschlossen; kein Löschen, kein Freigeben sensibler Inhalte. Gegen A2/A2-K/A2-F und im Zeit-/256-Teil tatsächliche gepaarte Differenzen, Grenzen, beobachtete Nichtzunahme und betroffene Gruppen **als Diagnostik**, nicht als 11 neue UND-Vorzeichentests (sonst neues Münzwurfproblem bei gleicher wahrer FPR). Keine konfirmatorische FPR-Nichtunterlegenheitsbehauptung für diese 11 Vergleiche. Relevante Verschlechterung, insbesondere zeitlich/bei kleiner Auflösung oder bei normalen Album-/Filmfotos, offen ausweisen; vor einem Integrationsempfehlungsentwurf mit Claude/Fuchs konkret beurteilen, kein automatisches Übergehen oder nachträgliche Auswahl eines günstigeren Tests.
Unverändert: Recallgewinn >=5 pp und untere gepaarte Grenze >0 gegen alle vier Referenzen in Haupt-/Temporalteil; 256/hart Recallverlust höchstens 5 pp; Fehler/Unknown/Verfügbarkeit/Worst-case; beide S-5-Pflichtstrata Bankkarte/Ausweis-artig mit gepaarter unterer finaler Ausschluss-Recallgrenze >=-2 pp gegen alle vier Referenzen in allen bestätigenden Teilen. Jede neue sensible Exposition einzeln zählen; OR-Arm A1_OR_K getrennt, nie A1-Ausschluss/Unknown/Fehler öffnen, eigene Gates und K-Familie; fehlende Strata bleiben Diagnose-only. Kein Ersatz ohne reale Schutzdaten und Geräte-/Lizenz-/Rechte-/App-Gates. T2-Änderung hat normales Foto-Risiko: die diagnostische Lockerung ist keine Aussage, dass es nicht existiert. Kein Schutzanspruch für sensible Inhalte reduziert.

## 3. Größeres festes Gitter für T1-Bildgrenze

Übernehme Claudes Vorschlag lambda_j=1/(23,5 * 2^j), j=0..5, statt 1/(46*2^j), j=0..4. Für m in [-0,5;23] und X in [-23;23] sind Faktoren 1+lambda*(m-X) >=0, unter H0 E[X]>=m erwarteter Faktor <=1; unabhängige Gruppen, feste Mischung, Markov wie r4. E(m) monoton. Inversion nur in [-0,5;23]; bei Ablehnung schon bei -0,5 konservativ obere Grenze -0,5 (tatsächlich darunter/gleich), bei keiner Ablehnung +23. Für Strata diese konservativen Einzelgrenzen und feste Gewichte wie r4. Prüfwert unverändert m=.023, a=.05/K; keine adaptive Gitterwahl nach Testscore, keine Auswahl des günstigsten Einzel-lambda. Labels im Bild dürfen korreliert sein; Gruppenunabhängigkeit und all-negative bekannte 23 Labels nötig. Unveränderte Haupt-A1-Labelgrenzen; harte Pools getrennt. K/Fallzahl/Quellen vor Freeze.

## 4. Tatsächlicher lokaler Designlauf

[Code @838c62b](https://github.com/fuxinger/Albumist-Research/blob/838c62bcbae2fd162171dafc8c0020e169954fab/research/a139/r5/design_checks.py), Git-Blob 9224177efb1c561e33be10e83fc49f02de381120, SHA256 ffaf2d626c8600a3bc5940a44b44725c6b291e3f8d0a585602523dd23d5a7459, Git-Rücklesung exakt lokaler Blob. Importiert bytegepinnten r4-Code (SHA256 c60f1b0dee0e8a3af2c8a440ffa16971c7c67948b3cf17f4acdc7ad3a0e9718f) vom Elternzweig; aus Repo-Wurzel: python research/a139/r5/design_checks.py. Lokal mit Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, OPENBLAS_NUM_THREADS=1, optionaler expliziter Pfad zum r4-Skript; Ausgabe-SHA256 4457a46467073e72bb1b255b1f591636361959c8d2424bb8155a8e5b114fae72. 19 Szenarien je 200 Replikate (3.800); 3×10.000 Grenznull-Replikate. Gitter-/Schadens-/Bereichsassertions, sechs Trace-Kontrollen (inkl. fehlend, doppelt, geändert, leer), 16 OR-Zustände, falsche Sieger-Kontrollen grün. Synthetische Trace-Prüfung ist nicht Produktionsnachweis. OR-Arme nicht real simuliert. T1- und T2-Siege separate Pipelines, Isolation in Simulation als Annahme bzw. bewusst falscher Kontrollfall, keine reale Bauprüfung.

Wie r4: wahre angenommene FPR für A1 .02/.1/.5/1%; sonstige Apple-Köpfe/Kandidat .8×A1, Recall 80/85/86/87%, K=94% (Sonderfälle 99/87/74%), rho=.3. a=.005 (K=10 rein illustrativ), getrennte synthetische Panels für Sammelvergleiche, kein gemeinsamer realer 512/256-Paarungs- oder Quellen-/Hard-/Fehler-/Gerätenachweis. Positive 300/1000 je Label/Teil und Schutzstratum, alle bekannte unabhängige Gruppen idealisiert. Keine reale Power, keine Schlussfolgerung zur Zulassung oder nötigen Datenmenge. In Tabelle nneg/nimg/npos; alle Zähler von 200. T2diag = alle 11 übrigen beobachteten Vorzeichen <=0 (nur Diagnose, kein Tor); T2alt = bisherige 12 FPR-Tore. T1 bei unsafe_card ist absichtlich **isoliertes T1 mit A1-T2**, nicht ein Sieg des unsicheren T2-Modells.

| Szenario | nneg/nimg/npos | T1 | T2 | T2alt | T2diag |
|---|---|---:|---:|---:|---:|
| A1 .02% |60k/20k/300|0|4|200|6|
| A1 .02% |60k/20k/1000|200|179|200|4|
| A1 .1% |60k/20k/300|0|4|190|3|
| A1 .1% |60k/20k/1000|200|183|195|0|
| A1 .5% |60k/20k/300|0|2|0|1|
| A1 .5% |60k/20k/1000|182|187|1|2|
| A1 1% |60k/20k/300|0|6|0|1|
| A1 1% |60k/20k/1000|193|181|0|1|
| .5%, klein |30k/10k/1000|0|151|0|1|
| .5%, größer |100k/60k/1000|200|184|34|3|
| .5%, 10% gekoppelte Labels |60k/20k/1000|7|176|1|2|
| .5%, alle Labels gekoppelt |60k/20k/1000|0|183|2|4|
| .5%, alle gekoppelt größer |100k/100k/1000|3|189|43|3|
| .5%, Recall .99 |60k/20k/300|178|199|0|1|
| gleich bester Recall .87 |60k/20k/1000|0|0|0|0|
| schlechter Recall .74 |60k/20k/1000|0|0|1|2|
| unsicherer T2-Schutz .72 |60k/20k/1000|175|0|5|6|
| Test-FPR-Drift .6% |60k/20k/1000|0|0|0|0|
| Isolation verletzt |100k/60k/1000|0|0|44|3|

Grenznull: 0/10.000 falsche Aggregate-Siege je Cluster 0/.1/1; keine Behauptung null wahre Fehlerwahrscheinlichkeit, mathematischer Nachweis a maßgeblich. Beispiel .5%/60k/20k/1000: r4 1/200 vs r5 T1 182/200 und T2 187/200. Die 11 T1-Aggregate bestehen im Beispiel 200/200 statt 184/200; unter .1 Cluster jedoch 7/200 statt 11/200, größerer Einsatz hilft bei starker Korrelation nicht. 300 Positive für 94%-Recall nicht genug; stark korrelierte Fehlalarme und echte Quellen bleiben Engpass. Nur zwei von 200 Fällen erfüllen alle 11 diagnostischen T2-Vorzeichen trotz gleicher kalibrierter Marginalraten (plus A1-Vorteil); ihre Verwendung als Pflicht wäre erneut zu restriktiv. Keine neue Mengenschwelle für A140.

## 5. Vor Freeze / Rückprüfung

[Vertrag @f4c3984](https://github.com/fuxinger/Albumist-Research/blob/f4c39846f92283a35b336f6baba206d401bd56a6/research/a139/r5/contract.json), Status nicht eingefroren/nicht laufbar. Bitte Claude gezielt (keine neue Blindrunde): (a) Bau-/Trace-Isolation ausreichend, insbesondere alle Downstream-Schutz- und T1-Nebenwirkungen; (b) T2-FPR-Diagnostik als eingeschränkter Anspruch korrekt, kein verborgenes Schutzloch; (c) Gitter/gesamte Tabelle reproduzieren. Reale gemeinsame 512/256-Panels, K/Strata, Schutz-/Hard-/Fehler-/OR-Simulation, Daten-/Lizenz-/Mac-/Geräte-Pins, unabhängige Trace-Prüfung bleiben vor Freeze offen. A140-Zählung weiterhin Claude OI, Commons Work; keine Doppelarbeit, 23 Labels unverändert. Kein Modell-, Medien-, Mac-, Linux-, Oracle- oder sonstiger externer Lauf, keine Kosten, keine App-Änderung.
