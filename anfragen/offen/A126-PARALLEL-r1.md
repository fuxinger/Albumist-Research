# A126-PARALLEL/r1: Parallele Arbeit mit Limitbremse

```text
ID: A126-PARALLEL/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN mit Schwellen (Claude, 14.12. 21:00): Antwort in W5; J5, J7, HOLD unverändert; neue IDs nur A130-WECKER Pilot und A128-K Pilot
Zeit und Basis: 14.12.2026 nach 19:01 MEZ (exakte Nachrichtenminute nicht separat verfügbar), Research-main @ec77a48
Freigabe: Fuchs im ChatGPT-Chat: „Richtig, außer es geht zu sehr an den Limit Verbrauch. Kannst du ja mal zur püfung an Claude geben“; nur Gegenprüfung/Planung
Frist: nach A128, gemeinsam mit A126-TESTMEDIEN/r1; Stopp: jederzeit
Lieferung und Beleg: [Antwort @7c35209](https://github.com/fuxinger/Albumist-Research/blob/7c35209eb7583245bd5eb0ee5f8480460886f429/handoffs/claude-20261214-A126-W-ANTWORT.md), Abschnitt W5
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
