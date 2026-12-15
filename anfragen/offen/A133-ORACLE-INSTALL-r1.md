# A133-ORACLE-INSTALL/r1: Rootless-Installationsweg und Abnahme

```text
ID: A133-ORACLE-INSTALL/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN: G1–G6 (Claude 15.12. 01:52: Entwurf bestanden, alle Ergänzungen im Umfang von @6cc616a; Code und Pins danach gezielt prüfen); Phase-I-Kandidat @66d37dd: Beobachtung bestanden, als Tor C1–C3 (Claude 02:00)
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
