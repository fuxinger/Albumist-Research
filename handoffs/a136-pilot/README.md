# A136 Pilot — ausführungsfreie Vorbereitung
15.12.2026. Fuchs: „Ok mach“ nach der Empfehlung zur gezielten Pilotvorbereitung. Als Arbeitsanstoß für Klasse A
ausgelegt, keine A136-Aktivierung. App-main @c923e8ee41671af56ebce31fcc3de66665365351, vier tatsächliche Quellpins verifiziert.
[pilot-plan.mjs](pilot-plan.mjs) erzeugt das [Planmanifest](pilot-plan.json); kein I/O, keine Queue,
keine Shell, keine Zugangsdaten, keine Workflow-Installation. 20/20 deterministische JS-Assertions an
den identischen Funktionsdefinitionen im Arbeitskontext ausgeführt. Node-Testdatei beigefügt
(node test-pilot-plan.mjs), hier nicht separat in Node ausgeführt. Exakte Post-Patch-Pins und echte
Messwerte fehlen noch. Der Evaluator ist eine Auswertungshilfe, keine Startentscheidung und kein Gate.

Ablauf nach A136-Freigabe/Hello-/Abbruch-/Rückflussprobe:
- Swift/RPM/clang.cfg belegen und einmal kompatibel bauen. K2-Patch @3042f24 mit git apply --check
  am exakten App-Pin prüfen; aktueller Quellblob entspricht dem alten Patch-Basisblob, Anwendung
  trotzdem nicht behauptet. Post-Patch-Blob und Testpanel-Hash festhalten.
- Gleiches Panel 2001–2300 bei Breiten 1/2/4/6, 8 nur mit nachgewiesener Reserve. Jeweils 300 neue
  Seeds + fünf wiederholte Regressionen = 305 Fälle. Diese absichtlichen Wiederholungen nicht als
  zusätzliche Abdeckung zählen. Messung nur Testzeit, getrennt von Build/Transfer. CPU-/RAM-/Disk-/
  Prozessgruppen-/Steuerbeleg und Vergleich zum Referenzresultat. Bei Abweichung keine neue
  automatische Auswahl. Kandidat aus Messung ist noch kein Live-Abnahmenachweis.
- Vergleich ein Prozess Breite 6 vs. zwei Prozesse Breite 4+2, disjunkt 200/100 Seeds; beide
  Varianten prüfen dieselben 300 neuen Fälle, zwei Prozesse haben 310 statt 305 Gesamtfälle
  wegen wiederholter Regressionen. Getrennte Scratch-Bereiche, gemeinsames Compute-Budget.
  Durchsatz auf einzigartige Seeds normieren. Wenn Breite 6 nicht zulässig, Mischtest anpassen.
- K2/K6-Mischlast erst mit finalem K6-Quell-/Testvertrag von Claude; K5 separat, keine
  künstliche Last zum Verbrauch des Guthabens. Danach gewählte Breite in A136-Kampagnenplan
  übernehmen, nicht in der App-CI als hartes Gate.
- Claude: A136-Workflow und Patch-/Seed-Adapter auf diese vorhandene Messplanung abstimmen.
  Nur konkrete Implementierung prüfen, keine erneute Architektur-Vollrunde.

Klingel: Bot-Neustartkommentar 7721781822 mit Lauf 49451383313.1 nach Entsperrung bestätigt,
zugehöriger Job erfolgreich. Neustart bestätigt; tatsächlicher neuer Weckruf separat beobachten.
A136-Freigabe und sichere Registrierung noch offen. Keine Token in Git. Kein Job oder Live-Setup aus diesem Commit.
