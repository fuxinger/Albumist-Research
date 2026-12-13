# Albumist Master-Audit Phase A: Index

Stand 13.12.2026. Unabhängiges, nur lesendes Master-Audit nach `governance/audit/CLAUDE_MASTER_HANDOFF_EFFICIENT.md`
(Albumist-Research, `7d70ddb`) und dem eingefrorenen Mandat `CLAUDE_INDEPENDENT_AUDIT_20261213.md` (`201f550`).
Gepinnte Stände: iOS `cca53fa7dd99`, Research `0ad28eab2f57`, Medienzweig `434072b67a1e` (PR #4, offen).
Ergebnis: keine Release- und keine wissenschaftliche Freigabe, auch nicht teilweise.

## Einfrieren und prüfen

- `SHA256SUMS` enthält die Prüfsummen aller Dateien dieses Ordners außer sich selbst, `skripte/` eingeschlossen.
- Prüfen: im Ordner `sha256sum -c SHA256SUMS`; jede Zeile muss „OK“ zeigen.
- Weitergabe an ChatGPT unverändert (Handoff, Abschnitt 6). Spätere Arbeit schreibt nur neue Dateien.

## Lesereihenfolge

1. `10_executive_summary.md` (Kurzfazit, wortgleich mit Abschnitt A des Masterberichts)
2. `07_masterbericht.md`: E (Maßnahmen P0 bis P3, Stop und Go), F.5 (Eigentümerentscheidungen), danach nach Bedarf
3. `06_befundregister.csv` oder `.json` (alle Felder je Befund)
4. `11_eigenstaendige_fachbefunde.md` (Befunde je Fachstrang A bis J)
5. Matrizen `01` bis `05` zum Nachschlagen; `08`, `08b` und `09` zu Gegenprüfung und Fortsetzung

## Dateien

| Datei | Inhalt |
|---|---|
| `00_INDEX.md` | diese Übersicht |
| `01_quellen_abdeckungsmatrix.csv` | 3.788 Zeilen: jede Datei der drei Stände und 20 externe Belege mit Prüfstatus (Legende unten) |
| `02_inventar_477.csv` | 477 Kandidaten mit Registerstatus, Route, Aufgaben, Evidenzklasse und wissenschaftlichem Status |
| `03_verpflichtungen_1876.csv` | 1.876 Verpflichtungen mit fehlendem Nachweis und nächster Prüfung |
| `04_suites_T01_T14.csv` | 14 Suites: Forschung und Produkt, Evidenzklassen, Primärquellen beider Seiten |
| `05_produktanforderungen.csv` | 25 Anforderungen (Abläufe, Abnahmekriterien, Umfangsausnahmen) mit Stand und Beleg |
| `06_befundregister.csv`, `.json` | 30 Befunde mit allen Feldern aus Handoff Abschnitt 6; JSON zusätzlich mit Pins, Prüfern und Zählung |
| `07_masterbericht.md` | Masterbericht, Abschnitte A bis F |
| `08_gegenpruefung.md` | Protokoll beider Gegenprüfungen und Stand je Befund |
| `08b_gegenpruefung_synthese_wortlaut.md` | Wortlaut der Gegenprüfung 2, unverändert |
| `09_fortsetzungspunkt.md` | Pins, abgeschlossene und ungeprüfte IDs, benötigte Nachweise, Modell, nächster Schritt |
| `10_executive_summary.md` | Executive Summary (Auszug aus `07`, Abschnitt A) |
| `11_eigenstaendige_fachbefunde.md` | eigenständige fachliche Befunde je Strang A bis J, mit positiven Befunden S-01 bis S-08 |
| `98_masterbericht_vor_synthesepruefung.md`, `98_befundregister_vor_synthesepruefung.csv` | Stand vor Gegenprüfung 2, unverändert |
| `99_entwurf_vor_gegenpruefung.md` | eigene Erstfassung vor Gegenprüfung 1, unverändert; Zeilenangaben dort teils verschoben, im Register berichtigt |
| `skripte/` | Erzeugung und Prüfung, Reihenfolge unten |
| `SHA256SUMS` | Prüfsummen |

## Abdeckung der geforderten Abgabe

| Gefordert (Handoff Abschnitt 6, Mandat) | Ort |
|---|---|
| Gemeinsame Quellen- und Abdeckungsmatrix | `01`, ergänzt durch `02` bis `05` |
| Befundregister mit allen Feldern; Fehler, Hypothesen und Ungeprüftes getrennt | `06` (Spalte `klasse`), `07` C |
| Eigenständige fachliche Befunde | `11`; `07` C (S-01 bis S-08) und D |
| Kompakte Executive Summary | `10` (gleich `07` A) |
| Masterbericht mit P0 bis P3, Stop und Go, offenen Eigentümerentscheidungen, Grenzen | `07` E, F.5, F.2 und F.3 |
| Abgleich aller 14 Suites, Verpflichtungen und Produktanforderungen; fehlende Nachweise und Widersprüche | `07` B.1 bis B.5; `03`, `04`, `05` |
| Methodik, Daten und Modelle; Alternativen; Ressourcen, Kosten, Wiederherstellung; iOS-Risiken und native Tests | `07` D.1 bis D.6 |
| Unabhängige Gegenprüfung der kritischen Punkte und der Synthese | `08`, `08b`, `07` F.7 |
| Keine pauschale Releasefreigabe | `07` A und E |
| Geprüfte und ungeprüfte Quellen, Kommandos | `07` F.1, F.2, F.4; `01` |
| Fehlende Zugriffe und benötigte Nachweise | `07` F.2 und F.3; `09` Abschnitt 4; B-20, B-21 |
| Fortsetzungspunkt: Pins, abgeschlossene und ungeprüfte IDs, Befund-IDs, Modell, nächster Schritt | `09` |
| Originalbefunde erhalten | `98_*`, `99_*`, `08b`; Ausnahme: Wortlaut der Gegenprüfung 1 verloren (`07` F.3) |

## Legenden

Prüfstatus in `01`: **V** vollständig gelesen (bei Webquellen: gelesen) · **T** teilweise gelesen (bei Webquellen: Titel
oder Metadaten) · **G** gegengeprüft (vom Gegenprüfer gelesen) · **M** maschinell ausgewertet · **X** lokal ausgeführt ·
**S** Muster-Scan · **I** nur inventarisiert (Pfad, Blob, Größe; Inhalt nicht gelesen) · **B** Binärdatei (nur Hash oder
Pfad) · **Z** zurückgestellt (frühere KI-Bewertung oder Planungsstand, Phase B) · **O** offen (nicht gelesen) ·
**N** nicht zugänglich, nicht prüfbar oder nicht vorhanden.

Evidenzklassen: **K0** nur Entwurf · **K1** Code oder Route vorhanden · **K2** lokale Softwarekontrolle oder
Linux-Proxy · **K3** CI-Test im Simulator mit synthetischen Daten · **K4** Experiment auf zugelassenen echten Daten ·
**K5** eingefrorener unabhängiger Holdout · **K6** native Gerätemessung · **K7** unabhängige externe Begutachtung.
Prioritäten P0 bis P3; Stufen kritisch, hoch, mittel, niedrig.

## Skripte

Alle Skripte lesen nur. Sie erwarten die Klone `/home/claude/albumist-ios` und `/home/claude/Albumist-Research`, den
Research-Stand `0ad28ea` unter `/home/claude/audit_work/pin`, den Medienzweig unter `/home/claude/audit_work/media`, die
Zwischenablage `/home/claude/audit_work/out` und schreiben nach `/mnt/project-files/audit-phase-a`. Ein erneuter Lauf
der Schritte 3 bis 7 am 13.12.2026 ließ `01` bis `08`, `10` und `11` byte-gleich.

1. `git -C /home/claude/Albumist-Research show 201f550:governance/audit/CLAUDE_INDEPENDENT_AUDIT_20261213.md > /tmp/mandate_pinned.md`,
   dann `bash verify_blobs.sh` (Erwartung: 40 × OK)
2. `python3 inventory.py` (Dateiliste der drei Stände)
3. `python3 build_matrices_v2.py` → `01`, `02`, `03`
4. `python3 build_coverage.py` → `04`, `05` (mit `korrekturen_gp2_abdeckung.py`)
5. `python3 build_reports.py` → `06` (aus `findings.py`, `korrekturen_gp2.py`, `korrekturen_einfrieren.py`)
6. `python3 gegenpruefung_08.py` → `08`
7. `python3 einfrieren.py` → Strangübersicht B.4, Dateizeile und F.7 in `07`; `10`; `11` (wiederholbar: ändert nichts,
   wenn alles schon eingetragen ist)

Weitere lesende Prüfkommandos stehen in `07`, F.4.
