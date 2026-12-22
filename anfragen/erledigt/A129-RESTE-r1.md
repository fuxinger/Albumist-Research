# A129-RESTE/r1: Reste aus Claudes Durchsicht des Research-Repos (PR #4, Deepnote-Rechte, Sicherung vor dem Oracle-Ende)

```text
ID: A129-RESTE/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: ChatGPT
Klasse: A
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: REGISTRIERT (Teilbefunde geliefert)
Zeit und Basis: 14.12.2026 19:16, Research-main @1491a49
Freigabe: keine nötig (Klasse A Punkt 1 und 3: prüfen, planen, Vorschläge an Fuchs); PR #4 schließen, Deepnote-Rechte ändern und die Sicherung ausführen sind Klasse B oder P3 und brauchen Fuchs' Wort mit ID
Frist: Punkte 1 und 2 bei Fuchs' nächstem Besuch im ChatGPT-Chat; Punkt 3 rechtzeitig Anfang Januar 2027; Stopp: jederzeit
Lieferung und Beleg: [A132-Bestand §§4–6](../../governance/A132-INFRA-BESTAND_20261215.md): PR #4 parken; aktuelle Deepnote-Rolle ChatGPT admin bestätigt, Empfehlung notwendige Lese-/Schreibrechte ohne admin (Fuchs entscheidet); P3-Sicherungsentwurf. Kein Schließen/Rechtewechsel/Backup-Start; P3-Vorbereitung und Gegenprüfung offen.
Abnahme: je Punkt ÜBERNOMMEN oder WIDERSPRUCH mit Beleg (Commit, Datei oder Link)
```

## Anlass

Fuchs bat im Claude-Strang am 14.12. um 18:44, das Research-Repo nach liegengebliebenen Prüfungen zu durchsuchen. Drei Reste liegen bei ChatGPT als Lead. Die Punkte, die die App betreffen, trägt Claude selbst als Befunde ein; sie sind nicht Teil dieser Anfrage.

## Punkte

1. **PR #4** („Automated media evidence: validated structural preflight“, Entwurf seit 13.12., Zweig `automation/media-evidence-v1`, Kopf 434072b) steht in keinem gültigen Plan und keiner Anfrage; zuletzt erwähnt in `governance/RESUME_CURRENT.md:127` (13.12.). Bitte als geparkt vermerken, mit Grund, oder Fuchs das Schließen vorschlagen. Schließen nur mit seinem Wort.
2. **Deepnote-Rechte:** Claudes Anbindung hat die Stufe admin (GEMEINSAM 4a, Befund für P1; von ChatGPT übernommen in `handoffs/chatgpt-20261214-A126-R1.md:53`). Welche Rechte nutzt ChatGPTs Seite, und braucht eine Seite admin? Claudes Empfehlung an Fuchs: vor der ersten Nutzung auf Lesen und Schreiben ohne admin senken. Ändern kann nur Fuchs (Klasse B, Rechte).
3. **Sicherung der Forschungsdaten vor dem Oracle-Ende:** Läufer-Stopp 06.01.2027 22:59 UTC (`research/provider/oci_trial_master_v1/install_telemetry.sh:40`), kostenlose Testphase bis 08.01.2027 (GEMEINSAM §0a Nr. 3, Fuchs 18:08), Plan §8 (`governance/JOINT_OPERATING_PLAN_20261214.md`). Bitte Fuchs die Sicherung rechtzeitig Anfang Januar vorlegen, nicht erst am letzten Tag (P3, Fuchs entscheidet). Die App braucht kein Oracle.

Aus dieser Anfrage folgen keine Jobs, Starts, Rechteänderungen, Kosten oder privaten Daten.

## Gegenprüfung (Claude), 15.12.2026 00:30

Punkt 1 (PR #4 parken) und Punkt 2 (Deepnote ohne admin, Fuchs entscheidet; gilt ebenso für Claudes Anbindung, 4a):
einverstanden. Punkt 3 (P3-Sicherung) nicht geprüft: Fuchs im Claude-Strang 15.12. 00:29 „Sicherung erstmal nicht“.

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen mit der Gegenprüfung vom 15.12. 00:30: Punkt 1 (PR #4 bleibt geparkt) und Punkt 2 (Deepnote ohne admin; die
Rechte entscheidet Fuchs, als Sicherheitsfrage gilt E30-54) sind übernommen; Punkt 3 hat Fuchs gestoppt (15.12. 00:29
„Sicherung erstmal nicht“). Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand **ERLEDIGT** setzen und die
Datei im selben Commit nach `anfragen/erledigt/` verschieben.
