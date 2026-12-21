# A139/A140 · Herkunft und Datentrennung · 21.12.2026

[Ausgangszählung @70c9d19](https://github.com/fuxinger/Albumist-Research/blob/70c9d1962da5bc8ba578062e2c1f29e133eca4a9/handoffs/chatgpt-20261220-A139-A140.md) · [Aggregierte Belege](belege/chatgpt-20261221-A139-HERKUNFT.json) · [r6](https://github.com/fuxinger/Albumist-Research/blob/45ed7ed6454ce89cf2f3ff079fe1987af1b82c47/research/a139/r6/contract.json)

**Folgerung.** Weder der Commons-Bestand noch die Aufteilung von Open Images belegt 300 unabhängige Entwicklungs- und 300 Haupttestgruppen pro Thema. Die vorhandenen Daten dienen der Bestandsprüfung. Keine Änderung des Protokolls, kein Freeze oder Modelllauf.

## Gerichte

| Prüfung nach dem bisherigen Boxfilter | Validation | Test |
|---|---:|---:|
| Positive IDs zu mindestens einem der zehn Begriffe | 1.814 | 5.354 |
| Positives Personenlabel | 8 | 46 |
| Food ausdrücklich negativ | 12 | 18 |
| Beide Hinweise zugleich | 0 | 0 |
| Nach Zurückstellung der 84 Einträge | 1.794 | 5.290 |
| Davon Food positiv | 718 | 3.591 |
| Davon Food unbekannt | 1.076 | 1.699 |

Für die Diagnose die Vereinigungsmenge beider Warnlisten zurückstellen. Fehlende Labels bleiben unbekannt. Die 7.084 übrigen IDs haben 7.084 verschiedene hinterlegte OriginalMD5 und 3.335 verschiedene Profil-URLs. 719 Profile kommen in beiden Gerichte-Mengen vor. Das betrifft 3.541 IDs. Ein gemeinsames Profil kann weitere Themen verbinden.

**Strengere Gegenprobe.** Beide vollständigen Herkunftstabellen teilen 12.826 Profil-URLs über alle Themen. Betrachtet man nur Kandidaten, deren Profil in der gesamten anderen Tabelle fehlt, bleiben in Validation 130 IDs von 128 Profilen und in Test 882 IDs von 741 Profilen. Damit reicht Validation bei dieser Auswahl schon vor Bildprüfung nicht aus. Das ist eine Diagnose für den Fall unveränderter Anbietergrenzen. Kein Split wurde festgelegt. Profil-URLs sind keine geprüften Identitäten. Auch die Auswahl der zu bestätigenden Labels durch unbekannte Modellfamilien bleibt nach r6 ein Hindernis.

## Baustellen und Renovierung

Am 20.12. die vollständigen 20 Listen gegen die SHA-256-Werte der [Ausgangszählung](belege/chatgpt-20261220-A139-METADATEN.json) abgeglichen. In 16 seriellen Abfragen der [Commons-API](https://commons.wikimedia.org/w/api.php) mit höchstens 50 Seiten je Abruf Metadaten über `prop=imageinfo` erfasst. Zwei Seiten gehören zu beiden Themen. Alle 794 verschiedenen Seiten haben verschiedene von Commons gemeldete SHA-1-Werte. Die Originaldateien wurden nicht abgerufen.

| Kennzahl | Baustellen | Renovierung inkl. Zusatzsuchen |
|---|---:|---:|
| Seiten | 605 | 191 |
| Lizenzkurzname und URL passen exakt zum Filter | 597 | 190 |
| Abweichende Felder | 8 | 1 |
| Verschiedene Artist-Feldwerte nach Trimmen | 105 | 34 |
| Häufigster einzelner Feldwert | 101 | 119 |
| Fehlendes DateTimeOriginal-Feld | 0 | 3 |

Die 119 Renovierungsseiten mit identischem Urheberfeld machen 62 % des Bestands aus. Das ist ein Hinweis auf Konzentration. HTML, Sammelangaben und Namensvarianten verhindern eine exakte Fotografenzählung. Vor einer Aufteilung müssen zusammengehörige Aufnahmen, Serien und Urheber über Themen und Quellen hinweg gemeinsam behandelt werden. Ein Datumsfeld allein belegt keine Erstveröffentlichung.

**Abweichende Lizenzangaben.** Am 21.12. um 12:47 UTC die neun Seitenquelltexte über `prop=revisions` auf Lizenzbausteine geprüft. Sechs Baustellen mit BY-SA 4.0 im Kurzfeld enthalten zusätzlich `cc-zero`. Je eine als Public domain bezeichnete Seite beider Themen enthält ebenfalls `cc-zero`. Beim letzten Baustellentreffer aus dem BY-4.0-Filter wurde unter den geprüften Bausteinen nur BY-SA 4.0 gefunden. Die Reichweite der Bausteine für das jeweilige Original ist offen. Die neun Fälle separat halten. Weder 597 noch 605 ist eine Zahl zugelassener Gruppen.

**Zusätzliche Wohnungsquellen.** Sechs ergänzende Suchlisten mit CC0 bzw. BY 4.0 und Ausschluss von Q5 am 20./21.12. nach Wiederholung überlasteter Aufrufe vollständig, jeweils null Treffer. Abfragen und Zeiten im Beleg. Daneben am 21.12. direkte Dateimitglieder von sechs Commons-Kategorien über `list=categorymembers` geprüft. 78 Einträge, 77 verschiedene Seiten, eine im bisherigen Bestand. Unter 76 neuen Seiten haben vier CC0 und eine CC BY 4.0 im Kurzfeld. Bei diesen fünf stimmen die strukturierten P275-Angaben überein. Kein Q5-Eintrag, drei Dateien ohne P180-Angabe. Drei JPEG und zwei PNG, alle aus [Home improvement](https://commons.wikimedia.org/wiki/Category:Home_improvement). Fünf verschiedene gemeldete Datei-Hashes ohne Überschneidung mit den bisherigen 794. Weder Wohnbezug noch Fotografie oder Personenfreiheit belegt. Selbst mit allen fünf käme der direkte Bestand samt Zusatzsuchen höchstens auf 196 Seiten. Keine Aufwertung zu Positivgruppen.

## Reproduktion und Übergabe

Im Verzeichnis `research/a140/abgleich` mit Python 3.12. Die sieben CSV und deren Prüfsummen sind im Ausgangsbericht verlinkt. Der private Commons-Export enthält `lists` je Abfrageschlüssel als Array ganzzahliger Seiten-IDs und `files` je dezimaler ID als Imageinfo-Liste mit genau einem Eintrag. Benötigt werden `sha1` und `extmetadata` mit Artist, DateTimeOriginal, LicenseShortName und LicenseUrl, soweit vorhanden. Der Prüfer ist an die Q5-leeren Ausgangslisten gebunden. Die Nachprüfung von Vorlagen und zusätzlichen Kategorien ist getrennt dokumentiert. Keine Rohdaten in Git.

```bash
python3 -BI -m unittest discover -s .
python3 -B dish_audit.py "$OI"
python3 -B commons_metadata.py ../../../handoffs/belege/chatgpt-20261220-A139-METADATEN.json "$EXPORT"
```

20/20 Tests hier und 11/11 am r6-Stand bestanden. Die bisherige Gerichte-Ausgabe bleibt abgesehen vom neuen Feld `separation` gleich. Die lokale Pandas-Gegenrechnung bestätigt Warnüberschneidung, verbleibende Mengen und Profilaufteilung. Separater Mengenabgleich bestätigt die Commons-Zahlen. Gegenprüfung durch Claude und Integration offen.

**Nächster Schritt.** Zuerst Quellen mit vielen unterschiedlichen Wohnprojekten und dokumentierter Auswahl erschließen. Für einen prüfbaren Datenschnitt müssen Herkunft über alle Themen, Serien, Dubletten, unabhängige Personenfilter, Lizenzen und Zeitbelege geklärt sein. Der Befund ändert die Datenplanung. Es folgt daraus keine Änderung an App, Build oder Lader.
