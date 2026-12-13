# Albumist Master-Audit Phase A: Executive Summary

Stand 13.12.2026. Wortgleicher Auszug aus `07_masterbericht.md`, Abschnitt A; Verweise auf Abschnitte und IDs beziehen sich auf den Masterbericht und `06_befundregister.csv`. Gepinnte Stände: iOS `cca53fa7dd99`, Research `0ad28eab2f57`, Medienzweig `434072b67a1e` (PR #4). Nur lesend erstellt. Keine Aussage erreicht K4 oder höher; daraus folgt keine Release- und keine wissenschaftliche Freigabe.

**Gesamtbild.** Die iPhone-App ist beim Schutz der Fotos sorgfältig gebaut und ungewöhnlich ehrlich dokumentiert, aber
auf echten Geräten unvermessen. Die Forschung hat eine strenge Begriffs- und Torarchitektur, aber noch kein einziges
wissenschaftlich belastbares Ergebnis, keinen implementierten Weg zu einem positiven Datenschutz-Nachweis für
natürliche Fotos und eine Infrastruktur, deren Runner und Telemetrie am 06.01.2027 von selbst enden. Zwischen beiden
fehlt die Brücke: Die Fragen, mit denen die Reise-App in Version 1 ohne Umfangsänderung besser werden könnte (Regeln
der Reisen-Erkennung, Schwellen der Bilderkennung), sind in der Forschung nicht ausführbar. Apple Vision ist dort als
prioritäre Familie genannt, hat aber keine macOS- oder iOS-Laufzeit.

| Bereich | Stufe | Kernaussage | Befunde |
|---|---|---|---|
| Forschung: Aussagekraft | **kritisch** | 0 von 1.876 Verpflichtungen und 0 von 53 Paketen bestätigt (erklärter, vom Validator erzwungener Zustand); kein natürliches Foto zugelassen | B-01 |
| Forschung: Datenweg und Tore | **hoch** | kein Producer für die erlaubten Datenschutz-Grundlagen; Freigaben ohne unabhängigen Vertrauensanker; Holdout-Frische nur per Datei-Hash | B-02, B-03, B-07 |
| Forschungsinfrastruktur | **hoch**, Frist 06.01.2027 | Oracle-Testzeitraum, Selbstabschaltung, Boot-Volume wird nicht erhalten, kein Wiederherstellungstest; Task-Kanal ohne Isolation | B-04, B-05, B-06 |
| Forschungsumfang | **hoch** | Pflichtumfang mit 0 EUR absehbar nicht erreichbar (Hypothese); Fragen mit Produktnutzen nicht ausführbar | B-10, B-11 |
| App: Fotoschutz | **niedrig** | im gelesenen Code stark und von beiden Gegenprüfungen bestätigt; statischer Wächter fehlt | B-14, B-15, B-16; S-01, S-02 |
| App: Datenschutz | **niedrig**, nicht gegengeprüft | kein eigener Netzwerkcode im Muster-Scan; Soll weicht von PRIVACY.md ab; Tester-Screenshots auf GitHub-Runnern | B-17, B-18; S-03 |
| App: Käufe | **nicht bewertet** | zwei Schutzmerkmale bestätigt; die Kauflogik (Gratis-Filme, Wiederherstellen, Rückerstattung, Familienfreigabe) nicht geprüft | S-04 |
| App: Qualität auf echten Geräten | **hoch** vor Einreichung | Laufzeit, Speicher, Energie, Wärme, Hintergrund unvermessen; Schwellen nicht an echten Fotos gemessen; Modellstand nicht festgehalten | B-21, B-10, B-30, B-13 |
| Produktsoll und Markt | **mittel** | Mehrwert gegenüber kostenlosen Alternativen unbelegt; Spezifikation hinter den Entscheidungen (Kriterien stehen verteilt im Testplan) | B-28, B-29 |
| Nachweise | **hoch** | Belegindex lag nicht vor; private Quittungen und Gerätedaten nicht zugänglich | B-20, B-22 |

**Beweisgrenzen.** Geprüft wurden Code, Register, Dokumente und CI-Metadaten der gepinnten Stände, dazu öffentliche
Primärquellen. Nicht zugänglich waren der datensparsame Belegindex, private Ausführungsquittungen (Oracle, Deepnote,
Kaggle, ChatGPT-Automationen), TestFlight, App Store Connect und Gerätemessungen. Im Container gab es kein Swift; die
App wurde über CI-Belege und Codeausschnitte der rund 1.000 Swift-Dateien beurteilt. Berechtigungen, Fehlerbehandlung,
Bedienung und mehrere Abläufe sind nur über vorhandene Tests erfasst, nicht im Detail; die Bau-Strecke mit den
Upload-Toren (`docs/TESTFLIGHT.md`) und die Kauflogik sind ungeprüft. Medien wurden nicht angesehen. Daraus folgt:
**keine Release-Freigabe und keine wissenschaftliche Freigabe**, auch nicht teilweise. Die Zahl der Tests (4.070
Swift-Testing-Fälle, 34 Bedienungstests in 11 Dateien) ist kein Qualitätsbeleg.

**Die fünf wichtigsten Schritte** (Abschnitt E): (1) Stoppregel für Forschungsaussagen (B-01). (2) Entscheidung über
den Datenschutzweg für natürliche Fotos (E-1, B-02). (3) Sicherung und Wiederherstellungstest vor dem 06.01.2027 (B-04).
(4) Forschung auf zwei Produktfragen der Reise-App ausrichten: Reisen-Erkennung (T09) und Schwellen der Bilderkennung
(T02, T11) mit festgehaltenem Modellstand; das braucht eine Regeländerung durch den Eigentümer (B-10, B-11, B-30).
(5) Vor der Einreichung: native Gerätemessung gegen vorab festgelegte Grenzen und statischer Fotoschutz-Wächter
(B-21, B-14).
