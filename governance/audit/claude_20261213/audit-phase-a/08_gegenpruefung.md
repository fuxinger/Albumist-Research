# Albumist Master-Audit Phase A: Gegenprüfungen

Stand 13.12.2026. Beide Gegenprüfungen liefen in eigenem Kontext als Agent-Aufruf mit Denkstufe max und nur lesend.
Jeden übernommenen Punkt hat der Hauptprüfer an der Quelle nachgeprüft. Die Ergebnisse je Befund stehen zusätzlich in
der Spalte `gegenpruefung` von `06_befundregister.csv`.

## 1. Gegenprüfung 1: kritische Punkte

| Rahmen | Inhalt |
|---|---|
| Zeitpunkt | nach der eigenen Erstfassung (`99_entwurf_vor_gegenpruefung.md`), vor Bericht und Register |
| Modell und Denkstufe | Fable, Denkstufe max (im Agent-Aufruf gesetzt) |
| Umfang | etwa 224.000 Tokens, 43 Werkzeugaufrufe, etwa 11 Minuten (Rückmeldung des Agenten) |
| Auftrag | acht kritische Aussagen des Hauptprüfers an den gepinnten Ständen nachprüfen, fehlende kritische Punkte nennen, nichts ändern |
| Unabhängigkeit | eigener Kontext ohne den Verlauf der Hauptprüfung; die Aussagen waren vorgegeben, es war also keine blinde Prüfung |
| Wortlaut | nicht erhalten. Der Bericht wurde nicht in die Ablage geschrieben und ging bei einer Kontextverdichtung der Hauptsitzung verloren. Die Ergebnisse unten stammen aus der Arbeitszusammenfassung der Hauptsitzung; die Nummern der Prüfpunkte sind rekonstruiert. „Originalbefunde erhalten“ ist für diesen Bericht nicht erfüllt (`07_masterbericht.md`, F.3). |

| Nr. | Geprüfte Aussage (Kurzform) | Ergebnis | Eingang |
|---|---|---|---|
| 1 | Fotoschutz: geschlossene Operationsmenge, Löschen nur eigener Alben, Löschpfad für Medien nur bei Beispielfotos | bestätigt | S-01, B-15, B-16 |
| 2 | Forschungs-Tore: Freigaben ohne unabhängigen Vertrauensanker | teilweise: Kern bestätigt; der Vergleich „automatischer Pfad schwächer als der HMAC-Pfad“ relativiert, weil beide keinen unabhängigen Anker haben; Zeilenangaben berichtigt | B-03, stützt B-02 |
| 3 | Holdout-Frische nur über Datei-Hash, `reuse` nicht gebunden | bestätigt, eher stärker | B-07 |
| 4 | 30k- und 2k-Werte gegen die Entscheidung vom 11.12. | teilweise; zusätzlich eine veraltete Quittung gefunden, vom Hauptprüfer per Hash bestätigt | B-09 |
| 5 | Task-Kanal ohne Isolation | bestätigt; Selbstermächtigung als fehlenden Punkt ergänzt | B-05 |
| 6 | Oracle-Testzeitraum mit Stichtag 06.01.2027 | bestätigt und verschärft: Selbstabschaltung, Boot-Volume wird nicht erhalten | B-04 |
| 7 | Apple Vision in der Forschung | teilweise: eingeplant, nicht ausgeführt, ohne Laufzeit | B-10 |
| 8 | UI-Urteil und CodeQL | teilweise: Bedeutung der Nur-melden-Einträge präzisiert; fehlender statischer Fotoschutz-Wächter ergänzt | B-13, B-14 |
| neu | Fernzugang über Tailscale zu einem Dashboard ohne Anmeldung | neu gefunden; Zeilen vom Hauptprüfer nachgeprüft | B-06 |

## 2. Gegenprüfung 2: Synthese

| Rahmen | Inhalt |
|---|---|
| Zeitpunkt | nach Bericht und Register (Stand `98_*`), vor dem Einfrieren |
| Modell und Denkstufe | Fable 5.2 (`claude-fable-5-2`), Denkstufe max (im Agent-Aufruf gesetzt; der Prüfer kann sie von innen nicht sehen) |
| Umfang | etwa 104.000 Tokens, 106 Werkzeugaufrufe, etwa 27 Minuten laut Rückmeldung des Agenten (eigene Angabe des Prüfers: knapp 30 Minuten) |
| Geprüft | `07`, `06` (CSV und JSON), `04` und `05` gegen Primärquellen der drei gepinnten Stände; nicht gelesen: `01` bis `03`, `08`, `09`, Medien |
| Wortlaut | `08b_gegenpruefung_synthese_wortlaut.md`, unverändert |
| Ergebnis | Kern bestätigt, kein schwerer Fehler, keine Freigabe behauptet; rund 70 Zeilenangaben zutreffend; sechs Punkte mittlerer Schwere und mehrere kleine |
| Übernahme | alle Punkte nach Nachprüfung an der Quelle; Änderungstabelle in `07_masterbericht.md`, F.7 |
| Offenlegung | acht Hilfsskripte außerhalb der Ablage angelegt und wieder gelöscht, zwei lesende GitHub-Abfragen; an den geprüften Ständen hat sich nichts geändert |

## 3. Stand je Befund

„nicht vorgelegt“ heißt: Gegenprüfung 1 hat den Befund nicht geprüft. Gegenprüfung 2 hatte alle 30 Befunde vor sich;
fehlt ein Hinweis auf sie, hat sie zu diesem Befund nichts angemerkt. „-“ heißt: keine der beiden Prüfungen hat sich zu
dem Befund geäußert.

| Befund | Stufe, Priorität | Titel | Gegenprüfung |
|---|---|---|---|
| B-01 | kritisch, P0 | Keine wissenschaftlich bestätigte Verpflichtung, keine zugelassenen natürlichen Fotos | bestätigt (nicht separat vorgelegt; Zählung maschinell); Gegenprüfung 2: als Zustandsbefund gekennzeichnet |
| B-02 | hoch, P0 (Entscheidung), P1 (Umsetzung) | Kein implementierter Weg zu einem positiven Datenschutz-Nachweis für natürliche Fotos | nicht separat vorgelegt; gestützt durch Prüfpunkt 2 der Gegenprüfung 1; Gegenprüfung 2 bestätigt den Kern: die drei Grundlagen kommen nur im Prüfer und seinen Tests vor (automated_media_evidence.py:105-107), einen Producer gibt es in keinem der beiden Stände |
| B-03 | hoch, P1 | Forschungs-Tore ohne unabhängigen Vertrauensanker | teilweise: Kern bestätigt; Vergleich „automatischer Pfad schwächer als HMAC“ relativiert (beide ohne unabhängigen Anker); Zeilenangaben korrigiert |
| B-04 | hoch, P1 (terminiert vor 06.01.2027) | Forschungs-Master hängt an einem Oracle-Testzeitraum ohne geprüfte Wiederherstellung | bestätigt und verschärft (Selbstabschaltung, preserve_boot_volume=false); Gegenprüfung 2: Zeilenbelege für den Stichtag präzisiert |
| B-05 | hoch, P1 | Task-Kanal ohne Isolation; kann sich selbst ermächtigen; Startquittung ist kein Abschluss | bestätigt; Selbstermächtigung als fehlender Punkt ergänzt |
| B-06 | mittel, P2 | Fernzugang per Tailscale zu einem Dashboard ohne Anmeldung, im Widerspruch zu „no-inbound“ | neu aus der Gegenprüfung, Zeilen vom Hauptprüfer nachgeprüft |
| B-07 | hoch, P2 (zwingend vor Runde 2) | Holdout-Frische nur per Datei-Hash; Holdout nicht an Korpus gebunden; „reuse“ ungebunden | bestätigt, eher stärker |
| B-08 | niedrig, P3 | Mindestzahl neuer Methoden über selbst deklarierte Fingerabdrücke | nicht vorgelegt |
| B-09 | niedrig, P2 | 30k/2k-Werte widersprechen der Eigentümerentscheidung vom 11.12.; 30k-Kontrollquittung veraltet | teilweise bestätigt; veraltete Quittung neu gefunden und vom Hauptprüfer per Hash bestätigt |
| B-10 | hoch, P1 | Schwellen der Bilderkennung nie an echten Fotos gemessen; Kalibrierung mit Original und Apple Vision ist eingeplant, aber ohne Laufzeit nicht ausführbar | teilweise (Gegenprüfung 1: „eingeplant, nicht ausgeführt, ohne Laufzeit“); Gegenprüfung 2 widerlegt „zuletzt gereiht“ (METHODIK.md:21, ARCHITECTURE_CAMPAIGN.md:6) und trennt Lücke von Nutzen-Hypothese; korrigiert |
| B-11 | hoch, P1 | Pflichtumfang der Forschung mit kostenloser Rechenleistung auf absehbare Zeit nicht erreichbar | nicht vorgelegt (Bewertung); Gegenprüfung 2: „die Matrix erlaubt das“ korrigiert (Regeländerung nötig) |
| B-12 | mittel, P2 | iPhone-typische Formate in den Forschungs-Toren nicht abdeckbar | nicht vorgelegt |
| B-13 | mittel, P2 | Grünes UI-Urteil mit zwei Tests auf „nur melden“ | teilweise: Bedeutung präzisiert; Gegenprüfung 2: Laufergebnis ergänzt |
| B-14 | mittel, P1 | Kein statischer Wächter für den Fotoschutz; CodeQL sieht das App-Target nicht | bestätigt; Wächter-Lücke als fehlender Punkt ergänzt; Gegenprüfung 2: zweite erlaubte Datei (DemoLibrary.swift, nur Simulator) ergänzt |
| B-15 | niedrig, P3 | Undo eines gespeicherten Altplans ohne deleteGuards könnte ein vom Nutzer ergänztes Album entfernen | bestätigt |
| B-16 | niedrig, P3 | Löschpfad für eigene Beispielfotos, Regeltext absoluter formuliert | bestätigt |
| B-17 | niedrig, P3 | Abnahmekriterium zum Datenabfluss enger als das tatsächliche, offengelegte Verhalten | nicht vorgelegt; Gegenprüfung 2: Belege für Voreinstellungen und Zustimmung ergänzt |
| B-18 | niedrig, P2 | Tester-Screenshots werden auf GitHub-Runnern im Klartext verarbeitet | nicht vorgelegt |
| B-19 | niedrig, P3 | Audit-Token mit Admin- und Push-Rechten | nicht vorgelegt |
| B-20 | hoch, P1 | Ausführungs- und Gerätebelege nicht zugänglich | - |
| B-21 | hoch, P1 | Keine zugängliche native Gerätemessung (Zeit, RAM, Energie, Wärme, Hintergrund) | Gegenprüfung 2: als belegte Lücke statt „nicht prüfbar“ eingeordnet; vorhandene Messmittel ergänzt |
| B-22 | mittel, P2 | Altanforderungen ohne maschinenlesbares Originalregister | - |
| B-23 | niedrig, P3 | Öffentliche Forschungsmedien: Lizenzen erfasst, Namensnennung je Datei nicht geprüft | - |
| B-24 | mittel, P2 | Rechte für rund 90 % der Kandidaten offen; vorhandene Sperren stimmen mit Primärquellen | - |
| B-25 | niedrig, P3 | Testquittungen ohne Abhängigkeitsversionen | - |
| B-26 | niedrig, P3 | Eintrag in der Liste unlesbarer UI-Logs ohne Eigentümerfreigabe | - |
| B-27 | mittel, P1 (Klärung) | T05 und T13 nennen blindes menschliches Urteil als Metrik; die Entscheidung vom 13.12. schließt manuelle Bild- und Filmprüfung als Abnahme aus | nicht vorgelegt; Gegenprüfung 2: T13 und REVIEWED_SAMPLE_PLAN.md:13 präzisiert |
| B-28 | mittel, P2 | Mehrwert gegenüber eingebauten Fotos-Funktionen und Reise-Apps mit 3D-Flugvideos unbelegt | nicht vorgelegt in Gegenprüfung 1; Gegenprüfung 2: Kennzeichnung als Desk-Vergleich bestätigt, Halbsatz zu „auf dem Gerät“ korrigiert |
| B-29 | niedrig, P2 (vor dem Release-Kandidaten) | Produktspezifikation hinter den Entscheidungen vom 01.12.; Abnahmekriterien stehen verteilt in TEST_PLAN.md, für den Reisepass kaum | nicht vorgelegt in Gegenprüfung 1; Gegenprüfung 2: „ohne Abnahmekriterien“ widerlegt (TEST_PLAN.md), auf „niedrig“ zurückgestuft |
| B-30 | mittel, P2 | Stand der Vision-Modelle weder festgelegt noch protokolliert | nicht vorgelegt in Gegenprüfung 1; Gegenprüfung 2: Suchergebnis korrigiert (systemVersion im Diagnosebericht), Gegenbelege ergänzt |
