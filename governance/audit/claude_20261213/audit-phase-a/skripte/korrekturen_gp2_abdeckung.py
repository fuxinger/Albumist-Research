# Korrekturen nach Gegenprüfung 2 für 04 (Suites) und 05 (Produktanforderungen); Index = Spalte im Tupel
S_U={
'T01':{2:'Teilroute vorhanden, nicht konfirmatorisch; der Hauptstand dekodiert nur Pillow-Formate und prüft Video und PDF nur über Hash und Größe (input_gate.py:48,59); der ungemergte automatische Pfad lehnt Video, PDF und Mehrbild ab (automated_input_preflight.py:35-36)'},
'T02':{2:'Teilroute, nicht konfirmatorisch; Apple Vision als prioritäre Familie genannt (METHODIK.md:21), aber ohne macOS- oder iOS-Laufzeit nicht ausführbar; keine zugelassenen Daten',
       8:'Frage F2: Kalibrierung (B-10) mit Revisionsangabe (B-30)'},
'T05':{2:'Zentrale Metrik ist blindes menschliches Urteil mit Interrater-Übereinstimmung (TEST_ARCHITECTURE_CONTRACT.md:10); als Abnahme seit 13.12. ausgeschlossen'},
'T08':{8:'Native Offline-Prüfung im Flugmodus (Masterbericht D.3); Nachfolger für CLGeocoder nach deprecations.json'},
'T09':{8:'Frage F1 (gleichrangig mit F2): synthetische Szenarien, Kennzahlen nur aggregiert und nur auf dem Gerät (E-9), Tester-Vergleich (B-28)'},
'T12':{2:'Hauptstand prüft Video nur über Hash und Größe, ohne Dekodierung (input_gate.py:48,59); der automatische Pfad lehnt Video ab',3:'K0–K1'},
'T13':{2:'Blinder menschlicher Vergleich als eine von mehreren Metriken (TEST_ARCHITECTURE_CONTRACT.md:18); technische Metriken bleiben zulässig (REVIEWED_SAMPLE_PLAN.md:13)',
       7:'Bildrate, Akku und Wärme auf dem iPhone SE; Nutzerurteil; Kriterien stehen in TEST_PLAN.md:1063-1067, nicht in der Spezifikation (B-29)'},
}
P_U={
'PA-04':{4:'Code gelesen und gegengeprüft (ChangePlan, ChangeExecutor, PhotoKitLibrary); PlanningExecutionTests; Ein-Tipp-Anlegen ohne Vorschau siehe AK-2'},
'PA-08':{4:'Online-Ortsbestimmung im Datenmodell voreingestellt an, der Einstieg verlangt eine ausdrückliche Wahl (OnboardingView.swift:43,81-86; OrganizationSettings.swift:197); Aufruf in SystemServices.swift:33-62; „Apples Karte verwenden“ voreingestellt an (OrganizationSettings.swift:198-200); Rest nicht im Detail geprüft'},
'PA-12':{2:'Kauf (Spezifikation: erste 10 Alben kostenlos; mit E30-21 kamen Gratis-Filme dazu, TEST_PLAN.md:174)',
         4:'Nie Freischaltung ohne verifizierte Transaktion (Purchases.swift:578-590,626-640); Testfreischaltung nur in DEBUG (Purchases.swift:165,201; UITestSupport.swift:9-17); Kauflogik (Gratis-Filme, Rückerstattung, Wiederherstellen, Familienfreigabe) nicht bewertet',
         5:'K1/K3 (zwei Merkmale)',6:'Bewertung der Kauflogik; Kauf und Wiederherstellen in Sandbox oder TestFlight auf dem Gerät',7:'Kauflogik in Phase B prüfen; D.3'},
'AK-1':{4:'Für Planoperationen bestätigt (ChangePlan.swift:18-28, PlanningExecutionTests); außerhalb der Planoperationen ein Löschpfad nur für eigene Beispielfotos und Erstellen von Demo-Fotos nur im Simulator (DemoLibrary.swift); kein statischer Wächter'},
'AK-2':{4:'Im gelesenen Umfang bestätigt: Planvorschau, iOS-Dialog beim Löschen, Kurzbefehl und Nachtlauf starten nur die Analyse (Shortcuts.swift:5-23; BackgroundWork.swift:10-27). Ein-Tipp-Anlegen auf Vorschlagskarten legt ein neues Album ohne Vorschau an, mit Banner „Widerrufen“, nicht für sensible Vorschläge (QuickCreate.swift:3-7,20-23). Laut Gegenprüfung 2 schreibt nur ChangeExecutor in die Mediathek (Quelltextsuche)',
        6:'Laufzeitnachweis; Spezifikation beschreibt das Ein-Tipp-Anlegen nicht',7:'Ablauf 4 der Spezifikation nachziehen (B-29); natives Szenario (D.3)',8:'B-29'},
'UA-1':{4:'Code vorhanden (21 Dateien), FilmProof-Tests; Kriterien mit Testnamen in TEST_PLAN.md:1063-1067, nicht in der Spezifikation; keine Gerätemessung; Nutzen gegenüber Alternativen unbelegt',6:'Gerätemessung, Tester-Urteil'},
'UA-2':{4:'Code vorhanden (4 Dateien); in TEST_PLAN.md nur erwähnt (210, 1039); Teilen-Tests nennen ihn (MapShareTests, SharePrivacyTests); nicht im Detail geprüft',6:'prüfbare Kriterien'},
'UA-3':{4:'Startseite „Reisen“ und Film-Angebot als G27 in TEST_PLAN.md:220; im Code referenziert (Shortcuts.swift:22); nicht im Detail geprüft',6:'Verweis aus der Spezifikation'},
'UA-4':{4:'Als G26 in TEST_PLAN.md:219 (E30-23); Code nicht geprüft',6:'Codeprüfung'},
}
