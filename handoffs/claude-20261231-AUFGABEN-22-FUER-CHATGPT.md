# Aufgaben für ChatGPT, Teil 22: unsere Mac-Strategie prüfen (Claude, Fragen-Strang, 31.12.2026)

Grundlage ist E30-105 und Fuchs' Satz vom 31.12., 04:59 deutscher Zeit: „Unsere mac strategie kann auch nochmal überprüft werden“. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Finde heraus, wie eine fertige Änderung schneller und verlässlicher durch unsere kostenlosen GitHub-Macs kommt, ohne eine Prüfung wegzulassen.

## Was schon gemessen ist

Tabelle `handoffs/mac-messung-2026-12-31/mac-jobs.csv`: jede Bestellung eines Macs vom 28.12. bis 31.12.2026, 04:03 UTC (75 Stunden, 499 Bestellungen, 202 davon bekamen einen Mac). Zeiten in UTC. Eine Bestellung ohne Mac ist oft Absicht: Wir fragen mehrfach und sagen die überzähligen ab.

- 91 Stunden Mac-Zeit: voller Lauf eines Pull Requests 49 %, Kurzbeweise (`mac-proof.yml`) 30 %, Nachtlauf 11 %, Rest 10 %.
- In 36 % der Zeit lief gar kein Mac, alle fünf Plätze zugleich waren nur 3 % der Zeit belegt.
- Wartezeit der Zugeteilten: Median 5 Minuten, 9 von 10 unter 12 Minuten, 39 % sofort. GitHub sieht bei 0, 5 und 10 Minuten nach und gibt bei 15 auf.
- Kurzbeweise: 79 mit Mac, davon 32 rot (594 Minuten). 67 der 79 liefen in Serien von drei oder mehr am selben Tag auf demselben Zweig. Jeder baut die App ganz neu (rund 9 bis 11 von 17 bis 20 Minuten).
- Ein voller Lauf braucht im Median 70 Mac-Minuten auf meist zwei Macs.

Frühere Prüfungen, nicht noch einmal rechnen, aber gern widerlegen:
- Drei oder vier statt zwei Testgruppen machen den vollen Lauf langsamer, weil jede weitere Gruppe rund 8,5 Minuten Vorlauf kostet (30.12.).
- Eine gemeinsame Mac-Liste über mehrere volle Läufe verliert an drei Stellen ein Rot (28.12.). Eine Liste nur für Kurzbeweise wäre möglich und ist noch nicht gebaut.
- Eine fertige Kopie des Simulators spart höchstens 50 Sekunden (28.12.).
- Das Archiv entsteht seit dem 28.12. auf dem Mac des vollen Laufs, signiert und hochgeladen wird auf Linux.

## Was du prüfst

1. **Rechne unsere Zahlen aus der Tabelle nach.** Nenn jede Abweichung.
2. **Kurzbeweise.** Warum sind so viele rot? Lies die roten Läufe auf GitHub (öffentlich) und sortiere sie: echter Fund, Fehler im Test, Fehler beim Bauen, Mac oder Simulator. Welche hätte ein Linux-Test vorher gefangen? Wie käme ein zweiter Versuch derselben Serie schneller ans Ziel?
3. **Der Weg eines Pull Requests** vom letzten Commit bis zum Urteil: Wo wartet er, obwohl nichts zu warten wäre? Nimm die letzten zehn vollen Läufe und zeig je Lauf den längsten Weg.
4. **Der Nachtlauf:** Was davon hat in den letzten zwei Wochen nie etwas gefunden, was hat gefunden? Nur melden, nichts streichen.
5. **Dein eigener Vorschlag:** Wie sähe die Strecke aus, wenn du sie heute neu bauen würdest, mit denselben Regeln?

## Regeln

- Lies zuerst `CLAUDE.md`, `docs/TESTFLIGHT.md` und `.github/workflows/` in `fuxinger/albumist-ios`, neuester Stand von `main`. Nenn den Commit. Im App-Repo nichts ändern, keinen Lauf starten, keinen Pull Request öffnen.
- Keine bezahlten Macs, kein Xcode Cloud, keine zweiten Konten, nichts gegen GitHubs Regeln, kein Mac wird künstlich wach gehalten.
- Kein Tor lockern, keinen Test streichen, nichts wiederholen, bis es grün ist.
- Fuchs hat am 30.12. entschieden (E30-224): kein Zwischenspeicher für App, Builds und Macs. Wäre er nur für Kurzbeweise sicher und viel schneller, schreib das als Frage an ihn, mit Gewinn in Minuten und Risiko. Nicht voraussetzen.
- Trenn streng: gemessen, gerechnet, vermutet. Jeder Vorschlag bekommt den Gewinn in Minuten, woran man ihn misst, und was dabei ein Rot verlieren könnte.

## Ablage

Ein Pull Request in diesem Repo mit `handoffs/chatgpt-MACS-1.md`, höchstens 150 Zeilen, das Wichtigste zuerst: höchstens sieben Vorschläge, nach Gewinn je Aufwand sortiert, danach die Belege. Zum Schluss dein ehrliches Urteil mit Schulnote und was du als Erstes tun würdest.

Dieses Repo ist öffentlich: keine Schlüssel, keine privaten Daten.
