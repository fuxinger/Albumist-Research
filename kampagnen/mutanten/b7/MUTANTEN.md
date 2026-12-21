# B7: Mutanten für fünf Bereiche (A148, Fable-Testplan)

Blind entworfen (nur `Sources/AlbumistCore`, `Sources/AlbumistEngine`, `docs/` gelesen; nichts unter `Tests/` oder `App/`), Stand `main` 0135cf0, 17.12.2026. Maschinenlesbar: `mutanten.py` (`MUTANTS`, dazu `RESERVE`). Nicht gebaut; „Kompiliert sicher?“ ist eine Einschätzung aus dem Lesen (keine neuen Bezeichner, keine unbenutzten Werte, gleiche Typen).

Verteilung: anlegen 6, rückgängig 5, Kauf 7, Ortszeit 6, Abgleich 6 (30). Reihenfolge je Bereich: Fotos und Geld zuerst.

## Mutanten

| ID | Bereich | Datei:Zeile | Fehler | Woran der Nutzer es merkt | Kompiliert sicher? |
|---|---|---|---|---|---|
| B7-01 | anlegen | `ChangeExecutor.swift:655` | Bedingung „Album von Albumist angelegt?“ vergessen | Fotos, die schon vor dem Hinzufuegen in einem Album des Nutzers lagen, werden als von Albumist hinzugefuegt vermerkt; Rueckgaengig nimmt sie dem Nutzer aus seinem eigenen Album. | ja |
| B7-02 | anlegen | `ChangeExecutor.swift:657` | Nachprüfung gelockert: „ein Foto kam an“ statt „alle“ | Ein Hinzufuegen, bei dem nur ein Teil der Fotos ankam, gilt als erledigt; das Album bleibt unvollstaendig und wird nie nachgeholt (unklarer Schritt gilt als erledigt). | ja |
| B7-03 | anlegen | `OrganizationPlanner.swift:99` | Bedingung `!isIgnored` vergessen | Fotos, die der Nutzer ignorieren liess, kommen trotzdem in neue und ergaenzte Alben. | ja |
| B7-04 | anlegen | `OrganizationPlanner.swift:287` | Name nur auf einer Seite vereinheitlicht (`normalized`) | Ein vorhandenes Album gleichen Namens im selben Ordner wird nicht erkannt (Name nur auf einer Seite vereinheitlicht): Albumist legt ein zweites Album mit demselben Namen an. | ja |
| B7-05 | anlegen | `OrganizationPlanner.swift:276` | Vergleich des Elternordners vergessen | Ein Ordner gleichen Namens an anderer Stelle (z. B. ein Unterordner des Nutzers) wird wiederverwendet: neue Alben landen im falschen Ordner. | ja |
| B7-06 | anlegen | `ChangeExecutor.swift:593` | Nachprüfung des Ordners (`parentID == parent`) vergessen | Ein Album, das Fotos im falschen Ordner angelegt hat, gilt als richtig angelegt (unklarer Schritt gilt als erledigt): Album bleibt am falschen Ort. | ja |
| B7-07 | rueckgaengig | `ChangeExecutor.swift:759` | Bedingung vertauscht (`!` fehlt) | Rueckgaengig loescht ein Album, in das der Nutzer inzwischen eigene Fotos gelegt hat, und laesst dafuer Alben stehen, die nur Albumists Fotos enthalten. | ja |
| B7-08 | rueckgaengig | `ChangeExecutor.swift:769` | falscher Filter: nur Unterordner statt aller Inhalte geprüft | Rueckgaengig loescht einen Ordner von Albumist, obwohl der Nutzer ein eigenes Album hineingelegt hat; dessen Album geht mit verloren. | ja |
| B7-09 | rueckgaengig | `ChangeExecutor.swift:1007` | Bedingung `adoptedKeys` vergessen | Ein nach einer Unterbrechung nur am Namen gefundenes Album (vielleicht das des Nutzers) gilt als von Albumist angelegt; Rueckgaengig loescht es. | ja |
| B7-10 | rueckgaengig | `ChangeExecutor.swift:1011` | falscher Rückgabewert für `.failed` | Ein Album, das Albumist angelegt hat, dessen Nachpruefung aber scheiterte, zaehlt nicht als eigenes; Rueckgaengig laesst es samt Fotos in Fotos stehen. | ja |
| B7-11 | rueckgaengig | `UndoRemainder.swift:68` | Bedingung vertauscht (`!` fehlt) | Nach Rueckgaengig nennt die App die Fotos, die in einem Album des Nutzers bleiben, nicht mehr (und nennt stattdessen Albumists eigene Alben). | ja |
| B7-12 | kauf | `PurchaseRules.swift:109` | `!isRevoked` vergessen | Ein erstatteter (zurueckgegebener) Kauf schaltet die App weiter frei. | ja |
| B7-13 | kauf | `PurchaseRules.swift:102` | `&&` statt `\|\|` | Kauf wiederherstellen auf einem neuen Geraet schaltet nicht frei: ein Kauf in Apples Liste zaehlt nur, wenn die App ihn in diesem Lauf selbst gesehen hat. | ja |
| B7-14 | kauf | `PurchaseRules.swift:66` | falsches Feld geleert (`unlocking` statt `revoked`) | Kauf wiederherstellen vergisst die gesehenen Erstattungen nicht (leert das falsche Feld): eine von Apple zurueckgenommene Erstattung schaltet nicht wieder frei, und ein eben gemachter Kauf kann wieder sperren. | ja |
| B7-15 | kauf | `FreeAlbumLedger.swift:64` | Summand `albums.count` vergessen | Pro Album gezaehlte Gratis-Alben (Zaehlung seit Version 2) zaehlen nicht mit: unbegrenzt viele Gratis-Alben. | ja |
| B7-16 | kauf | `FreeAlbumLedger.swift:150` | falscher Fall (`.runs` statt `.waitForPurchase`) | Solange der Kauf noch nicht gelesen ist, laeuft ein Plan ueber die Gratis-Grenze hinaus statt zu warten: Alben ohne Kauf. | ja |
| B7-17 | kauf | `FreeFilms.swift:129` | um eins daneben (`>=` statt `>`) | Ein vierter (und jeder weitere) Film laeuft gratis: die Grenze von drei freien Filmen greift nicht (um eins daneben). | ja |
| B7-18 | kauf | `FreeFilms.swift:265` | falsche Liste (`slots` statt `other.slots`) | Beim Zusammenfuehren mit der Kopie (Schluesselbund) werden deren verbrauchte Filme ignoriert: nach Neuinstallation wieder drei freie Filme. | ja |
| B7-19 | ortszeit | `LocalTime.swift:60` | falsche Rundung (`.towardZero` statt `.down`) | Fotos vor dem 1.1.2001 landen einen Tag zu spaet (Abrunden zur Null statt nach unten): falscher Tag, falsche Reisetage. | ja |
| B7-20 | ortszeit | `LocalTime.swift:68` | Umrechnung in Ortszeit vergessen | Tage zwischen zwei Fotos werden in UTC statt in Ortszeit gezaehlt: ueber Mitternacht Ortszeit (z. B. USA, Japan) falsche Tageszahl. | ja |
| B7-21 | ortszeit | `LocalTime.swift:91` | Bedingung vertauscht (`!` zu viel), Cache-Schlüssel ohne Ort | In Laendern mit mehreren Zeitzonen (USA, Australien) bekommt jedes Foto die Zeitzone des ersten Fotos dieses Landes (Bedingung vertauscht): falscher Tag. | ja |
| B7-22 | ortszeit | `LocalTime.swift:111` | Fall `.userAssigned` vergessen | Fotos, deren Ort der Nutzer selbst gesetzt hat, bekommen keine Ortszeit, sondern die Heimatzeit: falscher Tag um Mitternacht. | ja |
| B7-23 | ortszeit | `CountryTimeZones.swift:44` | falscher Standardwert (`first.zone` statt `nil`) | Fotos ohne Standort in Laendern mit mehreren Zeitzonen bekommen die erste Zeitzone der Liste statt gar keiner (falscher Standardwert): falscher Tag. | ja |
| B7-24 | ortszeit | `LocalTime.swift:38` | UTC-Abstand von heute statt vom Aufnahmezeitpunkt | Ortszeit mit dem heutigen statt dem damaligen Abstand zu UTC: Fotos aus der Sommerzeit (im Winter geprueft, oder umgekehrt) um eine Stunde verschoben, um Mitternacht falscher Tag. | ja |
| B7-25 | abgleich | `AlbumMatcher.swift:667` | Bedingung `isCertain` vergessen | Ein unsicherer Treffer gilt als ergaenzbar statt moeglicherweise passend: Albumist legt ohne Rueckfrage Fotos in ein fremdes Album des Nutzers. | ja |
| B7-26 | abgleich | `AlbumMatcher.swift:469` | falsches Feld (`coverage` statt `purity`) | Abdeckung statt Reinheit geprueft (falsches Feld): ein breites Nutzer-Album (z. B. alle Fotos eines Jahres) gilt als Teil des Vorschlags und wird ergaenzt. | ja |
| B7-27 | abgleich | `AlbumMatcher.swift:98` | falscher Standardwert (0.9 statt 0.98) | Schwelle fuer vollstaendig zu niedrig: einem Album fehlen bis zu 10 % der Fotos und es heisst trotzdem schon vollstaendig; die fehlenden Fotos kommen nie hinein. | ja |
| B7-28 | abgleich | `AlbumMatcher.swift:644` | Vergleich umgedreht (`>` statt `<`) | Vergleich umgedreht: bei zwei fast gleich guten Alben waehlt Albumist selbst eines (und ergaenzt es) statt mehrere passende Alben zu melden. | ja |
| B7-29 | abgleich | `AlbumMatcher.swift:610` | Reihenfolge der Ersatzwerte vertauscht | Ein nicht bearbeitbares Album (z. B. intelligentes oder geteiltes) verdraengt ein passendes bearbeitbares: Status nicht bearbeitbar statt ergaenzbar. | ja |
| B7-30 | abgleich | `AlbumMatcher.swift:521` | Bedingung `isRejectedMatch` vergessen | Ein Album, das der Nutzer fuer diesen Vorschlag abgelehnt hat, wird trotzdem wieder als sein Album genommen und ergaenzt. | ja |

## Reserve (gleich geprüft, nicht Teil der 30)

| ID | Bereich | Datei:Zeile | Fehler | Woran der Nutzer es merkt | Kompiliert sicher? |
|---|---|---|---|---|---|
| B7-R01 | kauf | `FreeAlbumLedger.swift:105` | Bedingung vertauscht (`!` zu viel) | Vorgemerkte Gratis-Alben laufender Plaene werden nicht beruecksichtigt (Bedingung vertauscht): zwei Plaene zugleich ergeben mehr Gratis-Alben als erlaubt. | ja |
| B7-R02 | kauf | `FreeFilms.swift:219` | Fall `device == nil` vergessen | Freie Filme ohne Geraete-Vermerk (aeltere oder uebernommene Zaehlung) zaehlen auf dem Geraet nicht: wieder drei freie Filme. | ja |
| B7-R03 | ortszeit | `LocalTime.swift:139` | Reihenfolge der Ersatzwerte vertauscht | Ein Foto mit eigener Ortszeit (GPS) bekommt die Zeitzone des Reiseziels; bei Reisen ueber mehrere Zeitzonen oder die Datumsgrenze falscher Tag. (Vorsicht: wohl fast gleichwertig, wirkt nur bei Reise-Fotos ohne GPS mit selbst gesetztem Ort.) | ja |
| B7-R04 | abgleich | `AlbumMatcher.swift:599` | `\|\|` statt `&&` | Und statt Oder: ein Album, das nur einen Teil der Fotos enthaelt, heisst schon vollstaendig; die fehlenden Fotos werden nicht ergaenzt. | ja |

## Hinweise zur Messung

- B7-24 (Sommerzeit) hängt vom Datum des Laufs ab: Er fällt nur auf, wenn Tests Fotos aus Sommer- *und* Winterzeit nahe Mitternacht haben (dann in jeder Jahreszeit). Überlebt er, ist das eine Testlücke, kein gleichwertiger Mutant.
- B7-19 wirkt nur auf Fotos vor dem 1.1.2001 (negativer Abstand zum Bezugsdatum); B7-27 nur bei einer Abdeckung zwischen 90 und 98 %; B7-01 nur bei einem fortgesetzten Lauf (P2-07) in einem Album des Nutzers; B7-06 nur, wenn die Mediathek ein Album an anderer Stelle anlegt.
- B7-R03 (vorher Kandidat für Ortszeit) wurde ersetzt, weil er fast gleichwertig ist: `places` und `trips` überschneiden sich nur bei Reise-Fotos ohne GPS mit selbst gesetztem Ort.
- Offen für den Strang: bauen (`swift build`), je Mutant die Linux-Kerntests laufen lassen, gefangen/überlebt zählen; ein Mutant, der nicht baut, wird durch einen aus der Reserve ersetzt.

## Prüfung (`python3 -I`, Datei existiert, `old` genau einmal, `new` != `old`, IDs eindeutig, neue Zeilen höchstens 160 Zeichen)

```
== MUTANTS: 30
B7-01 anlegen       ChangeExecutor.swift:655 vorkommen=1 OK
B7-02 anlegen       ChangeExecutor.swift:657 vorkommen=1 OK
B7-03 anlegen       OrganizationPlanner.swift:99 vorkommen=1 OK
B7-04 anlegen       OrganizationPlanner.swift:287 vorkommen=1 OK
B7-05 anlegen       OrganizationPlanner.swift:276 vorkommen=1 OK
B7-06 anlegen       ChangeExecutor.swift:593 vorkommen=1 OK
B7-07 rueckgaengig  ChangeExecutor.swift:759 vorkommen=1 OK
B7-08 rueckgaengig  ChangeExecutor.swift:769 vorkommen=1 OK
B7-09 rueckgaengig  ChangeExecutor.swift:1007 vorkommen=1 OK
B7-10 rueckgaengig  ChangeExecutor.swift:1011 vorkommen=1 OK
B7-11 rueckgaengig  UndoRemainder.swift:68 vorkommen=1 OK
B7-12 kauf          PurchaseRules.swift:109 vorkommen=1 OK
B7-13 kauf          PurchaseRules.swift:102 vorkommen=1 OK
B7-14 kauf          PurchaseRules.swift:66 vorkommen=1 OK
B7-15 kauf          FreeAlbumLedger.swift:64 vorkommen=1 OK
B7-16 kauf          FreeAlbumLedger.swift:150 vorkommen=1 OK
B7-17 kauf          FreeFilms.swift:129 vorkommen=1 OK
B7-18 kauf          FreeFilms.swift:265 vorkommen=1 OK
B7-19 ortszeit      LocalTime.swift:60 vorkommen=1 OK
B7-20 ortszeit      LocalTime.swift:68 vorkommen=1 OK
B7-21 ortszeit      LocalTime.swift:91 vorkommen=1 OK
B7-22 ortszeit      LocalTime.swift:111 vorkommen=1 OK
B7-23 ortszeit      CountryTimeZones.swift:44 vorkommen=1 OK
B7-24 ortszeit      LocalTime.swift:38 vorkommen=1 OK
B7-25 abgleich      AlbumMatcher.swift:667 vorkommen=1 OK
B7-26 abgleich      AlbumMatcher.swift:469 vorkommen=1 OK
B7-27 abgleich      AlbumMatcher.swift:98 vorkommen=1 OK
B7-28 abgleich      AlbumMatcher.swift:644 vorkommen=1 OK
B7-29 abgleich      AlbumMatcher.swift:610 vorkommen=1 OK
B7-30 abgleich      AlbumMatcher.swift:521 vorkommen=1 OK
Bereiche: {'anlegen': 6, 'rueckgaengig': 5, 'kauf': 7, 'ortszeit': 6, 'abgleich': 6}
== RESERVE: 4
B7-R01 kauf          FreeAlbumLedger.swift:105 vorkommen=1 OK
B7-R02 kauf          FreeFilms.swift:219 vorkommen=1 OK
B7-R03 ortszeit      LocalTime.swift:139 vorkommen=1 OK
B7-R04 abgleich      AlbumMatcher.swift:599 vorkommen=1 OK
Bereiche: {'kauf': 2, 'ortszeit': 1, 'abgleich': 1}
IDs eindeutig ueber beide Listen: True
ALLE OK
```
