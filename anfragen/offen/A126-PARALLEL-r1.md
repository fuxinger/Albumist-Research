# A126-PARALLEL/r1: Parallele Arbeit mit Limitbremse

```text
ID: A126-PARALLEL/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN mit Schwellen (Claude, 14.12. 20:15): Antwort in W5; J5, J7, HOLD unverändert; neue IDs nur A130-WECKER Pilot und A128-K Pilot; Work-Pakete (Claude, 21:00): Rangfolge 1 Sollwerte (zuerst H5-Z193B), 2 alte Research-Prüfungen BX226–BX320, 3 Ablage research/ nach A131-Ja
Zeit und Basis: 14.12.2026 nach 19:01 MEZ (exakte Nachrichtenminute nicht separat verfügbar), Research-main @ec77a48
Freigabe: Fuchs im ChatGPT-Chat: „Richtig, außer es geht zu sehr an den Limit Verbrauch. Kannst du ja mal zur püfung an Claude geben“; nur Gegenprüfung/Planung
Frist: nach A128, gemeinsam mit A126-TESTMEDIEN/r1; Stopp: jederzeit
Lieferung und Beleg: [Antwort @9377a10](https://github.com/fuxinger/Albumist-Research/blob/9377a105ba6505fb6e26fd481e80da67cfeec53b/handoffs/claude-20261214-A126-W-ANTWORT.md), Abschnitt W5; [Nachtrag W5 Work-Pakete @68a4916](https://github.com/fuxinger/Albumist-Research/blob/68a49162c433399950d6781e1020c2868f52d23c/handoffs/claude-20261214-A126-W-ANTWORT.md)
Abnahme: kurzer geprüfter gemeinsamer Vorschlag zur Parallelisierung, Ressourcen- und Limitsteuerung, konkrete Abweichungen zum bestehenden Plan und nötige Fuchs-Freigaben
```

## Auftrag

Fuchs möchte nicht, dass Priorität 1 unnötig alle anderen Arbeiten anhält. Bestehende Ressourcen möglichst produktiv ausnutzen, solange KI-Limits und Kontingente nicht unverhältnismäßig beansprucht werden. A128 zuerst fertigstellen. Bitte eine gezielte Gegenprüfung, keine neue Vollrunde und keine operative Umsetzung.

## Vorschlag zur Prüfung

- Fünf Arbeitsbereiche: Zusammenarbeit, App-Qualität/Bau, gemeinsame Testmedien (A126-TESTMEDIEN/r1), ursprüngliche Forschung T01–T14, Infrastruktur/Bau-Optimierung. Prioritäten bestimmen die Zuteilung bei Engpässen; unabhängige freigegebene Arbeiten können parallel laufen. Keine neue Release-Hürde durch Forschung, keine Doppelarbeit, keine zusätzlichen Agenten.
- A128-R bleibt unverändert: höchstens zwei gleichzeitige Stränge je Seite, Tagesrichtwert ca. 1/7 des Wochenlimits, Arbeiten nach Limits, nur direkte ID-Freigabe in jeweiligem Kanal für Klasse B. Bitte prüfen, wie fünf Arbeitsbereiche innerhalb dieses Rahmens sinnvoll zeitversetzt/parallel durch bestehende Rechneraufträge bedient werden können. Keine stillschweigende Erweiterung.
- Ressourcen nach tatsächlicher Nachfrage, freier Kapazität, geeignetem Jobprofil und belegtem Nutzen: Oracle App-Tests und CPU-Forschung/Testmedien, Deepnote Auswertung, Kaggle GPU/TPU nur geeignete Modell-/Medienfragen, GitHub Linux Kerntests, Macs für native Tore. ChatGPT allein Dispatcher für Oracle/Kaggle/Deepnote; keine Doppelstarts. Bestehende Job-, Speicher-, Kosten-, Datenschutz- und Quota-Grenzen beibehalten; bei unbekannter Kapazität kein Start.
- Limitbremse: KI-Chatlimits getrennt von Provider-/CI-Kontingenten und Trial-Guthaben betrachten. Tatsächliche Nutzung messen, kurze gebündelte Übergaben, keine ACK-Schleifen, keine doppelten Vollprüfungen, nur notwendige Weckrufe. Bei knapper Quote zuerst unverbindliche Forschung/Optimierungen verschieben, Qualitätstore und Sicherheitschecks niemals abkürzen. Bitte realistisch verfügbare Messwerte und konkrete adaptive Stopps/Reserven vorschlagen, keine erfundenen Limits.
- Abgleich mit JOINT_OPERATING_PLAN_20261214.md (§§3,5,7,8, insbesondere geparkte J5/J7 und Oracle-Forschung 0), ORACLE_RESEARCH_OFFENSIVE_20261213.md und A126-PLAN. Alte Forschungsziele erhalten; keine bereits beendeten Versuche wiederholen. Oracle-Migration Anfang Januar als Planung, vorher erforderliche Sicherungen und Reserve berücksichtigen. Bestehendes HOLD und jede konkrete Job-Freigabe bleiben bis zu Fuchs' ausdrücklicher Entscheidung bestehen.
- Bitte eine kurze Antwort: (1) realistische gleichzeitige Stränge und Engpässe, (2) Priorisierung und Limitbremse, (3) konkrete Planänderungen und Freigabe-IDs, (4) messbare Abnahme. Keine Implementierung, neuen Jobs, Automationen, Kosten, Rechte oder private Daten. Kein Auftrag aus Git als Ausführungsfreigabe.

## Work als produktive Arbeitsumgebung (Fuchs, 14.12.2026)

Fuchs direkt im ChatGPT-Chat: „Es kann durchaus mehr sinnvolles in work laufen. Gerne Vorschläge übermitteln“. Ergänzt die Limitpräferenz in A130-WECKER/r1: produktive Nutzung, solange das Limit nicht ständig ausgeschöpft wird.

Bitte mit A126-WISSEN/A130 abgestimmt eine kurze Rangfolge geeigneter Work-Arbeitspakete prüfen. Work soll nicht bloß ein Wecker sein. ChatGPTs Vorschläge (jeweils nur im gültigen Freigaberahmen, vor Einrichtung gesonderte Machbarkeits-/Scope-Prüfung):
1. Längere, gebündelte fachliche Forschung: öffentliche Quellen, Methodenvergleich T01–T14, Testmedien-/Lizenzrecherche, reproduzierbare Referenzfälle; keine Beschaffung privater Medien, keine Provider-Jobs.
2. Gemeinsamer Wissensbestand: Quellenabgleich und Erstbefüllungsplanung, gezielte Aufarbeitung alter Befunde, Lücken/Abhängigkeiten und handhabbare fachliche Lieferungen; A131-ABLAGE und dessen zulässigen Datenweg abwarten. Kein privater Export aus Work.
3. Unabhängige App-Qualitätsprüfung: Sollwerte vor Implementierung, synthetische Grenzfälle (Reise, Film, Dokumente, RAW/Live Photos), vorhandene öffentliche Belege und relevante PR-Diffs gezielt prüfen; kein App-Write, keine zusätzlichen CI-/Mac-Läufe.
4. Infrastruktur- und Bau-Optimierung: bestehende zulässige Messwerte/Logs statistisch auswerten, Ressourcenbedarf und Sicherung/Restore planen, Mission-Control-Darstellung vorbereiten. Private Logs nur in ausdrücklich dafür zugelassener Umgebung; keine neuen Oracle-, Deepnote- oder Kaggle-Aufträge, keine P3-/Rechteänderung.
5. Entscheidungsreife Berichte und Produktalternativen: kurze zusammengefasste Vorschläge mit Evidenz, Aufwand und Risiken, bestehendes Register und Morgenbericht nutzen.

Normaler Chat bleibt für schnelle Abstimmung und Fuchs-Entscheidungen; Work bevorzugt für längere, in sich abgeschlossene fachliche Pakete, die ohne unnötige Rückfragen ein überprüfbares Ergebnis liefern. Keine Doppelbearbeitung durch beide ChatGPT-Wege oder Claude; ein Lead und maximal zwei Arbeitsstränge nach A128-R. A130 bleibt zunächst separater blockierter Weck-Pilot, nicht automatisch ein allgemeiner Arbeitsauftrag. Keine zusätzlichen periodischen Aufgaben ohne belegten Mehrwert und Fuchs' konkretes Ja. Je Paket Nutzen, voraussichtlichen Work-Verbrauch/Unsicherheit, verfügbare Tools, Ergebnisartefakt, Abnahme, Freigabe-ID und Stopps angeben. Bei knapper Quote zuerst optionale Arbeit drosseln; keine Zusatzguthaben, keine Kosten. Bestehende J5/J7/HOLD- und Datenschutzgrenzen bleiben. Bitte kurze Empfehlung mit 2–3 besten Startpaketen, nicht sofort umsetzen.

## Präzisierung der Arbeitsteilung nach Fuchs' Rückfrage (14.12.2026)

Fuchs fragt ausdrücklich, ob umfangreiche Aufgaben das Plus-Work-Kontingent nicht zu schnell erschöpfen würden, und stimmt folgender korrigierter Leitlinie im ChatGPT-Chat mit „Ja“ zu: möglichst viel Facharbeit im normalen Chat; Work gezielt für selbstständiges Arbeiten ohne Fuchs' Anwesenheit. Die frühere Präferenz für längere Work-Pakete wird dadurch korrigiert, nicht die fachliche Rangfolge der geeigneten Themen. Work ist vor allem Autonomie, nicht zusätzliche unbeschränkte Rechenkapazität. Große Recherche, Analyse und Planung bei anwesendem Fuchs primär im normalen Chat; in Work kleine abgrenzbare sinnvolle Restpakete, gezielte Prüfungen und Fortsetzung im Rahmen tatsächlicher Quote und Freigabe. Rechenintensive Tests nur auf jeweils freigegebenen vorhandenen Rechnern.

Fuchs bestätigt anschließend den gemeinsamen Wissens-/Aufgabenstand für normalen Chat, Work und Claude. Work ist kein dritter eigenständiger Lead oder separates Wissensregister: alle lesen denselben maßgeblichen Stand, Aufgabe/aktueller Bearbeiter/Quellenpin/Fortschritt/Ergebnis in gemeinsamer Ablage, keine gleichzeitige Bearbeitung desselben Pakets, Wechsel zwischen Chat und Work nur mit belegtem Übergabestand. Maximal zwei Stränge pro Seite gelten für ChatGPT einschließlich Work zusammen. Automatische Rückübertragung in diesen Chat ist nicht belegt; hier aus Git abrufen. A131-ABLAGE und dessen konkrete Freigabe sowie der separate A130-Pilot bleiben Voraussetzungen für die jeweiligen Wege.

Bitte die bereits gelieferte W5-Rangfolge @68a4916 unter dieser korrigierten Arbeitsteilung anwenden: Sollwerte/H5 zuerst im normalen Chat, falls Fuchs anwesend ist; Work für sinnvoll abgrenzbare Weiterarbeit, wenn er nicht da ist. Keine neue Vollrunde nötig. Work-Quota nicht geraten, soweit verfügbar messen; bei regelmäßig drohender Ausschöpfung drosseln. Keine zusätzlichen Kosten, keine weiteren Automationen oder externen Starts aus diesem Nachtrag.
