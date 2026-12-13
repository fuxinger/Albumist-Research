"""Erzeugt 33_befundregister_integrationsplan.csv/.json und 34_zuordnung_pruefer.csv.
Aufruf: python3 -I ip_register.py <zielordner>"""
import csv, json, sys, os
IOS = 'iOS cca53fa'; RES = 'Research 04ad56a'
F = ['befund_id','prioritaet','schweregrad','bereich','titel','planstelle','quelle_commit_pfad_zeile','beobachtete_tatsache',
     'hypothese_unsicherheit','auswirkung','alternative','abhilfe_planaenderung','akzeptanzkriterium','evidenzklasse_abnahme',
     'abhaengigkeit','aufwand_kosten','stop_go','herkunft_pruefer','nachpruefung_synthese','bezug_audit']
R = []
def ip(**k):
    for f in F: k.setdefault(f, '')
    R.append(k)

ip(befund_id='IP-01', prioritaet='P0', schweregrad='hoch', bereich='Produkt, Film, Anzeige sensibler Fotos',
   titel='Die Abhilfe zu AI-02 kehrt A70 um und verletzt E30-42; offen ist nur der freigegebene A70-Rest',
   planstelle='0.2 AI-02 (Z. 20); 0.7 D Pilot (Z. 99)',
   quelle_commit_pfad_zeile=f'{IOS}: Sources/AlbumistMap/TripPhotos.swift:19-24, :87-89; docs/KNOWN_LIMITATIONS.md:191-194; docs/DECISIONS.md:158 (Punkte 3, 7, 11, Zusatz A70); Tests/AlbumistMapTests/TripFilmTests.swift:285-326; Sources/AlbumistCore/Proposals/PreviewPicker.swift:12-15; Sources/AlbumistCore/Domain/AssetFacts.swift:34-38',
   beobachtete_tatsache='Der Film nimmt bewusst zuerst analysierte gewöhnliche Fotos, dann noch nicht analysierte (filmRanks = [.photo, .unknown]), damit eine frisch gefundene Reise Fotos hat (A70). Screenshots und Dokumente nie, auch nicht als Favorit (Test :304-314). Ein abfotografiertes Papier kann erscheinen, bis die Analyse es erreicht; Ziel laut Fuchs: solche Fotos vor dem Film gezielt auf dem iPhone prüfen („möglichst“). E30-42 verlangt das erste persönliche Foto möglichst früh (3) und nie leere Fotoplätze (7); Videoexport kommt später (11). Das geteilte Atlasbild nimmt nie ein nicht analysiertes Foto.',
   hypothese_unsicherheit='Wie oft ein abfotografiertes Papier unter den nicht analysierten Filmfotos ist und wie lange eine Vorprüfung am Gerät dauert, ist ungemessen.',
   auswirkung='„Unbekannt nicht als sicher behandeln“ und „Station/Foto auslassen“ würden frische Reisen ohne persönliche Fotos zeigen und damit A70 sowie E30-42 Punkte 3 und 7 umkehren. Favoriten-Veto und Atlas-Teilen sind schon gebaut; einen Filmexport gibt es in 1.0 nicht.',
   alternative='Den freigegebenen A70-Rest bauen: vor dem Film nur die Filmkandidaten mit Rang .unknown (wenige je Station) lokal über den vorhandenen Analysepfad prüfen, mit Zeitbudget; danach gilt die vorhandene Rangfolge.',
   abhilfe_planaenderung='AI-02 umschreiben: (1) Risiko bleibt, als Produkt-Risiko P1, weil nichts das iPhone verlässt; (2) Abhilfe = A70-Rest wie oben, Aufgabe des Film-Strangs, kein Forschungspaket; (3) Rückfall bei überschrittenem Budget entscheidet Fuchs (E-15); (4) „Favoriten überstimmen kein Veto“ und „nie im geteilten Atlasbild“ als vorhanden kennzeichnen; (5) Gegenprobe „Teilen“ streichen, solange es keinen Filmexport gibt; (6) Zugriff: Pixel gibt iOS nur für freigegebene Fotos heraus, für abgeleitete Daten gilt IP-08.',
   akzeptanzkriterium='Linux-Kerntests: (a) Station nur mit nicht analysierten Fotos zeigt nach der Vorprüfung ein gewöhnliches Foto; (b) ein abfotografiertes Papier darunter erscheint danach nicht; (c) Budget überschritten: Verhalten nach E-15, kein leerer Fotoplatz, wo ein zulässiges Foto existiert; (d) vorhandener Test bleibt grün (Favorit überstimmt nichts). Diagnosebericht zählt vorgeprüfte Fotos, Treffer und Dauer, nur aggregiert (Stufe A, PRIVACY.md im selben PR). Zweitprüfung frischer Opus-Agent auf max (keine Album-, Zähl- oder Kauflogik, CLAUDE.md:136-140).',
   evidenzklasse_abnahme='K2 (Linux-Kerntest), K6 (Zählung im Diagnosebericht am Gerät)',
   abhaengigkeit='E-15; vor dem Release-Kandidaten (Kandidaten-Stopp); im Rahmen von E30-42, keine neue Ausnahme nötig',
   aufwand_kosten='klein bis mittel, App-Code im Film-Strang; 0 €; kein Oracle, keine Forschung',
   stop_go='AI-02 in der Planfassung: STOP (CHANGES). Korrigierte Fassung: startbar im App-Film-Strang nach E-15',
   herkunft_pruefer='GB-02 (P0), GA-01 (P1, P0 nur als Export-Invariante)',
   nachpruefung_synthese='an der Quelle bestätigt (alle genannten Zeilen gelesen)', bezug_audit='—')

ip(befund_id='IP-02', prioritaet='P0', schweregrad='hoch', bereich='Produkt, Film, Forschungsplanung',
   titel='I1 und der Pilot planen nach, was seit #119 und #120 gebaut ist; es fehlt Eichung am iPhone, nicht Forschung',
   planstelle='0.2 AI-01 (Z. 19); 0.4 I1 (Z. 38); 0.7 D (Z. 99)',
   quelle_commit_pfad_zeile=f'{IOS}: Sources/AlbumistMap/FilmDirection.swift:4-25; Sources/AlbumistMap/PhotoPair.swift:221-259; Sources/AlbumistMap/TripPhotos.swift:12-24, :96-126; Tests/AlbumistMapTests/TripFilmTests.swift:285-326; Sources/AlbumistMap/FilmMeasurement.swift:3-11, :92-95; App/AlbumistTests/FilmProof/FilmProofTests.swift:136-140; docs/DECISIONS.md:158 (1), (2), (4), (9)',
   beobachtete_tatsache='Haupt- und Nebenorte, Höhepunkt nach Gewicht, zwei Fotos nur an Hauptorten nach der Regel „wirklich anders“ (10 Minuten Abstand, höchstens ein Drittel gemeinsamer Schlagwörter, höchstens 5 Stationen), Reihenfolge nach Favorit und Schönheit sowie der A70-Filter sind gebaut und auf Linux getestet. Die Konstanten sind ausdrücklich „Untested on real trips“; das Ziel 30 bis 60 % der Stationen mit Paar kann nur der Diagnosebericht des iPhones zeigen (PhotoPair.swift:224-226). Der Simulator liefert für alle Fotos dieselben Labels (FilmProofTests.swift:137-138). E30-42: gebaute Verbesserungen kommen in den Film (1); Karte und Satellit nach Messung auf echten iPhones (4).',
   hypothese_unsicherheit='Ob Forschung mit öffentlichen Referenzen (etwa Serienbild- oder Duplikat-Benchmarks zu T04) etwas zur Eichung beiträgt, ist offen; echte Reisen fehlen der Forschung (B-01, B-02). PR-Nummern und Commits #119 (21f0d3f) und #120 (ebec0db) laut Prüfer, nicht selbst nachgeprüft.',
   auswirkung='I1 als Forschungspaket hätte keine zulässige Datengrundlage und würde gebaute Regeln doppeln. Pilot-Schritt 1 (synthetische Fixtures von ChatGPT) doppelt vorhandene Linux-Tests und widerspricht Z. 93/95 („kein zweites Testregister“, vorhandene Fakes erweitern).',
   alternative='I1 wird kein eigenes Paket, sondern drei Aufgaben des Film-Strangs: (1) A70-Rest (IP-01); (2) Eichung der als „untested“ oder Annahme markierten Konstanten aus aggregierten Zahlen des Diagnoseberichts; (3) Karte gegen Satellit nach den FilmMeasurement-Werten. Pilot = Gerätemessung heutiger gegen neuen Film hinter dem vorhandenen Schalter.',
   abhilfe_planaenderung='0.4 I1 und 0.7 D ersetzen; in AI-01 die gebauten Teile mit Datei und Commit nennen; Forschung zu I1 nur, wo eine öffentliche zulässige Referenz existiert, und frühestens für 1.0.1. Fehlende Linux-Fälle (fehlende Berechtigung, offline) in den vorhandenen Tests ergänzen statt eines Fixture-Satzes in Research.',
   akzeptanzkriterium='Grenzen setzt Fuchs vor der ersten Messung (E-10): Anteil Stationen mit Paar (Ziel 30-60 %), Zeit bis zum ersten persönlichen Foto, Bildrate, Spitzenspeicher. Messung auf den vorhandenen echten iPhones mit iOS 27.2 (Zielgeräte laut toolchain.json: iPhone 18 Pro, iPhone SE 3. Gen., iPhone 17e); ungemessene Geräteklassen behalten den heutigen Film.',
   evidenzklasse_abnahme='K6 (Gerätemessung), Regeln weiter K2',
   abhaengigkeit='E-10 (Grenzen, vorhandene Geräte); E-9 (Geltung des Mandats vom 13.12. für Fuchs\' eigene Filmentscheidungen); Kandidaten-Stopp',
   aufwand_kosten='klein; Messbuild nur für Fuchs aus main (E30-42); 0 €',
   stop_go='I1 und Pilot D in der Planfassung: STOP (CHANGES). Ersatzaufgaben: startbar nach E-10',
   herkunft_pruefer='GB-01 (P0), GB-07 (P1), GA-23 (P2), GA-09 (P1)',
   nachpruefung_synthese='an der Quelle bestätigt (Code am Pin); Commits #119/#120 nicht nachgeprüft', bezug_audit='B-01, B-02, E-9, E-10')

ip(befund_id='IP-03', prioritaet='P1', schweregrad='hoch', bereich='Reihenfolge, Release, Startbarkeit',
   titel='Release-Zuordnung und Startbarkeit fehlen; Gerätebelege setzen einen Merge nach main voraus',
   planstelle='0.1 (Z. 11); 0.4 (Z. 33-42); 0.7 A TestFlight (Z. 72); 0.7 B6 (Z. 86)',
   quelle_commit_pfad_zeile=f'{IOS}: CLAUDE.md:46-57; docs/TESTFLIGHT.md:1756-1770; .github/workflows/testflight.yml:158-162, :213-219; docs/DECISIONS.md:158 (Messbuild nur für Fuchs, neuer Film hinter Schalter); docs/ROADMAP.md:14, :24-26; docs/AI_PIPELINE.md:4, :14',
   beobachtete_tatsache='TestFlight baut nur aus main (if: github.ref == refs/heads/main). Nach dem Release-Kandidaten kommen nur Fehlerkorrekturen nach main; eine Änderung an Analyse, Datenspeicher oder Hintergrundarbeit startet die Fristen F6, F7 und F12 neu (14, 7 und 14 Tage). Neue Funktionen in 1.0 nur mit Ausnahme von Fuchs. ROADMAP: 1.1 mit „Belege verstehen“, Zuverlässigkeit vor Funktionsmenge. AI_PIPELINE verspricht „kein eigenes Modell“.',
   hypothese_unsicherheit='Wann der Release-Kandidat entsteht, bestimmt Fuchs; unbekannt.',
   auswirkung='B6 (Gerät) ist für Forschungskandidaten vor 1.0 nur mit einer Ausnahme möglich. Ohne Zuordnung droht ein Forschungsergebnis als „Fehlerkorrektur“ nach dem Kandidaten, das 14-Tage-Fristen neu startet.',
   alternative='Spalte „Release“ in 0.4: 1.0 nur freigegebene E30-Arbeit (A70-Rest, Eichung vorhandener Filmkonstanten hinter dem vorhandenen Schalter); Regeln und Schwellen aus Forschung frühestens 1.0.1; Modelle, neue Signale und neue Speicherung frühestens 1.1. Nie als Fehlerkorrektur.',
   abhilfe_planaenderung='0.4 um Release, Startbarkeit und Blocker ergänzen. Jetzt startbar ist nur App-Arbeit: IP-01, IP-02 (Eichung über den Diagnosebericht), IP-13 (Reisen-Szenarien). Alles andere hängt an E-1, E-3, E-9, E-10, E-17. Reihenfolge N0 bis N4 laut Bericht Abschnitt 4.',
   akzeptanzkriterium='Jede Zeile in 0.4 nennt Release, Startbarkeit (jetzt / nach E-x / blockiert) und das App-Tor; kein Paket mit App-Änderung ohne Eintrag in der Aufgabenliste und Zeile in DECISIONS.md.',
   evidenzklasse_abnahme='K0 (Plan), Prüfung durch Abgleich',
   abhaengigkeit='E-17; Fuchs\' Zeitpunkt für den Release-Kandidaten', aufwand_kosten='Planänderung; 0 €', stop_go='CHANGES',
   herkunft_pruefer='GB-05 (P1), GB-06 (P1), GA-25 (P1)', nachpruefung_synthese='an der Quelle bestätigt', bezug_audit='—')

ip(befund_id='IP-04', prioritaet='P1', schweregrad='mittel', bereich='Verantwortlichkeiten',
   titel='Rollen B0 bis B7 umgehen den Aufgabenweg und die Prüfregeln der App',
   planstelle='0.7 B (Z. 80-87), besonders B0 und B5',
   quelle_commit_pfad_zeile=f'{IOS}: CLAUDE.md:112-118, :136-140, :172-175',
   beobachtete_tatsache='In der App kommen Aufträge und Entscheidungen nur von Fuchs am selben Tag in die Aufgabenliste, mit E-Nummer und Zeile in DECISIONS.md; höchstens zwei Stränge. Zweitprüfung durch einen frischen Opus-Agenten auf max, Fable nur für Analyse-, Zähl-, Album- und Kauflogik. Technik-Entscheidungen mit Wirkung auf Daten, Tore oder Kosten bereitet ein Agent auf max vor; der Koordinator übernimmt oder legt Fuchs vor. Der Plan lässt ChatGPT den Auftrag mitfestlegen (B0) und den App-Diff prüfen (B5).',
   hypothese_unsicherheit='Ob Fuchs ChatGPT eine Rolle in der App geben will, ist offen (E-16).',
   auswirkung='Zweite Befehlskette neben dem Aufgabenweg der App; ein ChatGPT-Urteil könnte als Tor missverstanden werden.',
   alternative='ChatGPT führt die Forschungsseite (B1-B3: Referenzen, Forschungspakete, ab dem ersten Modell das Manifest). In die App nur über Fuchs, Aufgabenliste, Koordinator und Strang.',
   abhilfe_planaenderung='B0 heißt „Fuchs: Auftrag (aus einem Forschungspaket)“. B5: Eine ChatGPT-Prüfung des App-Diffs ist beratend und nie ein Tor; maßgeblich bleiben „UI verdict (full)“, die Pflichtprüfungen und die Zweitprüfung nach CLAUDE.md. Das unabhängige Audit prüft lesend an festen Punkten (vor dem GO eines Pakets).',
   akzeptanzkriterium='Jede Zeile in 0.7 B nennt genau eine verantwortliche Rolle; App-Tore unverändert; jede App-Aufgabe hat eine E-Nummer von Fuchs.',
   evidenzklasse_abnahme='K0 (Plan)', abhaengigkeit='E-16', aufwand_kosten='Planänderung; 0 €', stop_go='CHANGES',
   herkunft_pruefer='GB-03 (P0)', nachpruefung_synthese='an der Quelle bestätigt; Priorität auf P1 gesenkt, weil weder Fotos noch Daten betroffen sind und Fuchs den Konflikt mit einer datierten Entscheidung auflösen kann', bezug_audit='—')

ip(befund_id='IP-05', prioritaet='P1', schweregrad='hoch', bereich='Test- und Entwicklungsumgebung, Parität',
   titel='Simulator und CI liefern keine native Vision-Parität; Z. 69 widerspricht Z. 72',
   planstelle='0.3 (Z. 29); 0.5 (4) (Z. 49); 0.7 A (Z. 69, 70, 72)',
   quelle_commit_pfad_zeile=f'{IOS}: App/AlbumistTests/FilmProof/FilmProofTests.swift:136-138 (Lauf 47134733827); Sources/AlbumistCore/Analysis/DemoAnalysis.swift:17-30; .github/workflows/mac-proof.yml:1-25; .github/workflows/ui-stress.yml:3-7, :63-64; docs/PRIVACY.md:233, :239',
   beobachtete_tatsache='Die Vision des iOS-Simulators gibt allen Fotos dieselben Labels und Feature Prints; die Bedienungstests ersetzen Vision durch feste Ergebnisse. Für native Proben gibt es mac-proof.yml (eine Testklasse, nie ein Tor). Der Diagnosebericht ist der vorhandene, vom Nutzer vor dem Senden gesehene Weg für aggregierte Gerätezahlen.',
   hypothese_unsicherheit='Eigene Core-ML-Modelle könnten im Simulator oder auf macOS auf der CPU paritätisch laufen, Apple Vision auf macOS (nicht im iOS-Simulator) echte Ergebnisse liefern; beides ungeprüft. ANE und GPU nur am Gerät.',
   auswirkung='Variante A aus 0.3 (unveränderte Vision) lässt sich ohne Gerät nicht auf Referenzen erzeugen; der Variantenvergleich ist blockiert. Z. 69 verspricht, was ci.yml nicht kann.',
   alternative='(a) Apple Vision: Selbstprüfung am Gerät mit im Code erzeugten oder gebündelten öffentlichen Eingaben, Zahlen im Diagnosebericht; (b) macOS-Vision als Weg für Variante A auf öffentlichen Referenzen (Phase A E-3), zuerst Mac-Kurzbeweis über mac-proof.yml; (c) Core-ML-CPU-Parität per Kurzbeweis, ANE nur am Gerät.',
   abhilfe_planaenderung='Z. 69: „native Framework-Parität“ streichen (ci.yml: Linux-Kern, Build, Simulator-Smoke). Z. 70: UI-Läufe prüfen Abläufe, nie Vision. Neue Zeile mac-proof.yml für Kurzbeweise. 0.3: Variante A erst nach E-3 oder mit Gerätepfad.',
   akzeptanzkriterium='Kurzbeweis (wenige Minuten, Minuten im PR) zeigt auf macOS unterschiedliche, plausible Labels für mindestens zwei verschiedene öffentliche Testbilder; dieselben Eingaben am Gerät liegen im Diagnosebericht innerhalb einer vorab festgelegten Toleranz.',
   evidenzklasse_abnahme='K3 nur für Abläufe; Parität K6',
   abhaengigkeit='E-3, E-10; Fünf-Mac-Grenze', aufwand_kosten='klein (Kurzbeweis), Minuten auf eigenen Macs; 0 €',
   stop_go='Variantenvergleich 0.3: BLOCKED bis E-3 oder Gerätepfad; Tabellenkorrektur: CHANGES',
   herkunft_pruefer='GB-04 (P1), GA-10 (P1), GA-11 (P1)', nachpruefung_synthese='an der Quelle bestätigt; Log von Lauf 47134733827 nicht gelesen', bezug_audit='E-3, B-10')

ip(befund_id='IP-06', prioritaet='P1 (terminiert)', schweregrad='hoch', bereich='Infrastruktur, Kontingente',
   titel='Oracle-Kapazität an der Warteschlange statt am Journal gemessen; die App-Integration braucht kein Oracle',
   planstelle='0.7 A (Z. 65); 0.7 B2 (Z. 82); 0.7 E (Z. 105)',
   quelle_commit_pfad_zeile=f'{RES}: governance/RESUME_CURRENT.md:82 („28/32 slots“); research/provider/oci_trial_master_v1/private_task_runner.py:65, :69 (Journal 128, „journal full“); Delta N-09 (97 Quittungen am Stand c8d1e70)',
   beobachtete_tatsache='„28/32“ sind Plätze der Warteschlange. Die harte Grenze ist das Journal des Runners mit 128 Einträgen; laut Delta sind 97 belegt, es bleiben rund 28 bis 31 Starts. Das Testende ist nach Eigenangabe der 06.01.2027 (nicht an der Primärquelle geprüft).',
   hypothese_unsicherheit='Genauer Journalstand privat, ungeprüft.',
   auswirkung='Planung über die Warteschlange überschätzt die Kapazität; nach dem Testende fällt Oracle ganz weg.',
   alternative='Die App-Integration plant 0 Oracle-Starts; Swift-Logik läuft nur in der App-CI (ci.yml:119, :194-197).',
   abhilfe_planaenderung='Z. 65 und Z. 82: Kapazität als „Journal x/128 und Testende“ angeben; jeder Oracle-Schritt nennt seinen Verbrauch an Starts; kein Integrationsschritt setzt Oracle voraus; nach dem Testende nur vorhandene kostenlose Strecken oder Pause (wie Z. 105).',
   akzeptanzkriterium='Vor jedem neuen Eintrag ist der Journalstand belegt und die Summe der geplanten Starts kleiner als der Rest; kein Integrationspaket mit Oracle als Pflicht.',
   evidenzklasse_abnahme='Quittung des Runners (privat, nur Zahl)', abhaengigkeit='E-4, E-13, N-09', aufwand_kosten='Planänderung; 0 €', stop_go='CHANGES',
   herkunft_pruefer='GB-11 (P1), GA-12 (P1, terminiert)', nachpruefung_synthese='an der Quelle bestätigt', bezug_audit='N-09, N-05, B-04, E-4, E-13')

ip(befund_id='IP-07', prioritaet='P1', schweregrad='mittel', bereich='Produktentscheidungen, Abnahme',
   titel='Das Mandat vom 13.12. kollidiert mit Fuchs\' eigenen Filmentscheidungen und der iPhone-Prüfung; Geltungsbereich ungeklärt',
   planstelle='0.5 (5) (Z. 50)',
   quelle_commit_pfad_zeile=f'{RES}: governance/REVIEWED_SAMPLE_PLAN.md:9, :13. {IOS}: docs/DECISIONS.md:158 (3), (4); docs/TEST_PLAN.md:302-305; CLAUDE.md:7-10; docs/DECISIONS.md (0 Treffer für 11.12. und 13.12.2026)',
   beobachtete_tatsache='Das Mandat schließt neue manuelle Bild- oder Filmprüfung aus und nennt dabei ausdrücklich auch den Eigentümer („Do not assign such review tasks to the owner, Claude, or other human reviewers“); die technische Prüfung des Produktverhaltens am Gerät ohne Sichtung von Korpusbildern oder Filmen bleibt erlaubt. E30-42 lässt Fuchs an Videos entscheiden (3) und Karte gegen Satellit nach Wirkung auf echten iPhones (4); TEST_PLAN lässt Fuchs vor dem Start jeden Punkt am iPhone prüfen. In den App-DECISIONS steht weder das Mandat vom 13.12. noch die Regel vom 11.12.; dort gilt bei Widerspruch die jüngere Entscheidung.',
   hypothese_unsicherheit='Gemeint war vermutlich die Forschung (Korpus, Auditoren); das ist eine Auslegung.',
   auswirkung='Nach der Datumsregel der App würde das jüngere Mandat Filmentscheidungen nach Wirkung und die iPhone-Prüfung verdrängen; die emotionale Wirkung bliebe ohne jede Abnahme.',
   alternative='Geltungsbereich festlegen: gilt für Forschungskorpora und alle KI-Agenten (Audit, Forschung, App-Stränge), nicht für Fuchs\' eigene Produktentscheidungen am eigenen iPhone und die normale Nutzung durch Tester.',
   abhilfe_planaenderung='0.5 (5) nennt den offenen Konflikt und die Entscheidung E-9 (erweitert); danach trägt der Fragen-Strang sie mit Geltungsbereich und Datum in DECISIONS.md ein.',
   akzeptanzkriterium='Datierte Zeile in DECISIONS.md mit Geltungsbereich; 0.5 (5) verweist darauf; Kriterien ohne valide automatische Messung heißen „unbewiesen“ statt eine Ersatzmessung zu erhalten.',
   evidenzklasse_abnahme='Entscheidung von Fuchs', abhaengigkeit='E-9', aufwand_kosten='Entscheidung und Doku-PR; 0 €', stop_go='offen bis E-9',
   herkunft_pruefer='GB-08 (P1), GB-18 (P2)', nachpruefung_synthese='an der Quelle bestätigt', bezug_audit='E-9, B-27, B-28')

ip(befund_id='IP-08', prioritaet='P1', schweregrad='hoch', bereich='Datenschutz und Datenspeicher (Stufe A)',
   titel='Für neue Signalspeicher fehlen die Schutzregeln, die der App-Code schon vorgibt',
   planstelle='0.2 AI-03, AI-05 (Z. 21, 23); 0.5 (3) (Z. 48)',
   quelle_commit_pfad_zeile=f'{IOS}: Sources/AlbumistStore/SafetyBackup.swift:270-280, :311; docs/PRIVACY.md:27-35, :37-49; Sources/AlbumistStore/AlbumistStore.swift:198-205, :596-605, :629-632; Sources/AlbumistCore/Proposals/PreviewPicker.swift:46-66; App/Albumist/Model/AppModel.swift:1279-1287 (laut Prüfer)',
   beobachtete_tatsache='Die Entscheidungskopie decisions.json ist Teil des Geräte-Backups und übernimmt jede settings-Zeile außer analysis., execution., identity. und database.identity; PRIVACY.md verspricht für sie „keine Analyseergebnisse“. results(...) blendet ausgeblendete Fotos aus (inView), resultAssets(...) nicht. Sensible Fotos erkennt PreviewRank.sensitive. Die Datenbank selbst ist vom Backup ausgenommen (laut Prüfer).',
   hypothese_unsicherheit='—',
   auswirkung='Ein Kandidat mit Werten unter einem anderen settings-Schlüssel brächte Analyseergebnisse ins iCloud- oder Computer-Backup und bräche ein wortgleich geprüftes Versprechen; abgeleitete Daten entzogener Fotos wirkten über ungefilterte Lesewege weiter.',
   alternative='—',
   abhilfe_planaenderung='In 0.5 (3) als harte Regeln: (1) Kandidatenwerte nur in analysis_results (eigene Art) oder unter analysis.; Test, dass die Sicherungskopie keinen Kandidatenschlüssel enthält; (2) keine Vektoren oder abgeleiteten Signale für sensible Fotos, Dokumente und ausgeblendete oder entzogene Fotos; (3) jeder Leseweg filtert inView; (4) nichts Neues in Spotlight oder App Intents; (5) AI-03 (heutige Lücke nach Zugriffsänderung, PRIVACY.md:31-32) gehört in den Datenschutz-Strang, nicht in die Integration; (6) Stufe A: PRIVACY.md und PromiseWordingTests im selben PR.',
   akzeptanzkriterium='Linux-Kerntests für (1) bis (3); PromiseWordingTests grün; Zweitprüfung nach CLAUDE.md.',
   evidenzklasse_abnahme='K2', abhaengigkeit='vor dem ersten Adapter; E-1', aufwand_kosten='Planänderung jetzt, Tests mit dem Adapter; 0 €',
   stop_go='CHANGES; Adapter erst danach',
   herkunft_pruefer='GA-15 (P1), GA-16 (P1), GA-03 (P1), GB-19 (P3)', nachpruefung_synthese='an der Quelle bestätigt; AppModel.swift:1279-1287 nicht selbst gelesen', bezug_audit='E-1, B-02')

ip(befund_id='IP-09', prioritaet='P1', schweregrad='hoch', bereich='Architektur, Datenmodell, Robustheit, Skalierung',
   titel='Speicher-, Versions- und Fehlernaht der Analyse anders als angenommen; Absturz- und Stopp-Risiken',
   planstelle='0.2 AI-04, AI-05 (Z. 22-23); 0.3 (Z. 31); 0.5 (3) (Z. 48)',
   quelle_commit_pfad_zeile=f'{IOS}: Sources/AlbumistEngine/AnalysisPipeline.swift:289, :311-313, :1433-1440; Sources/AlbumistStore/AlbumistStore.swift:142, :371-382, :596-605, :1207; Sources/AlbumistStore/Migrations.swift:59-66, :167-170; docs/DATA_MODEL.md:71; Sources/AlbumistCore/Similarity/Similarity.swift:18; .github/workflows/ci.yml:198-203',
   beobachtete_tatsache='(1) Ein Sprung von contentVersion (heute 1) löst die Neuanalyse aller Fotos aus. (2) Bei Bildänderung löscht der Store nur die Arten content, text und labels (fest verdrahtet). (3) Migrationen laufen nur vorwärts; eine neuere Datenbank öffnet die App ohne Prüfung. (4) Fünf Fehler in Folge, die keine AnalysisError sind, beenden den Lauf. (5) Unterschiedliche Vektordimensionen lösen eine precondition aus (Absturz). (6) Ergebnisse liegen als JSON je Art und werden ganz geladen; der Lasttest misst 20.000 und 100.000 Fotos.',
   hypothese_unsicherheit='Speicherbedarf echter Vektoren bei 100.000 Fotos am Gerät ungemessen; weitere Ganz-Lade-Stellen laut Prüfer (AnalysisPipeline.swift:1739, :1950, :2242, :2814) nicht selbst gelesen.',
   auswirkung='Ein Kandidat in der Art content würde alle Fotos neu analysieren; fehlende Invalidierung ließe veraltete Kandidatenwerte nach einer Bearbeitung stehen; ein Schemawechsel hinter dem Schalter macht den Rückweg zu einem älteren Build unsicher; ein Modellfehler stoppte die ganze Analyse statt nur den Kandidaten.',
   alternative='Eigene Art je Kandidat und Version, ohne Sprung von contentVersion, in Invalidierung und Neuaufbau aufgenommen; kein Schemawechsel hinter dem Schalter.',
   abhilfe_planaenderung='AI-05 und 0.5 (3) ergänzen: (1) eigene Art candidate.<id> statt content, kein contentVersion-Sprung; (2) Art in AlbumistStore.swift:142 und in den Neuaufbau aufnehmen; (3) kein Schemawechsel hinter dem Schalter; ist einer nötig, zuerst in eigenem PR die Sperre „Datenbank neuer als App“; (4) Kandidatenfehler nie als Analyzer-Fehler werfen, eigene Zählung im Diagnosebericht; (5) Dimension, Endlichkeit und Norm beim Schreiben prüfen, nie per precondition beim Lesen; (6) Vektoren nur bei belegtem Nutzen, binär und nie ganz geladen; Lasttest 100.000 als Abnahme.',
   akzeptanzkriterium='Linux-Kerntests: Kandidat an und aus ohne Neuanalyse; Bildänderung invalidiert Kandidatenwerte; Kandidatenfehler in sechs Fotos hintereinander stoppen den Lauf nicht; falsche Dimension wird abgewiesen statt abzustürzen; ältere App mit neuerer Datenbank verweigert sauber (falls Schema); LoadTests 100.000 innerhalb der vorhandenen Zeit- und Speichergrenzen.',
   evidenzklasse_abnahme='K2 (Linux-Kern und Lasttest), K6 für Speicher am Gerät',
   abhaengigkeit='vor dem ersten Adapter (frühestens 1.1)', aufwand_kosten='Planänderung jetzt; mittel beim Adapter; 0 €', stop_go='CHANGES',
   herkunft_pruefer='GA-05 (P1), GA-04 (P1), GA-21 (P1), GA-27 (P1), GA-19 (P1)', nachpruefung_synthese='an der Quelle bestätigt (Kernzeilen)', bezug_audit='—')

ip(befund_id='IP-10', prioritaet='P2', schweregrad='mittel', bereich='Übergabevertrag',
   titel='Das Manifest kommt zu früh, ist in der App nicht verankert und lässt App-Felder aus',
   planstelle='0.7 C (Z. 93-95); B3 (Z. 83)',
   quelle_commit_pfad_zeile=f'Plan Z. 93; {RES}: .github/workflows/research-model-smoke.yml:1-26; {IOS}: .github/toolchain.json (Muster), docs/AI_PIPELINE.md:17-18',
   beobachtete_tatsache='Rund 35 Felder für jeden Kandidaten, auch für bloße Schwellenänderungen; die App prüft nichts davon. Das Research-Repo ist öffentlich und ohne LFS.',
   hypothese_unsicherheit='—',
   auswirkung='Aufwand ohne Prüfwirkung, solange es kein Modell gibt; ohne Anker in der App sichert der Hash nichts.',
   alternative='Manifest erst mit dem ersten Modell-Artefakt.',
   abhilfe_planaenderung='Schwellen- und Regeländerungen brauchen nur Forschungspaket und App-PR. Anker in der App: Kopie im App-PR, Schematest auf Linux, Hash-Prüfung beim Bau (Muster toolchain.json). Felder ergänzen: Evidenzklasse und Datenart, Schaltername, Geräteklassen, Mindest-iOS 26, Bündel- und Speicherbudget, Hintergrundtauglichkeit, Eingabe (lokale Vorschau etwa 512 px), gespeicherte Arten. Ablage großer Artefakte mit Ort, SHA-256 und Lizenz; nie private Daten.',
   akzeptanzkriterium='Schematest grün; Hash beim Bau gleich dem Manifest; ohne gültiges Manifest bleibt der Schalter wirkungslos.',
   evidenzklasse_abnahme='K2', abhaengigkeit='erstes Modell (frühestens 1.1)', aufwand_kosten='klein; 0 €', stop_go='DEFERRED bis zum ersten Modell',
   herkunft_pruefer='GA-06 (P1), GA-07 (P1), GA-26 (P2), GB-14 (P2)', nachpruefung_synthese='Bewertung; Priorität auf P2 gesenkt, weil vor 1.1 kein Modell kommt', bezug_audit='—')

ip(befund_id='IP-11', prioritaet='P1', schweregrad='mittel', bereich='Messbare Abnahme',
   titel='Abnahmekriterien ohne Evidenzklasse und ohne die vorhandenen Freigabe-Zahlen und Messfelder; Härtetest falsch eingeordnet',
   planstelle='0.4 Spalte „Nachweis“ (Z. 37-42); 0.3 (Z. 31); 0.5 (4) (Z. 49); 0.7 A ui-stress (Z. 71)',
   quelle_commit_pfad_zeile=f'{IOS}: docs/DECISIONS.md:105 (F1-F13); Sources/AlbumistMap/FilmMeasurement.swift:3-11, :88-95; .github/workflows/ui-stress.yml:3-7, :31-35, :63-64, :241-244; .github/ui-report-only.json (test03); docs/DECISIONS.md:158 (3), (5)-(7); Sources/AlbumistEngine/FactsAssembler.swift:50-53',
   beobachtete_tatsache='Der Härtetest misst im Simulator rund 1,75 Fotos/s und den Speicher des Simulator-Prozesses auf dem Mac; 50.000 Fotos bräuchten dort etwa 8 h, der Lauf misst 45 Minuten Pause und Stabilität. test03 steht am Pin auf „nur melden“. FilmMeasurement liefert schon Bildrate, Landungen, Paare und Spitzenspeicher. Die Freigabe-Zahlen F1 bis F13 sind beschlossen.',
   hypothese_unsicherheit='Ob der test03-Eintrag noch in seiner 7-Tage-Frist liegt, ist ungeprüft. Wie viele echte Messgeräte es gibt, ist unbekannt.',
   auswirkung='Ohne Evidenzklasse wird ein Simulatorwert leicht als Gerätebeleg gelesen; vorhandene Zahlen bleiben ungenutzt; „pro Geräteprofil“ ist mit einem Messgerät unerfüllbar.',
   alternative='Vorhandene Zahlen und Felder nutzen, fehlende ergänzen, Grenzen vorab durch Fuchs.',
   abhilfe_planaenderung='Jedes Kriterium bekommt Evidenzklasse (K2 bis K6), Messweg und Grenze; Grenzen setzt Fuchs vor der ersten Messung (E-10). Vorhandenes nutzen: F6, F7, F8, F9, F11, F12 und die FilmMeasurement-Felder. Ergänzen: Zeit bis zum ersten persönlichen Foto (E30-42 (3)), VoiceOver-Reihenfolge im Film, größte Schrift (5), ruhige und netzlose Fassung (6, 7). ui-stress nur als Beleg für Pause und Stabilität. Messprotokoll am Gerät: Umfang „Jahr“ plus Neuaufbau, Baseline und Kandidat auf demselben Gerät. „Pro Geräteprofil“ ersetzen durch „pro vorhandenem Messgerät; ungemessene Klassen behalten den Originalpfad“.',
   akzeptanzkriterium='Tabelle Kriterium, Evidenzklasse, Messweg, Grenze und Quelle der Grenze (Fuchs, Datum) ist vor der ersten Messung vollständig.',
   evidenzklasse_abnahme='je Kriterium K2 bis K6', abhaengigkeit='E-10', aufwand_kosten='Planänderung; neue Diagnosefelder sind Stufe A (PRIVACY.md im selben PR); 0 €', stop_go='CHANGES',
   herkunft_pruefer='GB-09 (P1), GB-17 (P2), GA-18 (P1), GA-20 (P2), GA-09 (P1)', nachpruefung_synthese='an der Quelle bestätigt', bezug_audit='E-10, B-21')

ip(befund_id='IP-12', prioritaet='P2', schweregrad='mittel', bereich='Infrastruktur und Teststrecken',
   titel='Infrastruktur-Tabelle unvollständig: fünf Macs, Mac-Kurzbeweis, Core-ML-Weg, Research-Smoke, Kaggle und Deepnote',
   planstelle='0.7 A (Z. 65-72); B3 (Z. 83)',
   quelle_commit_pfad_zeile=f'{IOS}: CLAUDE.md Regel 8 (Mac-Kurzbeweis); docs/TESTFLIGHT.md:212, :243-244, :838 (fünf Macs, im Delta gelesen); .github/workflows/mac-proof.yml:1-25; .github/workflows/ci.yml:119, :192-203. {RES}: .github/workflows/research-model-smoke.yml:1-26',
   beobachtete_tatsache='Neue Testarten brauchen zuerst einen Mac-Kurzbeweis über mac-proof.yml; die App-CI teilt sich fünf eigene Macs. Der Research-Smoke ist manuell und kennt nur dinov2 und siglip2. Core-ML-Ausführung und -Prüfung gibt es nur auf den Macs des App-Repos. Kaggle- und Deepnote-Kontingente sind private Angaben. Z. 69 verkürzt den Testbefehl (ohne Watchdog und --parallel).',
   hypothese_unsicherheit='Core-ML-Konvertierung auf Linux möglich (ungeprüft).',
   auswirkung='Ohne diese Zeilen plant der Plan Mac-Zeit und Konvertierung, die es so nicht gibt.',
   alternative='—',
   abhilfe_planaenderung='Zeilen ergänzen: mac-proof.yml für Kurzbeweise mit Minuten im PR; Fünf-Mac-Grenze und Vorrang der App-CI; Core-ML-Prüfung im App-Strang; Smoke nur für die genannten Modelle und keine Abnahme; Kaggle und Deepnote nur mit frischem Kontingentbeleg und nur öffentlichen Daten; kein Swift-Nachbau in Research, Kernpaket am App-Commit lesend nutzen; Befehl in Z. 69 vollständig.',
   akzeptanzkriterium='Jede Umgebung mit Zweck, Grenze, Kosten (0 €), Beleg der Kapazität und verantwortlicher Rolle.',
   evidenzklasse_abnahme='K0 (Plan)', abhaengigkeit='—', aufwand_kosten='Planänderung; 0 €', stop_go='CHANGES',
   herkunft_pruefer='GB-13 (P2), GA-13 (P2), GA-14 (P2), GA-22 (P2), GA-24 (P3)', nachpruefung_synthese='an der Quelle bestätigt', bezug_audit='B-10')

ip(befund_id='IP-13', prioritaet='P1', schweregrad='mittel', bereich='Produkt (Reise-App)',
   titel='Die Reisen-Erkennung, Kern der Reise-App, hat kein eigenes Ziel',
   planstelle='0.1 (Z. 9); 0.4 I1 (Z. 38, T09 nur als Teil)',
   quelle_commit_pfad_zeile=f'{IOS}: docs/DECISIONS.md:135 (E30-17), :141 (E30-23)',
   beobachtete_tatsache='E30-17 macht Albumist zur Reise-App; E30-23 legt Reisen als eigene Alben, Länder als Ordner und Städte-Alben nur bei mehreren Besuchen fest. Im Plan erscheint T09 nur als Teil der Filmintelligenz, die nach IP-02 kein Forschungspaket mehr ist.',
   hypothese_unsicherheit='Kein Beleg für einen Fehler der heutigen Reisen-Erkennung; es geht um eine Lücke im Plan.',
   auswirkung='Der größte Hebel der Reise-App bleibt ohne Ziel und Abnahme.',
   alternative='Paket I1a „Reisen erkennen“.',
   abhilfe_planaenderung='I1a: Szenario-Tests auf Linux (mehrere Länder, Heimatort, Zwischenstopps, Städte bei einem und mehreren Besuchen, Zeitzonen) zuerst als Tests der vorhandenen Logik; Regeländerungen erst mit Befund und frühestens 1.0.1, Stufe A.',
   akzeptanzkriterium='Szenario-Katalog mit erwarteten Reisen; Tests grün oder Befund mit benannter Testlücke.',
   evidenzklasse_abnahme='K2', abhaengigkeit='—', aufwand_kosten='klein (Tests); 0 €', stop_go='startbar (nur Tests, App-Strang)',
   herkunft_pruefer='GB-10 (P1)', nachpruefung_synthese='an der Quelle bestätigt', bezug_audit='—')

ip(befund_id='IP-14', prioritaet='P2', schweregrad='mittel', bereich='Design und UX',
   titel='Design-Abnahme ohne Stufe-B-Ablauf, Zielgeräte und die offenen E30-42-Punkte',
   planstelle='0.1 (Z. 9); 0.5 (5) (Z. 50)',
   quelle_commit_pfad_zeile=f'{IOS}: CLAUDE.md (Prüfen nach Risiko, Stufe B; Zielgeräte und iOS; Maßstab); docs/PRIVACY.md:80-82; Sources/AlbumistMap/FilmMeasurement.swift:92-93; docs/DECISIONS.md:158 (5)-(7); Sources/AlbumistMap/FilmEdition.swift:25-44 und App/Albumist/Model/AppModel.swift:855 (laut Prüfer)',
   beobachtete_tatsache='Bildschirme brauchen einen Entwurf für Fuchs vor dem Bau auf iPhone 18 Pro und iPhone SE (3. Gen.) mit iOS 27.2, Bildschirmfotos hell, dunkel und größte Schrift, VoiceOver-Namen und -Reihenfolge, „Bewegung reduzieren“, „Kontrast erhöhen“. Ein versteckter Test-Schalter für den Film existiert. Mit „Bewegung reduzieren“ fällt der neue Film heute auf die alte ruhige Fassung zurück; E30-42 (6) verlangt eine gleichwertige eigene ruhige Fassung.',
   hypothese_unsicherheit='—',
   auswirkung='„Apple Design Award-Niveau“ bleibt ohne prüfbaren Ablauf; ein zweiter Schalter würde den vorhandenen doppeln.',
   alternative='Den Maßstab der App übernehmen: neben eine Apple-App und die beste Konkurrenz legen, blinde Kritik durch frischen Agenten, Fuchs entscheidet, Tester: „Würdet ihr es spontan jemandem zeigen?“ (vorbehaltlich E-9).',
   abhilfe_planaenderung='0.5 (5) um Stufe B, Zielgeräte und Maßstab ergänzen; den vorhandenen Schalter nutzen, keinen zweiten; „Apple Design Award-Niveau“ als Anspruch, nicht als Abnahme; messbar sind die Kriterien aus IP-11; ruhige Fassung als offenen Punkt des Film-Strangs nennen.',
   akzeptanzkriterium='Für jede neue Ansicht Bildschirmfotos und VoiceOver-Reihenfolge als Test oder Bild im PR; ruhige Fassung als eigener Film mit Test.',
   evidenzklasse_abnahme='K3 (Bildschirmfotos, VoiceOver-Test), K6, Urteil von Fuchs', abhaengigkeit='E-9', aufwand_kosten='Planänderung; 0 €', stop_go='CHANGES',
   herkunft_pruefer='GB-12 (P2), GB-16 (P2), GA-08 (P2)', nachpruefung_synthese='bestätigt; FilmEdition.swift und AppModel.swift:855 nicht selbst gelesen', bezug_audit='—')

ip(befund_id='IP-15', prioritaet='P2', schweregrad='mittel', bereich='KI-Integration, Umfang',
   titel='Jedes eigene Modell ändert ein dokumentiertes Versprechen; I3 und I4 neu gewichten',
   planstelle='0.3 (Varianten C und D, Reranking); 0.4 I2 bis I4 (Z. 39-41)',
   quelle_commit_pfad_zeile=f'{IOS}: docs/AI_PIPELINE.md:4, :14, :17-18; docs/ROADMAP.md:14; docs/IMPROVEMENTS.md:409; Sources/AlbumistEngine/AnalysisPipeline.swift:1192; App/Albumist/Platform/VisionAnalyzer.swift:346-353',
   beobachtete_tatsache='AI_PIPELINE verspricht „ausschließlich Apples Vision-Framework“ und „kein eigenes Modell, kein Training, kein Netzwerkzugriff“. ROADMAP plant „Belege verstehen“ für 1.1. Die App fordert einen Feature Print an, berechnet aber keinen (kein Erzeuger in App oder Sources); IMPROVEMENTS.md:409 setzt ihn voraus.',
   hypothese_unsicherheit='—',
   auswirkung='Varianten C und D und semantisches Reranking brauchen eine neue Rechnung und Speicherung (neuer Datenweg, Stufe A, große Änderung) und ein geändertes Versprechen samt Lizenzseite.',
   alternative='I3 um „Belege verstehen“ erweitern, I4 zurückstellen.',
   abhilfe_planaenderung='0.3: Für C und D ausdrücklich Änderung von AI_PIPELINE, Lizenzseite und Datenschutztexten im selben PR und Tor „kein Netz, kein Nachladen“. 0.4: I3 um „Belege verstehen“ (ROADMAP 1.1) erweitern; I4 zurückstellen; Embeddings nur nach IP-08 und IP-09.',
   akzeptanzkriterium='Vorhandene Netzwerkprüfung (kein eigener Netzwerkcode, PRIVACY.md:238) bleibt grün; PromiseWordingTests grün; Lizenzseite nennt Modell und Lizenz.',
   evidenzklasse_abnahme='K2', abhaengigkeit='Umfang 1.1 durch Fuchs; E-1', aufwand_kosten='Planänderung; 0 €', stop_go='DEFERRED (1.1)',
   herkunft_pruefer='GA-17 (P2), GB-15 (P2)', nachpruefung_synthese='an der Quelle bestätigt', bezug_audit='E-1, E-2')

ip(befund_id='IP-16', prioritaet='P3', schweregrad='niedrig', bereich='Redaktion',
   titel='Redaktionelle Korrekturen',
   planstelle='Abschnitte 1-7 (Z. 121-188); 0.2 AI-05 (Z. 23); 0.7 A (Z. 69); Forschungsfragen F1/F2',
   quelle_commit_pfad_zeile=f'{IOS}: docs/DATA_MODEL.md (71 Zeilen); .github/workflows/ci.yml:194-197; docs/DECISIONS.md:105 (F1-F13); docs/IMPROVEMENTS.md:409',
   beobachtete_tatsache='Die historischen Abschnitte 1 bis 7 beschreiben einen Stand vor #119/#120; der Link DATA_MODEL.md#L52-L79 zeigt über das Dateiende; Z. 69 verkürzt den Testbefehl; „F1/F2“ heißen in der App Freigabe-Zahlen und im Audit Forschungsfragen.',
   hypothese_unsicherheit='—', auswirkung='Verwechslungsgefahr beim Lesen; keine Wirkung auf Produkt oder Daten.', alternative='—',
   abhilfe_planaenderung='Abschnitte 1-7 nach governance/history/ verschieben oder als überholt kennzeichnen; Link auf #L52-L71; Befehl vollständig; Forschungsfragen in FF1 bis FF5 umbenennen; IMPROVEMENTS.md:409 im App-Repo über Fuchs per Doku-PR korrigieren.',
   akzeptanzkriterium='Links zeigen auf vorhandene Zeilen; keine doppelte Bedeutung von F1/F2.', evidenzklasse_abnahme='—', abhaengigkeit='—', aufwand_kosten='klein; 0 €', stop_go='CHANGES (redaktionell)',
   herkunft_pruefer='GB-20 (P3), GB-21 (P3), GA-24 (P3), Nebenbefund zu GB-15', nachpruefung_synthese='an der Quelle bestätigt', bezug_audit='—')

ip(befund_id='IP-17', prioritaet='P2', schweregrad='mittel', bereich='App-Stand (Nebenbefund, kein Planfehler)',
   titel='Fällt die Ästhetik-Anfrage aus, gilt ein Foto als gewöhnlich; die von AI-04 geforderten Signalzustände fehlen schon heute',
   planstelle='0.2 AI-04 (Z. 22), bestätigt',
   quelle_commit_pfad_zeile=f'{IOS}: App/Albumist/Platform/VisionAnalyzer.swift:346-353; Sources/AlbumistCore/Analysis/AnalysisContracts.swift:260-268, :317-320; Sources/AlbumistEngine/FactsAssembler.swift:125-127; Sources/AlbumistCore/Proposals/PreviewPicker.swift:58-65',
   beobachtete_tatsache='Das Utility-Signal kommt aus der optionalen Ästhetik-Anfrage (try?). Schlägt sie fehl, ist isUtility nil; ohne Dokument-Label gilt das Foto als analysiert und nicht als Dokument, also als .photo und damit als bevorzugtes Filmfoto. AnalysisContracts nennt fehlenden Grafikzugriff im Hintergrund als möglichen Systemfehler. Labels werden nur angefordert, solange „Themen“ oder „Dokumente“ an ist.',
   hypothese_unsicherheit='Wie oft die Ästhetik-Anfrage am Gerät ausfällt (etwa im Hintergrund), ist ungemessen.',
   auswirkung='Ein abfotografiertes Papier kann trotz Analyse im Film erscheinen; dieselbe Lücke, die A70 für nicht analysierte Fotos schließen will.',
   alternative='Fehlendes Utility-Signal als eigenen Zustand behandeln und mit der A70-Vorprüfung nachholen.',
   abhilfe_planaenderung='Für den App-Strang (Auftrag nur über Fuchs): Linux-Kerntest „Utility unbekannt“; fehlendes Utility-Signal wie .unknown behandeln und mit der Vorprüfung aus IP-01 nachholen; Ausfallquote im Diagnosebericht zählen. Für den Plan: AI-04 mit diesem Beleg in I0 führen.',
   akzeptanzkriterium='Kerntest grün; Diagnosebericht zeigt die Ausfallquote; Zweitprüfung frischer Opus-Agent auf max.',
   evidenzklasse_abnahme='K2, K6 (Ausfallquote)', abhaengigkeit='IP-01 (gleiche Vorprüfung)', aufwand_kosten='klein; 0 €', stop_go='startbar im App-Strang nach Auftrag von Fuchs',
   herkunft_pruefer='GA-02 (P1)', nachpruefung_synthese='an der Quelle bestätigt; als App-Befund P2, weil die Häufigkeit ungemessen ist', bezug_audit='—')

# Zuordnung der Prüferbefunde
Z = []
def z(pid, prio, ipid, urteil, grund, nach='ja'):
    Z.append({'pruefer_id': pid, 'pruefer': 'Fable 5.2 max (Architektur)' if pid.startswith('GA') else 'Opus 5.5 max (Produkt)',
              'prioritaet_pruefer': prio, 'befund_synthese': ipid,
              'prioritaet_synthese': next((r['prioritaet'] for r in R if r['befund_id'] == ipid), '—'),
              'urteil': urteil, 'begruendung': grund, 'an_quelle_nachgeprueft': nach})
for pid, prio, ipid, u, g, n in [
 ('GB-01','P0','IP-02','übernommen','gebaute Filmregeln an der Quelle bestätigt','ja (Commits #119/#120 nein)'),
 ('GB-02','P0','IP-01','übernommen','E30-42 Punkte 3, 7, 11 und A70 bestätigt','ja'),
 ('GB-03','P0','IP-04','übernommen, Priorität P1','keine Wirkung auf Fotos oder Daten; Fuchs kann mit datierter Entscheidung auflösen','ja'),
 ('GB-04','P1','IP-05','zusammengeführt','mit GA-10 und GA-11','ja'),
 ('GB-05','P1','IP-03','zusammengeführt','mit GB-06 und GA-25','ja'),
 ('GB-06','P1','IP-03','zusammengeführt','Kandidaten-Stopp bestätigt','ja'),
 ('GB-07','P1','IP-02','zusammengeführt','Pilot gehört zur Neuausrichtung von I1','ja'),
 ('GB-08','P1','IP-07','übernommen','Mandatstext nennt ausdrücklich auch den Eigentümer','ja'),
 ('GB-09','P1','IP-11','zusammengeführt','mit GB-17, GA-18, GA-20, GA-09','ja'),
 ('GB-10','P1','IP-13','übernommen','Lücke im Plan, kein Fehlerbeleg','ja'),
 ('GB-11','P1','IP-06','zusammengeführt','mit GA-12; Journal und Warteschlange an der Quelle getrennt','ja'),
 ('GB-12','P2','IP-14','zusammengeführt','Stufe B laut CLAUDE.md','ja'),
 ('GB-13','P2','IP-12','zusammengeführt','fünf Macs im Delta gelesen','ja'),
 ('GB-14','P2','IP-10','zusammengeführt','mit GA-06, GA-07, GA-26','Bewertung'),
 ('GB-15','P2','IP-15','übernommen; Nebenbefund Feature Print in IP-15 und IP-16','Feature Print ohne Erzeuger bestätigt','ja'),
 ('GB-16','P2','IP-14','zusammengeführt','Rückfall auf alte ruhige Fassung bestätigt','ja'),
 ('GB-17','P2','IP-11','zusammengeführt','Evidenzklassen K0 bis K7 aus Phase A','Bewertung'),
 ('GB-18','P2','IP-07','zusammengeführt','0 Treffer für 11.12./13.12. in DECISIONS.md bestätigt','ja'),
 ('GB-19','P3','IP-08','zusammengeführt','AI-03 in den Datenschutz-Strang','ja'),
 ('GB-20','P3','IP-16','übernommen','—','ja'),
 ('GB-21','P3','IP-16','übernommen','—','ja'),
 ('GB-22','bestätigt','—','übernommen in Bericht Abschnitt 8','Leitplanken des Plans','teilweise'),
 ('GA-01','P1','IP-01','übernommen, Priorität P0 für die Planänderung','die P0-Abhilfe des Plans selbst ist falsch','ja'),
 ('GA-02','P1','IP-17','übernommen als App-Befund P2','Mechanismus bestätigt, Häufigkeit ungemessen','ja'),
 ('GA-03','P1','IP-08','zusammengeführt','resultAssets ohne inView bestätigt','ja'),
 ('GA-04','P1','IP-09','zusammengeführt','Invalidierung und precondition bestätigt','ja'),
 ('GA-05','P1','IP-09','zusammengeführt','contentVersion bestätigt','ja'),
 ('GA-06','P1','IP-10','übernommen, Priorität P2','vor 1.1 kein Modell','Bewertung'),
 ('GA-07','P1','IP-10','übernommen, Priorität P2','vor 1.1 kein Modell','Bewertung'),
 ('GA-08','P2','IP-14','zusammengeführt','FilmEdition.swift nicht selbst gelesen','nein'),
 ('GA-09','P1','IP-11','zusammengeführt','Gerätebestand unbekannt (E-10)','Bewertung'),
 ('GA-10','P1','IP-05','zusammengeführt','mac-proof.yml bestätigt','ja'),
 ('GA-11','P1','IP-05','zusammengeführt','Diagnoseweg bestätigt','ja'),
 ('GA-12','P1 (terminiert)','IP-06','zusammengeführt','Journal 128 bestätigt','ja'),
 ('GA-13','P2','IP-12','zusammengeführt','Smoke manuell, dinov2/siglip2 bestätigt','ja'),
 ('GA-14','P2','IP-12','zusammengeführt','Konvertierung auf Linux als Hypothese ergänzt','Bewertung'),
 ('GA-15','P1','IP-08','übernommen','keptValues bestätigt','ja'),
 ('GA-16','P1','IP-08','übernommen','—','ja'),
 ('GA-17','P2','IP-15','übernommen','AI_PIPELINE.md:4, :14 bestätigt','ja'),
 ('GA-18','P1','IP-11','zusammengeführt','1,75 Fotos/s, Mac-Speicher, test03 bestätigt','ja'),
 ('GA-19','P1','IP-09','zusammengeführt','weitere Ladestellen nicht selbst gelesen','teilweise'),
 ('GA-20','P2','IP-11','zusammengeführt','Umfang Jahr bestätigt','teilweise'),
 ('GA-21','P1','IP-09','übernommen','keine Prüfung auf neuere Datenbank bestätigt','ja'),
 ('GA-22','P2','IP-12','zusammengeführt','—','Bewertung'),
 ('GA-23','P2','IP-02','zusammengeführt, Priorität P0','Teil der Neuausrichtung von I1','ja'),
 ('GA-24','P3','IP-16','zusammengeführt','—','teilweise'),
 ('GA-25','P1','IP-03','übernommen','testflight.yml nur main bestätigt','ja'),
 ('GA-26','P2','IP-10','zusammengeführt','—','Bewertung'),
 ('GA-27','P1','IP-09','übernommen','Fehlergrenze fünf bestätigt','ja')]:
    z(pid, prio, ipid, u, g, n)

out = sys.argv[1]
with open(os.path.join(out, '33_befundregister_integrationsplan.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=F); w.writeheader(); w.writerows(R)
with open(os.path.join(out, '33_befundregister_integrationsplan.json'), 'w', encoding='utf-8') as fh:
    json.dump({'stand': {'plan': 'Research 04ad56ada0549ba70ca8b2e43c29b5b92bb9cd8c, Blob b3d4d09b929c60fa2eabbd832edad8593046dd43',
                         'app': 'iOS cca53fa7dd995fa752735da4bbf5031a0b49564a'}, 'befunde': R}, fh, ensure_ascii=False, indent=1)
with open(os.path.join(out, '34_zuordnung_pruefer.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(Z[0].keys())); w.writeheader(); w.writerows(Z)
import collections
print(len(R), 'Befunde', dict(collections.Counter(r['prioritaet'].split(' ')[0] for r in R)), dict(collections.Counter(r['schweregrad'] for r in R)))
print(len(Z), 'Zuordnungen;', 'GA', sum(1 for x in Z if x['pruefer_id'].startswith('GA')), 'GB', sum(1 for x in Z if x['pruefer_id'].startswith('GB')))
