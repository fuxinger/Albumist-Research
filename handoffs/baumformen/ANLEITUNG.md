# Teil 60 · Profile aus Seitenansichten

### Gattung und Art im Baumverzeichnis

| Verzeichnis | Nummer | Wuchsform | Frei | Wald | Profil im Freistand |
|---|---:|---:|---:|---:|---|
| Larix decidua | 1 | 1 | 0 | 0 | geschätzt |
| Picea abies | 2 | 1 | 6 | 1 | geschätzt |
| Pinus sylvestris | 3 | 1 | 10 | 0 | gemessen |
| Fagus sylvatica | 4 | 0 | 1 | 0 | geschätzt |
| Quercus robur | 5 | 0 | 9 | 0 | geschätzt |
| Cupressus sempervirens | 12 | 2 | 11 | 0 | gemessen |
| Pinus pinea | 13 | 4 | 11 | 0 | gemessen |
| Abies alba | 14 | 1 | 2 | 1 | geschätzt |
| Cedrus libani | 15 | 1 | 1 | 0 | geschätzt |
| Quercus ilex | 16 | 0 | 12 | 0 | gemessen |
| Quercus suber | 17 | 0 | 5 | 0 | geschätzt |
| Betula pendula | 18 | 0 | 10 | 0 | gemessen |
| Platanus × acerifolia (× hispanica) | 19 | 0 | 12 | 0 | gemessen |
| Tilia cordata | 20 | 0 | 10 | 0 | gemessen |
| Populus nigra ‘Italica’ | 21 | 0 | 0 | 0 | geschätzt |
| Olea europaea | 22 | 3 | 12 | 0 | gemessen |
| Phoenix dactylifera | 23 | 6 | 10 | 0 | gemessen |
| Cocos nucifera | 24 | 5 | 1 | 0 | geschätzt |
| Eucalyptus globulus | 25 | 0 | 0 | 0 | geschätzt |
| Mangifera indica | 26 | 0 | 1 | 0 | geschätzt |

Die Liste zeigt Modellarten. Eine allgemeine Kartenklasse wie Kiefer oder Eiche beweist keine genaue Art. Spalte 5 bleibt die Wuchsform. In Spalte 7 steht die Nummer als ganzzahliger Anteil vor der Tonvariation. **11 ist bereits für kahle Bäume belegt** (Winterregel und Zeichner). 9 und 10 behalten die Herbstfarben und nutzen die Formen von 1 und 4. 0, 6, 7, 8, 11, unbekannte Nummern und unpassende Wuchsformen behalten die bisherige Geometrie. Die Zahlen für die neuen Arten sind ein Zuordnungsvorschlag. Die Datenzufuhr weist sie noch nicht automatisch zu.

### Auswerten

Python 3.12 mit NumPy 2.3.5. Im Ordner dieser Datei ausführen.

```sh
python messen.py
python tabelle.py
python -m unittest -v
```

- `messungen.json` enthält je Foto eine Commons-Seiten-ID, Bildadresse, öffentliche Urheberangabe, Lizenz und Messwerte. Auf Bildbreite 200 skalieren, Höhe proportional. Ursprung links oben, y nach unten. Bei mehreren Bäumen hilft teils `stamm_x` bei der Auswahl. Die zehn Breiten stehen von oben nach unten bei 5, 15, …, 95 Prozent des Abstands von Wipfel zu Kronenansatz. Eine Breite ist die Distanz der äußersten Punkte einschließlich Zwischenräumen. Nur Zahlen und Nachweise wurden übernommen.
- Die Aufteilung erfolgt vor der Profilbildung je Art und Stand. Nach ID sortieren, mit NumPy und Startwert 6002, Nummer und Waldkennzeichen permutieren. Bei ungerader Zahl geht der zusätzliche Baum in die Lernhälfte. Die ID-Listen in `profile.json` machen die Zugehörigkeit nachprüfbar.
- Die 32 Höhen sind i/31 vom Boden zum Wipfel. An beiden Kronenenden wird Breite null gesetzt. Dazwischen gilt lineare Interpolation. Division durch die größte interpolierte Breite ergibt den Anteil am maximalen Radius. Breite/Höhe nutzt die größte abgelesene Breite. Schwerpunkt ist die mittlere Höhe, gewichtet mit der Breite der Silhouette.
- Ab zehn Bäumen im selben Stand enthält `profile.json` Median, P10 und P90 der Lernhälfte. `kennspanne` nennt die Grenzen für Breite/Höhe, Ansatz und Schwerpunkt in dieser Reihenfolge. `fotomedian` enthält 32 Radien und dieselben drei Kennwerte, auch für kleine Stichproben. Bei weniger als zehn bleiben die verwendeten Werte Schätzungen aus `baeume.json`. Dessen Fachlinks dienen der Orientierung, die Kurven sind eigene Annahmen. Für Schätzungen bleiben P10 und P90 leer. Die Waldschätzung verwendet mangels Vergleichsreihen denselben Ausgangswert wie die Freistandschätzung.
- `werte.json` enthält die Prüfspannen und die Vorhersagen in der Reihenfolge von `pruefen`. Gruppen ohne Prüfbäume entfallen. `umrisse.svg` zeigt alle zwanzig Arten.

### Im lokalen Zeichner prüfen

Bezugsstand Logs `5b5ccc65f6818473c219f75ff42bc7a2734f2610`. Der öffentliche Patch ergänzt die ISPC-Profiltabelle. `einsetzen.py` prüft die vier Quelldateien bytegenau per SHA-256 und erzeugt den zweiten Teil lokal aus der vorhandenen Kopie. So bleiben die ursprünglichen Quellzeilen privat. Für die Strahlprobe genügen der unveränderte Quellordner, ISPC 1.32.0, GNU patch und ein C++-Linker auf Linux x86-64. Der Test arbeitet in einem temporären Verzeichnis.

```sh
python pruefen.py "$LOGS/a231r/programm/welt"
```

Für den Einbau in eine eigene Arbeitskopie zeigt der folgende Befehl eine reine Anwendbarkeitsprüfung. Der erzeugte Diff bleibt lokal.

```sh
{ cat umriss.patch && python einsetzen.py "$LOGS"; } | git -C "$LOGS" apply --check -
```

Beide Teile gehören zusammen. Die Tabelle enthält das Freistandsprofil als Standard, da die Baumliste den Stand nicht explizit übermittelt. Höhe und Radius der Instanz bleiben erhalten. Die Hülle umschließt das lineare Profil bei den bestehenden Ausdehnungsfaktoren. Die Form fließt auch in Laubtreffer, Normalen und den vereinfachten Körper für Spiegelung und Schatten ein. Teilkronen, Einschnitte und die Spezialwege für Nadelbaumschatten und Palmwedel bleiben erhalten. Für Palmen dient die Kurve nur dem Vergleich. Das iPhone und die Erzeugung der Baumlisten sind unverändert.
