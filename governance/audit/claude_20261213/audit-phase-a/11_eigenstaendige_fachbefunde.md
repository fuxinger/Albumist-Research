# Albumist Master-Audit Phase A: Eigenständige fachliche Befunde je Strang

Stand 13.12.2026. Erzeugt von `skripte/einfrieren.py` aus `06_befundregister.json` und `07_masterbericht.md` (B.4, C). Jeder Befund steht mit seiner beobachteten Tatsache einmal unter seinem Hauptstrang (erster Buchstabe im Feld `bereich`) und unter weiteren Strängen als Verweis. Quelle, Unsicherheit, Auswirkungen, Alternativen, Abhilfe, Akzeptanzkriterium, Abhängigkeit und Aufwand stehen im Register. Keine Aussage erreicht K4 oder höher; daraus folgt keine Freigabe.

## A Produktstrategie, Innovation

Bewertungen im Masterbericht: A, D.2, D.5.

**Befunde (Hauptstrang)**

- **B-10** (hoch, P1, Risiko oder Lücke (belegt)): Schwellen der Bilderkennung nie an echten Fotos gemessen; Kalibrierung mit Original und Apple Vision ist eingeplant, aber ohne Laufzeit nicht ausführbar. Die App nutzt nur Apple Vision und optional FoundationModels. Ihre Schwellen (0,8/0,55/0,35; 15 Fotos; Suche 0,5 und 0,9) sind nur an synthetischen Bibliotheken getestet; der Wert 0,9 ist laut Doku ausdrücklich nicht an echten Fotos gemessen. Die Forschung nennt Apple Vision/Core ML als prioritäre Familie und sieht das unveränderte Original als Arm A vor, hat dafür aber keine macOS- oder iOS-Laufzeit; ausgeführt ist nichts. Wegen des Umfangsstopps (Entscheidung 12) kann v1 keine neuen Modelle aufnehmen; Ergebnisse können dort nur Schwellen und Regeln ändern.
- **B-11** (hoch, P1, Hypothese): Pflichtumfang der Forschung mit kostenloser Rechenleistung auf absehbare Zeit nicht erreichbar. Verlangt sind 477 Kandidaten über alle zutreffenden der 14 Aufgaben, jede zulässige Variante auf dem vollen gemeinsamen Korpus, drei Runden mit neuen unabhängigen Holdouts, 0 EUR und keine manuelle Prüfung.
- **B-28** (mittel, P2, Hypothese): Mehrwert gegenüber eingebauten Fotos-Funktionen und Reise-Apps mit 3D-Flugvideos unbelegt. Apple Fotos gruppiert Reisen systemseitig in Sammlungen und spielt Rückblick-Filme ab; iOS 27 ergänzt laut Fachpresse Verbesserungen der Album-Organisation, Stichwörter und Diashow als Video. Polarsteps bietet „Trip Reels“ mit „dynamic map flyovers“, FindPenguins „3D flyover videos“ kostenlos; beide arbeiten mit Konto, FindPenguins gibt im App Store mit dem Nutzer verknüpfte Standortdaten und Nutzerinhalte an. Albumist positioniert sich seit 01.12.2026 als Reise-App mit Reisefilm, Reisepass und Atlas, mit Analyse auf dem Gerät und ohne Konto (Kartenbilder lädt die App von Apple, B-17).
- **B-29** (niedrig, P2 (vor dem Release-Kandidaten), Fehler oder Widerspruch (belegt)): Produktspezifikation hinter den Entscheidungen vom 01.12.; Abnahmekriterien stehen verteilt in TEST_PLAN.md, für den Reisepass kaum. PRODUCT_SPEC.md beschreibt Albumist als Album-Werkzeug, nennt „Rückblicke/Memories“ als Nicht-Ziel und kennt Reisefilm, Reisepass, Startseite „Reisen“ und Städte-Alben nicht; auch das Ein-Tipp-Anlegen ohne Vorschau (QuickCreate.swift:3-7, Entwurfsentscheidung 7B) fehlt, obwohl Ablauf 4 eine Vorschau beschreibt. Prüfbare Vorgaben mit Testnamen stehen dafür in docs/TEST_PLAN.md: Reisefilm 1063-1067, Reisen als Alben 219 (G26), Startseite „Reisen“ 220 (G27), Gratis-Filme und -Alben 174-175. Der Reisepass ist dort nur erwähnt (210, 1039). „Die ersten 10 Alben kostenlos“ widerspricht E30-21 nicht; Gratis-Filme kamen dazu (TEST_PLAN.md:174).

**Befunde aus anderen Strängen mit Bezug**

- B-17 (niedrig, P3): Abnahmekriterium zum Datenabfluss enger als das tatsächliche, offengelegte Verhalten

## B iOS, Swift, Architektur

Bewertungen im Masterbericht: B.3, D.3, D.4.

**Befunde (Hauptstrang)**

- **B-15** (niedrig, P3, Hypothese): Undo eines gespeicherten Altplans ohne deleteGuards könnte ein vom Nutzer ergänztes Album entfernen. Ohne deleteGuards entfällt die kept-Logik und expected ist der aktuelle Inhalt; ein inzwischen ergänztes Album ginge als Container (Medien bleiben, iOS fragt, Mitglieder werden protokolliert). Heutige Planer setzen Guards. deleteCollection(_:) wird von keinem Produktcode aufgerufen und prüft Albuminhalte nicht.
- **B-21** (hoch, P1, Risiko oder Lücke (belegt)): Keine zugängliche native Gerätemessung (Zeit, RAM, Energie, Wärme, Hintergrund). Es gibt keine zugängliche Evidenz zu Laufzeit, Spitzen-RAM, Energie, Wärme und Hintergrundabschluss auf echten Geräten mit großen Mediatheken. Das Repo sagt selbst: „Nicht auf echten Geräten getestet“; synthetisch 100.000 Fotos (80 % nur in iCloud) in 54 s mit 563 MB Spitze auf dem Linux-Rechner der CI, ohne echte Bilderkennung. Auch die Kosten von fullfsync für das Journal sind auf dem Gerät ungemessen. Messmittel sind vorhanden: Der Diagnosebericht erfasst Akkuverbrauch, Wärme und MetricKit-Zahlen (docs/PRIVACY.md:239).

**Befunde aus anderen Strängen mit Bezug**

- B-13 (mittel, P2): Grünes UI-Urteil mit zwei Tests auf „nur melden“
- B-30 (mittel, P2): Stand der Vision-Modelle weder festgelegt noch protokolliert

**Positive Befunde**

- **S-08 Abwärtskompatibilität.** Upgrade-Tests mit Datenbanken älterer Builds (Fixtures `UpdateFromBuild41`, `…48`).
- S-01 Fotoschutz-Architektur (siehe Strang G)

## C Wissenschaft, Algorithmen, KI, Hybride

Bewertungen im Masterbericht: D.1, D.2.

**Befunde (Hauptstrang)**

- **B-01** (kritisch, P0, Risiko oder Lücke (belegt)): Keine wissenschaftlich bestätigte Verpflichtung, keine zugelassenen natürlichen Fotos. 0 von 1.876 Verpflichtungen und 0 von 53 Roadmap-Paketen sind wissenschaftlich bestätigt oder abgeschlossen. Nach automatischer Filterung bleiben laut privatem Beleg 14.344 Kandidaten, zugelassen ist kein natürliches Foto.
- **B-12** (mittel, P2, Risiko oder Lücke (belegt)): iPhone-typische Formate in den Forschungs-Toren nicht abdeckbar. Die Tore dekodieren nur Pillow-Formate; HEIC/HEIF, ProRAW/DNG, Live-Photo-Paare, MPO, Video und PDF werden nicht dekodiert oder abgelehnt.
- **B-27** (mittel, P1 (Klärung), Fehler oder Widerspruch (belegt)): T05 und T13 nennen blindes menschliches Urteil als Metrik; die Entscheidung vom 13.12. schließt manuelle Bild- und Filmprüfung als Abnahme aus. T05 nennt blindes, unabhängiges menschliches Urteil mit Interrater-Übereinstimmung als zentrale Metrik (TEST_ARCHITECTURE_CONTRACT.md:10), T13 den blinden menschlichen Vergleich als eine von mehreren Metriken (:18). Die Entscheidung vom 13.12. entfernt manuelle Prüfung als Abnahmebedingung; eine technische Prüfung des fertigen Produkt- und Geräteverhaltens bleibt zulässig (REVIEWED_SAMPLE_PLAN.md:13). Öffentliche Bewertungen gibt es für Ästhetik teilweise, für Reisefilme kaum.
- **B-30** (mittel, P2, Risiko oder Lücke (belegt)): Stand der Vision-Modelle weder festgelegt noch protokolliert. Die Schwellen beziehen sich auf Konfidenzen von Apples Klassifikator. Welche Vision-Revision eine Analyse erzeugt hat, wird nicht festgehalten; die iOS-Version steht nur im Diagnosebericht, nicht je Analyse; labelsVersion versioniert nur Albumists eigenes Schema. Ein Test prüft, dass die Begriffsliste nur bekannte Kennungen nutzt; das fängt entfernte Begriffe, nicht verschobene Konfidenzen.

**Befunde aus anderen Strängen mit Bezug**

- B-10 (hoch, P1): Schwellen der Bilderkennung nie an echten Fotos gemessen; Kalibrierung mit Original und Apple Vision ist eingeplant, aber ohne Laufzeit nicht ausführbar
- B-11 (hoch, P1): Pflichtumfang der Forschung mit kostenloser Rechenleistung auf absehbare Zeit nicht erreichbar

## D Daten, Rechte, Referenzen, Statistik

Bewertungen im Masterbericht: D.1.

**Befunde (Hauptstrang)**

- **B-02** (hoch, P0 (Entscheidung), P1 (Umsetzung), Risiko oder Lücke (belegt)): Kein implementierter Weg zu einem positiven Datenschutz-Nachweis für natürliche Fotos. Seit der Entscheidung vom 13.12.2026 (keine manuelle Prüfung) und der Regel, dass Schweigen eines Detektors keine Einwilligung ist, gibt es keinen implementierten Producer für die drei erlaubten Datenschutz-Grundlagen (publisher_nonpersonal_scope, verified_consent_scope, validated_nonpersonal_transformation).
- **B-23** (niedrig, P3, Risiko oder Lücke (belegt)): Öffentliche Forschungsmedien: Lizenzen erfasst, Namensnennung je Datei nicht geprüft. Alle 135 Mediendateien stehen in Manifesten mit Lizenzangabe (ABO CC BY 4.0, an der Primärquelle bestätigt; libphash CC0/gemeinfrei; Commons CC BY-SA/gemeinfrei; MDN CC0; PlantVillage laut Manifest). Die README sagt „Individual rights pending“.
- **B-24** (mittel, P2, Risiko oder Lücke (belegt)): Rechte für rund 90 % der Kandidaten offen; vorhandene Sperren stimmen mit Primärquellen. Für TinyCLIP, DINOv2, SigLIP2 und torchvision gibt es Lizenz- und Hash-Pins; für rund 90 % der Pool-Einträge ist die Rechteprüfung offen. Die Sperre für MobileCLIP2 passt zur Primärquelle (Lizenzkennung apple-amlr).

**Befunde aus anderen Strängen mit Bezug**

- B-01 (kritisch, P0): Keine wissenschaftlich bestätigte Verpflichtung, keine zugelassenen natürlichen Fotos
- B-12 (mittel, P2): iPhone-typische Formate in den Forschungs-Toren nicht abdeckbar

## E Testarchitektur, Evidenz

Bewertungen im Masterbericht: B.1, B.2, C.

**Befunde (Hauptstrang)**

- **B-03** (hoch, P1, Fehler oder Widerspruch (belegt)): Forschungs-Tore ohne unabhängigen Vertrauensanker. Alle Freigaben sind selbst gesetzte Strings, Booleans oder CLI-Schalter. Der Startvertrag liefert alle Hashes selbst und ist nirgends verankert; Mindestmengen setzt das Manifest selbst (größer 0). Der neue automatische Pfad bindet an deklarierte producer_sha256 ohne Besitz- oder Ausführungsnachweis; der frühere HMAC-Pfad beweist nur Schlüsselbesitz, die Schlüssel reicht der Koordinator herein.
- **B-07** (hoch, P2 (zwingend vor Runde 2), Fehler oder Widerspruch (belegt)): Holdout-Frische nur per Datei-Hash; Holdout nicht an Korpus gebunden; „reuse“ ungebunden. „Frisch“ heißt nur: anderer Datei-Hash plus String „approved“. Das Holdout-Manifest wird weder geparst noch an das ausgewertete Korpus gebunden; dasselbe Korpus samt Holdout-Zeilen könnte in Runde 2 und 3 erneut laufen. „reuse“ verlangt nur Begründung und Evidenz-Hash, ohne Verweis auf ein früheres Ergebnis und ohne Methodenidentität.
- **B-08** (niedrig, P3, Risiko oder Lücke (belegt)): Mindestzahl neuer Methoden über selbst deklarierte Fingerabdrücke. „Mindestens 10 neue Methoden“ wird über frei gesetzte method_identity_sha256 gezählt; Varianten können die Zahl aufblähen.
- **B-13** (mittel, P2, Risiko oder Lücke (belegt)): Grünes UI-Urteil mit zwei Tests auf „nur melden“. „UI verdict (full)“ auf dem Tree von cca53fa ist grün, während test03_BackgroundExpiryAndRelaunchContinue und test1b_AtlasLibrarySearch nur melden. Geduldet wird bei test03 nur langsames Laden nach dem Neustart (23 bis 80 s im Simulator); die Fortsetzungsprüfungen bleiben hart, ein Kerntest existiert. Im zitierten Lauf (Kopf 0264697) waren laut Gegenprüfung 2 alle UI-Gruppen grün; die geduldeten Fehler traten dort nicht auf. Das Feld „since“ enthält Freitext hinter dem Datum.
- **B-14** (mittel, P1, Risiko oder Lücke (belegt)): Kein statischer Wächter für den Fotoschutz; CodeQL sieht das App-Target nicht. Swift-CodeQL läuft nur nächtlich, nur für das Kernpaket, Funde blockieren nicht; App/Albumist mit allen PhotoKit-Schreibzugriffen bleibt unanalysiert. Ein neuer Lösch- oder Änderungsaufruf fiele nur im Review oder in Verhaltenstests auf.
- **B-20** (hoch, P1, nicht prüfbar): Ausführungs- und Gerätebelege nicht zugänglich. Der datensparsame Belegindex lag nicht vor; private Quittungen und Rohberichte (Oracle, Deepnote, Kaggle, ChatGPT-Automationen), TestFlight und MetricKit sind nicht zugänglich. Alle Ausführungsbehauptungen der Forschung (etwa 21.828 zu 14.344 Kandidaten, OCR 97 Seiten „submitted“) und alle Gerätemessungen sind ungeprüft.
- **B-22** (mittel, P2, nicht prüfbar): Altanforderungen ohne maschinenlesbares Originalregister. Für CP/BX, FND/V/F/R25, U2 und die 34 historischen Stufen liegt im Pin kein Originalregister vor; der Abgleich gegen Originale ist unmöglich.
- **B-25** (niedrig, P3, Risiko oder Lücke (belegt)): Testquittungen ohne Abhängigkeitsversionen. Die Quittungen nennen Python 3.13.5, aber keine Pillow-Version. Lokal nachgestellt: 18 + 20 + 16 Tests bestanden mit Python 3.13.18 und Pillow 13.0.0.
- **B-26** (niedrig, P3, Fehler oder Widerspruch (belegt)): Eintrag in der Liste unlesbarer UI-Logs ohne Eigentümerfreigabe. Ein Altbestand-Eintrag vom 27.11. trägt keine eigene Freigabe von Fuchs, die seit 29.11. verlangt ist.

**Befunde aus anderen Strängen mit Bezug**

- B-01 (kritisch, P0): Keine wissenschaftlich bestätigte Verpflichtung, keine zugelassenen natürlichen Fotos
- B-09 (niedrig, P2): 30k/2k-Werte widersprechen der Eigentümerentscheidung vom 11.12.; 30k-Kontrollquittung veraltet
- B-12 (mittel, P2): iPhone-typische Formate in den Forschungs-Toren nicht abdeckbar

**Positive Befunde**

- **S-06 Ehrliche Selbstauskunft.** `docs/KNOWN_LIMITATIONS.md` nennt fehlende Gerätetests (472-474), die Journal-Grenze (513-520) und PhotoKit-Grenzen (475-481); `docs/AI_PIPELINE.md:48` nennt den ungemessenen Wert 0,9; die Register setzen `scientifically_passed` auf 0; die Quittungen des Medienzweigs nennen die offene Producer-Authentizität selbst.
- **S-07 Forschungs-Tore reproduzierbar und bei Formfehlern geschlossen.** Lokal nachgestellt: 18 + 20 + 16 Tests grün (Python 3.13.18, Pillow 13.0.0); Holdout im automatischen Pfad verboten; Lizenzfelder für alle 135 öffentlichen Medien; die Sperren der MobileCLIP-Familie stimmen mit der Primärquelle (EV-W-0005). Einschränkung: Im Hauptstand prüft das Tor Video und PDF nur über Hash und Größe (`input_gate.py:48,59`), und den Schutz vor Nah-Duplikaten belegt dort nur ein gesetzter Wert (`input_gate.py:28`).

## F Infrastruktur, Leistung, Automatisierung, Kosten, Recovery

Bewertungen im Masterbericht: D.6.

**Befunde (Hauptstrang)**

- **B-04** (hoch, P1 (terminiert vor 06.01.2027), Risiko oder Lücke (belegt)): Forschungs-Master hängt an einem Oracle-Testzeitraum ohne geprüfte Wiederherstellung. Die zentrale Datenhaltung und der Koordinator laufen auf VM.Standard.A2.Flex mit 48 GB in einem Testzeitraum. Always Free umfasst laut Oracle nur A1.Flex mit 2 OCPU und 12 GB. Nach Ablauf gelten 30 Tage Karenz, dann werden bezahlte Ressourcen zurückgefordert. Runner und Telemetrie beenden sich am 06.01.2027 selbst; das Boot-Volume wird nicht erhalten. Ein Wiederherstellungsplan fehlt; RECOVERY_PLAN_30K.md ist ein Beschaffungsplan, das Migrations-Preflight eine lesende Kapazitätsabfrage, backup_restore_verified ein deklarierter Schalter.
- **B-05** (hoch, P1, Fehler oder Widerspruch (belegt)): Task-Kanal ohne Isolation; kann sich selbst ermächtigen; Startquittung ist kein Abschluss. Tasks (Blob-Pin aus der privaten Queue, Code aus dem öffentlichen Repo) laufen als derselbe Nutzer, mit dem Ordner des Deploy-Schlüssels als Arbeitsverzeichnis, mit HOME, ohne Sandbox und Netzgrenze. Derselbe Schlüssel kann die Queue beschreiben; Journal und Runner liegen im Arbeitsverzeichnis. „SUCCEEDED“ heißt nur, dass der Starter mit 0 endete; „reviewed“ (Zeile 2) wird nicht erzwungen.
- **B-06** (mittel, P2, Fehler oder Widerspruch (belegt)): Fernzugang per Tailscale zu einem Dashboard ohne Anmeldung, im Widerspruch zu „no-inbound“. Über den Task-Kanal wurden tailscaled im Userspace und „tailscale serve --https=443“ auf ein Dashboard (127.0.0.1:8765, nur lesend, Host-Header-Prüfung, keine eigene Anmeldung) eingerichtet; main.tf nennt die Instanz „no-inbound“ und schließt automatische Ausführung aus. Funnel ist laut Code geprüft aus.
- **B-19** (niedrig, P3, Risiko oder Lücke (belegt)): Audit-Token mit Admin- und Push-Rechten. Das Token dieser Sitzung hat admin/push auf beiden öffentlichen Repos; Nur-Lesen gilt nur per Regel.

**Befunde aus anderen Strängen mit Bezug**

- B-11 (hoch, P1): Pflichtumfang der Forschung mit kostenloser Rechenleistung auf absehbare Zeit nicht erreichbar
- B-20 (hoch, P1): Ausführungs- und Gerätebelege nicht zugänglich
- B-21 (hoch, P1): Keine zugängliche native Gerätemessung (Zeit, RAM, Energie, Wärme, Hintergrund)

## G Sicherheit, Datenschutz, Fotoschutz

Bewertungen im Masterbericht: C (S-01 bis S-04).

**Befunde (Hauptstrang)**

- **B-16** (niedrig, P3, Fehler oder Widerspruch (belegt)): Löschpfad für eigene Beispielfotos, Regeltext absoluter formuliert. Die App legt Beispielfotos an und löscht nur diese (exakter Name „Albumist-Beispiel-NNN.jpg“ plus Datum auf die Sekunde, in der Änderung erneut geprüft, iOS-Dialog). PRIVACY.md und der Berechtigungstext legen das offen; CLAUDE.md sagt „legt nur Alben und Ordner an und entfernt nur diese“.
- **B-17** (niedrig, P3, Fehler oder Widerspruch (belegt)): Abnahmekriterium zum Datenabfluss enger als das tatsächliche, offengelegte Verhalten. PRODUCT_SPEC sagt „keine Daten verlassen das Gerät außer Koordinaten“; PRIVACY.md beschreibt zusätzlich Kartenausschnitte (aus Auswertungen abgeleitet), iCloud-Downloads und StoreKit. „Apples Karte verwenden“ ist laut Entscheidung vom 20.11.2026 voreingestellt an und lädt Kartenbilder des gezeigten Gebiets (OrganizationSettings.swift:198-200). Die Online-Ortsbestimmung ist im Datenmodell voreingestellt an (:197), der Einstieg verlangt aber eine ausdrückliche Wahl (OnboardingView.swift:43,81-86). Laut Apple muss der Entwickler von Apple erhobene Daten nicht im Datenschutz-Label angeben; das Manifest „keine erhobenen Daten“ ist damit stimmig.
- **B-18** (niedrig, P2, Risiko oder Lücke (belegt)): Tester-Screenshots werden auf GitHub-Runnern im Klartext verarbeitet. Feedback mit Screenshots und Absturzberichten wird auf GitHub-Runnern eines öffentlichen Repos abgerufen und vor dem Hochladen per CMS verschlüsselt; „full“ ist laut Skript gesperrt, solange das Repo öffentlich ist; das Empfängerzertifikat ist gepinnt.

**Befunde aus anderen Strängen mit Bezug**

- B-02 (hoch, P0 (Entscheidung), P1 (Umsetzung)): Kein implementierter Weg zu einem positiven Datenschutz-Nachweis für natürliche Fotos
- B-03 (hoch, P1): Forschungs-Tore ohne unabhängigen Vertrauensanker
- B-05 (hoch, P1): Task-Kanal ohne Isolation; kann sich selbst ermächtigen; Startquittung ist kein Abschluss
- B-06 (mittel, P2): Fernzugang per Tailscale zu einem Dashboard ohne Anmeldung, im Widerspruch zu „no-inbound“
- B-14 (mittel, P1): Kein statischer Wächter für den Fotoschutz; CodeQL sieht das App-Target nicht
- B-15 (niedrig, P3): Undo eines gespeicherten Altplans ohne deleteGuards könnte ein vom Nutzer ergänztes Album entfernen

**Positive Befunde**

- **S-01 Fotoschutz-Architektur.** Geschlossene Operationsmenge (`Sources/AlbumistCore/Planning/ChangePlan.swift:18-28`); Löschen nur eigener Alben, heutige Planer setzen Guards (`ChangeExecutor.swift:758-785`, Rückgängig 1225-1300; Altpläne ohne Guards: B-15); erneute Zählung im Änderungsblock, Rücklesen und iOS-Dialog (`App/Albumist/Platform/PhotoKitLibrary.swift:600-720`). Von beiden Gegenprüfungen bestätigt.
- **S-02 Keine stillen Änderungen im geprüften Umfang.** Kurzbefehl und Nachtlauf starten nur die Analyse (`App/Albumist/App/Shortcuts.swift:5-23`, `App/Albumist/Platform/BackgroundWork.swift:10-27`). Das Ein-Tipp-Anlegen legt erst nach einem Tipp an und bietet „Widerrufen“ (`Sources/AlbumistCore/Planning/QuickCreate.swift:3-7`). Laut Gegenprüfung 2 schreibt nur `ChangeExecutor` in die Mediathek. Das ist eine Quelltextsuche, kein Laufzeitnachweis.
- **S-03 Datenschutz.** Kein eigener Netzwerkcode im Muster-Scan; die Online-Ortsbestimmung verlangt beim Einstieg eine ausdrückliche Wahl (`App/Albumist/Views/OnboardingView.swift:43,81-86`), obwohl sie im Datenmodell voreingestellt ist (`OrganizationSettings.swift:197`); das Manifest „keine erhobenen Daten“ ist stimmig mit Apples Regel (EV-W-0004); Tester-Feedback wird verschlüsselt, der Klartextmodus ist gesperrt, solange das Repo öffentlich ist (`asc-feedback.yml`).
- **S-04 Zwei Kaufmerkmale.** Nie Freischaltung ohne verifizierte Transaktion (`App/Albumist/Platform/Purchases.swift:578-590, 626-640`); die Testfreischaltung gibt es nur in DEBUG-Builds (`Purchases.swift:165,201`, `App/Albumist/Platform/UITestSupport.swift:9-17`). Die übrige Kauflogik ist nicht bewertet.

## H UX, Design, Barrierefreiheit, Wettbewerb

Bewertungen im Masterbericht: S-05, D.5.

**Befunde aus anderen Strängen mit Bezug**

- B-21 (hoch, P1): Keine zugängliche native Gerätemessung (Zeit, RAM, Energie, Wärme, Hintergrund)
- B-27 (mittel, P1 (Klärung)): T05 und T13 nennen blindes menschliches Urteil als Metrik; die Entscheidung vom 13.12. schließt manuelle Bild- und Filmprüfung als Abnahme aus
- B-28 (mittel, P2): Mehrwert gegenüber eingebauten Fotos-Funktionen und Reise-Apps mit 3D-Flugvideos unbelegt

**Positive Befunde**

- **S-05 Barrierefreiheit automatisiert.** Apples Audit lässt den Test bei Kontrast, abgeschnittenem Text, zu kleinen Trefferflächen und fehlenden VoiceOver-Beschreibungen scheitern (`App/AlbumistUITests/AccessibilityUITests.swift:16-20`), dazu eigene Prüfungen des Bedienbaums; Reduce Motion und Kontrast in den Bildtests. Gelesen wurden Kopf und Ausschnitte des Tests, nicht die Bildschirme selbst.

Hinweis: Design und Bedienung ungeprüft (F.2).

## I Integration, alternative Gesamtarchitekturen

Bewertungen im Masterbericht: D.4.

**Befunde aus anderen Strängen mit Bezug**

- B-10 (hoch, P1): Schwellen der Bilderkennung nie an echten Fotos gemessen; Kalibrierung mit Original und Apple Vision ist eingeplant, aber ohne Laufzeit nicht ausführbar
- B-30 (mittel, P2): Stand der Vision-Modelle weder festgelegt noch protokolliert

## J Gegenprüfung, Synthese

Bewertungen im Masterbericht: `08`, `08b`, F.7.

**Befunde (Hauptstrang)**

- **B-09** (niedrig, P2, Fehler oder Widerspruch (belegt)): 30k/2k-Werte widersprechen der Eigentümerentscheidung vom 11.12.; 30k-Kontrollquittung veraltet. Matrix und Validator halten 30.000/2.000 als nicht absenkbare Werte; das sperrt keinen Start, verhindert aber die Angleichung an die Entscheidung vom 11.12. Die 30k-Kontrollquittung bezieht sich auf einen älteren Runner als den gepinnten.

**Befunde aus anderen Strängen mit Bezug**

- B-01 (kritisch, P0): Keine wissenschaftlich bestätigte Verpflichtung, keine zugelassenen natürlichen Fotos
- B-11 (hoch, P1): Pflichtumfang der Forschung mit kostenloser Rechenleistung auf absehbare Zeit nicht erreichbar
- B-22 (mittel, P2): Altanforderungen ohne maschinenlesbares Originalregister
- B-26 (niedrig, P3): Eintrag in der Liste unlesbarer UI-Logs ohne Eigentümerfreigabe
- B-27 (mittel, P1 (Klärung)): T05 und T13 nennen blindes menschliches Urteil als Metrik; die Entscheidung vom 13.12. schließt manuelle Bild- und Filmprüfung als Abnahme aus
- B-29 (niedrig, P2 (vor dem Release-Kandidaten)): Produktspezifikation hinter den Entscheidungen vom 01.12.; Abnahmekriterien stehen verteilt in TEST_PLAN.md, für den Reisepass kaum
