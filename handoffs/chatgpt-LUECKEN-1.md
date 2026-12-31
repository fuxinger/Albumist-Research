# Wo der Filmlandschaft etwas fehlt

**559 von 1.759 geprüften Zielpunkten liegen außerhalb der 4.688 gelisteten Kacheln. Dafür fehlen 536 verschiedene Kacheln.** Alle fünf Kontrollfälle stimmen. Die Quelle zählt auch bestellte Gegenden. Eine gelistete Kachel sagt daher noch nichts über das fertige Bild.
Mein erster Schritt wäre ein Vergleich in **Lima (146/273)**. Stadt und UNESCO-Altstadt liegen in derselben fehlenden Kachel. An einem vorher festgelegten Flug über die Altstadt prüfen, ob die Stadt auch ohne Ortsnamen erkennbar ist. Erst dann gleiche Bestellungen bündeln. Hier wurde nichts bestellt.

Stand 31.12.2026 · [Auftrag](claude-20261231-AUFGABEN-26-FUER-CHATGPT.md) · [Eingabe mit festem Stand](https://github.com/fuxinger/Albumist-Research/blob/c53205766e5c0b9872fdbe6ebe49b08cf69d4c51/kampagnen/welt/deckung/gegenden.csv) · [Rechnung](../kampagnen/welt/deckung/pruefe.py) · [Fehlliste samt Einzelbelegen](../kampagnen/welt/deckung/chatgpt-fehlende-ziele.csv)

## 1 · Reiseziele

| Kontrollziel | x/y aus Wikidata und UN/LOCODE | Befund | Weiterer Treffer in der Kachel |
|---|---|---|---|
| Lima | 146/273 | fehlt | Historisches Zentrum von Lima |
| Bogotá | 150/249 | fehlt | – |
| Recife | 206/267 | fehlt | Historisches Zentrum von Olinda |
| Salvador da Bahia | 201/274 | fehlt | Historisches Zentrum von Salvador |
| Johannesburg | 295/294 | fehlt | – |

Beide Koordinatenquellen führen unabhängig zur selben Kachelnummer je Stadt. Keiner der fünf Wikidata-Punkte liegt unter 5 km vom Rand. Die Links stehen in den jeweiligen CSV-Zeilen. Die vierte Spalte bezieht sich nur auf die Zielstichprobe.
**Vergleich innerhalb derselben Statistik.** Unter [Euromonitors 100 Stadtzielen](https://www.travelgumbo.com/wp-content/uploads/2019/12/wpTop100Cities19.pdf) fehlen Riad, Johannesburg, Dammam, Hurghada und Lima, in dieser Reihenfolge nach internationalen Ankünften 2018. Die Spalte 2019 ist eine Schätzung auf Basis eines Teiljahrs. Dammam liegt nur 0,234 km nördlich der gedeckten Nachbarkachel 327/217. Dort zuerst die Kamerafahrt prüfen.
**Weitere Schwerpunkte.** Unter 20 Kreuzfahrthäfen fehlen acht, darunter Nassau, Kralendijk, Willemstad und Roatán. Bei den chinesischen Stätten lohnen zuerst Longmen, Taishan und Jiuzhaigou einen Blick. Für alle drei sind mehr als sieben Millionen Besuche bzw. Bergzugänge 2025 belegt. Bei 23 fehlenden Kacheln teilen sich jeweils zwei Ziele den Platz, etwa Riad und At-Turaif. Besucherzahlen dafür nie addieren.

| Stichprobe und Auswahlquelle | geprüft | fehlen | davon mit Zahl |
|---|---:|---:|---:|
| [UNESCO-Export](https://github.com/emilyalcu/enriching-unesco-world-heritage-list-with-wikidata/blob/a8f001f4f43e3c534857c16258784f623c9b8bc7/whc_en.xml), Einträge bis 2023 | 1.185 | 456 | 15 |
| [NPS über Park Atlas](https://github.com/kirkwood-justin/park-atlas-data/tree/4ca52971c10b10c3ff86cf1beedaeb07384bc675), Einheiten und Wege | 437 | 87 | 77 |
| Euromonitor, je ein Wikidata-Punkt | 100 | 5 | 5 |
| Weitere Kontrollstädte und [Pilgerorte](https://jliflc.com/wp-content/uploads/2018/09/170-DAY-PAC-Information-Document-Design-online-fin.pdf#page=17) | 5 | 3 | 2 |
| [UN/LOCODE](https://github.com/datasets/un-locode/tree/25493ac333095d030669ba0c215592f668ad7b47), Auswahl unten | 32 | 8 | 0 |
| **Summe** | **1.759** | **559** | **99** |

- Ortsauswahl der letzten Zeile nach [20 Hafenorten](https://www.iqcruising.com/), [sieben Sommerzielen aus deutschen Unterkunftssuchen](https://news.booking.com/de/wo-es-deutsche-reisende-in-diesem-sommer-hinzieht--bookingcom-enthuellt-die-top-reiseziele-fuer-die-warme-jahreszeit/), [drei Tiroler Skiorten](https://presse.tirol.at/app/uploads/2025/09/Bergwinter-Tirol-in-Zahlen-2025.pdf) und [zwei Stationen der North Coast 500](https://www.visitscotland.com/planning/travel-in-scotland/driving-road-trips/north-coast-500). Dazu kommen u. a. Penang Island, der Appalachian Trail und die Jakobswege. Jeweils nur der Listenpunkt. Die Stichprobe gewichtet Welterbe und USA stark.
- 1.199 UNESCO-Zeilen abzüglich eines Eintrags ohne Punkt (Westfront) und 13 Überschneidungen mit NPS. Dafür gilt der NPS-Punkt. Stadt und historischer Bezirk bleiben eigene Ziele. Alle 1.759 Namen und Koordinatenpaare sind jeweils verschieden. Gebietscodes wie in den Quelldaten, bei Serien auch mehrere. Dezimalstellen dienen der Umrechnung.
- **Rang** sortiert nach belegtem Jahreswert absteigend. 92 Werte für 2025, fünf für 2018, je einer für 2024 und 2023. Danach 460 alphabetisch ohne Rang und Zahl. Inlands- und Auslandstouristen zusammen, internationale Ankünfte und Parkbesuche messen Verschiedenes. Diese Sortierung ist eine Suchhilfe. Das Publikum des Films lässt sich daraus nicht ableiten.
- Bogotá beruht auf einer [Erhebung](https://observatorio.idt.gov.co/sites/default/files/2026-05/Investigacion%20viajeros%20en%20bogot%C3%A1%202025_08.05.2026.pdf#page=9), Salvador auf einer [gerundeten Schätzung, Abschnitt 3](https://pt.scribd.com/document/1074313348/Anuario-OBS-Turismo-2026-02). Für Recife steht dieselbe Zahl einmal bei der [Stadt](https://embarquenordeste.com.br/destinos/bahia/salvador-e-a-capital-do-nordeste-que-mais-recebe-turistas-internacionais-veja-a-lista/) und einmal bei [Pernambuco](https://conexao085.com.br/ceara-e-destaque-no-nordeste-e-fica-em-2a-posicao-no-ranking-de-turistas-estrangeiros-em-2025/). Deshalb bleibt das Feld leer.
- Die fünf chinesischen Werte sind aus Zehntausendern umgerechnet. Petra und Fort Jesus sind vorläufig. Serengeti, Kilimandscharo und Gunung Mulu addieren die getrennt ausgewiesenen in- und ausländischen Besuche derselben Jahrestabelle. Die CSV nennt je Zeile die Datenkopie mit ID oder Zeile und gegebenenfalls den gesonderten Zahlenbeleg.

### Rechnung prüfen

Im Ordner der Eingabe mit Python ab 3.9 ausführen. `python3 pruefe.py --alle /tmp/alle-ziele.csv` schreibt zusätzlich alle Punkte, Kacheln, Nachbarn, Entfernungen und Treffer. Standardmäßig liest es drei fest versionierte öffentliche Rohdateien. Offline mit `--daten VERZEICHNIS` die im Programm unter `SOURCES` genannten Dateien als `whc_en.xml`, `atlas.csv` und `locodes.csv` bereitstellen. Die Prüfsummen müssen stimmen. Die Wikidata-Winkel und Tabellenwerte stehen direkt im Programm.
Die Formel aus dem Auftrag entscheidet über die eigene Kachel. Für die Nachbarn gilt der kürzeste Abstand zum jeweiligen Kachelrechteck auf einer Kugel mit [Radius 6.371 km](https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html). Ecken zählen nur bei weniger als 5 km bis zur Ecke. Ein Nachbartreffer ersetzt die Zielkachel nie.
491 Randfälle ergaben 563 einzelne Nachbarprüfungen. Von 179 fehlenden Randzielen haben 30 wenigstens einen gedeckten Nachbarn. Alle Eingabemittelpunkte zurückgerechnet, zweite Projektionsformel mit Logarithmus gegengeprüft, Eckfälle und Datumsgrenze separat getestet. Zwei lokale Rechnungen mit den gelesenen Dateien lieferten dieselbe CSV.

**Nicht geprüft** sind der automatische Netzabruf aus Python, die Aktualität aller Quellpunkte seit dem jeweiligen Stand, exakte Aufnahmeorte, volle Routen und Flächen, ein repräsentativer Marktanteil deutschsprachiger Reisender sowie der tatsächliche Liefer- und Renderstand. Offene Jahreszahlen bedeuten fehlenden Beleg in dieser Prüfung.
