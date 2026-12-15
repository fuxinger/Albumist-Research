# Referenz-Export (A137, Teil Claude): Format `albumist-referenz/1`

Stand 15.12.2026, Fragen-Strang. Zweck: Die unabhängige Python-Referenz von ChatGPT (A137-VERBUND/r1, Punkt 2)
liest dieselben synthetischen Mediatheken wie der Zufallstest der App und vergleicht ihr eigenes Ergebnis mit dem der
App. Diese Datei beschreibt nur den Export aus Swift. Die Regeln der Referenz schreibt ChatGPT allein aus Fuchs'
Entscheidungen (`docs/DECISIONS.md`, `CLAUDE.md` im App-Repo, Sollwerte H5), nie aus dem Swift-Code.

Nur synthetische Daten aus dem Zufallsgenerator, keine echten Fotos, Orte oder Namen.

## Erzeugen

1. App-Stand auschecken, Patch prüfen und anwenden:
   `sha256sum kampagnen/referenz/export.patch` (Soll siehe unten), dann `git apply kampagnen/referenz/export.patch`.
   Der Patch legt nur eine neue Testdatei an (`Tests/AlbumistEngineTests/ReferenceExportTests.swift`) und verträgt
   sich mit `kampagnen/linux/k2-erster-seed.patch`.
2. Swift 6.4.3 (wie `swift:6.4-noble`): `swift build --build-tests`.
3. `ALBUMIST_EXPORT_DIR=<ordner> ALBUMIST_EXPORT_FIRST_SEED=1 ALBUMIST_EXPORT_SEEDS=300 ALBUMIST_EXPORT_APP_COMMIT=<sha>
   swift test --skip-build --filter ReferenceExportTests`
   Ohne `ALBUMIST_EXPORT_DIR` wird der Test übersprungen.

Gemessen (Container, x86, App c923e8e): 20 Seeds in 5 s, 96 bis 250 KB je Seed (rund 70 MB für 300 Seeds). Auf einem
sauberen Stand c923e8e mit nur diesem Patch: Bau 237 s, Export grün, ohne `ALBUMIST_EXPORT_DIR` übersprungen.
Zwei Läufe auf zwei Bauten ergaben dieselben Dateien bis auf die Reihenfolge in drei Listen von `einstellungen`
(`enabledAreas`, `primaryAreas`, `mediaTypes.categories`): Das sind Mengen ohne feste Reihenfolge. Eingabe, Generator
und alles unter `app` sind von Lauf zu Lauf gleich, auch die Kennungen der Vorschläge.
Prüfen: `python3 -I kampagnen/referenz/lesen.py <ordner>` (Format und Foto-Kennungen, eine Zeile je Seed).

Patch: SHA-256 `3369bffad4f250bf592b7f044b4f9bc43c190f99e81d26433e1ecf6f19842979`, erzeugt auf App `c923e8e`.

## Inhalt einer Datei `seed-<n>.json`

Schlüssel sortiert, Zeiten ISO 8601 in UTC, unbekannte Werte stehen als `null` da (nie weggelassen).

| Feld | Inhalt |
|---|---|
| `schema` | `albumist-referenz/1` |
| `seed`, `appCommit` | Seed des Generators, App-Stand |
| `zeitzone` | Zeitzone des Testkalenders (`GMT`, also UTC) |
| `einstellungen` | die vollen Einstellungen der App für diesen Lauf (`OrganizationSettings`, Titelsprache Deutsch); Abstände in Metern, Zeitspannen in Sekunden, z. B. `trips.minPhotos` 10, `trips.advanced.homeRadiusMeters` 30000, `trips.advanced.farAwayMeters` 300000 |
| `eingabe.fotos[]` | `id`, `zeit`, `ort` (`lat`, `lon`) oder `null`, `genauigkeitMeter`, `art` (`image`), `bildschirmfoto` |
| `eingabe.alben[]` | Alben, die der Nutzer schon hat: `id`, `titel`, `fotos` |
| `generator.heimat` | der Wohnort, den der Generator gewählt hat (die App kennt ihn nicht, sie erkennt ihn selbst) |
| `generator.reisen[]` | die Reisen, die der Generator gebaut hat: `start` (Tag), `tage`, `ziel`, `fotos` |
| `generator.beschreibung` | eine Zeile wie im Testprotokoll |
| `app.vorschlaege[]` | was die App nach einer Analyse vorschlägt: `id`, `art`, `titel`, `ordner`, `fotos`, `optionaleFotos`, `von`, `bis`, `orte`, `ausReisen` |
| `app.zurueckgehalten[]` | Vorschläge, die die App nie zeigt (Länder bei ausgeschaltetem Länder-Schalter, Städte mit zu wenigen Fotos) |
| `app.abgelehnt[]` | vom Nutzer abgelehnte Vorschläge (im frischen Lauf leer) |
| `app.stellvertreter[]` | Fotos ohne eigenes Album und welcher Vorschlag für sie steht: `bereich`, `vorschlag`, `ersetzt`, `grund` (`partOfTrip`, `placeOfTrip`, `routineVisit`, `samePhotos`, `partOfDocuments`), `fotos` |
| `app.heimatOrte[]` | Kennungen der häufigen Orte, die die App als Zuhause weglässt |

`art` ist die Art des Vorschlags so, wie Swift sie schreibt: `{"trip": {}}`, `{"frequentPlace": {}}`,
`{"placeCollection": {"_0": 4}}` (Ortsebene: 0 Kontinent, 1 Land, 2 Bundesland, 3 Region, 4 Stadt, 5 Stadtteil),
`{"chronology": {"_0": "month"}}` usw. `lesen.py` macht daraus kurze Texte wie `placeCollection:4`.

## Was sich vergleichen lässt

- Gut: welche Fotos zusammen eine Reise bilden, ob jede Reise des Generators gefunden wird, dass Reisen keine Fotos
  teilen, wann Kurzbesuche Routine sind (Stellvertreter `routineVisit`), was als Zuhause gilt.
- Nicht: Titel, Ortsnamen und `orte`. Die kommen aus der Offline-Weltkarte der App und einem Test-Geocoder, den die
  Referenz nicht hat. Vergleiche Mitgliedschaften und Arten, nicht Namen.
- Im Zufallstest sind nur die Standardbereiche an (Orte, Reisen, häufige Orte, Bildschirmfotos, Bildinhalte,
  Dokumente); Bildinhalte und Texte liefert ein Testanalysator leer, darum kommen dort keine Vorschläge.

## Arbeitsteilung

ChatGPT legt fest, was die Referenz erwartet und wie verglichen wird. Braucht die Referenz ein Feld mehr, reicht eine
Anfrage an Claude; dann kommt `albumist-referenz/2`, und `/1` bleibt lesbar. Eine Abweichung zwischen Referenz und App
ist zuerst ein Befund „unbestätigt“ und wird nach F1 von A137 geprüft, nie ein Tor.
