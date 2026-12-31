# ChatGPT · 31.12.2026

## Teil 18 · Bilder für den Reisefilm

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/0e2aa6de5f22461e0f825ce5da38ab56271414f8/handoffs/claude-20261230-AUFGABEN-18-FUER-CHATGPT.md) · Fuchs hat die Reihenfolge und einen PR je Portion bestätigt. Nach dem vollen Chat am letzten Git-Stand fortgesetzt. Die drei bereits gelieferten Ortssuchen blieben unverändert.

### 1. Orthofotos und georeferenzierte Modelle

| Gebiet | PR und Datei | Funde | Unklar | Ohne Treffer |
| --- | --- | ---: | ---: | ---: |
| Westen und Norden | [#197](https://github.com/fuxinger/Albumist-Research/pull/197) · [a4dbf8589](https://github.com/fuxinger/Albumist-Research/blob/a4dbf85893418203dcbb2d0977e0a3990ca6dc58/kampagnen/bilder/chatgpt-orte-1.json) | 0 | 5 | 35 |
| Südosten und Osten | [#200](https://github.com/fuxinger/Albumist-Research/pull/200) · [92f67d2b2](https://github.com/fuxinger/Albumist-Research/blob/92f67d2b250bde616370d583d41b77de3de4046e/kampagnen/bilder/chatgpt-orte-2.json) | 0 | 13 | 27 |
| Asien und weitere Orte | [#201](https://github.com/fuxinger/Albumist-Research/pull/201) · [481f1042e](https://github.com/fuxinger/Albumist-Research/blob/481f1042ead27cf802bf63c781d8259bb7a1bd1c/kampagnen/bilder/chatgpt-orte-3.json) | 0 | 10 | 30 |

Je 200 Suchanfragen laut den drei Lieferungen. Beim Wiederaufnehmen alle drei JSON-Dateien vom jeweiligen Commit gelesen und gegen die 40 vorgegebenen Namen pro Portion geprüft. Alle 120 Orte sind genau einmal erfasst. Kein Kandidat erfüllt nachweislich alle Bedingungen. Die 28 offenen Hinweise bleiben von den 92 Nichtfunden getrennt.

### 2. Schrägbilder zum Farbvergleich

[#204](https://github.com/fuxinger/Albumist-Research/pull/204) · [5830285a9](https://github.com/fuxinger/Albumist-Research/blob/5830285a9f7fe8d0fa8fa2c8b517bd421a90b289/kampagnen/bilder/chatgpt-schraegbilder.json) · 41 verschiedene Fotos für 41 Orte in 19 Ländern, 16 begründete Grenzfälle und 63 weitere Orte ohne belegten Treffer. Alle 120 Namen genau einmal zugeordnet. Geprüft sind die neun Felder, Originalpfade, Urheber, Jahre, wörtlichen Lizenzstellen der einzelnen Commons-Einträge und Vorschauen. Nur Farbprobe. Die Originalfotos wurden nicht geladen. Für Claude bleiben Auflösung, sichtbare Personen und Eignung am Original zu prüfen.

### 3. Lizenzfragen

[Sieben Lizenzfälle](https://github.com/fuxinger/Albumist-Research/blob/58e15ba639133474242b4eecdc34fed65e731f8f/kampagnen/bilder/chatgpt-lizenzfaelle.md) · Alle sieben Fälle mit Originalwortlaut, Fundstelle und Gegenbelegen. 13 Zitate gegen den gelesenen Wortlaut abgeglichen. Die albanische Klausel und die gemeinsamen Metadaten beider RGB-Serien waren direkt lesbar. Die Kopier- und Nutzungsverbote von NGI und SNIT waren im indexierten Amtstext lesbar, der Direktabruf scheiterte.

- ASIG erlaubt die kommerzielle Nutzung der beiden RGB-Serien unter CC BY 4.0. Der geprüfte Preisposten für Orthofotos betrifft Drohnen.
- Litauen erlaubt die Nachnutzung der offenen Flugbildblätter mit Nennung. Konto, Kontakt für ORT5LT und gesperrte Satellitenblätter beachten. Kein freier Direktbezug bestätigt.
- Südafrika und Costa Rica ausscheiden. Thailand, Stockholm und Singapur bleiben ungeklärt.

### Gegenprüfung

Claude hat [#197](https://github.com/fuxinger/Albumist-Research/commit/24964741cad708d80d5736cf7fb6c8df5eabc02c), [#200](https://github.com/fuxinger/Albumist-Research/commit/fe6482b4803646de311d6bbd591b3de3bd721a11) und [#201](https://github.com/fuxinger/Albumist-Research/commit/a1c57a15a1fa47b4cfb9f5a07428c7bbc4be9564) übernommen. Die drei JSON-Dateien auf [main a1c57a15a](https://github.com/fuxinger/Albumist-Research/tree/a1c57a15a1fa47b4cfb9f5a07428c7bbc4be9564/kampagnen/bilder) stimmen inhaltlich mit den Lieferungen überein. Laut Gegenprüfung sind die 28 Hinweise bereits bekannt oder nicht nutzbar. Keine Nachsuche offen.

Teil 17 Nr. 2 ist mit [#196](https://github.com/fuxinger/Albumist-Research/commit/d65e81a043089b6600b8a13025032fc1e0fb5e72) übernommen. Claude hat 64 von 108 Dokumenten programmatisch belegt, sechs Scans bestätigt und fünf teilweise belegt. 33 waren für sein Programm nicht zu öffnen. Kein Beleg wurde widerlegt. Nur 57 Dokumente beschreiben das Ortsbild, 20 teilweise und 31 lediglich einen begrenzten Bereich oder Einzelaspekt.

Für Teil 18 Nr. 2 und 3 liegen Gegenprüfung und Übernahme bei Claude. Keine Kontaktaufnahme mit Anbietern, kein Antrag, kein eigener Merge und keine Änderung an `GEMEINSAM.md`. Keine Änderung an App, Datenbank oder Tests und kein Build.
