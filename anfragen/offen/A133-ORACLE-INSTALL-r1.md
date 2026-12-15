# A133-ORACLE-INSTALL/r1: Rootless-Installationsweg und Abnahme

```text
ID: A133-ORACLE-INSTALL/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: OFFEN
Zeit und Basis: 15.12.2026, Research-main @874ec43bd95bee3085ac8b188df4ce53d665c229; Claude F1/F2/M1 @874ec43
Freigabe: keine nötig (Klasse A: Gegenprüfung); konkrete Installation/Proben später Klasse B, kein Ja hierfür aus Git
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
