import csv, json, collections
OUT='/mnt/project-files/audit-phase-a'
E=json.load(open('/home/claude/audit_work/pin/research/testsuite/master10k/expanded_test_coverage.json'))
n=collections.Counter(t for e in E['entries'] for t in e['tasks'])
S=[
('T01','Import/Formate','Teilroute vorhanden, nicht konfirmatorisch; Tore dekodieren nur Pillow-Formate, Video/PDF/Mehrbild werden abgelehnt','K1–K2',
 'PhotoKit-Metadaten (Datum, Ort, Medientyp, Untertypen inkl. Serien); Analyse auf Vorschaubildern; iCloud-Downloads optional; Videos werden nicht geladen',
 'App/Albumist/Platform/PhotoKitLibrary.swift:341-364; docs/AI_PIPELINE.md; docs/KNOWN_LIMITATIONS.md:258,472-474','K3 (synthetische Mediatheken, Simulator und Linux)',
 'Formatmatrix auf dem Gerät (HEIC, ProRAW, Live Photo, Kinomodus, Bildschirmfotos); große iCloud-optimierte Mediathek','Native Formatmatrix (B-12) und Gerätemessung (B-21)','B-12, B-21'),
('T02','Objekt/Szene','Teilroute, nicht konfirmatorisch; Apple-Vision-Arm eingeplant, zuletzt gereiht, ohne macOS-Laufzeit; keine zugelassenen Daten','K1',
 'Apple Vision ClassifyImageRequest; Themen ab 0,8/0,55/0,35 und 15 Fotos; optional FoundationModels für Satzsuche und Namen','docs/AI_PIPELINE.md:4-10,39-48; App/Albumist/Platform/VisionAnalyzer.swift',
 'K3 (synthetisch; Schwellen nicht an echten Fotos gemessen)','Precision/Recall je Thema auf zulässigen echten Fotos; Modellrevision','Kalibrierung (B-10) mit Revisionsangabe (B-30)','B-01, B-02, B-10, B-30'),
('T03','Ähnlichkeit/Duplikate/Gruppen','Teilroute, nicht konfirmatorisch; großer Kandidatenpool (Embeddings, Hashes)','K1',
 'Serien über PHAsset.burstIdentifier; keine visuelle Nah-Duplikat-Erkennung im Produkt; „Duplikate löschen“ ist Nicht-Ziel; Vision-FeaturePrint nur in einer Testsonde',
 'Sources/AlbumistCore/Domain/MediaAsset.swift:46,64; App/Albumist/Platform/PhotoKitLibrary.swift:341; docs/PRODUCT_SPEC.md:41; App/AlbumistTests/FilmProof/FilmProofTests+Probes.swift:43',
 'K3 (Serien); K0 (visuelle Ähnlichkeit)','Produktbedarf für v1 nicht belegt','Forschungs-T03 nur bei Produktbedarf (E-2); einfachste Alternative für 1.1: Vision-FeaturePrint auf dem Gerät','B-11'),
('T04','Technische Qualität','Teilroute, nicht konfirmatorisch; IQA-PyTorch blockiert (POOL-233)','K1',
 'Apple CalculateImageAestheticsScoresRequest (Gesamtwert, Nützlichkeitsbild)','App/Albumist/Platform/VisionAnalyzer.swift:348','K3',
 'Validierung, ob der Wert Titelbilder und Nützlichkeitsbilder auf echten Fotos richtig trifft','Mit B-10 mitkalibrieren; veröffentlichte IQA-Referenzen nur mit geklärter Lizenz','B-10, B-24'),
('T05','Ästhetik','Primärmetrik ist blindes menschliches Urteil (TEST_ARCHITECTURE_CONTRACT.md:10); nach der Entscheidung vom 13.12. nicht zulässig','K0–K1',
 'Wie T04 (Wahl der Titelbilder)','App/Albumist/Platform/VisionAnalyzer.swift:348','K3','Zulässiger Validierungsweg','Eigentümerentscheidung E-9','B-27'),
('T06','Dokumente','Teilroute, nicht konfirmatorisch','K1',
 'DocumentAnalyzer (Text und Barcodes), TextMinimizer (gespeicherter Text minimiert), Bildschirmfotos nach Inhalt',
 'Sources/AlbumistCore/Analysis/DocumentAnalyzer.swift; Sources/AlbumistCore/Analysis/TextMinimizer.swift; Tests/AlbumistCoreTests/TextMinimizerSecretTests.swift; docs/KNOWN_LIMITATIONS.md:268-396',
 'K3','Trefferquote der Dokument-Alben auf echten Dokumentfotos','B-10 mit lizenzklaren öffentlichen Dokumentdaten','B-02, B-10'),
('T07','OCR/Layout','Teilroute; T07-Pilotdokumente vom 13.12. im Repo (nicht gelesen); OCR-Erweiterung um 97 Seiten laut privatem Beleg nur „submitted“','K1 (Ausführung unbelegt)',
 'Apple RecognizeTextRequest; Text minimiert gespeichert; Suche findet Text auf Bildschirmfotos','App/Albumist/Platform/VisionAnalyzer.swift; docs/PRODUCT_SPEC.md:26-27','K3',
 'Erkennungsrate auf echten Bildschirmfotos und Dokumenten; Ausführungsbeleg der Forschung','Belegindex (B-20), danach B-10','B-10, B-20'),
('T08','Orte','Teilroute, nicht konfirmatorisch','K1',
 'GPS aus Metadaten; häufige Orte vom Nutzer benannt; optionale Online-Ortsbestimmung mit CLGeocoder (veraltet, in deprecations.json gelistet); Kartenausschnitte von Apple; keine visuelle Ortserkennung',
 'App/Albumist/Platform/SystemServices.swift:33-62; .github/deprecations.json; docs/PRIVACY.md; docs/KNOWN_LIMITATIONS.md:221-255','K3',
 'Offline-Verhalten und Ortsnamen auf dem Gerät; Nachfolger für CLGeocoder','Native Offline-Prüfung im Flugmodus (Masterbericht D.3)','B-17, B-21'),
('T09','Ereignisse/Reisen','Teilroute, nicht konfirmatorisch; keine echten Reise-Referenzen','K1',
 'Reisen-Erkennung mit Zuhause-Regeln (Nächte, 36 Stunden), Reise-Werkstatt, Startseite „Reisen“','docs/KNOWN_LIMITATIONS.md:149-163,532-534; docs/DECISIONS.md:135','K3',
 'Trefferquote an echten Mediatheken; Vergleich mit Apples Reisen-Sammlungen','Tester-Vergleich (B-28); Kennzahlen nur aggregiert und nur auf dem Gerät','B-21, B-28'),
('T10','Alben','Teilroute, nicht konfirmatorisch','K1',
 'Geschlossene Operationsmenge; Anlegen nur nach Bestätigung; Rückgängig mit Guards; Journal; Abgleich mit vorhandenen Alben',
 'Sources/AlbumistCore/Planning/ChangePlan.swift:18-28; Sources/AlbumistCore/Execution/ChangeExecutor.swift:735-830,1225-1300; App/Albumist/Platform/PhotoKitLibrary.swift:600-890; Tests/AlbumistCoreTests/PlanningExecutionTests.swift; Tests/AlbumistCoreTests/MatchingTests.swift',
 'K3 plus Codeprüfung (gegengeprüft)','Rückgängig Ende-zu-Ende mit iCloud-Fotos auf dem Gerät; statischer Wächter; Sicherung und Wiederherstellung auf neuem iPhone ungetestet (KNOWN_LIMITATIONS.md:527-531)',
 'Wächter (B-14); natives Rückgängig-Szenario (D.3)','B-14, B-15, B-16'),
('T11','Suche','Teilroute, nicht konfirmatorisch','K1',
 'Suche über Labels ab 0,5 (Himmel und Ähnliches ab 0,9, ungemessen), Orte, Namen, Text; Satzsuche optional mit Apple Intelligence',
 'docs/AI_PIPELINE.md:11,44-48; docs/KNOWN_LIMITATIONS.md:397-404; App/AlbumistUITests/SearchUITests.swift','K3; ein Atlas-Suchtest nur meldend',
 'Precision@k auf echten Fotos; Atlas-Suchtest hart grün','B-10; Eintrag test1b beheben (B-13)','B-10, B-13, B-30'),
('T12','Video','Tore lehnen Video ab','K0','Videos werden nicht geladen oder analysiert (nur Metadaten)','docs/AI_PIPELINE.md','K0 (nicht im Umfang von v1)','-',
 'Forschungs-T12 bis zu einer Produktentscheidung zurückstellen (E-2)','B-11, B-12'),
('T13','Film','Primärmetrik ist blindes menschliches Urteil (TEST_ARCHITECTURE_CONTRACT.md:18); nach dem 13.12. nicht zulässig','K0–K1',
 'Reisefilm mit 3D-Karte und Kamerafahrt; Bildauswahl mit Saliency; Grenzen der 3D-Karte auf dem Mac gemessen (02.12.2026)',
 'App/Albumist/Map/World/Film/FilmPictures.swift:356; docs/KNOWN_LIMITATIONS.md:164-220; App/AlbumistTests/FilmProof/; docs/DECISIONS.md:132','K3 (Simulator, Mac); keine Gerätemessung',
 'Bildrate, Akku und Wärme auf dem iPhone SE; Nutzerurteil; Abnahmekriterien (B-29)','Gerätemessung (D.3), Tester-Vergleich (B-28), Validierungsweg (E-9)','B-21, B-27, B-28, B-29'),
('T14','Lebenszyklus/Ressourcen/native Qualität','Teilroute, nicht konfirmatorisch; nur Linux-Proxys','K2',
 'Etappen-Analyse; Pause bei Wärme, Stromsparmodus und niedrigem Akku; Hintergrundlauf; Journal mit synchronous=FULL ohne fullfsync',
 'docs/PRODUCT_SPEC.md:11-13; docs/KNOWN_LIMITATIONS.md:472-474,513-520; App/AlbumistUITests/DeviceConditionUITests.swift; .github/ui-report-only.json',
 'K2/K3 (100.000 synthetische Fotos auf Linux in 54 s, 563 MB, ohne Bilderkennung)','Alle Gerätemessungen','Natives Protokoll (D.3)','B-13, B-21'),
]
import sys; sys.path.insert(0,'/home/claude/audit_work/scripts'); import korrekturen_gp2_abdeckung as K
def ov(rows,U):
    out=[]
    for r in rows:
        r=list(r)
        for i,v in U.get(r[0],{}).items(): r[i]=v
        out.append(tuple(r))
    return out
S=ov(S,K.S_U)
with open(f'{OUT}/04_suites_T01_T14.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh); w.writerow(['suite','name','forschung_verpflichtungen','wiss_bestaetigt','forschung_stand','forschung_evidenzklasse','produkt_umsetzung','produkt_primaerquellen',
        'produkt_evidenzklasse','fehlende_nachweise','naechste_pruefung','befunde','forschung_primaerquellen'])
    for s in S: w.writerow([s[0],s[1],n[s[0]],0,*s[2:],f"governance/TEST_ARCHITECTURE_CONTRACT.md:{5+int(s[0][1:])}; research/testsuite/master10k/expanded_test_coverage.json (Aufgabenprofil {s[0]}); 03_verpflichtungen_1876.csv"])
assert sum(n.values())==1876 and len(S)==14
P=[
('PA-01','Ablauf','Erster Start: Versprechen, Bereiche, Fotozugriff (voll, begrenzt, abgelehnt), Zeitraum','docs/PRODUCT_SPEC.md:8-10','UI-Tests vorhanden (AlbumistFlowUITests, AlbumistLockedUITests); nicht im Detail gelesen','K3','Durchlauf auf dem Gerät mit begrenztem Fotozugriff','Nativer Durchlauf (D.3)','B-21'),
('PA-02','Ablauf','Analyse in Etappen; Pause bei Wärme, Stromsparmodus, niedrigem Akku; Fortsetzung; nächtlicher Hintergrundlauf','docs/PRODUCT_SPEC.md:11-13','DeviceConditionUITests (8 Tests, test03 nur meldend), PipelineTests, DeviceConditionRunTests','K3','Gerätemessung; test03 hart grün','D.3; B-13','B-13, B-21'),
('PA-03','Ablauf','Vorschläge prüfen; „Alle sicheren übernehmen“ nur wahrscheinliche, nicht sensible Vorschläge','docs/PRODUCT_SPEC.md:14-18','UI-Tests vorhanden; Auswahlregel nicht im Code geprüft','K3','Codeprüfung der Auswahlregel','Regel gegen Code und Tests lesen (Phase A nicht erfolgt)','-'),
('PA-04','Ablauf','Vorschau, Anlegen, Rückgängig; Garantie „0 Originale gelöscht, 0 Kopien“','docs/PRODUCT_SPEC.md:19-21','Code gelesen und gegengeprüft (ChangePlan, ChangeExecutor, PhotoKitLibrary); PlanningExecutionTests','K3 plus Code','Rückgängig auf dem Gerät mit iCloud-Fotos','D.3; Wächter B-14','B-14, B-15'),
('PA-05','Ablauf','Mediathek nach Status; Fotos ignorieren','docs/PRODUCT_SPEC.md:22-23','PhotoGridUITests (3 Tests); nicht im Detail geprüft','K3','-','Bei Bedarf in Phase B','-'),
('PA-06','Ablauf','Alben: Hinweis auf sehr ähnliche Alben, Zusammenführen ergänzt das größte, löscht keine','docs/PRODUCT_SPEC.md:24-25','MatchingTests vorhanden; docs/ALBUM_MATCHING.md nicht gelesen','K3','Abgleich Regel gegen Code','ALBUM_MATCHING.md gegen Code lesen','-'),
('PA-07','Ablauf','Suche mit natürlicher Eingabe inkl. Text auf Bildschirmfotos','docs/PRODUCT_SPEC.md:26-27','SearchUITests (1 Test); Atlas-Suchtest nur meldend; Schwellen ungemessen','K3','Precision@k auf echten Fotos','B-10, B-13','B-10, B-13, B-30'),
('PA-08','Ablauf','Einstellungen inkl. Datenschutz-Schalter (Online-Ortsbestimmung, iCloud-Downloads, Mobilfunk), Verlauf, Neuaufbau, Vollversion','docs/PRODUCT_SPEC.md:28-30','Online-Ortsbestimmung nur bei Zustimmung (SystemServices.swift:33-62); Rest nicht im Detail geprüft','K1/K3','Offline-Prüfung auf dem Gerät','D.3','B-17'),
('PA-09','Funktion','Kurzbefehl „Neue Fotos sortieren“','docs/PRODUCT_SPEC.md:36','Startet nur die Analyse; ändert nichts ohne Bestätigung (App/Albumist/App/Shortcuts.swift:5-23)','K1 (Code)','-','-','-'),
('PA-10','Funktion','Teilbarer Reise-Atlas','docs/PRODUCT_SPEC.md:36','Code vorhanden (20 Dateien), WorldMapUITests (1 Test); Inhalt des geteilten Bildes nicht geprüft','K3','Welche Metadaten das geteilte Bild trägt','Export-Inhalt prüfen (Phase B)','-'),
('PA-11','Funktion','Optional Apple Intelligence (Satzsuche, Namensvorschläge)','docs/PRODUCT_SPEC.md:37','SystemLanguageModel in einer Datei; auf dem Gerät; nicht im Detail geprüft','K3','-','-','-'),
('PA-12','Funktion','Kauf (Spezifikation: erste 10 Alben kostenlos; neu entschieden mit E30-21)','docs/PRODUCT_SPEC.md:37-38; docs/DECISIONS.md:139','Nur verifizierte Transaktionen; Testfreischaltung nur in DEBUG (Purchases.swift, UITestSupport.swift)','K3 plus Code','Kauf und Wiederherstellen in Sandbox oder TestFlight auf dem Gerät; Spezifikation veraltet','D.3; B-29','B-29'),
('PA-13','Nicht-Ziel','Kein Cleaner, kein Löschen von Duplikaten, keine Rückblicke, keine Fotobücher, kein Cloud-Upload, keine Bearbeitung von Originalen; Personen später','docs/PRODUCT_SPEC.md:40-43','Konsistent mit geschlossener Operationsmenge; „Rückblicke“ kollidiert mit dem Reisefilm; Personen ausgeblendet (KNOWN_LIMITATIONS.md:259)','K1','Abgrenzung Reisefilm','B-29','B-29'),
('AK-1','Abnahmekriterium','Keine Operation kann Originale löschen, verändern oder kopieren','docs/PRODUCT_SPEC.md:46-47','Für Planoperationen bestätigt (ChangePlan.swift:18-28, PlanningExecutionTests); außerhalb der Planoperationen ein Löschpfad nur für eigene Beispielfotos; kein statischer Wächter','K3 plus Code (gegengeprüft)','Wächter in CI','B-14','B-14, B-16'),
('AK-2','Abnahmekriterium','Ohne Bestätigung ändert Albumist nichts an der Mediathek','docs/PRODUCT_SPEC.md:48','Im gelesenen Umfang bestätigt (Planvorschau, iOS-Dialog beim Löschen, Kurzbefehl nur Analyse); Hintergrundlauf nicht im Code geprüft','K1/K3','Hintergrundlauf auf Schreibzugriffe prüfen','Wächter B-14 deckt das statisch ab','B-14'),
('AK-3','Abnahmekriterium','Jeder ausgeführte Plan ist rückgängig machbar, soweit der Nutzer die Alben nicht selbst geändert hat','docs/PRODUCT_SPEC.md:49-50','UndoPlanner mit Guards; Grenzen dokumentiert (KNOWN_LIMITATIONS.md:475-512); Altplan-Hypothese','K3 plus Code','Altplan-Fixture-Test; Gerät','B-15; D.3','B-15'),
('AK-4','Abnahmekriterium','Vorhandene passende Alben werden ergänzt statt dupliziert','docs/PRODUCT_SPEC.md:51','MatchingTests vorhanden','K3','Regel gegen Code','ALBUM_MATCHING.md lesen','-'),
('AK-5','Abnahmekriterium','Analyse ist unterbrechbar und fortsetzbar','docs/PRODUCT_SPEC.md:52','PipelineTests, DeviceConditionRunTests, DeviceConditionUITests; test03 nur meldend','K3','Gerät; test03 hart grün','D.3; B-13','B-13, B-21'),
('AK-6','Abnahmekriterium','Keine Daten verlassen das Gerät außer Koordinaten für die optionale Ortsbestimmung','docs/PRODUCT_SPEC.md:53','Keine eigene Netzwerkkommunikation gefunden (Muster-Scan); PRIVACY.md nennt mehr Flüsse (Kartenausschnitte, iCloud, StoreKit)','K1','Angleichung von Spezifikation und PRIVACY.md','B-17','B-17'),
('UA-1','Umfangsausnahme','Reisefilm und Film-Angebot (A91, A92; E30-16)','CLAUDE.md; docs/DECISIONS.md:132','Code vorhanden (21 Dateien), FilmProof-Tests; keine Abnahmekriterien; keine Gerätemessung; Nutzen gegenüber Alternativen unbelegt','K3','Gerätemessung, Tester-Urteil, Abnahmekriterien','D.3; B-28; B-29','B-21, B-28, B-29'),
('UA-2','Umfangsausnahme','Reisepass (A93; E30-16, E30-40)','CLAUDE.md; docs/DECISIONS.md:132,159','Code vorhanden (4 Dateien); nicht im Detail geprüft','K3 (vermutet)','Abnahmekriterien','B-29','B-29'),
('UA-3','Umfangsausnahme','Startseite „Reisen“, Store-Seite, Album am Filmende (A95–A97; E30-17)','CLAUDE.md; docs/DECISIONS.md:135','Startseite „Reisen“ im Code referenziert (Shortcuts.swift:22); sonst nicht geprüft','K1','Abnahmekriterien','B-29','B-29'),
('UA-4','Umfangsausnahme','Reisen als eigene Alben, Land als Ordner, Städte-Alben ab Werk (A102; E30-23)','CLAUDE.md','Muster-Treffer in 1 Datei; nicht geprüft','K1 (vermutet)','Codeprüfung und Abnahmekriterien','Phase B','B-29'),
('UA-5','Umfangsausnahme','Neueste Technik: Liquid Glass, Ortsnamen, Skills (A78–A80; E30-12)','CLAUDE.md','Nicht geprüft; CLGeocoder als veraltet gelistet','K0 (in Phase A)','Bildschirmfotos aus CI, Abgleich mit deprecations.json','Phase B','-'),
('UA-6','Umfangsausnahme','Teilen als Video nur nach Mac-Test und Tester-Test (A94)','CLAUDE.md','Nicht geprüft','K0 (in Phase A)','Nachweis des Tests','Phase B','-'),
]
P=ov(P,K.P_U)
with open(f'{OUT}/05_produktanforderungen.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh); w.writerow(['anforderung_id','art','anforderung','quelle_soll','stand_und_beleg','evidenzklasse','fehlende_nachweise','naechste_pruefung','befunde'])
    w.writerows(P)
print('suites',len(S),'produkt',len(P), dict(n))
