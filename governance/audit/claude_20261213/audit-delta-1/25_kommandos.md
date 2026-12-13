# Delta 1: Kommandos und Ergebnisse

Alle Kommandos nur lesend. `R` = lokaler Klon `/home/claude/Albumist-Research` (Objekte bis `c8d1e70`), `I` = lokaler
Klon `/home/claude/albumist-ios`, `S` = per `git archive c8d1e70` entpackter Stand (`/home/claude/audit_work/delta/src/main`).
Hashes: alt `0ad28eab2f5728355b3b24c53694d53ae30e8021`, neu `c8d1e702b8e75dfee20ec28fc9563818e448936f`, Medienzweig
`434072b67a1e898c4a0b7acf899d2624b8ec1fa8`, iOS `cca53fa7dd995fa752735da4bbf5031a0b49564a`.

## 1. Stände und offene Arbeit (GitHub-API, nur GET)

| Kommando | Ergebnis |
|---|---|
| `gh api repos/fuxinger/albumist-ios/compare/cca53fa...main` | `identical` |
| `gh api repos/fuxinger/albumist-research/compare/0ad28ea...main` | `ahead` 46, 37 Dateien |
| `gh api repos/fuxinger/albumist-research/compare/434072b...automation/media-evidence-v1` | `identical` |
| `git ls-remote https://github.com/fuxinger/albumist-research` (19:32:56 und 19:44:07 UTC) | `main` = `c8d1e70`, Medienzweig = `434072b` |
| `gh api 'repos/fuxinger/albumist-ios/pulls?state=open&per_page=100'` | #124 (Dependabot, 14:03 UTC), #121 (Entwurf, 05:55 UTC); beide vor dem Pin |
| `gh api 'repos/fuxinger/albumist-research/pulls?state=all&per_page=100'` | #4 offen (Entwurf, Kopf `434072b`); #2 und #3 vor dem Pin gemergt (12:17, 12:33 UTC) |
| `gh api 'repos/fuxinger/albumist-research/branches?per_page=100'` und je Zweig `commits?sha=<zweig>&since=2026-12-13T17:00:00Z` | außer `main` keine Commits nach dem Pin |
| `gh api repos/fuxinger/albumist-research/commits/941eaad…/pulls` | 0 zugehörige PRs |
| `gh api repos/fuxinger/albumist-research/commits/941eaad…/check-runs` · `…/status` | 0 Check-Runs · 0 Statusmeldungen |
| `gh api 'repos/fuxinger/albumist-research/actions/runs?per_page=5'` | 2 Läufe insgesamt, beide `workflow_dispatch` am 09.12.2026 |
| `S/.github/workflows/*.yml` gelesen | beide Workflows nur `workflow_dispatch`; kein Push-CI |

## 2. Inventar

```
git -C R log --reverse --format='%H%x09%P%x09%aI%x09%s' 0ad28ea..c8d1e70   > out/commits.tsv   # 46 Zeilen
git -C R diff --numstat 0ad28ea c8d1e70                                    > out/numstat.tsv   # 37 Dateien, +5238/-4
git -C R ls-tree -r c8d1e70 -- <Pfad>; git -C R log -1 --format=%h c8d1e70 -- <Pfad>  > out/files.tsv
git -C R diff 0ad28ea c8d1e70 -- governance/RESUME_CURRENT.md              > /tmp/resume_diff.txt
python3 -I scripts/delta_build.py                                           # schreibt 20 bis 23
```

`941eaad`: `git -C R log -1 --format='%H %P %an %cI %s' 941eaad` → ein Elternteil `4996d09` (kein Merge-Commit),
19:55:05 +01:00, „Integrate tested explicit automated development preflight; preserve legacy and mode“.

## 3. Blob-Gleichheit und unveränderte Dateien

```
diff <(git -C R ls-tree -r c8d1e70 research/testsuite/master10k) <(git -C R ls-tree -r 434072b research/testsuite/master10k)
```
Ergebnis: alle Blobs in `main` gleich dem Medienzweig; nur im Zweig vorhanden sind
`automated_input_preflight_test_receipt.json` (`b784220f`) und `automated_media_evidence_test_receipt.json` (`4a834b25`).

```
git -C R diff --stat 0ad28ea c8d1e70 -- research/provider/oci_trial_master_v1/{private_task_runner.py,main.tf,install_telemetry.sh,worker_budget_guard.py} \
  research/testsuite/master10k/{coverage_launch_gate.py,expanded_test_coverage.json,validate_expanded_coverage.py,sample_plan.py,autonomous_runner.py,specialist_run.py,input_gate_controls.py}
```
Ergebnis: leer, alle elf Dateien unverändert.

## 4. Lokale Tests der Tore (Python 3.13.18, Pillow 13.0.0, in `S/research/testsuite/master10k`)

| Kommando | Ergebnis |
|---|---|
| `python3 -B -m unittest test_automated_input_preflight test_automated_input_cli.Cli` | 18 Tests OK |
| `python3 -B -m unittest test_automated_input_cli` | 18 Tests OK (13 importiert, 5 eigene) |
| `python3 -B -m unittest test_automated_media_evidence` | 16 Tests OK |
| `python3 -B input_gate_controls.py` | `PASS_SYNTHETIC_GATE_CONTROLS`, 20 Kontrollen |

Zusammen 34 verschiedene Testmethoden; 13 + 18 + 16 = 47 Ausführungen, wie in der Oracle-Quittung angegeben.
Zuerst am 13.12.2026 um 19:29 UTC ohne `-B` ausgeführt; dabei entstanden `__pycache__`-Dateien im entpackten
Arbeitsstand (kein Repository betroffen). Um 19:43 UTC mit `-B` wiederholt, gleiches Ergebnis.

## 5. Quellpins im RESUME

```
python3 -I scripts/pins_pruefen.py R I 0ad28ea… c8d1e70…
```
Ergebnis: 48 neue Zeilen, 138 verschiedene 40-stellige Hashes. Öffentlich: 31 Research-Commits, 30 Research-Blobs,
2 iOS-Commits; keine Verwechslung von Commit und Blob. Nicht öffentlich: 75 (15 als commit, 33 als blob bezeichnet,
27 ohne Bezeichnung; einer ist eine öffentliche Hugging-Face-Revision). Die erste Fassung des Skripts übersah zwei an
ein Wort geklebte Hashes („Queue<hash>“, RESUME `:151`, `:166`) und zählte 136 und 73; gefunden von der Gegenprüfung,
korrigiert in `pins_pruefen.py` (Hexfolgen von 41 bis 43 Zeichen nach einem Buchstaben zählen mit den letzten 40). Tripel (Commit, Pfad, Blob): 23 automatisch bestätigt, die übrigen 7 von Hand mit
`git -C R rev-parse <commit>:<pfad>` bestätigt (`expanded_test_coverage.json` @ `0ad28ea`,
`t07_mannheim_ocr_expansion_v1.py` @ `80dd76e`, `oracle_offensive_runtime_validation_v2.py` @ `4fea816`,
`t07_berlin_reference_structure_v2.py` @ `667de22`, `…_v3.py` @ `8145b48`, `t03_t04_robustness_bundle_v1.py` @ `490cb3c`,
`t02_candidate_evidence_binding_v1.py` @ `58984e8`). Damit 30 von 30.

## 6. Muster-Scans über die Task-Skripte (`S/research/provider/oci_trial_master_v1/tasks/`)

| Kommando | Ergebnis |
|---|---|
| `ls *.py \| wc -l` | 99 Task-Skripte |
| `grep -l "porcelain.push" *.py \| wc -l` | 95 (N-06) |
| `grep -l "t\.DEADLINE" *.py \| wc -l` | 88 (N-05) |
| `grep -n "DEADLINE" ../install_telemetry.sh` · `grep -n "2027-01-06\|preserve_boot_volume" ../main.tf` | 2027-01-06 22:59 UTC; `main.tf:35`, `:194` `preserve_boot_volume = false` (N-05) |
| `grep -n "08.01\|04.–05.01\|06.–07.01" governance/ORACLE_RESEARCH_OFFENSIVE_20261213.md` | `:5`, `:23-24` (N-05) |
| `sed -n '32,66p' oracle_offensive_dispatch_backup_v1.py` | `route()` prüft übergebene Wahrheitswerte (N-04) |
| `sed -n '37,117p' t12_generated_scene_cascade_v2.py` | Generator und Detektor mit gleichen Fallarten (N-03) |
| `sed -n '185,200p' t07_ocr_adaptive_recover_v2.py` | Sperrreihenfolge per Konvention (N-06) |
| `sed -n '55,140p' oracle_offensive_toolchain_v3.py` | SHA256, conda-forge, Lizenz-Negativliste `:105`, Hash darf fehlen `:139` (NS-02, N-07) |
| `grep -c` je Datei mit den Mustern Netz (`urlopen\|urllib.request\|http.client\|requests.`), `subprocess`, Löschen (`rmtree\|os.remove\|unlink\|rm -rf`), `DEADLINE`, `porcelain.push`, OCI, `socket` über die 15 nur gescannten Tasks | Netz nur in 6 Dateien: `conda.anaconda.org` (Werkzeugkette v1, v2, Erweiterung), `zenodo.org` (Berlin v1, v2), `data.bnl.lu`, `data.public.lu`, `huggingface.co`, `zenodo.org` (Referenzmetadaten); `example.com` nur in Unit-Tests. Werkzeugkette v1 und v2 folgen Umleitungen, prüfen aber Ziel-URL, Größe und SHA256 (`toolchain_v1.py:90-97`); Berlin und Referenzmetadaten ohne Umleitung. Kein Löschmuster; alle 15 mit Frist- und Push-Code. Keine neue Netz- oder Löschart außerhalb von N-04 bis N-07 |

Gelesen in den entscheidenden Teilen: `oracle_offensive_dispatch_backup_v1.py`, `t12_generated_scene_cascade_v2.py`,
`t03_t04_generated_comparison_v2.py`, `t07_ocr_adaptive_recover_v2.py`, `t07_ocr_live_cascade_v1.py`,
`oracle_offensive_toolchain_v3.py`, `t07_berlin_reference_structure_v3.py`, `t02_candidate_evidence_binding_v1.py`.

## 7. Arithmetik der berichteten Kennzahlen

```
python3 -c "print(7451/51948, 5600/51948, 5600/7451-1)"   # 0.14343, 0.10780, -0.2484
python3 -c "print(384/404, 496-20)"                       # 0.95050, 476
python3 -c "print(8+16+8+16)"                             # 48 Schnitte
```
Alle Werte stimmen mit den Angaben im RESUME überein; Laufzeit +7,65 % aus den dort genannten Sekunden nachgerechnet.
