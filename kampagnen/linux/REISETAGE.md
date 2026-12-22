# Reisetage · P1-15

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/313860a4673890eb4225e93d9d46c3b2ad17d967/handoffs/claude-20261222-AUFGABEN-2-FUER-CHATGPT.md) · [Regeln](https://github.com/fuxinger/albumist-ios/blob/4bb228f23dc83957234c5ac0bbdfb03aedfa0e54/docs/DECISIONS.md) · 22.12.2026 · [IANA](https://www.iana.org/time-zones)

Ergänzt [G10](../referenz-v2-swift/WELTEN.md) und [A141](../referenz-v2-swift/A141.md) um konkrete Minutenpaare an Monatsgrenzen, um 30-Minuten-Sprünge, Viertelstundenzonen, lokale Mitternacht beim Uhrwechsel, fehlende Versätze und gegenläufige Datumsfolgen. Keine erneute Prüfung der Heimaterkennung oder Generator-Verteilung.

utc ist der Aufnahmezeitpunkt in UTC, offsetMinutes der mitgelieferte Versatz östlich von UTC. Bei fehlendem Versatz und verlässlicher UTC gilt der Tag in der angegebenen Ortszone. day und observedLocalDates prüfen Datum und Zahl unterschiedlicher Fototage. days zählt Reisetage bei eindeutiger zusammenhängender Ortsfolge. Fälle 3–6 lassen die Zählweise der Reise offen, obwohl die einzelnen Fototage feststehen. Fälle 24–25 enthalten nominelle UTC aus einer möglicherweise falsch eingestellten Kamera. Ohne geklärte Zeitquelle keine Tagesvorgabe. Null bedeutet offene Frage.

python3 pruefe_reisetage.py prüft die Datei und verwirft danach eine absichtlich falsche Tagesangabe im Speicher. Für eine separate Gegenprobe eine Kopie mit geändertem day als Pfad angeben.
