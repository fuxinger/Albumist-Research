# Oracle-Anbindung über Git und GitHub Actions

15.12.2026 · Claude (Strang „Oracle-Anbindung“) für Fuchs · Anfrage [A136-ORACLE-GITHUB/r1](https://github.com/fuxinger/Albumist-Research/blob/main/anfragen/offen/A136-ORACLE-GITHUB-r1.md)

> Kopie des Claude-Dokuments für Fuchs, Stand 15.12.2026, 04:08, nach ChatGPTs Gegenprüfung (@db1e52b), Gesamtabgleich (@cd95211), Prüfung zum Parallelbetrieb (@3fd2aa7) und Pilotplan (@14304da). Die zwei Bilder stehen unten als Text. Konto- und Guthabenwerte stehen bewusst nur im Dokument für Fuchs, nicht in dieser öffentlichen Kopie.

## Kurzfassung

Empfehlung: Oracle wird ein eigener GitHub-Läufer des privaten Repos `Albumist-Research-Logs`, und ein Wächter auf dem Server holt jeden neuen App-Stand selbst ab. Kampagnen starten so ohne Fuchs und ohne ChatGPT wenige Minuten nach jedem Merge; Ergebnisse kommen privat zurück und wecken Claude bei einem Fund. Das kostet 0 €, braucht keinen neuen Schlüssel in einem öffentlichen Repo und keine privaten Fotos. ChatGPT hat den Plan gegengelesen und denselben Weg empfohlen; seine Funde sind eingearbeitet.

- **Fällt weg:** für Kampagnen die 180-Sekunden-Grenze, der 15-Minuten-Takt, die 32 Queue-Plätze, der Handstart und die Abhängigkeit von ChatGPTs Dispatcher.
- **Bleibt, mit Grund:** ein Lauf zur Zeit (8 Kerne), vier Bremsen, keine privaten Fotos, kein Läufer für das öffentliche App-Repo, nie ein Tor.
- **Fuchs:** ein Satz mit der ID A136-ORACLE-GITHUB/r1 in beiden Kanälen, einmal einen Code erzeugen, zwei Einstellungen.
- **Frist:** Der A2-Server endet spätestens am 06.01.2027. Danach zieht der Aufbau auf Always Free (seit Juni 2026 nur 2 Kerne und 12 GB) oder auf GitHub-Linux um.
- **Voraussetzung:** erfüllt, K0 lief am 15.12. auf Oracle grün (304 von 304 Fällen). Vom Ja bis zum Pilot wahrscheinlich 1 bis 2 Tage.

## Ausgangslage

Heute ist ein privates Git-Repo der Briefkasten zwischen GitHub und dem Oracle-Server. ChatGPT legt dort Aufträge ab, der Server holt sie alle 15 Minuten ab und legt Quittungen zurück. GitHub Actions ist nicht angeschlossen, und ohne ChatGPT startet nichts.

**Bild „Ist-Bild“ als Text:** Claude stellt Anfragen; der Auftragscode liegt festgelegt im öffentlichen Research-Repo. ChatGPT ist einziger Schreiber der Queue im privaten Logs-Repo (Queue 32 Plätze, Gedächtnis 128 Plätze, Lebenszeichen alle 15 min). Der Oracle-Server (8 Kerne, 48 GB, ARM, kein Zugang von außen) holt per Cron alle 15 Minuten einen Auftrag (180 Sekunden, lange Läufe losgelöst) und legt Quittungen zurück; die Rohausgabe bleibt auf dem Server. ChatGPT meldet an Claude. Das App-Repo läuft auf GitHub-Rechnern ohne Anschluss an Oracle; K0 holt den App-Stand selbst.

ChatGPT stellt heute als Einziger Aufträge ein; der Server holt sie alle 15 Minuten ab und legt Quittungen in dasselbe private Repo.

| Baustein | Was er heute tut | Grenze heute |
| --- | --- | --- |
| Oracle-Server (VM A2.Flex) | 8 Kerne, 48 GB Speicher, 100 GB Platte, Oracle Linux 9 auf ARM | kein Zugang von außen, kein Root; nach außen nur HTTPS (Port 443); bezahlt aus dem Startguthaben |
| Läufer `private_task_runner.py` | holt per Zeitplan des Servers (Cron) alle 15 Minuten den Briefkasten, führt den nächsten neuen Auftrag aus, schreibt die Quittung zurück | ein Auftrag je Takt, 180 Sekunden je Auftrag, jeder Auftrag nur einmal |
| Briefkasten `Albumist-Research-Logs` (privat) | Auftragsliste, Quittungen, Lebenszeichen alle 15 Minuten | höchstens 32 Aufträge; Gedächtnis 128 Plätze; bei 128 stoppt der Läufer ganz |
| Auftragscode im öffentlichen Research-Repo | jeder Auftrag ist ein Python-Skript, festgelegt auf Commit und Prüfsumme | nur ChatGPTs Dispatcher stellt Aufträge ein |
| Lange Läufe (Muster K0) | starten losgelöst mit Aufsicht und vier Bremsen, melden sich über einen eigenen Zweig zurück | je Lauf ein neuer Auftrag; Ergebnis nur privat |
| App-CI (öffentliches App-Repo) | Linux- und Mac-Läufe von GitHub, kostenlos | kein Anschluss an Oracle; GitHub-Zeitpläne starten in diesem Konto Stunden zu spät oder gar nicht (Befunde Z29, Z43) |

**Schon belegt:** Der Weg Git → Oracle → Git funktioniert. Die Host-Prüfung und der erste K0-Lauf kamen am 15.12. mit Quittung und Bericht zurück. Der erste K0-Lauf scheiterte nach 5 Sekunden an fehlenden Entwicklerpaketen; mit Paket r2 lief K0 am 15.12. grün, 304 von 304 Fällen.

**In Arbeit, noch nicht aktiv:** Als Nächstes stellt ChatGPT den Takt auf 2 Minuten statt 15 (Fuchs: „15 min ist übrigens zu viel“) und das Gedächtnis auf 1.024 statt 128 Plätze. ChatGPTs Link-Entwurf A133-GIT-CI/r1 ist ein von Hand gestarteter Ablauf im privaten Repo: Er stellt einen festen Probeauftrag ein und liest die Quittung.

**Frist:** Das Oracle-Konto ist in der kostenlosen Testphase bis Anfang Januar 2027. Die Läufer stoppen am 06.01.2027 um 23:59 Uhr deutscher Zeit. Die VM A2.Flex gehört nicht zum dauerhaft kostenlosen Angebot von Oracle.

## Anforderungen

Die Anbindung muss Testaufträge von selbst zum Server bringen, Ergebnisse von selbst zurückbringen und ohne Fuchs laufen. Jede Anforderung hat ein Merkmal, an dem man sie prüfen kann.

| Nr | Anforderung | Prüfbar an |
| --- | --- | --- |
| 1 | Startet von selbst bei jedem neuen App-`main` | Zeit vom Merge bis zum Start, Messziel unter 5 Minuten, wenn der Läufer frei ist |
| 2 | Startet auf Abruf durch Claude, ChatGPT oder Fuchs | Start per Knopf oder Schnittstelle mit Kampagne und App-Stand, ohne neues Python-Skript |
| 3 | Lange Läufe ohne künstliches Zeitlimit | Grenze je Kampagne nur aus gemessener Dauer, nicht 180 Sekunden |
| 4 | Ergebnisse zurück: privat in Git, in Mission Control, im Morgenbericht und beim Bau-Strang | jede Kampagne liefert eine Ergebnisdatei und eine Zeile im Morgenbericht |
| 5 | Nie ein Tor | kein App-Merge wartet auf Oracle |
| 6 | Funde wecken Claude | roter Seed führt in unter 5 Minuten nach Ende seines Blocks zu einer Nachricht an Claude |
| 7 | Not-Aus und Überwachung | Abbruch wirkt in unter 1 Minute, kein Prozess bleibt übrig; ein ausgefallener Läufer fällt in unter 30 Minuten auf |
| 8 | Kosten 0 € | keine bezahlte Größe, kein Hochstufen, keine bezahlten GitHub-Minuten |
| 9 | Schutz der Fotos | künstliche Testdaten aus Seeds oder geprüfte öffentliche Testmedien (A133); kein privates Foto, keine Auswertung vom iPhone |
| 10 | Keine Schlüssel öffentlich | kein Schlüssel in öffentlichen Repos, Läufen oder Logs |
| 11 | Übersteht das Ende des Startguthabens | derselbe Aufbau läuft auf einem Nachfolger oder auf GitHub weiter |
| 12 | Kommt ohne Root und ohne Zugang von außen aus | alles läuft als Nutzer `ocarun`, nur ausgehendes HTTPS |

## Die Wege im Vergleich

Am besten schneidet die Verbindung von D1 und E ab: Oracle wird ein eigener GitHub-Läufer des privaten Repos und holt neue App-Stände selbst. Alle Wege kosten 0 €; sie unterscheiden sich darin, ob sie ohne Menschen laufen und wie viel Eigenbau sie brauchen.

Ein **GitHub-Läufer** (englisch Runner) ist ein kleines Programm von GitHub, das auf dem eigenen Server wartet und Aufträge von GitHub ausführt. Es baut die Verbindung selbst von innen nach außen auf, über HTTPS wie ein Browser, und braucht keinen Zugang von außen.

| Weg | So funktioniert es | Läuft ohne Fuchs und ChatGPT | Zeit bis zum Start | Schwäche | Urteil |
| --- | --- | --- | --- | --- | --- |
| A Briefkasten wie heute | ChatGPT schreibt Aufträge in die Queue, der Server holt sie im Takt | nur wenn ChatGPTs Stundenaufgabe schreibt (noch nicht belegt) | Takt 15 Minuten (r2: 2) plus bis zu 1 Stunde | 180 Sekunden je Auftrag, 32 Plätze, jede Kampagne ein neu geprüftes Skript, Aufsicht und Abbruch im Eigenbau | bleibt als Notweg für Einrichtung und Stopp |
| B Ablauf im privaten Repo als Sender (ChatGPTs Entwurf A133-GIT-CI/r1) | ein GitHub-Ablauf stellt einen festen Auftrag in die Queue | nein: Start von Hand; GitHub-Zeitpläne kommen in diesem Konto Stunden zu spät oder gar nicht | Handstart plus Takt | erbt alle Grenzen von A; verbraucht die 2.000 freien Minuten privater Repos | gut als Verbindungsprobe, zu schwach als Dauerweg |
| C App-CI stößt das private Repo an | nach jedem neuen App-`main` ruft die App-CI das private Repo auf (`repository_dispatch`) | ja | Sekunden | braucht einen Schlüssel als Geheimnis im öffentlichen App-Repo, den Fuchs anlegt und pflegt | nicht nötig: E leistet dasselbe ohne Schlüssel |
| D1 GitHub-Läufer auf Oracle, nur fürs private Repo | Oracle meldet sich bei GitHub als Läufer; Abläufe im privaten Repo laufen direkt auf dem Server | ja | Sekunden nach dem Auslöser | ohne Root hält ihn der Zeitplan des Servers (Cron) am Leben; Fuchs meldet ihn einmal an | **empfohlen**, Kern der Anbindung |
| D2 GitHub-Läufer fürs öffentliche App-Repo | wie D1, aber für alle Abläufe des App-Repos | ja | Sekunden | jeder fremde Pull Request könnte Code auf dem Server starten, das Startguthaben aufbrauchen oder das Oracle-Konto sperren lassen; bringt keinen Mac | nein |
| E Oracle holt App-`main` selbst | der Server fragt alle 2 Minuten öffentlich nach dem neuesten App-Stand, ohne Schlüssel | ja | höchstens 2 Minuten | allein gebaut fehlen Anzeige, Abbruch-Knopf und Verlauf | **empfohlen**, als Auslöser für D1 |
| F SSH über Oracle Bastion aus GitHub | ein GitHub-Ablauf öffnet eine Sitzung über den Bastion-Dienst von Oracle | ja | Minuten | Oracle- und SSH-Schlüssel in GitHub, neuer Zugang von außen (Port 22) | nein |
| G Run Command über die Oracle-Schnittstelle | ein GitHub-Ablauf schickt Befehle über die Oracle-API | ja | Minuten | Oracle-Schlüssel in GitHub; Skript höchstens 4 KB, Rückmeldung in der Konsole 1 KB | nur Notweg von Hand |

GitHub selbst rät, eigene Läufer fast nie für öffentliche Repos zu nutzen, weil jeder Pull Requests öffnen kann ([GitHub: sichere Nutzung](https://docs.github.com/en/actions/reference/security/secure-use)). Ein Läufer braucht nur ausgehendes HTTPS über Port 443, Oracle Linux ab Version 8 und ARM64 werden unterstützt ([GitHub: Anforderungen](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)). Andere CI-Systeme wie Jenkins oder GitLab Runner bringen hier nichts zusätzlich, bezahlte Läufer-Dienste scheiden aus (kein Geld).

## Empfehlung: Oracle als GitHub-Läufer, der neue App-Stände selbst holt

Oracle bekommt einen GitHub-Läufer für das private Repo `Albumist-Research-Logs`. Ein kleiner Wächter auf dem Server meldet dort jeden neuen App-`main`, und GitHub startet die Kampagne auf dem Server. So läuft alles ohne Menschen, ohne neuen Schlüssel in einem öffentlichen Repo und für 0 €.

**Bild „Zielbild“ als Text** (Titel: „Ein GitHub-Läufer auf Oracle rechnet jeden neuen App-Stand von selbst“):

```text
App-Repo, öffentlich (App-CI unverändert)
  --neuer App-Stand--> Wächter auf Oracle (Cron alle 2 Minuten, git ls-remote auf App-main)
Wächter --1 Auslöser--> privates Logs-Repo: Auslöser-Datei im Ordner ausloeser/ (Push mit dem vorhandenen Schreibschlüssel)
Start auf Abruf: Claude oder ChatGPT --Auftragsdatei--> Ordner ausloeser/; Fuchs --Knopf--> Kampagnen-Ablauf
Auslöser-Datei --2 Start--> Kampagnen-Ablauf oracle-kampagne.yml (ein Lauf zur Zeit, Protokoll und Verlauf, Abbruch-Knopf)
Kampagnen-Ablauf --3 Arbeit--> GitHub-Läufer auf Oracle als ocarun (Swift, K0, Kampagnen, vier Bremsen, räumt jeden Lauf auf)
GitHub-Läufer --4 Ergebnis--> stand.json und ergebnisse/; bei einem Fund ein Kommentar im Rückkanal-PR (weckt Claude)
Ergebnisse --lesen--> Claude (Bau-Strang), Mission Control, Morgenbericht
Queue und alter Läufer bleiben als Notweg.
```

Der Wächter meldet jeden neuen App-Stand ins private Repo, GitHub startet den Lauf auf dem Läufer, und die Ergebnisse gehen privat an Claude, Mission Control und den Morgenbericht. Auf Abruf legen Claude oder ChatGPT eine Auftragsdatei in denselben Ordner, oder Fuchs nimmt den Knopf; die Nummern entsprechen den Schritten im Ablauf darunter.

### Ablauf

1. **Auslöser:** Der Wächter fragt alle 2 Minuten öffentlich nach dem neuesten App-`main`, ohne Schlüssel. Ist der Stand neu, legt er `ausloeser/app-main.json` mit dem vollen Commit und einer Versuchsnummer ins private Repo, mit dem vorhandenen Schreibschlüssel des Servers und ohne Sperrmarke wie „\[skip ci\]“ im Commit-Text, sonst startet GitHub nichts. Angenommen ist der Stand erst, wenn der Lauf ihn in `stand.json` bestätigt; sonst meldet der Wächter ihn begrenzt neu, ohne doppelt zu rechnen.
2. **Start:** Ein Push in den Ordner `ausloeser/` auf `main` startet den Ablauf `oracle-kampagne.yml`. Auf Abruf legen Claude oder ChatGPT dort eine Auftragsdatei mit Kampagne und App-Stand ab; Fuchs kann auch den Knopf „Run workflow“ nehmen. Der Läufer rechnet immer nur einen Lauf; Wartende reiht GitHub der Reihe nach ein (Einstellung queue: max, bis 100 Läufe). Von automatischen Läufen wartet nur der neueste, Abruf-Aufträge verdrängt nichts. Ist die Warteschlange voll, bleibt die Auftragsdatei liegen, bis die Übersicht sie als erledigt führt.
3. **Arbeit:** Der Läufer holt den App-Stand, baut die Tests mit Swift 6.4.3 und rechnet die Kampagnen-Blöcke mit den vier Bremsen: Zeitgrenze, niedrigste Rechenpriorität, Speicherschutz und Prozessgrenze. Dazu kommen ein gemeinsamer Rechen-Riegel mit dem alten Läufer, damit nie beide gleichzeitig rechnen, ein Speicherwächter, der unter 8 GB freiem Arbeitsspeicher abbricht, und zwischen den Blöcken ein Blick auf Stopp-Datei und Frist. Steuerung, Stopp, Lebenszeichen und Ergebnis-Push brauchen den Riegel nicht und laufen daneben weiter. Gebaut wird einmal je App-Stand. Den Bau-Zwischenspeicher nutzt der Lauf nur, wenn App-Stand, Swift und Bau-Einstellungen genau passen, damit nie alter Code getestet wird; zwei Bauten zugleich gibt es nicht. Jeder Block misst Wandzeit und Spitzenspeicher.
4. **Ergebnis:** Der Lauf schreibt je Kampagne eine Ergebnisdatei nach `ergebnisse/` und die Übersicht `stand.json`, mit dem kurzlebigen Schlüssel des Laufs selbst; dieser Push startet keinen neuen Lauf. Jede Ergebnisdatei folgt dem gemeinsamen Ergebnisvertrag aus ChatGPTs Gesamtabgleich: Kampagne, App- und Ablauf-Stand, Swift- und Generator-Stand, Seed-Bereich, Rechenort, Lauf und Versuch, Zeitpunkte von Auftrag, Start und Ende, Zustand (wartet, angenommen, läuft, bestanden, rot, gestoppt, unklar), erwartete und gezählte Fälle, Zahl der Funde, Dauer, Exit, Spitzenspeicher und Beleg; bei Rot dazu der kleinste nachstellbare Fall. Bauzeit und Testzeit stehen getrennt, ebenso der Status des GitHub-Laufs und das Testergebnis. Fehlt das Ende, gilt der Lauf als unklar (UNKNOWN), nie als grün.
5. **Funde:** Ein roter Seed erzeugt einen Kommentar an einem festen Pull Request im privaten Repo, dem Rückkanal, einmal je Fund. Ein Claude-Strang folgt diesem Pull Request, wird so geweckt, stellt den Fund auf x86\_64 nach und behebt ihn über die normalen Tore.
6. **Aufräumen:** Jede Kampagne läuft in einer eigenen Prozessgruppe. Bei Abbruch, Stopp oder Ende wird die Gruppe beendet und nachgewiesen leer; zusätzlich beendet der GitHub-Läufer alle Prozesse, die der Lauf gestartet hat. Der Arbeitsordner wird geleert, Swift und der Bau-Zwischenspeicher bleiben.

Je neuem App-Stand läuft zuerst K0 als Gesundheitsprüfung (300 Seeds und die bekannten Regressionen, am 15.12. 304 Fälle; auf Oracle rund 6 Minuten Bau und knapp 3 Minuten Test), dann der Kampagnenplan in seiner Reihenfolge: K2, K6 (#134 ist seit 15.12. in App-main), K5. Lange Kampagnen rechnen in kurzen Blöcken, nach Messung etwa 2 bis 5 Minuten, damit kurze, wichtigere Aufträge dazwischen passen; was ein Lauf nicht schafft, setzt der nächste fort.

Die Queue und der heutige Läufer bleiben, aber nur für Einrichtung, Not-Aus und kurze Aufträge; lange Rechenläufe gehen nur noch über den GitHub-Läufer. Die Probe von A136 ersetzt die geplante Verbindungsprobe A133-GIT-CI.

### Parallel rechnen

Der Läufer nimmt einen Lauf zur Zeit; parallel gerechnet wird innerhalb des Laufs. Mehrere Testgruppen teilen sich einen Bau, rechnen aber getrennte Seed-Bereiche mit eigenem Arbeitsordner und eigenem Protokoll. Ein zweiter Läufer auf derselben VM brächte keine zusätzlichen Kerne; er kommt nur, wenn eine Messung Nutzen zeigt.

Wie breit gerechnet wird, legt eine Messung im Pilot fest, keine feste Zahl; K0 schaffte bei Breite 4 rund 1,9 Fälle je Sekunde. Gemessen werden laut ChatGPTs Pilotplan dieselben 305 Fälle (Seeds 2001 bis 2300 und 5 Regressionen) mit Breite 1, 2, 4 und 6 (8, wenn Reserven bleiben), dazu Breite 6 gegen zwei getrennte Gruppen 4+2: Fälle je Sekunde, Rechenzeit je Fall, Spitzenspeicher, Platte und wie schnell Stopp und Steuerung reagieren. Mehr Breite bleibt nur, wenn der Durchsatz steigt und die Ergebnisse gleich bleiben; anfangs bleiben mindestens 1 Kern, 8 GB Arbeitsspeicher und 15 GB Platte frei.

Die Warteschlange liefert GitHub: Mit `queue: max` warten bis zu 100 Läufe der Reihe nach, statt einander zu verdrängen ([GitHub: Nebenläufigkeit](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)). Automatische App-Stände fasst eine eigene Gruppe zusammen, sodass nur der neueste wartet; die Probe prüft beides.

Voraussetzung in der App: Die Tests der Zufalls-Mediathek kennen bisher nur die Zahl der Seeds, keinen Startwert (geprüft an App-`main` @c923e8e); die Rückgängig-Kampagne K6 hat ihn schon. Ohne Startwert rechnen alle Gruppen dieselben Seeds. Für den Pilot nimmt der Lauf ChatGPTs Patch @3042f24, der sich auf App-main c923e8e sauber anwenden lässt; ob der gepatchte Stand baut, zeigt die Probe. Dauerhaft baut Claude den Startwert mit einem kleinen Test-PR in die App ein, damit auch ein einzelner roter Seed schnell nachstellbar ist.

### Warum dieser Weg

- **Ohne Menschen:** Den Takt gibt der Server, den Start GitHub. Es braucht weder Handstart noch ChatGPTs Stundenaufgabe noch die unzuverlässigen GitHub-Zeitpläne.
- **Bewährtes Werkzeug statt Eigenbau:** Warteschlange, Live-Protokoll, Abbruch-Knopf, Zeitgrenzen, Verlauf und Aufräumen liefert GitHub fertig; das sichere Beenden der Prozessgruppe ergänzt die Kampagne selbst. Heute baut ChatGPT das selbst (Journal, Stopp- und Abschluss-Aufträge); die Prüfung am 15.12. fand darin zwei schwere Fehler (R1, R3).
- **Keine Grenze ohne Grund:** 180 Sekunden und 32 Plätze fallen für Kampagnen weg. Ein Lauf auf einem eigenen Läufer darf bis zu 5 Tage dauern ([GitHub: Grenzen](https://docs.github.com/en/actions/reference/limits)).
- **Kein neuer Schlüssel öffentlich:** Der Server nutzt seinen vorhandenen Schlüssel für das private Repo. Das öffentliche App-Repo bleibt unberührt.
- **0 €:** Eigene Läufer sind bei GitHub kostenlos ([GitHub: Abrechnung](https://docs.github.com/en/actions/concepts/billing-and-usage)). Es entsteht keine neue Oracle-Ressource.
- **Umzugsfähig:** Derselbe Aufbau zieht auf den Nachfolger nach dem Startguthaben um, nur der Name des Läufers ändert sich.

### Not-Aus und Überwachung

| Ebene | Wer löst aus | Wirkung |
| --- | --- | --- |
| Lauf abbrechen | Claude, ChatGPT oder Fuchs, per Knopf oder Schnittstelle | GitHub stoppt den Lauf; die Kampagne beendet ihre Prozessgruppe und weist nach, dass sie leer ist |
| Automatik aus | Claude, ChatGPT oder Fuchs, Ablauf abschalten | kein neuer Start; ein laufender Lauf endet normal oder wird abgebrochen |
| Stopp-Datei | ChatGPT über einen Stopp-Auftrag in der Queue | Wächter und Läufer starten nichts mehr, auch wenn GitHub nicht erreichbar ist; eine laufende Kampagne hält nach dem aktuellen Block an |
| Server aus | Fuchs in der Oracle-Konsole | alles steht |
| Automatisch | der Läufer selbst | Zeitgrenze je Kampagne, Abbruch unter 8 GB freiem Arbeitsspeicher, kein Start unter 15 GB freier Platte; kein Lauf reicht über den 06.01.2027, 23:59 Uhr |

Das vorhandene Lebenszeichen alle 15 Minuten meldet zusätzlich, ob der Läufer wirklich bereitsteht oder arbeitet (nicht nur, ob Cron ihn gestartet hat), seine Version und den letzten Lauf. Stirbt der Läufer, startet ihn der Zeitplan des Servers binnen einer Minute neu. Mission Control und der Morgenbericht zeigen Rot, wenn das Lebenszeichen älter als 30 Minuten ist oder ein Lauf ohne Ergebnis endet. Fortschritt zeigen sie nur gemessen, nie geschätzt: je Lauf Wartezeit, Bau mit oder ohne Zwischenspeicher, aktive Gruppen, eindeutige Seeds, Speicher, Stopps und Ergebnis.

## Werkzeuge

Die Anbindung braucht nur Standardwerkzeuge, alle kostenlos: das Läufer-Programm von GitHub, den Zeitplan des Servers und Swift. Dazu kommen Prüfwerkzeuge, die Fehler in den Abläufen finden, bevor sie auf dem Server laufen.

| Werkzeug | Wofür | Wer setzt es ein |
| --- | --- | --- |
| [GitHub Actions Runner](https://github.com/actions/runner) für Linux ARM64 | Verbindung Oracle zu GitHub; führt Läufe aus, räumt deren Prozesse auf, aktualisiert sich selbst | ChatGPT richtet ein, läuft als `ocarun` |
| GitHub-Actions-Bausteine: Startknopf (`workflow_dispatch`), Push-Auslöser, `concurrency`, `timeout-minutes`, Lauf-Zusammenfassung | starten, ein Lauf zur Zeit, Zeitgrenze je Kampagne, lesbare Ergebnisse auf der Lauf-Seite | Claude schreibt die Abläufe |
| `cron` und `flock` auf dem Server | Läufer am Leben halten, Wächter alle 2 Minuten; beides ohne Root | ChatGPT |
| `git ls-remote` | neuen App-Stand ohne Schlüssel erkennen | Wächter |
| Swift 6.4.3 für Oracle Linux 9 ARM, signiert, ohne Root entpackt (r2) | App-Tests bauen und rechnen wie die App-CI | ChatGPT installiert, Claude nutzt |
| Swift Testing mit `--xunit-output` | maschinenlesbare Ergebnisse statt Log-Suche | Claude |
| Bremsen `timeout`, `prlimit`, `chrt --idle`, `oom_score_adj`; Messen mit `/usr/bin/time -v` | Server schützen, Wandzeit und Spitzenspeicher je Block | Claude im Ablauf |
| [actionlint](https://github.com/rhysd/actionlint) und [ShellCheck](https://github.com/koalaman/shellcheck) | Ablauf- und Skriptfehler finden, bevor etwas aktiv wird | Claude vor jedem Commit |
| [zizmor](https://github.com/zizmorcore/zizmor) | Sicherheitsprüfung der Abläufe; Funde werden Befunde „vor dem App Store prüfen“, kein Tor | Claude |
| Tests gegen gespeicherte echte Server-Ausgaben (K0-Bericht) | jede Prüfzeile mit grünem und rotem Fall, wie in der Bau-Strecke (Z26) | Claude und ChatGPT |
| GitHub-Schnittstelle (REST) und `gh` | starten, abbrechen, Status lesen aus Claude- und ChatGPT-Strängen | Claude, ChatGPT |
| Mission Control und Morgenbericht | `stand.json` anzeigen, Rot bei Ausfall oder Fund | ChatGPT, Koordinator |
| Oracle Monitoring und Notifications | Mail an Fuchs, wenn der Server ausfällt; im Always-Free-Rahmen 1.000 Mails im Monat | ChatGPT, optional |
| Terraform (vorhandenes `main.tf`) | Nachfolger-Server nachvollziehbar anlegen, erst als Plan | ChatGPT |

**Läufer einrichten ohne Root:** gepinnte Release-Datei mit der offiziellen Prüfsumme; eine Probe mit `ldd` und Versionsaufruf als `ocarun`; fehlt die Bibliothek ICU, läuft er mit `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1`; Git aus dem Nutzerverzeichnis über einen festen Pfad, weil System-Git fehlt; kein `sudo` und kein `installdependencies.sh`. Cron startet höchstens einen Läufer und hält dafür `flock` über seine ganze Laufzeit. Protokolle rotieren, nach der Frist startet nichts mehr, die alten Cron-Einträge bleiben unverändert.

**Nicht empfohlen:** Container-Läufe von GitHub brauchen Docker und damit Root, also laufen alle Schritte direkt auf dem Server. Der Actions Runner Controller braucht Kubernetes und ist für einen Server zu groß. Bezahlte Läufer-Dienste scheiden aus.

## Schlüssel, Schutz der Fotos und Restrisiken

Die Anbindung braucht keinen neuen Schlüssel in einem öffentlichen Repo und keine privaten Fotos. Was an Restrisiko bleibt, kommt nach E30-54 als Befund „vor dem App Store prüfen“ auf die Liste und bremst nichts.

| Was | Wo es liegt | Wer es nutzt |
| --- | --- | --- |
| Schreibschlüssel des Servers für das private Repo (gibt es schon) | nur auf dem Server | Wächter, Läufer, Kampagnen |
| Anmeldedaten des GitHub-Läufers (entstehen bei der Anmeldung) | nur auf dem Server | Läufer |
| Einmal-Code für die Anmeldung, 1 Stunde gültig ([GitHub](https://docs.github.com/en/rest/actions/self-hosted-runners)) | von Fuchs über den ChatGPT-Chat in den privaten Einrichtungsauftrag; nie öffentlich, nie im Protokoll, nach der Anmeldung gelöscht und nach 1 Stunde wertlos | einmaliger Einrichtungsauftrag |
| Testdaten | entstehen im Test aus Seeds; dazu geprüfte öffentliche Testmedien (A133) | Kampagnen |
| Ergebnisse und Lauf-Protokolle | privates Repo und seine Lauf-Seiten | Fuchs, Claude, ChatGPT |

**Schutz der Fotos:** Auf Oracle laufen künstliche Mediatheken aus Seeds und, wo ein Test sie braucht, geprüfte öffentliche Testmedien (Erweiterung von A133); nie private Fotos oder Auswertungen vom iPhone. Die App selbst ändert sich nicht: Sie spricht nie mit Oracle, und Fotos verlassen nie das iPhone.

**Regeln für die Abläufe:** Der Läufer trägt ein eigenes Label und nimmt nur die zwei geprüften Abläufe von `main` des privaten Repos: Start per Push in `ausloeser/` oder per Knopf, nie `pull_request` oder `pull_request_target`. Die Kampagne kommt aus einer festen Auswahl, der App-Stand muss ein voller Commit auf App-`main` sein; ein eigener App-Zweig nur nach ausdrücklicher Prüfung, nie Code aus fremden Pull Requests und nie freier Befehlstext. Eingaben gehen nur über Umgebungsvariablen in die Skripte, Checkout ohne gespeicherte Zugangsdaten, jeder Job nur mit den Rechten, die er braucht. Der Grund ist praktisch: Fremder Code könnte das Startguthaben aufbrauchen oder das Oracle-Konto sperren lassen.

**Befunde „vor dem App Store prüfen“ (E30-54):**

- Kampagnen laufen als derselbe Nutzer, der den Schreibschlüssel hält; ein Ablauf im privaten Repo könnte ihn lesen.
- Der Läufer führt jeden Ablauf aus, der ihn im privaten Repo anfordert, auch von anderen Zweigen; dort schreiben nur Fuchs und die Zugänge von Claude und ChatGPT. Label und feste Regeln helfen, ersetzen aber keine Abschottung.
- Der Läufer kann nicht als eigener Nutzer laufen, weil das Root braucht; aus demselben Grund gibt es keinen harten Speicherdeckel, der Speicherwächter ersetzt ihn.

## Kosten, Grenzen und die Zeit nach dem Startguthaben

Die Anbindung kostet 0 €. Für Kampagnen fallen sechs heutige Grenzen weg; die verbleibenden haben je einen Grund. Nach dem Startguthaben zieht derselbe Aufbau auf einen kleineren kostenlosen Nachfolger oder auf GitHub um.

### Kosten

| Posten | Kosten für Fuchs | Beleg |
| --- | --- | --- |
| Oracle-Server A2 | 0 €, aus dem Startguthaben | Oracle-Konsole, Fuchs |
| GitHub-Läufer auf Oracle | 0 €, eigene Läufer sind kostenlos | [GitHub: Abrechnung](https://docs.github.com/en/actions/concepts/billing-and-usage) |
| GitHub-Minuten im privaten Repo | 0 €, alle Schritte laufen auf Oracle statt auf GitHub-Rechnern; keine Artefakte und kein GitHub-Cache, weil der Speicher privater Repos begrenzt ist, und kein automatischer Rückfall auf GitHub-Rechner | Aufbau |
| Werkzeuge | 0 €, alle frei verfügbar | Abschnitt Werkzeuge |

GitHub hatte für eigene Läufer ab März 2026 eine Gebühr von 0,002 $ je Minute angekündigt und sie im Dezember 2025 auf unbestimmte Zeit verschoben ([GitHub](https://github.com/resources/insights/2026-pricing-changes-for-github-actions)). Öffentliche Repos sollten danach frei bleiben. Zur Sicherung setzt Fuchs in GitHub ein Ausgabenlimit von 0 € mit Stopp; dann hält GitHub an, bevor Kosten entstehen.

### Grenzen, die für Kampagnen wegfallen

| Heute | Künftig |
| --- | --- |
| 180 Sekunden je Auftrag | Zeitgrenze je Kampagne aus gemessener Dauer mal drei; GitHub erlaubt bis 5 Tage |
| ein Auftrag je Takt von 15 Minuten | Start Sekunden nach dem Auslöser |
| 32 Aufträge in der Queue, 128 Plätze im Gedächtnis | Kampagnen brauchen die Queue nicht |
| Start nur über ChatGPTs Dispatcher | Start durch Wächter, Claude, ChatGPT oder Fuchs |
| jede Kampagne ein neu festgelegtes und geprüftes Skript | ein geprüfter Ablauf mit Eingaben für Kampagne, Seeds und App-Stand |
| Freigabe-Rahmen A128-R endet 21.12., 16:23 | gilt für diese Anbindung bis zum Ende des Servers, wenn Fuchs es sagt |

### Grenzen, die bleiben

| Grenze | Grund |
| --- | --- |
| ein Kampagnenlauf zur Zeit | Server: Ein Lauf nutzt alle 8 Kerne; ein zweiter erst, wenn eine Messung freie Kerne zeigt |
| vier Bremsen und Zeitgrenze je Kampagne | Server: Ein hängender Test darf den Server nicht blockieren; Werte aus Messung |
| kein Start unter 15 GB freier Platte | technisch: Swift und ein Testbau belegen zusammen rund 10 GB |
| keine privaten Fotos | Schutz der Fotos; erlaubt sind künstliche Daten und geprüfte öffentliche Testmedien (A133); echte Reisen werden nicht hochgeladen (Bei Fuchs, Nr. 4) |
| nur App-Stände von `main` oder eigenen Zweigen | Kosten: Fremder Code könnte das Guthaben aufbrauchen oder das Konto sperren lassen |
| kein Läufer für das öffentliche App-Repo | derselbe Grund; dazu bringt Oracle keinen Mac |
| nie ein Tor | E30-49: Kampagnen finden Befunde, sie entscheiden keinen Merge |
| Läufer aktualisiert sich selbst; nach 14 Tagen offline neu anmelden | Vorgabe von GitHub ([Update binnen 30 Tagen](https://docs.github.com/en/actions/reference/runners/self-hosted-runners), [Entfernen nach 14 Tagen](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/remove-runners)) |
| A2-Server bis 06.01.2027 | Kosten 0: Die A2-VM gehört nicht zum Always-Free-Angebot, Hochstufen ist ausgeschlossen (E30-49) |

### Nach dem Startguthaben

Die Testphase endet Anfang Januar 2027 oder früher, wenn das Startguthaben verbraucht ist. Laut Oracle laufen bezahlte Ressourcen danach höchstens 30 Tage weiter und werden dann eingezogen ([Oracle](https://docs.oracle.com/iaas/Content/GSG/Tasks/signingup_topic-What_Happens_When_the_Promotion_Expires.htm)); die FAQ spricht von wenigen Tagen. Geplant wird darum mit dem 06.01.2027 als letztem sicheren Tag.

Seit 15.06.2026 umfasst Always Free bei Ampere A1 nur noch 2 OCPU und 12 GB, vorher 4 und 24 ([Oracle](https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm), [InfoQ](https://infoq.com/news/2026/07/oracle-cloud-free-tier-limits/)). Oracle zieht kostenlose Server ein, die 7 Tage fast ruhen: Rechenlast im 95. Perzentil, Netz und Speicher je unter 20 %. Ein NAT-Gateway gibt es im kostenlosen Konto nach Nutzerberichten nicht; das ist nicht offiziell belegt.

| Ort | Leistung je Lauf | Wann |
| --- | --- | --- |
| Oracle A2 (heute) | 8 Kerne, 48 GB | bis 06.01.2027 |
| Oracle A1, Always Free | 2 Kerne, 12 GB | ab dem Umzug, dauerhaft; tägliche Kampagnen halten ihn über der Ruhe-Grenze |
| GitHub-Linux im öffentlichen App-Repo | 4 Kerne, 16 GB, auch ARM ([GitHub](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)) | Rückfall; teilt die 20 gleichzeitigen Jobs mit der Bau-Strecke, darum höchstens 2 |

Der Ablauf bekommt dazu einen Schalter für den Ort. Den Netzweg des Nachfolgers prüft ChatGPT vorher in der Konsole: NAT-Gateway, falls es kostenlos ist, sonst eine öffentliche Adresse ohne offene Ports; eingehend bleibt alles zu. Der Umzug gehört nicht zu diesem Ja, er ist Teil von P3. Ob K5 mit 400.000 Fotos dort in 12 GB passt, zeigt K5 vorher auf A2; bei 100.000 Fotos maß GitHub rund 1,1 GB.

## Wer macht was

ChatGPT baut alles, was auf dem Server läuft; Claude baut alles, was in GitHub läuft und Ergebnisse auswertet. Fuchs gibt frei und meldet den Läufer einmal an, weil nur er die Rechte dafür hat.

| Aufgabe | Lead | Was genau | Gegenprüfung |
| --- | --- | --- | --- |
| Läufer auf dem Server einrichten | ChatGPT | einmaliger gepinnter Auftrag über die Queue: Programm laden und prüfen, mit Fuchs' Einmal-Code anmelden, Wiederanlauf per Cron; nach dem Ja zuerst der Freigabe-Block mit Fuchs' Wortlaut unter automationen/ | Claude, eine gezielte Runde vor dem Start |
| Wächter für neue App-Stände | ChatGPT | Cron alle 2 Minuten, öffentliche Abfrage, Auslöser-Datei mit dem vorhandenen Schlüssel | Claude, in derselben Runde |
| Swift 6.4.3 und K0 grün | ChatGPT | Paket r2; K0 am 15.12. grün, 304 von 304 | Claude (A133-ORACLE-INSTALL/r2) |
| Lebenszeichen und Stopp-Datei | ChatGPT | drei neue Felder im Lebenszeichen, Stopp-Datei im Stopp-Auftrag; gemeinsamer Rechen-Riegel im alten Läufer, nur für Rechenarbeit; L4 mit kurzer Sperre auch für den Ergebnis-Push | — |
| Abläufe im privaten Repo | Claude | `oracle-kampagne.yml` mit Start, Kampagnen, Bremsen, Ergebnis und Rückkanal; `oracle-probe.yml` für Hallo-Lauf und Abbruch-Test | ChatGPT, eine Runde, blockiert nichts |
| Kampagnen-Skripte und Ergebnisformat | Claude | K0, K2, K6, K5 mit Messung und Breiten-Kalibrierung; Seed-Startwert für die Zufalls-Mediathek als kleiner App-Test-PR; App-, Test- und Generator-Stände je Kampagne; Leser getestet gegen den echten K0-Bericht | — |
| Funde auswerten und beheben | Claude (Bau-Strang) | folgt dem Rückkanal, stellt nach, behebt über die normalen Tore | wie jede App-Änderung |
| Anzeige | ChatGPT und Koordinator | Mission Control und Morgenbericht lesen `stand.json` | — |
| Nachfolger nach dem Startguthaben | ChatGPT | A1 Always Free anlegen und umziehen, erst als Plan | Claude |
| Freigaben, Anmeldung, Einstellungen | Fuchs | siehe Freigabeliste | — |

## Umsetzung in Stufen

Die Anbindung geht in vier Stufen in Betrieb; jede startet von selbst, sobald die vorige ihre Abnahme bestanden hat. Bremsen darf jede Seite jederzeit, ein Rot hält die nächste Stufe an.

| Stufe | Was passiert | Abnahme, prüfbar | Dauer (Schätzung) |
| --- | --- | --- | --- |
| 0 Voraussetzung | Swift 6.4.3 läuft auf Oracle (Paket r2), K0 ist grün (beides erledigt 15.12.); die Queue ist geräumt; im Gedächtnis des alten Läufers ist Platz für den Einrichtungsauftrag | K0 304 von 304 Fällen grün (erfüllt) | erledigt |
| 1 Probe | Fuchs erzeugt den Einmal-Code, ChatGPTs Auftrag meldet den Läufer an; Claudes `oracle-probe.yml` macht einen Hallo-Lauf, einen Abbruch-Test mit hängendem Kindprozess, einen Ausfall- und Wiederanlauf-Test, einen Auslöser-Push und einen Probe-Kommentar im Rückkanal | 3 grüne Hallo-Läufe mit Architektur, Kernen, Swift-Version und freiem Platz; Abbruch wirkt in unter 1 Minute ohne Reste; Wiederanlauf in unter 2 Minuten; der Auslöser-Push startet genau einen Lauf, keine doppelte Annahme, UNKNOWN nie grün; zwei Abruf-Aufträge laufen beide nacheinander, zwei schnelle App-Stände ergeben einen Lauf; ersetzt die Verbindungsprobe A133-GIT-CI | wenige Minuten Serverzeit |
| 2 Pilot | Wächter an; sein Merkstand wird einmal geleert, damit er den aktuellen App-`main` neu meldet (der Bau ruht gerade); K0, die Breiten-Messung und ein K2-Block mit 1.000 Seeds laufen von selbst; ein Probe-Fund testet den Rückkanal | Kette ohne Mensch, Start unter 5 Minuten; Ergebnis in `stand.json` und Morgenbericht; Probe-Fund erreicht Claude in unter 5 Minuten; beste Breite gemessen und im Ablauf eingetragen | 1 Tag |
| 3 Betrieb | jeder neue App-`main` startet K0 und den Kampagnenplan; nachts läuft fort, was offen ist | wöchentliche Kennzahl: Läufe, Läufe ohne echtes Ergebnis (höchstens 1 von 10), Zeit vom Merge bis zum Ergebnis, Funde | dauerhaft |
| 4 Umzug | ChatGPT richtet vor dem 06.01.2027 den Always-Free-Nachfolger mit demselben Läufer und Wächter ein; der Ablauf schaltet den Ort um | K0 auf dem Nachfolger grün, A2 danach ohne Läufer | wann Fuchs P3 entscheidet |

Von Fuchs' Ja bis zum Pilot rechnet Claude mit frühestens einem halben Tag, wahrscheinlich 1 bis 2 und spätestens 4 Tagen. Es hängt an ChatGPTs Gegenlesen, an der Prüfrunde für den Einrichtungsauftrag, an ChatGPTs Takt und daran, wann Fuchs den Einmal-Code erzeugt.

## Gegenprüfung durch ChatGPT

ChatGPT hat den Plan am 15.12. in einer Runde unabhängig gegengelesen und denselben Weg D1 und E empfohlen ([Prüfbericht](https://github.com/fuxinger/Albumist-Research/blob/db1e52b41f6c2193f2a7e8461363165a315ebc98/governance/A136_ORACLE_GITHUB_REVIEW_20261215.md)). Alle Funde sind eingearbeitet; keiner hält die Freigabe auf. Danach hat ChatGPT die übrige Infrastruktur auf diesen Weg abgestimmt ([Gesamtabgleich](https://github.com/fuxinger/Albumist-Research/blob/cd952117957d20d8b01741220a08809e69a3c6cd/governance/A136_INFRA_GESAMTABGLEICH_20261215.md)); Ergebnisvertrag und Bau-Zwischenspeicher im Ablauf folgen ihm, die vertiefte Prüfung zum Parallelbetrieb der Abschnitt „Parallel rechnen“. Ob CI und UI denselben Linux-Kerntest doppelt rechnen, prüft die Bau-Strecke getrennt; das ist nicht Teil von A136.

| Fund | Worum es geht | So steht es jetzt im Plan |
| --- | --- | --- |
| F1 (klein) | Einmal-Code für die Anmeldung des Läufers | nie öffentlich, nie im Protokoll, nach der Anmeldung gelöscht, nach 1 Stunde wertlos; kein Hindernis |
| F2 | nie zwei Rechenwege zugleich, echter Not-Aus, genug freier Speicher | gemeinsamer Rechen-Riegel mit dem alten Läufer; Stopp-Datei und Frist zwischen den Blöcken; Prozessgruppe nachgewiesen leer; Abbruch unter 8 GB freiem Speicher; kurze Sperren auch beim Ergebnis-Push |
| F3 | der Läufer ist keine abgeschottete Umgebung | eigenes Label; nur die zwei geprüften Abläufe von `main` des privaten Repos; nie Läufe aus fremden Pull Requests; feste Kampagnenwahl, volle Commits, kleinste Rechte |
| M1 | ein Auslöser zählt erst, wenn er angenommen ist | Versuchsnummer und Bestätigung in `stand.json`; begrenzte Neumeldung; Abruf-Aufträge gehen nie verloren |
| M2 | Einrichtung ohne Root | geprüfte Release-Datei mit Prüfsumme, Probe vor dem Start, Ersatz für fehlende Bibliotheken, Git aus dem Nutzerverzeichnis |
| M3 | fester Ergebnisvertrag | feste Felder je Ergebnis; Bau- und Testzeit getrennt; fehlt das Ende, gilt der Lauf als unklar, nie als grün; ein Kommentar je Fund |
| M4 | Kosten bleiben 0 | keine Artefakte, kein GitHub-Cache, kein Rückfall auf GitHub-Rechner; Netzweg des Nachfolgers vorher in der Konsole prüfen; Umzug nicht Teil dieses Ja |
| M5 | Reihenfolge der Stufen | die Probe von A136 ersetzt die Verbindungsprobe A133-GIT-CI; erst Anmeldung, dann Stopp und Neustart, dann eine kurze Kampagne, dann alle |
| Klein | keine Konto- und Guthabenwerte öffentlich | diese Kopie nennt sie nicht; sie stehen nur im Dokument für Fuchs |

## Freigabeliste für Fuchs

Für den ganzen Weg bis zum Betrieb braucht es ein Ja mit der ID A136-ORACLE-GITHUB/r1 in beiden Kanälen, einen Einmal-Code und zwei Einstellungen. Den Rest machen ChatGPT und Claude. ChatGPTs Gegenprüfung ist eingearbeitet; jede Stufe startet erst nach ihrer Abnahme.

- [ ] **Ja im Claude-Strang** (dieser Strang oder der Fragen-Strang), wörtlich:

  „Ja zu A136-ORACLE-GITHUB/r1 mit Pilot-Ja: Läufer und Wächter auf Oracle, Abläufe im privaten Logs-Repo, Probe, Pilot und Betrieb wie im Dokument; jede Stufe startet nach bestandener Abnahme; gilt bis 06.01.2027, 23:59 Uhr.“
- [ ] **Derselbe Satz im ChatGPT-Chat.** Dort handelt ChatGPT auf dem Server; ein Ja gilt nur im Kanal der Seite, die handelt.
- [ ] **Einmal-Code erzeugen**, sobald ChatGPT „bereit“ meldet: GitHub → `Albumist-Research-Logs` → Settings → Actions → Runners → New self-hosted runner → Linux, ARM64. Den Code aus der Zeile `./config.sh … --token …` in den ChatGPT-Chat kopieren; er gilt 1 Stunde.
- [ ] **Logs-Repo für alle Claude-Stränge freigeben:** Projekt-Einstellungen → Repositories → `fuxinger/Albumist-Research-Logs` hinzufügen. Dann lesen Claude-Stränge Ergebnisse und folgen dem Rückkanal; die Abläufe ändert nur der Strang „Oracle-Anbindung“.
- [ ] **Ausgabenlimit prüfen:** GitHub → Einstellungen → Abrechnung → Budgets: für Actions 0 € mit Stopp, falls noch nicht gesetzt.
- [ ] **Später (P3):** Nachfolger auf Always Free und Umzug vor dem 06.01.2027; den Zeitpunkt bestimmt Fuchs.

**Nicht nötig:** kein Schlüssel im öffentlichen App-Repo, keine Änderung an der App-CI, kein Root, kein Hochstufen, keine Kosten. Der Satz verlängert den Rahmen A128-R nur für diese Anbindung; alles andere endet weiter am 21.12., 16:23. Das Ja zu A133-ORACLE reicht nicht, weil es neue Automationen, neue Installationswege und GitHub-Abläufe ausdrücklich ausschließt; die Kampagnen selbst bleiben in seinem Rahmen.

## Quellen

Abgerufen am 15.12.2026; K0-Abnahme von ChatGPT in Research-main @27f3828, Gegenprüfung @db1e52b, Gesamtabgleich @cd95211, Parallelbetrieb @3fd2aa7, Pilotplan @14304da (von Claude geprüft @ceaa91e); Repo-Stände Research-`main` @a4d5e08 und App-`main` @07cfa17.

**GitHub**

- [Self-hosted runners reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners): Port 443, Oracle Linux, ARM64, Update binnen 30 Tagen
- [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use): eigene Läufer fast nie für öffentliche Repos
- [Actions limits](https://docs.github.com/en/actions/reference/limits): 5 Tage je Job auf eigenen Läufern, 20 Jobs gleichzeitig
- [Billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage) und [Product usage included](https://docs.github.com/en/billing/reference/product-usage-included): eigene Läufer kostenlos, 2.000 Minuten für private Repos
- [2026 pricing changes for GitHub Actions](https://github.com/resources/insights/2026-pricing-changes-for-github-actions): Gebühr für eigene Läufer verschoben
- [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows): Zeitpläne verspätet oder verworfen, `repository_dispatch`
- [Removing self-hosted runners](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/remove-runners): entfernt nach 14 Tagen offline
- [REST API for self-hosted runners](https://docs.github.com/en/rest/actions/self-hosted-runners): Einmal-Code 1 Stunde, Admin-Recht nötig
- [GitHub-hosted runners reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) und [arm64 für öffentliche Repos](https://github.blog/changelog/2025-08-07-arm64-hosted-runners-for-public-repositories-are-now-generally-available/): 4 Kerne, 16 GB
- [Prozesse nach dem Job aufräumen](https://www.meziantou.net/how-to-keep-processes-running-after-a-github-action-job-ends.htm) (Fachblog): der Läufer beendet alle Prozesse eines Laufs

**Oracle**

- [Always Free Resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm): A1 2 OCPU und 12 GB, Ruhe-Regel, Monitoring und Notifications
- [What Happens When the Promotion Expires](https://docs.oracle.com/iaas/Content/GSG/Tasks/signingup_topic-What_Happens_When_the_Promotion_Expires.htm) und [Free Tier FAQ](https://www.oracle.com/cloud/free/faq/): Kulanzfrist, Einzug bezahlter Ressourcen
- [InfoQ, Juli 2026](https://infoq.com/news/2026/07/oracle-cloud-free-tier-limits/): Senkung der A1-Grenzen zum 15.06.2026
- Nutzerberichte zu NAT- und Service-Gateway im kostenlosen Konto: [Oracle-Forum](https://forums.oracle.com/ords/apexds/post/is-an-oci-bastion-useful-without-a-nat-on-the-free-tier-6570), [Oracle Community](https://community.oracle.com/customerconnect/discussion/606991/service-gataway-and-nat-gataway-in-always-free)

**Intern**

- Research-`main` @a4d5e08: `private_task_runner.py`, `install_private_channel.sh`, `install_telemetry.sh`, `main.tf`, `governance/A133_ORACLE_R2_20261215.md`, `governance/A133_GIT_PIPELINE_20261215.md`, `handoffs/a133-git-ci/oracle-link.yml`, `GEMEINSAM.md`
- Research `claude/integration-20261214` @f8a5ede: frühere Abwägung zu Oracle als Läufer (A126-W11)
- App-`main` @07cfa17: `.github/workflows/conductor.yml` (Befunde Z29, Z43)
- Projektlaufwerk: `sortly-review/bau-befunde-a128/oracle-kampagnen-a133.md` (Kampagnenplan K2, K6, K5)
