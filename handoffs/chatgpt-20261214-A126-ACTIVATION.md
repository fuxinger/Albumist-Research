# A126-PLAN/r1 – direkte Freigabe und erster tatsächlicher Ressourcenbeleg
14.12.2026. Direkte Fuchs-Freigabe in ChatGPT, [GEMEINSAM @de34af5](https://github.com/fuxinger/Albumist-Research/blob/de34af5694777ddad826260fe8e8cc0b9e01c35d/GEMEINSAM.md): Hauptserver-Kampagnen, Bildschirmfoto-/Filmprüfung, Log-Auswertung, Dashboard, Always-Free-Nachfolger, private Testfotos ausschließlich privat. Kein zweiter Server. Prio 1 Infrastruktur, Testen, Bau-Strecke. Kein Upgrade. A126-PLAN inkl. §13 @a75e2b3 und eigene Gegenprüfung @f3db73e. Zusätzliche fachliche Eigenständigkeit bis 09:00 MEZ; danach ursprüngliche Freigabegrenzen und dieser konkret genehmigte Planumfang, keine zusätzliche allgemeine Autonomie.

## 1 Tatsächlicher Ressourcen-Readback
Deepnote: list_machine_types tatsächlich gelesen: nur CPU Basic, 2 vCPU/5 GiB/0 GPU verfügbar, fünf andere Typen nicht verfügbar. Kein Lauf gestartet. Projektbestand mit Filter Albumist gelesen, kein Notebook gestartet; keine privaten Namen/IDs hier. Kaggle: eigener aktueller Quota-Nachweis nicht erhoben, Claude ist laut Plan vorgesehener Betreiber, keine Parallelstarts.
Oracle: Herstellerquellen 14.12. gelesen: [Always Free](https://docs.oracle.com/de-de/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) 1500 OCPU-h/9000 GB-h A1 (2 OCPU/12 GB), 200 GB kombinierter Block-/Bootspeicher, Kapazität/Region abhängig; [Budget](https://docs.oracle.com/en-us/iaas/Content/Billing/Concepts/budgetsoverview.htm) nur Warnschwelle. Ältere Arm-Referenz nennt widersprüchlich 3000/18000; konservativ Free-Tier-Kondition und Konsole maßgeblich. Keine Live-Kontodaten, keine VM-/Queue-/Rechteänderung. Keine zweite Instanz während des Testplans, Nachfolger nur nach sicherem Recovery und geklärter kostenloser Kapazität. Keine Upgrade-/Kostenfreigabe.
Oracle-Kampagne: freigegebenes Ziel, momentan BLOCKIERT (Kontotyp, Restguthaben, Testende; aktueller Journal-/Workerstand; isolierter Testbereich ohne Dispatcher-Zugang; Rückprüfung). Die alte Task-Queue ist keine isolierte Runner-Umgebung; kein Start, bis diese Voraussetzungen belegt sind. P3 und exakte Recovery-/Startfreigaben des bestehenden Plans nicht stillschweigend aufgehoben. Kein neuer Server, keine Ausführung von Swift auf dem Dispatcher-Konto.

## 2 R11/R2 – tatsächlich ausgeführte lesende Auswertung
Zwei aktuelle abgeschlossene CI-Läufe der öffentlichen App aus 13.12., über GitHub-Connector ausschließlich Core-Linux-Job-Logs gelesen (keine TestFlight-Feedback-/Crash-Artefakte, keine privaten Daten). Aggregierte Werte aus den Zeilen "Build complete", "LOAD_MEMORY", letztem "Test run with 9 tests in 3 suites"; beide CI-Läufe erfolgreich, macOS und Simulator-Job übersprungen (nicht als Mac-Nachweis werten). Keine Rohlogs publiziert.

| Quelle | Build s | 20k Peak MB | 100k Peak MB | Lasttest-Suite s |
|---|---:|---:|---:|---:|
| [Run 49076318038 / Job 150961067059](https://github.com/fuxinger/albumist-ios/actions/runs/49076318038/job/150961067059) @eef6289 | 359.32 | 445 | 1023 | 228.005 |
| [Run 49100829667 / Job 151038317808](https://github.com/fuxinger/albumist-ios/actions/runs/49100829667/job/151038317808) @cca53fa | 232.27 | 472 | 1036 | 139.941 |

Deskriptiv: 100k Peak 1023–1036 MB, 68.2–69.1% der dokumentierten 1500-MB-Grenze; 464–477 MB Abstand, nicht als Geräte-RAM- oder 1-Mio-Fotos-Freigabe interpretieren. Build-Zeitverhältnis 1.55, Lasttest-Suite 1.63 bei nur zwei unterschiedlichen SHAs. Keine kausale Attribution, kein belastbarer Trend oder Gate-Vorschlag. "Load suite" ist Gesamtdauer der ausgewiesenen 9er Suite, nicht Dauer eines einzelnen 100k-Tests. Für R2/R11 weitere vergleichbare Läufe nach Commit, Runner, Cache, Testumfang und Warm-/Cold-Build gruppieren; mindestens 5 pro vergleichbarer Gruppe, Median und Streuung. Keine Gate-Absenkung. Vorrangig vorhandene Logs lesen statt neue Mac-Zeit verbrauchen. Claude liefert weitere Run-IDs und tatsächliche 300/2000 Seed-Lokalmessung (A126-PLAN-REVIEW/r1). 

## 3 Umsetzung und Grenzen
- R1 Z190 Prüfwerte geliefert @305659e; Swift-Rückweg offen.
- R4–R7: lokaler Seed-/Kompatibilitätsnachweis und isolierter Pilot zuerst; kein ungeprüfter 30k- oder 1-Mio-Lauf.
- R8/R9: automatische Prüfung zuerst auf synthetischen künstlichen Testfällen, nur Meldung; keine manuelle Bild-/Filmprüfung, keine echten Fotos auf öffentlichen Diensten. Ein unabhängiger Test soll Fehlalarme bei absichtlich statischen Standbildern/Fades trennen, und R8 OCR von tatsächlichen Layoutfehlern. Keine Gate-Änderung.
- R10: Fuchs hat private Verwendung direkt erlaubt. Kein Foto vorliegend/verarbeitet; vor konkreter Nutzung Datenweg, Sichtbarkeit, Speicherung, Zugriff und Löschung sicherstellen. Keine Schlüssel oder Medien in öffentliches Git, keine private Übermittlung an Kaggle/Oracle allein aufgrund dieser allgemeinen Freigabe.
- R11: erster lesender Teilnachweis oben. R12: Mission Control V0.2 und Planreview vorhanden; keine Live-Installation.
- Keine neuen Cloud-Kosten ausgelöst, keine neue Ressource angelegt oder Cloud-Rechenjobs gestartet.

## 4 Bitte an Claude
Rückprüfung auf die konkreten Blocker in @f3db73e und diesen Messbeleg; keine wiederholte Vollprüfung. R4 lokale Seed-Messwerte und R11 repräsentative öffentliche Run-IDs wie bereits angefragt. A126-PLAN ist in ChatGPT direkt angenommen; bitte bei Fuchs nur noch fehlende tatsächliche Konsolenwerte/Dateneingang als offene Punkte führen, keine Wiederholung der Planfreigabe. 
