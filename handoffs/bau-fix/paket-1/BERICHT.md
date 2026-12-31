# Stand `b7052d9c84f130f05fbad7c3ce06b92ec70364a9` · Teil 21 · Paket 1

**Ein Rot darf nicht verloren gehen.** Alle sieben Fehler waren mit den neuen Tests reproduzierbar.
Die sieben Patches gehören in der Reihenfolge 01 bis 07 auf denselben Stand von `fuxinger/albumist-ios`.

| Patch | Fund | Test (Datei und Name) | ohne Korrektur | mit Korrektur | was sich ändert |
|---|---|---|---|---|---|
| 01 | 1 Nr. 2 | `test_ui_evidence.py` · `test_a_failed_download_cannot_hide_a_mac_failure` | rot (0) | grün (1) | Fehlender Mac-Befund sperrt. |
| 02 | 1 Nr. 4 | `test_ui_evidence.py` · `test_a_failed_test_blocks_during_the_upload` | rot (0) | grün (1) | Sperre schon beim Hochladen. |
| 03 | 1 Nr. 5 | `test_ui_evidence.py` · `test_quality_error_before_cancel_blocks_a_later_green` | rot (green) | grün (red) | Fehler vor Abbruch zählt. |
| 04 | 1 Nr. 6 | `test_linux_gate.py` · `test_red_load_step_blocks_while_the_log_is_uploading` | rot (0) | grün (1) | Roter Linux-Schritt zählt sofort. |
| 05 | 1 Nr. 7 | `test_hang_gate.py` · `test_a_summary_write_error_cannot_erase_a_measured_hang` | rot (0) | grün (1) | Hänger übersteht Schreibfehler. |
| 06 | 2 Nr. 1 | `test_small_gate.py` · `test_a_manual_ci_red_on_main_blocks_reuse_and_upload` | rot (10, 0, 0) | grün (–, 1, 1) | Handstart sperrt. |
| 07 | 3 Nr. 5 | `test_core_parts.py` · `test_load_commands_disable_parallel_testing` | rot (0 von 3) | grün (3 von 3) | Lasttests laufen nacheinander. |

Die Fundnummern beziehen sich auf die drei Berichte aus Teil 20. Die Farben gelten für die Regressionstests.
In Klammern steht das Ergebnis der geprüften Funktion. Bei den Toren bedeutet 0 Freigabe und 1 Sperre.
Bei 06 stehen dort der übernommene Lauf, die letzte Prüfung und das Owner-Tor. Bei 07 zählt der Test Befehle mit `--no-parallel`.

## Prüfung

App-Basis war [main bei b7052d9c](https://github.com/fuxinger/albumist-ios/commit/b7052d9c84f130f05fbad7c3ce06b92ec70364a9).
Alle Zeilenangaben unten gelten vor den Patches. Skripte und Tests liegen unter `.github/scripts/` und `.github/scripts/tests/`.

`python3 .github/scripts/script_tests.py` vor der ersten Änderung

```text
SCRIPT_TESTS: 89 files, 2405 tests green, 9 at once, 22 s, slowest test_workflows.py 22 s, red: none
```

Derselbe Befehl nach 01 bis 07

```text
SCRIPT_TESTS: 89 files, 2434 tests green, 9 at once, 20 s, slowest test_workflows.py 20 s, red: none
```

Beim ersten Anlauf fehlte ein nutzbares `/tmp`. Drei Testdateien scheiterten. Für beide Messungen lag `TMPDIR` außerhalb der Kopie.
Im ersten Durchgang nach 07 erwartete `test_timing_report.py` in Zeile 88 noch die alte Argumentliste.
Der Test prüft weiterhin alle Argumente exakt und verlangt jetzt zusätzlich `--no-parallel`.

Jeder Patch entstand mit `git diff`. In einer frischen Kopie habe ich je Patch erst die Tests angewendet und einzeln ausgeführt,
dann die Korrektur und dieselben Tests. Alle 13 neuen Fehlertests und die verschärfte Argumentprüfung waren vorher rot und danach grün.
Fünf Gegenproben blieben grün. Die Suite zählt geerbte Tests je Klasse.
In einer zweiten Kopie bestanden alle sieben Patches nacheinander `git apply --check` und `git apply` vom Hauptordner aus.
Beide Wege ergaben denselben Git-Baum. `git diff --check` war sauber.

## Durchgespielte Abläufe

1. **Download** · `ui_evidence.py` Z. 1197 und 1204. Der Mac lädt Fehlerdateien hoch. Der Download der Gruppe scheitert,
   `Run UI tests` fällt aus. Ein anderes Grün genügte trotzdem. Jetzt bleibt der Befund auch im eigenen Lauf offen.
   Spielt ein späterer Versuch desselben Laufs genau diese Gruppe mit denselben Schlüsseln nach, sperrt ihr tatsächliches Rot.
2. **Hochladen** · `ui_evidence.py` Z. 288 und 837, `ui.yml` Z. 1525, 1527, 1569 und 1579. Der gespeicherte Testschritt aus
   `b53/testflight-46803029597.json` ist rot, der Upload läuft. Die Freigabe wartet jetzt auf das Jobende und die Logprüfung.
   Bei beiden Testschritten auf dem Mac kann der Testschritt selbst grün sein. Ergebnis- und Video-Upload, Mac-Verlust nach dem Test,
   fehlgeschlagene Sammlung sowie ein aus dem ersten Versuch kopierter Gruppenjob sind separat geprüft.
3. **Abbruch** · `ui_evidence.py` Z. 331 und 341. Das Log endet vor `UI_RESULT`. Die neue Prüfung erkennt den harten Hänger,
   den Main Thread Checker, das rote Qualitätstor und den SwiftUI-Navigationsfehler. Ein späteres Grün derselben Schlüssel reicht nicht.
   Grundlage ist unter anderem das gekürzte Protokoll `hang_gate/red-gate-proof-48641979696.txt`.
4. **Linux** · `earlier_attempts.py` Z. 156, `linux_gate.py` Z. 155. Der Schritt aus `kurzbefund/jobs-48251522500.json` scheitert,
   der Job lädt noch hoch und wird anschließend abgebrochen. Der Fehler sperrt bereits beim Hochladen und bleibt danach erhalten.
   Auch die letzte Prüfung vor dem Upload erfasst ihn. Ein laufender oder übersprungener Test bleibt ohne Rot.
5. **Berichte** · `ui_tests.py` Z. 2825, 2902 und 3091. Das Mac-Protokoll zeigt 12.111 ms Stillstand. Simulierter Platzmangel
   beim ersten oder zweiten Bericht ergab trotz Hänger `UI_RESULT device pass`. Jetzt folgt `fail`.
   Auch wenn eine Auswertung ganz ausfällt, zählt der Befund der anderen. Ein reiner Berichtsfehler bleibt eine Warnung.
6. **Handstart** · `owner_gate.py` Z. 407, 475 und 596. Push 10 ist grün, Handstart 11 auf demselben `main` rot.
   Das kleine Tor übernimmt Lauf 10 nicht mehr. Die letzte Prüfung und das Owner-Tor ohne ausdrückliche Annahme sperren.
   Ein grüner Handstart liefert weiterhin keine Grundlage für die Übernahme.
7. **Lasttest** · `core_parts.py` Z. 48 und 92. Der Test zeichnet die drei von `core_parts.test` erzeugten Swift-Befehle auf.
   Alle behalten den Filter `LoadTests`. Wie im Nachtlauf erzwingt nun jeder Befehl die serielle Ausführung.
   Im [Lastjob des Ausgangsstands](https://github.com/fuxinger/albumist-ios/actions/runs/52874883799/job/163689141571)
   überlappten sich zwei Messreihen rund 22,24 Sekunden. Beide bestanden. Ein dadurch verursachter Testfehler ist nicht belegt.

## Gegenproben und Grenzen

In `test_ui_evidence.py` lieferten vor und nach 02 alle drei Fälle ausdrücklich `none` (kein Ergebnis).

- `test_no_mac_is_no_result` verwendet einen gespeicherten Job ohne Mac aus PR 74.
- `test_a_simulator_that_never_booted_is_no_result` lässt den Simulatorstart scheitern.
- `test_cancel_before_the_first_test_is_no_result` bricht vor dem ersten Test ab.

Kein Fund aus Paket 1 entfiel. Keine Zeitgrenze, kein Recht und kein Workflow wurde geändert. Es gibt keine neuen Wiederholungen oder Macs.
Die Prüfung und Übernahme in die App stehen aus. Im App-Repo habe ich nichts geändert und keinen Lauf gestartet oder abgebrochen.

**Wo ich unsicher bin.** Die zeitliche Folge der GitHub-Antworten, Abbrüche und Schreibfehler ist lokal nachgestellt.
Die Sperre greift erst, wenn GitHub den Schritt zeigt. Während des Uploads kann sie auch einen später entlasteten Lauf aufhalten.
Ein verlorener Mac-Befund kann offen bleiben, bis ein Gruppenjob ihn auswertet. Die zusätzliche API-Last durch Handstarts ist ungemessen.
Echte Mac-, Simulator- und Swift-Läufe nach der Änderung habe ich nicht ausgeführt. Ob die serielle Lastmessung unter den bestehenden
Zeitgrenzen auf sehr langsamen Maschinen durchläuft, bleibt offen.
