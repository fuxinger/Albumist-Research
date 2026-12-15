# A137 – unabhängige Python-Referenz v1

Stand 15.12.2026. Nur Klasse A, synthetische Fixtures, eigener Research-Zweig. Der Formatvertrag wurde **vor** der Implementierung mit Commit [275c0aa](https://github.com/fuxinger/Albumist-Research/commit/275c0aa4d83ca532d66f2de09caf766bbc9e6b15) festgelegt. Kein App-Code, keine Produktionsdaten, keine externen Jobs, kein Merge.

## Normative Grundlage (keine Swift-Logik)

App-Pin `c923e8ee41671af56ebce31fcc3de66665365351`: [DECISIONS.md](https://github.com/fuxinger/albumist-ios/blob/c923e8ee41671af56ebce31fcc3de66665365351/docs/DECISIONS.md) (Blob 1449e3b001e2348d001df45353c2ef784a26e622), [CLAUDE.md](https://github.com/fuxinger/albumist-ios/blob/c923e8ee41671af56ebce31fcc3de66665365351/CLAUDE.md) (Blob a2284df4f25b13086209c6021bb9298bc30028ad).
Research-Pin `a015f1750fef5b20834dd8c38782dd793c39035a`:

- [H5 Z193B](../../../handoffs/chatgpt-20261214-A128-H5-Z193B-r1.md) (3ea60f6c296ead18cb8770a29fd7572853180a4b).
- [H5 Z207](../../../handoffs/chatgpt-20261214-A128-H5-Z207-r1.md) (ad6f33eaa97fe570745e783725124f10e038332b).
- [H5 Z204/Z198](../../../handoffs/chatgpt-20261215-A128-H5-Z204-Z198-r1.md) (821c7f8de5b649e584feeb24e178930f84e4753a).

Nur die Fixture-Erzeugung und Eingabestruktur von RandomLibraryTests (Blob 7b09db51a3e38a856431bc15dea4af33b54b3dfc) wurden für den Austausch gelesen; keine Produktionsalgorithmen oder Swift-Test-Sollwerte als Regeln übernommen. Truth stammt aus der Planung der synthetischen Mediathek; Swift erhält diese Truth nicht als Analyseinput. Alternative "Swift spiegeln" verworfen (kein unabhängiger Fehlerdetektor); alternative freie Heuristik verworfen (würde nicht entschiedene Produktregeln erfinden).

## Regelmatrix und Grenzen

| Quelle | Prüfbare Aussage in v1 | Grenze |
|---|---|---|
| E30-50 / H5 Z193B | 3 kurze getrennte Besuche, je 1–3 Tage, innerhalb des 365-Tage-Fensters und räumlich innerhalb 5 km: Routine-Ortsalbum; lange Urlaube nicht absorbieren | exakte 365 Tage und 5 km sowie überlappende Episoden nicht entschieden; konservative paarweise Clique statt Verkettung; 10-m-Unschärfeband um 5 km ist technische Referenzentscheidung, keine Produktgrenze |
| E30-52/53 / H5 Z207 | Urlaub nicht allein wegen Wiederholung verstecken; 4+ klare Ankünfte im Fenster: wenigstens eine Rückfrage; explizit bestätigte gewöhnliche Heimat nicht als Reise | keine neue Untergrenze der Rückfrage; seltene Heim-Falschpositive bei unbestätigter Heimat zulässig; allgemeine Segmentierung/Heimheuristik nicht vollständig spezifiziert |
| E30-23 / Entscheidungen 100 | neue Städte-Alben nicht bei eindeutig einmaligem Besuch oder Wohnort; klare Routine-Ziele in Stadtgruppe | "genügend Fotos" numerisch nicht festgelegt; keine vollständige allgemeine Städte-Erzeugung; Heim-Album ist getrennt |
| Entscheidungen 18/114/22 | Monate standardmäßig aus; lokale Aufnahmezeit bestimmt Monats-/Jahresschlüssel; Jahresbereich beachten | bei aktivierten Monaten sind die Gruppen Kandidaten, keine erfundene Mindestmenge; fehlende Zeit-/Medienpolitik unbekannt |
| Entscheidungen 81/82/98 | Ausschluss vor Ignorieren; keine unzulässigen Ringmitglieder; ohne aktive Hauptbereiche Ring 0; Zählerkonsistenz | vollständige Sortiert-/Mitgliedschaftsregeln fehlen, daher null statt erfundener Zahl |
| H5 Z204 / Entscheidungen 25–27,31,34,38 | geschützte/fremde Alben und Vorfahren erhalten, unbekannter Ausgang nicht Erfolg, kein doppelter Refund | Refund bei geschütztem Rest als H5-Vorschlag, nicht neue Entscheidung; keine tatsächliche PhotoKit-Ausführung |
| H5 Z198 / E30-21 | negative/malformed Rohwerte und festgestellter Overflow diagnostizieren; exakter MAX nicht automatisch beschädigt; unreadable/missing getrennt; wirksame Zahlen unverändert | keine neue Merge- oder Kaufentscheidung; eigenständige H5-Diagnose, keine Ledgerdaten aus Fotos abgeleitet |

Die Referenz ist ein **partielles, unabhängiges Orakel**: prüft sichere Folgen und Invarianten, bildet keine allgemeine Reiseerkennungsheuristik nach. Ergebnisgruppen sind belegbare Mindestmengen bzw. Monatskandidaten; exakte Gesamtsummen nur bei beweisbarer Vollständigkeit. `unknowns` und null sind nicht grün. Allgemeine Reisegrenzen (einschl. Entscheidung 67), Stadt-Mindestzahl, Medienfilter, genaue Ring-/Album-Vollständigkeit bleiben offen. Z204/Z198 liegen als getrennte reine Funktionen in h5.py vor, nicht als fiktive Ausgabefelder der Mediathek. Kein Treffer auf der Referenz ist ein App-Freigabetor.

## Reproduktion

```sh
cd kampagnen/linux/referenz-v1
python3 -m unittest -v test_reference
python3 reference.py example-library.json
python3 reference.py export-library.json --observed export-result.json
```

Nur Standardbibliothek. Lokal Python 3.13.5, 66 Tests (50 Referenz, 16 H5), Wiederholung 0.120 s, alle bestanden. Unterfälle u.a. N=3/4/5/6/7/8/9/12, 364/365/366 Tage, 5/6 km, Tages-/Monats-/Jahresgrenzen, ungültige Daten, Ausfall/Split/Merge/doppelte Reise, fehlende Rückfrage, falscher Monat, unzulässiger Ring/Originaländerung. Testbeobachtungen sind künstliche Mutationstests, kein realer Swift-Lauf. Die CLI liefert FINDING (Exit 1), ungültige Eingabe (2), sonst 0; **JSON-Status lesen**, auch INCOMPLETE_OBSERVATION hat Exit 0. NO_SPECIFIED_DIFFERENCE bedeutet nur keine Abweichung im geprüften Bereich, nicht vollständige Übereinstimmung. Das Beispiel enthält 36 Assets, 4 belegte Urlaubsgruppen, eine notwendige Rückfrage; die vollständige Reisezahl ist null.

Bytegleiche Git-Blobs gegen lokale Dateien verifiziert:
- reference.py 8254ce9491f051a9b41fd4f6b035e34c05fd9f53
- h5.py 67f92ae0f5fa82ecdf14a30c0041201b94329329
- test_reference.py f436fe219c777f04148b1d0907260069b711812b
- example-library.json 633ca26ea06d0aab2c4d2808f56cf095dc5b4687
- example-result.json 3b8a5c301a46662498e3af7836978f35cbd113dc

## Übergabe

[A137-SWIFT/r1](../../../anfragen/offen/A137-SWIFT-r1.md) auf diesem Zweig: Claude prüft Vertrag/Orakel unabhängig und erstellt anschließend den Swift-Export im erlaubten eigenen Rahmen. Erst gleiche Fixture-Bytes plus unabhängige tatsächliche Swift-Ausgabe erlauben einen realen Vergleich. [Z207-GENERATOR.md](Z207-GENERATOR.md) ist ein Vorschlag, kein bereits gemessener Swift-Abdeckungsnachweis. Registerindex aus unveränderter, lokal reproduzierter 38-Zeilen-Projektion mit der originalen Indexfunktion ergänzt; direkte lokale Git-Klonierung scheitert an DNS, daher vollständiges register.py pruefen gegen Arbeitsbaum und Archiv noch nicht ausgeführt. Kein Eintrag auf main, keine automatische Klingel behauptet.
