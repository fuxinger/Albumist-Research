# Delta 1: Fortsetzungspunkt

Stand 13.12.2026, Delta-Prüfung abgeschlossen. Phase A bleibt unverändert (`/mnt/project-files/audit-phase-a/`,
sha256 der Datei `SHA256SUMS` `2f09436dbb5340ec2eea24ce4681964c153245e8ab53fe124db76d89b5f46660`).

## Gepinnte Stände

| Repo | Stand | Bemerkung |
|---|---|---|
| iOS `fuxinger/albumist-ios` | `cca53fa7dd995fa752735da4bbf5031a0b49564a` | unverändert seit Phase A |
| Research `main` | `c8d1e702b8e75dfee20ec28fc9563818e448936f` | Ende dieses Delta (46 Commits seit `0ad28ea`) |
| Medienzweig | `434072b67a1e898c4a0b7acf899d2624b8ec1fa8` | unverändert; PR #4 offen |
| Research `main` danach | `4bd7b20a15f4c813a664d8a00c69044e8929ed74` (20:21:47 UTC) | fünf Commits nach dem Delta: drei am App-Integrationsplan (`04ad56a`), zwei mit dem Prüfauftrag dafür; nicht Teil dieses Delta, Plan gesondert geprüft (`/mnt/project-files/audit-app-integrationsplan/`) |

## Erledigt

- Inventar aller 46 Commits und 37 Dateien (`20`); neue Befunde N-01 bis N-09 (`21`); Status von 25 Maßnahmen (`22`);
  Wirkung auf B-01 bis B-30 (`23`); Gesamtbericht und Masterplan (`24`); Kommandos (`25`).
- Unabhängige Gegenprüfung (Fable 5.2, max, eine Runde), jeder Punkt an der Quelle nachgeprüft und eingearbeitet (`26`,
  Wortlaut `26b`); Stand davor in `98_*`, reproduzierbar mit `skripte/delta_build.py --vor-gegenpruefung`.

## Ungeprüft oder nicht prüfbar

- Alle privaten Belege (Log-Repository, Quittungen, Register, Paketmanifest, Belegindex): jede „ausgeführt“-Angabe ist
  Eigenangabe.
- Primärquellen zu Oracle (Testende, Karenz, Always Free, Objektspeicher, ob der Bucket aus `services.tf` existiert)
  und zu GitHub-Preisen für macOS-Runner.
- Zeilenangaben zu M-03 und M-04; neun der 15 nur per Muster geprüften Tasks; die `--selftest`-Kontrollen der Tasks;
  bei T12 Kanten-Arm, voller Hybrid-Detektor und x264-Hälfte; T03/T04 nicht nachgebaut (OpenCV fehlt lokal).
- Phase B: Abgleich mit früheren KI-Berichten (RESUME-Altbestand, QUICK_RESUME, governance/history,
  independent_data_audit) und dem bisherigen Chatverlauf.

## Benötigte Nachweise (ohne pauschalen Zugriff auf private Logs)

1. Den verkleinerten Audit-Belegindex (privater Commit `441fa0d`, 83 Einträge, 570 Kennzahlen) teilen (E-6).
2. Journalstand des Runners und die Quittungen der drei offenen Tasks (Berlin v3, T03/T04-Robustheit, T02-Bindung).
3. Entscheidung zu Ziel, Weg und Umfang der Sicherung und den Wiederherstellungsbericht (E-13, E-8).
4. Das tatsächliche Ende des Oracle-Testzeitraums aus dem Dashboard.

## Nächste Schritte

1. Eigentümerentscheidungen in dieser Reihenfolge: Startbudget und Sicherung (E-13 mit E-8), Fokus (E-14, E-2),
   Belegindex (E-6), Datenschutzweg (E-1), Weiterbetrieb oder Löschung (E-4), Freigaberegel und CI (E-12).
2. Neue Commits in Research ab `4bd7b20` nur als weiteres Delta prüfen; Ausgangspunkt sind `20` bis `24`.
3. Danach Phase B.

## Reproduktion

Die Skripte liegen in `skripte/` und erwarten die lokalen Klone `/home/claude/Albumist-Research` und
`/home/claude/albumist-ios`; die Rohdaten des Inventars liegen in `skripte/rohdaten/`.

```
python3 -I skripte/pins_pruefen.py <research> <ios> 0ad28eab2f5728355b3b24c53694d53ae30e8021 c8d1e702b8e75dfee20ec28fc9563818e448936f
python3 -I skripte/delta_build.py                         # Stand nach der Gegenprüfung (20 bis 23)
python3 -I skripte/delta_build.py --vor-gegenpruefung     # Stand der 98_*-Dateien, nach /tmp
```
