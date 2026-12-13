# Gegenprüfung App-Integrationsplan: Produkt, Entscheidungen, Design/UX, Reihenfolge, Abnahme, Kontingente

| Rahmen | Inhalt |
|---|---|
| Prüfer | Claude Opus 5.5 (`claude-opus-5-5`), Unter-Agent, nur lesend; Denkstufe laut Auftrag max (vom Aufrufer gesetzt, von mir nicht prüfbar) |
| Beginn / Ende (UTC) | 2026-12-13T20:32:52Z / siehe Schluss |
| Prüfgegenstand | `governance/APP_INTEGRATION_MASTERPLAN.md` @ Albumist-Research `04ad56ada0549ba70ca8b2e43c29b5b92bb9cd8c` (Blob `b3d4d09b929c60fa2eabbd832edad8593046dd43`); Zeilen „Z.“ = lokale Kopie `00_plan_04ad56a_kopie.md` (188 Zeilen). Verbindlich Revision 2/3 (Z. 3–117), historisch Z. 121–188 |
| Quellen | iOS `cca53fa7dd995fa752735da4bbf5031a0b49564a` (= main; alle App-Belege ohne Commit-Angabe beziehen sich auf diesen Stand); Research `04ad56a` per `git show`; frühere Befunde B-01–B-30, N-01–N-09, Evidenzklassen K0–K7, Entscheidungen E-1–E-14 (`audit-phase-a/`, `audit-delta-1/`), nicht neu erhoben |
| Grenzen | keine Medien geöffnet (auch nicht die CC0-Fotos unter `App/AlbumistTests/FilmProof/`), keine Läufe, GitHub-API nur GET (offene PRs); die parallele Datei `31_*` des zweiten Prüfers bewusst nicht gelesen |
| Nicht mein Bereich | Code-Architektur, Schema/Migration, native Parität im Detail, Datenschutz- und Sicherheitstechnik, Infrastruktur-Sicherheit, Leistung/Skalierung; nur genannt, wo kritisch |

Kurzbegriffe: **Strang** = App-Arbeitsstrang nach `CLAUDE.md`; **Fragen-Strang** = App-Strang für Entscheidungsvorlagen (Denkstufe max);
**F1–F13** = Freigabe-Zahlen der App (`docs/DECISIONS.md:105`), nicht die Forschungsfragen F1/F2 der Phase A (dazu GB-21).

---

## Prüfpunkte 1 und 2: Produktentscheidungen, gebaute Lösungen, Reihenfolge, Abhängigkeiten, Rollen

### GB-01 · P0 · Fehler (Doppelarbeit) und Widerspruch — I1 und Pilot planen nach, was seit #119/#120 im Film steckt
- **Stelle:** 0.2 AI-01 (Z. 19), 0.4 I1 (Z. 38), 0.7 B4 (Z. 84), 0.7 D (Z. 97–101); historische Basis `eea90c8` (Z. 123).
- **Beleg:** `git log --oneline eea90c8..cca53fa` → 5 Commits, darunter `21f0d3f` „Reisefilm: nie Bildschirmfotos oder Dokumente im Film (A70) (#119)“
  und `ebec0db` „Reisefilm: neuer Film hinter einem versteckten Schalter (A108) (#120)“. Gebaut und mit Linux-Tests belegt:
  `Sources/AlbumistMap/FilmDirection.swift:4-25` (keine 14er-Grenze, Haupt-/Nebenorte, Höhepunkt nach Fotos, Favoriten,
  Schönheit und Vielfalt, Zwei-Foto-Regel), `:101-105`; `PhotoPair.swift:221-259` („wirklich anders“: ≥ 10 min Abstand und
  ≤ 1/3 gemeinsame Begriffe, höchstens 5 Hauptorte); `TripPhotos.swift:12-24, 87-89, 112-126` (A70-Reihenfolge, Favoriten,
  Schönheit, Zeitreihenfolge); `Tests/AlbumistMapTests/TripFilmTests.swift:285-326`; `FilmDirectionTests.swift` (10 Tests).
  `docs/DECISIONS.md:158` (E30-42) Punkt 1: „Die schon gebauten und getesteten Verbesserungen kommen in den Film und werden beim
  Einbau noch einmal voll geprüft“; ebd.: „Größere gestalterische Änderungen bleiben bis zu Fuchs' ausdrücklicher Freigabe in der
  Demo“. Offener Entwurfs-PR #121 (Bau-Strecke) belegt bereits einen Strang (`gh api …/pulls?state=open`).
- **Tatsache.**
- **Auswirkung:** Ein eigenes Paket I1 würde Auswahl, Vielfalt, Favoriten, Haupt-/Nebenorte und Reihenfolge ein zweites Mal
  entwerfen, in Dateien, die der Film-Strang (A108) gerade besitzt: Konflikte, doppelte Zweitprüfungen, Mac-Läufe; die
  Plan-Aussage „nichts nachbauen“ (Z. 19) wird von Z. 38 selbst unterlaufen.
- **Korrektur am Plan (Wortlaut für Z. 38):** „I1 Reise- und Filmintelligenz ist kein eigenes Paket, sondern drei Einträge für
  den bestehenden Film-Strang (A108) über die Aufgabenliste des Koordinators: (a) Restlücke A70 (AI-02 neu, GB-02); (b) Kalibrierung
  der ausdrücklich ungemessenen Film-Konstanten (`PhotoPair.mostShared` ‚Untested on real trips', `FilmDirection.varietyFull` ‚an
  assumption', Mindestfotos je Tag in `FilmFacts.swift:27` ‚an assumption', `FilmPreload.swift:165` ‚estimated') nur aus aggregierten
  Zählwerten des Diagnoseberichts vom iPhone; (c) Entscheidungshilfe für E30-42 Punkt 4 (gezeichnete Karte oder Satellit) aus
  Speicher, Wärme, Flüssigkeit und Ladezeit (`FilmMeasurement`). Auswahl, Vielfalt, Favoriten, Höhepunkt, Haupt-/Nebenorte und
  Reihenfolge sind gebaut (#119, #120) und werden nicht neu entworfen.“
- **Abnahmekriterium:** (b) Zielspanne vorab: Fables Test „Paar an 30 bis 60 % der Stopps über zehn echte Reisen“
  (`PhotoPair.swift:224-226`), gemessen über `FilmMeasurement.pairs`/`stops` auf Fuchs' iPhone; allgemein: keine Änderung unter
  `Sources/AlbumistMap/` außerhalb eines PRs des Film-Strangs, jeder PR nennt die E30-42-Ziffer.
- **Offen / Eigentümer:** Freigabe des neuen Films durch Fuchs; E-9 (ob aggregierte Zählwerte der eigenen Mediathek erlaubt sind;
  sie sind keine Sichtprüfung).

### GB-02 · P0 · Widerspruch und teils unnötig — AI-02-Abhilfe kehrt eine Eigentümerabwägung um; der Rest ist gebaut
- **Stelle:** 0.2 AI-02 (Z. 20), I0 (Z. 37), Pilot (Z. 99).
- **Beleg:** `docs/KNOWN_LIMITATIONS.md:191-194`: ungesehene Fotos kommen nach den angesehenen, „damit eine frisch gefundene Reise
  Fotos hat (A70)“; „Ziel: solche Fotos vor dem Film gezielt auf dem iPhone prüfen (Fuchs 4.12.2026, E30-42, ‚möglichst')“.
  `TripPhotos.swift:19-23, 87-89` (`filmRanks = [.photo, .unknown]`). `TripFilmTests.swift:285-326` zitiert E30-42 („Noch nicht
  analysierte Fotos möglichst gezielt lokal auf Eignung prüfen“) und prüft schon: Favorit-Screenshot ändert nichts, Dokumente und
  sensible Dokumente nie, Stopp ohne geeignetes Foto zeigt kein Foto. `DECISIONS.md:158` Punkt 7 („nie lange Wartezeiten, graue
  Karten oder leere Fotoplätze“), Punkt 11 („Videoexport kommen später“). `App/Albumist/Map/World/Film/FilmPictures.swift:12`
  (nur Fotos, die auf dem iPhone liegen, kein Download). `Sources/AlbumistCore/Domain/AssetFacts.swift:33-38` und
  `FactsAssembler.swift:127` („unbekannt“ = noch nicht analysiert oder Lesefehler; nie das Foto des geteilten Atlas-Bildes).
- **Tatsache** (Code, Doku); **Hypothese:** wie oft der Fall vorkommt (Film während der ersten Analyse, Lesefehler), ist ungemessen.
- **Auswirkung:** „unbekannt/fehlgeschlagen nicht als sicher behandeln … Station/Foto auslassen“ würde ohne Eigentümerentscheidung
  A70 umdrehen und leere Fotoplätze erzeugen (Verstoß gegen E30-42 Punkt 7). „Favoriten überstimmen kein Veto“ und der Schutz beim
  Teilen sind gebaut und getestet; „unmittelbar vor Teilen“ trifft den Film in 1.0 nicht (kein Export). Als „P0“ würde der Plan
  ausgerechnet die bewusst offene Abwägung zuerst und falsch entscheiden.
- **Korrektur am Plan (Wortlaut für AI-02):** „AI-02 (P1, App-Aufgabe ohne Forschung): Restlücke A70. Ungesehene Film-Kandidaten
  (`PreviewRank.unknown`) werden vor dem Zeigen gezielt lokal geprüft, mit dem vorhandenen Analysepfad (lokale Vorschau wie
  `VisionAnalyzer`, ohne Netz, Ergebnis nur im Speicher, oder als Vorziehen der Reise-Fotos im bestehenden `AnalysisPipeline`; kein
  zweiter Scheduler). Was bei Zeitüberschreitung oder Lesefehler gilt (zeigen wie heute, nächstes geprüftes Foto oder kein Foto),
  entscheidet Fuchs, weil A70 ‚möglichst' und E30-42 Punkt 7 ‚nie leere Fotoplätze' gegeneinander stehen. Favoriten-Veto und
  Teilen sind gebaut und getestet; in 1.0 gibt es keinen Film-Export.“
- **Abnahmekriterium:** Linux-Kerntest rot → grün: ein ungesehenes Foto, das die Prüfung als Dokument oder Bildschirmfoto erkennt,
  erscheint nie im Film; Fälle Lesefehler, eingeschränkter Zugriff, nur in iCloud, Pause, Zeitbudget überschritten, jeweils mit dem
  von Fuchs gewählten Verhalten. Auf dem iPhone (SE 3. Gen. und 18 Pro, iOS 27.2): `FilmMeasurement.titleCard`, `warmUp`, `waited`
  innerhalb der vorab von Fuchs gesetzten Grenze. Stufe A (Analyse): Zweitprüfung durch frischen Opus-Agenten auf max; Fable
  nicht nötig, weil sich keine Album-, Zähl- oder Kauflogik ändert (`CLAUDE.md:144-147`).
- **Offen / Eigentümer:** Rückfallverhalten; Zeitbudget je Foto erst messen (`CLAUDE.md:88`, „Erst messen“).

### GB-03 · P0 · Widerspruch — Rollen B0–B7 umgehen die verbindlichen App-Regeln
- **Stelle:** 0.7 B (Z. 80–87, 89), 0.5 Punkt 6 (Z. 51), 0.8 (Z. 117).
- **Beleg:** `CLAUDE.md:112-118` (Aufträge und Entscheidungen von Fuchs in die Aufgabenliste und per Doku-PR in DECISIONS.md;
  höchstens zwei Stränge; der Koordinator zählt vor jedem neuen Strang), `:136-158` (Zweitprüfung nur, wo später nichts mehr prüft;
  eine Runde; Fable nur bei Analyse-, Zähl-, Album- oder Kauflogik, sonst frischer Opus-Agent auf max), `:172-175` (Technik-
  Entscheidungen mit Wirkung auf Daten, Tore oder Kosten bereitet ein Agent auf max vor; der Koordinator übernimmt oder legt sie
  Fuchs vor), `:75-87` (Entwurfs-PR, „Nicht auf das Go eines anderen Strangs warten“, Merge nach grünen Toren), `:40`.
- **Tatsache.**
- **Auswirkung:** B0 („ChatGPT + Claude: Auftrag“) und B5 („ChatGPT prüft Diff … unabhängig“) schaffen einen zweiten Auftrags- und
  Prüfweg neben Koordinator und Zweitprüfung; ein ChatGPT-Urteil wäre ein nicht vorgesehenes Tor, kostet Limit und kann der
  vorgeschriebenen Zweitprüfung widersprechen. „Original-Claude“ ist keine Rolle der App (es gibt Koordinator, Stränge,
  Fragen-Strang, Zweitprüfer).
- **Korrektur am Plan (Wortlaut, neuer Absatz vor 0.7 B):** „Rollen: ChatGPT verantwortet nur die Forschungsseite (B1–B3:
  Forschungspaket, wissenschaftliche Grenzen, Bericht). In die App gelangt ein Ergebnis nur als Eintrag in der Aufgabenliste mit
  E- oder A-Nummer über den App-Koordinator; Technik-Entscheidungen mit Wirkung auf Daten, Tore oder Kosten bereitet der
  Fragen-Strang auf max vor, Fuchs entscheidet. Umsetzung, Tests, Zweitprüfung und Merge folgen nur `CLAUDE.md` (Strang mit
  Entwurfs-PR, ‚UI verdict (full)', Zweitprüfung durch Fable oder frischen Opus-Agenten auf max, eine Runde). Eine ChatGPT-Prüfung
  des App-Diffs ist kein Tor und entfällt; ChatGPT prüft Forschungspaket und Paritätsbelege, nicht den App-Code. ‚Original-Claude'
  heißt: App-Koordinator und der von ihm beauftragte Strang.“
- **Abnahmekriterium:** Jeder App-PR mit Forschungsbezug nennt Aufgabennummer, Risiko-Stufe, Prüfer und Runden nach `CLAUDE.md`;
  kein PR wartet auf eine ChatGPT-Freigabe; gleichzeitig arbeitende App-Stränge ≤ 2.
- **Offen / Eigentümer:** Fuchs bestätigt die Rollen; eine datierte Zeile in `docs/DECISIONS.md` (Doku-PR des Fragen-Strangs).

### GB-04 · P1 · Fehler — Der Simulator liefert keine Vision-Parität; der Variantenvergleich 0.3 hat keinen Arm A
- **Stelle:** 0.7 A Zeile `ci.yml` (Z. 69: „native Framework-Parität auf freigegebenen Fixtures“), 0.3 (Z. 29), 0.7 C (Z. 95), I3 (Z. 40).
- **Beleg:** `App/AlbumistTests/FilmProof/FilmProofTests.swift:137-138`: „the simulator's Vision gives every photo the same labels and
  feature print (probe `testPhotoLooks`, run 47134733827), so the rule (`PhotoPair.choose`) can only decide on the iPhone“;
  `FilmProofTests+Probes.swift:12-16`; UI-Läufe ersetzen Vision durch feste Ergebnisse (`Sources/AlbumistCore/Analysis/
  DemoAnalysis.swift:17-30`); `docs/TEST_PLAN.md:286` (Simulator kennt nur die 1303 Bezeichner). Phase A B-10, E-3.
- **Tatsache** (im App-Repo mit Lauf-ID dokumentiert; das Lauf-Log habe ich nicht gelesen).
- **Auswirkung:** Eine „Parität“ aus CI oder Simulator wäre ein Scheinbeleg. Keine Zeile in 0.7 A erzeugt Vision-Ausgaben auf
  Forschungsreferenzen; ohne Arm A (unveränderte Vision) ist A gegen B/C/D nicht vergleichbar.
- **Korrektur am Plan (Wortlaut für Z. 69 und 0.3):** „Im iOS-Simulator gibt es keine Vision- oder Core-ML-Ausgabeparität (Mac-Beweis
  47134733827); CI- und UI-Läufe prüfen dort Ablauf und Logik, nicht Modellausgaben. Arm A braucht Vision-Ausgaben auf einer
  Apple-Laufzeit: macOS-Host als gekennzeichneter Stellvertreter (Entscheidung E-3; kurz, einzeln, außerhalb voller App-Läufe) und
  endgültig das iPhone. Bis E-3 entschieden ist, ist der Vergleich nach 0.3 BLOCKED.“
- **Abnahmekriterium:** Kein Bericht und kein Manifest nennt eine Paritätszahl aus dem Simulator; jede Vision-Zahl nennt Laufzeit
  (iPhone oder macOS-Host), OS-Build und Vision-Revision (B-30).
- **Offen / Eigentümer:** E-3.

### GB-05 · P1 · Lücke — Startbarkeit fehlt; die Abhängigkeiten auf Eigentümerentscheidungen stehen nicht an den Paketen
- **Stelle:** 0.4 (Z. 33–42), 0.7 D/E (Z. 99–105; Voraussetzungen nur pauschal).
- **Beleg:** B-01 (0 validiert), B-02/E-1 (kein Datenschutzweg für natürliche Fotos), B-10/E-3 (keine Apple-Laufzeit), B-27/E-9
  (Validierungsweg T05/T13), B-21/E-10 (Gerätegrenzen); GB-04; `docs/ROADMAP.md:7,12` („fertig (nur Simulator geprüft)“) und
  `:24-26` („Zuverlässigkeit vor Funktionsmenge: Erst müssen Analyse, Vorschläge und Rückgängig auf echten Geräten stabil laufen“).
- **Tatsache** (Abhängigkeiten); **Bewertung** (Reihenfolge).
- **Auswirkung:** I1-Forschung (Referenzqualität) und I2 (per-Label-Nachweise) sind ohne E-1/E-3/E-9 nicht startbar; der Plan
  verteilt trotzdem Rechenzeit darauf. Startbar ohne Referenzen und Datenschutzweg sind nur App-Arbeiten.
- **Korrektur am Plan (Wortlaut, Tabelle 0.4 erhält zwei Spalten „startbar jetzt?“ und „blockiert durch“, Reihenfolge):**
  „N0 (jetzt, nur App, 0 EUR mit vorhandenen Geräten): Gerätebasis des heutigen und des neuen Films sowie der Analyse (F7–F9) mit dem
  Diagnosebericht; Restlücke A70 nach Fuchs' Entscheidung; Reisen-Szenarien als Linux-Kerntests (GB-10). N1 (Eigentümer): E-1, E-3,
  E-9 mit der Abgrenzung aus GB-08, E-10, Release-Zuordnung (GB-06). N2 (Forschung, erst nach E-1 und E-3): Schwellen-Kalibrierung
  T02/T11 mit Vision auf Apple-Laufzeit, Ergebnis nur ein Schwellenvorschlag. N3: Übernahme als App-Änderung (Stufe A, Fable für den
  geänderten Teil). N4 (frühestens 1.1): Modellvarianten C/D.“
- **Abnahmekriterium:** Jede Zeile in 0.4 nennt Startbarkeit und blockierende Entscheidung; kein Forschungsstart, dessen Ergebnis
  wegen einer offenen Entscheidung nicht in die App kann.
- **Offen / Eigentümer:** E-1, E-3, E-9, E-10.

### GB-06 · P1 · Lücke — Keine Release-Zuordnung je Paket; Folgen des Kandidaten-Stopps fehlen
- **Stelle:** 0.1 (Z. 11), 0.4 (Z. 33–42).
- **Beleg:** `docs/TESTFLIGHT.md:1756-1772`: nach dem Release-Kandidaten nur Fehlerkorrekturen; eine Änderung an „Analyse, Zählung,
  Alben anlegen oder rückgängig, Kauf, Hintergrundarbeit, Datenspeicher“ startet zusätzlich F6 (14 Tage ohne Absturz), F7 (7 Tage
  ohne Hänger am iPhone) und F12 (14 Tage ohne Meldung) neu; `CLAUDE.md:55-57`; `DECISIONS.md:105` (F1–F13); `CLAUDE.md:144-147`.
- **Tatsache.**
- **Auswirkung:** Eine Schwellen- oder Auswahländerung nah am Kandidaten verlängert die Freigabe um bis zu 14 Tage Testzeit mit
  Menschen; ohne Zuordnung entsteht Streit, ob ein Forschungsergebnis eine „Fehlerkorrektur“ ist. „Standardmäßig spätere
  Versionen“ (Z. 11) ist richtig, aber nicht je Paket umgesetzt.
- **Korrektur am Plan (Wortlaut, neue Spalte „Release“ in 0.4):** „‚1.0 vor dem Kandidaten' nur für Fehlerkorrekturen und
  beschlossene Ausnahmen (der A70-Rest gehört zu E30-42); Schwellen-, Auswahl- und Analyseänderungen aus der Forschung frühestens
  1.0.1, Modelle frühestens 1.1. Ein Forschungsergebnis gilt nie als Fehlerkorrektur im Sinne von E30-15. Ausnahmen beschließt nur
  Fuchs, mit Zeile in DECISIONS.md.“
- **Abnahmekriterium:** Spalte „Release“ für I0–I5; jeder App-PR mit Forschungsbezug nennt, welche der Fristen F6/F7/F12 er neu startet.
- **Offen / Eigentümer:** Zeitpunkt des Release-Kandidaten (Fuchs).

### GB-07 · P1 · Bessere Alternative und Widerspruch — Der Pilot 0.7 D ist nicht der beste erste Schritt
- **Stelle:** 0.7 D (Z. 97–101) gegen 0.7 C (Z. 93 „kein zweites Testregister“, Z. 95 „AlbumistTestSupport/Fakes erweitern“).
- **Beleg:** Schritt 1 (ChatGPT erzeugt synthetische Fixtures und „exportiert das Manifest“) deckt Fälle ab, die
  `TripFilmTests.swift:291-326` schon prüft (ungesehen, Favorit-Screenshot, Dokument, sensibel, Stopp ohne geeignetes Foto);
  der Pilot braucht laut Z. 99 kein Modell. Schritt 4 vergleicht ohne vorab festgelegte Grenzen. Die Messmittel existieren:
  `Sources/AlbumistMap/FilmMeasurement.swift:3-11, 92-96` (Diagnosebericht), Phase A D.3.
- **Tatsache** (Überdeckung); **Bewertung** (bessere Reihenfolge).
- **Auswirkung:** Der Pilot baut ein zweites Fall-Register und Forschungsarbeit für ein Problem, das eine App-Änderung plus
  Gerätemessung löst; Ergebnisse wären ohne Grenzen nicht abnehmbar.
- **Korrektur am Plan (Wortlaut für 0.7 D):** „Erster Pilot = N0 ohne Forschungsanteil: (1) Auf iPhone SE (3. Gen.) und iPhone 18
  Pro mit iOS 27.2 läuft dieselbe Reise im heutigen und im neuen Film (versteckter Schalter), je kalt und warm, mit und ohne Netz und
  mit ‚Bewegung reduzieren'; Fuchs teilt den Diagnosebericht (FilmMeasurement, Akku, MetricKit). (2) Der Film-Strang ergänzt fehlende
  Fälle als Linux-Kerntests in `Tests/AlbumistMapTests` (kein Manifest, kein zweites Register). (3) Grenzen setzt Fuchs vorher (E-10).
  Die Forschung liefert für den Pilot nichts zu.“
- **Abnahmekriterium:** Messprotokoll gegen vorab gesetzte Grenzen, je Gerät vorher/nachher; neue Fälle als Linux-Tests rot → grün;
  keine Datei unter `research/integration/` für den Pilot.
- **Offen / Eigentümer:** Geräte vorhanden (E-10); ob Abspielen für eine Zählmessung unter das Mandat vom 13.12. fällt (GB-08).

---

## Prüfpunkte 3 und 4: Design und UX, Abnahmebedingungen (dazu eine fehlende Produktanforderung zu Prüfpunkt 1)

### GB-08 · P1 · Widerspruch (vom Plan offen gelassen) — Mandat vom 13.12. gegen die Design- und Freigabetore der App
- **Stelle:** 0.5 Punkt 5 (Z. 50), 0.7 A Zeile TestFlight (Z. 72), I1-Nachweis (Z. 38); historisch Z. 147, 155.
- **Beleg, Forschung:** `governance/REVIEWED_SAMPLE_PLAN.md:7-13` @ `04ad56a`: „Ab jezzz keine manuelle Prüfung mehr von Bilddaten oder
  Filmen“; „Do not assign such review tasks to the owner, Claude, or other human reviewers“; aber „Independent technical review of
  methods, code, aggregate evidence, and final product/device behavior may still be performed without manually inspecting corpus
  images or films“.
- **Beleg, App:** `DECISIONS.md:158` E30-42 Punkt 3 („Fuchs entscheidet an den Videos“), Punkt 4 („entschieden wird nach Wirkung“),
  „gemessen wird mit einem Build nur für Fuchs“; `CLAUDE.md:127` (Stufe B: Entwurf für Fuchs, Bildschirmfotos hell, dunkel, größte
  Schrift), `:202-220` (blinde Kritik je Entwurf durch frischen Agenten, „Bewegung als echte Aufnahme“, „Menschen urteilen … Würdet ihr
  es spontan jemandem zeigen?“); `docs/TEST_PLAN.md:302-330` („Am iPhone prüfen“: vor dem App-Store-Start prüft Fuchs jeden Punkt,
  darunter einen ganzen VoiceOver-Durchgang); `DECISIONS.md:105` (F6, F12: Tester-Fristen). In `docs/DECISIONS.md` steht keine Zeile
  vom 13.12.2026 (`grep -c "13.12.2026"` → 0); `CLAUDE.md:7-10`: bei Widerspruch gilt die jüngere Entscheidung von Fuchs.
- **Tatsache** (Wortlaut beider Seiten); **Hypothese:** wie weit das Mandat reichen soll, ist auslegungsbedürftig.
- **Auswirkung:** Wörtlich auf die App angewandt, würde das jüngere Mandat E30-42 Punkt 3/4, die Stufe-B-Entwürfe, die Blindkritik
  und „Am iPhone prüfen“ verdrängen; 1.0 hätte dann keinen regelkonformen Weg zur Freigabe des Films. Umgekehrt kennen die App-Stränge
  das Mandat nicht. Der Plan sagt nur „Claude benennt den Konflikt“.
- **Korrektur am Plan (Wortlaut für 0.5 Punkt 5, als Vorschlag zur Entscheidung durch Fuchs):** „Abgrenzung: Das Mandat vom 13.12.
  gilt für Forschung und Audit: keine Sichtprüfung, Annotation, Datenschutz-Einzelfallprüfung oder Referenzprüfung von Korpus-Bildern,
  Filmen oder Frames durch Fuchs, Claude oder andere Menschen, und keine manuelle Prüfung als Ersatz für fehlende Referenzen. Es
  betrifft nicht Fuchs' eigene Produktentscheidungen in der App (Stufe-B-Entwürfe, E30-42 Punkt 3 und 4, ‚Am iPhone prüfen',
  Tester-Fristen F6/F12): Sie beurteilen die App, nicht Forschungsdaten, sind freiwillig und belegen keine Forschungsaussage.
  Agentische Sichtprüfung von App-Bildschirmfotos und Simulator-Aufnahmen mit freien Fotos (Blindkritik, Bildschirmfotos im PR)
  bleibt zulässig. Emotionale Wirkung ist kein Forschungsergebnis; in der App beurteilen sie Fuchs und die Tester. Fuchs bestätigt
  oder ändert diese Abgrenzung; der Fragen-Strang trägt sie mit Datum in `docs/DECISIONS.md` und in `REVIEWED_SAMPLE_PLAN.md` ein.“
- **Abnahmekriterium:** je eine datierte Zeile in beiden Repos; 0.5 und 0.7 A verweisen darauf; keine Abnahme eines
  Forschungspakets verlangt eine Sichtprüfung.
- **Offen / Eigentümer:** E-9 (erweitert um diese Abgrenzung).

### GB-09 · P1 · Lücke und bessere Alternative — Messbare UX-Abnahmen: vorhandene Kennzahlen nutzen, Lücken benennen, Grenzen vorab
- **Stelle:** I1-Nachweis (Z. 38), 0.5 Punkt 4 und 5 (Z. 49–50), 0.7 A TestFlight (Z. 72), B6 (Z. 86).
- **Beleg:** `DECISIONS.md:105`: F7 „kein Hänger über 2 s in 7 Tagen am iPhone“, F8 „Akku ≤ 2 % pro 1.000 Fotos (Schätzung, nach erster
  Messung geprüft)“, F9 „Tempo der ersten Analyse gemessen, Grenze danach“, F11 „Bedienungshilfen-Prüfung grün“, F6/F12.
  `FilmMeasurement.swift:3-11` („frame rate and loading only measured on an iPhone“, E30-18) mit den Feldern `slowFrames`, `hitches`,
  `longestFrame`, `warmUp`, `titleCard`, `waited`, `waitsTimedOut`, `photosAsked/Sharp/Missing`, `loadingSeen`, `drawingSeen`,
  `loadFailures`, `landingsOff`, `memoryPeak`, `pairs/pairsShown`, `allowedRate`, Wärme und Stromsparmodus (`:20-102`);
  `PhotoPair.swift:224-226` (Zielspanne 30–60 %); `CLAUDE.md:211` („Bildrate, Ladezeit und Akku nur auf einem iPhone gemessen
  (TestFlight, Diagnosebericht), ein Simulator-Video zeigt nur den Ablauf“), `:89` („Der Diagnosebericht wächst mit“), `:125`
  (Diagnose ist Stufe A); `docs/PRIVACY.md:239`; `KNOWN_LIMITATIONS.md:195-198` (heutiger Film ohne Netz: bis 10 s am Vorspann, 4 s je
  Foto, graue Karte).
- **Tatsache.** Nicht gefunden: im Diagnosebericht ein Feld „Zeit vom Tipp bis zum ersten persönlichen Foto“ (E30-42 Punkt 3); ob ein
  Linux-Test die geplante Zeit festhält, habe ich nicht geprüft.
- **Auswirkung:** Der Plan erfindet einen allgemeinen Messkatalog (p50/p95, Durchsatz, Energie …) neben den freigegebenen Zahlen und dem
  vorhandenen Messinstrument; ohne vorab gesetzte Grenzen ist kein GO prüfbar.
- **Korrektur am Plan (Wortlaut für 0.5 Punkt 4):** „Auf dem iPhone gelten die Freigabe-Zahlen F7, F8, F9 und F11 (DECISIONS.md, Umfang
  1.0) und die Felder von `FilmMeasurement` im Diagnosebericht. Neue Kennzahlen nur, wo diese fehlen: Zeit bis zum ersten persönlichen
  Foto, VoiceOver-Namen und -Reihenfolge der Film-Steuerung, Film bei größter Schrift ohne künstliche Grenze, ruhige und netzlose
  Fassung (E30-42 Punkt 3, 5, 6, 7). Eine neue Kennzahl im Diagnosebericht ist eine Diagnose-Änderung (Stufe A; `docs/PRIVACY.md` und
  `PromiseWordingTests` im selben PR). Grenzen für Bildrate, Ruckler, Ladezeit, Speicher und Zeit bis zum ersten Foto setzt Fuchs vor
  der Messung (E-10), vorbereitet vom Fragen-Strang auf max; bis dahin gilt nur ‚nicht schlechter als der heutige Film auf demselben
  Gerät im selben Zustand'.“
- **Abnahmekriterium:** Messprotokoll je Gerät (iPhone SE 3. Gen., iPhone 18 Pro; iOS 27.2) mit Vorher/Nachher und Grenze; kein
  Simulator-Wert als Leistungsbeleg; F11 grün.
- **Offen / Eigentümer:** E-10 (Grenzen, verfügbare Geräte).

### GB-10 · P1 · Lücke (fehlende Produktanforderung, zu Prüfpunkt 1) — Reisen-Erkennung hat kein eigenes Ziel
- **Stelle:** 0.1 (Z. 9), AI-01 (Z. 19), I1 (Z. 38: T09 nur als Film-Unterpunkt).
- **Beleg:** `DECISIONS.md:135` (E30-17: Startseite „Reisen“; Store-Versprechen „Alle deine Reisen, schon fertig, ohne dass du je etwas
  aufgezeichnet hast“; „Die Alben sollten dann trotzdem nicht vernachlässigt werden“), `:141` (E30-23: Reisen als eigene Alben, Städte-
  Alben ab Werk); Phase A `07_masterbericht.md:257-266` (F1 Reisen-Erkennung und F2 Schwellen gleichrangig); Delta N-02 (kein Task zu
  F1/F2) und Abschnitt G (c) (F1 als Regeltest im Linux-Kerntest der App).
- **Tatsache** (Planinhalt); **Bewertung** (Gewicht).
- **Auswirkung:** Das Kernversprechen der Reise-App (richtig erkannte Reisen) hat kein messbares Ziel; Startseite, Reise-Alben und Film
  hängen daran.
- **Korrektur am Plan (Wortlaut, neues Paket in 0.4):** „I1a Reisen-Erkennung (T09): synthetische Reisen-Szenarien mit bekannter
  Wahrheit (Zuhause, Zeitzonen, Rückkehr, Städtereise, Umzug, Fotos ohne Ort) als Linux-Kerntests der App (K2, jetzt startbar);
  Trefferquote an echten Mediatheken nur als aggregierte Zählwerte auf dem iPhone, wenn E-9 das zulässt. Ergebnis nur geänderte
  Regeln; weil Reisen Alben werden (E30-23), Stufe A mit Fable für den geänderten Teil.“
- **Abnahmekriterium:** Szenario-Katalog mit erwarteter Reisezahl und Reisegrenzen je Szenario, alle als Linux-Tests grün;
  Abweichungen als Befunde mit Test.
- **Offen / Eigentümer:** E-9 (Gerätezahlen).

---

## Prüfpunkt 5: Kontingente, vorhandene Systeme, Aufwand

### GB-11 · P1 · Fehler (Kapazität falsch gelesen) und unnötig — Die App-Integration braucht keine Oracle-Starts
- **Stelle:** 0.7 A Zeile Oracle (Z. 65: „… ggf. reine Swift-Logik nach Toolchain-Funktionsprüfung“), B2 (Z. 82: „28/32 zuletzt
  gelesen“), E (Z. 105).
- **Beleg:** `research/provider/oci_trial_master_v1/private_task_runner.py:64-69` @ `04ad56a` (Journal höchstens 128 Starts über die
  Lebenszeit, „journal full“); N-09 (97 verbraucht, 28–31 übrig, keine Reserve für Sicherung), N-05 und B-04 (Selbstabschaltung
  06.01.2027, 22:59 UTC). „28/32“ ist die Warteschlange (`governance/RESUME_CURRENT.md:91, 97` @ `04ad56a`: „queue 29/32“, „30/32“),
  deren Verdichtung keine Starts zurückgibt. App: `.github/workflows/ci.yml:119, 194-197` (Linux-Kerntests im Container
  `swift:6.4-noble`), `CLAUDE.md:73-74` (Swift vor jedem Push im Container bauen und testen).
- **Tatsache.**
- **Auswirkung:** Fixture-Erzeugung, Baselines, ONNX, OCR und Swift-Logik für die Integration auf Oracle würden die letzten Starts
  verbrauchen, die Sicherung und Wiederherstellung brauchen; Swift-Logik auf Oracle verdoppelt die Linux-CI der App.
- **Korrektur am Plan (Wortlaut für Z. 65 und E):** „Die App-Integration verbraucht keine Oracle-Starts. Reine Swift-Logik läuft nur in
  der App (Container und Linux-CI), nie auf Oracle. Die verbleibenden Starts sind für Inventar, Sicherung und Wiederherstellung
  reserviert (N-09, N-05). Nach dem 06.01.2027 hängt die App-Integration an keinem Forschungsanbieter; Kaggle und Deepnote nur
  zustandslos und nur für Pakete, deren Daten- und Laufzeitfrage (E-1, E-3) entschieden ist.“
- **Abnahmekriterium:** dokumentiertes Startbudget; null Oracle-Einträge mit Integrationsbezug; jede Integrationsaufgabe nennt ihre Umgebung.
- **Offen / Eigentümer:** E-4, E-13 (Delta).

### GB-12 · P2 · Lücke — Die Stufe-B-Regeln der App fehlen in „Premium-UX“
- **Stelle:** 0.5 Punkt 5 (Z. 50).
- **Beleg:** `CLAUDE.md:127` (Stufe B), `:185-200` (Zielgeräte: iPhone 18 Pro, iPhone SE 3. Gen. mit 375 × 667 Punkten, iPhone 17e;
  iOS 27.2, Mindestversion iOS 26; Systemteile aus echten Bildschirmfotos der Simulatoren, nie aus dem Gedächtnis), `:202-220`
  (Maßstab: neben Apple-App und beste Konkurrenz legen, Ideen übernehmen, nie Aussehen, Regeln 4.1 und 5.2.5; Laien bedienen es);
  `.github/toolchain.json`.
- **Tatsache.**
- **Auswirkung:** „Apple-Design-Award-Niveau“ bleibt ein Anspruch ohne prüfbare Schritte; die meisten Integrationsänderungen sind
  unsichtbar (welches Foto, welche Schwelle) und brauchen statt Entwürfen Gerätemessung (GB-09).
- **Korrektur am Plan (Wortlaut für 0.5 Punkt 5, erster Satz):** „Jede sichtbare Änderung aus einem Integrationspaket ist Stufe B:
  Entwurf für Fuchs vor dem Bau auf iPhone 18 Pro und iPhone SE (3. Gen.) mit iOS 27.2 (Werte aus `.github/toolchain.json`),
  Bildschirmfotos hell, dunkel und größte Schrift im PR, VoiceOver-Namen und -Reihenfolge, ‚Bewegung reduzieren' und ‚Kontrast erhöhen'
  als Test oder Bildschirmfoto, eine blinde Kritik durch einen frischen Agenten, Ideen anderer Apps ohne deren Aussehen. Unsichtbare
  Auswahländerungen brauchen keinen Entwurf, aber die Gerätemessung nach 0.5 Punkt 4.“
- **Abnahmekriterium:** PR nennt Geräte und iOS; drei Bildschirmfoto-Varianten; Barrierefreiheits-Tests grün (F11).
- **Offen / Eigentümer:** –

### GB-13 · P2 · Lücke — Fünf Macs, Mac-Kurzbeweis und `mac-proof.yml` fehlen im Ablauf
- **Stelle:** 0.7 A Zeilen App (Z. 69–72), B5 (Z. 85).
- **Beleg:** `docs/TESTFLIGHT.md:147` („Nie mehr als fünf Macs zugleich“), `:627-631` (voller UI-Lauf und Härtetest wollen sechs Macs,
  das Konto hat fünf), `:838` (ein voller Lauf belegt alle fünf); `CLAUDE.md:90-94` (Immer 8: neuer Testansatz, neue Test-Maschinerie
  oder neue Testdaten auf dem Mac zuerst als kurzer Mac-Beweis mit gemessener Dauer), `:177-183` (`mac-proof.yml`: ein Mac, eine
  Testklasse, keine Tore, Minuten im PR); Delta, Abschnitt G (macOS-Läufe teilen die fünf Macs mit der Bau-Strecke).
- **Tatsache.**
- **Auswirkung:** Fixtures oder ein Paritäts-Harness aus der Forschung auf dem Mac wären ohne Kurzbeweis regelwidrig und könnten volle
  App-Läufe verdrängen.
- **Korrektur am Plan (Wortlaut für B5):** „Neue Testdaten oder ein Paritäts-Harness auf dem Mac zeigen zuerst im Ablauf ‚Mac proof'
  (`mac-proof.yml`, ein Mac, eine Testklasse) mit gemessenen Minuten, dass der Ansatz trägt (CLAUDE.md, Immer 8). Läufe mit
  Forschungsbezug belegen höchstens einen Mac und nie während eines vollen UI-Laufs; Mac-Minuten vorher und nachher stehen im PR.“
- **Abnahmekriterium:** PR nennt Lauf-ID und Minuten des Mac-Beweises; kein Forschungs-Mac-Job parallel zu einem vollen UI-Lauf.
- **Offen / Eigentümer:** E-3 (falls macOS-Host-Läufe im Research-Repo gewollt sind).

### GB-14 · P2 · Unnötig (zu früh, zu schwer) und Widerspruch — Kandidatenmanifest und Ablauf B0–B7 für jeden Kandidaten
- **Stelle:** 0.7 C (Z. 91–95) gegen Pilot (Z. 99); 0.7 B (Z. 76–89).
- **Beleg:** Z. 93 („kein zweites Testregister“) und Z. 95 („bestehende AlbumistTestSupport/Fakes erweitern“) gegen Z. 99, Schritt 1
  („exportiert das Manifest“) für einen Pilot ohne Modell; das Manifest hat rund 35 Felder; B-01 (es gibt keinen qualifizierten
  Kandidaten); Phase A D.4 (in v1 können Ergebnisse nur Schwellen und Regeln ändern).
- **Tatsache** (Widerspruch); **Bewertung** (Aufwand).
- **Auswirkung:** Schema- und Prozessarbeit ohne Abnehmer; für den einzigen realistischen Hebel bis 1.0.1 (Schwellen und Regeln) ist
  der Weg über acht Schritte und zwei KI-Systeme zu schwer.
- **Korrektur am Plan (Wortlaut für 0.7 C):** „Das Manifest kommt erst, wenn das erste Modell-Artefakt B3 erreicht. Regel- und
  Schwellenänderungen brauchen kein Manifest: Forschungsbericht mit Commit und Kennzahlen, Vorlage des Fragen-Strangs, Entscheidung von
  Fuchs in DECISIONS.md und der App-PR genügen. Beim ersten Einsatz nur Pflichtfelder: Identität und Hashes, Lizenz, Fixture-Pin,
  Toleranz, Rückfall, Status, Eigentümerentscheidung.“
- **Abnahmekriterium:** kein Manifest ohne Modell-Artefakt; Schema-Test erst mit dem ersten echten Kandidaten.
- **Offen / Eigentümer:** –

### GB-15 · P2 · Unnötig für 1.0/1.0.1 — I3 (erweiterte Texterkennung) und I4 ohne Produktweg; zurückstellen
- **Stelle:** I3 (Z. 40), I4 (Z. 41), AI-06 (Z. 24: T12).
- **Beleg:** Die App liest Text mit Apples Motor, Originale aus iCloud nur mit Zustimmung (`App/Albumist/Platform/VisionAnalyzer.swift:365-371`);
  die Forschung prüft T07 mit Tesseract auf historischen Fraktur-Zeitungen (N-02). `DECISIONS.md:105` („Nach 1.0“: Belege, „Ähnliche Fotos
  mitnehmen“ 1.1, „Mehr wie dieses“ 1.2; „Nie“: Duplikate aufräumen), `docs/ROADMAP.md:14` (1.1 „Belege verstehen“), `DECISIONS.md:158`
  Punkt 11 (Live Photos, Videoexport später). Nebenbefund: `docs/IMPROVEMENTS.md:409` (I09) setzt „schon berechnete Bild-Merkmale (Feature
  Print)“ voraus; die App berechnet keinen (`VisionAnalyzer.swift:349-353`; nur der Antrag in `AnalysisPipeline.swift:1192` fordert ihn an;
  `git grep "FeaturePrint(Request|Observation)"` in `App/Albumist` und `Sources` ohne Treffer).
- **Tatsache.**
- **Auswirkung:** Forschungszeit und knappe Starts fließen in Fähigkeiten ohne Version; für T03/I09 wäre ein neuer Analyseschritt mit
  Speicher nötig (Stufe A, Datenspeicher), nicht nur ein Lesezugriff.
- **Korrektur am Plan (Wortlaut für I3/I4):** „I3 erweitert und I4 sind DEFERRED (frühestens 1.1), ohne Forschungsstarts für die
  App-Integration, bis Fuchs sie einer Version zuordnet. I3 bleibt auf die Frage begrenzt, ob Dokument- und Bildschirmfoto-Alben treffen,
  mit Apples Texterkennung auf Apple-Laufzeit (E-3); ein Ersatz der Apple-Texterkennung steht nicht zur Wahl. T03 gehört zu ‚Ähnliche Fotos
  mitnehmen' (1.1) und ‚Mehr wie dieses' (1.2); die App berechnet heute keinen Feature Print.“
- **Abnahmekriterium:** 0.4 markiert I3 erweitert und I4 als DEFERRED mit Verweis auf DECISIONS.md:105; kein Start dazu im Budget.
- **Offen / Eigentümer:** Versionszuordnung (Fuchs); IMPROVEMENTS I09 berichtigen (App-Doku, Stufe C).

### GB-16 · P2 · Bessere Alternative — Den vorhandenen versteckten Schalter nutzen; Speicher, Datenschutz und ruhige Fassung mitdenken
- **Stelle:** 0.5 Punkt 6 (Z. 51), B6 (Z. 86), AI-05 (Z. 23: Rückfall über den Featurepfad).
- **Beleg:** `DECISIONS.md:158` (neuer Film hinter einem versteckten Schalter, der bisherige Film bleibt Standard);
  `App/Albumist/Model/FilmSwitchStore.swift`, `App/Albumist/Views/FilmSwitchSection.swift`; `docs/PRIVACY.md:80-82` (die Stellung des
  Schalters ist gespeicherte Information); `FilmMeasurement.swift:92-93` (mit „Bewegung reduzieren“ spielt heute die ruhige Fassung des
  heutigen Films); `docs/TEST_PLAN.md:56-62` (von `main` wird bei grünen Toren von selbst hochgeladen); `CLAUDE.md:125`.
- **Tatsache.**
- **Auswirkung:** Ein neues Flag-System wäre neuer Datenspeicher ohne Not; jeder Merge nach `main` landet automatisch im Build für Fuchs,
  also muss der Standard der heutige Pfad sein; E30-42 Punkt 6 (ruhige Fassung gleichwertig) ist mit dem Schalter heute nicht erfüllt.
- **Korrektur am Plan (Wortlaut für 0.5 Punkt 6):** „Kandidaten laufen hinter dem bestehenden versteckten Test-Schalter (`FilmSwitchStore`)
  oder seiner Erweiterung, Standard ist der heutige Pfad. Jede neue gespeicherte Schalterstellung steht im selben PR in `docs/PRIVACY.md`.
  Mit ‚Bewegung reduzieren' muss die ruhige Fassung des Kandidaten gleichwertig sein (E30-42 Punkt 6); bis dahin wird der Rückfall auf die
  heutige ruhige Fassung gemessen und benannt.“
- **Abnahmekriterium:** Test „Standard = heutiger Pfad“ grün; PRIVACY.md-Änderung im PR; `PromiseWordingTests` grün.
- **Offen / Eigentümer:** –

### GB-17 · P2 · Lücke (teils bestätigt) — Evidenzklassen an jedem Abnahmekriterium; wer die Margen setzt
- **Stelle:** Nachweise I0–I5 (Z. 37–42), 0.5 Punkt 2 (Z. 47), Pilot Schritt 4 (Z. 99: „lokaler Latenz“).
- **Beleg:** Evidenzklassen K0–K7 (`audit-phase-a/07_masterbericht.md:16-19`); N-03 (Ergebnisse auf erzeugten Daten sind kein
  Methodenvergleich, T12 zirkulär). Richtig im Plan schon: Z. 31 („Linux/GPU-Forschungszeit ist kein iPhone-Leistungsnachweis“), Z. 72
  („Fehlendes Gerät … = BLOCKED, nicht Simulator-Ersatz“), Z. 99 („erzeugte Kontrollfälle … nicht reale Qualität“).
- **Tatsache.**
- **Auswirkung:** I1 mischt Kriterien der Klassen K4/K5 (Referenzqualität, Fehlgruppen) mit K6 (Flüssigkeit) ohne Kennzeichnung; „lokale
  Latenz“ nennt kein Gerät; „vor Vergleich festlegen“ nennt keinen Verantwortlichen.
- **Korrektur am Plan (Wortlaut für 0.5 Punkt 2):** „Jedes Abnahmekriterium trägt seine Evidenzklasse (K2 erzeugte Softwarekontrolle,
  K3 Simulator/CI, K4 zugelassene echte Daten, K5 eingefrorener Holdout, K6 Gerät). GO verlangt: Schutzinvarianten K2 und K3, Leistung
  und Flüssigkeit K6, Qualitätsbehauptungen K4, Bestätigung K5. Margen, Nichtunterlegenheit und Fehlergrenzen setzt Fuchs auf Vorlage des
  Fragen-Strangs (max) vor der ersten Messung, mit Datum in DECISIONS.md.“
- **Abnahmekriterium:** keine Kennzahl ohne Klasse; Festlegung mit Datum liegt vor dem ersten Lauf.
- **Offen / Eigentümer:** Margen (Fuchs).

### GB-18 · P2 · Lücke — Zwei Eigentümerregeln stehen nur in der Forschung, nicht in den App-Entscheidungen
- **Stelle:** 0.1 (Z. 11: aufgehobene Ausschlussregel), Z. 187–188, 0.5 Punkt 5 (Z. 50).
- **Beleg:** `docs/DECISIONS.md` enthält keine Zeile vom 11.12. oder 13.12.2026 (letzte: E30-40/E30-41 vom 9.12., E30-42 nachgetragen
  10.12.; `DECISIONS.md:158-160`); `CLAUDE.md:7-10` (jüngere Entscheidung gilt, Widerspruch an den Koordinator melden), `:112-114`
  (Entscheidungen am selben Tag in die Aufgabenliste und per Doku-PR in DECISIONS.md).
- **Tatsache.**
- **Auswirkung:** App-Stränge wenden beide Regeln nicht an oder legen sie nach der Datumsregel zu weit aus.
- **Korrektur am Plan (Wortlaut, neuer Satz in 0.1):** „Die Eigentümerregeln vom 11.12. (keine pauschalen Ausschlüsse mehr, keine
  Umsetzungsfreigabe) und vom 13.12. (keine manuelle Bild- und Filmprüfung, Abgrenzung nach GB-08) trägt der Fragen-Strang mit Geltungsbereich
  in `docs/DECISIONS.md` ein; bis dahin gelten sie in der App nicht.“
- **Abnahmekriterium:** zwei datierte DECISIONS-Zeilen mit Geltungsbereich.
- **Offen / Eigentümer:** Bestätigung des Geltungsbereichs.

### GB-19 · P3 · Zuständigkeit — AI-03 ist eine bestehende App-Grenze, keine Forschungsintegration
- **Stelle:** AI-03 (Z. 21).
- **Beleg:** `docs/PRIVACY.md:27-35` (dokumentiertes Verhalten bei „Ausgewählte Fotos“); `CLAUDE.md:125` (Datenschutz ist Stufe A:
  `docs/PRIVACY.md` und Außentexte im selben PR, `PromiseWordingTests`).
- **Tatsache.**
- **Korrektur am Plan (Wortlaut):** „AI-03 ist eine dokumentierte Grenze der App, unabhängig von Forschung; Bewertung und mögliche
  Änderung gehören in den Datenschutz-Strang (Stufe A). Neue Projektionen aus Forschungspaketen halten mindestens das heutige Verhalten.“
  (Technische Bewertung: zweiter Prüfer.)
- **Abnahmekriterium:** Eintrag in der Aufgabenliste des Datenschutz-Strangs statt im Integrationspaket I0.

### GB-20 · P3 · Veraltet und Widerspruch — Historische Abschnitte 1–7 bereinigen
- **Stelle:** Z. 121–185.
- **Beleg:** Basis `eea90c8` (Z. 123) liegt 5 Commits vor `cca53fa`, vor #119 und #120; „max 14 stations, max 60s in current
  implementation“ (Z. 131) stimmt nur für den heutigen Standardfilm (`Sources/AlbumistMap/TripFilm.swift:38, 52`), nicht für das Ziel
  (E30-42 Punkt 2); die Prioritäten T02/T10/T11 und T03–T05/T13 zuerst (Z. 162, 176) widersprechen 0.4 (I0 zuerst) und Phase A (F1/F2
  gleichrangig); „3 rounds, ≥ 10 methods“ (Z. 157) widerspricht B-11 und Z. 185 („Research breadth is not implementation breadth“);
  „Swift pure logic harness“ in der Forschung (Z. 162) verdoppelt die Linux-Tests der App (GB-11). Noch richtig: Swift-Tools 6.0
  (`Package.swift:1`), `contentVersion 1`, `textVersion 2` (`AnalysisPipeline.swift:289, 307`).
- **Tatsache.**
- **Korrektur am Plan (Wortlaut):** „Abschnitte 1–7 ziehen nach `governance/history/`; im Plan bleibt ein Verweis: ‚historisch, Stand
  eea90c8 (10.12.), vor #119/#120; bei Widerspruch gilt Revision 2/3'. Die Eigentümerregel vom 11.12. (Z. 187–188) bleibt als eigener,
  datierter Abschnitt (siehe GB-18).“
- **Abnahmekriterium:** der Plan enthält keine Priorität und keine Rundenregel mehr, die Revision 2/3 widerspricht.

### GB-21 · P3 · Begriffskollision — F1/F2 bedeuten in App und Audit Verschiedenes
- **Stelle:** Konsolidierung durch ChatGPT (Z. 117); Auftrag dieser Prüfung.
- **Beleg:** `DECISIONS.md:105` (F1–F13 = Freigabe-Zahlen, etwa F1 „unechte Rote ≤ 1 von 10“) gegen Phase A F1–F5 (Forschungsfragen,
  `07_masterbericht.md:257-268`).
- **Korrektur:** Forschungsfragen in der Konsolidierung „FF1–FF5“ nennen; F1–F13 bleiben die Freigabe-Zahlen der App.
- **Abnahmekriterium:** kein Dokument der Konsolidierung verwendet „F1“ für die Reisen-Erkennung.

### GB-22 · bestätigt — Was der Plan richtig macht (beibehalten)
- Umfang 1.0 eingefroren, Forschung standardmäßig später, Kandidaten-Stopp (Z. 11; `CLAUDE.md:46-57` korrekt zitiert).
- E30-42 korrekt zusammengefasst (Z. 11: keine starre 14er-Grenze, drei Stufen, frühes persönliches Foto, Vielfalt/Favoriten/Qualität,
  ruhige und netzlose Fotogeschichte, kein Album durch Abspielen); neuer Film hinter Testschalter (`ebec0db`, #120).
- AI-04 „keine Identitätsvektoren“ und AI-06 „Videovorschau-Klassifikation ist keine Videoanalyse“ (`VisionAnalyzer.swift:329-353`).
- Härtetest 10k/15 min vor jedem TestFlight-Build, 50k/45 min wöchentlich und vor dem App Store (Z. 71; `TEST_PLAN.md:17-23`).
- „Fehlendes Gerät = BLOCKED, nicht Simulator-Ersatz“ (Z. 72; `CLAUDE.md:211`), „UI verdict (full)“ als Tor, keine bezahlten Macs,
  App-Release unabhängig vom Forschungsanbieter (Z. 70, 49, 105).
- Erzeugte Kontrollfälle nur als technische Regression (Z. 99; N-03).

---

## Ungeprüft

- Lauf-Log 47134733827 (Simulator-Vision) nicht gelesen; Aussage stützt sich auf den Code-Kommentar mit Lauf-ID (GB-04).
- Aufgabenliste `sortly-review/AUFGABEN.md` (unter `/mnt/project-files/sortly-review/` nicht vorhanden) und App-Entwicklungschat: Stand der
  Freigabe des neuen Films, offene A-Nummern, weitere aktive Stränge neben Entwurfs-PR #121.
- Ob ein Linux-Test die geplante Zeit bis zum ersten persönlichen Foto festhält; Details der ruhigen Fassung unter dem Schalter.
- Kaggle- und Deepnote-Kontingente (nur Planangaben); Gerätebestand für E-10.
- Technische Teile von AI-03 bis AI-05, Schema, Migration, Leistung (zweiter Prüfer); 0.6 und 0.8 nur auf Rollen geprüft.

## Gesamteinschätzung

Revision 2/3 setzt die richtigen Leitplanken (Umfang eingefroren, Forschung standardmäßig später, E30-42 korrekt, Gerät statt Simulator,
keine Zusatzkosten), plant aber am gebauten Stand vorbei: Auswahl, Vielfalt, Favoriten und A70-Schutz stecken seit #119/#120 im Film, und
die AI-02-Abhilfe würde eine offene Abwägung von Fuchs (A70 „möglichst“ gegen „nie leere Fotoplätze“) ohne ihn entscheiden. Die Rollen
B0–B7, der Paritätsanspruch an den Simulator und die Oracle-Zuteilung widersprechen belegten App-Regeln und Kapazitäten; startbar ist heute
nur App-Arbeit (Gerätebasis mit dem vorhandenen Diagnosebericht, A70-Rest, Reisen-Szenarien), alles Weitere hängt an E-1, E-3, E-9 und
E-10. Mit GB-01 bis GB-11 wird der Plan kleiner, regelkonform und prüfbar; ohne sie entstehen Doppelarbeit im Film-Strang und Belege, die
keine Produktaussage tragen.

Ende: siehe nächste Zeile.
Ende: 2026-12-13T20:48:24Z
