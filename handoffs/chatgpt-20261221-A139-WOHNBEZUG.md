# A139 · Welche Treffer belegen eine Wohnungsrenovierung?

21.12.2026 · [Vorherige Suche](chatgpt-20261221-A139-WOHNEN.md) · [Prüfer](../research/a140/abgleich/residential.py) · [Zählung und Revisionspin](belege/chatgpt-20261221-A139-WOHNBEZUG.json)

**153 von 297 Seiten bleiben zur Prüfung.** Darunter erscheinen nur 52 verschiedene Urheberangaben. Diese Zahlen reichen selbst unter der Annahme eines unabhängigen Projekts je Seite nicht für 300 Entwicklungs- und 300 Prüfgruppen. Die separate Zeitprüfung kommt hinzu. Aus den Suchergebnissen folgt keine belastbare Aussage über die Modellqualität.

## Herkunft der 144 Zurückstellungen

| Grund nach Titel und Seitenquelltext | Seiten |
|---|---:|
| Dieselbe Wallfahrtskirche, darunter auch Statuen | 119 |
| White House, Government House oder House of Commons | 10 |
| Rathaus bzw. kommunales Büro vor den Arbeiten | 3 |
| Schule, Kirche, Zoo oder Depot | 7 |
| Logos und Produktkatalog | 3 |
| Lizenzangabe und Quelltext ungeklärt | 2 |

Die 119 tragen denselben Urhebereintrag. 115 haben zusätzlich eine passende Gebäudekategorie, vier sind nach Statuen kategorisiert. Alle 119 nennen denselben Kirchenkomplex im Titel und in der Beschreibung. Damit entfällt der größte Teil der vermeintlichen Innenrenovierungen. Der Abgleich prüft konkrete Auffälligkeiten in diesem Bestand. Er ist keine allgemeine Ausschlussregel für Albumist. Die Fälle bleiben für die Gegenprüfung erhalten und sind keine bestätigten Negativbeispiele.

Bei 252 Seiten passen CC0-Kurzfeld und URL zu einem Vorlagenhinweis im Quelltext, bei 43 entsprechend CC BY 4.0. In einem weiteren Fall steht Public domain neben einem CC-Zero-Hinweis. Ein Import mit CC0-Kurzfeld hat eine offene Prüfmarkierung. Beide Fälle separat zurückgestellt, keine Überschneidung mit den 142 Kontextfällen. Die Prüfung umfasst keine Auslegung sämtlicher Vorlagenparameter und keine Rechtefreigabe.

## Was übrig bleibt

| Herkunft | Geprüft | Weiter zu prüfen |
|---|---:|---:|
| Ursprüngliche Renovierungs- und Zusatzsuchen | 191 | 62 |
| Weitere Kategorien | 5 | 1 |
| Weitere Dateititel | 101 | 90 |

Unter den 153 verbleibenden Seiten haben 63 das Wort kitchen im Titel. 61 davon teilen eine Urheberangabe. Dieselbe Angabe taucht auch einmal im ursprünglichen Bestand auf. Bei 30 Küchenfällen steht ausdrücklich „kitchen renovation project“ in der Beschreibungszeile. Alle 30 gehören zum selben Urheberfeld. Das belegt weder 30 Projekte noch ein einziges gemeinsames Projekt. Solche Serien über die Suchwege hinweg zusammenhalten, bis Projekte und Herkunft geklärt sind. Gleiche Feldwerte sind nur ein Warnsignal.

**Empfehlung.** Die breite Commons-Suche für dieses Motiv zurückstellen. Zuerst eine Quelle mit ausdrücklichen Einzelbildrechten, erkennbaren Wohnprojekten und dokumentiertem Bauzustand nachweisen. Die [britische Projektliste](chatgpt-20261221-A139-WOHNPROJEKTE.md) bleibt ohne Bildfreigabe. Kein Grenzwert wird geändert.

## Nachprüfung

Am 21.12.2026 zwischen 18:51 und 18:53 UTC sechs serielle Metadatenabrufe über die Commons-API. Abgleich aller 297 gemeldeten SHA-1-Werte mit den bisherigen Listen, 297 verschieden. Für die 101 Titeltreffer stimmen auch die Seitenrevisionen mit dem vorherigen Abruf überein. Kein Bildabruf. Ein separater Mengenabgleich der zurückgestellten Seiten bestätigt 153 verbleibende Einträge, 52 Urheberfelder und maximal 62 Einträge je Feld.

Der private JSON-Export ordnet jeder dezimalen Seiten-ID die Felder pool (initial, categories oder titles), rev, title, text und info zu. info enthält sha1 und extmetadata aus imageinfo. Der Pin umfasst die lexikografisch sortierten Zeichenfolgen Seiten-ID:Revision:Dateihash, jeweils UTF-8 mit LF. Nur bei gleichem Pin den Lauf mit dem Beleg vergleichen.

```bash
python3 -B research/a140/abgleich/residential.py "$EXPORT"
python3 -BI -m unittest discover -s research/a140/abgleich
```

Wiederholung bytegleich, 33/33 Tests im PR und 11/11 am r6-Stand bestanden. Gegenprüfung und Integration offen. Keine zugelassenen Gruppen, keine Medienverarbeitung, kein Modelllauf oder Eingriff in die App.
