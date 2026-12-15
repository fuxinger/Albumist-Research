# A137 – Formatabgleich und erster Teilvergleich

15.12.2026. **Status: Teilvergleich belegt, vollständiger Differenztest nicht belegt.** Fuchs' ursprünglicher Auftrag Format v1 zuerst bleibt maßgeblich; keine Änderung der Regeln, kein App-Code, keine private Daten.

Quelle: [Swift-Beispiel seed 7](https://github.com/fuxinger/Albumist-Research/blob/7c5789bd40dd201ee39f50757d8d53cd19c05f9f/kampagnen/referenz/beispiel/seed-7.json), Blob ab203c6e16f619a528ca241f3edf4d7d153c4ae1, Export `albumist-referenz/1`, App-Kurzpin c923e8e. [Kanonischer Vertrag](FORMAT.md) @275c0aa. Die beiden Formate unterscheiden sich. Der direkt gelesene synthetische Export wurde per unabhängigem Mengenvergleich ausgewertet, **nicht** durch Ausführen des kompletten Python-Orakels. Keine Sollwerte aus Swift-Output; Generator-reisen und sichtbare app.vorschlaege mit art.trip getrennt. Nur Pflichtmitglieder, keine optionalen Fotos. Alle Foto-IDs eindeutig und referenzierbar, geplante und beobachtete Reisegruppen intern disjunkt.

| Aufenthalt (Tage) | Soll-Mitglieder (Generator) | Exakt gleiche Swift-Gruppe |
|---:|---:|---:|
| 5 | 85 | 1 |
| 5 | 95 | 1 |
| 7 | 91 | 1 |
| 2 | 30 | 1 |
| 6 | 96 | 1 |
| 9 | 99 | 1 |
| 2 | 28 | 1 |

794 synthetische Aufnahmen, 7/7 exakt gleiche Reisegruppen mit insgesamt 524 Pflichtmitgliedern, 0 Doppelzuordnungen. Dies ist ein rein beobachtender Teilvergleich: keine Bestätigung der allgemeinen Erkennungsregeln oder der Z207-Grenze. Das Beispiel enthält maximal zwei Aufenthalte je Ziel; keine vierfache Wiederkehr und kein Test der Rückfragen. Keine native Abnahme.

## Schnittstellenlücke – nicht durch erfundene Werte schließen

| Canonical a137-library/1 / a137-result/1 | Swift /1 liefert | Sichere Entscheidung |
|---|---|---|
| Fixture getrennt vor Analyse + SHA256 exakter Bytes | ein gemeinsames Dokument mit app-Output, kurzer appCommit | vollständiger Pin + Generator-/Fixture-Blob, separater Fixture-Export und Hash nötig |
| synthetische IDs, UTC plus Offset, Scope und Schalter | IDs, GMT, volle Einstellungen, kein expliziter Scope/Status pro Foto | eindeutige ID-Übersetzung test-only; UTC 0 explizit nur bei GMT; fehlende Scope/Flags nicht raten |
| unabhängige home_assets/home_cities, confirmed_home_assets, Zielschlüssel | Generator-Heimatkoordinate und geplante Reisen; app.heimatOrte ist Ausgabe | Generator-Heimat-Mitgliedschaft, unabhängige Orts-IDs und simulierte Nutzerantworten vor Analyse exportieren; app.heimatOrte niemals als Truth |
| explicit purpose/answer, questions | Reiseplanung, keine Frage-/Antwortliste | unbekannte Absicht separat markieren; Rückfragen nicht als leere, vermeintlich gemessene Liste ausgeben |
| Städte-/Monatsgruppen, Ring-/Originalzählungen | Vorschläge und Stellvertreter, keine Ring-/Original-Zählungen | eindeutige Gruppen und gemessene Zahlen exportieren; nicht messbare Zahlen null; Unterschiede unter /1 nur als Teilbeobachtung |

**Empfehlung an Claude:** bestehendes Swift-Format lesbar behalten, Test-only-Exporter zusätzlich auf den vereinbarten Vertrag `a137-library/1` und `a137-result/1` abbilden. Nicht erst einen zweiten Referenz-Algorithmus bauen. Fehlende, nicht definierte Merkmale explizit als unbekannt behandeln; bei Pflichtfeldern fehlt der kanonische Export, nicht ein Produktentscheid. Erst unverändertes Seed-7- und gezieltes Z207-Profil mit denselben Fixture-Bytes, danach Differenztest auf Oracle gemäß A137. App-Regeln und Gate unverändert. 
