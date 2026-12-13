# Delta-Prüfung 1: Index

Stand 13.12.2026, abgeschlossen und eingefroren. Diese Ablage ergänzt die Phase A und ändert sie nicht
(`/mnt/project-files/audit-phase-a/`, sha256 der dortigen Datei `SHA256SUMS`
`2f09436dbb5340ec2eea24ce4681964c153245e8ab53fe124db76d89b5f46660`). Nur lesend erstellt: keine Commits, Pull Requests,
CI-Läufe, Ressourcen oder Kosten. Prüfer Claude Opus 5.5, Denkstufe max; Gegenprüfung Claude Fable 5.2, Denkstufe max.

## Geprüfter Bereich

| Repo | Von | Bis |
|---|---|---|
| Research `main` | `0ad28eab2f5728355b3b24c53694d53ae30e8021` (Phase A) | `c8d1e702b8e75dfee20ec28fc9563818e448936f` (46 Commits, 37 Dateien) |
| iOS `main` | `cca53fa7dd995fa752735da4bbf5031a0b49564a` | unverändert |
| Medienzweig | `434072b67a1e898c4a0b7acf899d2624b8ec1fa8` | unverändert; PR #4 offen |

Nicht Teil dieses Delta: Research `main` lief danach weiter bis `50fa621828f7` (20:25:29 UTC). `3ce3b81`, `6ef0618` und
`04ad56a` ändern nur den App-Integrationsplan (gesondert geprüft in `/mnt/project-files/audit-app-integrationsplan/`),
`4a7832c` und `4bd7b20` legen den Prüfauftrag dafür ab, `50fa621` fügt
`governance/DUAL_AI_COLLABORATION_MASTERPLAN_20261213.md` hinzu (186 Zeilen, ungeprüft).

## Dateien und Lesereihenfolge

| Datei | Inhalt |
|---|---|
| `24_gesamtbericht_masterplan.md` | **Hier beginnen.** Gesamtbericht und Masterplan nach dem Delta, Nachträge mit Marke [Δ1] |
| `21_delta_befundregister.csv` / `.json` | neue Befunde N-01 bis N-09; JSON zusätzlich NS-01 bis NS-05 und E-12 bis E-14 |
| `22_massnahmenstatus.csv` | 25 Maßnahmen in fünf Stufen: geplant, implementiert, ausgeführt (laut Eigenangabe), technisch verifiziert, wissenschaftlich validiert |
| `23_phase_a_befundstatus.csv` | Wirkung des Delta auf B-01 bis B-30 |
| `20_delta_inventar.csv` | alle 46 Commits und 37 Dateien mit Einordnung |
| `25_kommandos.md` | Kommandos und Prüfwege |
| `26_gegenpruefung_delta.md` | Abgleich jedes Punkts der Gegenprüfung an der Quelle und Entscheidung |
| `26b_gegenpruefung_wortlaut.md` | Wortlaut der Gegenprüfung (Fable 5.2, max, eine Runde) |
| `29_fortsetzungspunkt.md` | Pins, Ungeprüftes, benötigte Nachweise, nächste Schritte, Reproduktion |
| `98_*` | Stand vor der Gegenprüfung, unverändert; reproduzierbar mit `skripte/delta_build.py --vor-gegenpruefung` |
| `skripte/` | Erzeugung der Tabellen, Pin-Prüfung, Nachbauten der Gegenprüfung, Rohdaten des Inventars |

## Ergebnis in Zahlen

- Neue Befunde: 9, davon hoch 1 (N-09: Grenze des Runner-Journals, P1 vor jeder weiteren Breite), mittel 6
  (N-05 P1 terminiert, Nachtrag zu B-04), niedrig 2.
- Maßnahmen: technisch verifiziert (unabhängig) 1; ausgeführt laut Eigenangabe 14, davon zusätzlich 2 nur teilweise;
  implementiert 3; geplant 2; Dokument 1; Feststellung 2. Wissenschaftlich validiert: keine.
- Phase-A-Befunde: unverändert 27, teilweise adressiert 2 (B-04, B-25), leicht gestützt 1 (B-11). B-01 (kritisch)
  gilt weiter. Keine Freigabe.

## Einfrieren

`SHA256SUMS` deckt jede Datei dieses Ordners außer sich selbst ab. Prüfen im Ordner mit `sha256sum -c SHA256SUMS`.
Spätere Erkenntnisse kommen in neue Dateien oder einen neuen Ordner, nie in diese Dateien.
