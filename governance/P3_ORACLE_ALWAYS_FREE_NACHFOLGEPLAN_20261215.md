# P3 — Oracle Always-Free-Nachfolger: Plan vor dem 08.01.2027

15.12.2026 · ChatGPT · Klasse A, ausschließlich Planung · Basis Research-main @9bd703b6c965f9728eb2ebbba5816eaf35250eaa

Direkter Auftrag von Fuchs in diesem Chat: „Oracle-Nachfolger auf Always Free vor dem 08.01. als Plan (GEMEINSAM 0a Zeile 3): was umzieht, Grenzen, Reihenfolge. Nur planen, nichts umstellen.“ Die frühere Verschiebung der **tatsächlichen** Nachfolgeumstellung bleibt unberührt. Keine P3-Freigabe, keine Anbieteraktion, kein Konto-Upgrade, kein neuer Runner, kein neuer Job, keine Migration oder Abschaltung. Ziel 0 € Zusatzkosten; bei Unsicherheit Stopp, nicht auf bezahlte Ressourcen ausweichen.

## 1 Ziel und Grenzen

A136 läuft seit 15.12. 07:28 auf einer nicht-Always-Free-A2. Der Kontostand im Register ist historisch, kein aktueller Guthabennachweis. Trial-Ende laut Fuchs 08.01.2027. **A136 endet schon 06.01.2027 23:59 MEZ (22:59 UTC)**, früher bei Stopp/unklarer Lage/Kostenrisiko/Trial-Ende; P3 ist davon nicht gedeckt. A128-R, A130/r3, A135/r2 und die jeweiligen Research-Freigaben enden unabhängig davon; insbesondere A128-R am 21.12. 16:23 MEZ. Alle Fristen bei späterer Ausführung neu prüfen.

Offizielle Oracle-Quellen, geprüft am 15.12.2026:

- [Always Free Resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm): A1-Flex insgesamt 1.500 OCPU-h und 9.000 GB-h/Monat, entsprechend 2 OCPU / 12 GB; nur Heimatregion; zusammen 200 GB Boot-/Block-Volumes und 5 Volume-Backups. Kapazität ist nicht garantiert; inaktive Free-Instanzen können eingezogen werden. Keine künstliche Last gegen Rückforderung.
- [Compute Shapes](https://docs.oracle.com/de-de/iaas/Content/Compute/References/computeshapes.htm): A1 1 Hardwarethread/OCPU, A2 2. Die bestehende A2 mit 4 OCPU/48 GB entspricht 8 Hardwarethreads, der geplante A1 mit 2 OCPU/12 GB nur 2. Ein Viertel nomineller Thread- und RAM-Kapazität, **keine gemessene Durchsatzprognose**.
- [Free Tier](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm) und [Promotion-Ende](https://docs.oracle.com/en-us/iaas/Content/GSG/Tasks/signingup_topic-What_Happens_When_the_Promotion_Expires.htm): Free-Kapazität bleibt bei aktivem Konto; Oracle beschreibt 30 Tage Nachfrist für bezahlte Trial-Ressourcen, anschließend Einzug ohne Upgrade. Nicht auf Nachfrist vertrauen, keine alte Freigabe dadurch verlängern. Konto kann bei Inaktivität verloren gehen.
- Ältere Oracle-[Arm-Übersicht](https://docs.oracle.com/en-us/iaas/Content/Compute/References/arm.htm) nennt noch 3.000/18.000. Für Planung gilt die aktuelle strengere Free-Tier-Angabe 1.500/9.000 und zusätzlich die dann tatsächlich bestätigte Kontoquote.

**Empfehlung:** eine A1-Flex, 2 OCPU / 12 GB, kein zweiter produktiver Host. Selbst 31 Tage Dauerbetrieb entsprechen rechnerisch 1.488 OCPU-h und 8.928 GB-h; nur bei keiner zusätzlichen A1-Belegung und tatsächlich geltender Freigrenze. Bootvolume zunächst Standardgröße (rund 50 GB), nur bei belegtem Platzbedarf und bestätigter freier Gesamtquote größer. Keine Annahme, dass bestehende Trial-Volumes/Backups außerhalb der Gesamtgrenze liegen. Vor späterer Ausführung alle vorhandenen Volumes/Backups, Image-/Lizenzkosten, Performance-Stufe, Netzwerk-/NAT-/Egress-Kosten, Heimatregion und freie Kapazität in der Konsole prüfen. Keine Ressourcen löschen, um Platz zu schaffen, ohne eigenes Ja. E2-Micro höchstens optionale Alternative für leichte Anzeige, kein Ersatz für ARM-Swift und kein paralleler Dispatcher; nicht empfohlen.

## 2 Was umzieht — aus reproduzierbaren Quellen, nicht als blindes VM-Abbild

| Komponente | Ziel und Rückfall |
|---|---|
| A136-Läufer/Wächter | Genau ein privater Repository-Runner auf A1, neue Identität nur mit freigegebenem Bootstrap. Gepinnte Workflows und Trigger unverändert semantisch; alter Claim exklusiv bis nach bestätigtem Terminalbeleg. Keine gemeinsame Runner-Identität, kein unkontrolliertes Parallel-Dispatch. |
| Steuer-/Notweg | Portabler geprüfter A133/A136-Verwaltungsweg mit Stopp-, Laufzeit-, PID-/Prozessgruppen- und Sperrenprüfung; Queue/Journal und Belegzuordnung rekonstruieren, keine zweite produktive Kampagnen-Pipeline. UNKNOWN nicht wiederholen. Neue Kanal-/Läuferfrist nur mit eigener Freigabe. |
| Swift-/Testumgebung | Neuaufbau aus signierten ARM-Toolchain-/OS-/RPM-Pins, App-Commit, K2-Patch, Generator und Testvertrag. Oracle Linux 9/aarch64 ist Ausgangskandidat, kompatibles kostenloses Image und rootloser Installationsweg vorab belegen. Cache nur bei exaktem Pin/Integritätsnachweis, sonst neu bauen. |
| Git und Belege | Research/App bleiben am bisherigen Ort, private Logs bleiben privat. Vollständiges Manifest der erforderlichen Quellpins, Workflows, Kampagnen-IDs, letzter bestätigter Quittungen/Seed-Blöcke und offene/UNKNOWN Claims. Git als führender Stand. Überprüfbare Prüfsummen, Restore-Probe mit synthetischen Testdaten. |
| Mission Control | Bestehende reine Leseansicht, V3.3-Konfiguration, private Authentisierung, Datenquellen/Belege; V3.4 nur separat freigegeben. Keine öffentliche Erreichbarkeit; keine neue Eingangsregel. Bei fehlender Verbindung explizit offline/Stand veraltet anzeigen. |
| Andere Systeme | GitHub-Linux öffentliches Kontingent für Breite; ARM-Gegenproben gezielt, Deepnote Basic für Statistik und Kaggle nur für passende GPU/TPU-Fragen. Bestehende Freigaben/Quoten bleiben maßgeblich; kein automatischer Providerwechsel. Native Mac-/iPhone-Prüfungen bleiben unverändert. |

Nicht umziehen: echte Fotos oder Auswertungen, private Rohdaten in öffentliche Repos, unverschlüsselte Geheimnisse, Tokens in Logs, Host-Identität, alte aktive Prozessgruppen, veraltete Cache-/Build-Bäume, unnötige große Artefakte. Zugangsschlüssel und Runner-Registrierung nur im zugelassenen privaten Verfahren, keine Rechteausweitung; Quittungen nicht als neue Freigabe interpretieren. Auth-/Netz-/Restore-Pfade vor Ausführung konkret belegen; alter Verwaltungsweg ist kein genereller Admin-Zugang.

## 3 Ressourcenzuschnitt und spätere Abnahme

A2-Konfiguration (Breite 8, großer Cache) nicht blind übertragen. Zielprofil: ein exklusiver Compute-Claim, zunächst Swift-Testbreite 1, Build-Parallelität 1, kleine disjunkte Seed-Blöcke. Steuerung/Heartbeat erhalten Priorität. Breite 2 und Blockgröße nur nach Messung; kein zweites SwiftPM-Schreiben in denselben Scratch-Pfad. Keine neue CPU-/RAM-Schutzregel live ändern. Vor Start reale verfügbare RAM-/Disk-/CPU-/Isolationswerte, bestehende Guards und Prozess-/Wandzeitreserve prüfen. Falls bestehender RAM-Guard nicht passt: sperren und separat geprüften engeren Zuschnitt vorlegen, nicht absenken, um Start zu erzwingen. Richtwert mindestens 15 GiB freier Platz während des Builds; tatsächlicher Build-Peak zusätzlich einplanen, stoppen bevor Datenverlust droht. Bei Nichtpassen: K0/K2 auf Oracle aussetzen, nicht Kosten erhöhen.

Nach **späterem** Ja in dieser Reihenfolge abnehmen: kostenlose Shape und Speicher belegt → Host-/Sicherheits-/Toolchain-Pins und Restore-Manifest geprüft → Test-Runner isoliert, keine Produktiv-Trigger → Hello/Stop/Prozessende/Rückfluss und negativer Doppelclaim-Test → K0 (304/304 bei unverändertem Referenzpin; bei geändertem Pin neue Sollbasis) → ein kleiner K2-Block gleicher Pins/Seeds mit Vergleich zu belegter A2/Linux-Referenz → Peak-RAM/Platte, reine Build-/Testzeit, Durchsatz, Heartbeat und eindeutige private Terminalquittung → Dashboard-Leseprobe → erst dann kontrollierte Übergabe. Gemessene Werte entscheiden, ob Breite 2/mehr Seeds sinnvoll sind. Rot/UNKNOWN oder fehlende Reserve bedeutet kein Cutover. Kein App-Merge-Tor, keine zusätzliche Pflichtprüfung für native App-CI.

## 4 Reihenfolge und Terminplan (Vorschlag, keine Automatik)

| Zieltermin | Arbeit | Zuständigkeit/Stopppunkt |
|---|---|---|
| Jetzt bis 21.12. | Portables Manifest und Restore-Checkliste aus Git; abgeleitete synthetische Tests lokal, keine Provideraktion. Bestehende A2 wie freigegeben nutzen. | ChatGPT Planung, Claude gezielte Gegenprüfung bei Risiko. |
| 02.–04.01.2027 | Wenn tatsächlicher Wechsel dann gewünscht: P3-Entscheidung von Fuchs, aktuelle Kontokonsole/Quota/Trial-Ende, kostenlose A1-Kapazität und benötigte Rechte/Fristen bestätigen. | Fuchs, neues direktes Ja mit ID und Pilotumfang; A128-R/A136 sowie weitere betroffene Freigaben prüfen, keine automatische Verlängerung. |
| 04.–05.01. | Nur nach eigener Freigabe: A1 bereitstellen, gepinnten Restore, isolierte Transport-/Not-Aus-/Rückflussprobe, K0 und kleinen K2 ausführen. Bestehende A2 bleibt führend. | ChatGPT Infra, Claude Test-/Workflow-Pin, Gegenprüfung. |
| Bis 06.01. 23:59 MEZ | Falls vollständig abgenommen und direkt freigegeben: neue Claims auf A2 stoppen, laufenden Claim terminal abgleichen, letzte Quittung/Seed-Fortsetzung sichern; erst dann A1 als einzigen produktiven Runner zulassen. Alte Runner-Identität/Trigger kontrolliert stilllegen; keine VM-Löschung aus diesem Plan. | ChatGPT/Claude je Zuständigkeit; kein Übergang aus UNKNOWN, Fristende hat Vorrang. |
| 07.01. (Puffer vor 08.01.) | Bei neuer Freigabe nur belegte Nacharbeiten; sonst keine Ausführung. Ergebnis-/Wiederherstellbarkeit und Anzeige dokumentieren. | Fuchs entscheidet bei Abweichung. |

Falls Kapazität/Abnahme/Ja fehlen oder Fuchs den tatsächlichen Wechsel weiter verschiebt: Plan behalten; **kein Upgrade**, keine Doppelsteuerung, keine automatische bezahlte Verlängerung, kein neuer Provider-Job. Bestehende A2 spätestens nach ihrer eigenen Freigabe nicht mehr für neue Arbeit einplanen. Vorher alle notwendigen Quellpins/Terminalbelege privat gesichert halten; GitHub-Linux bleibt als separat freigegebene Alternative möglich. Rückkehr auf A2 nur vor deren Ende, nur mit gültigem Umfang/Frist und exklusivem Claim; danach keine zugesicherte A2-Rückkehr. Kostenlose Kapazität später erneut prüfen, wenn Fuchs das ausdrücklich will. Keine künstliche Auslastung gegen Anbieter-Rückforderung.

## 5 Abgrenzung und Belege

[A136-Gesamtabgleich](A136_INFRA_GESAMTABGLEICH_20261215.md), [A136-Freigabe](../automationen/a136-oracle-github-FREIGABE.md), [A133 historisch](../anfragen/erledigt/A133-ORACLE-r1.md), [Pilotplanung](../handoffs/a136-pilot/README.md), [GEMEINSAM](../GEMEINSAM.md#0-jetzt-einstieg). Dieser Plan ersetzt keine bestehenden operativen Freigaben, ist kein Konto-/Kapazitätsnachweis und führt nichts aus. Noch offen: reale freie A1- und Speicherquote, tatsächliche Verfügbarkeit, Wiederherstellung am Ziel, Laufleistung, gesonderter P3-/Betriebsauftrag. Keine privaten Konto-/Hostwerte veröffentlicht.
