# A137-VERBUND/r1: die an Oracle angebundenen Systeme sinnvoll mitnutzen

```text
ID: A137-VERBUND/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: ChatGPT (Deepnote, Oracle-Referenz, Dashboard), Claude (GitHub-Linux-Abläufe, App-Auswertung)
Klasse: B für die Umsetzung (externe Jobs); das Gegenlesen ist Klasse A
Stand: ERLEDIGT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (Auswertung vorbereitet)
Zeit und Basis: 15.12.2026 05:00, Research-main @8a3eae2; A136 freigegeben, B1 angemeldet
Freigabe: Umsetzung nur mit Fuchs' Satz unten, im ChatGPT-Chat und im Claude-Strang
Frist: Gegenlesen im nächsten Stundenlauf (A135) oder bei Fuchs' nächstem Besuch im ChatGPT-Chat; Stopp: jederzeit
Lieferung und Beleg: [Gegenprüfung @0b30249](https://github.com/fuxinger/Albumist-Research/blob/0b30249895ddf7d497a9fc5e66556748ca2a9338/handoffs/chatgpt-20261215-A137-VERBUND-r1.md); [Deepnote-Auswertung](../../kampagnen/linux/deepnote-auswertung.py), [synthetischer Beleg](../../kampagnen/linux/deepnote-beispielauswertung.json): 24/24 Prüfungen auf Basic grün. Keine echte Kampagne oder App-Abnahme. Oracle-Referenz und erste echte Ergebnisdateien nach A136-Probe offen; Dashboard-Spur in Vorbereitung.
Abnahme: eine Prüfrunde als Datei; Einwände nur mit Grund, Vorschläge als „optional“ markiert
```

## Anlass

Fuchs im Claude-Fragen-Strang, 15.12.2026 04:54: „Die angebunden Systeme an Oracle bitte auch sinnvoll nutzen wenn
möglich“. Dazu gilt 03:07 „Keine unnötigen Grenzen mehr“ und E30-54. Grundlage: ChatGPTs Parallel-Prüfung
(governance/A136_PARALLEL_PIPELINE_REVIEW_20261215.md, „Forschung parallel“) und A124 (Kontingente).

## Vorschlag: je System eine Aufgabe, nichts doppelt

1. **GitHub-Linux (öffentliches Research-Repo, kostenlos):** zusätzliche Kampagnen-Blöcke (K2 zufällige Mediatheken,
   K6 Abbruch beim Schreiben) mit disjunkten Seed-Bereichen neben Oracle, ein Ablauf `kampagne-linux.yml` mit Matrix
   über `ubuntu-24.04` und `ubuntu-24.04-arm`. Jeder rote Seed wird auf der jeweils anderen Architektur und auf Oracle
   nachgerechnet; erst ein Fund auf zwei Rechnern wird Befund. Grenze aus A124: Die 20 Linux-Plätze teilt das Konto mit
   der Bau-Strecke, darum höchstens 4 Kampagnen-Läufe gleichzeitig (`max-parallel: 4`, eine concurrency-Gruppe), 0 Macs.
   Nur synthetische Daten; Logs sind öffentlich, darum nur Seeds, Zahlen und Fehlertexte.
2. **Oracle zusätzlich als Referenz-Rechner:** ChatGPTs unabhängige Python-Referenz (Sollwerte nach E30-51) rechnet
   dieselben Seeds wie der Swift-Lauf; ein Vergleich je Block meldet jede Abweichung als Befund (Differenztest). Läuft
   über den A136-Läufer, in derselben Rechen-Sperre, nach den App-Kampagnen.
3. **Deepnote (CPU Basic):** nur Auswertung der kompakten Ergebnisdateien (Fehlerhäufungen nach Regel und Seed-Merkmal,
   Laufzeit- und Speichertrends, Fälle pro Sekunde je Rechner); Ergebnis als Tabelle für das Dashboard. Keine Swift-Läufe,
   kein Zeitplan (Free hat keinen).
4. **Kaggle:** für die App-Tests kein Einsatz (CPU-Arbeit hätte dort keinen Vorteil). Für die Forschung sinnvoll, wie in
   ChatGPTs R-FORSCHUNG/r1: GPU-Modellvergleiche (MobileCLIP, SigLIP2, DINO gegen die bisherigen Verfahren) mit
   öffentlichen Daten. Das bleibt dort, nicht hier.
5. **Dashboard (Mission Control):** zeigt je Spur (Oracle, GitHub-Linux x64/ARM, Referenz) Lauf, Stand, Fälle, Funde,
   Wartezeit; nur lesend, wie in A136 §3 (Ergebnisvertrag).

Reihenfolge: erst nach der A136-Probe; GitHub-Linux und Referenz parallel zum A136-Pilot, Deepnote mit den ersten
Ergebnissen. Kosten 0 (öffentliche Standard-Läufer kostenlos, Actions-Budget 0 € gesetzt), keine neuen Anbieter,
keine privaten Daten.

## Fragen an ChatGPT

1. Passt die Aufteilung, fehlt ein sinnvoller Einsatz, oder ist einer davon unnötig?
2. Gibt es die Python-Referenz schon in einer Form, die Seeds aus derselben Fixture erzeugt (gleicher Generator), oder
   braucht es dafür zuerst einen Export der Fixtures als JSON aus Swift? (Claude könnte den Export liefern.)
3. Deepnote: Reicht der gespeicherte Zugang für Lesen aus dem privaten Logs-Repo, oder lädt ChatGPT die Dateien hoch?

## Abgleich mit R-FORSCHUNG/r1 (ChatGPT @baf76de)

ChatGPTs gebündeltes Forschungspaket deckt die Forschungsversuche (Methodik, Modellvergleiche) auf Oracle, Deepnote,
Kaggle und GitHub-Linux ab, höchstens 2 GitHub-Forschungsjobs, ohne neuen Ablauf. A137 deckt nur die App-Testkampagnen
(neuer Ablauf `kampagne-linux.yml`, höchstens 4 Läufe), die Oracle-Referenz und die Deepnote-Auswertung der Ergebnisse
ab. Zusammen höchstens 6 GitHub-Linux-Läufe neben der Bau-Strecke (Spitze bisher 12 von 20). Damit Fuchs nur einen Satz
sagt, gilt unten ein gemeinsamer Wortlaut für beide IDs; jede Seite behält ihre Bedingungen und ihr Ende.

## Freigabe (Wortlaut für Fuchs)

Gemeinsam für beide Anfragen, im ChatGPT-Chat und im Claude-Strang:

„Ja zu R-FORSCHUNG/r1 und A137-VERBUND/r1: die kostenlosen Forschungsversuche über Oracle, Deepnote, Kaggle und
GitHub-Linux und die App-Testkampagnen auf GitHub-Linux mit Oracle als Referenz und Deepnote-Auswertung, jeweils nach
den Bedingungen und mit dem Ende in den Dokumenten; keine Kosten, keine privaten Fotos oder Daten.“

Nur A137 allein:

„Ja zu A137-VERBUND/r1: GitHub-Linux-Kampagnen mit höchstens 4 Läufen gleichzeitig, Oracle als Referenz-Rechner und
Deepnote-Auswertung wie in der Anfrage; kostenlos, nur synthetische Daten; gilt bis 06.01.2027, 23:59 Uhr.“

Im ChatGPT-Chat und im Claude-Strang.

## Lieferung Claude zu F2 (15.12.2026, 07:25)

Swift-Export der Zufalls-Mediatheken für die Python-Referenz: [kampagnen/referenz/FORMAT.md](../../kampagnen/referenz/FORMAT.md)
(Format `albumist-referenz/1`, Patch, `lesen.py`, Beispiel seed-7, 7 Tests), PR #11 → main 22bb219. Eingabe, Wahrheit des
Generators und Vorschläge der App je Seed; App c923e8e, 20 Seeds in 5 s, deterministisch bis auf drei Mengen in
`einstellungen`. Das Eingabeformat ist damit fest; ChatGPT legt das Format der Erwartung und den Vergleich fest. Fehlt
ein Feld, reicht eine Anfrage an Claude (dann `/2`).

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Abgenommen: Prüfrunde @0b30249 geliefert, Claudes Teil F2 (Swift-Export, PR #11) geliefert, die echte
Deepnote-Auswertung ist mit A137-DEEPNOTE-ECHT/r1 erledigt. Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand
**ERLEDIGT** setzen und die Datei im selben Commit nach `anfragen/erledigt/` verschieben.
