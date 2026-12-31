# Stand `b7052d9c84f130f05fbad7c3ce06b92ec70364a9` · Teil 21 · Paket 4

**Hänger, Nacht und Warteschlange.** Alle zwölf Funde aus Teil 20 ließen sich nachstellen.
Die Patches 01 bis 12 in dieser Reihenfolge vom Hauptordner von `fuxinger/albumist-ios` aus mit `git apply` anwenden.
Die erste Zahl unter „Fund“ bezeichnet den Teil von Teil 20. Die Tests liegen in `.github/scripts/tests/`.
Rot und grün bezeichnen den Test. Die Angaben in Klammern beschreiben das geprüfte Verhalten.

| Patch | Fund | Test (Datei und Name) | ohne Korrektur | mit Korrektur | was sich ändert |
|---|---|---|---|---|---|
| 01 | 1 Nr. 3 | `test_hang_late.py` · `test_rounding_the_stall_start_cannot_hide_our_stack` | rot (0) | grün (1) | Eigener Hänger bleibt sichtbar. |
| 02 | 3 Nr. 1 | `test_conductor.py` · `test_an_early_takeover_keeps_the_cancelled_nights_red` | rot (0) | grün (1) | Rot vor Abbruch zählt. |
| 03 | 3 Nr. 2 | `test_speed.py` · `test_green_does_not_cover_a_later_red_measurement` | rot (300 s erlaubt) | grün (zu langsam) | Messjob zum Urteil. |
| 04 | 3 Nr. 3 | `test_speed.py` · `test_the_seventh_green_night_on_page_two_still_counts` | rot (6 Nächte) | grün (7) | Folgeseite zählt. |
| 05 | 3 Nr. 4 | `test_kennzahl.py` · `test_a_repeated_green_run_cannot_hide_the_warning` | rot (ok) | grün (OVER) | Pro Versuch einmal zählen. |
| 06 | 3 Nr. 6 | `test_ui_supersede.py` · `test_only_its_own_pr_can_lose_a_run` | rot (5 Ziele) | grün (1) | Nur der eigene PR weicht. |
| 07 | 3 Nr. 7 | `test_ui_tests.py` · `test_stress_deadline_reaches_the_retry` | rot (0) | grün (75) | Kein Neustart nach Fristablauf. |
| 08 | 3 Nr. 8 | `test_conductor.py` · `test_a_night_restarted_during_a_long_rest_gives_way` | rot (kein Blick) | grün (03:35) | PR hat Vorrang. |
| 09 | 3 Nr. 9 | `test_conductor.py` · `test_a_failed_read_before_a_cancel_does_not_count_as_a_request` | rot (0) | grün (1) | Ein Abbruch nach Lesefehler. |
| 10 | 3 Nr. 10 | `test_requeue_no_runner.py` · `test_a_lost_mac_starts_at_the_place_check` | rot (direkt) | grün (Platzprüfung) | Erst Belegung prüfen. |
| 11 | 3 Nr. 11 | `test_mac_places.py` · `test_a_low_reserve_expires_at_github_reset` | rot (180 min) | grün (2 min) | Neue Restzahl nach Rücksetzung. |
| 12 | 3 Nr. 12 | `test_speed.py` · `test_only_core_needs_no_simulator` | rot (mit iOS) | grün (ohne iOS) | Kernlauf braucht nur Xcode. |

## Nachweis

App-Commit `b7052d9c84f130f05fbad7c3ce06b92ec70364a9`. Lokal in getrennten Kopien ohne Git-Remote geprüft.

Vorher mit `python3 .github/scripts/script_tests.py`

```text
SCRIPT_TESTS: 89 files, 2405 tests green, 9 at once, 23 s, slowest test_workflows.py 23 s, red: none
```

Nachher mit demselben Befehl, nur Paket 4

```text
SCRIPT_TESTS: 89 files, 2424 tests green, 9 at once, 39 s, slowest test_workflows.py 35 s, red: none
```

Zusätzlich mit allen 35 Patches aus den Paketen 1 bis 4 in dieser Reihenfolge auf demselben App-Commit

```text
SCRIPT_TESTS: 90 files, 2490 tests green, 9 at once, 40 s, slowest test_workflows.py 35 s, red: none
```

- Je Patch erst die neuen Tests allein auf dem Stand nach dem vorigen Patch, dann dieselben Tests mit der Korrektur.
  Alle 19 neuen Testmethoden scheiterten zuerst an einer Erwartung und bestanden danach. Die Tabelle nennt je Fund einen Haupttest.
- In einer weiteren Kopie für jeden Patch `git apply --check` und `git apply`. Beide Wege ergaben denselben Git-Baum.
  Die ersten 23 Patches für die gemeinsame Probe stimmen mit den Dateien in Research überein.
- `git diff --check` und `time_limit_rule.py` gegen die Basis bestanden. Die beiden Ablaufdateien zusätzlich als YAML verglichen.
  Rechte, Jobs, Rechner, Abhängigkeiten, Zeitgrenzen und `continue-on-error` sind unverändert. Die geänderten Shell-Befehle bestanden `bash -n`.

## Nachgestellte Abläufe

Zeilen im App-Commit vor der Korrektur. Python-Dateien unter `.github/scripts/`, Abläufe unter `.github/workflows/`.
Zeiten der Taktgeber-Tests in UTC. Alle Start- und Abbruchanforderungen wurden lokal aufgezeichnet, keine davon an GitHub gesendet.

1. **Rundung.** `ui_tests.py` Z. 2455, 2457, 2474 und 2634. In `late-undo-52297111376.txt` nur die Dauerzeile von 47,8 auf 47,9 s verschoben.
   Der 15.030-ms-Hänger fiel heraus. Jetzt zählen die Stapel bei 2, 5 und 10 s. Umgekehrt bleibt der vollständig belegte Metal-Fall
   aus `shader-undo-51352477410.txt` auch mit 37,6 statt 37,5 s eine Systemwartezeit. Bei mehrdeutiger Zuordnung greift diese Ausnahme nicht.
   Ein weiterer Test kombiniert zwei gleich lange Hänger. Die Metal-Probe des zweiten darf 75,8 % CPU des ersten nicht entkräften.
2. **Frühe Übernahme.** `conductor.py` Z. 582 und 699. Übergabe für 04:50, Ersatz bereits um 02:05.
   Vor dem Abbruch um 02:40 liegt ein rotes UI-Protokoll vor, der Ersatz besteht. Jetzt erscheint genau ein `CONDUCTOR_NIGHT_RED`.
   Auch die Übernahme um 02:55 nach dem Abbruch ist mit einem gespeicherten Lauf geprüft.
3. **Versuche.** `speed.py` Z. 97, 100 und 101. Erst 150 s mit grünem Urteil, dann 400 s mit rotem. Der nächste Wert 300 s
   bestand gegen 320 s. Mit dem passenden Messjob beträgt der Median 150 s und die Grenze 240 s. Bei mehreren möglichen Jobs
   muss das grüne Urteil den gelesenen Job über `SPEED_JOB` belegen, auch wenn nur das Urteil erneut lief.
4. **Historie.** `speed.py` Z. 104 und 107. Nach 44 roten Nächten lag der siebte grüne Wert auf Seite zwei.
   Statt „6 von 7“ ergibt sich wieder 300 s über 240 s. Bis zu 14 frühere Werte je Messgröße von derselben Maschine zählen.
   Fehlende oder widersprüchliche Seiten und ein erschöpftes Abrufbudget sperren den Vergleich.
5. **Kennzahl.** `flaky_history.py` Z. 185 und 187, `kennzahl.py` Z. 169, 185 und 287.
   Zeile 100 steht auf beiden Seiten. Aus 11 von 110 wird wieder 11 von 109. Die Warnung erscheint und die Liste ist als
   unvollständig markiert. Die Jobs jeder Lauf-ID werden einmal gelesen, ihre Versuche bleiben einzeln erhalten.
6. **Fremder PR.** `ui_supersede.py` Z. 98, 102 und 126. Ein eigener, ein fremder und drei unklare Läufe teilen sich den Kopfzweig.
   Bei „Ready“ und beim nächsten Push blieb im Aufzeichner jeweils nur der eigene eindeutig zugeordnete Lauf als Abbruchziel.
7. **Härtetest.** `ui-stress.yml` Z. 267, 273 und 275, `ui_tests.py` Z. 2159 und 2166.
   Ein Ausfall von `testmanagerd` in Minute 47 ließ den nächsten Versuch trotz der Grenze von 48 Minuten zu.
   Die vorhandene Zeitprüfung überspringt ihn jetzt schon vor dem Löschen des Simulators. Exit 75 bedeutet kein Testergebnis.
   Die Shell-Prüfung akzeptiert einen Erfolg eine Sekunde vor der Grenze und weist ihn ab der Grenze mit `UI_RESULT stress fail` zurück.
   Auch 130 Minuten und die Deckelung auf 130 wurden geprüft.
8. **Nacht in der Pause.** `conductor.py` Z. 719, 722 und 733, `requeue_no_runner.py` Z. 536.
   Der Wächter fordert um 03:30 einen Ersatz für den verlorenen Mac an. Trotz Pause bis 07:00 sieht der Taktgeber um 03:35 nach,
   erkennt den wartenden PR und lässt die eigene Nacht einmal weichen. Das gilt auch bei verlorener Antwort auf die Ersatzanforderung.
9. **Lesefehler.** `conductor.py` Z. 435, 438, 598, 691 und 693. Der letzte Lesezugriff vor dem Abbruch scheitert um 02:20.
   Um 02:25 folgen ein neuer Blick und genau eine Abbruchanforderung. Geht erst deren Antwort verloren, wird sie im selben Job nicht erneut gesendet.
10. **Mac-Platz.** `mac-proof.yml` Z. 104 und 124, `requeue_no_runner.py` Z. 405, 441 und 490.
    Für die gespeicherte Verlustprobe 51125411496 mit nachgebildetem Linux-Vorgänger beginnt der erlaubte Ersatz bei „Mac place“.
    Ein weiterer bestandener Job verhindert diesen Weg. Ohne den Vorgänger stoppt in der historischen Probe ein wartender PR-Mac die Anfrage.
11. **API-Reserve.** `mac_queue.py` Z. 146, 151 und 167, `mac_places.py` Z. 115 und 127.
    Bei 499 übrigen Aufrufen blieb es vor der Korrektur drei Stunden bei einer einzigen Abfrage.
    Mit 999 im neuen Fenster ist der Platz nach zwei beziehungsweise vier Minuten frei, je nach gemeldetem Zeitpunkt.
    Auch der Wechsel während der ersten Abfrage funktioniert. Die Reserve von 500 und die Gesamtgrenze von 1.200 gelten weiter.
12. **Kernlauf.** `nightly.yml` Z. 143, 147, 149, 158 und 209. Bei `only_core=true` prüft der Job die festgelegte Xcode-Version.
    Laufzeit-Download, XcodeGen, App-Projekt und Simulatorwahl entfallen. Kernbau, Kern-, Stress- und Lasttests bleiben.
    Mit App oder ohne gesetzten Schalter bleibt die Simulatorvorbereitung erhalten.

GitHub beschreibt die [Wiederholung abhängiger Jobs](https://docs.github.com/en/rest/actions/workflow-runs)
und den [Rücksetzzeitpunkt des Abruflimits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api).

## Auslassungen und Unsicherheiten

Keinen Fund aus Paket 4 weggelassen. Kein Tor gelockert, keinen Test abgeschaltet und keine weiteren Macs oder Wiederholungen eingerichtet.
Im App-Repo nichts geändert, keinen PR geöffnet und keinen Lauf gestartet oder abgebrochen.

- **Hänger.** Die Zuordnung gleicht höchstens eine Zehntelsekunde aus. Bei Mehrdeutigkeit kann die vorsichtige Wertung ein zusätzliches Rot ergeben.
- **Taktgeber.** Bei früher Übernahme kann derselbe Fehler in zwei Taktgeber-Jobs erscheinen. Nach einer Übernahme erst hinter dem geplanten Ende
  lässt sich eine frühere Lücke aus `since` allein nicht erkennen. Ein Ersatz muss für die nächste Prüfung bereits sichtbar sein.
- **Tempo.** Alte grüne Urteile ohne eindeutige Zuordnung können den Vergleich sperren. Abgelaufene Messprotokolle liefern wie bisher keine Werte.
  GitHub-Seiten zeigen keine gemeinsame Momentaufnahme. Wie viel Zeit eine lange Historie im echten Linux-Job kostet, ist ungemessen.
- **Mac-Plätze.** Die bestehende Belegungsprüfung sieht höchstens 100 Läufe pro Status und 100 Jobs pro Lauf. Die Belegung kann danach wechseln.
  Bei fehlender oder unlesbarer Rücksetzzeit bleibt die Reserve geschützt. Die bisherige Freigabe mit Warnung nach drei Stunden bleibt bestehen.
- **Nicht ausgeführt** wurden echte GitHub- und Mac-Läufe, Simulator-Downloads, Härtetests auf Geräten sowie reale Abbrüche oder Ersatzaufträge.
  Die unabhängige Prüfung und Integration in die App stehen aus.
