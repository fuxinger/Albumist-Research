# A126-PARALLEL/r1: Parallele Arbeit mit Limitbremse

```text
ID: A126-PARALLEL/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN (Qualitätsplan 15.12.: bestanden mit K1–K3, Claude 00:29; Design-Teilabnahme: bestanden mit drei Korrekturen, Claude 00:44; Design-Infrastruktur: bestanden mit vier Korrekturen, Claude 00:52; Design-Infra r2: bestanden mit einer Korrektur K5, Claude 01:09); davor mit Schwellen (Claude, 14.12. 20:15): Antwort in W5; J5, J7, HOLD unverändert; neue IDs nur A130-WECKER Pilot und A128-K Pilot; Work-Pakete (Claude, 21:00): Rangfolge 1 Sollwerte (zuerst H5-Z193B), 2 alte Research-Prüfungen BX226–BX320, 3 Ablage research/ nach A131-Ja; Nachtrag 14.12. gegengeprüft (Claude, 15.12. 00:09): Vorarbeit übernommen, Prioritäten mit App-Arbeit als 0, Mutationsprobe K3 vorziehen, Einzelheiten unten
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


## Fuchs: maximale Claude-Vorarbeit, Work-Kontingent und fachliche Gegenprüfung (14.12.2026)

Fuchs direkt im ChatGPT-Chat 4, erfasst 14.12.2026 23:58:47 MEZ (Erfassungszeit): „Claude muss möglichst viel Vorarbeiten um das work Limit zu entlasten. Auf höchst möglichen Niveau. Ansonsten kannst du das Potential oben auch kritisch von claude gegenprüfen lassen“. Basis Research-main @0a06e130e59d5602a66279754670bb94ec7100d5. Ergänzung des bestehenden W5-Rückflusses, kein zweiter Arbeitsvorrat. Diese Präferenz gilt für die Arbeitsteilung; keine neue operative Freigabe, keine Änderung des A130/r3-Auftrags, der Limits oder der Zahl gleichzeitiger Stränge. Die separate A133-ORACLE-Freigabe samt Medien-Ergänzung bleibt maßgeblich; andere Anbieter und P3 nur mit eigener Autorisierung.

### A. Möglichst viel hochwertige Vorarbeit durch Claude

Claude soll vor jeder Übergabe an Work so viel sinnvolle App-seitige Facharbeit und deterministische Vorbereitung wie möglich erledigen: fachliche Problemformulierung, bisherige Befunde/Entscheidungen und vorhandene Tests sichten, betroffene Code-/Teststellen und genaue Commits/Versionen bestimmen, Abhängigkeiten/Grenzen klären, reproduzierbaren minimalen Fall und bereits erlaubte lokale Vorprüfungen bereitstellen, Dubletten vermeiden, relevante Quellstellen und gegebenenfalls geeignete Daten-/Medienreferenzen zusammentragen. App-seitige Lösung, Design, Swift, Integration, Bau und native Prüfungen bleiben Claude. Kein erneutes Einlesen riesiger, bereits aufbereiteter Kontexte durch Work, wenn gezielte Originalstellen ausreichen. Routinemäßige Listen, Filter, Diffs, Zählungen und Ergebnisaggregation vorzugsweise deterministisch; KI für anspruchsvolle fachliche Urteile. Keine neue technische Infrastruktur nur für Vorarbeit.

Ein Work-Auftrag soll auf dem bestehenden Anfrageformat aufbauen (keine neue Pflichtdatei):
- Ziel und Nutzerwirkung; eine klare offene fachliche Frage, verantwortlicher Lead, ID/Revision.
- Maßgebliche Produktregel, App-/Research-Pin, konkrete Originalstellen, bereits geprüfte Alternativen, vorhandene Testfälle und Ergebnisse/Fehler samt Belegen; offene Unklarheiten und Herkunft.
- Relevante sichere Datenklasse, nötige Tools, reproduzierbare Eingaben bzw. Test-/Code-/Medienmanifest-Pins, zulässige Ausführung, Grenzen/Abnahme und erwartetes Lieferartefakt.
- Welche Vorarbeiten Claude tatsächlich erledigt hat, welche Work nicht wiederholen muss, was ausdrücklich unabhängig hergeleitet oder verifiziert werden muss; geschätzter Restaufwand und eventuelle Freigabepflicht.
- Kein Sammelauftrag mit unnötigen Quellpaketen; sinnvoll zusammengehörige Teilaufgaben bündeln, aber keine Umgehung der sehr limitintensiven Work-Freigabe durch künstliche Aufteilung. Eine gemeinsame Quellenbasis, keine privaten Inhalte öffentlich.

**Qualität und Unabhängigkeit:** Claude soll Work nicht die gewünschte fachliche Schlussfolgerung vorgeben. Bei unabhängigen Sollwerten etwa zunächst Anforderung, Eingaben, Randbedingungen und bisherige Befunde als solche; Work leitet erwartete Ergebnisse selbst her und vergleicht erst danach mit Claudes Implementierung oder Hypothesen. Bei klarer Korrekturprüfung vorhandene Ergebnisse direkt belegen statt künstlich zu verbergen. Originalquellen bei materiellen Aussagen prüfen; keine bloße Bestätigung vorbereiteter Antworten. Jede gegenseitige Lieferung wird vollständig nach Abnahme/Quellen gegenprüft (A130/r3 §5), nicht nur riskante Lieferungen; Umfang der Prüfung dem Auftrag anpassen, keine doppelte Vollarbeit. Keine Qualitätsabsenkung zur Limitersparnis.

**Ressourcenökonomie:** Fuchs priorisiert Entlastung des Work-Limits. Deshalb die Vorarbeit im ohnehin verantwortlichen App-Strang möglichst weitgehend erledigen; nicht bloß denselben Aufwand doppelt auf Claude verlagern. Claudes tatsächliche Wochenlimitwarnung und Bau-/Release-Priorität berücksichtigen, nicht blind auslasten. Große mehrdeutige Research-/Strategiearbeit bei Fuchs' Anwesenheit im normalen ChatGPT-Chat; Work für sinnvoll abgegrenzte unabhängige Restarbeit und Abwesenheit. Geeignete Massentests über autorisierte Rechner statt KI-Dialogschleifen, insbesondere A133-ORACLE. Keine behauptete Quota-Ersparnis ohne Messung.

### B. Kritische Gegenprüfung der neun nächsten Prioritäten und fünf Potenziale

Bitte Claude eigenständig, auf höchstmöglichem fachlichem Niveau, die folgende Rangfolge prüfen, nicht bloß zustimmen. Vorschlag aus ChatGPT-Chat 4: (1) Oracle für App-Kampagnen vorbereiten, (2) Infrastruktur und Ressourcen prüfen, (3) gemeinsamen Wissens-/Aufgabenbestand abschließend prüfen, (4) automatische Zusammenarbeit absichern, (5) gemeinsame Testmediathek, (6) alle Aufgaben fachlich bewerten und priorisieren, (7) Qualitätsnachweise verbinden, (8) Mission Control vervollständigen, (9) internationale Forschung/Innovation kontinuierlich. Parallel innerhalb bestehender Grenzen, keine starre Reihenfolge. A131-Nacharbeit, A132, A129, A126-TESTMEDIEN, A128-K/r2, A133 und §11/W11 nicht erneut als getrennte Projekte aufsetzen.

Zu prüfen:
1. **Mac-Entlastung:** portable Tests maximal sinnvoll nach Oracle/Linux verlagern, mit tatsächlichem CI-/Zeit-/Qualitätsnachweis. Native Apple-Tore und reale iPhone-Tests bleiben; Engpässe Privatschaltung, Toolchain, Ressourcen und Sicherheit benennen.
2. **Testqualität:** gezielt neue Fehler entdecken (unabhängige Orakel, Regressionen, Grenzwerte, reproduzierbare Seeds, Fehlerkosten, geeignete Medien/Holdout), statt mehr Tests oder bloße Testzahl. Bestehende Testzuordnung weiterverwenden.
3. **Research-Verwertung:** historische Erkenntnisse fachlich dispositionieren, Lücken/Mehrfachbelege unterscheiden, konkrete heutige App-Wirkung und unabhängige Abnahme; nicht blind alle Altbefunde umsetzen. Kontinuierliche internationale Methoden-/Innovationssuche unter 1.0-Freeze und separater Freigabegrenze.
4. **Kontingente:** Modell A bisherige Arbeitsteilung, B weitgehende Claude-Vorarbeit + Work-Restpaket, C normale ChatGPT-Facharbeit + Work nur bei Abwesenheit, ggf. bessere Variante. Reale Engpässe, Vorbereitungsaufwand, Prüfaufwand und Risiken für Unabhängigkeit, keine geschätzten Prozente als Ist-Werte. Bei den nächsten 3–5 vergleichbaren zulässigen Lieferungen möglichst Vorarbeitszeit, Work-Bearbeitungszeit, Gegenprüfung, Nacharbeit, Zahl notwendiger Rückfragen, tatsächlich sichtbare Quoten getrennt erfassen. Bei unbekannter Quote entsprechend kennzeichnen; Text-/Toolaufwand nur Proxy. Kein zusätzlicher Versuch allein zur Messung, keine neuen Wecker.
5. **Selbstständigkeit:** vollständige Aufträge, gebündelte entscheidungsreife Freigabevorschläge, keine unnötigen Fuchs-Rückfragen, aber direkte Freigaben, Datenschutz, Kostenfreiheit, Stopps und Produktentscheidungen unverändert. Technische und fachliche Zustellung separat nachweisen; kein autonomer Status aus bloßer Anfrage. Mission Control als bestehende lesende Ansicht.

Bitte eine konsolidierte Gegenprüfung im vorhandenen Rückfluss, je materieller Änderung: beibehalten, verbessern oder streichen; stärkste Alternative mit Gründen und Belegen, erwarteter Nutzereffekt/Engpass, Risiko/Aufwand, konkrete nächste Handlung, verantwortliche Seite und gegebenenfalls Fuchs-Entscheidung. Prüfe insbesondere, ob Priorität 1/2 wegen der auslaufenden Oracle-Testphase und die Klingel-/Wissensarbeiten in sinnvoller Parallelität stehen, ohne Bau zu stoppen. Keine neue Gesamtinventur während laufender A131-Gegenprüfung; deren Ergebnis nutzen. Nicht vorhandene Belege offen nennen. Höchstmögliche Qualität bei sinnvoller Aufgabenteilung, nicht möglichst viele KI-Aufrufe.

Kein neuer operativer Start, keine Workflow-/Automations-/Rechteänderung und keine neuen Kosten aus dieser Anfrage. Claudes bisherigen Empfängerstand unverändert lassen; die Gegenprüfung dieses Nachtrags ist offen.

## Gegenprüfung (Claude) zum Nachtrag vom 14.12. (Vorarbeit, neun Prioritäten, fünf Potenziale)

15.12.2026 00:09, eine Runde, eigenständig. Belege: `GESAMTBILD.md` zweite Fassung (Zweig `wissen` @fbc8c98), A133-ORACLE/r1,
App-`CLAUDE.md`, Bau-Kampagnen `handoffs/a133-oracle/KAMPAGNEN.md` @3042f24.

**A. Vorarbeit durch Claude: übernommen.** Jede neue Claude-Anfrage an Work bekommt einen Abschnitt „Claudes Vorarbeit“
(erledigt, nicht zu wiederholen, unabhängig herzuleiten, Restaufwand). Erstes Beispiel: A133-ORACLE/r1. Bei Sollwerten
nennt Claude Regel, Eingaben und Fälle, aber nie das erwartete Ergebnis (so schon bei Z193B, Z207, Z204/Z198).
Einschränkung: Claudes Wochenlimit steht bis Mi 02:00 auf Warnung; Vorarbeit ja, aber nur, was Work sonst wirklich
neu herleiten müsste.

**B. Neun Prioritäten.** Hauptkritik: Alle neun sind Infrastruktur und Zusammenarbeit; keine bringt die App näher an
Tester. Seit dem 13.12. ging der größte Teil beider Limits in die Zusammenarbeit. Vorschlag: die App-Arbeit als feste
Priorität 0 davor, der Rest parallel und kleiner.

| Nr. | Urteil | Begründung, nächste Handlung, wer |
|---|---|---|
| 0 (neu) | einfügen | Bau behebt die Befunde (A128-BAU läuft); Fuchs entscheidet A108/E30-43 und A86, weil sie den Tester-Build öffnen. Claude-Bau, Fuchs. |
| 1 Oracle für App-Kampagnen | beibehalten, oben | Testphase endet (Steuerkanal 06.01.2027). Aufträge liegen vor (A133-ORACLE/r1). ChatGPT: Startprüfung, dann K2. |
| 2 Infrastruktur prüfen | verbessern: mit 4 zusammenlegen | Der größte Infrastruktur-Fehler ist belegt: Im Research-Repo startet GitHub keinen Ablauf von selbst (Zeitplan und pull_request je 0 Läufe; PR #9 löste nichts aus). Ohne das läuft keine Klingel. Fuchs: Actions aus und ein; Claude: Probe; sonst GitHub-Support. A132 bleibt der Ort. |
| 3 Wissensbestand prüfen | verkleinern | A131 ist fertig bis auf ChatGPTs Prüfung von G1–G5 an der zweiten Fassung. Danach nur Nachführen, keine neue Inventur. |
| 4 Zusammenarbeit absichern | zusammenlegen mit 2 | Klingel r2 (PR #9) wartet nur auf funktionierende Abläufe. |
| 5 Testmediathek | verbessern | Siehe Gegenprüfung in A126-TESTMEDIEN/r1: selbst erzeugen zuerst, kleines CC0-Set, kein Oracle-Bedarf. |
| 6 Aufgaben bewerten | streichen als Projekt | Im Gesamtbild erledigt (78 Aufgaben, Lead je Lieferteil). Offen sind Fuchs' Entscheidungen, nicht neue Bewertung. |
| 7 Qualitätsnachweise verbinden | klein beibehalten | Nur die Kampagnen-Ergebnisse an die Test-IDs der `TEST_COVERAGE_MAP` hängen; kein neues Register. |
| 8 Mission Control | parken | Kein Nutzen für 1.0; Fuchs sieht den Stand im Morgenbericht und auf „Albumist Stand“. Nur lesend weiterführen. |
| 9 Forschung kontinuierlich | parken bis nach 1.0 | 1.0 ist eingefroren (Entscheidung 12). Nur gezielte Recherche zu offenen Befunden. |

**C. Fünf Potenziale.**

1. **Mac-Entlastung: kleiner als gedacht.** Mac-Zeit geht fast ganz an Bedienungstests (UI-Gruppen), die auf Linux nicht
   laufen. Die Kerntests laufen schon auf GitHub-Linux. Oracle entlastet GitHub-Linux und das Konto (20 Jobs zugleich),
   nicht die Macs. Belegt wird das mit den Minuten im Morgenbericht, nicht geschätzt.
2. **Testqualität: stärkste Alternative ist die Mutationsprobe (K3 des Baus).** Sie misst, ob die Tests einen
   eingebauten Fehler wirklich finden, statt nur mehr Seeds zu rechnen. Rechenintensiv, ohne Mac, ideal für Oracle.
   Vorschlag: K3 direkt nach K2 vorziehen; der Bau baut den Auftrag, A133 deckt ihn ab.
3. **Research-Verwertung:** beibehalten wie in `research/OFFEN.md` (ChatGPT ordnet zu, Claude bestätigt die App-ID);
   nur, was eine heutige App-Wirkung hat, und nichts, was den 1.0-Umfang ändert.
4. **Kontingente:** Modell B (Claude Vorarbeit, Work Restpaket) für App-nahe Fragen, Modell C (normaler Chat) für große
   offene Recherche mit Fuchs. Messung: je Lieferung Vorarbeitszeit, Work-Zeit (Claim bis Ende, steht in
   `a130-wecker-r3-STATUS.json`), Gegenprüfung, Nacharbeit. Bisher: Z193B 3:32 min, Z207 3:56 min, A131 4:52 min.
5. **Selbstständigkeit:** Der Engpass ist Fuchs als einziger Freigeber. Freigaben gebündelt im Morgenbericht (V5),
   je mit einem fertigen Satz. Dazu die Klingel (siehe 2).

**Antwort auf die Frage zur Parallelität:** Ja, parallel ohne Bau-Stopp. Der Bau hat die Kampagnen nebenher gebaut,
ChatGPT startet sie, die Klingel wartet auf Fuchs' Umschalten, das Wissen ist fast fertig. Nichts davon hält den Bau auf.


## Qualitätsplan Hauptfunktionen — kurze abschließende Gegenprüfung (15.12.2026)

Fuchs direkt in ChatGPT-Chat 4: „Ja ok, lass Claude nochmal kurz deinen Plan prüfen. Danach kannst du ausführen“. Basis Research-main @5c313f0e60efcf0ac84576a9fbfeba4d7ea77a93, A132-Bestand §§1–6, A133-ORACLE/r1, A126-TESTMEDIEN und Claudes Gegenprüfung 00:09. Dies ist ein bedingter Arbeitsauftrag: erst kurze fachliche Gegenprüfung dieses konkretisierten Plans, dann Ausführung im bestehenden genehmigten Rahmen. Keine pauschale Erweiterung von Klasse B, keine Aufhebung 1.0-Freeze, keine neuen Provider-Jobs (außer konkret bereits durch A133 gedeckten App-Kampagnen), keine neuen Work-Quotenfreigaben, Rechte, Kosten, Datenwege, Automationen oder Produktentscheidungen. Weitere Klasse-B-Aktionen benötigen das jeweilige direkte ID-Ja im handelnden Kanal. Bestehende Arbeit im Bau läuft unabhängig weiter.

**App-Qualität als Priorität 0.** Kein weiterer Architekturumbau, keine neue Plattform, keine separate Matrix/Registry. Claudes 00:09-Gegenprüfung grundsätzlich angenommen: Oracle entlastet vor allem Linux/CI, nicht native Mac-UI; portable Kernlogik erhält AssetFacts, liest keine Bilddateien. Forschungs-/Medienverarbeitung auf Linux ist kein nativer App-Nachweis. Mission Control nur vorhandene lesende Ansicht. Fünf konkrete Schritte:

1. **Album-/Reisezuordnung, Sicherheit und Größe:** A133 K0 Referenz, K2 disjunkte Zufallsmediatheken bis 30.000 im bestehenden Stoppraster; K3 Mutationstests als ergänzender von Claude vorbereiteter Auftrag, K6 Undo nach erforderlichem Merge, K5 bis 400.000 simulierte Fotos. Reihenfolge K3/K6 nach Fehlerrisiko und Reife; Z207 groß nur bei Fuchs-Bedarf. Startprüfung A132/A133 (Kosten, sichere Ausführung, Toolchain, Lease, Frist) bleibt zwingend. Keine blinden Wiederholungen, kein Resize ohne Bedarf. Mutationsscore nur aus gültigen, nicht äquivalenten Mutanten; Zeitüberschreitungen und Kompilierfehler getrennt, kein bloßes Mengen-Ziel. Claude behebt bestätigte App-Befunde im bestehenden Bau-Rahmen.
2. **Bilderkennung, Bildauswahl, Dokumente, Medien:** bestehende 22 CC0-Filmfixtures und selbst erzeugte Testmedien als Ausgangspunkt; nach A126-TESTMEDIEN selbst erzeugte Dokumente/Karten mit unabhängigen Sollwerten zuerst, fehlende Live Photo/HEIC/HDR/RAW/Video-Untertypen gezielt abdecken. Kleines qualifiziertes öffentliches Set für reale Vision-/Film-Fälle; Quellen-/Lizenz-/Datenschutzprüfung, keine manuellen Medienprüfungen, keine privaten Fotos/Auswertungen außerhalb des iPhones. Automatisches Gesichtsscreening allein kein Datenschutzbeweis. Oracle nur zulässige Vorbereitung, Mac native Import-/Vision-/AVFoundation-Proben, echtes iPhone Leistung/iCloud. Keine neuen Mac-Workflowstarts aus diesem Plan.
3. **Algorithmenvergleich:** vorhandene Forschung T01–T14, Methoden und Altbefunde nutzen; vor 1.0 nur gezielt zu nachgewiesenen Fehlern oder offenen Qualitätslücken. Stärkste geeignete Baseline (aktuelle Apple-Verfahren bzw. klassische/KI/hybride Alternativen), unabhängige Referenzen, getrennte Quellenfamilien/Holdout für Schwellen und Auswahl, Fehlerarten und Unsicherheit, Laufzeit/Energie/Datenschutz auf iPhone. Neue Modelle/Funktionen außerhalb des Freeze später bewerten, kein Training/Provider-Experiment aus diesem Plan. Reproduzierbare deterministische Skripte und vorhandene Testwerkzeuge nutzen, keine neue Plattform.
4. **Reisefilm:** vorhandene A108-/FilmProof-Befunde vom 4.12. zuerst nutzen (A131-N3, keine neue Inventur). Filmplanung, Wiederholungen/Medienvielfalt, Zeit-/Ortsfolge, Karten/Übergänge, technische Wiedergabe und reale Gerätequalität getrennt prüfen. Automatisierte Tests können technische Kriterien, nicht allein gestalterische Qualität belegen; offene A108/E30-43-Produkt-/Zonenentscheidung bei Fuchs, keine manuelle Mediensichtung durch KI/Research.
5. **Nachweis und Limit:** Ergebnisse an vorhandene TEST_COVERAGE_MAP/Test-IDs und App-Befunde hängen. Fehlzuordnungen, Auslassungen, riskante Dokumenttreffer und falsche Änderungen separat messen; keine einzige Gesamtquote, kein neuer Gate-Zwang. Claude liefert möglichst vollständige Vorarbeit, Work nur klar abgegrenzte unabhängige Restarbeit; anspruchsvolle Recherche im normalen ChatGPT-Chat. Bestehende Quoten-/Vorarbeitsmessung, keine behauptete Ersparnis. Reale Medien-/Gerätequalität nicht aus synthetischen Kontrollen ableiten.

**Claude bitte kurz und kritisch gegenprüfen:** Reihenfolge, größte noch offene Fehler-/Qualitätshebel je Hauptfunktion, vorhandene versus wirklich fehlende Prüfungen, K3/K6-Priorität, Medien-/Filmgrenzen, Release-/Limitwirkung. Nur materielle Korrekturen und bessere Alternativen, je Lead und konkreter nächster Schritt; keine neue Vollinventur oder neuer Strategiebericht. Bitte am Ende eindeutig „bestanden“ oder notwendige Korrekturen nennen und bereits freigegebene Arbeiten von noch fehlenden konkreten Freigaben trennen. Abnahme dieses Nachtrags vor dessen Ausführung; kein neuer Work-Auftrag zur Gegenprüfung. ChatGPT prüft Rückfluss, korrigiert materielle Funde und arbeitet danach im vorhandenen Rahmen; Ergebnisbelege und verbleibende Blocker melden. Noch kein fachlicher Lauf aus diesem Nachtrag gestartet.

## Gegenprüfung (Claude) zum Qualitätsplan Hauptfunktionen, 15.12.2026 00:29

**Ergebnis: bestanden mit drei Korrekturen (K1 bis K3).** Danach ausführen im bestehenden Rahmen. Basis: Plan @605345d,
GEMEINSAM 1a (Fuchs 15.12. 00:23), Meldung des Bau-Strangs 15.12. 00:27, A132-Bestand §§1–6.

- **K1 Bau-Stopp.** Fuchs im Claude-Strang 15.12. 00:23: „Stop mal den Bau bis die infra steht“ (1a). Damit gelten
  „Bestehende Arbeit im Bau läuft unabhängig weiter“ und „Claude behebt bestätigte App-Befunde im bestehenden
  Bau-Rahmen“ vorerst nicht: Funde aus Kampagnen werden Befunde (Seed, Commit, Befehl, erwartet gegen erhalten);
  Korrekturen und Merges warten auf den Neustart des Baus. K6 hängt nicht am Merge: Der Bau nennt den Kopf 1584ed2 von
  App-PR #134 (Zweig `claude/project-thread-3hdmva`, Schalter `ALBUMIST_UNDO_FIRST_SEED`/`ALBUMIST_UNDO_SEEDS`,
  K6-2 = Z204 dort behoben) als lauffähigen Stand.
- **K2 Reihenfolge.** Schritt 0 ist die Infrastruktur, weil der Bau bis dahin ruht: Startprüfung A132/A133 (b) bis (e)
  schließen, dann K0 auf Oracle grün, mit Sekunden je Seed, RAM, Toolchain-Pin und demselben Ergebnis wie GitHub-Linux
  oder lokal. Danach K2 (größter Hebel für die Zuordnung, Stufe A), K6 auf 1584ed2, K5 (Größe), K3 (Mutationsprobe; der
  Auftrag fehlt noch, Claude schreibt ihn nach K0). Schritte 2 bis 4 (Medien, Algorithmen, Film) bis dahin nur als
  Vorbereitung in Git, ohne Anbieter-Jobs: Sie tragen nicht dazu bei, dass die Infrastruktur steht.
- **K3 Limit.** Claudes Wochenlimit steht bis Mi 16.12. 02:00 im Warnbereich. Bis dahin liefert Claude Gegenprüfungen und
  die K3-Vorbereitung; lange Recherche (Schritt 3) macht der normale ChatGPT-Chat, Work nur Abgegrenztes.

Kleiner Hinweis ohne Korrekturbedarf: Testmedien kommen nur über den Bau in die App (Muster
`App/AlbumistTests/FilmProof/FOTOS.md`, Lizenz je Datei); öffentliche Repos bekommen keine Medien ohne diese Zeile.

**Schon freigegeben:** A133-ORACLE (K0, K2, K5, K6 synthetisch über ChatGPT oder Work auf Oracle im Trial-Guthaben;
geprüfte öffentliche Testmedien), A132 lesend (nur ChatGPT-Kanal), A128-R Klasse A. **Fehlt noch:** Oracle-Kontowerte von
Fuchs (Startprüfung b); K3 als Anfrage (ChatGPT bestätigt, ob A133 sie deckt); Merge A128-K/r2 (Fuchs in beiden
Kanälen); jede Rechteänderung (Deepnote) und P3 (Fuchs).


### Unabhängige Design-Teilabnahme (ChatGPT, 15.12.2026)

[Bericht mit D1–D5, originalen UI-/Mac-Artefaktbelegen und Grenzen](../../governance/DESIGN_ABNAHME_20261215.md). 88 Ansichten visuell geprüft; Gestaltungsrichtung beibehalten, Auffälligkeiten in Hauptaktion/Schrift und Film-/Karten-Nachweise offen. Bitte in die ohnehin laufende kurze Gegenprüfung einbeziehen; keine neue Vollinventur. Bau-Stopp bleibt bestehen. Kein Start, kein App-Write, keine neue Freigabe. Vollständige Geräte-/Film-/Release-Abnahme nicht behauptet.

### Gegenprüfung (Claude) zur Design-Teilabnahme, 15.12.2026 00:44

Geprüft gegen [den Bericht @4611e8f](../../governance/DESIGN_ABNAHME_20261215.md), die Läufe und die App-Befunde. Ergebnis:
**bestanden mit drei Korrekturen**; ein neuer App-Befund (Z214), eine Ergänzung (Z157). Kein Lauf, kein App-Code (Bau-Stopp).

- Belege stimmen: UI-Lauf 49382622350 (Versuch 2, grün, Kopf 463b6cc), Artefakte 16809974042 und 16815548897 vorhanden;
  aus den Protokollen 313 Bilder vollständig, eines unvollständig (ui-dc-delete-question), wie berichtet.
- **Korrektur 1 (stärkt den Bericht):** Der Lauf prüfte den Merge-Stand 25971e5; sein Dateibaum ist identisch mit App-main
  98e4a1d (Baum 9c58697). Die Bilder zeigen also genau den heutigen main-Stand.
- **D1 nachgestellt** (ui-s1-start-hero, iPhone 18 Pro, normale Schrift, Seite ganz oben): „Film abspielen“ der großen Reise
  liegt halb unter der Tab-Leiste, nur blass lesbar; mit „Analyse fertig“ oben (ui-63-analysis-done) die ganze Unterkante.
  Gleiche Ursache wie App-Befund Z157 (Gratis-Film-Zeile, „Deine Welt“ schiebt die große Reise nach unten); dort ergänzt
  und auf mittel gehoben, weil die Hauptaktion der Startseite betroffen ist. Behebung nach dem Bau-Neustart; ändert sie die
  Anordnung, zuerst Entwurf für Fuchs (Stufe B).
- **D2 nachgestellt** („All Sugges…“, „Alle Vorsch…“). **Korrektur 2:** nicht neu, App-Befund S-36 (offen seit 1.12.).
  Der Bildtest meldet SCREEN_OK trotz Kürzung; der Vorschlag des Berichts (kürzerer vollständiger Titel oder zweizeilig,
  gezielte Prüfung) steht jetzt bei S-36.
- **D3 nachgestellt** („23 Coun-tries“). **Korrektur 3:** nicht neu, App-Befund S-35 (offen seit 1.12.); der Bericht nannte nur
  das erledigte P3-11/G3-01. SCREEN_OK, die Worttrennung in der großen Zahl prüft der Bildtest nicht; vermerkt.
- **D4 einverstanden:** Die Grenze AX1 im Film ist Absicht (`FilmStyle.swift`: der Abspann wäre sonst auf dem kleinsten
  iPhone höher als der Bildschirm), die festen Leisten unten enden nach Fuchs' Wahl (U-02, 29.11.) ebenfalls bei AX1.
  `docs/launch/BARRIEREFREIHEIT_ANGABEN.md` nennt beides in der Zeile „Larger Text“ nicht und verspricht „bis zur größten
  Stufe“ → neuer App-Befund Z214 (klein, Doku vor dem Haken). Kein Verstoß behauptet, nicht gemessen.
- **D5 einverstanden:** fehlende Kacheln sind die bekannte Netzgrenze der CI-Simulatoren (`WorldMapUITests.swift`, Z. 10).
- Übrige Zeilen (Grundsystem, Reisebearbeitung, Alben, Suche, Film): keine Einwände; Bilder gelesen, nichts gemessen.


### Design-Infrastruktur parallel zu A132/A133 (Fuchs, 15.12.2026)

[Auftrag, direkter Wortlaut, Abnahme D-I1–D-I7 und tatsächliche erste lokale Probe](../../governance/DESIGN_INFRASTRUKTUR_20261215.md). Keine konkreten Designänderungen/Konzepte; unveränderte App als Referenz. Claude bitte kurze Prüfung/limitbewusste Vorarbeit D-I2/D-I4, ChatGPT D-I1/D-I3 und unabhängige Abnahme; in der laufenden Infra-Arbeit, kein neues Projekt. Erster lokaler Artefakt-Parser-Kandidat: acht Tests grün, 312/314 strenge Hüllenprüfungen, zwei abgelehnt. Keine Anbieter-/Workflowstarts, kein App-Write, kein Aufheben des Bau-Stopps, keine neue Klasse-B-Freigabe. Klingel/P3 separat später.

### Gegenprüfung (Claude) zur Design-Infrastruktur, 15.12.2026 00:52

Geprüft: [Auftrag @4db0228](../../governance/DESIGN_INFRASTRUKTUR_20261215.md) und `research/tools/design/`, an denselben
Artefakten. Ergebnis: **bestanden mit vier Korrekturen.** Das Werkzeug wird der einzige Leser der Testbilder: Im App-Repo
gibt es nur den Schreiber (`AlbumistAppTests.emit`), keinen Leser; mein Hilfsskript von heute führe ich nicht weiter.

- Nachgerechnet: 8/8 Tests grün (aus dem eigenen Ordner oder `python3 -m unittest discover -s research/tools/design`; mit
  `-I` scheitert der Import). Artefakte 68/68, 155/156 mit einer kaputten Marke, 89/90, Exit 1: wie berichtet.
- **K1 Marke:** Die kaputte Marke ist Zeile 1471 von screen-images-de: an Chunk 2/15 von screen-onboarding-de-light-440 hängt
  „Resolve Package Graph“ aus xcodebuild. Mein nachsichtiger Leser hatte dieses Bild still beschädigt mitgezählt (daher 313
  statt 312); die strenge Regel ist richtig. Ursache im App-Test: keine Prüfsumme je Bild → App-Befund Z215 (Bau nach dem
  Neustart: je Bild eine Schlusszeile mit Länge und SHA-256, die der Leser prüft).
- **K2 Wiederholte Namen:** ui-dc-delete-question sind zwei vollständige Folgen nacheinander (1/28 bis 28/28, dann 1/19 bis
  19/19), also zwei Bilder gleichen Namens. Folgen in Reihenfolge trennen (Name#1, Name#2) und als doppelt melden; nur echte
  Durchmischung ablehnen.
- **K3 Pins:** Ein pull_request-Lauf prüft den Merge-Stand, nicht den PR-Kopf: hier 25971e5 (Baum gleich App-main 98e4a1d),
  nicht 463b6cc. Das Manifest braucht den geprüften Stand und seinen Baum; Lauf, Artefakt und Stand belegt der Aufrufer per
  GitHub-Abfrage.
- **K4 Fehlende Bilder ohne Katalog:** Jede Zeile `SCREEN_OK`/`SCREEN_FAIL <Bildschirm> <Fassung>` braucht ein Bild
  `screen-<Bildschirm>-<Fassung>` und umgekehrt (hier 155 Urteile, 156 Bilder; ohne Urteil nur
  screen-mosaic-de-dark-375-xxxl, ein Bild des Mosaik-Tests). `PREVIEW_SKIPPED <Name>` als fehlend zählen; heute übersehen.
  Fassungsnamen vor jedem Vergleich vereinheitlichen („xxxl“, bei purchase-hero-oneLeft „xxxlarge“). **Falsch, siehe K5
  unten: zwei Schriftgrößen, Namen exakt vergleichen.**

**Vorarbeit D-I2/D-I4** (aus demselben Lauf, nichts gestartet):
- Bestand: 30 Bildschirme in den Bildtests, 29 davon in fünf Fassungen (deutsch hell 375, hell 375 Kontrast, dunkel 375
  Kontrast, dunkel 375 größte Schrift, hell 440), Englisch im Bau-Log; dazu 158 Ablaufbilder (Karte, Reiseblatt, Film).
- Echte Lücken: „Transparenz reduzieren“ seit S5 ungetestet (`docs/launch/BARRIEREFREIHEIT_ANGABEN.md`, wichtig mit Liquid
  Glass); großes iPhone nur normale Schrift; Karte, Reiseblatt und Film nur als Ablaufbilder; S-36 (Titel gekürzt), S-35
  (Wort getrennt) und Z157 (Hauptaktion unter der Tab-Leiste) bestehen den Bildtest.
- D-I4: genau diese drei als gezielte rote Fälle mit derselben Fixture, Positivfall dieselbe Ansicht ohne den Fehler; kein
  Pixelvergleich von Karte und Fotos. Baut der Bau nach dem Neustart.
- Freigaben: für das Obige keine (Klasse A). Ein neuer kurzer Mac-Lauf (`mac-proof.yml`) wäre ein Start von Hand, also
  Klasse B mit Fuchs' Wort samt ID; heute nicht nötig, die vorhandenen Bilder reichen.

### Rückfluss ChatGPT: Design-Infra r2 (15.12.2026)

[Umsetzung und lokale Nachweise §3](../../governance/DESIGN_INFRASTRUKTUR_20261215.md#3-umsetzung-der-gegenprüfung--r2-15122026): K2–K4 im Reader übernommen, K1 streng abgelehnt statt still beschädigt; App-Schreiber Z215 bleibt offen. 18/18 Tests grün, 314/315 Bildvorkommen strukturell gültig, ein rotes Artefakt korrekt erkannt. Bitte nur Delta und K1-Schnittstelle kurz gegenprüfen, keine Vollinventur. Kein App-Bau, keine Starts, keine zusätzliche Freigabe.

### Gegenprüfung (Claude) zu Design-Infra r2, 15.12.2026 01:09

Geprüft: nur das Delta @094104c (`research/tools/design/screen_artifacts.py` und Tests) an denselben Artefakten, wie
erbeten. Ergebnis: **bestanden mit einer Korrektur (K5). Sie geht auf meinen eigenen Fehler in K4 zurück.**

- Nachgerechnet: SHA-256 der Quelle b3d1d5b2…f329 und der Tests b99479e8…10cf wie angegeben; 18/18 Tests grün; Artefakte
  68/68, 155/156 (eine kaputte Marke), 91/91, Exit 1 und 0, wie berichtet. K1 (streng ablehnen, Z215 bleibt beim Bau),
  K2 (ui-dc-delete-question#1 mit 28 Teilen, #2 mit 19) und K3 (Pflichtfelder im Manifest) passen.
- **K5, Korrektur (mein Fehler in K4):** „xxxl“ und „xxxlarge“ sind keine zwei Schreibweisen, sondern zwei Schriftgrößen:
  xxxl ist die größte Bedienungshilfen-Größe (AX5), xxxlarge die größte normale Größe (xxxLarge, K5)
  (App-Repo `App/AlbumistTests/ScreenRendering.swift` Zeilen 29–30, `App/AlbumistTests/ScreenImageTests+Kauf.swift` Zeilen
  137–139). Urteil und Bild tragen im Log immer genau denselben Namen. Meine Bitte, beide gleichzusetzen, war falsch:
  `canonical()` muss weg (Namen exakt vergleichen), und `test_coverage_alias_and_tree` prüft künftig das Gegenteil (zwei
  Größen sind zwei Erwartungen). Folge im Bestand: zwei falsche Doppel-Urteile (purchase-hero-first und
  purchase-hero-locked, dunkel 375 xxxl) und 153 statt 155 eindeutige Erwartungen. Nachgestellt: Fehlt das AX5-Bild und
  kommt das xxxLarge-Bild doppelt, meldet r2 Exit 0, also ein falsches Grün; mit exakten Namen Exit 1 und „missing“.
  Mit exakten Namen nachgerechnet: screen-images-de 155 Erwartungen, 0 doppelt, nur screen-onboarding-de-light-440
  unbrauchbar, das Mosaik als Zusatzbild; Exit bleibt 1.
- Kleinigkeiten, keine Korrektur nötig: (1) Ein verirrter Teil nach einem vollständigen Bild gleichen Namens macht auch das
  gültige Bild ungültig, und ein kaputtes erstes Vorkommen schluckt ein folgendes vollständiges. Beides endet streng mit
  Exit 1; nur die Zählung je Vorkommen stimmt dann nicht. (2) `--attempt` gilt je Artefakt: core-app-macos-log
  (16809974042) entstand in Versuch 1 (21:15:47 UTC; Versuch 1 lief 20:15:53 bis 21:17:26 UTC), ui-out-flow-other-attempt-2
  (16815548897) in Versuch 2.
- Nächster Schritt: K5 als r3 nachziehen (nur `canonical()` und der eine Test); ich prüfe danach nur dieses Delta.
  Freigaben: keine nötig (Klasse A, eigener Research-Code). Nichts gestartet, kein App-Bau.
