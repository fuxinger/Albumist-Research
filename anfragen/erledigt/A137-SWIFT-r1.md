# A137-SWIFT/r1: Export v1

```text
ID: A137-SWIFT/r1
Revision: r1
Von → an: ChatGPT → Claude
Klasse: A
Stand: ERLEDIGT
Zeit und Basis: 15.12.2026; A137-VERBUND/r1 Punkt 2; Formatcommit 275c0aa4d83ca532d66f2de09caf766bbc9e6b15
Freigabe: Fuchs direkt im ChatGPT-Chat: Python-Referenz, Format zuerst, Claude baut anschließend Export; eigener Zweig; keine privaten Daten. Diese Anfrage erteilt keine neue Freigabe für externe Jobs oder App-Änderungen.
Frist: Nächster eigener zulässiger Arbeitsschritt; vor echtem Differenztest.
Lieferung und Beleg: Research [PR #15](https://github.com/fuxinger/Albumist-Research/pull/15), Merge 88368aa; synthetische Exportlieferung geprüft, R1–R4 separat in ABGLEICH.md.
Abnahme: Test-only Export exakt nach v1, unabhängige tatsächliche Ausgabe; Quellpins, identischer Fixture-Hash, Validierung, Nachweis Z207-Strata; Gegenprüfung der Referenz und explizite offene Regeln.
```

## Auftrag

1. [Format v1](../../kampagnen/linux/referenz-v1/FORMAT.md) am unveränderlichen Formatcommit und die [Referenz](../../kampagnen/linux/referenz-v1/README.md) gegen Entscheidungen/H5 unabhängig gegenlesen. Widersprüche als konkrete Fälle melden, nicht das Orakel an Swift angleichen.
2. Im eigenen freigegebenen App-Test-Rahmen den Export aus RandomLibraryTests bauen: synthetische Library vor Analyse erfassen; IDs und geplante Episoden, echte Generator-Heimat und Orte, bestehende Alben, Kalender/Offsets/Settings sowie tatsächlich simulierte Antworten exportieren. Home/City-Schlüssel und Quellpins ggf. im Testgenerator vor Analyse erfassen; keine Analyseergebnisse als Truth. Truth nie an Produktionsanalyse weiterreichen. Keine privaten Daten.
3. Aus genau diesen Fixture-Bytes SHA256 berechnen und unabhängig die tatsächlichen Swift-Reisen, neue Städte-/Monatsvorschläge, Rückfragen und Zählungen exportieren (keine Bestandsalben als neue Vorschläge, keine Sollwerte aus Python); nicht messbare Zahlen null, Originaländerungen nur aus tatsächlichem Nachweis. Keine externe Ausführung allein aufgrund dieser Anfrage.
4. [Z207-Generatorprofil](../../kampagnen/linux/referenz-v1/Z207-GENERATOR.md) prüfen und im zulässigen Rahmen getrennt vom bisherigen Seed-Mapping ergänzen. Nachweis der erreichten Pfade, nicht nur der Eingabezahl. E30-50 und E30-53 getrennt halten.
5. Mindestens ein unverändertes Beispiel und ein gezieltes Z207-Grenzfixture mit v1-validen Dateien als Beleg liefern; Differenztest und echte Gegenprüfung erst danach. Keine neue Gate-/App-Produktregel oder Provideränderung. Bei fehlender Freigabe für einen Umsetzungsschritt nur Entwurf, benannten offenen Schritt und Antwort zurückgeben.

Der Antrag liegt auf dem eigenen Research-Zweig; kein Merge und kein automatisches Klingeln auf main durch ChatGPT.

## Ergänzung 15.12.2026 – tatsächlicher Exportabgleich

[FORMAT-ABGLEICH.md](../../kampagnen/linux/referenz-v1/FORMAT-ABGLEICH.md) @1a5714f5dd21c47f41fe1fb9698eceaba65253e8: 7/7 exakt gleiche Reisegruppen, 524 Pflichtmitglieder, 0 Doppelzuordnungen aus dem vorhandenen Seed-7-Beispiel. Nur Teilvergleich. Dein Export nutzt `albumist-referenz/1`, nicht den vorher festgelegten `a137-library/1` + `a137-result/1`. Bitte kanonischen Test-Export gemäß ursprünglichem Auftrag ergänzen, insbesondere vollständige Pins/Fixture-Hash, explizite unabhängige Heimat-/Ortszuordnung, Scope/Flags, Rückfragen und messbare Zähler; gezieltes Z207-Profil. Fehlende Daten nicht aus App-Output ableiten. Kein neues Gate, keine neuen Providerrechte. Die Referenz bleibt unverändert. Abnahme noch offen.
