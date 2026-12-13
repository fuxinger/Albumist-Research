# Gegenprüfung App-Integrationsplan: Index

Stand 13.12.2026, abgeschlossen und eingefroren. Dritter, eng begrenzter Block des unabhängigen Audits nach Phase A
(`/mnt/project-files/audit-phase-a/`) und Delta 1 (`/mnt/project-files/audit-delta-1/`); beide bleiben unverändert.
Nur lesend erstellt: keine App- oder Infrastrukturänderung, keine CI-Läufe, keine Medien, keine Kosten.

| Gegenstand | Stand |
|---|---|
| Plan | `governance/APP_INTEGRATION_MASTERPLAN.md` @ Research `04ad56ada0549ba70ca8b2e43c29b5b92bb9cd8c`, Blob `b3d4d09b929c60fa2eabbd832edad8593046dd43`; Kopie `00_plan_04ad56a_kopie.md` (sha256 gleich dem Blob-Inhalt) |
| App | iOS `cca53fa7dd995fa752735da4bbf5031a0b49564a` |
| Prüfer | Architektur Claude Fable 5.2, Produkt Claude Opus 5.5, Synthese Claude Opus 5.5; alle Denkstufe max |

## Lesereihenfolge

1. `30_gegenpruefung_integrationsplan.md`: **hier beginnen.** Fazit, priorisierte Verbesserungen IP-01 bis IP-17,
   konkrete Planänderungen, Reihenfolge N0 bis N4, Abnahmebedingungen, Eigentümerentscheidungen E-15 bis E-17.
2. `33_befundregister_integrationsplan.csv` (gleich `.json`): alle Felder je Befund, auch Quelle mit Zeile, Tatsache
   und Hypothese getrennt, Akzeptanz, Evidenzklasse und Stop/Go.
3. `34_zuordnung_pruefer.csv`: jeder der 49 Prüferbefunde mit Urteil der Synthese und Stand der Nachprüfung.
4. `31_gegenpruefung_architektur_wortlaut.md`, `32_gegenpruefung_produkt_wortlaut.md`: Wortlaut beider Prüfer.
5. `skripte/ip_register.py`: erzeugt `33` und `34` (`python3 -I skripte/ip_register.py <ordner>`).

## Ergebnis in Zahlen

17 Befunde: P0 2 (IP-01, IP-02), P1 9, P2 5, P3 1; hoch 7, mittel 9, niedrig 1; kein neuer kritischer Befund.
Urteil zum Plan: CHANGES. Jetzt startbar ist nur App-Arbeit ohne Forschung (IP-01, IP-02, IP-13, IP-17). B-01 gilt
weiter; keine Freigabe.

## Nicht Teil dieser Prüfung

Research `main` lief danach bis `50fa621828f7` weiter (Plan unverändert). Neu ist dort
`governance/DUAL_AI_COLLABORATION_MASTERPLAN_20261213.md`; das Dokument ist ungeprüft.

## Einfrieren

`SHA256SUMS` deckt jede Datei dieses Ordners außer sich selbst ab. Zum Prüfen im Ordner `sha256sum -c SHA256SUMS`
ausführen. Spätere Erkenntnisse kommen in neue Dateien oder einen neuen Ordner.
