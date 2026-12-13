# Albumist: Gegenprüfung des App-Integrationsplans (Revision 2 und 3)

Stand 13.12.2026. Nur lesend erstellt: keine App- oder Infrastrukturänderung, keine CI-Läufe, keine Medien, keine Kosten.
Ergänzt die Phase A (`/mnt/project-files/audit-phase-a/`, unverändert) und die Delta-Prüfung 1
(`/mnt/project-files/audit-delta-1/`, eingefroren); deren IDs gelten weiter. Neue IDs dieser Prüfung: **IP-01 bis IP-17**
und die Eigentümerentscheidungen **E-15 bis E-17**; E-3, E-9 und E-10 aus Phase A werden erweitert.

| Rahmen | Inhalt |
|---|---|
| Auftrag | Fuchs, 13.12.2026: gezielte, unabhängige Gegenprüfung des App-Integrationsplans auf Stufe max; keine Gesamtprüfung, kein neuer Masterplan; konkrete, priorisierte Verbesserungen zur Auswertung durch ChatGPT |
| Prüfgegenstand | `governance/APP_INTEGRATION_MASTERPLAN.md` @ `04ad56ada0549ba70ca8b2e43c29b5b92bb9cd8c` (Blob `b3d4d09b929c60fa2eabbd832edad8593046dd43`, 188 Zeilen). Verbindlich sind Revision 2 und 3 (Z. 3 bis 117), die Abschnitte 1 bis 7 sind historisch. Kopie: `00_plan_04ad56a_kopie.md`; „Z.“ meint ihre Zeilen |
| App-Stand | iOS `main` `cca53fa7dd995fa752735da4bbf5031a0b49564a` (Pin des Plans, unverändert seit Phase A) |
| Danach | Research `main` lief bis `50fa621828f7` (20:25 UTC) weiter. Der Plan blieb unverändert; neu ist `governance/DUAL_AI_COLLABORATION_MASTERPLAN_20261213.md` (186 Zeilen), außerhalb des Auftrags und ungeprüft. Er berührt möglicherweise die Rollen (IP-04) |
| Methode | Zwei unabhängige Prüfer parallel auf denselben gepinnten Quellen, ohne Kenntnis voneinander: Architektur und Technik Claude Fable 5.2 (`31`, GA-01 bis GA-27), Produkt und Abläufe Claude Opus 5.5 (`32`, GB-01 bis GB-22), beide Denkstufe max. Danach Synthese durch Claude Opus 5.5, Denkstufe max: Doppelungen zusammengeführt, jede P0- und P1-Aussage zeilengenau an den gepinnten Quellen nachgeprüft, Prioritäten unabhängig festgesetzt (Zuordnung aller 49 Prüferbefunde in `34`) |
| Evidenzklassen | wie Phase A: K0 Entwurf · K1 Code vorhanden · K2 Softwarekontrolle oder Linux-Proxy · K3 Simulator mit synthetischen Daten · K4 zugelassene echte Daten · K5 eingefrorener Holdout · K6 Gerätemessung · K7 externe Begutachtung |
| Prioritäten | P0: vor jeder Übergabe oder Umsetzung des Plans korrigieren · P1: vor Beginn des betroffenen Pakets · P2: vor der ersten Abnahme · P3: redaktionell |

---

## 1. Fazit

**Urteil: CHANGES.** In dieser Fassung taugt der Plan nicht als Übergabe an die App. Seine Leitplanken stimmen
(Abschnitt 8). Er plant aber am gebauten Film vorbei (IP-02), seine einzige P0-Abhilfe kehrt eine Entscheidung von
Fuchs um (IP-01), und er setzt eine Parität voraus, die Simulator und CI nicht liefern (IP-05). Außerdem fehlen ihm die
Release-Zuordnung (IP-03), die Schutzregeln, die der App-Code für neue Speicher schon vorgibt (IP-08, IP-09), und
messbare Abnahmen (IP-11). Die Rollen B0 bis B7 stehen neben dem Aufgabenweg der App statt in ihm (IP-04).

**Was jetzt startbar ist:** nur App-Arbeit ohne Forschung. Das sind der A70-Rest (IP-01, IP-17), die Eichung der
gebauten Filmregeln aus aggregierten Gerätezahlen (IP-02) und Szenario-Tests der Reisen-Erkennung (IP-13). Alles mit
Forschungsergebnissen hängt an E-1, E-3, E-9, E-10 und E-15 bis E-17. Es kommt frühestens in 1.0.1 (Regeln und
Schwellen) oder in 1.1 (Modelle, neue Signale, neue Speicherung).

**Kosten und Kontingente:** Alle Korrekturen kosten 0 €. Die App-Integration braucht kein Oracle (IP-06), keine Kaggle-
oder Deepnote-Zeit und keine neue CI. Sie läuft auf Linux, den eigenen Macs und TestFlight-Builds aus `main`.

**Unverändert:** B-01 (kritisch) gilt weiter. Nichts ist wissenschaftlich validiert, und dieser Bericht gibt nichts frei.

---

## 2. Priorisierte Verbesserungen

Vollständig mit Quelle, Tatsache, Hypothese, Auswirkung, Alternative, Abhilfe, Akzeptanz, Evidenzklasse, Abhängigkeit,
Aufwand und Stop/Go im Register `33_befundregister_integrationsplan.csv` (gleicher Inhalt als `.json`).

| ID | P | Schwere | Befund und Korrektur | Planstelle | Stop/Go |
|---|---|---|---|---|---|
| IP-01 | P0 | hoch | Die Abhilfe zu AI-02 („unbekannt nicht als sicher“, „Station/Foto auslassen“) kehrt A70 um und verletzt E30-42 (3: erstes persönliches Foto früh; 7: nie leere Fotoplätze). Ersetzen durch den freigegebenen A70-Rest: nicht analysierte Filmkandidaten vor dem Film lokal über den vorhandenen Analysepfad prüfen, mit Zeitbudget. Den Rückfall entscheidet Fuchs (E-15). Favoriten-Veto und Atlas-Teilen sind schon gebaut, einen Filmexport gibt es in 1.0 nicht | Z. 20, 99 | STOP; korrigiert startbar (App) |
| IP-02 | P0 | hoch | I1 und der Pilot planen gebaute Filmregeln neu (`FilmDirection`, `PhotoPair`, `TripPhotos`, Linux-Tests). I1 wird zu drei Aufgaben des Film-Strangs: A70-Rest, Eichung der als „Untested on real trips“ markierten Konstanten aus Gerätezahlen, Karte gegen Satellit. Der Pilot wird zur Gerätemessung heutiger gegen neuen Film hinter dem vorhandenen Schalter | Z. 19, 38, 99 | STOP; Ersatz nach E-10 |
| IP-03 | P1 | hoch | Die Release-Zuordnung fehlt. TestFlight baut nur aus `main`, und nach dem Kandidaten starten Analyseänderungen F6, F7 und F12 neu. In 1.0 kommt nur E30-Arbeit, Forschung ab 1.0.1, Modelle ab 1.1. Spalten „Release“ und „Startbarkeit“ ergänzen | Z. 11, 33-42, 72, 86 | CHANGES |
| IP-04 | P1 | mittel | B0 bis B7 umgehen Aufgabenliste, Zweitprüfung und Vorlage an Fuchs (CLAUDE.md:112-118, :136-140, :172-175). ChatGPT führt die Forschung (B1 bis B3); in die App nur über Fuchs. Eine ChatGPT-Prüfung des App-Diffs ist beratend und nie ein Tor (E-16) | Z. 80-87 | CHANGES |
| IP-05 | P1 | hoch | Die Vision des Simulators gibt allen Fotos dieselben Labels und Feature Prints, und die UI-Tests ersetzen Vision. Z. 69 streichen. Parität nur am Gerät oder nach einem macOS-Kurzbeweis (E-3); der Variantenvergleich 0.3 ist bis dahin blockiert | Z. 29, 49, 69-72 | BLOCKED (0.3) |
| IP-06 | P1, terminiert | hoch | „28/32“ zählt die Warteschlange. Die Grenze ist das Journal mit 128 Einträgen; es bleiben rund 28 bis 31 Starts, Testende laut Eigenangabe 06.01.2027. Die App-Integration plant 0 Oracle-Starts | Z. 65, 82, 105 | CHANGES |
| IP-07 | P1 | mittel | Das Mandat vom 13.12. nennt ausdrücklich auch den Eigentümer und kollidiert mit E30-42 (3, 4) und der Prüfung am iPhone. Den Geltungsbereich mit E-9 entscheiden und in DECISIONS.md eintragen | Z. 50 | offen bis E-9 |
| IP-08 | P1 | hoch | Schutzregeln für neue Signalspeicher fehlen. Die Backup-Kopie übernimmt jeden settings-Schlüssel außer `analysis.`, `execution.` und `identity.`. Keine Vektoren für sensible, ausgeblendete oder entzogene Fotos; `inView` in jedem Leseweg; nichts Neues in Spotlight | Z. 21, 23, 48 | CHANGES |
| IP-09 | P1 | hoch | Eigene Ergebnisart ohne `contentVersion`-Sprung, in die Invalidierung aufnehmen. Kein Schemawechsel hinter dem Schalter, weil eine neuere Datenbank ungeprüft geöffnet wird. Kandidatenfehler nie als Analyzer-Fehler werfen, sonst stoppt der Lauf nach fünf. Dimension prüfen statt `precondition`; Vektoren nur binär; Lasttest 100.000 | Z. 22-23, 31, 48 | CHANGES |
| IP-10 | P2 | mittel | Das Manifest erst mit dem ersten Modell anlegen und in der App verankern (Kopie, Schematest, Hash beim Bau); fehlende App-Felder ergänzen | Z. 83, 93-95 | DEFERRED |
| IP-11 | P1 | mittel | Den Abnahmen fehlen Evidenzklasse, F-Zahlen und FilmMeasurement-Felder. ui-stress belegt nur Pause und Stabilität. Es fehlen die Kriterien erstes persönliches Foto, VoiceOver, größte Schrift sowie ruhige und netzlose Fassung. Grenzen vorab (E-10) | Z. 31, 37-42, 49, 71 | CHANGES |
| IP-12 | P2 | mittel | Infrastruktur-Tabelle ergänzen: `mac-proof.yml`, fünf Macs, Core ML nur im App-Strang. Der Smoke ist keine Abnahme; Kaggle und Deepnote nur mit frischem Kontingentbeleg; kein Swift-Nachbau in Research | Z. 65-72, 83 | CHANGES |
| IP-13 | P1 | mittel | Die Reisen-Erkennung, der Kern der Reise-App, hat kein eigenes Ziel. Neues Paket I1a mit Szenario-Tests auf Linux | Z. 9, 38 | startbar (Tests) |
| IP-14 | P2 | mittel | Für die Design-Abnahme gelten Stufe B, die Zielgeräte mit iOS 27.2, der Maßstab der App und der vorhandene Schalter. Apple-Design-Award-Niveau ist Anspruch, keine Abnahme. Die ruhige Fassung fällt heute auf die alte zurück | Z. 9, 50 | CHANGES |
| IP-15 | P2 | mittel | Jedes eigene Modell ändert AI_PIPELINE („kein eigenes Modell“). I3 um „Belege verstehen“ erweitern, I4 zurückstellen. Den angeforderten Feature Print berechnet die App nicht | Z. 29, 39-41 | DEFERRED (1.1) |
| IP-16 | P3 | niedrig | Abschnitte 1 bis 7 als historisch kennzeichnen; den Link auf DATA_MODEL korrigieren; den Befehl in Z. 69 vollständig angeben; F1/F2 in FF1 bis FF5 umbenennen | Z. 23, 69, 121-188 | CHANGES |
| IP-17 | P2 | mittel | App-Nebenbefund, kein Planfehler: Fällt die Ästhetik-Anfrage aus, gilt ein Foto als gewöhnlich, auch ein abfotografiertes Papier. Das bestätigt AI-04. Kerntest und Vorprüfung wie IP-01 | Z. 22 | startbar (App, über Fuchs) |

Verteilung: P0 2, P1 9 (davon 1 terminiert), P2 5, P3 1; hoch 7, mittel 9, niedrig 1. Kein neuer kritischer Befund.

---

## 3. Konkrete Planänderungen nach Abschnitt

- **0.1 Umfang:** Release-Spalte nach IP-03. Die Reisen-Erkennung wird eigenes Ziel (IP-13). „Apple Design
  Award-Niveau“ bleibt Anspruch; die Abnahme folgt IP-11 und IP-14.
- **0.2 Risiken:** AI-01 nennt die gebauten Teile mit Datei (IP-02). Für AI-02 Abhilfe, Gegenproben und Priorität nach
  IP-01 neu fassen. AI-03 geht in den Datenschutz-Strang (IP-08). AI-04 ist bestätigt, mit dem Beleg IP-17. AI-05 bekommt
  die Regeln aus IP-08 und IP-09 und den korrigierten Link (IP-16). AI-06 ist bestätigt. AI-07 bekommt die Rollen nach
  IP-04.
- **0.3 Architektur:** Variante A erst nach E-3 oder mit Gerätepfad (IP-05). Varianten C und D ändern das Versprechen in
  AI_PIPELINE und brauchen das Tor „kein Netz, kein Nachladen“ (IP-15). „Pro unterstütztem Geräteprofil“ wird zu „pro
  vorhandenem Messgerät; ungemessene Klassen behalten den Originalpfad“ (IP-11).
- **0.4 Pakete:** I0 bekommt in 1.0 kein neues Schutzsignal aus der Forschung (IP-03). I1 wird durch die Aufgaben des
  Film-Strangs ersetzt (IP-02), I1a kommt neu dazu (IP-13). I2 frühestens in 1.1, Embeddings erst nach IP-08 und IP-09.
  I3 wird um „Belege verstehen“ erweitert, I4 zurückgestellt (IP-15). I5 nimmt nach IP-11 ab. Jede Zeile bekommt
  Release, Startbarkeit und Blocker (IP-03).
- **0.5 Nachweiskette:** (1) und (2) sind bestätigt. (3) bekommt die harten Regeln aus IP-08 und IP-09. (4) bekommt
  Evidenzklassen; ui-stress gilt nur für Stabilität, und der Simulator liefert keine Vision-Parität (IP-05, IP-11). (5)
  bekommt Stufe B, die Zielgeräte und den Maßstab (IP-14) und benennt den Konflikt mit dem Mandat (IP-07). (6): Das
  Manifest kommt erst mit dem Modell (IP-10).
- **0.7 A Infrastruktur:** Z. 65 und Z. 82 rechnen mit dem Journal (IP-06), Z. 69 und Z. 70 nach IP-05. Neue Zeilen für
  `mac-proof.yml`, die fünf Macs und Core ML (IP-12); Z. 71 nach IP-11.
- **0.7 B Ablauf:** Rollen nach IP-04.
- **0.7 C Vertrag:** nach IP-10.
- **0.7 D Pilot:** ersetzen nach IP-02.
- **0.7 E Kosten:** Oracle ist optional (IP-06).
- **Abschnitte 1 bis 7:** nach `governance/history/` verschieben oder als überholt kennzeichnen (IP-16).

---

## 4. Korrigierte Reihenfolge, Abhängigkeiten und Verantwortung

| Stufe | Inhalt | verantwortlich | Voraussetzung | Release | Ressourcen, Kosten |
|---|---|---|---|---|---|
| N0 | Plan korrigieren (zuerst P0, dann P1); Entscheidungen E-15, E-16, E-17, E-9 (erweitert), E-10 | ChatGPT (Plan), Fuchs (Entscheidungen) | dieser Bericht | – | keine Läufe; 0 € |
| N1 | A70-Rest (IP-01, IP-17); Eichung der Filmkonstanten über den Diagnosebericht (IP-02); Szenario-Tests der Reisen (IP-13); neue Diagnosefelder (IP-11) | App-Strang über die Aufgabenliste; Zweitprüfung durch frischen Opus-Agenten auf max | E-15, E-10; vor dem Release-Kandidaten | 1.0 (gedeckt durch E30-42) | Linux-CI, eigene Macs, Messbuild für Fuchs aus `main`; 0 € |
| N2, parallel zu N1 | zulässige öffentliche Referenzen; Weg für Variante A (macOS-Vision-Kurzbeweis nach E-3); Forschung ohne App-Änderung | ChatGPT (Forschung); Kurzbeweis im App-Strang | E-1, E-3; Oracle nur im Journal-Rest und vor dem Testende | – | Oracle-Rest, Kaggle und Deepnote nach frischem Kontingentbeleg, nur öffentliche Daten; 0 € |
| N3 | Regel- und Schwellenänderungen aus der Forschung hinter dem vorhandenen Schalter; Gerätemessung | Fuchs (Auftrag), App-Strang | 1.0 veröffentlicht oder Ausnahme (E-17); Grenzen (E-10) | 1.0.1 | Linux, eigene Macs, TestFlight aus `main`; 0 € |
| N4 | Modelle, neue Signale, neue Speicherung (I2; I3 mit „Belege verstehen“); Manifest | Fuchs (Umfang 1.1), App-Strang, ChatGPT (Paket, Manifest) | IP-08, IP-09, IP-10, IP-15; E-1 | 1.1 | wie N3; 0 € |
| später | I4 (T08, T12) | – | Produktentscheidung | zurückgestellt | – |

Das unabhängige Audit prüft lesend vor jedem GO: N1 nach den Testbelegen, N3 und N4 je Paket. Zeitangaben nur als
Schätzung; den Termin des Release-Kandidaten bestimmt Fuchs.

---

## 5. Messbare Abnahmebedingungen (Auswahl)

| Bedingung | Evidenzklasse | Messweg | Grenze setzt |
|---|---|---|---|
| Kein Screenshot und kein Dokument im Film, auch nicht als Favorit | K2 | `TripFilmTests` (vorhanden) | erfüllt |
| Nicht analysierte Filmkandidaten vorgeprüft; ein Papier erscheint danach nicht; kein leerer Fotoplatz, wo ein zulässiges Foto existiert | K2, K6 | Linux-Kerntests; Zählung im Diagnosebericht | Fuchs (E-15) |
| Fällt das Utility-Signal aus, wird das Foto nicht als gewöhnlich behandelt | K2, K6 | Kerntest; Ausfallquote im Diagnosebericht | Fuchs |
| Anteil der Stationen mit zwei Fotos (Ziel der Filmprüfung 30 bis 60 %, `PhotoPair.swift:224-226`) | K6 | FilmMeasurement | Fuchs vorab (E-10) |
| Zeit bis zum ersten persönlichen Foto | K6 | neues Feld im Diagnosebericht (Stufe A) | Fuchs vorab (E-10) |
| Bildrate und Spitzenspeicher während des Films; Karte gegen Satellit | K6 | FilmMeasurement | Fuchs vorab (E-10) |
| Größte Schrift, VoiceOver-Reihenfolge, ruhige und netzlose Fassung | K3, K6 | Bildschirmfotos, VoiceOver-Test, Tests der Fassungen | Stufe B, Fuchs |
| Analysezeit p95, Akku je 1.000 Fotos, Speicher am Gerät | K6 | Diagnosebericht | Fuchs (E-10) |
| Stabilität und Pause bei 10.000 und 50.000 Fotos | K3 | ui-stress test12 (nur Stabilität, kein Durchsatz) | vorhandene Tore |
| Lasttest 100.000 Fotos | K2 | `ci.yml` LoadTests | vorhandene Grenzen |
| Kandidat an und aus ohne Neuanalyse; Kandidatenfehler stoppen die Analyse nicht; Backup ohne Kandidatenwerte; `inView` überall | K2 | Linux-Kerntests | IP-08, IP-09 |
| Kein eigener Netzwerkcode, kein Nachladen | K2 | vorhandene Prüfung (PRIVACY.md:238) | erfüllt heute |
| Nach dem Kandidaten: F6 14 Tage ohne Absturz, F7 7 Tage ohne Hänger, F12 14 Tage ohne Meldung zu falschen Alben | K6 (Tester) | TestFlight | beschlossen |
| Wissenschaftliche Wirkung eines Modells | K4, K5 | zulässige Referenz, eingefrorener Holdout | heute nicht erreichbar (B-01) |

Gefühlte Wirkung und „würdet ihr es spontan jemandem zeigen?“ messen Fuchs und die Tester, vorbehaltlich E-9.
Automatisch lassen sie sich nicht valide messen; ohne Urteil bleiben sie unbewiesen.

---

## 6. Offene Eigentümerentscheidungen

| ID | Frage | Empfehlung | Befund |
|---|---|---|---|
| E-15 | Was zeigt der Film, wenn die Vorprüfung nicht analysierter Fotos ihr Zeitbudget überschreitet? | Die heutige Regel bleibt als Rückfall (gewöhnliche Fotos zuerst, dann nicht analysierte). Die Häufigkeit zählt der Diagnosebericht; mit diesen Zahlen neu entscheiden | IP-01, IP-17 |
| E-16 | Bekommt ChatGPT eine Rolle in der App-Arbeit? | Nur beratend. ChatGPT führt die Forschung; App-Aufträge kommen nur von Fuchs, die App-Tore bleiben unverändert | IP-04 |
| E-17 | Dürfen Forschungsergebnisse schon vor 1.0 hinter einem Schalter nach `main`? | Nein. In 1.0 nur A70-Rest und Eichung der gebauten Filmregeln (schon durch E30-42 gedeckt); Forschung ab 1.0.1, Modelle ab 1.1 | IP-03 |
| E-9, erweitert | Gilt „keine manuelle Prüfung von Bilddaten oder Filmen“ auch für Fuchs' eigene Filmentscheidungen (E30-42 Punkte 3 und 4) und die Prüfung am iPhone (TEST_PLAN)? | Es gilt für Forschungskorpora und alle KI-Agenten, nicht für Fuchs' eigene Produktentscheidungen und die normale Nutzung durch Tester; mit Datum in DECISIONS.md | IP-07 |
| E-10 (Phase A) | Grenzen vor der ersten Messung; welche echten iPhones zur Messung bereitstehen | vor N1 festlegen | IP-02, IP-11 |
| E-3 (Phase A) | macOS-Laufzeit für Apple Vision | Einen Kurzbeweis über `mac-proof.yml` zulassen (eigene Macs, 0 €) | IP-05 |

---

## 7. Vorhandene Systeme und kostenlose Kontingente

| Ressource | Rolle nach der Korrektur | Grenze | Kosten |
|---|---|---|---|
| GitHub Linux (App-CI) | Kern-, Store- und Lasttests (20.000 und 100.000 Fotos) aller Regeln | Laufzeiten der Jobs | 0 € |
| Eigene Macs (App-CI) | Build, Bedienung, Kurzbeweise (`mac-proof.yml`), Core-ML-Prüfung | fünf Macs, Vorrang der App-CI | 0 € |
| TestFlight aus `main` | Gerätemessung über den Diagnosebericht | nur `main`, hinter Schalter | 0 € (Mitgliedschaft trägt Fuchs schon) |
| Oracle (Testzeitraum) | nur Forschung; die App-Integration braucht 0 Starts | Journal-Rest rund 28 bis 31 Starts; Testende 06.01.2027 laut Eigenangabe | 0 € bis zum Testende; danach Risiko B-04 und N-05 |
| Kaggle, Deepnote | Modellvergleiche auf öffentlichen Daten | Kontingent vor jedem Einsatz neu belegen | 0 € |
| Research-Smoke | manueller Rauchtest für dinov2 und siglip2 | keine Abnahme | 0 € |
| Claude-Limit der App | höchstens zwei Stränge, etwa ein Siebtel des Wochenlimits pro Tag (CLAUDE.md:115-118) | N1 konkurriert mit der Arbeit an 1.0 | – |

---

## 8. Bestätigt

- Eingefrorener Umfang, E30-Ausnahmen und Kandidaten-Stopp (0.1); die Zusammenfassung von E30-42; der neue Film hinter
  dem versteckten Testschalter.
- Endgültige Parität nur am Gerät (Z. 72), fehlendes Gerät heißt BLOCKED und nicht Simulator-Ersatz.
- Keine bezahlten Macs, keine neue CI, keine neuen Provider; vorhandene Tore einschließlich Härtetest.
- Vergleichsregeln und Nichtunterlegenheit werden vorab festgelegt (0.5 (2)); bei Gleichwertigkeit gewinnt die
  einfachere Variante (0.3); Bildsignale ergänzen GPS und Zeit, ersetzen sie nicht.
- Videovorschau-Klassifikation ist keine Videoanalyse, T12 ist nicht freigegeben (AI-06).
- Alle Quellzitate in 0.2 treffen zu. Nur der Link `DATA_MODEL.md#L52-L79` zeigt über das Dateiende (71 Zeilen).
- Die Datenbank ist vom Backup ausgenommen und dateigeschützt (PRIVACY.md:240; laut Prüfer `AppModel.swift:1279-1287`).

---

## 9. Grenzen und Ungeprüftes

- **Nur laut Prüfer, nicht selbst nachgeprüft:** das Log von Lauf 47134733827; die Commits #119 und #120;
  `FilmEdition.swift:25-44`, `AppModel.swift:855` und `:1279-1287`; weitere Stellen in `AnalysisPipeline.swift`, an
  denen Ergebnisse ganz geladen werden; ob der test03-Eintrag noch in seiner 7-Tage-Frist liegt.
- **Nicht prüfbar:** Kaggle- und Deepnote-Kontingente, der Journalstand des Runners, das Testende bei Oracle, die
  vorhandenen Messgeräte, die Aufgabenliste `AUFGABEN.md` (nicht im Repo), der App-Entwicklungschat, Modell-Lizenzen,
  Core-ML-Konvertierung auf Linux und die Neural Engine im Simulator.
- **Außerhalb des Auftrags:** `governance/DUAL_AI_COLLABORATION_MASTERPLAN_20261213.md` (neu in `50fa621`), die
  Gesamtprüfung und ein Kooperationskonzept.
- **Methode:** statische Prüfung ohne Läufe. Ausführungsangaben im Plan sind Eigenangaben.

---

## 10. Dateien

| Datei | Inhalt |
|---|---|
| `00_INDEX.md` | Index und Lesereihenfolge |
| `00_plan_04ad56a_kopie.md` | unveränderte Kopie des geprüften Plans |
| `30_gegenpruefung_integrationsplan.md` | dieser Bericht |
| `31_gegenpruefung_architektur_wortlaut.md` | Wortlaut Prüfer Architektur (Fable 5.2, max, GA-01 bis GA-27) |
| `32_gegenpruefung_produkt_wortlaut.md` | Wortlaut Prüfer Produkt (Opus 5.5, max, GB-01 bis GB-22) |
| `33_befundregister_integrationsplan.csv` / `.json` | Register IP-01 bis IP-17 mit allen Feldern |
| `34_zuordnung_pruefer.csv` | Zuordnung aller 49 Prüferbefunde zu IP-Befunden mit Urteil und Nachprüfung |
| `skripte/ip_register.py` | erzeugt `33` und `34` |
| `SHA256SUMS` | Prüfsummen aller Dateien |
