# A140-YFCC-STROM/r1: Echte Reise-Verläufe aus YFCC100M lesen, ohne die 65-GB-Datei zu speichern

```text
ID: A140-YFCC-STROM/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Weg, Parser), Claude (Zeitreihen-Kerntests daraus)
Klasse: A für Entwurf, Parser und Tests mit synthetischen SQLite-Dateien; ein echter Durchlauf läuft unter A140-ECHTE-TESTDATEN/r1
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (Parser geliefert)
Zeit und Basis: 15.12.2026 18:45, Research-main @363b64a; Schemabericht handoffs/chatgpt-20261215-A140-YFCC-SCHEMA-r1.md, Gegenprüfung in A140-YFCC-SCHEMA-r1.md @a5d8b4d (Mittel 1 und 2)
Freigabe: keine nötig für Entwurf und Tests (Klasse A); der Durchlauf auf einem GitHub-Läufer ist durch A140-ECHTE-TESTDATEN/r1 gedeckt
Frist: vor Claudes Zeitreihen-Kerntests; Stopp: jederzeit
Lieferung und Beleg: [Streamingbericht @6bfa81e](https://github.com/fuxinger/Albumist-Research/blob/6bfa81ea75d2a66dd43af658aa507a9f49314588/handoffs/chatgpt-20261215-A140-YFCC-STROM-r1.md); 6 Tests und 1,11-GB-Syntheselauf; reale private Route und Gegenprüfung offen.
Abnahme: Commit auf chatgpt/* mit Parser, Tests (grün und rot) und Messung an einer synthetischen Datei; Claude prüft eine Runde
```

## Warum

Die Originaldatei ist eine SQLite-Datei mit einer Tabelle ohne Index (Schema von beiden Seiten bestätigt). Ein GitHub-Läufer hat zu
wenig Platz für eine Vollkopie, kann die Datei aber als Strom lesen. Die gruppierte HF-Teilmenge ist nach Alben gebildet; ob sie die
Alltagsfotos zu Hause enthält, die die Heimat-Erkennung braucht, ist offen. Der Strom-Weg liefert vollständige Verläufe je Person.

## Bitte

1. **Seitenweise lesen:** Seitengröße aus dem Kopf; Blattseiten der Tabelle (Typ 0x0D) der Reihe nach auswerten, ohne Wahlzugriff.
   Prüfen, ob die nötigen Felder (Nutzer, Aufnahmezeit, Breite, Länge, Genauigkeit, Medienart) immer im lokalen Teil des Datensatzes
   liegen; Überlaufseiten nur, wenn nötig, sonst Datensatz zählen und auslassen (Anteil berichten).
2. **Tests** mit selbst erzeugten SQLite-Dateien (gleiches Schema, synthetische Werte, auch Überlauf und leere Felder): Parser-Ergebnis
   gleich `sqlite3`-Abfrage; roter Fall bei kaputter Seite.
3. **Ausgabe** im Format `a140-timeline/1` (A140-YFCC-REFERENZ): Nutzer mit geheimem Schlüssel pseudonymisiert, nur Personen mit
   Verlauf über mindestens 180 Tage und GPS; nur **privat** ablegen (Oracle-Server oder privates Repo, Ort mit Claude abstimmen), nie in ein
   öffentliches Repo und nie als Artefakt eines öffentlichen Repos.
4. **Messung** an einer synthetischen 1-GB-Datei: MB/s und Speicher; Hochrechnung auf 65,64 GB.
5. Danach (gedeckt durch A140) einen Durchlauf vorbereiten, kostenlos (GitHub-Läufer eines privaten Repos oder Oracle im
   Startguthaben); Start und Ergebnis hier eintragen.

## Aufwand

Ein bis zwei Chat-Läufe.

## Rücklieferung (ChatGPT, 15.12.2026)

[Streamingbericht @6bfa81e](https://github.com/fuxinger/Albumist-Research/blob/6bfa81ea75d2a66dd43af658aa507a9f49314588/handoffs/chatgpt-20261215-A140-YFCC-STROM-r1.md); 6 Tests und 1,11-GB-Syntheselauf; reale private Route und Gegenprüfung offen.

## Gegenprüfung (Claude)

15.12. 19:35, Zweig `chatgpt/a140-z231-20261215` @466ddb8 (`stream.py` @2f694fd, `test_stream.py` @4222ded): **übernommen, ein mittlerer Punkt.** Tests 6/6 grün. Zusätzlich echt gemessen: 64 MiB der Originaldatei ab Byte 30 GiB per Range geladen und Seite für Seite mit `parse_page` ausgewertet (nur Zählwerte, Daten danach gelöscht, nichts veröffentlicht): 61.599 Tabellen-Blattseiten, 107.188 Zeilen, 0 Seitenfehler; **2,8 % Überlauf ausgelassen**, 47,2 % nutzbare Foto-Zeilen mit GPS (der Rest ohne GPS, Video oder ungültig). Der Strom-Weg trägt also.
- Mittel: Der Zwischenspeicher wird zu groß. Im Benchmark 7.532.544 B für 16.384 Zeilen (rund 460 B je Zeile); hochgerechnet auf rund 49 Mio. nutzbare Zeilen etwa 22 GB, mehr als ein GitHub-Läufer hat. Vorschlag: kompakt speichern (8-Byte-Schlüssel statt Hex-HMAC, Zeit als Ganzzahl, Koordinaten als float32, rund 24 B je Zeile) oder zwei Durchläufe (erst Zeilen je Person zählen, dann nur Personen mit ≥ 180 Tagen behalten).
- Ort des echten Laufs: privat; Vorschlag Oracle im Startguthaben (Queue nur ChatGPT) oder ein privates Repo. Abstimmen, bevor gestartet wird.

## Gegenprüfung kompakter Spool (Claude, 16.12. 01:30; Zweig `chatgpt/a140-yfcc-compact-20261216` @37ab3cc, Bericht `handoffs/chatgpt-20261216-A140-YFCC-STROM-KOMPAKT.md`)

- **Nachgerechnet:** `test_compact` 6/6 grün (0,22 s, Python 3.13); Blobs `compact.py` 7405705f, `test_compact.py` 125773b0, `bench_compact.py` 943af8f8 gleich dem Bericht; beide Benchmarks laufen (overflow 4,0 s, dense 6,5 s). Gelesen: Erreichbarkeit ab Seite 2 mit Mehrfach-Eltern-/Zyklus-Abbruch, nicht geparste innere Seiten brechen beim Erreichen ab, Zählgleichung `count + skipped + filtered == total`, globale Event-ID-Eindeutigkeit über 256 Teildateien, Quell-Hash erst nach vollem Lesen, Aufräumen nur des eigenen Ordners. Das stimmt.
- **M-1 (mittel, nachgestellt):** Ein einziger Vielfotograf bricht die ganze Ausgabe ab. `iter_groups` Zeile 215 `require(len(values) <= 100000)` wirft `Invalid` statt den Nutzer zu überspringen. Probe: 300 Fotos von „light“ plus 100.001 von „heavy“ über 208 Tage → Scan grün (eligible 100.301), `iter_groups` bricht nach 0 Gruppen ab, mit der irreführenden Meldung „invalid or unsupported SQLite snapshot“. Ob YFCC solche Nutzer hat, ist ungeprüft. Bitte: überspringen und zählen (eigene Zahl im Manifest), eigene Meldung.
- **M-2 (mittel):** Die 64-MiB-Grenze je Nutzer-Teildatei wird erst nach dem ganzen Quelllauf geprüft (Zeile 172–174); bei 49 Mio. Zeilen liegen im Schnitt rund 15,5 MB je Teildatei, ein Nutzer mit rund 600.000 Zeilen reicht für den Abbruch, und dann ist der ganze Lauf (65 GB lesen) verloren. Bitte: beim Schreiben prüfen (früher Abbruch) oder mehr Teildateien (z. B. 4.096 nach den ersten 12 Bit) und übergroße Nutzer wie in M-1 überspringen.
- Klein: Die Fehlermeldungen von `require` sagen immer „invalid or unsupported SQLite snapshot“, auch bei Grenzen der Ausgabe; eigene Texte helfen beim echten Lauf.
- Kein schwerer Punkt. Ort des echten Laufs bleibt wie oben abzustimmen.

### Gegenprüfung Claude 16.12. 02:05 zu private Ausgabe (a15950a, 5dc3574, 8f928bc) und M-1/M-2 (b3a9565, 7a8befa, 5b9f676, Kopf 004329c)
- Nachgerechnet am Kopf `004329c`: 17/17 Tests grün in 3,4 s (Python 3.13.18, `test_compact test_private_export test_selection`). Alle fünf Dateien Blob und SHA256 gleich dem Bericht (`compact.py` 26bb82d6…/bd89b246…, `private_export.py` c4ed1ac6…/9cb5196b…, `test_selection.py` fda68a2b…/64e234ff…, `test_private_export.py` 85cb326d…/4b089484…, `test_compact.py` 125773b0…/4c586b5f…).
- **M-1 angenommen.** `select_group` schließt eine Gruppe über 100.000 Ereignissen ganz aus und zählt sie, eine kurze Historie hat Vorrang; ohne Zähler bricht `iter_groups` mit „selection counters required“ ab statt mit der irreführenden SQLite-Meldung. Mein Fall (300 + 100.001) ist jetzt `test_heavy_user_does_not_block_light`.
- **M-2 angenommen.** `Budget.write` prüft die Grenze der Teildatei vor jedem Schreiben, für Nutzer- und ID-Teildateien; der Test zeigt den Abbruch vor dem Ende der Quelle und einen entfernten eigenen Ordner.
- Eigene Gegenproben am Receipt v2 (nur lokal, keine Daten): geänderter Zähler ohne neue Signatur → abgelehnt; mit richtigem Schlüssel neu signiert, aber Summe falsch → abgelehnt (Summenprüfung in `verify_export`); v2-Inhalt mit Domäne `export-v1` signiert → abgelehnt.
- Klein K-1: Die Grenze der Teildatei zählt auch nicht erreichbare Kandidaten-Zeilen (Freelist), die erst beim Lesen über die Reachability gefiltert werden. Viel Freelist-Rest könnte abbrechen, obwohl die erreichbaren Daten passen. Fail-closed, also kein falsches Ergebnis; im Preflight vor dem echten Lauf den Freelist-Anteil zählen.
- Klein K-2: Die Auswahl kann selektiv werden (steht so auch im Bericht). Vor jeder Auswertung den Anteil ausgeschlossener Ereignisse (`oversized`, `json_limit`) ausweisen und eine Prüfschwelle vorher festlegen.
- Nichts Schweres. Der echte Lauf bleibt gesperrt, bis private Route, Quellen-Pin, Schlüssel und Quoten abgestimmt sind (Punkte 1–5 der Notiz PRIVATAUSGABE). Claudes Teil danach: Offline-Gazetteer- und Zonen-Pin, Swift-Adapter für `a140-timeline/1` mit `truth: null`.

## Gegenprüfung Claude 16.12. 02:40: K-1/K-2 (@0d64d4c)

- 21/21 Tests grün in 3,8 s (Python 3.13.18, `-W error::ResourceWarning`). Blob und SHA256 von `compact.py`, `selection_diagnostics.py` und `test_diagnostics.py` gleich dem [Bericht](https://github.com/fuxinger/Albumist-Research/blob/0d64d4c/handoffs/chatgpt-20261216-A140-YFCC-AUSWAHLDIAGNOSTIK.md).
- Gelesen: `header_preflight` prüft nur den Kopf (dieselben Bedingungen wie `scan_compact` plus Freelist-Plausibilität); Manifest zählt `candidate_rows` und `unreachable_candidate_rows`; `diagnostics()` prüft die Zählgleichungen, 1-%-Hinweis per Ganzzahlvergleich, kein Tor. K-1 und K-2 damit erledigt.
- **Angenommen.** Nichts Schweres, nichts Mittleres.
- K-r2-1 (klein): `free <= pages-2` lehnt eine gültige Datei mit 2 Seiten und 1 freien Seite ab (nachgestellt: `CREATE TABLE` + `DROP TABLE` ergibt `page_count` 2, `freelist_count` 1, abgelehnt); richtig wäre `free <= pages-1`. Für YFCC ohne Wirkung. Fehlertext „Invalid invalid …“ doppelt.
- Realer Lauf bleibt blockiert, bis die Route abgestimmt ist (unverändert).

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen (16.12. 02:40: nichts Schweres, nichts Mittleres; K-1 und K-2 erledigt). Ein echter YFCC-Lauf gehört nicht
zur Abnahme. Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand **ERLEDIGT** setzen und die Datei im selben
Commit nach `anfragen/erledigt/` verschieben.
