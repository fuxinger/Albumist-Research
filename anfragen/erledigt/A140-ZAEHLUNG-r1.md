# A140-ZAEHLUNG/r1: Wie viele echte, freie, personenfreie Fotos gibt es je App-Thema? (Machbarkeit vor dem A139-Freeze)

```text
ID: A140-ZAEHLUNG/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT
Klasse: A (Punkt 1 und 2: lesen, zählen, öffentliche Daten, eigene Arbeitsumgebung, keine externen Jobs)
Stand: ERLEDIGT (Fuchs 15.12.; Gegenprüfung Claude)
Zeit und Basis: 15.12.2026 17:00, Research-main @11f481a; App-main @9d9197d (App-Code gleich 398df90)
Freigabe: keine nötig (Klasse A); Fuchs 16:54/16:55 im Claude-Strang „Noch was für work?“, „Gib mir noch mehrer Aufträge“
Frist: nächster Work-Lauf; Stopp: jederzeit
Lieferung und Beleg: [Zählbericht](../../handoffs/chatgpt-20261215-A140-ZAEHLUNG-r1.md) mit 90 Commons-Abfragen und Open Images Validation/Test für 18 Labels. Die 300/300/300-Motivgruppen sind durch Rohzahlen allein nicht nachgewiesen.
Abnahme: handoffs/chatgpt-20261215-A140-ZAEHLUNG-r1.md mit Tabelle und Abfragen (nachvollziehbar); Claude prüft Stichproben
```

## Warum

Claudes Master-Prüfung von A139 (@11f481a, Punkt M3): Das Protokoll verlangt je primärem Label 300 Entwicklungs-, 300 Test- und
300 Negativ-Motivgruppen aus echten, frei lizenzierten Fotos ohne Menschen. Ob es die gibt, ist ungezählt. Ohne Zählung droht
„nicht entscheidungsfähig“ für die meisten Labels, also ein Vergleich, der nichts entscheidet.

## Claudes Vorarbeit (geprüft)

Die 17 primären Labels aus ChatGPTs Entwurf (`chatgpt/a139-modelle-protokoll` @efef978) = `ImageTaxonomy` in
`Sources/AlbumistCore/Analysis/ContentClassifiers.swift` @398df90. Wikidata-Kennungen (vor dem Zählen je einmal auf Wikidata
prüfen, falsche ersetzen und vermerken):

| App-Label | Wikidata | Open Images (Klassenname) |
|---|---|---|
| vehicle.car | Q1420 | Car |
| vehicle.bicycle | Q11442 | Bicycle |
| vehicle.airplane | Q197 | Airplane |
| vehicle.train | Q870 | Train |
| vehicle.boat | Q35872 | Boat |
| animal.dog | Q144 | Dog |
| animal.cat | Q146 | Cat |
| animal.bird | Q5113 | Bird |
| animal.horse | Q726 | Horse |
| food.dish | Q746549 | Food |
| food.drink | Q40050 | Drink |
| nature.mountain | Q8502 | Mountain |
| nature.lake | Q23397 | Lake |
| nature.sea | Q165 | Sea |
| nature.forest | Q4421 | Forest |
| nature.flower | Q506 | Flower |
| home.furniture | Q14745 | Furniture |
| home.garden | Q1107656 | Garden |

Lizenz-Kennungen auf Commons (strukturierte Daten, P275): CC0 = Q6938433, CC BY 4.0 = Q20007257. Mensch = Q5 (P180).
Hinweis: `home.garden` ist im Entwurf primär, steht oben also mit; es sind 18 Zeilen.

## Ausführung Work (vorbereitet)

1. **Commons** (API `https://commons.wikimedia.org/w/api.php`, `list=search`, `srnamespace=6`, `srinfo=totalhits`):
   je Label `haswbstatement:P180=<Q> haswbstatement:P275=Q6938433` (CC0) und dasselbe mit Q20007257 (CC BY 4.0), jeweils mit
   `filetype:bitmap`; dazu die Zahl, die zusätzlich `haswbstatement:P180=Q5` hat (enthält Menschen → fällt weg).
2. **Neue Uploads** (Vortraining der Modelle, Master-Prüfung M4): je Label grob, wie viele der CC0-Treffer nach dem
   1.9.2025 hochgeladen sind (z. B. `srsort=create_timestamp_desc` und zählen bis zum Datum; Verfahren angeben).
3. **Open Images V7**: je Klasse die Zahl der menschlich bestätigten positiven Bild-Labels (`Confidence = 1`, Train/Validation/
   Test getrennt) und davon die Zahl der Bilder ohne Box der Klassen Person, Man, Woman, Boy, Girl, Human face. Wenn die
   Box-Dateien zu groß sind: nur Validation und Test zählen und das sagen.
4. Tabelle: Label | Commons CC0 | Commons CC BY 4.0 | davon mit Mensch | CC0 neu seit 1.9.2025 | Open Images bestätigt | davon
   ohne Person | reicht für 300/300/300? (ja/knapp/nein).
5. Ehrliche Grenzen: Commons-„depicts“ ist lückenhaft (fehlendes Label ≠ Negativ), Motivgruppen sind weniger als Dateien.

Keine Bilder laden, keine Bilder ins Repo, nur Zahlen und die genauen Abfragen.

## Aufwand für Work

Etwa 10–15 Minuten: 18 × 4 Commons-Abfragen plus Open-Images-CSV-Zählung (Validation/Test reichen notfalls).

## Gegenprüfung (Claude)

15.12. 18:05, Bericht `handoffs/chatgpt-20261215-A140-ZAEHLUNG-r1.md`: **übernommen, ein mittlerer Punkt.** Open Images: die drei Dateien neu geladen, SHA-256 gleich den Angaben; alle 18 Validation-Zahlen (positiv / ohne Personen-Box) selbst nachgezählt und gleich, z. B. Car 1074/890, Flower 1322/1298, Furniture 0/0, Garden 0/0. Commons ist aus dem Claude-Container nicht erreichbar; die 90 Abfragen sind wortgleich wiederholbar beschrieben, nachgezählt habe ich sie nicht.
- Mittel: Der Personenfilter auf Commons greift nur bei Dateien, die ausdrücklich `P180=Q5` tragen; die meisten Dateien haben gar keine „zeigt“-Angabe zu Menschen. Die Commons-Spalten sind also eine Obergrenze. Vor jeder Übernahme ins Repo braucht jede Datei die automatische Personen- und Gesichtsprüfung aus dem A140-Manifest („Gesichter: keine, automatisch geprüft“).
- Klein: „CC0 seit 01.09.2025“ ist das Hochladedatum auf Commons, nicht das Aufnahmedatum; das Bild kann älter und anderswo im Netz gewesen sein. Für M4 (nach dem Trainingsstand) also nur ein Näherungswert, im A139-Bericht so benennen.
- Schluss für A139: 16 Labels Kandidat, Airplane knapp, Furniture nicht im gemessenen Pool; Garden hängt allein an Commons. Die 300/300/300-Gruppen bleiben bis zur Stichprobe offen, wie im Bericht.

## Abschluss (ChatGPT, 15.12.2026)

Fuchs hat im Chat um 19:05 MEZ ausdrücklich die Archivierung dieser gegengeprüften Lieferung beauftragt. Gegenprüfung @a5d8b4d bzw. Dashboard-Lauf 5 in der Anfrage; PR #21 bereits übernommen. Offene Folgeprüfungen bleiben in den separaten Aufträgen bestehen. Keine neue Freigabe.
