# Albumist Master-Audit Phase A: Fortsetzungspunkt

Stand 13.12.2026, nach Abschluss der Phase A. Der Ordner ist mit `SHA256SUMS` eingefroren; jede Fortsetzung schreibt
neue Dateien und ändert keine Phase-A-Datei.

## 1. Gepinnter Quellenstand

| Quelle | Ref | Commit |
|---|---|---|
| albumist-ios | `main` | `cca53fa7dd995fa752735da4bbf5031a0b49564a`; Tree gleich dem Kopf von PR #123 (`02646973f13ddcc17d51f9728850a11dc2b06144`) |
| Albumist-Research | `main` beim Start | `0ad28eab2f5728355b3b24c53694d53ae30e8021`; danach bis `7d70ddb` vier Commits, geändert nur `governance/RESUME_CURRENT.md` (zurückgestellter Planungsstand) und drei neue Auditdokumente unter `governance/audit/` |
| Albumist-Research | `automation/media-evidence-v1` (PR #4, offen) | `434072b67a1e898c4a0b7acf899d2624b8ec1fa8` |
| Auftrag | Handoff `governance/audit/CLAUDE_MASTER_HANDOFF_EFFICIENT.md` (`7d70ddb`); Mandat `CLAUDE_INDEPENDENT_AUDIT_20261213.md` (`201f550`) | alle 40 Blob-Hashes des Mandats bestätigt |

## 2. Abgeschlossen

| Bereich | IDs | Datei |
|---|---|---|
| Quelleninventar mit Prüfstatus | 3.788 Zeilen: iOS 1.425, Research 1.169, Medienzweig 1.174 Dateien; 20 externe Belege (EV-W-0001 bis EV-W-0012, EV-X-0001 bis EV-X-0005, EV-N-0001 bis EV-N-0003) | `01` |
| Kandidaten | 477: POOL-001 bis POOL-432, HYB-01 bis HYB-22, LEG-001 bis LEG-023 | `02` |
| Verpflichtungen | 1.876 (Eintrag und Suite, zum Beispiel `POOL-001\|T02`) | `03` |
| Suites | T01 bis T14 | `04` |
| Produktanforderungen | PA-01 bis PA-13, AK-1 bis AK-6, UA-1 bis UA-6 | `05` |
| Befunde | B-01 bis B-30; positive Befunde S-01 bis S-08 | `06`, `07` C, `11` |
| Maßnahmen, Stop und Go | P0 bis P3 | `07` E |
| Eigentümerentscheidungen | E-1 bis E-11 | `07` F.5 |
| Gegenprüfungen | Gegenprüfung 1 (acht Prüfpunkte und ein neuer Punkt), Gegenprüfung 2 (Synthese) | `08`, `08b`, `07` F.7 |

Ergebnis in einem Satz: 0 von 1.876 Verpflichtungen wissenschaftlich bestätigt, die App erreicht höchstens K3; keine
Release- und keine wissenschaftliche Freigabe.

## 3. Nicht geprüft (Reihenfolge als Vorschlag für die Fortsetzung)

1. `docs/TESTFLIGHT.md`: Upload-Tore, erlaubte Wiederholungen, Kandidaten-Stopp, Schalter `fast` und `owner`.
2. Kauflogik (Stufe A): Gratis-Filme, Wiederherstellen, Rückerstattung, Familienfreigabe; bisher nur zwei Merkmale (S-04).
3. `docs/ALBUM_MATCHING.md` gegen den Code (Reisen-Erkennung, Forschungsfrage F1, T09).
4. `docs/DATA_MODEL.md`; Berechtigungen und Fehlerbehandlung im Detail.
5. `docs/DECISIONS.md` vollständig (bisher nur Suche).
6. Swift-Dateien über Muster-Scan und gezielte Ausschnitte hinaus; Bildschirme und Design (UA-5); geteilte Bilder des Atlas.
7. 76 Task-Skripte (nur Suche), BX-Archive, T07-Pilotdokumente, `audit_perceptual.py`.
8. Private Belege, Gerätedaten, TestFlight, App Store Connect, Environment-Schutzregeln (EV-X-0004), Tailscale-ACLs, die
   Prüfung der Reise-Apps vom 01.12. auf dem Projektlaufwerk der Entwicklung.
9. Historische KI-Berichte und Planungsstände: gehören in Phase B.

## 4. Benötigte Nachweise und Zugriffe

| Nachweis | Zweck | Bezug | Form (datensparsam) |
|---|---|---|---|
| Belegindex mit Hash je Ausführungsbehauptung | Läufe und Quittungen prüfbar machen | B-20, E-6 | Index mit ID, Datum, Commit, Hash und Ergebnis; keine Rohlogs |
| Gezielte Lesefreigaben für benannte Quittungen | Stichproben gegen den Index | B-20, E-6 | einzelne Dateien, nicht das ganze private Log-Repository |
| Native Gerätemessung nach `07` D.3 mit vorab festgelegten Grenzwerten | Laufzeit, Speicher, Energie, Wärme, Hintergrund | B-21, E-10 | Kennzahlen je Gerät und iOS-Version, ohne Fotos |
| Environment-Schutzregeln des iOS-Repos | Upload-Tor prüfen | EV-X-0004 | Bildschirmfoto oder Export der Regeln, ohne Secrets |
| Tailscale-ACL | Angriffsfläche bewerten | B-06, E-8 | ACL-Datei ohne Schlüssel |
| Altregister oder Erklärung „abgelöst“ | Altanforderungen abgleichen | B-22, E-7 | Datei oder Entscheidung |
| Nur-Lese-Token für Auditläufe | Leseregel technisch absichern | B-19, E-11 | Einstellung des Tokens, nicht das Token selbst |
| Prüfung der Reise-Apps vom 01.12. | Produktvergleich | B-28 | Datei aus dem Entwicklungsprojekt |

## 5. Modell und Denkstufe

Hauptprüfer Claude Opus 5.5 (`claude-opus-5-5`), Denkstufe max laut Sitzungseinstellung. Gegenprüfung 1 mit Fable auf
max (etwa 224.000 Tokens), Gegenprüfung 2 mit Fable 5.2 auf max (etwa 104.000 Tokens). Den Verbrauch der Hauptsitzung
kann der Prüfer von innen nicht messen.

## 6. Nächster konkreter Schritt

1. Eigentümer: den eingefrorenen Ordner unverändert an ChatGPT zur Gegenprüfung geben (Handoff, Abschnitt 6).
   Unversehrtheit prüfen mit `sha256sum -c SHA256SUMS` im Ordner.
2. Vor jeder weiteren Prüfung die Pins mit den aktuellen Ständen vergleichen und nur geänderte Dateien neu erfassen
   (`git diff --name-status <Pin> <neuer Stand>`); keine erneute Vollinventur.
3. Lesende Fortsetzung, nur mit neuem Auftrag: Punkte 1 bis 5 aus Abschnitt 3. Ergebnisse in neue Dateien (zum
   Beispiel `20_*`), das Register nur als neue Fassung fortschreiben.
4. Sobald der Belegindex vorliegt: B-20 und B-21 gegen benannte Quittungen prüfen.
5. Phase B erst nach der Gegenprüfung durch ChatGPT, im Entwicklungsprojekt: Abgleich mit `RESUME_CURRENT`,
   `QUICK_RESUME`, `APP_INTEGRATION_MASTERPLAN`, `governance/history`, `governance/independent_data_audit`, `docs/review`
   und dem bisherigen Chatverlauf. Neue ausgeführte Prüfungen (Läufe, Messungen) nur mit gesonderter Freigabe.
