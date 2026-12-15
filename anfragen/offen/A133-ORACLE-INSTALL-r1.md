# A133-ORACLE-INSTALL/r1: Rootless-Installationsweg und Abnahme

```text
ID: A133-ORACLE-INSTALL/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: OFFEN
Zeit und Basis: 15.12.2026, Research-main @874ec43bd95bee3085ac8b188df4ce53d665c229; Claude F1/F2/M1 @874ec43
Freigabe: keine nötig (Klasse A: Gegenprüfung); direktes bedingtes Fuchs-Ja zur späteren Klasse-B-Umsetzung im Chat, siehe Nachtrag unten
Frist: nächster Claude-Fragen-Strang; Stopp: jederzeit
Lieferung und Beleg: —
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
