# Korrekturen nach der Gegenprüfung 2 (Synthese, Fable max), vom Hauptprüfer an den Quellen nachgeprüft.
# Der Stand vor diesen Korrekturen liegt in 98_befundregister_vor_synthesepruefung.csv.
R = 'Albumist-Research@0ad28ea'
I = 'albumist-ios@cca53fa'
U = {
'B-01': dict(
  quelle=f'{R}: research/testsuite/master10k/expanded_test_coverage.json (counts: total 477, task_obligations 1876, scientifically_passed 0); '
         'validate_expanded_coverage.py:48; owner_expanded_candidate_pool.json (432 von 432 intake_only); governance/roadmap.json (17 checkpoint_partial, '
         '36 planned, 0 abgeschlossen); Ausnahme-Lesung governance/RESUME_CURRENT.md Diff 0ad28ea („no admitted images“)',
  unsicherheit='Zählungen aus Originalregistern nachgerechnet. Die 0 ist ein erklärter Zustand, den der Validator erzwingt (validate_expanded_coverage.py:48), '
               'kein Messergebnis. Die Filterzahlen stammen aus einem privaten Beleg und sind nicht verifiziert (B-20).',
  gp='bestätigt (nicht separat vorgelegt; Zählung maschinell); Gegenprüfung 2: als Zustandsbefund gekennzeichnet'),
'B-02': dict(titel='Kein implementierter Weg zu einem positiven Datenschutz-Nachweis für natürliche Fotos',
  gp='nicht separat vorgelegt; gestützt durch Prüfpunkt 2 der Gegenprüfung 1; Gegenprüfung 2 bestätigt den Kern: die drei Grundlagen kommen nur '
               'im Prüfer und seinen Tests vor (automated_media_evidence.py:105-107), einen Producer gibt es in keinem der beiden Stände'),
'B-04': dict(
  quelle=f'{R}: research/provider/oci_trial_master_v1/main.tf:35 (trial_cleanup_deadline 2027-01-06), 171-179 (A2.Flex, 4 OCPU, 48 GB, 100 GB), 194 '
         '(preserve_boot_volume=false); private_task_runner.py:18,56 (Runner endet am Stichtag); install_telemetry.sh:40 (Telemetrie, 2027-01-06 22:59 UTC); '
         'worker_budget_guard.py:9 (derselbe Termin für die Zulassung von Workern); governance/RECOVERY_PLAN_30K.md; '
         'research/provider/oci_trial_migration_preflight.py; EV-W-0001, EV-W-0002',
  unsicherheit='Beginn und Ende des Testzeitraums selbst sind nicht einsehbar; belegt ist der Aufräumtermin 2027-01-06 (main.tf:35). Inhalt des Boot-Volumes '
               'nicht einsehbar; Oracle nennt „reclaimed“ ohne Angabe zu Löschung. Always Free (A1.Flex, 1.500 OCPU- und 9.000 GB-Stunden im Monat, '
               'also 2 OCPU und 12 GB) nach Rückfrage der Gegenprüfung 2 erneut an der Primärquelle bestätigt (Seite geändert 12.06.2026).',
  gp='bestätigt und verschärft (Selbstabschaltung, preserve_boot_volume=false); Gegenprüfung 2: Zeilenbelege für den Stichtag präzisiert'),
'B-10': dict(
  titel='Schwellen der Bilderkennung nie an echten Fotos gemessen; Kalibrierung mit Original und Apple Vision ist eingeplant, aber ohne Laufzeit nicht ausführbar',
  typ='Lücke (belegt) mit Nutzen-Hypothese',
  quelle=f'{I}: docs/AI_PIPELINE.md:4-10,39-48; {R}: governance/METHODIK.md:21 (Apple Vision/Core ML als prioritäre Familie); '
         'governance/TEST_ARCHITECTURE_CONTRACT.md:21 (Arme A Original, C native Apple ML); governance/ARCHITECTURE_CAMPAIGN.md:4 (macOS/iPhone gesondert, '
         'xcrun fehlt), 6; expanded_test_coverage.json (POOL-234 „Unchanged Albumist original“: partial_route_review_required); research/testsuite/coverage.json (gaps)',
  tatsache='Die App nutzt nur Apple Vision und optional FoundationModels. Ihre Schwellen (0,8/0,55/0,35; 15 Fotos; Suche 0,5 und 0,9) sind nur an synthetischen '
           'Bibliotheken getestet; der Wert 0,9 ist laut Doku ausdrücklich nicht an echten Fotos gemessen. Die Forschung nennt Apple Vision/Core ML als prioritäre '
           'Familie und sieht das unveränderte Original als Arm A vor, hat dafür aber keine macOS- oder iOS-Laufzeit; ausgeführt ist nichts. Wegen des '
           'Umfangsstopps (Entscheidung 12) kann v1 keine neuen Modelle aufnehmen; Ergebnisse können dort nur Schwellen und Regeln ändern.',
  unsicherheit='macOS-Vision ist ein Stellvertreter für iOS; Endprüfung auf dem iPhone. Dass eine Kalibrierung die Qualität verbessert, ist eine Hypothese; belegt '
               'ist nur, dass die Schwellen ungemessen sind.',
  auswirkung='Ob Themen-, Dokument- und Suchergebnisse auf echten Fotos zu viel oder zu wenig finden, ist unbekannt. Ein Hebel, der in v1 ohne Umfangsänderung '
             'nutzbar wäre, bleibt unbearbeitet (ebenso wie Anpassungen der Reisen-Regeln, B-11, D.2).',
  abhilfe='Forschungsfrage F2, gleichrangig mit der Reisen-Erkennung F1: Original und Apple Vision auf zugelassenen Daten für T02, T06, T07, T11, mit festgehaltener '
          'Vision-Revision (B-30).',
  gp='teilweise (Gegenprüfung 1: „eingeplant, nicht ausgeführt, ohne Laufzeit“); Gegenprüfung 2 widerlegt „zuletzt gereiht“ (METHODIK.md:21, ARCHITECTURE_CAMPAIGN.md:6) '
     'und trennt Lücke von Nutzen-Hypothese; korrigiert'),
'B-11': dict(
  alternativen='Entscheidungsgetriebenes Minimalportfolio mit drei bis fünf Produktfragen. Je Eintrag gibt es die Dispositionen excluded, reference_only und '
               'not_applicable mit Begründung und Beleg; deferred nur in eine spätere Runde (coverage_launch_gate.py:40-48,63-64). Die Gesamtanforderungen '
               '(alle zulässigen Varianten auf dem vollen Korpus, drei Runden, Mindestzahlen) sind dagegen festgeschrieben (expanded_test_coverage.json:298, '
               'validate_expanded_coverage.py:43-44).',
  abhilfe='Eigentümerentscheidung E-2 mit Stoppregeln je Frage und einer Regeländerung in Matrix und Validator.',
  akzeptanz='Liste der priorisierten Fragen mit Erfolgsmaß, Rechenbudget in Stunden und Abbruchkriterium; geänderte, signierte Anforderungen in Matrix und Validator; '
            'alle übrigen Einträge mit Disposition, Begründung und Beleg.',
  gp='nicht vorgelegt (Bewertung); Gegenprüfung 2: „die Matrix erlaubt das“ korrigiert (Regeländerung nötig)'),
'B-13': dict(
  tatsache='„UI verdict (full)“ auf dem Tree von cca53fa ist grün, während test03_BackgroundExpiryAndRelaunchContinue und test1b_AtlasLibrarySearch nur melden. '
           'Geduldet wird bei test03 nur langsames Laden nach dem Neustart (23 bis 80 s im Simulator); die Fortsetzungsprüfungen bleiben hart, ein Kerntest '
           'existiert. Im zitierten Lauf (Kopf 0264697) waren laut Gegenprüfung 2 alle UI-Gruppen grün; die geduldeten Fehler traten dort nicht auf. Das Feld '
           '„since“ enthält Freitext hinter dem Datum.',
  gp='teilweise: Bedeutung präzisiert; Gegenprüfung 2: Laufergebnis ergänzt'),
'B-14': dict(
  quelle=f'{I}: .github/workflows/codeql.yml:6-19,61-95; repo-weite Suche: deleteAssets und PHAssetChangeRequest nur in App/Albumist/Platform/SamplePhotos.swift; '
         'PHAssetCreationRequest zusätzlich in App/Albumist/Platform/DemoLibrary.swift:128,144 (Datei nur für den Simulator, :1, :14-15); in keiner Regel-, Lint- '
         'oder Testdatei ein Wächter',
  tatsache='Swift-CodeQL läuft nur nächtlich, nur für das Kernpaket, Funde blockieren nicht; App/Albumist mit allen PhotoKit-Schreibzugriffen bleibt unanalysiert. '
           'Ein neuer Lösch- oder Änderungsaufruf fiele nur im Review oder in Verhaltenstests auf.',
  abhilfe='CI-Regel: deleteAssets und PHAssetChangeRequest nur in SamplePhotos.swift; PHAssetCreationRequest nur dort und in DemoLibrary.swift (nur Simulator); '
          'PHContentEditingOutput nirgends; Verstoß macht CI rot. Der Wächter findet Schreibaufrufe, nicht fehlende Bestätigungen (dafür AK-2).',
  gp='bestätigt; Wächter-Lücke als fehlender Punkt ergänzt; Gegenprüfung 2: zweite erlaubte Datei (DemoLibrary.swift, nur Simulator) ergänzt'),
'B-17': dict(
  quelle=f'{I}: docs/PRODUCT_SPEC.md:53; docs/PRIVACY.md („Apples Karte“, iCloud, StoreKit); Sources/AlbumistCore/Proposals/OrganizationSettings.swift:197-200; '
         'App/Albumist/Views/OnboardingView.swift:43,81-86; CLAUDE.md; EV-W-0004',
  tatsache='PRODUCT_SPEC sagt „keine Daten verlassen das Gerät außer Koordinaten“; PRIVACY.md beschreibt zusätzlich Kartenausschnitte (aus Auswertungen abgeleitet), '
           'iCloud-Downloads und StoreKit. „Apples Karte verwenden“ ist laut Entscheidung vom 20.11.2026 voreingestellt an und lädt Kartenbilder des gezeigten '
           'Gebiets (OrganizationSettings.swift:198-200). Die Online-Ortsbestimmung ist im Datenmodell voreingestellt an (:197), der Einstieg verlangt aber eine '
           'ausdrückliche Wahl (OnboardingView.swift:43,81-86). Laut Apple muss der Entwickler von Apple erhobene Daten nicht im Datenschutz-Label angeben; das '
           'Manifest „keine erhobenen Daten“ ist damit stimmig.',
  gp='nicht vorgelegt; Gegenprüfung 2: Belege für Voreinstellungen und Zustimmung ergänzt'),
'B-19': dict(abh='E-11'),
'B-21': dict(
  typ='Lücke (belegt, vom Repo selbst genannt); Erfahrungen aus TestFlight nicht zugänglich',
  tatsache='Es gibt keine zugängliche Evidenz zu Laufzeit, Spitzen-RAM, Energie, Wärme und Hintergrundabschluss auf echten Geräten mit großen Mediatheken. Das '
           'Repo sagt selbst: „Nicht auf echten Geräten getestet“; synthetisch 100.000 Fotos (80 % nur in iCloud) in 54 s mit 563 MB Spitze auf dem Linux-Rechner '
           'der CI, ohne echte Bilderkennung. Auch die Kosten von fullfsync für das Journal sind auf dem Gerät ungemessen. Messmittel sind vorhanden: Der '
           'Diagnosebericht erfasst Akkuverbrauch, Wärme und MetricKit-Zahlen (docs/PRIVACY.md:239).',
  abh='E-6, E-10',
  aufwand='mittel; 0 EUR nur mit vorhandenen Geräten (iPhone SE 3. Gen., iPhone 18 Pro, zweites Gerät für den iCloud-Abgleich); eine Beschaffung wäre '
          'Eigentümerentscheidung',
  gp='Gegenprüfung 2: als belegte Lücke statt „nicht prüfbar“ eingeordnet; vorhandene Messmittel ergänzt'),
'B-27': dict(
  titel='T05 und T13 nennen blindes menschliches Urteil als Metrik; die Entscheidung vom 13.12. schließt manuelle Bild- und Filmprüfung als Abnahme aus',
  tatsache='T05 nennt blindes, unabhängiges menschliches Urteil mit Interrater-Übereinstimmung als zentrale Metrik (TEST_ARCHITECTURE_CONTRACT.md:10), T13 den blinden '
           'menschlichen Vergleich als eine von mehreren Metriken (:18). Die Entscheidung vom 13.12. entfernt manuelle Prüfung als Abnahmebedingung; eine technische '
           'Prüfung des fertigen Produkt- und Geräteverhaltens bleibt zulässig (REVIEWED_SAMPLE_PLAN.md:13). Öffentliche Bewertungen gibt es für Ästhetik teilweise, '
           'für Reisefilme kaum.',
  auswirkung='T05 hat derzeit keinen zulässigen Weg für seine zentrale Metrik; T13 kann sich auf technische Metriken stützen, verliert aber den Nutzervergleich.',
  quelle=f'{R}: governance/TEST_ARCHITECTURE_CONTRACT.md:10,18; governance/REVIEWED_SAMPLE_PLAN.md:9-13',
  gp='nicht vorgelegt; Gegenprüfung 2: T13 und REVIEWED_SAMPLE_PLAN.md:13 präzisiert'),
'B-28': dict(
  tatsache='Apple Fotos gruppiert Reisen systemseitig in Sammlungen und spielt Rückblick-Filme ab; iOS 27 ergänzt laut Fachpresse Verbesserungen der Album-Organisation, '
           'Stichwörter und Diashow als Video. Polarsteps bietet „Trip Reels“ mit „dynamic map flyovers“, FindPenguins „3D flyover videos“ kostenlos; beide arbeiten '
           'mit Konto, FindPenguins gibt im App Store mit dem Nutzer verknüpfte Standortdaten und Nutzerinhalte an. Albumist positioniert sich seit 01.12.2026 als '
           'Reise-App mit Reisefilm, Reisepass und Atlas, mit Analyse auf dem Gerät und ohne Konto (Kartenbilder lädt die App von Apple, B-17).',
  unsicherheit='Desk-Vergleich aus öffentlichen Seiten (abgerufen 13.12.2026), keine Bedienprüfung; Apple-Funktionen unterscheiden sich nach Region und Gerät; Relive '
               'und weitere Apps nur als Suchtreffer gesehen. Eine eigene Prüfung der Reise-Apps vom 01.12.2026 liegt außerhalb der Repositories (docs/DECISIONS.md:135 '
               'verweist auf fragen-pruefungen-2026-11-30/6-reise-apps.md) und wurde nicht eingesehen.',
  gp='nicht vorgelegt in Gegenprüfung 1; Gegenprüfung 2: Kennzeichnung als Desk-Vergleich bestätigt, Halbsatz zu „auf dem Gerät“ korrigiert'),
'B-29': dict(
  titel='Produktspezifikation hinter den Entscheidungen vom 01.12.; Abnahmekriterien stehen verteilt in TEST_PLAN.md, für den Reisepass kaum',
  schwere='niedrig (Reisepass: mittel)',
  quelle=f'{I}: docs/PRODUCT_SPEC.md:3-5,19-21,32-43 (letzte Änderung f017269, 20.11.2026); docs/DECISIONS.md:132,135,139,141,146 (E30-16, E30-17, E30-21, E30-23, '
         'E30-28); docs/TEST_PLAN.md:174-175,210,219-220,1039,1063-1067; Sources/AlbumistCore/Planning/QuickCreate.swift:3-7; CLAUDE.md (Umfangsausnahmen)',
  tatsache='PRODUCT_SPEC.md beschreibt Albumist als Album-Werkzeug, nennt „Rückblicke/Memories“ als Nicht-Ziel und kennt Reisefilm, Reisepass, Startseite „Reisen“ '
           'und Städte-Alben nicht; auch das Ein-Tipp-Anlegen ohne Vorschau (QuickCreate.swift:3-7, Entwurfsentscheidung 7B) fehlt, obwohl Ablauf 4 eine Vorschau '
           'beschreibt. Prüfbare Vorgaben mit Testnamen stehen dafür in docs/TEST_PLAN.md: Reisefilm 1063-1067, Reisen als Alben 219 (G26), Startseite „Reisen“ 220 '
           '(G27), Gratis-Filme und -Alben 174-175. Der Reisepass ist dort nur erwähnt (210, 1039). „Die ersten 10 Alben kostenlos“ widerspricht E30-21 nicht; '
           'Gratis-Filme kamen dazu (TEST_PLAN.md:174).',
  unsicherheit='Die Projektregel „die jüngere Entscheidung gilt“ löst den Widerspruch formal; DECISIONS.md nur per Suche gelesen.',
  auswirkung='Wer nur die Spezifikation liest (Tester, externe Prüfer), misst gegen ein veraltetes Soll; für den Reisepass fehlt ein prüfbares Soll.',
  abhilfe='PRODUCT_SPEC.md auf den Stand der Entscheidungen bringen oder je Umfangsausnahme auf die Zeile in TEST_PLAN.md verweisen; Nicht-Ziel „Rückblicke“ gegen '
          'den Reisefilm abgrenzen; Ein-Tipp-Anlegen in Ablauf 4 aufnehmen; prüfbare Kriterien für den Reisepass.',
  akzeptanz='Jede Umfangsausnahme hat ein Kriterium mit Testname (in der Spezifikation oder per Verweis); kein Nicht-Ziel widerspricht einer gültigen Entscheidung.',
  gp='nicht vorgelegt in Gegenprüfung 1; Gegenprüfung 2: „ohne Abnahmekriterien“ widerlegt (TEST_PLAN.md), auf „niedrig“ zurückgestuft'),
'B-30': dict(
  quelle=f'{I}: App/Albumist/Platform/VisionAnalyzer.swift:348 (laut Gegenprüfung 2 auch 336, 383-389: keine Revision gesetzt); '
         'Sources/AlbumistEngine/AnalysisPipeline.swift:295 (labelsVersion = 1, eigenes Schema); Gegenbelege: App/Albumist/Platform/DeviceInfo.swift:17 '
         '(iOS-Version im Diagnosebericht, nicht je Analyse); App/AlbumistTests/AlbumistAppTests.swift:34-37 (Begriffsliste gegen supportedIdentifiers); '
         'docs/AI_PIPELINE.md:44-48',
  tatsache='Die Schwellen beziehen sich auf Konfidenzen von Apples Klassifikator. Welche Vision-Revision eine Analyse erzeugt hat, wird nicht festgehalten; die '
           'iOS-Version steht nur im Diagnosebericht, nicht je Analyse; labelsVersion versioniert nur Albumists eigenes Schema. Ein Test prüft, dass die '
           'Begriffsliste nur bekannte Kennungen nutzt; das fängt entfernte Begriffe, nicht verschobene Konfidenzen.',
  unsicherheit='Ob Apple den Klassifikator innerhalb von iOS 27 ändert, ist unbekannt.',
  akzeptanz='Vision-Revision und iOS-Build je Analyse gespeichert; ein Test erkennt Verschiebungen der Konfidenzen auf einem festen Bildsatz über eine vorab '
            'festgelegte Grenze.',
  gp='nicht vorgelegt in Gegenprüfung 1; Gegenprüfung 2: Suchergebnis korrigiert (systemVersion im Diagnosebericht), Gegenbelege ergänzt'),
}
