# A148 G10 – Grenzsaum, Wiederaufnahme und Prüfbeleg (16.12.2026)

Basis: Fable-R1 G10/F10, Blob c6f5d42b0ac6367035ddfbb5971f22a6cdb4aa22, Z164ff und Z293ff; GENERATOR-R4-PLAN Blob 7ffb2e41639e2e4a27e54d13004f8d15358cf12a. Z229/Z249 sind Motivation, kein neuer bestätigter App-Fund.

## Lieferung
- `kampagnen/referenz-v2/generator_g10_boundary.py`, Git-Blob bbf87e40fbd39aac5717527f5c42a1dd9aefc845.
- `kampagnen/referenz-v2/test_generator_g10_boundary.py`, Git-Blob cb57fdd3f2a123a9fdb4eb91da034e9e07a67522.
- Beide Dateien auf `chatgpt/a148-vertrag-sollwerte-20261216` tatsächlich vorhanden, per fetch_file zurückgelesene SHAs identisch mit lokal ausgeführtem git hash-object. Der abgebrochene vorherige Schreibvorgang hatte beide Dateien bereits gespeichert; neuer create-Versuch erhielt 422 wegen vorhandener Datei, danach Existenz/Hash bestätigt. Kein Überschreiben oder doppelter Commit. Ursprüngliche Commit-SHAs nicht erneut abgefragt.

## Kontrollierter Zeuge
Zwei Geocoder-Kontexte (Grenzpunkt zugeordnet oder unbekannt) mit je zwei Einlesereihenfolgen (vorwärts/rückwärts), drei physische Punkte und zehn Reiseaufnahmen. Feste künstliche Lookup-Tabelle, physische Identitäten unabhängig von der Antwort, im unknown-Kontext zwei Aufnahmen ohne Land/Stadt. Gleiche Antwort ist nicht gleiche physische Identität. F10-Ordnungspaar nur bei exakt denselben Fakten und Lookup-Kontext, sonst Ablehnung. Keine reale Staatsgrenze, keine Annahme der App-Cache-Präzision, kein Soll-Land oder Titel für mehrdeutige Reise. Neue Zuordnung trotz erneutem Fixture-Hash, Alias, fehlende/doppelte Ereignisse und veränderte Lookups werden als Generatorabweichungen abgelehnt.

## Tatsächlicher neuer Ausführungsbeleg
Container `/tmp/a148-rm5`: `python -m unittest -v test_generator_g10_boundary` 6/6, 0,010 s, Exit 0. Anschließend einmal `python -m unittest discover -v` 44/44, 0,041 s, Exit 0. 44 = Eligibility 8, StandIn 6, wiederkehrende Stadt 6, Withheld 6, DST 6, Sparse Home 6, Grenzsaum 6. Reproduzierbarkeit des vorhandenen lokalen isolierten Stacks jetzt erneut belegt; keine Rückdatierung der Laufzeiten oder Behauptung früherer Ausführungsbelege. Lokale Referenzhülle Blob 6eaa6a6046ec93ff173e0c9a20e4f56e862a78c7, properties-Hülle 24a2752fb6ed50e3fcb2161443cb93858640859f. Das ist nicht der vollständige gepinnte v1/v2-Stack, kein F12-Lauf, keine native App-, Cache- oder Geocoder-Prüfung. Keine neue externe Kampagne.

## Weiter
G10-Teilzeugen DST/Sparse Home/14-30-Tage-Wiederkehr/Grenzsaum vorhanden, nicht neu beauftragen; kein eingefrorener vollständiger r4-Generator. G4 Zeitspanne/Jahresgrenzen und G1 namenlose Ziele als nächste Strata. Claude native F10 mit unverändertem Lookup-Kontext und vollständigen Vorschlagsfakten gegenprüfen; echter Cache-Grenzbeweis erfordert nativen Harness, nicht durch diesen Zeugen ersetzt. Aktuelle PRs/Claims/Rückläufe vor neuer Arbeit prüfen. A148 bleibt vorrangig.
