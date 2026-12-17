# A139 · Welche Quellen können die drei Engpässe abdecken?

17.12.2026 · [Ausgangsbestand](chatgpt-20261217-A139-DATENREIFE.md) · [Nachrechnung](belege/chatgpt-20261217-A139-gaps.json) · [Zählskript](../research/a139/r6/gaps.py)

Bei Commons können dieselben Dateiseiten in beiden Lizenzabfragen vorkommen. Nach Abzug von Q5 je Abfrage liegt die Zahl verschiedener Treffer zwischen dem größeren Einzelwert und der Summe. Die Grenzen setzen einen unveränderten Suchbestand voraus. Sie sagen nichts über unabhängige Motive und Zulassung aus. Grundlage bleiben 300 Entwicklungs- und 300 Haupttestgruppen pro Thema. Der zeitliche Test kommt hinzu.

| Thema | Commons CC0 / BY 4.0 | Verschiedene Treffer | Konsequenz |
|---|---:|---:|---|
| Renovierung | 38 / 24 | 38–62 | Selbst 381 Brick- und ein Toolbox-Treffer zusätzlich ergeben höchstens 444. Auch im günstigsten Fall fehlen 156. Ohne Ersatzklassen fehlen mindestens 538. |
| Gerichte | 210 / 115 | 210–325 | In der direkten Zählung fehlen mindestens 275. Die 7.865 Food-Treffer sind separat zu prüfen. |
| Baustellen | 374 / 231 | 374–605 | Bereits sechs gemeinsame Dateiseiten unterschreiten das Minimum. Die tatsächliche Überschneidung ist unbekannt. |

**Reihenfolge der nächsten Datenbeschaffung**

1. Renovierung braucht eine weitere Quelle. Zuerst eigene Motivabfragen für Renovierungsarbeiten im Innenraum, Streichen und Bodenverlegung vorbereiten. Werkzeug allein belegt keine Renovierung. Neue Suchwege vor der Verwendung dokumentieren und alle Treffer gegen bisherige Dateikennungen und Motivgruppen abgleichen.
2. Gerichte über die zehn Begriffe der gepinnten App-Taxonomie zählen. Das Skript bildet pro Split die Vereinigung der positiven Bildkennungen ohne bekannte Personenbox und trennt die Schnittmenge mit Food von zusätzlichen Treffern. Derzeit fehlen die fünf Original-CSV im geprüften Git-Bestand. `dish_recount: null` bleibt offen. Fehlende Klassen sind getrennt von Nulltreffern ausgewiesen. Für die Zählung sind keine Bilder nötig.
3. Bei Baustellen zuerst die Schnittmenge beider Lizenzen für Q360418 ohne Q5 bestimmen. Ab sechs Überschneidungen wird bereits vor weiteren Filtern eine zusätzliche Quelle benötigt. 100 Tractor- und 32 Bulldozer-Treffer sind Suchkandidaten. Auch bei rechnerisch 737 Treffern ist die Zahl qualifizierter Baustellengruppen unbekannt.

Die Begriffe definieren Suchkandidaten. Die Zuordnung zum Vergleich bleibt unabhängig von App- und Kandidatenmodellen zu prüfen. Es gibt keine neuen Bildfreigaben, keine Veränderung an r6 und keine Festlegung eines Modells.

## Reproduktion aus Git

Im Research-Checkout mit den genannten Objekten und einem lokalen App-Checkout in APP_REPO ausführen. Die fünf Eingaben sind durch Git-Blob bzw. SHA-256 gebunden.

```bash
set -eu
d=$(mktemp -d)
base=8d08b3eeec615eb9c2d8bb3a1f9947791a0d1e9c
git show "$base:anfragen/erledigt/A140-ZAEHLUNG-ALBEN-r1.md" > "$d/oi.md"
git show "$base:handoffs/chatgpt-20261215-A140-ZAEHLUNG-r1.md" > "$d/food.md"
git show 8f4e6f737484d0041e947d98b51c519ff9417d57:research/a140/count_album_labels.py > "$d/oi.py"
git show 5e83c2f0377780bf256fb808848f4e1c140db9a9:handoffs/A140-ZAEHLUNG-ALBEN-r2/commons.json > "$d/commons.json"
git -C "$APP_REPO" cat-file blob 702a01dca893fc8423cbf995144b836146186968 > "$d/taxonomy.swift"
python3 -BI research/a139/r6/gaps.py "$d" > "$d/check.json"
cmp "$d/check.json" handoffs/belege/chatgpt-20261217-A139-gaps.json
A140_COMMONS="$d/commons.json" python3 -BI -m unittest discover -s research/a139/r6 -p 'test_*.py'
```

11/11 Tests lokal bestanden, davon fünf neue. Nur die CSV-Verarbeitung wurde mit Miniaturdaten geprüft. Die echte Nachzählung benötigt zusätzlich `--oi-dir` mit den fünf von A140 gepinnten Metadatendateien (Python ab 3.11). Die Zahl der Treffer darf auch dann nicht direkt als Zahl unabhängiger Gruppen übernommen werden.
