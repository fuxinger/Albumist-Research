# A148 G9 – Ablauf und Vergleich nach F9

17.12.2026 · Aufbau auf 95823f0 · [Vorgabe](claude-20261216-A148-FABLE-R1.md) · [Vollprofil](belege/chatgpt-20261217-A148-G9-full.json)

Der Python-Test prüft den Vergleich selbst mit künstlichen Ausgaben. 40 Seeds × neun Ablaufpläne, sechs Testmethoden, insgesamt 165/165 im Vollprofil. Kein Nachweis eines App-Laufs.

## Übergabe für den Kerntest

1. Mit plan(seed, ids, mode) mindestens drei stabile Medien-IDs vorgeben. Je Seed Pause, Sperre, App-Wechsel, Neustart aus gespeichertem Stand, begrenzten Zugriff mit Erweiterung, andere Reihenfolge, Löschung, Schreibfehler der Analyse und Nachlieferung getrennt fahren. Bei late zeitlich sortierte Eingabe bei Bedarf vorab separat als chronologischen R-M3-Fall testen, der Plan mischt die Reihenfolge.
2. Tatsächliche Reihenfolge und Unterbrechung messen. Im Neustartfall Wiederherstellung am Prüfpunkt belegen. Bei Schreibfehler einen fehlgeschlagenen Schreibversuch der Analyse erzwingen und prüfen, ob ein unvollständiges Resultat veröffentlicht wurde. Diese zusätzliche Sicherheitsprüfung ist ein Testvorschlag.
3. Mit demselben Ortskontext erneut vollständig analysieren. Der Pipeline ausdrücklich now drei Stunden später übergeben, auch im frischen Vergleich. Die simulierte Systemuhr allein beendet die Sperrzeit der Ortsabfrage nicht. Den frischen Lauf ohne Restzustand mit genau dem Endbestand fahren.
4. compare(plan, trace, fresh, resumed) mit unabhängig beobachteten Werten wie im Test aufrufen. Gruppen über Art, Ordner, Namen und Mitglieder vergleichen, Platzhalter als stabile fachliche Schlüssel inklusive Häufigkeit übergeben. Wechselnde Vorschlags-IDs und Sortierung sind unerheblich. Bei begrenztem Zugriff auch das Zwischenergebnis prüfen.
5. UNMEASURED bedeutet fehlenden Nachweis. FINDING umfasst abweichende Ergebnisse, unzugängliche oder gelöschte Mitglieder und publizierte Teilergebnisse. PASS gilt nur für die übergebenen Werte.

Reproduktion wie G8 mit dem aktualisierten Starter und --profile full.
