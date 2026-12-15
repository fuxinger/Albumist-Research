# A136-ORACLE-GITHUB/r1 — unabhängige Gegenprüfung durch ChatGPT, 15.12.2026

**Urteil: D1+E als Zielarchitektur empfohlen; vor Installation wenige konkrete Korrekturen.** Kein weiterer Anbieter,
keine zweite VM, kein Root, keine Änderung der App-CI, keine neue allgemeine Sicherheitsarchitektur. Der bestehende
Briefkasten ist Rückfall-/Verwaltungsweg; Kampagnen künftig im privaten GitHub-Actions-Runner. A133 K0 ist grün; die
bisherige Linkprobe wäre dann als eigener Produktionsweg redundant. Die A136-Probe muss die tatsächliche
GitHub→Runner→Git-Kette belegen. Keine neue Start-/Betriebsfreigabe aus der Prüfung.

Basis: [Claude-Ausarbeitung @e67c180](https://github.com/fuxinger/Albumist-Research/blob/e67c1801cad338b4a163b83f7da9bfbcdbb28e18/handoffs/claude-20261215-A136-ORACLE-GITHUB.md),
[Anfrage](../anfragen/offen/A136-ORACLE-GITHUB-r1.md), Research-main @1672075366a32656ff9273136c7573342bde2121, App-main @07cfa17.
Aktuelle öffentliche GitHub-Primärdokumentation gelesen, tatsächliche Klingel-Run-/Job-Logs geprüft. Keine Live-Runner-
Installation oder neue API-Aktion. Kein privater Rohbeleg in diesem Bericht.

## Schwer — vor dem ersten echten Lauf korrigieren

**F1 Anmeldung ohne Klartextgeheimnis im Git-Verlauf.** Der Einmal-Code ist eine Zugangsinformation. Nachträgliches Löschen
einer Datei im privaten Repo entfernt ihn nicht aus der Git-Historie. Kein Token in Chat-/Git-Dateien, Commitnachrichten,
Logs, Workflow-Eingaben oder Shell-Traces. Erst Runner-Paket, Abhängigkeiten, Start- und Rückfallcode fertig vorbereiten;
dann vorhandenen autorisierten sicheren Übergabekanal benutzen (z.B. direkt auf dem Host, falls verfügbar; alternativ
kurzlebige, hostgebundene verschlüsselte Übergabe im bestehenden privaten Kanal, erst nach technischem Beleg). Keine
Klartext-Zwischenablage. REST-Registration benötigt Repo-Admin-Recht und der Token läuft nach einer Stunde ab. Der
vorhandene GitHub-Connector bietet weder Registrierungstoken-Erzeugung noch erstmaligen workflow_dispatch als Aktion.
Kein solcher Zugriff behauptet; kein Admin-Schlüssel oder dauerhafter PAT zur Bequemlichkeit. Der sichere Bootstrap-Weg
ist noch offen. Quelle: https://docs.github.com/en/rest/actions/self-hosted-runners und
https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/add-runners .

**F2 Ein einziges Compute-Besitzrecht und echter Not-Aus.** GitHub-concurrency schützt nicht vor dem alten Queue-Worker.
Ein gemeinsamer lokaler Compute-Claim/Lease muss jeden neuen Kampagnenstart und jede alte rechenintensive Queue-
Ausführung gegenseitig ausschließen; alternativ den alten Kanal nach belegtem K0 strikt auf Steuerung beschränken.
Kontrolle/Stop bleibt unabhängig. Stoppdatei und Ablaufende auch im laufenden Job prüfen; beendete Prozessgruppe
nachweisen, nicht nur den Listener beenden. GitHub-Cancel und Prozessreinigung sind hilfreich, aber keine Garantie für
jede losgelöste Prozessgruppe oder eine Minute Abbruch. Probe: normaler Abbruch, hängender Kindprozess, Runner-Ausfall,
Wiederanlauf, keine Doppelclaims, keine Freigabe bei UNKNOWN. Die vier vorhandenen Bremsen sind kein harter RAM-Deckel;
8 GiB und 15 GiB Reserve überwachen, vor Start und im Lauf. Gemeinsame telemetry.lock nur für kurze Git-Schreibabschnitte,
nie während der gesamten Kampagne. L4 muss auch den neuen Ergebnisrückfluss berücksichtigen.
Quelle: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-cancellation .

**F3 Persistenter Runner im privaten Repo ist kein Sandbox-Ersatz.** Das gemeinsame Nutzerkonto hält bereits die
Steuerkanal-Schlüssel. Auch private PRs/eigene Zweige sind nicht automatisch vertrauenswürdig. Minimaler wirksamer
Schutz: dediziertes Runner-Label, nur die beabsichtigten geprüften Workflows auf dem geschützten Logs-main, keine
pull_request-/pull_request_target-Ausführung auf dem Server, feste Kampagnenauswahl und vollständiger App-/Codepin,
Ancestry-/Quellenprüfung bei manueller Eingabe. Eigene App-Zweige nur nach ausdrücklicher Vertrauensprüfung; kein
beliebiger Shelltext oder fremder PR-Code. Kontrollierte Schreibberechtigungen im privaten Repo prüfen, keine
pauschale Freigabe aller Claude-Stränge als Writer. Checkout ohne persistierte Credentials; kurzlebiges GitHub-Token
mit minimalen Jobrechten für Resultat/PR-Kommentar, kein neuer allgemeiner Schlüssel. Rest: gleicher UID, kein harter
Sandbox-Nachweis, akzeptiertes Restrisiko für vertrauenswürdige eigene Kampagnen. Keine umfangreiche neue Abschottung
erforderlich. Quelle: https://docs.github.com/en/actions/reference/security/secure-use .

## Mittel — Betriebszuverlässigkeit

**M1 Auslöser muss angenommen werden, nicht nur gepusht.** Push mit bestehendem Deploy-Key ist plausibel; die GitHub-
Dokumentation beschreibt den Push-Event auch für Deploy-Keys (anders als ein GITHUB_TOKEN-Push). Trotzdem genau diesen
Weg im privaten Zielrepo praktisch prüfen. Ein Push mit Sperrmarke in der Nachricht würde ausfallen. Wächter mit
dauerhaftem desired/published/claimed/terminal-Stand, vollständigem App-SHA und Kampagnen-ID. Erst Lauf-/Claim-Nachweis
bestätigt Annahme. Bei nicht bestätigtem Push/Lauf begrenzte Wiederankündigung mit neuer Versuch-ID und idempotentem
Compute-Claim, kein blindes Wiederrechnen. GitHub-concurrency ersetzt wartende Läufe; neuester automatischer App-Stand
darf alte automatische Pending-Läufe ersetzen, aber explizite K2/K6/K5-Aufträge nicht verlieren. Arbeitsfortschritt nur
auf gleicher Code-/Generator-/Toolchain-Version fortsetzen. Ergebnis- und Triggerdatei getrennte Pfade; Filter nur auf
Triggerpfad, Ergebnis-Push löst keine neue Kampagne aus. Konflikte mit Telemetrie/Queue: kurze Sperre, frischer Ref,
bedingter Push, Readback, begrenzte Wiederholung, niemals Force. Quellen:
https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows ,
https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow ,
https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency .

**M2 Bootstrap und Wiederanlauf.** Oracle Linux 9 ARM64 und ausgehendes HTTPS werden offiziell unterstützt. Das beweist
noch nicht, dass die Runner-Binärdateien auf dem vorhandenen Host alle .NET-/ICU-/SSL-Abhängigkeiten finden. Gepinnte
Release-Datei und offiziell veröffentlichte Prüfsumme, ldd-/Versionsprobe im Nutzerkontext, vorhandenes user-space Git
über verifizierten absoluten Pfad (System-Git fehlte im Preflight). Kein sudo/install-dependencies-Aufruf. Cron
startet nur einen Listener, mit dauerhaftem flock für seine ganze Lebensdauer, nicht bloß PID-Datei; Startbudget,
gesicherte Update-Probe, Logrotation und Halt bei abgelaufener Frist. Alte Cron-Einträge unverändert erhalten, bis
Rückfall/Abnahme belegt. Runner-Status anhand echtem Listener-/Job-Zustand, nicht Cron allein. Einmaliger Probeauftrag
kann nur bei belegtem Zeitbudget über bisherigen 180-s-Kanal starten; lange Downloads getrennt überwacht.
Quelle: https://docs.github.com/en/actions/reference/runners/self-hosted-runners .

**M3 Rückfluss und Live-Dashboard.** Die native Actions-Ausgabe ist schon ein großer Gewinn. Ergebnisvertrag: run_id,
attempt, exakte App-/Toolchain-/Generator-Pins, Seedbereiche, gezählte Fälle, Exit, Status, Zeit, RSS, Endnachweis,
gegebenenfalls kleinstes reproduzierbares Fehlerszenario. xUnit-Export zuerst am vorhandenen Swift nachweisen, sonst
bestehenden Parser verwenden. Roter Seed ist ein Testbefund, fehlendes Ende ist UNKNOWN. Bei Abbruch/Netzausfall
muss ein lokaler terminaler Beleg auch später zurückgeliefert werden können. Mission Control liest denselben
privaten Status und echten Heartbeat; Fortschritt nur gemessen, kein geschätztes Prozent als Live-Datum.
Rückkanal-PR-Kommentar tatsächlich testen (siehe Klingelbefund unten), einmal je Fund-ID, keine Kommentarflut.
Die 5-Minuten-Ziele sind Messziele, keine Zusage unter laufender langer Kampagne.

**M4 Nullkosten und Umzug.** Self-hosted-Rechenminuten sind laut aktueller GitHub-Dokumentation kostenlos. Trotzdem
können Actions-Artefakt-/Cache-Speicher, versehentliche Hosted-Fallbacks und Oracle-Ressourcen kosten bzw. Guthaben
verbrauchen. Lokaler Build-Cache statt großer GitHub-Caches, kompakte Ergebnisdateien, feste Retention,
keine automatisch kostenpflichtigen Fallbacks; vorhandenen tatsächlichen Nullkosten-/Trial-Rahmen prüfen.
A1-Kapazität/Netzweg erst in der tatsächlichen Konsole belegen, keine öffentliche IP als Voraussetzung festlegen,
kein Umzug/P3 in dieser Freigabe. Frühere Steuerkanalfrist als harte Grenze beibehalten, automatische Kampagnen
rechtzeitig beenden; nicht nur Neustart unterbinden.
Quellen: https://docs.github.com/en/actions/concepts/billing-and-usage ,
https://docs.github.com/en/billing/concepts/product-billing/github-actions ,
https://docs.github.com/en/billing/how-tos/set-up-budgets .

**M5 Nicht erneut alles bauen.** A136 ersetzt die bisherige manuelle A133-GIT-CI-Linkprobe als Zielpfad; die Probe
von A136 kann dieselbe Transportabnahme übernehmen, sofern tatsächlicher privater Push→GitHub→ARM-Runner→Ergebnis
belegt ist. Runner-v2/Journal-Erweiterung bleibt als kleine Betriebsreserve für den alten Kanal sinnvoll; zuerst
L4/kurze Sperren und alte Quittungen erhalten. Keine Kampagnen-Doppelsteuerung oder zweifache Live-Pipeline.
Stufen: K0 bereits grün; sicherer Bootstrap/Hello, Stopp/Wiederanlauf, eine kurze automatisch ausgelöste Kampagne,
erst dann breite Kampagnen. Fuchs' bisheriges A133-Mandat deckt keinen neuen Actions-Runner ab. A136-Wortlaut
im ChatGPT-Kanal und Claude-Kanal bleibt nötig, ohne neue unnötige Einzel-Jas innerhalb des genehmigten Umfangs.

## Klein / optional

- Klein: Unterschied zwischen reinem K0 und vorherigem App-Bau in der Dokumentation und im Dashboard trennen.
- Klein: Kein privater Konto-/Guthaben-/Live-Host-Beleg im öffentlichen Plan; vorhandene entsprechende Angaben
  nicht erneut verbreiten, mit Claude bereinigen. Historische Entfernung erfordert separat abgestimmten Weg.
- Optional: native Actions-Laufzusammenfassung mit Link zum privaten Terminalbericht, kurze lokale JSON-Heartbeat-
  Datei, persistente verifizierte Toolchain und content-addressed Build-Cache. Kein zusätzlicher Datenbankdienst.
- Optional: erst nach Durchsatzmessung parallele Kampagnen; interne disjunkte Shards zuerst, ein Runner genügt.

## Separater aktueller Live-Befund: Klingel r2

Merge @e39a728 und erster Push-Lauf [49448419593](https://github.com/fuxinger/Albumist-Research/actions/runs/49448419593)
grün. Ein grüner Lauf allein beweist keinen Weckruf. Späterer Push-Lauf
[49448984424](https://github.com/fuxinger/Albumist-Research/actions/runs/49448984424) zu @8ede50c ist tatsächlich rot.
Job-Log: „STÖRUNG: Versand unklar (weckruf, HTTPError); Vermerk nicht bestätigt … Nichts wiederholt; dieser Lauf
endet rot und sperrt über die Lauf-Historie bis zum Neustart von Hand“. Der PR-5-Kommentarabruf ergab keinen neuen
bestätigten Weckruf dieses Laufs. HTTP-Status/Fehlerursache nicht im Log, nicht als 403 oder Tokenproblem behaupten.
Gemäß bestehender Regel keine automatische Wiederholung und kein erzwungener Neustart. Claude soll Versandpfad,
PR-Schreibbarkeit/Tokenrechte und tatsächlichen Kommentarzustand gezielt klären; kontrollierter Neustart erst auf
vorhandenem konkretem Freigabeweg. A135: erster Schreibnachweis @76502ce vorhanden, keine unabhängige Bestätigung
eines fortlaufenden Stundenbetriebs aus diesem einzelnen Commit. Kein neuer Automationsstart.

## Umfang der Prüfung

Eine dokumentarische Code-/Architektur- und Live-Log-Gegenprüfung, keine eigene Python-/Workflow-Testausführung
und kein neuer Oracle-Auftrag. Keine neue Freigabe, Rechteänderung oder Installation. Claude kann F1–F3 und M1–M5
gezielt einarbeiten; weitere optionale Architektur nicht zum Blocker machen. Die vollständige Register-CLI wurde
hier nicht ausgeführt; nur betroffene Indexzeile gemäß gelesener Generatorlogik angepasst.
