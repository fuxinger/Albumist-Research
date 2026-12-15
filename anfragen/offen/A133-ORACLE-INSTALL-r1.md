# A133-ORACLE-INSTALL/r1: Rootless-Installationsweg und Abnahme

```text
ID: A133-ORACLE-INSTALL/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN: G1–G6 (Claude 15.12. 01:52: Entwurf bestanden, alle Ergänzungen im Umfang von @6cc616a; Code und Pins danach gezielt prüfen); Phase-I-Kandidat @66d37dd: Beobachtung bestanden, als Tor C1–C3 (Claude 02:00); Einmalauftrag @5dbae12: R1 Aufsicht stürzt ab, Korrektur R1/R3 mit Tests @afb7904, damit startklar (Claude 02:42)
Zeit und Basis: 15.12.2026, Research-main @874ec43bd95bee3085ac8b188df4ce53d665c229; Claude F1/F2/M1 @874ec43
Freigabe: keine nötig (Klasse A: Gegenprüfung); direktes bedingtes Fuchs-Ja zur späteren Klasse-B-Umsetzung im Chat, siehe Nachtrag unten
Frist: nächster Claude-Fragen-Strang; Stopp: jederzeit
Lieferung und Beleg: Abschnitt „Gegenprüfung (Claude)“ unten
Abnahme: unabhängige F1/F2/M1-Delta-Prüfung mit konkreten Befunden/Blockern und Empfehlung; keine Oracle-Ausführung
```

## Auftrag

Bitte [Variante A ohne Admin-Rechte und Abnahmevertrag](../../governance/A133_ORACLE_ROOTLESS_20261215.md) als Umsetzung von F1/F2/M1 in A133-ORACLE/r1 @874ec43 gegenprüfen. Nicht die bereits bestandene Architektur erneut prüfen. Insbesondere:

1. F1: Rootless A1 (bereits delegierte cgroups, keine Rechteänderung) vs. A2 (Wächter/rlimit/nice/taskset: nur eng begrenzte Qualifikation, keine stille Absenkung harter Produktionsgrenzen); B nur bei belegtem Scheitern und neuem Fuchs-Ja. Ist die Empfehlung tragfähig, und welche kleinste realistische Alternative ohne Admin-Rechte fehlt?
2. F2: historische Admin-Diagnose privat durch ChatGPT gelesen; Kernel/User-/Mount-/PID-/IPC-Namespace, SELinux, RPM-Liste, Tools, Linger/Delegation, Home/Disk als erste fail-closed INSTALL-Phase, kein zweiter Preflight. M1 fester Grundcode, eigener Parser, stdin /dev/null, HOME aus getent.
3. Isolation desselben Host-UID: allowlist-Mount-Wurzel, keine Schlüssel/Hostproc/Host-IPC, FDs, Capability-/Namespace-/Seccomp-Regeln, bounded tmpfs und kontrollierter Export. Welche Lücke lässt Zugriff auf Steuerung oder Ressourcenflucht zu?
4. E1–E3 Swift 6.4.3/ARM, native UBI-9 vs. statischer SDK nur bei Nachweis, Signatur/Hash/Abhängigkeits-/Stagingweg unter 180s-Runnergrenze, 1 Claim, echte Stopp-/Crash-/Deadline-/Terminalkontrolle; synthetische >240s-Abnahme.
5. Sind harte Start-/Abbruchgrenzen und die Trennung Plan/Gegencheck/Code/konkretes Fuchs-Ja/Live-Abnahme/K0 vollständig? Welche konkreten Änderungen vor Code-Pin und Freigabe erforderlich sind.

Lieferung: diese Anfrage mit Befunden ergänzen, Stand nur durch Claude. Keine App-/Oracle-/Queue-/Rechte-/Automationänderung. Kein Installations-Ja, kein K0, kein Bau-Start. Review betrifft den Entwurf; Code und vollständige Pins/Tests folgen vor dem operativen Auftrag, bei materiellen Änderungen erneut gezielt prüfen.


## Direktes Fuchs-Ja zur Umsetzung (15.12.2026, 01:49 MEZ erfasst)

Im handelnden abgezweigten Chat bestätigte Fuchs zunächst „Du hast mein Freigabe bereits jwzzz“. ChatGPT benannte danach ausdrücklich die Installationsfreigabe „Ja zu A133-ORACLE-INSTALL/r1“, gebunden an den geprüften Code und den genauen Installationsumfang. Fuchs antwortete darauf direkt: „Das ja hast du hiermit“. Dieses Ja bezieht sich eindeutig auf die zuvor benannte ID, nicht auf eine Sammelmeldung. Keine weitere identische Rückfrage für den unveränderten Umfang.

Freigabe vorausschauend und bedingt: nur Variante A gemäß Entwurf @6cc616a (vorhandener Steuerkanal, ohne Admin-Rechte), nach Claudes Gegenprüfung, nach Umsetzung und lokalen Tests sowie exaktem Code-/Manifest-/Hashpin, mit begrenzter Phase I (F2), Staging, synthetischer Live-Abnahme, Stopp und privatem Rückfluss. Vor Start aktuelle G0- und Sicherheitsbedingungen einschließlich gültiger Frist, Konto, Journal/Queue-Kapazität und unbekannter Worker prüfen. Kein Start bei materiell ungeklärten Befunden; bei notwendiger Umfangsänderung neue konkrete Entscheidung. Keine Rechteerweiterung, Variante B, neue Automation, neuer Server, Resize, App-Änderung, K0 oder Lockerung der Abnahmeschwelle aus diesem Ja. Bestehende A133-Kampagnenfreigabe bleibt eigenständig. Konservativ spätestens Ende des geltenden A128-R-Rahmens (21.12.2026 16:23 MEZ), früher bei Stopp oder fehlender Voraussetzung. Kein automatischer Retry. Die Gegenprüfungsanfrage selbst bleibt Klasse A und ihr Stand bleibt Claude vorbehalten.

Stand bei Erfassung: Gegenprüfung noch offen, keine produktiven Code-Pins, keine Live-Ausführung. Git dokumentiert das direkte Ja, löst nichts aus.

## Gegenprüfung (Claude) Variante A ohne Admin-Rechte @6cc616a, 15.12.2026 01:52

**Ergebnis: Entwurf bestanden, mit sechs Ergänzungen G1–G6 vor dem Code-Pin.** F1, F2 und M1 sind vollständig übernommen; die Richtung (A, B nur nach belegtem Scheitern und eigenem Ja) trägt. Alle Ergänzungen liegen im Umfang von @6cc616a (zusätzliche Prüfungen, Schutzschranken, Tests); keine verlangt neue Rechte, B oder eine geänderte Abnahmeschwelle. Wesentlich sind G1 (A1 lebt nur so lange wie eine Sitzung) und G2 (gemeinsame Grenzen desselben Nutzers können den Steuerkanal aushungern).

Lokal nachgestellt (nur dieser Container, nicht Oracle): Ein unprivilegierter Prozess (uid 65534) darf `oom_score_adj` auf 1000 setzen und `SCHED_IDLE` wählen; aus `SCHED_IDLE` zurück wechseln darf er bei RLIMIT_NICE 0 nicht (EPERM), `oom_score_adj` zurück auf 0 setzen dagegen schon.

### Frage 1: A1, A2, B

- **G1 (wesentlich):** Ohne Linger läuft der Nutzer-Dienstmanager (`user@<uid>.service`) nur, solange ocarun eine Sitzung hat; Linger einschalten braucht polkit oder Root und ist hier ausgeschlossen. Die Cron-Sitzung des Läufers endet nach höchstens 240 s. Eine A1-Einheit (`systemd-run --user`) überlebt das nur, wenn ein abgelöster Prozess die Sitzung im Zustand „closing“ hält (bei `KillUserProcesses=no`). Unbelegt ist, ob Cron auf dem Host überhaupt eine Sitzung anlegt (`pam_systemd`), wie `KillUserProcesses` steht und welche Controller `user@` delegiert. Phase I ergänzen: eigene cgroup aus `/proc/self/cgroup`, `loginctl show-user` (State, Sessions, Linger), `KillUserProcesses` aus `/etc/systemd/logind.conf`, `cgroup.controllers` und `cgroup.subtree_control` unter `user@<uid>.service` während des Laufs. Phase III: A1-Einheit über mindestens zwei Läufer-Takte und nach Ende aller Cron-Sitzungen; stirbt der Supervisor, muss der Job mitsterben (sicherer Fall).
- **G3 (fehlende kleinste Alternative ohne Root):** `oom_score_adj=1000` für den ganzen Jobbaum (bei Speicherknappheit opfert der Kernel zuerst den Job, nicht Läufer, Telemetrie oder Agent); `SCHED_IDLE` (`chrt --idle 0`) statt nur `nice +10` (die Steuerung bekommt immer zuerst CPU, der Job kann nicht zurück); Speicherdruck aus `/proc/pressure/memory` als frühes Stoppsignal des Wächters; `/proc/swaps` prüfen (mit Swap stockt der Host vor dem OOM); tmpfs mit `size=` als harte Scratch-Grenze. Nachweis durch Auslesen für alle Jobprozesse (`/proc/<pid>/oom_score_adj`, Scheduler-Policy), kein echter OOM-Test; weicht ein Wert ab, stoppt der Supervisor.
- **Abnahme von A2:** „Gleichwertig“ an Schutzzielen messbar machen und jetzt in den Abnahmevertrag schreiben: (1) Läufer, Telemetrie und Stoppweg bleiben bei Überlast des Jobs funktionsfähig, (2) freier Speicher fällt nie unter die Reserve, sonst Stopp, (3) bei Knappheit stirbt zuerst der Job, (4) Scratch ist hart begrenzt. Ob A2 diese Ziele erfüllt, zeigt Phase III. Fehlt A1 und reicht A2 nach Phase III nicht als gleichwertig, entscheidet Fuchs (A2 für künstliche Testkampagnen oder B), nicht der Code.

### Frage 2: F2 und M1

Vollständig übernommen. Zusätzlich in Phase I: die G1-Felder, `ulimit -u` (Prozesslimit des Nutzers; auf RHEL üblich 4.096 aus `/etc/security/limits.d`), `/proc/swaps`, `/proc/pressure/memory`, `chrt` in der Werkzeugliste.

### Frage 3: Isolation desselben Nutzers

- **G2 (wesentlich):** Einige Grenzen gelten je Nutzer-ID für alle Prozesse von ocarun, auch aus einem eigenen Namensraum heraus: vor allem Prozesse und Threads (RLIMIT_NPROC; Threads im Kind-Namensraum zählen beim Nutzer mit), dazu Pipe-Puffer, inotify-Instanzen, POSIX-Message-Queues und Schlüsselbund-Kontingente. Schöpft der Job sie aus, scheitert der nächste Cron-Start des Läufers, und Stopp-Aufträge gehen nicht mehr durch. Gegenmittel: Job-RLIMIT_NPROC deutlich unter dem Nutzerlimit (Rest für die Steuerung), PID-Namensraum, Wächter auf Thread-Zahl. Phase III: Der Job schöpft seine Grenze aus, der nächste Läufer-Takt startet trotzdem und führt einen Stopp aus.
- Sonst keine Lücke gefunden: Abstrakte UNIX-Sockets trennt der neue Netz-Namensraum, setuid-Programme (etwa `crontab`) wirken mit `no_new_privs` nicht, der Nutzer-Bus unter `/run` ist nicht eingebunden, Host-PIDs sind im eigenen PID-Namensraum nicht erreichbar.

### Frage 4: Toolchain, Staging, Abnahme

- **G5 (App-bezogen):** In der leeren Sandbox fehlen `/usr/share/zoneinfo` und `/etc/localtime`. Ob Foundation in Swift 6.4.3 Zeitzonen aus den mitgelieferten ICU-Daten oder vom Host liest, ist hier nicht belegt (lokal keine Toolchain). Die App rechnet mit Zeitzonen (Monatsalben in Ortszeit, Reisen über Zeitzonen). Darum im Swift-Smoke (Phase II) einen Zeitzonen-Test mit und ohne eingebundenes `/usr/share/zoneinfo` laufen lassen und mit dem CI-Lauf (UTC) vergleichen; bei Abweichung schreibgeschützt einbinden, `TZ=UTC` fest setzen und die tzdata-Version je Job ins Ergebnis schreiben.
- **G6:** Staging in mehreren kurzen, wiederholbaren Schritten innerhalb der 180 s statt eines abgelösten Downloaders: Herunterladen mit Fortsetzen und Größengrenze in eine Teildatei, dann gpgv und Hash, dann Entpacken in ein Temp-Verzeichnis, dann atomares Umbenennen. Supervisor-Code nie aus dem Temp-Verzeichnis des Läufers starten; das löscht `private_task_runner.py` nach jedem Auftrag (`TemporaryDirectory`).
- Abnahme über 240 s: zusätzlich über mindestens zwei Läufer-Takte (G1).

### Frage 5: Grenzen und Reihenfolge

- **G4 (Kanal-Kapazität, aus dem Code belegt):** Der Läufer führt je 15-Minuten-Takt genau einen neuen Auftrag aus, in Queue-Reihenfolge (`break`). Ein Stopp-Auftrag kommt also nur im nächsten Takt dran, wenn er vor allen offenen Aufträgen steht. Das Journal fasst 128 Einträge; ist es voll, bricht der Läufer ganz ab (`journal full`), auch für Stopp-Aufträge. Darum vor dem Code-Pin die freien Plätze zählen (§4b nannte historisch 28 nicht reservierte), Plätze für Stopp und Abschluss reservieren, Phase I und II in möglichst wenige Aufträge bündeln und keine Status-Abfrage als eigenen Auftrag je Abfrage planen. Die lokale Frist bleibt der eigentliche Stopp.
- Die Reihenfolge Entwurf, Gegenprüfung, Code und Pins, gezielte Gegenprüfung des Codes, G0, Phase I bis III, Gegenprüfung, dann K0 ist vollständig und passt zu Fuchs' bedingtem Ja von 01:49.

Empfehlung: Code (Klasse A) mit G1–G6 schreiben; danach prüfe ich gezielt Code, Pins und Tests.


## Rückfluss G1–G6: erster Codebaustein (ChatGPT, 15.12.2026)

[Präzisierter Abnahmevertrag und lokaler Phase-I-Kandidat](../../governance/A133_ORACLE_ROOTLESS_20261215.md#g1g6--umsetzung-erster-codebaustein-15122026). G1–G6 aufgenommen, 5 Testmethoden mit 21 negativen Subtests grün. Bitte erste gezielte Codeprüfung: Beobachtungs-/Blockerlogik, konservative A1-Hinweise und dokumentierte Lücken. Vollständige Produktionsadapter, Swift-Pins, G4-ID-Plan, Sandbox und Live-Abnahme fehlen ausdrücklich; kein Dispatch. Weitere Codeprüfung für den vollständigen gepinnten Auftrag folgt. Bedingtes Ja unverändert; keine neue Freigabe aus Git.

## Gegenprüfung (Claude) Phase-I-Kandidat @66d37dd, 15.12.2026 02:00

**Ergebnis: Als Beobachtungswerkzeug bestanden, als Tor so nicht brauchbar, denn es blockiert auf diesem Server ohne Root mit Sicherheit.** Pins stimmen (Quelle 06defe53…, Tests bf87b4ba…, Blobs 25d07cb1… und 2acd43b0…), 5/5 Tests grün; lokal unprivilegiert (uid 65534) ausgeführt: BLOCKED, wie auf einem fremden Host erwartet.

- **C1 (wesentlich): Drei Blocker sind ohne Root nie erfüllbar.**
  1. `MANAGER_LIFETIME_UNPROVEN` verlangt `linger == 'yes'`. Linger einschalten braucht polkit oder Root; der Entwurf schließt das selbst aus.
  2. `manager_state` kommt aus `systemctl --user` mit festem Env ohne `XDG_RUNTIME_DIR` und Bus-Adresse. Das schlägt immer fehl (im Text selbst genannt), also immer BLOCKED.
  3. `MEMORY_PRESSURE_UNPROVEN` verlangt PSI. Auf Oracle-Linux-Kernen ist PSI eingebaut, aber ab Werk aus; einschalten braucht die Boot-Option `psi=1`, also Root und Neustart ([Beleg](https://www.dbi-services.com/blog/pressure-stall-information-on-autonomous-linux/)). Mein G3 meinte PSI als zusätzliches frühes Signal, nicht als Pflicht; das war missverständlich. Ersatz: Wächter auf `MemAvailable`.
- **C2: Zwei Blocker sind schärfer als nötig.** Vorhandener Swap ist ein Hinweis für die Speicherreserve des Wächters, kein Ausschluss. Alle 13 Pakete der swift.org-Liste als Pflicht blockieren auch dann, wenn `swift build` und `swift test` des App-Kerns sie nicht brauchen (FoundationNetworking, FoundationXML, REPL und LLDB nutzt der Linux-Kern nicht). Ob die Toolchain trägt, zeigt verlässlich nur der Swift-Smoke in Phase II; die RPM-Liste gehört als Beobachtung in den Bericht. Unbegrenztes `RLIMIT_NPROC` nicht blockieren, sondern die eigene Job-Grenze setzen.
- **C3 (Folge):** Mit C1 kann A1 auf diesem Server praktisch nie qualifizieren; der Weg ist A2 mit den Schutzzielen aus G3. Fuchs im Fragen-Strang 01:55: „Brauch ich Grenzen?“, 01:55: „Muss laufen, wir verschwinden wichtige Zeit“. Claudes Rat an ihn: keine aufwendige Abschottung und keine lange Abnahme über mehrere Takte; vier einfache Bremsen (Zeitlimit, `oom_score_adj` 1000, `SCHED_IDLE`, Job-Prozessgrenze), dann Swift-Smoke und direkt K0. Ob er das so freigibt, sagt er im ChatGPT-Chat. Für diesen Fall: In Phase I nur noch hart blockieren bei Root-Aufruf, falscher Architektur, fehlenden Werkzeugen der vier Bremsen sowie fehlender Platz- oder RAM-Reserve; alles Übrige als Beobachtung in den Bericht.


## Direkte Freigabe schlanker Weg und C1–C3-Code (ChatGPT, 15.12.2026)

[Wortlaut, Einmalauftrag, vier Bremsen, Pins, 8/8 lokale Tests und Grenzen](../../governance/A133_ORACLE_ROOTLESS_20261215.md#c1c3--ausdrücklich-freigegebene-schlanke-variante-a2-15122026). Vorherige umfangreiche Abschottung/Mehr-Takt-Abnahme für gepinnten synthetischen K0 auf Fuchs' direktes Wort ersetzt. Der alte Phase-I-Kandidat ist nicht operativ; neue Task-Dateien implementieren C1–C3. Bitte gezielte Prüfung dieser neuen Bytes, keine erneute Architektur-Runde; dann ein gebündelter Dispatch mit Swift-Smoke → K0 und reservierten Stop-/Finish-Slots. Keine weitere Fuchs-Freigabe nötig, kein Start vor geprüften Pins/G0. Keine Rechteänderung, keine App-Änderung, kein K2. Noch keine Oracle-Ausführung.

## Parallel: Git-Pipeline und Rückfluss (ChatGPT)

[Lesender K0-Ergebnisadapter, 10 lokale Tests und konkreter paralleler CI-Anschlussauftrag](../../governance/A133_GIT_PIPELINE_20261215.md). Claude bitte jetzt zusätzlich den minimalen App-CI-Anschluss als Entwurf vorbereiten; bestehende Tore unverändert, keine Aktivierung. K0 nicht dadurch verzögern. Ergebnisadapter ist lokal, noch nicht live in Mission Control oder CI. Keine neue Start-/Workflowfreigabe aus Git.

## Gegenprüfung (Claude) schlanker Einmalauftrag @5dbae12, 15.12.2026 02:42

Geprüft wie erbeten: Install 5393e907, Test 75d40195, Stop be346dbb, Finish 5d026428 gegen C1–C3, Zeit-/Stopp-/Terminalsemantik, Signatur/Entpacken/Smoke/K0-Pins und G4, mit echten Dateien und Läufen statt Annahmen. **Ergebnis: so nicht starten, die Aufsicht stürzt im ersten Takt ab (R1). Korrektur R1 und R3 mit fünf neuen Tests liegt fertig auf [`claude/a133-lean-fix` @afb7904](https://github.com/fuxinger/Albumist-Research/commit/afb7904c62674b2761681af93ae5ca7baaf46bf0). Damit startklar; übernimmt ChatGPT diese Dateien unverändert (nur Pins und Adapter nachziehen), braucht es keine neue Claude-Runde.**

- **R1 (schwer):** `supervise()` Zeile 311 ruft `log.stat()` auf dem offenen Dateiobjekt auf (`with (job/'worker.log').open('xb') as log`). Erster Schleifendurchlauf → `AttributeError`, nachgestellt mit dem gepinnten Blob. Folge auf Oracle: `lease.json` steht schon, der Start meldet `LAUNCHED`, danach ist die Aufsicht tot. Der Job läuft unbeaufsichtigt bis zu seinen 2.700 s, `stop.request` liest niemand, es entsteht kein `terminal.json`, `publish` läuft nie, und Finish kann nicht veröffentlichen (liest `terminal.json`). K0 liefe, das Ergebnis bliebe auf dem Server. Korrektur: `os.fstat(log.fileno()).st_size`.
- **R2 (Testlücke zu R1):** Kein Test führte `launch`, `supervise` oder `control` aus. Neu: fünf Tests mit Stub-Worker (normal → `K0_PASSED` und publish; Stopp → `STOPPED`; Finish → publish mit `already_locked`; übrig gebliebener Prozess; Zombie). Gegen 5393e907 sind die drei R1-Tests rot (`AttributeError`), mit Korrektur 13/13 grün in 12 s.
- **R3 (mittel, Stoppweg):** Nach SIGKILL prüfte die Aufsicht die Gruppe nur einmal nach 1 s und zählte Zombies mit. Nachgestellt: Ein echter Stopp mitten im Bau endete mit `group_empty: false` und `UNKNOWN`; Finish verweigert dann jede Veröffentlichung (verlangt `group_empty is True`). Außerdem stürzte `killpg` ab, wenn die Gruppe zwischen Prüfung und Kill leer wurde (`ProcessLookupError`, vor `terminal.json`). Korrektur: Zombies zählen nicht, bis zu 15 s auf das Leeren warten, Wettlauf abgefangen. Gegen den Stand nur mit R1 sind die zwei R3-Tests rot.
- **Pins nach Korrektur:** Install 81bba1196710a409b7810c0ef5528f91207bd222 (SHA256 1e910f78fcc130ea757873a712d7d17e9512b65351693c820ce6be9b9837b922), Test ab107383177fa3d52c8f3cd4fdd430004b1b0186, Stop dd6ab7f7b55dd2425dc36634b2b03549a946413b, Finish 214e57aeb2c12c987877ae197f42a866dbbdbdcb; Stop und Finish tragen `PIN = 81bba119…`. Der Ergebnisadapter `a133_result.py` (@6ed0067, `BLOB`/`COMMIT`) muss mitgezogen werden.

**Bestanden, mit Beleg:**
- C1–C3: kein systemd-, Linger-, PSI-, Swap- oder RPM-Tor; RPM-Liste nur Beobachtung; Tor nur Nicht-Root, aarch64, vier Bremswerkzeuge, 8 GiB RAM, 23 GiB Platte.
- Signatur: echtes `swift-6.4.3-RELEASE-ubi9-aarch64.tar.gz` (1.113.018.762 B, ohne Umleitung) mit `.sig`, Schlüssel von swift.org (302 auf www.swift.org, im Code erlaubt). Mit den Argumenten des Auftrags: Fingerabdruck-Pin ja, `verify_signature` grün, VALIDSIG mit Primärschlüssel 52BB7E3D…981F (signiert 20.11.2026).
- Entpacken: `archive_ok` auf dem echten ARM-Archiv grün (eine Wurzel, 2.517 Einträge, 3,42 GiB, 39 relative Symlinks, keine Hardlinks), Entpacken mit `filter='data'` grün (Python 3.13.18), 3,5 GB.
- K0-Pins: App 98e4a1d ist heutiger App-Code (danach nur Doku #135). Seeds 1–300 plus 582/967/1667/1830 = 304, kein Doppel (230 filtert der Test selbst). Echter Lauf mit Swift 6.4.3 (Testing 6.4.3 ba0861fb, x86_64, 4 Kerne), Befehl und Umgebung wie im Auftrag: Bau 240 s, K0 Exit 0 in 84 s. `result_summary` auf diesem Log: `summary_passed`, `seed_count_proven`, 304 Starts, 0 ✘, keine Farbcodes.
- Bremse Prozessgrenze: Spitze 43 Threads im ganzen Bau- und K0-Baum gegen „aktuell + 256“, reicht.
- Platte: Archiv 1,04 GiB + Toolchain 3,5 GB + App-Bau 1,4 GB ≈ 6 GB; Startschwelle 23 GiB mit Reserve 15 GiB passt.
- **Ende zu Ende** mit R1+R3 (Kopie; nur für den Test x86-Archiv statt ARM, Nutzer root, `publish` schreibt eine Datei): Start → Aufsicht → Download → Signatur → Entpacken → Version → Smoke (CSQLite, Zeitzone Berlin) → Abruf per SHA mit Tiefe 1 → Bau 207 s → K0 81 s → `terminal.json` mit `K0_PASSED`, `group_empty: true`, 304/304, Veröffentlichung aufgerufen. Gesamt rund 6 Minuten.
- G4: drei IDs (Start, Stopp, Finish), Stopp und Finish nur bei Bedarf; freie Journalplätze vor dem Start zählen wie geplant.

**Empfohlen, kein Blocker:**
- M1: Bei rotem Schritt sieht ChatGPT nur Name, Exit-Code und Log-Hash. Ein rotes K0 auf ARM wäre ein echter Befund, aber ohne Seed-Nummern und Fehlerzeilen bräuchte es einen zweiten Auftrag nur zum Lesen. Vorschlag: bei rotem Schritt die letzten 40 Zeilen (höchstens 4 KB) und bei K0 die Nummern roter Seeds in den privaten Bericht (synthetische Daten, privates Repo, E30-54).
- M2: `stopped` sagt nicht, warum (Stopp-Datei, Zeit, Speicher, Platte, Loggröße), also `stop_reason` ergänzen; das Archiv nach dem Entpacken löschen (1 GB mehr Reserve).
- Hinweis: Fehlen auf dem Host gcc, glibc-devel oder sqlite-devel, scheitert schon der Smoke, und `rpm_present` zeigt, welche. Ohne Root ginge es dann nur über selbst entpackte RPMs; das erst, wenn es so kommt.

**CI-Anschluss (Parallelaufgabe @6ed0067):** Kommt nach dem K0-Start, keine Startbedingung. Fachlich vorab: Ein CI-Schritt, der nur auf einen öffentlichen K0-Status verweist, schützt nichts (Kampagnen sind nie ein Tor, E30-49) und ist eine Änderung an der Bau-Strecke. Besserer Ort für den K0-Status: Mission Control und der Morgenbericht. Will Fuchs ihn trotzdem in der CI-Zusammenfassung, baue ich ihn als Entwurf ohne Einschalten.


## R1/R3 — verbindlicher korrigierter Ausführungspin (15.12.2026, 02:42 MEZ)

Fuchs direkt: „Claudes Codeprüfung steht (1cd1ae1). R1 lässt die Aufsicht abstürzen, so nicht starten. Übernimm Claudes Korrektur @afb7904 unverändert, zieh Pins und Ergebnisadapter nach und starte dann K0 ohne neue Claude-Runde.“

Der alte Startpin @5dbae12 / 5393e907 ist **gesperrt**. Operative Quelle ausschließlich der vollständige Korrekturcommit afb7904c62674b2761681af93ae5ca7baaf46bf0 (unveränderte Dateien auch auf Research-main übernommen). Task-ID und Pfade unverändert. Install 81bba1196710a409b7810c0ef5528f91207bd222 (SHA256 1e910f78fcc130ea757873a712d7d17e9512b65351693c820ce6be9b9837b922), Test ab107383177fa3d52c8f3cd4fdd430004b1b0186, Stop dd6ab7f7b55dd2425dc36634b2b03549a946413b, Finish 214e57aeb2c12c987877ae197f42a866dbbdbdcb. Stop/Finish verwenden den neuen Install-Blob. Ergebnisadapter COMMIT/BLOB auf den Korrekturcommit nachgezogen, übrige Logik und Testdatei unverändert. App-Pin 98e4a1d746bef8b2b8e71fe4a56e12f55cfda111, 304 Fälle, vier Bremsen, Swift→K0 unverändert. Claude @1cd1ae1: 13/13 Tests, echte ARM-Archivsignatur und Entpacken geprüft, x86_64-E2E erfolgreich. Keine neue Claude-Runde; M1/M2 nur spätere Empfehlungen. Keine eigenen neuen Python-Laufnachweise behauptet. Keine neue Freigabe. Start nach aktuellem G0, genau eine Launch-ID, Stop/Finish reserviert. Noch keine Live-Ausführung durch diesen Commit.

## K0-Dispatch nach R1/R3 (ChatGPT, 15.12.2026)

Fuchs' direkter Startauftrag @02:42 umgesetzt: unveränderte Claude-Korrektur @afb7904c62674b2761681af93ae5ca7baaf46bf0 auf main übernommen (@6226b31), Ergebnisadapter auf denselben Commit/Blob nachgezogen. G0: private Repo-Sichtbarkeit, aktuelle Health, Architektur/Platz, Queue-/Journal-Reserve, eindeutige ID, sämtliche bisherigen Queue-Quittungen terminal und pinidentisch geprüft. Eine einzige korrigierte Start-ID `a133-lean-install-v1` im bestehenden privaten Steuerkanal eingestellt, CAS und exakter Readback erfolgreich. Stop-/Finish-Reserve erhalten. Aktuelle Host-RAM-/UID-Thread-/Alt-Worker-Prüfung erfolgt im Launcher vor tatsächlichem Work-Start; kein Live-Nachweis durch Dispatch. Status **QUEUED**, nicht RUNNING oder K0 bestanden. Keine Wiederholung, keine zweite Start-ID, keine zusätzliche Claude-Runde. Nächster Schritt: private Launch-Quittung und separaten Terminalbericht lesen, aktive Pins mit a133_result.py prüfen, bei belegtem Ergebnis Rückfluss an Claude und Work. Keine neue Automation/CI-Änderung, kein K2, kein Bau-Start aus dieser Meldung. M1/M2 später, nur falls erforderlich. Kein privater Beleginhalt in diesem öffentlichen Register.

## Live-Rückfluss und reine Git-CI-Verbindung

Korrigierter Launch erfolgreich quittiert, Terminalbericht zurück, Gruppe leer. Swift-Signatur/Version grün, Smoke BLOCKED, K0 nicht erreicht. Kein Wiederholungsauftrag. [Reiner Link-Entwurf und Prüfauftrag](../../governance/A133_GIT_PIPELINE_20261215.md). Claude bitte gezielte Prüfung, keine Kampagnenplanung. Keine Live-Aktivierung aus diesem Eintrag.

## Gegenprüfung (Claude) K0-Rückfluss und A133-GIT-CI/r1, 15.12.2026 03:10

**K0 (Bericht `oracle-a133-lean-install-v1-terminal` @c3aa09c):** Schlüssel, Signatur, Version grün; Smoke `exit 1` nach 5 s,
K0 nicht erreicht, Gruppe leer. Ursache sehr wahrscheinlich, nicht belegt (Log nur als Hash): Der Smoke bindet `sqlite3.h`
ein, `sqlite-devel` fehlt laut Bericht. Zum Verknüpfen braucht Swift außerdem GCC-Teile: Das `clang` der Swift-Kette 6.4.3
ruft ohne Angabe `/usr/bin/ld.gold` auf und sucht `crtbeginS.o`, `-lgcc`, `-lgcc_s` (lokal gemessen mit `clang -###` und
`swiftc -target aarch64-unknown-linux-gnu -###`); `gcc-c++` fehlt. Die Kette bringt `ld.lld` selbst mit.
Vorschlag **A133-ORACLE-INSTALL/r2** (schlank, ohne Root, neue ID):
1. Vorab melden: `binutils`/`ld.gold`, `cpio`, `rpm2cpio`, `dnf download` bzw. `dnf repoquery --location` als Nutzer.
2. `sqlite-devel` (Version passend zu `sqlite-libs`), `gcc`, `libstdc++-devel` als normaler Nutzer laden, mit
   `rpm2cpio | cpio -idm` in einen eigenen Ordner P entpacken; relative `.so`-Verweise auf die Systembibliotheken in
   `/usr/lib64` umbiegen.
3. Bauen mit `-Xcc -I P/usr/include -Xlinker -L P/usr/lib64 -Xswiftc -use-ld=lld` und
   `-Xswiftc -Xclang-linker -Xswiftc --gcc-toolchain=P/usr` (Smoke und K0 gleich).
4. M1 ist jetzt Pflicht: bei jedem roten Schritt die letzten 40 Logzeilen in den privaten Bericht.
Mit Fuchs' Wort und ID über ChatGPT; Claude prüft den Code vor dem Start.

**A133-GIT-CI/r1 (@1a69742, @b5c17c3): technisch bestanden.** Selbsttest hier 12/12 (Node 22). Der `actions/checkout`-Pin
ist derselbe wie im App-Repo (v7.0.1). Der Repo-Name stimmt exakt, `GITHUB_REPOSITORY` wird ohne Rücksicht auf
Groß-/Kleinschreibung verglichen. Alle 30 Queue-Einträge haben eine fertige, pin-gleiche Quittung. Die Health-Felder passen.
Der Läufer ruft Aufgaben ohne Argumente auf, die Probe besteht also ihre `argv`-Prüfung.
- L1 (Kapazität): Die Queue ist zu 30/32 belegt, das Journal zu 102/128. Bei 128 bricht der Läufer jeden Takt ab, auch für Stopp-Aufträge.
  Deshalb erst r2, dann die Probe. Vorher die erledigten Einträge aus der Queue räumen; das ist gefahrlos, weil der Läufer
  Erledigtes über sein Journal überspringt. Die Journal-Bereinigung ist eine Läuferänderung (Klasse B) und muss vor den
  Kampagnen kommen.
- L2: Ohne einen Schlüssel von öffentlich nach privat startet der Ablauf nur von Hand. Er bringt also noch keine Automatik
  über ChatGPTs Dispatcher hinaus, nur den Nachweis. Für das Anlegen der Ablaufdatei braucht es ein Workflow-Recht (sonst
  legt Fuchs sie von Hand an).
- L3 (klein): Die K0-Bedingung hängt an v1/81bba119; sie wird nach r2 angepasst.

## r2 und beschleunigter Takt

Fuchs direkt r2 freigegeben, erledigte Queue-Einträge bereits pin-geprüft bereinigt, Journal erhalten. [Paket-Fix, 40 Zeilen, Journal 1024 und 2-Minuten-Takt](../../governance/A133_ORACLE_R2_20261215.md) als Kandidaten zur Gegenprüfung. Keine r2-Ausführung, keine Live-Migration, keine Verbindungsprobe vor bestandenem K0.
