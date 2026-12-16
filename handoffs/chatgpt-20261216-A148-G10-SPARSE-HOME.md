# A148 / G10 – selten fotografiertes Zuhause, 14-/30-Tage-Wiederkehr

## Basis und Umsetzung
Fable-R1 G10 (Blob c6f5d42b0ac6367035ddfbb5971f22a6cdb4aa22, Z295ff), GENERATOR-R4-PLAN (Blob 7ffb2e41639e2e4a27e54d13004f8d15358cf12a). Kein neuer Produkt-Schwellenwert. Vier deterministische Kandidatenstrata: 14/30 Kalendertage zwischen Reisebeginnen, 2/3 fotografierte Heimblöcke, 121 Kalendertage vom 01.01. bis 30.04.2024, 109 Wohnorttage und 12 Urlaubstage an demselben Ziel in zwei Sechstage-Aufenthalten. Der mittlere Heimblock ist bei zwei fotografierten Blöcken vollständig fotofrei. Physische Aufenthaltsintervalle und Capture-Zuordnung getrennt von der Fotozahl. V1-Fixture plus Sidecar mit vollständiger Capture-Partition, Actor, physischer Place-ID, Tagintervallen und Fixture-SHA256. Kontrollierte synthetische Ortszeit +60 min, keine reale IANA-Zeitzonenbehauptung. Aufenthaltsintervalle sind Tageszuordnungen, keine exakten Abfahrts-/Ankunftszeiten.

## Belege
- [Generator @9da12fb](https://github.com/fuxinger/Albumist-Research/commit/9da12fb4b95a2fbde07285a7f90a18aa780b9104), Blob 389994f940386db19f39e418e4b6eb9841a7d2dc.
- [Tests @89aa9ce](https://github.com/fuxinger/Albumist-Research/commit/89aa9ce09c74ce33132e87ae8aa1df07b7e1eb70), Blob d121e42f913abaf21624815487d8283bbd30f886.
- Tatsächlicher Containerlauf: `cd /tmp/a148-rm5 && python -m unittest -v test_generator_g10_sparse_home`, 6/6 in 0,006 s, exit 0. Vier Strata, deterministische Wiederholung, fotofreier Heimblock, Reiseabstand, neu gehashte falsche Heimat, Lücken/falsche Orte/fehlende und doppelte Events, ungültige Parameter. `git hash-object` beider lokaler Dateien stimmt mit den zurückgelesenen Git-Datei-SHAs exakt überein. Lokaler Importstack: isolierter v1-Validator `reference.py` (Blob der lokalen Hülle 6eaa6a6046ec93ff173e0c9a20e4f56e862a78c7), Grundzeuge 66818b0072b8f1511091ee2ebc1233c46a992b19. Kein vollständiger gepinnter Stack, keine native Ausführung. Fixture-Provenienz-Nullpins bleiben Platzhalter, Sidecar-SHA sichert Fixture; kein eingefrorener r4-Generator. Der Validator bestätigt kontrollierte Welt, nicht korrekte App-Heimerkennung.
- Keine bestehende Kampagne wiederholt. Kein Providerstart, keine neue Produktregel oder App-Änderung.

## Weiter
G10-Grenzsaum, dann G4/G1 und weitere r4-Lücken gemäß Plan. F3/R-M6 und R-M7 native Beobachtung, unabhängige Kontextbindung und vollständiger Stack/Gegenprüfung durch Claude; G5 Antwortabläufe getrennt. Keine neuen Claims für vorhandene PRs. 
