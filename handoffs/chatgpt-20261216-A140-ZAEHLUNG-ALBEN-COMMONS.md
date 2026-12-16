# A140-ZAEHLUNG-ALBEN/r2: Commons-Zählung

Abruf am 16.12.2026 über die [Commons-Such-API](https://commons.wikimedia.org/w/api.php), Dateinamensraum 6, ausschließlich `searchinfo.totalhits` ausgewertet. Das [gepinnte Skript](https://github.com/fuxinger/Albumist-Research/blob/8f4e6f7/research/a140/count_album_labels.py) hatte unverändert den Git-Blob `53b10e3d88c1a8f292ca832dc224bfc6366a1063`. Lokal zwei Sekunden Pause zwischen Abfragen. Sechs zunächst nicht verfügbare Abfragen lieferten beim einmaligen Wiederholen Zahlen. Vollständigkeit: 40/40.

| Album-Thema | Wikidata | CC0 | CC BY 4.0 | Q5 CC0 / BY | CC0 seit 01.09.2025 | Rohpool für 300 |
|---|---|---:|---:|---:|---:|---|
| animal.wildlife | Q16390140 | 8 | 2 | 0 / 1 | 7 | nein |
| home.renovation | Q2144402 | 38 | 24 | 0 / 0 | 14 | nein |
| misc.architecture | Q12271 | 493 | 443 | 30 / 2 | 144 | ja |
| misc.art | Q838948 | 734 | 734 | 84 / 214 | 221 | ja |
| misc.landmark | Q2319498 | 55 | 5476 | 1 / 0 | 7 | ja |
| nature.sunset | Q166564 | 1024 | 1184 | 7 / 5 | 272 | ja |
| vehicle.motorcycle | Q34493 | 479 | 312 | 55 / 60 | 150 | ja |
| work.construction | Q360418 | 374 | 231 | 0 / 0 | 125 | ja |

**Lesart.** „Ja“ bedeutet mindestens 300 Treffer in einem Lizenzpool nach Abzug der dort markierten Q5-Treffer. „Knapp“ bedeutet mindestens 300 nur bei optimistischer Addition der beiden Pools. „Nein“ bedeutet unter 300 selbst bei dieser Addition. Doppelungen zwischen Lizenzen und Motivserien können die tatsächliche Zahl senken. Die Zählung erfasst ausschließlich explizite Motiv- und Lizenzmarker. Fehlendes Q5 belegt keine Personenfreiheit. Der Index kann Quellen auslassen. Trefferzahlen sind Obergrenzen für die Zahl brauchbarer Kandidaten innerhalb der jeweiligen Treffermenge. Das Erstellungsdatum ist ein Commons-Eintragsdatum, kein Aufnahmedatum.

Die 40 genauen Suchausdrücke und Zählergebnisse stehen in [commons.json](A140-ZAEHLUNG-ALBEN-r2/commons.json). SHA-256 `08dda9d50296effc42b207097ac32ef3e36e4578c075b4009ec5a35fbb533d10`. Gegenprüfung durch Claude offen.
