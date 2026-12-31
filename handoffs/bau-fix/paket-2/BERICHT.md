# Stand `b7052d9c84f130f05fbad7c3ce06b92ec70364a9` · Teil 21 · Paket 2

**Sieben bestätigte Fehler, sieben Korrekturen und ein eigener Patch für die offene Frage zur Mac-Zuteilung.**
Die Patches 01 bis 08 sind in dieser Reihenfolge vom Hauptordner von `fuxinger/albumist-ios` aus anwendbar.

| Patch | Fund | Test (Datei und Name) | ohne Korrektur | mit Korrektur | was sich ändert |
|---|---|---|---|---|---|
| 01 | 2 Nr. 4 | `test_owner_gate.py` · `test_automatic_order_rechecks_tags_after_a_manual_build` | rot (0) | grün (1) | Zweitauftrag stoppt. |
| 02 | 2 Nr. 5 | `test_owner_gate.py` · `test_upload_without_tag_stops_both_automatic_decisions` | rot (Start) | grün (Stopp) | Versand zählt ohne Tag. |
| 03 | 2 Nr. 6 | `test_upload_mac.py` · `test_a_failed_cleanup_keeps_the_upload_but_stays_red` | rot (0) | grün (2) | Apple und Tag folgen. |
| 04 | 2 Nr. 7 | `test_linux_upload.py` · `test_after_a_lost_answer_send_marks_the_earlier_upload` | rot (nur sent) | grün (recovered) | Herkunft stimmt. |
| 05 | 2 Nr. 9 | `test_unsigned_archive.py` · `test_no_reusable_archive_without_symbols` | rot (bereit) | grün (abgelehnt) | Kein Archiv ohne Symbole. |
| 06 | 2 Nr. 10 | `test_mac_keep.py` · `test_the_last_mac_can_take_over_an_abandoned_archive` | rot (nein) | grün (ja) | Freier Mac kann übernehmen. |
| 07 | 2 Nr. 11 | `test_archive_source.py` · `test_the_search_has_its_own_budget_after_a_late_start` | rot (360 s) | grün (420 s) | Archiv gefunden. |
| 08 | 3 offen | `test_mac_keep.py` · `test_two_successful_takes_cannot_start_the_same_work` | rot (2) | grün (1) | Ein Mac je Arbeit. |

Die Fundnummern beziehen sich auf Teil 20. Die Farben gelten für die Tests. Die Klammern zeigen die Entscheidung der Bau-Strecke.
Bei 01 ist 0 die Freigabe und 1 die Sperre. Bei 03 steht die Zahl der Folgejobs, bei 08 die der Macs mit derselben Zusage.

## Prüfung und Anwendung

Basis war [main bei b7052d9c](https://github.com/fuxinger/albumist-ios/commit/b7052d9c84f130f05fbad7c3ce06b92ec70364a9).
Alle Zeilen beziehen sich auf diesen Stand. Skripte liegen in `.github/scripts/`, Tests in `.github/scripts/tests/` und Abläufe in `.github/workflows/`.

`python3 .github/scripts/script_tests.py` vor der ersten Änderung

```text
SCRIPT_TESTS: 89 files, 2405 tests green, 9 at once, 21 s, slowest test_workflows.py 21 s, red: none
```

Derselbe Befehl nach Paket 2 allein

```text
SCRIPT_TESTS: 89 files, 2427 tests green, 9 at once, 23 s, slowest test_workflows.py 22 s, red: none
```

Alle acht Haupttests scheiterten vor ihrer Korrektur an einer konkreten falschen Antwort. Danach bestanden sie.
Die Tests prüfen Originalfunktionen und Ablaufdateien. Wo gespeichert, sind echte Ausgaben eingespielt.
Zeitpunkte, Ausfälle, Antworten von Apple und konkurrierende Aufrufe sind in den Tests lokal nachgestellt.

Jeder Patch entstand mit `git diff`. In einer frischen Kopie habe ich je Patch erst die Tests angewendet, diese einzeln ausgeführt
und dann die Korrektur eingespielt und dieselben Tests wiederholt. Bei 19 Prüfungen war vorher eine Aussage falsch.
Vier zusätzliche Tests für die neue Zuteilung benötigen die erst mit 08 hinzugefügten Funktionen oder den neuen Befehl.
Sie zählen nicht als Beleg für den ursprünglichen Fehler. Danach bestanden alle 23 einzeln geprüften Methoden.
Eine davon ersetzt die frühere Erwartung, dass ein fehlerhafter Symbolexport trotzdem weiterläuft.

In einer zweiten Kopie bestanden alle acht Patches nacheinander `git apply --check` und `git apply`. Beide Wege ergaben denselben Git-Baum.
`git diff --check` war sauber. Das temporäre Verzeichnis lag außerhalb der Kopien.
Auch Paket 1 aus [PR 215](https://github.com/fuxinger/Albumist-Research/pull/215) und danach Paket 2 ließen sich gemeinsam anwenden.

```text
SCRIPT_TESTS: 89 files, 2456 tests green, 9 at once, 22 s, slowest test_workflows.py 22 s, red: none
```

## Durchgespielte Abläufe

1. **Handstart vor der Automatik** · `daily_build.py` Z. 128 und 134, `testflight.yml` Z. 231 und 292.
   Die Automatik entscheidet sich für einen Build. Der Handstart kommt ihr zuvor und hinterlässt `build-57`.
   Die Prüfung von `build-58` allein gab frei. Beide Automatiken setzen jetzt `automatic=true`. Innerhalb der gemeinsamen
   Warteschlange vergleicht der Auftrag die App erneut mit den Tags. Der direkte Handstart behält sein bisheriges Verhalten.
2. **Apple hat den Build, der Tag fehlt** · `daily_build.py` Z. 141, 146 und 153. Im gespeicherten Ablauf
   `testflight-46938410115.json` gelingt der Versand. Im Test scheitert der Tag trotz positiver Apple-Antwort.
   Auch bei Owner-Builds und nach reinen Teständerungen sperrt der frühere Versand nun beide automatischen Entscheidungen.
   Die Prüfung liest auch ältere Seiten und frühere Versuche. Eine offene Versandantwort sperrt. Ein am Tor gescheiterter
   Owner-Build ohne Versand lässt den Tagesbuild weiterhin zu.
3. **Aufräumen nach Versand** · `testflight.yml` Z. 881, 1070, 1461 und 1529, `earlier_attempts.py` Z. 234 und 248.
   Erst nach erfolgreichem Upload scheitert `Remove keys`. Der Job bleibt rot. Mit belegtem Versand dürfen Apple-Prüfung und
   Tag trotzdem folgen. Die Auswertung früherer Versuche meldet den Versand und blockiert ein erneutes Senden.
   Ein Fehler am Tor oder im Versand reicht für keinen der beiden Folgejobs.
4. **Antwort verloren** · `linux_upload.py` Z. 1049 und 1051, `testflight.yml` Z. 1543 und 1556.
   Versuch 1 sendet, Versuch 2 findet die Nummer bei Apple. Insgesamt wird einmal gesendet.
   Der Test führt die Shell-Befehle für Zusammenfassung und Tag mit einem lokalen Ersatz für `gh` aus.
   Selbst bei einem Tag in Versuch 3 steht dort „früher gesendet, in Versuch 2 bestätigt“. Das später gebaute Archiv wird nicht als Quelle genannt.
5. **Unbrauchbares Archiv** · `unsigned_archive.py` Z. 133, 165 und 169, `archive_source.py` Z. 33, `ui.yml` Z. 1796.
   Xcode meldet Erfolg. Der Symbolexport schlägt fehl, schreibt keine Datei oder nur eine leere.
   In allen drei Fällen entfällt die Übergabe. Die Änderung am Bauskript ändert den Rezeptschlüssel. Alte Pakete des früheren
   Rezepts sperren den Neubau unter dem neuen Schlüssel nicht. Der Vergleich mit Apples letztem Build bleibt bestehen.
6. **Verwaiste Startmarke** · `mac_keep.py` Z. 178 und 183, `ui.yml` Z. 1773 und 1796.
   Der erste Mac hat die Marke gesetzt, sein Upload scheitert und sein Job endet. Der letzte aktive Mac findet alle
   Gruppenergebnisse und kein Archiv. Er kann die Marke weiterverwenden, auch in Versuch 2. Fehlt der Nachweis über den
   früheren Besitzer, läuft noch ein anderer Mac oder ist das Archiv doch vorhanden, gibt es keine Übernahme.
7. **Späte Archivsuche** · `archive_source.py` Z. 93 und 101, `archive_early.py` Z. 43 und 79.
   Die Suche beginnt 24 Minuten nach der Marke. In Minute 30 brach sie ab, in Minute 31 ist das Paket da.
   Die Suche findet es nach sieben Minuten. Die bestehenden 30 Minuten zählen ab Suchbeginn.
   Eine zweite Startmarke verlängert die Frist nicht. Der zweite Test stoppt nach 1.800 Sekunden statt nach 1.860.

## 08 · Kann ein Artefaktname die Arbeit exklusiv zuteilen?

**Die bisherige Zuteilung kann die Einmaligkeit nicht selbst sicherstellen.** Ob GitHub bei der damaligen Probe zwei
gleichzeitige Uploads im selben Versuch angenommen hat, bleibt unbelegt.

- `mac_keep.py` Z. 12 und 159 sowie `docs/TESTFLIGHT.md` Z. 2374 setzen die Ablehnung des zweiten Uploads voraus.
  `test_mac_keep.py` Z. 84 baut diese Ablehnung in die Nachbildung ein. `ui.yml` Z. 1442, 1448 und 1453 stützt sich darauf.
- `docs/TESTFLIGHT.md` Z. 1235, `upload_mac.py` Z. 18 und [PR 238](https://github.com/fuxinger/albumist-ios/pull/238)
  berichten vom Gegenbeispiel. Die gespeicherten Daten in `fixtures/upload-mac/probe.json` dokumentieren die spätere Auswahl
  anhand der Jobs. Die Annahmezeitpunkte zweier gleichnamiger Uploads sind darin nicht belegt.
- Die [eingesetzte Action][action] verlangt eindeutige Namen und beschreibt Konflikte. Daraus folgt keine Zusage
  für die hier benötigte Sperre bei gleichzeitigem Zugriff.
- Im Test erhalten zwei Macs denselben Stand vor dem Hochladen. Beide bekamen vom echten `ask` den Bau und dieselbe erste Gruppe.
  Unter der Annahme zweier erfolgreicher Uploads hätte das erste Grün `settled` in Z. 215 beendet. Bei einem erst danach
  eintreffenden Rot hilft die richtige Auswahl in Z. 431 der schon heruntergeladenen Momentaufnahme nicht mehr.

**Korrektur.** Der vorhandene Linux-Job `mac-results` vergibt pro Versuch einmal den Bau und einmal den Gruppenplan.
Die Namen transportieren die Entscheidung dieses einen Jobs. Die Macs konkurrieren nicht mehr um denselben Namen.
Der Leseversuch ohne eindeutigen Auftrag führt zu keiner eigenmächtigen Zuteilung. Ein einzelner Mac kann weiterhin alles erledigen.
Für das Archiv hat der Mac der kürzeren Gruppe Vorrang. Ein Fehler der Zuteilung darf die Auswertung früherer Ergebnisse nicht verdecken.

Zusätzlicher Leseabgleich mit [UI-Lauf 52896811600](https://github.com/fuxinger/albumist-ios/actions/runs/52896811600).
Beide Jobs starteten um 03:51:58 UTC. „What is still to do“ begann bei Mac 2 um 03:54:17 und bei Mac 1 um 03:55:49.
Die 92 Sekunden Abstand stecken als Fall im Test. Der Auftrag setzt die tatsächliche Bereitschaft nach der Einrichtung voraus.

[action]: https://github.com/actions/upload-artifact/blob/cf430e030ddbb5b0abf93d22962f4752f3646cd9/README.md#L255-L273

## Was offen bleibt

Keinen Fund aus Paket 2 weggelassen. Keine Zeitgrenze erhöht, keinen Test abgeschaltet und keine weiteren Macs, Rechte oder
Wiederholungen eingerichtet. Im App-Repo habe ich nichts geändert, keinen PR geöffnet und keinen Lauf gestartet oder abgebrochen.

- **Live nicht ausgeführt.** Xcode, echte Macs, GitHub-Auftragsvergabe, Upload, Apple-Bestätigung und Setzen des Tags.
  Die zusätzliche API-Last der Automatik und die Laufzeit im neunminütigen Setup-Job sind ungemessen.
  Fehlen sowohl der Tag als auch der frühere Lauf außerhalb der Aufbewahrung, ist der Versand daraus nicht mehr erkennbar.
- **Verfügbarkeit.** Bei 08 sind es wie bisher fünf Leseversuche im Abstand von 15 Sekunden.
  Braucht Linux oder die Sichtbarkeit seines Auftrags länger, kann ein Mac nach rund 60 Sekunden ohne Arbeit rot enden.
  Fällt ein eingeteilter Mac aus, gibt es im selben Versuch keine zweite Vergabe seiner Testgruppe.
- **Archiv.** Mindestens eine nicht leere reguläre Symboldatei ist verlangt. Ob jede UUID vertreten ist, prüft 05 nicht.
  Die Startmarke und ein noch laufender Gesamtworkflow beweisen nicht, dass der Mac noch baut. Dann kann 07 die vollen 30 Minuten warten.
- **Weitere Fehler nach dem Versand.** 03 behandelt den Fehler von `Remove keys` nach dem grünen Upload-Schritt.
  Scheitert zuvor schon das Schreiben der Zusammenfassung (`linux_upload.py` Z. 1078), kann die Bestätigung weiterhin fehlen.
  Scheitern Aufräumen und Tag zusammen, kann ein gemeinsamer Neustart an der Versandsperre hängen. Diese Kombinationen sind
  aus dem Code abgeleitet und hier nicht als eigene Fehler nachgestellt. Der tatsächliche Sendeversuch bleibt bei 04 unbekannt.

Die unabhängige Prüfung und Integration in die App stehen aus.
