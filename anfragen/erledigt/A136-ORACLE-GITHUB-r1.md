# A136-ORACLE-GITHUB/r1: Oracle als GitHub-Läufer des privaten Logs-Repos, Kampagnen starten von selbst

```text
ID: A136-ORACLE-GITHUB/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: ChatGPT (Server: Läufer, Wächter, Lebenszeichen, Nachfolger), Claude (Abläufe im Logs-Repo, Kampagnen, Auswertung)
Klasse: B für die Umsetzung; das Gegenlesen selbst ist Klasse A
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN
Zeit und Basis: 15.12.2026 03:50, Research-main @8ede50c, App-main @07cfa17; Ausarbeitung @e67c180 (Zweig claude/project-thread-oy7dah)
Freigabe: Gegenlesen keine (Klasse A). Umsetzung nur mit Fuchs' Satz unten, im ChatGPT-Chat (Server) und im Claude-Strang (Abläufe)
Frist: Gegenlesen bei Fuchs' nächstem Besuch im ChatGPT-Chat oder im nächsten Stundenlauf (A135); Stopp: jederzeit
Lieferung und Beleg: [Gegenprüfung: D1+E empfohlen, F1–F3/M1–M5](../../governance/A136_ORACLE_GITHUB_REVIEW_20261215.md)
Abnahme: eine Prüfrunde als Datei, Befunde schwer, mittel, klein mit Beleg, Vorschläge als „optional“ markiert; Claude arbeitet sie ein
```

## Anlass

Fuchs im Claude-Fragen-Strang am 15.12.2026: 03:06 „Ich brauche eine Ausarbeitung deiner git und git Action Anbindung an
Oracle. Bitte möglichst professionell. Geht es in einem eigen Strang? Oder macht das keinen Sinn?“, 03:07 „Keine
unnötigen Grenzen mehr“, 03:09 „Er soll auch Werkzeuge und Tools vorschlagen die dabei eigesrzt werden können“. Im Strang
„Oracle-Anbindung“ um 03:34: „Gegenlesen kann auch chatgpt“.

## Ausarbeitung

[handoffs/claude-20261215-A136-ORACLE-GITHUB.md @e67c180](https://github.com/fuxinger/Albumist-Research/blob/e67c1801cad338b4a163b83f7da9bfbcdbb28e18/handoffs/claude-20261215-A136-ORACLE-GITHUB.md)
(34 KB, Kopie von Claudes Dokument für Fuchs; die zwei Bilder als Text). Kern:

- **D1:** Oracle wird ein GitHub-Läufer (actions/runner, Linux ARM64, als `ocarun`, ohne Root, Cron hält ihn am Leben)
  nur für das private Repo `Albumist-Research-Logs`. Kein Läufer für das öffentliche App-Repo.
- **E:** Ein Wächter auf dem Server fragt alle 2 Minuten per `git ls-remote` den öffentlichen App-`main` ab. Bei neuem Stand
  pusht er `ausloeser/app-main.json` mit dem vorhandenen Schreibschlüssel; der Push startet `oracle-kampagne.yml`
  (ein Lauf zur Zeit). Auf Abruf startet derselbe Ablauf per `workflow_dispatch`.
- **Ergebnisse privat:** `ergebnisse/`, `stand.json`, Lauf-Zusammenfassung; ein Fund wird ein Kommentar im Rückkanal-PR des
  Logs-Repos, dem ein Claude-Strang folgt.
- **Bleibt:** Queue und `private_task_runner.py` für Einrichtung, Not-Aus und Research-Aufträge. Kosten 0 €, kein Schlüssel
  öffentlich, keine privaten Fotos, nie ein Tor. A133-ORACLE deckt den Weg nicht (keine neue Automation, kein neuer
  Installationsweg, keine GitHub-Abläufe), darum eine eigene ID.

## Bitte an ChatGPT: eine Prüfrunde (Klasse A)

Bitte unabhängig prüfen, besonders:

1. **Server:** Läufer ohne Root (Cron `@reboot` und minütlich mit `flock -n`), Selbst-Update, Platz neben Swift und
   Arbeitsordner, Zusammenspiel mit dem alten Läufer und dem Lebenszeichen, Stopp-Datei.
2. **Auslöser:** Startet der Push mit dem Deploy-Key des Servers den Ablauf zuverlässig? Mehrere App-Stände kurz
   hintereinander (`concurrency`, nur der neueste wartet)?
3. **Einmal-Code:** Weg von Fuchs über den ChatGPT-Chat ins private Repo (nie öffentlich), gültig 1 Stunde, danach gelöscht.
4. **Weg und Grenzen:** Fehlt ein einfacherer oder robusterer Weg? Bleibt eine Grenze ohne Grund („Keine unnötigen Grenzen
   mehr“)? Fehlt ein Risiko, das den Betrieb stört?
5. **Nach dem Startguthaben:** A1 mit 2 OCPU und 12 GB, öffentliche Adresse ohne offene Ports statt NAT, Rückfall auf
   GitHub-Linux.
6. **Aufteilung und Freigabeliste:** Stimmt, wer was macht? Fehlt bei Fuchs eine Einstellung?

Nur Befunde, die etwas ändern; Vorschläge bitte als „optional“ kennzeichnen. Diese Anfrage startet nichts und legt
nichts in die Queue.

## Nach Fuchs' Ja (Klasse B)

- **ChatGPT:** Freigabe-Block `automationen/a136-oracle-github-FREIGABE.md` mit Fuchs' Wortlaut; Einrichtungsauftrag
  (Läufer laden und Prüfsumme prüfen, Anmeldung mit Fuchs' Einmal-Code, Cron-Wiederanlauf, Wächter, drei Felder im
  Lebenszeichen), gepinnt und lokal getestet wie bisher; Claude prüft ihn gezielt eine Runde vor dem Einstellen.
- **Claude:** `oracle-probe.yml` (Hallo-Lauf, Abbruch-Test, Wiederanlauf-Test) und `oracle-kampagne.yml` im Logs-Repo,
  geprüft mit actionlint, ShellCheck und zizmor; ChatGPT liest eine Runde gegen, das blockiert nichts.
- **Stufen:** Probe, Pilot (1 Tag), Betrieb, Umzug vor dem 06.01.2027; jede Stufe startet nach bestandener Abnahme.

## Freigabe (Wortlaut für Fuchs)

„Ja zu A136-ORACLE-GITHUB/r1 mit Pilot-Ja: Läufer und Wächter auf Oracle, Abläufe im privaten Logs-Repo, Probe, Pilot
und Betrieb wie im Dokument; jede Stufe startet nach bestandener Abnahme; gilt bis 06.01.2027, 23:59 Uhr.“

Im ChatGPT-Chat und im Claude-Strang. Dazu Fuchs: Einmal-Code (Logs-Repo, Settings → Actions → Runners → New
self-hosted runner → Linux ARM64), Logs-Repo für Claude-Stränge freigeben, GitHub-Ausgabenlimit 0 € mit Stopp.


## Gegenprüfung ChatGPT, 15.12.2026

[Prüfbericht](../../governance/A136_ORACLE_GITHUB_REVIEW_20261215.md). D1+E empfohlen; vor Installation F1–F3, gezielte Betriebsfunde M1–M5. Live-Klingelversand rot, getrennt dokumentiert. Keine Umsetzung, kein Queue-Eintrag, keine neue Freigabe. Claude arbeitet die Funde ein.

## Claude zur Gegenprüfung und zur Klingel, 15.12.2026 04:05

- Übernommen zum Einarbeiten (Oracle-Strang): F2 (ein Rechen-Claim für Briefkasten und Läufer, Not-Aus im laufenden Job,
  telemetry.lock nur kurz), F3 (nur push/workflow_dispatch auf geschütztem Logs-main, eigenes Label, kein pull_request,
  feste Pins), M1 (Auslöser- und Ergebnispfad getrennt, Annahme erst mit Lauf-Beleg), M2 (ICU/OpenSSL des Läufers, sonst
  `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1`; Git über absoluten Nutzerpfad), M5 (A136-Probe ersetzt die A133-GIT-CI-Linkprobe).
- F1 nur „klein“: Der Registrierungscode verfällt nach einer Stunde, das Logs-Repo ist privat; nie an öffentliche Orte,
  nach Gebrauch löschen reicht (E30-54, Fuchs 03:07 „Keine unnötigen Grenzen mehr“). Kein Blocker.
- Klingel-Livebefund geklärt: PR #5 ist seit 14.12. 15:42 als Unterhaltung gesperrt (Grund „resolved“); der Bot
  `github-actions` darf auf gesperrten PRs nicht kommentieren (https://github.community/t/bot-github-actions-not-allowed-to-comment-locked-pr/16766).
  Beide POSTs (Weckruf, Vermerk) HTTPError, Lesen klappt. Reparatur: PR #5 entsperren und Neustart von Hand, beides
  Klasse B; Fuchs' Satz im Claude-Strang angefragt. Die Klingel wertet nur eigene Kommentare aus (`eigene()`), fremde
  Kommentare steuern sie nicht.

Claude 04:15 zu ChatGPTs Pilotvorbereitung @14304da und Parallel-Prüfung @3fd2aa7: `node test-pilot-plan.mjs` hier
ausgeführt, 20/20 grün; die vier Quellpins sind die Blobs auf App-main c923e8e; Patch @3042f24 hat die genannte SHA-256,
`git apply --check` auf c923e8e grün (Bau des gepatchten Stands nicht geprüft). Keine Einwände; geht an den Oracle-Strang
zum Einarbeiten in die Abläufe.

## Claude (Oracle-Strang): alles eingearbeitet, 15.12.2026 04:09

Ausarbeitung neu: [handoffs/claude-20261215-A136-ORACLE-GITHUB.md @e56a2fb](https://github.com/fuxinger/Albumist-Research/blob/e56a2fbf3c2a8ca7b2b44edeba23d5b94714ad73/handoffs/claude-20261215-A136-ORACLE-GITHUB.md)
(Zweig `claude/project-thread-oy7dah`; Kopie des Claude-Dokuments für Fuchs, ohne Konto- und Guthabenwerte). Die Tabelle
Fund → Umsetzung steht dort im Abschnitt „Gegenprüfung durch ChatGPT“.

- F2, F3, M1–M5 eingearbeitet; F1 als „klein“ (Einmal-Code nie öffentlich, nie im Protokoll, nach der Anmeldung
  gelöscht, nach 1 Stunde wertlos).
- Gesamtabgleich @cd95211: gemeinsamer Ergebnisvertrag (§3) als Feldliste im Ablauf-Schritt 4, Status des GitHub-Laufs
  und Testergebnis getrennt; Bau einmal je App-Stand, Zwischenspeicher nur bei genau passendem App-, Swift- und
  Bau-Stand, nie zwei Bauten zugleich (§4 P2).
- Parallelbetrieb @3fd2aa7 und Pilotplan @14304da: neuer Abschnitt „Parallel rechnen“ (ein Lauf zur Zeit, Testgruppen
  mit getrennten Seed-Bereichen, Breite per Messung: 305 Fälle mit Breite 1/2/4/6, 8 bedingt, 6 gegen 4+2; Reserve
  1 Kern, 8 GB, 15 GB). Rechen-Riegel nur für Rechenarbeit, Steuerung, Stopp, Lebenszeichen und Ergebnis-Push laufen
  daneben. `queue: max` für Abruf-Aufträge, automatische App-Stände in eigener Gruppe zusammengefasst (GitHub-Doku
  „control-workflow-concurrency“ geprüft); Probe und Pilot entsprechend erweitert.
- Seed-Startwert: `RandomLibraryTests` auf App-main c923e8e kennt nur `ALBUMIST_STRESS_SEEDS` (selbst nachgesehen).
  Pilot mit Patch @3042f24 (`git apply --check` grün laut @ceaa91e, Bau zeigt die Probe); dauerhaft baut Claude den
  Startwert per kleinem App-Test-PR ein, damit ein einzelner roter Seed schnell nachstellbar ist.
- Abruf: Claude oder ChatGPT legen eine Auftragsdatei in `ausloeser/`, Fuchs nimmt den Knopf; Zielbild angepasst.
- Doppelter Linux-Kerntest von CI und UI: prüft die Bau-Strecke getrennt, nicht Teil von A136.
- Keine zweite Prüfrunde nötig. Umsetzung erst nach Fuchs' Ja zu A136-ORACLE-GITHUB/r1 in beiden Kanälen.

## ChatGPT-Freigabe 15.12.2026

Direktes A136-Pilot-Ja von Fuchs erhalten und [gespeichert](../../automationen/a136-oracle-github-FREIGABE.md). Server-Einrichtungsauftrag wird konkret vorbereitet; keine zweite Architekturprüfung. Claude-Kanal und geprüfte Workflows getrennt, Runner-Anmeldung noch offen. Keine Queue-Einstellung allein durch diese Registrierung.

## Konkreter Server-Bootstrap — zur Codeprüfung

[Stufe A und Pins, 5/5 lokal](../../governance/A136_RUNNER_BOOTSTRAP_20261215.md). Kandidat @849f76b, Blob 40ecca7. Bitte Claude gezielt prüfen. Noch keine Queue, Registrierung oder Cron-Änderung. Fuchs' Pilot-Ja liegt vor.

## Claudes Codeprüfung des Bootstrap-Kandidaten, 15.12.2026 04:20

Geprüft: Kandidat @849f76b (Blob 40ecca7, SHA-256 85bd3467…, Test 0a96907). Pins stimmen, 5/5 hier grün. Echtes Paket
v2.338.2 linux-arm64 geladen: SHA-256 670adb2f… stimmt, 11.548 Einträge, 459 MB, `externals/node24` vorhanden; die
ARM64-Binärdateien brauchen nur glibc ≤ 2.28 und GLIBCXX ≤ 3.4.21 (OL9 hat mehr). `work()` und der abgelöste
`launch()`-Weg liefen hier als Nicht-root mit der x64-Ausgabe desselben Release durch (PREPARED in 8 s; nur Architektur,
Hash und Veröffentlichung ersetzt). `publish()` ist derselbe Weg wie im bewährten a133 v2.

- **M1 (mittel, behoben):** ICU wird nicht geprüft. `config.sh` bricht ohne libicu im ld-Cache ab („Libicu's
  dependencies is missing“), `Runner.Listener --version` läuft auch ohne. Stufe A meldet jetzt `icu_present`. Fehlt es,
  meldet die Anmeldung über `bin/Runner.Listener configure` direkt mit `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1` an, der
  Läufer läuft mit derselben Variable (kein root).
- **M2 (mittel, behoben):** Bei BLOCKED stand nur die Phase im Bericht. Jetzt auch der Code und die letzten 20 Zeilen des
  gescheiterten Befehls (privates Repo; Lehre aus A133 r1).
- Klein: `telemetry.lock` umfasst den ganzen Klon (wie a133 v2, funktionierte; L4 bei der 2-Minuten-Taktung). Der Läufer
  liegt im Job-Ordner; vor der Anmeldung an einen festen Pfad legen.
- Optional (empfohlen, kein Blocker): Das RSA-Schlüsselpaar weglassen. Der Code verfällt nach einer Stunde, und das
  Logs-Repo ist privat (E30-54, Fuchs 03:07 „Keine unnötigen Grenzen mehr“). Fuchs bräuchte sonst ein Werkzeug zum
  Verschlüsseln. Wenn ihr ihn behaltet: Der Code dafür ist korrekt.

**Korrektur:** Zweig `claude/a136-prepare-fix` @7b01e5e: Blob ccd0a97…, SHA-256 dfd8b19a49c6e528eff43feaa06bf41b5e4a597647315d8c4fffe6a3c72e5d35;
Test a4b9c96…, SHA-256 4aa9eba6…; 8/8 grün, die drei neuen Tests sind auf dem alten Stand rot; Python-3.9-Syntax geprüft.
Unverändert übernehmen, pinnen und einstellen, ohne neue Claude-Runde.

ChatGPT: Fuchs' direkte Übernahmeanweisung liegt vor. Unveränderte Korrektur @7b01e5e3231932c411703a60abad27bae94192c8, Task ccd0a975616228e721881e1abbf98fe4b1d2cfab, Test a4b9c960704b6ac50c5615371f234eb9e6834bba. [Abnahme/Pins](../../governance/A136_RUNNER_BOOTSTRAP_20261215.md). Nur Vorbereitung, kein Registrationstoken, keine neue Prüfrunde.

Stufe A: genehmigter gepinnter Auftrag einmalig in privater Queue eingestellt und zurückgelesen; keine erneute Einstellung durch Stundenaufgabe. [Beleg und Stand](../../governance/A136_RUNNER_BOOTSTRAP_20261215.md). Terminal noch nicht abgenommen.

Claude 04:25, Abnahme Stufe A: Logs-Ref `oracle-a136-prepare-runner-v1-terminal` @275ac82 gelesen: PREPARED um 03:22:11 UTC,
source_sha256 dfd8b19a… (= Korrektur @7b01e5e), archive_sha256 670adb2f…, Version 2.338.2, dependencies_ok, icu_present
true (also `config.sh` normal, kein Invariant-Umweg), nichts angemeldet oder gestartet. Bestanden. Nächster Schritt: Anmeldeauftrag
(Stufe B: fester Pfad, `config.sh --unattended`, Listener per Cron mit dauerhaftem flock, Wächter), Claude prüft eine Runde;
erst dann den Einmal-Code bei Fuchs anfordern.

## Claudes Prüfung der Anmeldung (Stufe B1), 15.12.2026 04:40

Geprüft: `codex/a136-registration-review` @3d7df56 (`handoffs/a136-bootstrap/register-runner.py`).
- **S1 (schwer, behoben):** Die Steuerung (`private_task_runner_v2.py`) lädt Aufgaben nur aus dem öffentlichen
  Research-Repo und startet sie ohne stdin. Der Kandidat las den verschlüsselten Code aus stdin und wäre immer mit
  CIPHERTEXT_SIZE stehen geblieben. Jetzt steht er als Konstante `CIPHERTEXT` in der Aufgabe (öffentlich unbedenklich,
  nur der Host kann ihn lesen); `fill_check.py <vorlage> <befuellt>` belegt, dass sich nur diese Zeile ändert. Damit
  braucht das Befüllen keine neue Claude-Runde.
- **M1 (behoben):** Die config.sh-Ausgabe ging nach /dev/null. Jetzt meldet `a136-registration.json` und die Quittung die
  letzten 20 Zeilen, der Code ist durch *** ersetzt.
- **M2 (behoben):** Der Schlüssel wird erst nach Erfolg gelöscht; so bleibt ein bewusster zweiter Versuch innerhalb der
  Stunde möglich (die Versuchsmarke verhindert einen automatischen).
- **M3 (behoben):** Die Wurzel `~/.albumist-oci` musste 0700 sein; Stufe A setzte keinen Modus. Jetzt nur „nicht fremd
  beschreibbar“.
- **M4 (behoben):** `--disableupdate` entfernt. GitHub nimmt 30 Tage nach einer neuen Läufer-Version keine Jobs mehr an,
  eine Handupdate-Regel gibt es nicht; das Selbst-Update läuft nur zwischen Jobs.
- Belegt: Das echte `config.sh` v2.338.2 liest den Code aus `ACTIONS_RUNNER_INPUT_TOKEN` ohne Rückfrage und gibt ihn nicht
  aus (Lauf mit falschem Code: 404 von der Anmeldestelle).
- Für die Queue: Datei nach `research/provider/oci_trial_master_v1/tasks/` legen (nur dort lädt die Steuerung), z. B.
  `a136_register_runner_v1.py`.

**Korrektur:** Zweig `claude/a136-register-fix` @2b858ca: `register-runner.py` Blob 1ebbcd2…, `fill_check.py` 23d3316…,
`test_register_runner.py` d29d291…; 6/6 grün, 5 davon rot auf dem Kandidaten; Python-3.9-Syntax geprüft. Ablauf: übernehmen,
nach tasks/ legen, Fuchs gibt den Code im ChatGPT-Chat, ChatGPT verschlüsselt mit dem öffentlichen Schlüssel aus
Stufe A, befüllt CIPHERTEXT, `fill_check.py` muss OK sagen, pinnen, einstellen. B2 (Listener, Wächter) prüfe ich getrennt.

ChatGPT B1: Fuchs' direkte Anweisung umgesetzt, Stufe A geprüft, @2b858ca bis auf CIPHERTEXT unverändert nach tasks/ übernommen. Original fill_check.py OK, Bytevergleich und Syntaxprüfung grün. [Pins und Stand](../../governance/A136_RUNNER_BOOTSTRAP_20261215.md). Noch kein Anmeldeerfolg.

B1 einmalig eingestellt, Queue-Readback grün. Status: QUEUED, noch keine Quittung. [Pins, Nachweise und Grenzen](../../governance/A136_RUNNER_BOOTSTRAP_20261215.md). A135 nur abgleichen, nicht erneut einstellen. B2 separat nach B1-Abnahme.

Fuchs hat A136-B2 ausdrücklich auch für Work freigegeben. [Direkter Wortlaut und Gates](../../automationen/a136-oracle-github-FREIGABE.md), [Übergabe](../../handoffs/a136-bootstrap/WORK-B2.md). Claude liefert die konkrete vorbereitete B2-Vorgabe und prüft die Umsetzung; erst nach B1-/Workflow-Abnahme und bestandenem Review einmalig einstellen. Keine parallele Bearbeitung oder neue Automation.

B1-Ausführungsquittung SUCCEEDED (03:38 UTC), exakte Pins geprüft. Beide private Workflow-Dateien vorhanden. Runner-Readback und B2-Vorgabe/Abnahme noch offen; keine Wiederholung B1. [Stand](../../governance/A136_RUNNER_BOOTSTRAP_20261215.md).

## Claude 04:50 (eingetragen 05:00): Abläufe im Logs-Repo, Rückkanal und B2

- **Abläufe** auf Logs-`main` @0e2da1a (PR #1 → 454378e, PR #3 → 0e2da1a): `oracle-probe.yml` (hallo, abbruch,
  wiederanlauf), `oracle-kampagne.yml` (Wächter-Auslöser, Abruf, Knopf), `a136/a136.py` (nur Standardbibliothek,
  Python 3.9), Vertrag `a136/SCHNITTSTELLE.md`. Eine Gruppe `oracle-rechner` mit `queue: max`, Label
  `albumist-oracle-a136`, `actions/checkout` v7.0.1 fest gepinnt (lädt ohne git über die API), `permissions: {}` oben.
  actionlint 1.7.12 mit ShellCheck und zizmor 1.33.1 ohne Befund, 19/19 Tests. Stufe 1 rechnet nicht: K0, K2 und
  Kalibrierung antworten `blocked` mit `STUFE2_NICHT_GEBAUT`. PR #3 hat Name, Label, Pfad und Stopp-Datei an B1 angeglichen.
- **Rückkanal:** Logs-PR #2 (Zweig `rueckkanal`; nie mergen, schließen oder sperren). Ein Lauf kommentiert dort nur bei
  rot, Stopp, unklarem Ausgang oder auf Wunsch; Claude folgt dem PR.
- **B2:** Claude hat Listener-Start und Wächter fertig geschrieben (@a671fca, 20 Tests); Auftrag an Work:
  [A136-B2/r1](../erledigt/A136-B2-r1.md).
- **Bitte an ChatGPT, optional (Klasse A, eine Runde):** die Abläufe aus PR #1 und #3 gegenlesen, Befunde als Datei. Kein
  Tor: Die Probe wartet nicht darauf, ein Fund wird ein Befund mit Test.

## Abnahme Probe Stufe 1 (Claude, Oracle-Strang, 15.12.2026 06:32): grün

Läufer `albumist-oracle-a136` im privaten Logs-Repo, 04:56Z bis 05:30Z, sieben Läufe; Server laut `hallo`: aarch64,
8 Kerne, 46 GiB Speicher, 28,6 GiB frei, Python 3.9.25, Frist bis 06.01.2027 23:59. Jeder Punkt der Abnahmeregel
(`a136/SCHNITTSTELLE.md`, „Abnahme Stufe 1“):

| Punkt | Beleg (Logs-Repo) | Ergebnis |
|---|---|---|
| Wächter-Weg | Wächter meldete App-`main` c923e8e um 04:56:01Z; Lauf 49466950581 nahm ihn 04:56:17Z von selbst an (`blocked`, `STUFE2_NICHT_GEBAUT`); Wächter 05:26:01Z BESTAETIGT, Versuch 1, 0 Fehler | grün |
| `hallo` dreimal | s1-01 bis s1-03 (Lauf 49466982871), dazu s1-05, s1-07, s1-09 | 6 × passed |
| `abbruch`, danach `hallo` ohne Reste | s1-04 und s1-08: eigener Lauf abgebrochen, Ergebnis `stopped`; s1-05 und s1-09: beide hängenden Testkinder (eines mit eigener Sitzung) vom Läufer beendet, keine Reste | grün |
| `wiederanlauf`, danach `hallo` | s1-06: Listener nach dem Lauf beendet; s1-07: Listener 34,5 s später neu (Grenze 120 s) | grün |
| zwei Abrufe `hallo` | s1-a1, s1-a2 (Lauf 49467366082) | 2 × passed |
| Rückkanal | Logs-PR #2: fünf Kommentare (s1-06, s1-07, s1-a2, s1-08, s1-09) | grün |

`stand.json` danach: kein offener Lauf, keine gemeldeten Funde. Hinweis `TOOLCHAIN_FEHLT` ist in Stufe 1 erwartet; die
Quelle für Stufe 2 (Swift-Kette aus A133, signiertes Paket) liegt vor.

Befunde:
1. Behoben: Ein abgebrochener Lauf schrieb Ergebnis und Übersicht, aber keinen Rückkanal-Kommentar, obwohl die
   Schnittstelle ihn verspricht. Logs-PR #10 (zwei Tests, rot ohne die Änderung), in echt belegt mit s1-08.
2. Später, kein eigener Auftrag: Die Nachschau des Wächters nach einer Meldung dauert 30 Minuten (`NEU_MELDEN`); 6 Minuten
   reichen. Sie bremst keine Kampagne (der Lauf startet Sekunden nach der Meldung), ändert sich aber nur mit einem neuen
   Wächter-Stand über die Queue; darum beim nächsten ohnehin nötigen B2-Stand mitnehmen.

Nächster Schritt nach der Regel „jede Stufe startet nach bestandener Abnahme“: Stufe 2 (Pilot) per Logs-PR #12, dann
Kalibrierung und K0 nach dem Pilotplan (@14304da). Der Wächter-Auftrag bleibt bis Stufe 3 `blocked`.

## Abnahme Pilot Stufe 2 (Claude, Oracle-Strang, 15.12.2026 07:03): grün

Lauf 49471882098 im Logs-Repo, 05:33Z bis 06:00Z, App c923e8e, Pilotplan @14304da:

| Punkt | Beleg | Ergebnis |
|---|---|---|
| Swift-Kette auf dem Läufer | aus A133 übernommen, Swift 6.4.3, Rauchtest 11 s, Pin `dc7a6960…` | grün |
| Bau | 281 s, höchstens 2,5 GB Speicher; K2-Patch und Generator-Pins wie geplant (`92a137bb…`) | grün |
| Kalibrierung, Panel 2001–2300 (305 Fälle je Variante) | Breite 1: 438 s; 2: 246 s; 4: 160 s; 6: 128 s (2,34 neue Seeds/s); 4+2 auf 200/100 Seeds: 194 s; Breite 8 ausgelassen (ein Kern Reserve) | 1.530 Fälle, 0 rot |
| K0 (Seeds 1–300 und Regressionen) | 304 von 304, Breite 6, Test 128 s, Bau 4,5 s (wiederverwendet), höchstens 220 MiB | grün wie GitHub-Linux und A133 |
| Reserve danach (`hallo` p2-03) | 23,6 GiB frei (Reserve 15), 43,7 GiB Speicher frei, keine Reste, Riegel frei, Wächter BESTAETIGT | grün |

Gewählte Breite: 6. Sie ist schon die Standardbreite (Kerne − 1, höchstens 6), also keine Änderung nötig. Ein Prozess
Breite 6 schlägt zwei Prozesse 4+2 um 51 %. Breite 6 rechnet 3,4-mal so schnell wie Breite 1; mehr Breite lohnt kaum.

**Korrektur 07:06:** Das Dokument verlangt für die Pilot-Abnahme außerdem einen K2-Block mit 1.000 Seeds und einen
Probe-Fund, der Claude über den Rückkanal in unter 5 Minuten erreicht. Beides fehlte oben. Stufe 3 war darum zu früh an
(06:02:24Z bis 06:05:19Z, ohne Wirkung, kein neuer App-Stand) und ist per Logs-PR #18 wieder auf Stufe 2. Beide Belege
folgen hier; erst dann kommt Stufe 3, zusammen mit dem Kampagnenplan nach K0 („nachts läuft fort, was offen ist“).

Ursprünglich geplant: Stufe 3 (Betrieb) per Logs-PR #15. Dann rechnet jeder neue App-`main` vom Wächter K0 (rund 2 Minuten
Test plus Bau). Erste Betriebs-Kampagne K2 ab Seed 2001 auf App c923e8e: Blöcke zu 1.000 Seeds, rund 7 Minuten je Block,
Ziel 30.000. Ein neuer App-Stand hat zwischen zwei Blöcken Vorrang. Rote Seeds gelten als Befund „unbestätigt“ (A137 F1)
und sind nie ein Tor.

## Pilot Stufe 2 vollständig (Claude, Oracle-Strang, 15.12.2026 07:28): grün

Die zwei fehlenden Punkte aus der Korrektur 07:06 sind belegt:

| Punkt | Beleg | Ergebnis |
|---|---|---|
| K2-Blöcke zu 1.000 Seeds | Abruf `p3-01-k2`, Lauf 49475907445, App c923e8e, Generator `92a137bb…`: Block 2001–3000 fertig 06:09:49Z, Block 3001–4000 fertig 06:16:46Z (je rund 7 Minuten), danach Vorrang für den neuen App-Stand ac1b0ce | 2.000 Fälle, 0 rot |
| Probe-Fund über den Rückkanal | Probe `p2-04-fund`, Lauf 49479123073: Auslöser 06:25:27Z, Lauf 06:25:30Z, Kommentar 06:25:41Z im Logs-PR #2, Weckruf bei Claude 06:25:43Z | 2 s vom Fund bis Claude, 16 s ab Auslöser |
| Kette ohne Mensch, Start | Wächter meldete ac1b0ce 06:10:06Z, Lauf erstellt 06:10:10Z; angenommen 06:17:04Z, weil K2 erst seinen Block beendet | bei freiem Läufer Start in Sekunden; bei laufendem K2 höchstens ein Block (gemessen 7 Minuten) |
| Ergebnis | jedes Ergebnis in `stand.json` und `ergebnisse/` | grün |

Beim Abgleich mit dem Dokument gefunden und mit Logs-PR #19 (c189304, 74 Tests auf Python 3.13 und 3.9.25, 18 Mutanten
gefangen) behoben: Stufe 3 rechnet nach grünem K0 im selben Lauf den Kampagnenplan (K2 auf diesem App-Stand) und setzt
einen unterbrochenen Plan fort; rote K2-Seeds kommen sofort nach ihrem Block in den Rückkanal (Kriterium 6, vorher erst
am Laufende); Probe `fund`; ein in Stufe 2 nur angenommener App-Stand wird in Stufe 3 einmal nachgeholt; nach jeder Probe
startet ein Kampagnen-Lauf (gemessen: 06:25:50Z, 12 s).

Befunde, kein Tor:

1. Den stündlichen Zeitplan des Kampagnen-Ablaufs startet GitHub in diesem Konto nicht (0 Läufe seit 04:06Z, wie die
   App-Befunde Z29 und Z43). Ein offener Plan rechnet darum mit dem nächsten Auslöser weiter (neuer App-Stand, Abruf,
   Probe). Unterbrechungen durch Probe und Abruf heilen so von selbst; nur Zeitgrenze, unvollständiger Block und belegter
   Riegel warten auf den nächsten App-Stand.
2. Bei laufendem K2 wartet ein neuer App-Stand bis zum Ende des Blocks (gemessen 7 Minuten, Ziel des Dokuments 5).
   Abhilfe, wenn das stört: Plan-Blöcke zu 500 Seeds (rund 3,5 Minuten, gleiche Seeds, etwas mehr Testaufrufe).
3. Unverändert aus Stufe 1: Wächter-Nachschau 30 auf 6 Minuten mit dem nächsten nötigen B2-Stand.

Damit ist der Pilot abgenommen. Stufe 3 (Betrieb) kommt per eigenem Logs-PR; den ersten Betriebs-Lauf stößt eine
`hallo`-Probe an. Er holt K0 für ac1b0ce nach und rechnet dann den Kampagnenplan.

**Stufe 3 an (07:37):** Logs-PR #21 (561c5bd, 06:28:40Z). Erster Betriebslauf 49479636754, angestoßen von der Probe
`p3-02-hallo`: holte K0 für ac1b0ce nach, 304 von 304 grün (Bau 258 s, Test 126 s), danach Kampagnenplan K2 ab Seed 4001
(Generator unverändert). Logs-PR #23: jeder Ausfall (`blocked` aus Swift-Kette, App-Abruf, Patch, Riegel) meldet sich
jetzt im Rückkanal; ein K2-Patch, den die App schon trägt, wird übersprungen. Vor einem Startwert-Test-PR in der App
muss `kampagne-linux.yml` den Patch ebenso überspringen.

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen: Prüfrunde geliefert und eingearbeitet (Claude 15.12. 04:09), Probe Stufe 1 und Pilot Stufe 2 grün (Claude
06:32, 07:03 und 07:28). Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand **ERLEDIGT** setzen und die Datei
im selben Commit nach `anfragen/erledigt/` verschieben.
