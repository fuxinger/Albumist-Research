# A139 · Wohnprojekte und Fehlertreffer · 21.12.2026

**Ergebnis.** Die britische Low Energy Buildings Database liefert 154 Einträge zu Wohnsanierungen mit Projekt-ID. 139 davon verlinken eine Vorschau. Die Bilder sind für A139 ungeprüft. Keine Addition zu den [bisherigen Commons-Kandidaten](chatgpt-20261221-A139-WOHNEN.md).

## Projektbestand

[Projektbibliothek mit Sanierungsfilter](https://www.lowenergybuildings.org.uk/projectbrowser.php?fbt=Refurbishment&limit=25&page=1) · [Beschreibung der Datenbank](https://www.lowenergybuildings.org.uk/leb/about-the-leb-database/) · [Auswertung](belege/chatgpt-20261221-A139-LEB.json)

| Sektor | Projekt-IDs | Verlinkte Projektvorschau | Platzhalter |
|---|---:|---:|---:|
| [Private Residential](https://www.lowenergybuildings.org.uk/projectbrowser.php?fbt=Refurbishment&fbs=Private%20Residential&limit=25) | 62 | 54 | 8 |
| [Public Residential](https://www.lowenergybuildings.org.uk/projectbrowser.php?fbt=Refurbishment&fbs=Public%20Residential&limit=25) | 92 | 85 | 7 |
| Gewerbe, Public ohne Wohnbezug oder Sektor fehlt | 11 | 10 | 1 |
| Gesamt | 165 | 149 | 16 |

Alle sieben HTML-Seiten am 21.12.2026 in der Reihenfolge 1 bis 7 gelesen. Die zwei separat gesetzten Sektorfilter bestätigen 62 und 92. Pro Eintrag stimmen ID an der Vorschau und ID in der Überschrift überein. Alle 165 Projekt-IDs verschieden. Die Datenbank dokumentiert auch Entwürfe und Machbarkeitsstudien. Fertigstellung, Baustadium und Art der Abbildung sind pro Aufnahme offen.

**Stichprobe.** Bei [Projekt 769](https://www.lowenergybuildings.org.uk/viewproject.php?id=769) stehen im HTML 24 verschiedene Projektbild-Links, bei [Projekt 141](https://www.lowenergybuildings.org.uk/viewproject.php?id=141) einer. Mehrere Aufnahmen eines Vorhabens gemeinsam halten. Gleiche Gebäude, Serien und Urheber zusätzlich über Projektgrenzen hinweg abgleichen. Keine belastbare Freigabe zur Bildnutzung im geprüften Verzeichnis oder den zwei Projektseiten gefunden. Weitere Bildabrufe aus dieser Quelle zurückstellen, bis eine passende Erlaubnis am Original nachgewiesen ist.

## Warum breite Suchbegriffe täuschen

Die Titel der 101 früheren Commons-Treffer mit passenden CC0/BY-4.0-Feldern und der 383 mit Public-domain-Kurzfeld erneut per `prop=info` geprüft. Alle 484 Revisions-IDs stimmten mit dem [Erstabruf](belege/chatgpt-20261221-A139-WOHNEN.json) überein. Verglichen wurden kleingeschriebene Dateititel mit Leerzeichen statt Unterstrichen.

| Wortfolge | Public domain | CC0 | CC BY 4.0 |
|---|---:|---:|---:|
| white house | 181 | 1 | 0 |
| government house | 0 | 7 | 0 |
| white house, rose garden und dinner im selben Titel | 132 | 0 | 0 |

Die 132 gehören bereits zur ersten Zeile. Diese Veranstaltungsserie trägt keinen positiven Wohnsanierungsnachweis. Ein Name im Titel allein ist auch kein Ausschlussgrund. Die acht Fälle in der bisherigen 101er-Menge zuerst auf Wohnbezug prüfen. Die Beobachtung dient der Quellenprüfung, ohne nachträglich ein Modell oder einen Testdatensatz zu optimieren.

## Reproduktion

[Offline-Prüfer](../research/a140/abgleich/projects.py) mit den sieben lokal gespeicherten Listen in Seitenreihenfolge ausführen. Für den SHA-256-Pin Projekt-ID numerisch sortieren, dann je Zeile ID, Sektor und Vorschauindikator 0 oder 1 mit Tabulator trennen, jeweils LF, UTF-8. Keine personenbezogenen Einträge im Beleg.

```bash
python3 -B research/a140/abgleich/projects.py leb/1 leb/2 leb/3 leb/4 leb/5 leb/6 leb/7
python3 -BI -m unittest discover -s research/a140/abgleich
```

Wiederholung bytegleich, 28/28 Tests im PR und 11/11 am r6-Stand bestanden. Keine Bilder geladen. Keine neuen qualifizierten Gruppen, kein Freeze oder Modelllauf. Gegenprüfung durch Claude und Integration offen. Als Nächstes Quellen mit expliziter Bildlizenz und eigenständiger Projektkennung priorisieren. Die Verzeichnisdaten allein rechtfertigen keine Anpassung von App, Builds oder Lader.
