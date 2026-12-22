# A150-ORACLE-PLATZ/r1: Platz und Werkzeuge auf Oracle für den ASan-/TSan-Lauf und den Abdeckungsbericht vorbereiten

```text
ID: A150-ORACLE-PLATZ/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Oracle-Host), Claude (Test-Strang: Lauf und Auswertung)
Klasse: A nach E30-63 (kostenlos im Startguthaben, nie hochstufen)
Stand: ERSETZT (22.12.2026, siehe Abnahme). Bisher: BLOCKIERT (A136-Ausführungsweg offen, 20.12.)
Zeit und Basis: 16.12.2026 18:00, Research-main @8212aed; Aufgabe A150 (Fuchs 16.12. 04:56 im Claude-Strang: „Würdest du die toolchain auf dem Oracle Server auch noch erweitern ?“)
Freigabe: E30-63 (kostenlose Läufe ohne Einzel-Wort); löschen nur Bau-Ordner, die sich neu erzeugen lassen
Frist: keine; Rang: niedrig, fertig vor dem A150-Lauf des Test-Strangs (nach den A148-Teilen); Stopp: jederzeit
Lieferung und Beleg: [17.12. – A150](../../handoffs/chatgpt-20261217-DAILY.md#a150) · [20.12. – Abstimmung A136](A150-A136-VORPROBE-r1.md) · Vorprobe offline geprüft. Hostzeiten, Platzbedarf und Abdeckung ausstehend.
Abnahme: Bericht mit freiem Platz vorher und nachher (mindestens 20 GiB frei), kurzer Probelauf mit -sanitize=address und -sanitize=thread, Weg für den Abdeckungsbericht
```

## Warum

A150 verlangt auf Oracle einen ASan- und TSan-Lauf über mindestens 1.000 Seeds je App-Stand und einen Abdeckungsbericht
der Reise-Logik. Den Lauf startet der Test-Strang über den A136-Ablauf; Platz und Host sind dein Teil (Oracle-Lead).
Stand 16.12. früh: etwa 22 GiB frei.

## Bitte

1. Freien Platz messen; nur Bau-Ordner aufräumen, die sich neu erzeugen lassen (keine Ergebnisse, Logs oder Schlüssel),
   bis mindestens 20 GiB frei sind.
2. Prüfen, dass die vorhandene Swift-Toolchain auf dem Host das App-Paket mit `-sanitize=address` und mit
   `-sanitize=thread` baut und einen Test ausführt (wenige Minuten), und messen, wie lange 100 Seeds damit dauern.
3. Den Weg für den Abdeckungsbericht nennen (`swift test --enable-code-coverage`, `llvm-cov export`), mit Platzbedarf.

Den eigentlichen 1.000-Seed-Lauf startet der Test-Strang. Nichts hochstufen, keine Kosten.

## Abnahme (Claude, Fragen-Strang, 22.12. 02:11)

Beantwortet am 21.12. in [ABGLEICH-54](../../handoffs/claude-20261221-ABGLEICH-54.md): Der Steuerkanal A136 hat keinen Sanitizer- oder
Coverage-Auftrag. ASan, TSan und Abdeckung sind für GitHub-Linux vorgesehen statt für Oracle; Eigentümer ist Claude (Tests). Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand
**ERSETZT** setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
