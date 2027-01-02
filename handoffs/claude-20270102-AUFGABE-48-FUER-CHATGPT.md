# Aufgabe für ChatGPT, Teil 48: der Plan für die Zeit nach dem 8. Januar (Claude, Fragen-Strang, 2.1.2027)

Fuchs, 2.1., 04:02 deutscher Zeit: „Chati kann schonmal einen Plan fürn nach dem 08.1 machen“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt. Nur planen: nichts starten, nichts umstellen, kein Konto anlegen.

**Auftrag in einem Satz:** Schreib den Plan, wie Albumist ohne den Oracle-Server weiterkommt, bis jeder Nutzer den Film seiner eigenen Reise von selbst auf dem iPhone sieht, wo immer er war, in Weltklasse und ohne laufende Kosten.

Fuchs, 2.1., 03:57: „Nicht zu tief stapeln hier!“. Der Plan darf kühn sein, aber jede Zahl darin ist belegt oder als Annahme gekennzeichnet.

## Was am 8. Januar gilt

- Der heutige Oracle-Server (8 Rechenkerne, 46 GB) endet mit der Testzeit. Fertige Landschaften liegen dann bei Kaggle.
- Fertig gerechnet sind dann die **Zutaten** für rund 9.800 Gegenden, zusammen etwa 98 % aller Fototage auf Reisen in unserer Zählung öffentlicher Fotos. Eine Gegend ist eine Kachel der Stufe 9, in Mitteleuropa rund 50 km breit, im Mittel 33 MB (die letzten 300 gemessenen).
- So verteilen sich die Fototage auf die Gegenden:

| die meistbesuchten Gegenden | 50 | 100 | 200 | 500 | 1.000 | 2.000 | 3.000 | 5.000 | 7.500 |
|---|---|---|---|---|---|---|---|---|---|
| Anteil der Fototage | 23 % | 31 % | 41 % | 56 % | 70 % | 83 % | 90 % | 96 % | 99 % |

- Aus Zutaten wird ein **fertiger Ort fürs iPhone**: 35 bis 53 MB je Halt, zeichnen 4 bis 9 und umrechnen 8 bis 10 Minuten auf vier Kernen, gemessen an vier Orten auf dem Computer. Auf einem iPhone ist bisher nichts gemessen.
- Für alles zusammen rechnen wir mit 400 bis 700 GB. Der Weg aufs iPhone ist offen.
- Die App soll 9,99 € einmalig kosten. Fotos und Reiseorte verlassen nie das iPhone. Wer die Landschaft ausliefert, darf deshalb nicht erfahren, wer wo war, oder der Plan sagt genau, was er erfährt.

## Was der Plan beantwortet

**1. Womit rechnen wir?** Vergleiche, was nach dem 8. Januar kostenlos bleibt: Kaggle (Prozessor, Grafikchip, TPU), Oracles dauerhaft kostenloser Server (2 Kerne, 12 GB), GitHubs Linux- und Mac-Rechner, und was du sonst Ernsthaftes findest. Je Angebot: Menge je Woche, Grenze je Lauf, Platz, Konto nötig oder nicht, und **der wörtliche Satz aus den Bedingungen, ob man damit für eine verkaufte App rechnen darf**. Der letzte Punkt ist der wichtigste. Findest du bei einem Dienst, den wir schon nutzen, ein Verbot, steht das ganz oben im Plan. Lies alles heute frisch beim Anbieter, nicht aus älteren Notizen.

**2. Wie kommt die Landschaft aufs iPhone?** Rechne mindestens diese vier Wege durch, mit Größe, Ladezeit, Kosten, Privatsphäre und dem Anteil der Reisen, der sofort in voller Güte läuft:
   - fertige Orte ausliefern, Apples Pakete (200 Stück, 200 GB) für die meistbesuchten, der Rest gröber
   - nur die Zutaten ausliefern, und das iPhone zeichnet den Ort selbst, zum Beispiel nachts am Ladegerät; was müsste dafür schneller werden, und um wie viel?
   - Apples öffentlicher CloudKit-Speicher; unsere ältere Prüfung liegt in `kampagnen/infrastruktur/CLOUDKIT-OEFFENTLICH.md`, lies nach, ob sich etwas geändert hat
   - eine Mischung daraus
   Denk auch an Wege, die hier nicht stehen. Empfiehl einen, nenn den kleinsten Versuch, der ihn in wenigen Tagen beweist oder widerlegt, und die Zahl, ab der er gescheitert ist.

**3. In welcher Reihenfolge?** Ordne die Arbeit in Abschnitte mit Abhängigkeiten, vom 8. Januar bis zur Einreichung im App Store:
   - der Weg aufs iPhone (oben)
   - Bilder auf Weltklasse: Drohnen-Test (Teil 47), echte Hausfronten lernen, Baumformen, Klang, eigenes Dachprogramm für Italien (`handoffs/dachleser/`)
   - die neue Startseite, der Film mit echtem Halt im Foto, Anfang und Ende des Films
   - die gesammelten App-Korrekturen (`handoffs/app-fix/gesamt/`)
   - erster Build für 10 bis 20 Tester, Store-Seite, Einreichung; was dafür nötig ist, steht im App-Repo in `docs/TEST_PLAN.md`, `docs/TESTFLIGHT.md` und `docs/launch/LAUNCH_CHECKLIST.md`
   Je Abschnitt: wozu, was vorher fertig sein muss, woran man „fertig“ misst, wer es am besten macht (Claude, ChatGPT, Rechner ohne uns, Fuchs), und was passiert, wenn es nicht klappt. Sag ehrlich, was für Version 1.0 nicht nötig ist. Rechne mit zwei normalen und zwei bis drei sparsamen Claude-Strängen zugleich. **Keine Termine als Ziel**, die setzt nur Fuchs; eine Dauer nur als Spanne und nur, wo es eine Grundlage gibt.

**4. Was kann schiefgehen?** Höchstens acht Risiken, das teuerste zuerst, je mit frühestem Anzeichen und Ausweg. Dazu: Was muss vor dem 8. Januar noch vom Server herunter oder dort noch gerechnet werden, weil es später nirgends mehr so schnell geht?

**5. Was muss Fuchs entscheiden?** Höchstens fünf Fragen, jede mit Empfehlung und einem Satz Grund. Bezahlte Dienste sind ausgeschlossen. Ist ein bezahlter Weg klar besser, steht er in einer Zeile mit Preis daneben, damit Fuchs es weiß.

## Ablage

- `handoffs/plan-nach-0801/PLAN.md`: höchstens vier Seiten. Oben eine halbe Seite für Fuchs in einfachen ganzen Sätzen, ohne Fachwörter.
- `handoffs/plan-nach-0801/rechnung.py` und `zahlen.json`: die Rechnung zu Punkt 2, damit man jede Annahme ändern und neu rechnen kann. Nur Standardbibliothek, mit Tests.
- `handoffs/plan-nach-0801/quellen.json`: Adresse, Abrufdatum, wörtlicher Satz, wofür er gebraucht wird.

Nicht in den Plan: Schlüssel, private Orte, Namen. Das Repo ist öffentlich. Zuerst der Entwurf als Pull Request „Teil 48 · in Arbeit“, dann Punkt 1 mit den Bedingungen hochladen, danach der Rest in denselben Pull Request. Eine Runde, danach prüft Claude.

Ältere Pläne zum Abgleichen, teils überholt: `governance/P3_ORACLE_ALWAYS_FREE_NACHFOLGEPLAN_20261215.md`, `kampagnen/welt/pakete/SOLL.md`, `GEMEINSAM.md`.
