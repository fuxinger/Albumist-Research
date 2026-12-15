# A136 Stufe B – Anmeldung und Aktivierung zur Gegenprüfung

Stand 15.12.2026. Basis `4ca86dc6cbef518c6c3c35437be6e8f6141829e6`, [Freigabe](../../automationen/a136-oracle-github-FREIGABE.md) und [Vorbereitung](../../governance/A136_RUNNER_BOOTSTRAP_20261215.md). Die Host-Quittung der Stufe A wurde im privaten Logs-Repo geprüft: PREPARED, v2.338.2, Abhängigkeiten und ICU vorhanden, keine Registrierung und kein Listener. Keine Wiederholung von A.

## B1: sichere Anmeldung

Der beiliegende Kandidat setzt nur die Runner-Konfiguration unter `ocarun`. Er erwartet genau einen RSA-OAEP-SHA256-verschlüsselten Registrierungscode über stdin, verwendet den auf dem Host vorhandenen Einmal-Schlüssel und legt keinen Klartext in Git, Ausgabe oder Befehlsargumenten ab. Die Ziel-URL, Label, Version und Stufe-A-Pins sind fest. Vor der Anmeldung Stopps, Frist, Host, geschützte Dateien und vorhandenen Zustand prüfen. Den Einmal-Code erst nach Claude-Review und verifiziertem lokalem Verschlüsselungs-/Host-Eingabeweg erzeugen. Keine Ausgabe oder Aufnahme des Klartext-Codes im Auftrag oder in Terminalprotokollen. [Token-Eingabe am geprüften Runner-Pin](https://github.com/actions/runner/blob/v2.338.2/src/Runner.Listener/CommandSettings.cs).

Die lokale Sperre und die einmalige Versuchsmarke verhindern automatischen Doppelversuch. Bei unklarem Ausgang nach Setzen der Marke den Zielrepo-Runner und seine lokale Konfiguration abgleichen. Der Host-Erfolg steht erst mit Repo-Readback fest. Keinen vorhandenen Runner ersetzen. Bewusst deaktiviertes automatisches Paketupdate während der Probe gilt nur für den fixierten Kandidaten und erfordert für späteren Betrieb eine überprüfte Aktualisierungsregel. Der bestehende Steuerweg muss stdin übergeben können, ohne ihn zu loggen. Andernfalls bleibt B1 blockiert, bis ein sicherer Weg bereitsteht.

## B2: Listener, Wächter und erster Start

B1-Abnahme: privates Repo, genau ein dedizierter Runner, erwarteter Name/Label, keine Jobs oder offenen Registrationseinträge. Vor B2 müssen die geprüften privaten Workflows und die Live-Sperren bereitstehen. Dabei Listener unter einem dauerhaften `flock` und festen Pfad betreiben, den App-HEAD-Wächter zunächst nur beobachten lassen und erst zur Probe für den privaten Trigger-Push freischalten. Der Listener darf keinen Rechen-Claim des alten Steuerwegs umgehen. Stoppdatei und Ablauf prüfen, alte Cron-Einträge beibehalten, Not-Aus bis zur leeren Prozessgruppe nachweisen. Die vorgeschriebenen drei Lebenszeichenfelder aus echten Zuständen ableiten. Kein laufender Job und kein bestehender Queue-Eintrag werden hier verändert.

Claude prüft B1-Code und B2-Pfade vor einer Host-Aktion. Insbesondere Eingabe/Maskierung, einmaliger Schlüsselverbrauch, Zeitlimits, festen Zielpfad und Verhalten bei unklarem Ausgang. B2 braucht Start-/Stoppskripte und tatsächlichen Workflow-Readback. Danach gelten die vorhandenen Abnahmen für Probe, Eintagespilot und Betrieb.

Lokaler Nachweis: Syntax und fünf isolierte Fälle geprüft (gültige Vorbereitung, korrekt geformter Ciphertext, schon registriert, ungültiges Base64, falsche Blocklänge). Kein Hostlauf, keine GitHub-Registrierung mit echtem Token.
