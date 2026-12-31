# Stand `b7052d9c84f130f05fbad7c3ce06b92ec70364a9` · Teil 21 · Paket 3

**Direkte Wege und Release.** Alle acht Fehler aus Teil 20 ließen sich nachstellen.
Patches 01 bis 08 vom Hauptordner von `fuxinger/albumist-ios` aus nacheinander mit `git apply` anwenden.
Die Fundnummern beziehen sich auf Teil 1 oder 2 von Teil 20. Die Tests stehen in `.github/scripts/tests/`.

| Patch | Fund | Test (Datei und Name) | ohne Korrektur | mit Korrektur | was sich ändert |
|---|---|---|---|---|---|
| 01 | 1 Nr. 8 | `test_ci_gate.py` · `test_a_green_pull_request_mac_is_not_proof_for_the_head_commit` | rot (frei) | grün (gesperrt) | PR-Mac reicht nicht. |
| 02 | 1 Nr. 9 | `test_ci_gate.py` · `test_reds_and_repeats_on_later_pages_still_block_the_tag` | rot (Tag frei) | grün (gesperrt) | Alle Seiten zählen. |
| 03 | 1 Nr. 10 | `test_time_limit_rule.py` · `test_a_workflow_comment_cannot_hide_a_longer_limit` | rot (0) | grün (1) | Auch mit Kommentar Eintrag nötig. |
| 04 | 1 Nr. 11 | `test_only_testing.py` · `test_a_real_test_cannot_hide_a_helper_or_a_wrong_signature` | rot (0) | grün (1) | Test und Signatur prüfen. |
| 05 | 1 Nr. 12 | `test_workflows.py` · `test_a_full_hand_start_rechecks_linux_after_the_queue` | rot (0) | grün (1) | Linux-Rot stoppt vor dem Mac. |
| 06 | 2 Nr. 2 | `test_small_gate.py` · `test_an_unsettled_mac_blocks_the_direct_upload` | rot (0) | grün (1) | Direkt-Upload stoppt bis zur Klärung. |
| 07 | 2 Nr. 3 | `test_fast_gate.py` · `test_undo_selection_blocks_fast` | rot (0) | grün (1) | Beide Aufrufer sperren das schnelle Tor. |
| 08 | 2 Nr. 12 | `test_release_notes.py` · `test_release_file_fits` | rot (214.750) | grün (1.439) | Auszug und Link zum Commit. |

## Nachweis

App-Commit `b7052d9c84f130f05fbad7c3ce06b92ec70364a9`. Lokal in getrennten Kopien ohne Git-Remote geprüft.
Rot und grün bezeichnen den Test. Exit 1 bedeutet hier, dass das geprüfte Skript den falschen Weg sperrt.

Vorher mit `python3 .github/scripts/script_tests.py`

```text
SCRIPT_TESTS: 89 files, 2405 tests green, 9 at once, 20 s, slowest test_workflows.py 20 s, red: none
```

Nachher mit demselben Befehl, nur Paket 3

```text
SCRIPT_TESTS: 90 files, 2420 tests green, 9 at once, 22 s, slowest test_workflows.py 22 s, red: none
```

Zusätzlich mit allen 23 Patches aus den Paketen 1, 2 und 3 in dieser Reihenfolge auf demselben App-Commit

```text
SCRIPT_TESTS: 90 files, 2471 tests green, 9 at once, 39 s, slowest test_workflows.py 38 s, red: none
```

- Für jeden Patch zuerst nur die Tests auf den Stand nach dem vorigen Patch angewandt, dann die Korrektur.
  13 neue Testmethoden wechselten von rot zu grün. Eine Gegenprobe in 03 war durchgehend grün.
  `test_core_parts.py` Z. 268 erbt den Test aus 06 und führt ihn mit geteilten Kerntests aus. Daher 15 zusätzliche Testfälle.
- Alle acht mit `git diff` erzeugten Patches bestanden einzeln `git apply --check` und ließen sich der Reihe nach anwenden.
  Beide Prüfwege ergaben denselben Git-Baum. `git diff --check` und `time_limit_rule.py` gegen die Basis bestanden.

## Nachgestellte Abläufe

Zeilen im App-Commit vor der Korrektur. Python-Dateien liegen unter `.github/scripts/`, Abläufe unter `.github/workflows/`.

1. **Tag und Commit.** `ci_gate.py` Z. 145 und 151, `release.yml` Z. 51. Der Push überspringt den Mac, die volle UI-Prüfung ist grün.
   Der PR hat denselben Kopf, testet aber den Merge. Mit dem gespeicherten grünen PR-Mac aus `tests/fixtures/a100-queue` gab das Tor das Tag frei.
   Jetzt braucht es den grünen Mac aus einem Push oder Handstart auf dem Commit. PR-Rot und Wiederholung sperren weiter.
2. **Lauf 31.** `ci_gate.py` Z. 101, 113 und 162. Die neuesten 30 Läufe verdeckten den ältesten mit Versuch 2.
   Auch bei 101 Läufen sperren jetzt der zweite Versuch oder Rot im ältesten Lauf, für CI wie UI. Lücken, doppelte IDs und wechselnde Anzahlen sperren.
3. **Zeitgrenze.** `time_limit_rule.py` Z. 133. Im Test-Repository steigt die Frist von 5 auf 10 Minuten.
   Der lange Kommentar ließ den Prüfer die Zuordnung verwerfen. Jetzt meldet er 300 auf 600 Sekunden und verlangt den Eintrag.
   `test_a_new_timeout_cannot_steal_a_match_from_a_longer_one` sichert zusätzlich die schon richtige Zuordnung bei einer neu eingefügten Zeile.
4. **Mac-Probe.** `only_testing.py` Z. 40, `App/AlbumistTests/ScreenImageTests.swift` Z. 95, 167 und 232.
   Neben `theRunDrawsInItsOwnLanguage()` gingen die Hilfsfunktion `checkSkipInReach(_:)` und `mainScreens()` durch.
   Jetzt scheitert die Namensliste vor dem Bau. `mainScreens(_:)` und die richtigen Parameternamen in Erweiterungen bestehen.
5. **Handstart.** `ui.yml` Z. 361, 368, 397 und 403. Aus den gespeicherten Linux-Daten zu `be07af56` ist der Lasttest nachgebildet.
   Er läuft beim ersten Blick noch und wird während der Warteschlange rot. Der volle Handstart prüft danach die Kerntests desselben Commits
   mit `--wait 0` erneut und scheitert vor dem Mac. Bei übersprungener Warteschlange entfällt der zweite Blick wie bisher.
6. **Direkt-Upload.** `owner_gate.py` Z. 574 und 585, `ui_evidence.py` Z. 1190, `testflight.yml` Z. 830 und 1024.
   Lauf 7 ist grün. In Lauf 8 ist `Upload results (1)` erfolgreich beendet, während der Mac noch die zweite Gruppe prüft.
   Das Tor sperrt nun mit `UI red not settled`, auch bei angenommenem CI-Rot. Nach Klärung entscheidet das benannte Gruppenergebnis.
7. **Albumwahl.** `fast_gate.py` Z. 50, 71 und 97. Unter `App/Albumist/Views/` wählen `AlbumsView.swift` Z. 228, 240 und 258
   sowie `Albums/AlbumTiles.swift` Z. 90 das Album für `ManagedAlbumsView.swift` Z. 133.
   Jede der beiden einzelnen Änderungen seit `build-137` kam durch. Beide sperren jetzt wie der Empfänger. Der bestehende Schalter bleibt unverändert.
8. **Versionsnotiz.** `release_notes.py` Z. 27 und 31, `release.yml` Z. 68 und 72. Die Originaldatei für 0.1.0 ergab 214.750 Zeichen.
   Bei [125.000 Zeichen](https://github.com/cli/cli/issues/7705) einschließlich der Schlusszeile bleibt der Text unverändert.
   Darüber wählt das Skript den ersten Listeneintrag je Rubrik, sofern er passt, und verlinkt auf den Changelog des Release-Commits.
   Mit den Umgebungswerten für dieses Repo und diesen Commit hat der Auszug vier Einträge und 1.439 Zeichen.

## Was offen bleibt

Keinen Fund aus Paket 3 weggelassen. Kein Tor gelockert, keine Zeitgrenze erhöht, keinen Test abgeschaltet und keine weiteren Macs,
Wiederholungen oder Rechte eingerichtet. Im App-Repo nichts geändert und dort weder einen PR geöffnet noch einen Lauf gestartet oder abgebrochen.

- **GitHub.** Die Antworten sind gespeicherte Daten und gezielt nachgestellte Fälle. Die Seiten bilden keine atomare Momentaufnahme.
  Ein von GitHub noch nicht gemeldeter Befund ist unsichtbar. Für das frühere Zeitfenster vor dem Upload-Signal ergänzt Paket 1 die Prüfung aus 06.
- **Quelltext.** Die Zeitregel vergleicht feste Werte im selben Diff-Block. Mehrere gleichzeitig umgebaute Schritte können mehrdeutig bleiben.
  Der Abgleich mit `test_summary.swift_test_names` ergab dieselben Namen je Datei, insgesamt 361 Swift-Testfunktionen.
  Unbekannte Swift-Syntax oder bedingte Kompilierung können vom tatsächlichen Xcode-Inventar abweichen.
- **Versionsnotiz.** Der Auszug folgt den heutigen Rubriken mit Bindestrich-Listen und eingerückten Folgezeilen.
  Passt kein solcher Eintrag, bleiben Versionsangabe und Link. Die Auswahl ist mechanisch und bewertet die Wichtigkeit der Änderungen nicht.
- **Nicht ausgeführt** wurden echte GitHub-Abläufe der App, Mac- oder Xcode-Proben, Uploads, Tag-Erstellung und Veröffentlichung.
  Die unabhängige Prüfung und Integration in die App stehen aus.
