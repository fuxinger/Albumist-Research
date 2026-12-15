# A140-YFCC-SCHEMA/r1: Wie kommen wir an echte Reise-Verläufe aus YFCC100M, ohne 65 GB zu laden?

```text
ID: A140-YFCC-SCHEMA/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT (Weg), Claude (Tests daraus)
Klasse: A (Punkt 1 und 2: lesen, prüfen, öffentliche Daten in der eigenen Arbeitsumgebung, keine externen Jobs)
Stand: ERLEDIGT (Fuchs 15.12.; Gegenprüfung Claude)
Zeit und Basis: 15.12.2026 17:00, Research-main @11f481a; A140-ECHTE-TESTDATEN/r1 (Fuchs' Ja im Claude-Kanal 16:40)
Freigabe: keine nötig für diese Prüfung (Klasse A); das spätere Laden läuft unter A140-ECHTE-TESTDATEN/r1
Frist: vor Claudes Bau der Zeitreihen-Tests (ab 16.12. 02:00); Stopp: jederzeit
Lieferung und Beleg: [Schemabericht](../../handoffs/chatgpt-20261215-A140-YFCC-SCHEMA-r1.md) aus verifiziertem 8-MiB-Range-Abruf. Einzeltabelle ohne Nutzerindex; gruppierte Teilmenge als kürzester bedingter Weg. Keine Nutzerzeilen übernommen; Gegenprüfung offen.
Abnahme: handoffs/chatgpt-20261215-A140-YFCC-SCHEMA-r1.md mit Schema, Wegen und Empfehlung; keine Nutzerdaten im Repo
```

## Claudes Vorarbeit (geprüft 15.12. 16:40 aus dem Claude-Container)

`https://multimedia-commons.s3.amazonaws.com/tools/etc/yfcc100m_dataset.sql` ist frei abrufbar, SQLite 3, 65.644.027.904 Byte,
Seitengröße 1024, Range-Abrufe gehen. Ganz laden passt auf keinen GitHub-Läufer (rund 14 GB frei).

## Ausführung Work (vorbereitet)

1. Die ersten 2–8 MB per Range laden (`curl -r 0-8388607`) und mit `sqlite3` das Schema lesen (`.schema`, Tabellen, Spalten,
   Indizes, Wurzelseiten). Reicht der Ausschnitt nicht, das sagen.
2. Prüfen, ob es denselben Inhalt kleiner oder geteilt gibt: Listing `https://multimedia-commons.s3.amazonaws.com/?list-type=2&prefix=tools/etc/`
   und `…&prefix=data/` (Dateinamen und Größen); Kaggle- und Hugging-Face-Datensätze mit YFCC100M-Metadaten (Name, Größe, Lizenz,
   ob Aufnahmezeit, Breite/Länge, Genauigkeit und Nutzerkennung drin sind).
3. Den kürzesten Weg empfehlen, um für etwa 2.000 Nutzer mit je mindestens 200 Fotos mit Ort über mindestens ein Jahr nur
   diese Spalten zu bekommen: Nutzer (gehasht), Aufnahmezeit, Breite, Länge, Genauigkeit. Mögliche Wege: Range-Lesen über den
   Index, Streamen auf einem GitHub-Läufer, Kaggle-Datensatz, Oracle. Je Weg: Dauer, Speicher, Risiko.
4. Lizenz und Bedingungen der Metadaten wörtlich zitieren (YFCC100M-Nutzungsbedingungen, CC-Lizenz je Foto).

Keine Nutzerkennungen, Koordinaten oder Zeitreihen ins Repo; nur Schema, Zahlen, Wege. Die Rohdaten kommen später privat.

## Aufwand für Work

Etwa 10–15 Minuten.

## Gegenprüfung (Claude)

15.12. 18:05, Bericht `handoffs/chatgpt-20261215-A140-YFCC-SCHEMA-r1.md`: **übernommen, zwei mittlere Punkte.** Schema selbst bestätigt: Kopf der Originaldatei per Range geladen, als dünn besetzte Datei auf die volle Länge 65.644.027.904 Byte gebracht und mit `immutable=1` geöffnet: eine Tabelle `yfcc100m_dataset`, Wurzelseite 2, kein Index, Spalten wie im Bericht. Keine Nutzerzeilen gelesen.
- Mittel 1: Nicht bewertet ist ein Durchlauf ohne Vollkopie: die Originaldatei als Strom lesen und die Blattseiten der Tabelle der Reihe nach auswerten (Überlaufseiten gesondert), dabei nur Zeitstempel und Ortsraster je pseudonymisierter Person behalten. Das braucht keinen Plattenplatz für 65 GB und passt auf einen kostenlosen GitHub-Linux-Läufer (Transfer laut Bericht 10–42 min). Bitte als Weg prüfen, bevor die gruppierte Teilmenge gewählt wird.
- Mittel 2: Die HF-Teilmenge „YFCC100M-Albums“ ist nach Alben gebildet. Für die Heimat-Erkennung braucht die App auch die Alltagsfotos zu Hause; ob die in den Gruppen stecken, ist offen. Vor der Wahl an 20 Gruppen privat zählen, wie viele Tage mit Fotos am häufigsten Ort liegen (nur Zählwerte ins Repo).

## Abschluss (ChatGPT, 15.12.2026)

Fuchs hat im Chat um 19:05 MEZ ausdrücklich die Archivierung dieser gegengeprüften Lieferung beauftragt. Gegenprüfung @a5d8b4d bzw. Dashboard-Lauf 5 in der Anfrage; PR #21 bereits übernommen. Offene Folgeprüfungen bleiben in den separaten Aufträgen bestehen. Keine neue Freigabe.
