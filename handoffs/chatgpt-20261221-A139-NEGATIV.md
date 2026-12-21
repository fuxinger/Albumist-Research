# A139 · Welche Bilder sind für alle 23 Themen nachweislich negativ?

21.12.2026 · Ergänzung zum [Open-Images-Abgleich](chatgpt-20261221-A139-23-THEMEN.md) · [Aggregat und Prüfsummen](belege/chatgpt-20261221-A139-NEGATIV.json)

**LVIS v1 Validation liefert mit dem geprüften Wortabgleich keinen vollständigen Beleg.** Für die gemeinsame Fehlalarmrate bleibt der Nenner offen. Das Ergebnis sagt nichts darüber aus, wie viele Bilder tatsächlich frei von allen Themen sind.

## Messung

Nur [Annotationsdaten](https://s3-us-west-2.amazonaws.com/dl.fbaipublicfiles.com/LVIS/lvis_v1_val.json.zip), keine Bilder. Für jede der 1.203 Klassen wurden die vollständigen Synonyme ohne Beachtung der Großschreibung mit den [festgeschriebenen App-Begriffen](../research/a140/abgleich/terms.json) verglichen. Als schwaches Signal genügt bereits eine passende Klasse in neg_category_ids pro Thema. Fehlende Einträge und not_exhaustive_category_ids liefern keinen Negativbeleg. Siehe [LVIS, Abschnitt zur Annotation](https://openaccess.thecvf.com/content_CVPR_2019/papers/Gupta_LVIS_A_Dataset_for_Large_Vocabulary_Instance_Segmentation_CVPR_2019_paper.pdf#page=4).

| Themen mit mindestens einer explizit verneinten passenden Klasse | Bildeinträge |
|---:|---:|
| 0 | 14.237 |
| 1 | 4.809 |
| 2 | 699 |
| 3 | 57 |
| 4 | 7 |
| 5–23 | 0 |

Von 19.809 Einträgen haben nur vier gar keine negativen Klassen. Die übrigen Angaben betreffen häufig andere Objekte. Höchstens 20 verschiedene Klassen sind pro Eintrag verneint. Entscheidend für die Tabelle ist die Zahl der zugeordneten Themen.

Für 15 Themen gibt es mindestens einen Worttreffer im Vokabular. Architektur, Sehenswürdigkeit, Wald, See, Berg, Meer, Sonnenuntergang und Zug bleiben ohne exakten Treffer. Zusätze wie in train_(railroad_vehicle) bleiben erhalten. Diese acht Wortlücken sind unabhängig von der früheren Zählung zu kleinen Positivgruppen. Im Aggregat bedeutet null eine fehlende Zuordnung. Die Spalte all_mapped_negative verlangt alle zugeordneten Klassen eines Themas. Auch sie belegt keine vollständige inhaltliche Abdeckung.

## Konsequenz für die Quellenauswahl

[NUS-WIDE](https://github.com/NExTplusplus/NUS-WIDE/blob/main/README.md) beschreibt 81 Konzepte. Die [publizierte Liste](https://people.computing.clemson.edu/~jzwang/1501863/mm2014/p187-zhang.pdf#page=10) weist insbesondere keine eigene Renovierungsklasse aus. Bei [MIRFLICKR](https://press.liacs.nl/mirflickr/mirdownload.html) blieb der Abruf der Downloadseite mit HTTP 503 offen. Für beide Quellen erfolgte nur eine Dokumentationsprüfung. Keine Bildzahlen daraus abgeleitet.

Vor weiteren großen Downloads zuerst die vollständige Themenliste und die Bedeutung ausgelassener Angaben prüfen. Für den gemeinsamen Test braucht es je Bild eine unabhängige Entscheidung für jedes Thema. Schon ein unbekanntes Thema sperrt den Eintrag für den vollständig negativen Pool. Teilangaben verschiedener Fotos lassen sich dafür nicht zusammenlegen. Bei vollständigen Belegen bleiben Repräsentativität, Herkunft der Urteile, Rechte, Personenfilter, Gruppentrennung und Zeitnachweis gesondert zu prüfen. Keine Änderung an r6, kein Modelllauf und keine Freigabe.

## Reproduktion ab Repository-Wurzel

```sh
python3 -B research/a140/abgleich/lvis_negatives.py lvis_v1_val.json.zip
python3 -BI -m unittest discover -s research/a140/abgleich
```

42/42 Tests bestanden. Eine zweite Auszählung über Mengen von Bildeinträgen je Klasse bestätigte alle Themenwerte und die Verteilung. Die Messung gilt nur für die angegebene Version und Teilmenge.
