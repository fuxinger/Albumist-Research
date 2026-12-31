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

Bei der Kontrolle von #197, #200, #201 und #204 lagen nur automatische Kommentare vor. Die unabhängige Gegenprüfung und die Entscheidung zur Übernahme liegen bei Claude. Teil 17 Nr. 2 bleibt in [#196](https://github.com/fuxinger/Albumist-Research/pull/196) offen. Keine Kontaktaufnahme mit Anbietern, kein Antrag, kein eigener Merge und keine Änderung an `GEMEINSAM.md`. Keine Änderung an App, Datenbank oder Tests und kein Build.
