# A139 — r4: S-1 vereinfachtes T1-FPR-Tor nach Runde 2

15.12.2026 · A139-MODELLE-1-0/r1 · **REVIEW_REQUIRED_NOT_FROZEN_NOT_RUNNABLE**.
Normative Änderungsfassung zu [r3 @12831d5](https://github.com/fuxinger/Albumist-Research/blob/12831d52b28d2d74a367f1cd30cc728730d2f699/governance/A139_MODELLE_1_0_PROTOKOLL_R3_20261215.md). Nur die hier bezeichneten T1-FPR-Regeln werden ersetzt. Alle übrigen r3/r2-Regeln, insbesondere Schutz, Lizenz, Rechte, Kosten, Frist, A1/A2/A2-K/A2-F, Modell-/Geräte-/Mac-Gates, unveränderte T2-Regeln, S-2–S-6 und App-Scope bleiben bestehen. Keine Daten-/Modellläufe, keine App-Änderung, keine neue Freigabe.
Anfrage [@d945526](https://github.com/fuxinger/Albumist-Research/blob/d945526abc75722899e7049a7c89a92d086fbcfa/anfragen/offen/A139-MODELLE-1-0-r1.md); Runde 2 [PR #24](https://github.com/fuxinger/Albumist-Research/pull/24), geprüfter Kopf 54e742067bd6193ab1cbe86cf178b0fb2ba670ee, Merge nach direktem Fuchs-Auftrag 7dbc1f95daca8cff126bffa1168a6c056aea3e30. S-2–S-6 von Claude bestätigt; S-1 Rest schwer. r4 beschränkt sich auf diesen Rest und die kleinen Vertrags-/Simulationskorrekturen, keine neue allgemeine Reviewrunde.

## 1. Normative S-1-Korrektur

Entwicklung unverändert: gleiche Regel für Kandidat und alle gelernten/kalibrierten Apple-Arme, max Recall unter beobachteter Entwicklungs-FPR <= 0,8 × A1; auf Test keine Nachkalibrierung. A1 unverändert.

T1: 23 feste Primärlabels. Haupt- und Zeitteil gegen jede der vier Apple-Referenzen beobachteter Makro-Recallgewinn >=5 pp UND gepaarte untere Makro-Grenze >0. Je Label in allen Teilen kein beobachteter Verlust >5 pp. 256px/hart: Nichtunterlegenheit, nicht erneute volle Überlegenheitsforderung. Alle Fehler-, Schutz-, T2- und Multiplikitätsregeln unverändert.
**FPR je Label nur gegen A1 im Hauptteil:** 23 gepaarte r3-Netto-Obergrenzen <=+0,1 pp. Keine weiteren konfirmatorischen Einzel-Label-FPR-Grenzen für T1. Genau eine beobachtete Hauptteil-Sammelbedingung vs A1 für primären T1-Sieg bleibt: standardisierte Anzahl falscher Zuweisungen bei 50.000 Fotos, primäre gemeinsame Prävalenzen 2%, Sensitivität 1% und 5%; nicht höher als A1. Kein zusätzlicher beobachteter Vorzeichentest für andere Teile/Referenzen oder für T2 als siegreiche Aufgabe.
**Gegen A2/A2-K/A2-F im Hauptteil sowie alle vier im Zeit- und 256-Teil:** je Referenz/Teil eine gepaarte Bild-Sammelgrenze <=0,023 falsche Zuweisungen pro Bild (=23 × 0,001). Somit 23 Einzel- und 11 Sammelgrenzen statt 276 Einzelgrenzen für diese drei Teile. Harte Negativpools separat; gleiche Sammelregel auf vollständig bekannten Negativgruppen für die r2-Hard-Robustheit, je Label zusätzlich diagnostisch; unzureichende Hard-Abdeckung sperrt unbeschränkten Sieger. Kein Pooling harter und repräsentativer Daten. T2 Einzelendpunkte, Bankkarten-/Ausweis-Strata und Fehler bleiben vollständig verpflichtend. Ein T1-Sieg muss T2 mindestens schützen; ein T2-Sieg muss T1 mindestens schützen (FPR und Recallverlust <=5 pp); keine Übertragung auf die andere Aufgabe.

## 2. Gültige gepaarte Sammelgrenze, nicht Normalnäherung

Auf einem repräsentativen, vorab festgelegten Panel vollständig bekannter Negativbilder: für jedes unabhängige Gruppen-Repräsentantenbild i sind **alle 23** Negativlabels explizit bekannt, kein Label nur unannotiert. X_i = Summe über die 23 Labels (FP_Kandidat − FP_Referenz) ∈ [-23,23]. Je Bild genau ein Wert; mehrfach falsche Labelzuweisungen zählen mehrfach. Gleiche Bilder/Labels/Gruppen für alle Arme. 256px-Paarung mit demselben Motiv/Gruppe, kein fiktiver zusätzlicher unabhängiger Stichprobenumfang. Fehler nach r2-Worst-case. Kein Umgang mit unbekannten Labels als TN; keine Auffüllung fehlender gemeinsamer Negative. Der Endpunkt gilt für diese all-negativ bekannte Population, nicht automatisch für gemischt positive Bilder oder jede einzelne Label-FPR. Diese Einschränkung explizit berichten; Einzel-Label- und gemischt positive Fehlerdiagnostik bleibt, Main-A1-Einzelgrenzen schützen das ausgelieferte Verhalten.

Für eine vorab feste einseitige Irrtumsgrenze a und postulierten Mittelwert m ∈ [-23,23] verwende
E(m) = (1/5) Summe_j Produkt_i [1 + lambda_j (m − X_i)], lambda_j = 1/(46 × 2^j), j=0..4.
Alle Faktoren sind nichtnegativ. Unter H0: E[X_i] >= m in einer iid Gruppenpopulation ist der Erwartungswert jedes Faktors <=1. Unabhängigkeit der Gruppen ergibt E[E(m)] <=1, ebenso für die feste Mischung. Markov: P(E(m)>=1/a) <=a. E(m) ist monoton in m; durch Inversion ergibt sich eine einseitige obere Grenze (kein Ablehnungswert -> +23). Am Rand m=0,023 muss E(m)>=1/a gelten. Das ist eine gültige endliche-Stichproben-Grenze ohne Normalverteilung, ohne Label-Unabhängigkeit im Bild und ohne adaptive Auswahl der günstigsten lambda. Numerisch Histogramm und log-sum-exp, keine Rundung am Tor; feste Stichprobe und keine wiederholte Testauswertung.
Heterogene Quellen: getrennte Inversionen mit a/S je Stratum, vorab feste Gewichte, gewichtete obere Grenze <=0,023. Unabhängige Gruppen repräsentativ definieren; bei unbewiesener Gruppenunabhängigkeit keine exakte Behauptung. Individuelle r3-Paargrenze (S-2), Makro a/23, IUT für UND und Bonferroni über eingefrorene ODER-Ansprüche bleiben. Keine CI-Methode nach Test auswählen.

## 3. Lokale Simulation (ausgeführt; **keine reale Power**)

[Code @de98c0a](https://github.com/fuxinger/Albumist-Research/blob/de98c0a86abe49ada10f8eb264459cd62b2895db/research/a139/r4/design_checks.py), Blob 65ff9d8e455f62ba42c0571160740c9fdacdacda, SHA256 c60f1b0dee0e8a3af2c8a440ffa16971c7c67948b3cf17f4acdc7ad3a0e9718f, exakt mit lokal ausgeführter Datei verglichen. Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, OPENBLAS_NUM_THREADS=1. Aufruf: python research/a139/r4/design_checks.py; lokaler JSON-Ausgabe-SHA256 31c395fdd4c7b88150bd51e892dd15318b08faa8ad2063fc9dd1af2100077690.
20 Szenarien × 200 Replikate; illustrative a=.005 (K=10 nicht eingefroren). A1-FPR .02/.1/.5/1%; alle anderen Referenzen und Kandidat im Basisfall exakt .8×A1-FPR (angenommene tatsächliche Testarbeitspunkte, kein vorgetäuschtes Training). Recall A1/A2/A2-K/A2-F = 80/85/86/87%, Kandidat 94% (Sonderfälle 99/87/74%); 300/1000 Positive pro Label/Teil und Schutzstratum, 30k/60k/100k/300k bekannte Negative, 10k/20k/60k/100k all-negative Bilder. Kopplung rho=.3. Bildinterne Label-Korrelation durch Mischung unabhängiger Labels mit 10% bzw. 100% perfekt gleichgerichteten Label-Diskordanzen. Aggregate in separaten synthetischen Panels je Vergleich/Teil, keine tatsächliche gemeinsame Kandidaten-/512-256-Abhängigkeit, keine reale Quellenheterogenität, keine Fehler/Verfügbarkeits- oder Hard-Poolsimulation, kein echter OR-Arm-Vergleich. T2 wird absichtlich nicht gelockert. Die gemeinsame Passrate ist eine approximative Design-Diagnose, keine echte statistische Power der endgültigen Stichprobe. Pflicht vor Freeze: gemeinsam gepaarte tatsächliche Entwicklungsdiscordanzen, Quellen/Strata, Fehler, Hardware, Hard/Temporal/256, OR und die tatsächliche K-Familie simulieren.

Alle lokalen Assertions bestanden: exakte Null-Diskordanzgrenze 6394 vs 6393, richtungsrichtige Paargrenze, Aggregate bei N=20k Null/Schaden, kein Sieg bei N=100 Null, monotone e-Werte, 16 Kombinationen aus clear/excluded/unknown/error und 2 Zusatzkontrollen für OR-Schutz, drei PMF-Massen-/Mittelwertchecks. OR-Kontrolle ist nur synthetische Wahrheitstabelle, nicht App-Implementierung. 3×10.000 Grenznull-Replikate (wahre Differenz .023, n=20k, Label-Kopplung 0/.1/1): jeweils 0 falsche Siege. Das beweist nicht Fehlerwahrscheinlichkeit null; gültige Obergrenze a folgt aus dem mathematischen Argument, nicht Monte Carlo.

| Fall | N je Label | N Bild | Positive | Haupt-A1 FPR /200 | 11 Aggregate /200 | Makro /200 | T2-FPR /200 | Schutz /200 | T1 /200 | T2 /200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 .02%, K .016% |60000|20000|300|200|200|0|200|19|0|4|
| A1 .02%, K .016% |60000|20000|1000|200|200|200|200|200|200|179|
| A1 .1%, K .08% |60000|20000|300|197|200|0|190|32|0|4|
| A1 .1%, K .08% |60000|20000|1000|200|200|200|195|200|195|178|
| A1 .5%, K .4% |60000|20000|300|178|184|0|0|28|0|0|
| A1 .5%, K .4% |60000|20000|1000|182|184|200|1|200|1|1|
| A1 1%, K .8% |60000|20000|300|197|63|0|0|30|0|0|
| A1 1%, K .8% |60000|20000|1000|196|69|200|0|200|0|0|
| .5%, klein |30000|10000|1000|2|0|200|0|200|0|0|
| .5%, größer |100000|60000|1000|200|200|200|34|200|34|32|
| .5%, Cluster .1 |60000|20000|1000|191|11|200|1|200|0|0|
| .5%, Cluster 1 |60000|20000|1000|176|0|200|2|200|0|0|
| .5%, Cluster 1 groß |100000|100000|1000|200|6|200|43|200|2|2|
| .5%, Recall .99 |60000|20000|300|178|178|200|0|200|0|0|
| .5%, gleich bester Recall .87 |60000|20000|1000|183|180|0|0|0|0|0|
| .5%, schlechter Recall .74 |60000|20000|1000|188|181|0|1|0|0|0|
| .5%, Schutz-Recall .72 |60000|20000|1000|175|185|200|5|0|0|0|
| .5%, FPR-Testdrift K .6% |60000|20000|1000|0|0|200|0|200|0|0|
| .5%, T2 größer |300000|60000|1000|200|200|200|200|200|200|187|
| .5%, Cluster .1 größer |300000|60000|1000|200|200|200|199|200|199|179|

**Power-Fazit vor Freeze:** Die Vereinfachung reduziert das S-1-Problem eindeutig für T1 (z.B. 184/200 Sammelgrenzen bei .5% A1, 60k/20k, unabhängige Labels); sie allein macht aber den vollständigen Sieg nicht machbar. T2-FPR gegen gleich kalibrierte Referenzen bleibt ein schwerer Fallzahlengpass, ebenso 300 Positive bei Makro-Grenze, real korrelierte Fehlalarme und Schutzgruppen. 60k/20k sind keine verlässliche Zielzahl. 100k Fotos keine hinreichende Gesamtmenge. In idealisierten .5%-Fällen mit 300k/60k und 1000 Positiven gewinnt T1 200/200 bzw.199/200, T2 187/200 bzw.179/200; keine generelle >=90%-Power bei allen Annahmen. Kein Lockern T2, kein Senken des Schutzanspruchs, kein Entfernen von Labels. Echte Testplanung bleibt gesperrt, bis Machbarkeit belegt oder Fuchs nach unabhängiger Prüfung eine andere Regel direkt entscheidet. Die reine r4-Designänderung ist keine neue Startschwelle für Datenbeschaffung.
 
## 4. Kleine Korrekturen und A140-Stand
[Vertrag @cc6ac4f](https://github.com/fuxinger/Albumist-Research/blob/cc6ac4fbe1bca786aaf966a52064a3d9c707b78f/research/a139/r4/contract.json): 6394 statt 300 bekannte Negative bei a=.005/Null-Diskordanz (nur rechnerische Präzisionsuntergrenze, kein Powerbeleg), tatsächliches K/Strata neu berechnen; Prävalenzen 2/1/5% fest, Versionen gepinnt, nicht tautologische Zustandsprüfung. Kein neuer Split-Seed: r3 beibehalten, keine nachträgliche Auswahl. Open-Images-Positive aus Klassifikatorvorschlägen bei unklarer Modellfamilie ebenfalls nicht konfirmatorisch, bereits von S-6 gedeckt. S-5-OR-Sperre bleibt bewusst konservativ, keine Rechteerweiterung.

A140-ZAEHLUNG-ALBEN/r1: [Claude hat Open Images gezählt](https://github.com/fuxinger/Albumist-Research/blob/d945526abc75722899e7049a7c89a92d086fbcfa/anfragen/offen/A140-ZAEHLUNG-ALBEN-r1.md) und fünf CSV-Hashes geprüft; Zahlen aus Claudes Beleg, nicht erneut geladen. Ohne Personen-Box, Validation + Test (keine Garantie personenfrei, keine Gruppen-/Rechte-/Zeit-/Negativbestätigung):
| Label | belegte OI-Klasse bzw. Proxy | Validation / Test ohne Personen-Box |
|---|---|---:|
| animal.wildlife | Wildlife |1921 / 5817|
| misc.architecture | Architecture |297 / 942|
| misc.landmark | Landmark |263 / 817|
| misc.art | Art |819 / 2506|
| nature.sunset | Sunset |31 / 102|
| vehicle.motorcycle | Motorcycle |63 / 171|
| work.construction | Tractor (Proxy), Bulldozer (Proxy) |31 / 69; 7 / 25|
| home.renovation | Brick (Proxy), Toolbox (Proxy) |66 / 315; 0 / 1|
Proxies nicht als Themen-Positive zählen, keine unzulässigen Summen über überlappende Klassen. Art kann Scans enthalten. Sunset 133 und Motorcycle 234 Box-gefilterte OI-Kandidaten vor sonstigen Ausschlüssen; Renovierung/Baustelle keine direkte Klasse belegt. OI-Zählung als Vorinventar übernommen, Commons 40 Abfragen bei Work gemäß direktem Fuchs-Auftrag, keine Doppelarbeit, kein Start/keine Beauftragung von Work durch diesen Chat. 23 Labels unverändert, Datenmengen nicht nachgewiesen. Kein Freeze.

**Abnahme:** S-1 Korrektur samt erneuter Simulation zur gezielten Gegenprüfung geliefert. S-2–S-6 bestätigt durch Runde 2, nicht neu geöffnet. Noch kein bestätigter r4-Freeze, keine Mac-/Linux-/Oracle-/Kaggle-/Deepnote-Ausführung, keine Kosten. Keine Testdaten geladen. Die Methodenauswahl der Bildgrenze und verbleibende Machbarkeitsrisiken sind explizite Gegenprüfpunkte; echte gruppierte Power, Daten-/Lizenz-/Geräte-Pins und separate Mac-Freigabe bleiben offen.
