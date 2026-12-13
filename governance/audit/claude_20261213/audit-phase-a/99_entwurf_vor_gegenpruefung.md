# Arbeitsstand Befunde (Entwurf, Phase A) — 13.12.2026
Pins: iOS cca53fa (=main; Tree = PR#123-Kopf 0264697), Research 0ad28ea, Medienzweig 434072b (PR #4 offen). Modell: Claude Opus 5.5, Denkstufe max (Hauptprüfer).

ACC-01 Zugriff: Token admin/push auf beiden öffentlichen Repos; Nur-Lesen nur per Regel. (niedrig)
ACC-02 Belegindex fehlt; Oracle/Deepnote/Kaggle/ChatGPT-Automationen nicht einsehbar -> nicht prüfbar.
ACC-03 Kein Swift im Container; iOS nur über CI-Belege (Simulator, kein Gerät).
REG-01 477 = 432+22+23; 1.876 Verpflichtungen; 0 wiss. bestanden; 432 intake_only; Roadmap 53 Pakete: 17 partial, 36 planned, 0 fertig.
GOV-01 expanded_test_coverage.json requirements 30000/2000 + validate_expanded_coverage.py:43 erzwingt >=30000/>=2000 -> Widerspruch zu REVIEWED_SAMPLE_PLAN 11.12. (Angleichung blockiert).
GATE-01 Freigaben = selbst gesetzte JSON-Strings/Booleans (input_gate.py:28-29,60; sample_plan.py:130; autonomous_runner.py:123-157 GATES; --basic-free-confirmed). Kein unabhängiger Vertrauensanker. Manueller Pfad hatte HMAC (privacy_review_authenticated.py:60-74), neuer automatischer Pfad nicht.
GATE-02 Frische Holdouts nur per Datei-Hash-Ungleichheit (coverage_launch_gate.py:84-85), keine Zeilen/Gruppen/Quellen-Disjunktheit.
GATE-03 'reuse' prüft nicht pin/task/input/split/protocol-Gleichheit (coverage_launch_gate.py:45-48) entgegen TEST_ARCHITECTURE_CONTRACT.
GATE-04 >=10 neue Methoden über selbst deklarierte Fingerprints (coverage_launch_gate.py:54-59,86-87) -> Varianten-Inflation strukturell nicht ausgeschlossen.
MEDIA-01 PR#4 automated_media_evidence.py: Producer-Quittungen selbst deklariert (Zeilen 108-127), Authentizität offen (Quittung sagt es selbst). Tests lokal reproduziert: 18+20+16 OK (Py 3.13.18, Pillow 13.0.0); Quittungen ohne Pillow-Pin.
MEDIA-02 Gates dekodieren nur PIL-Formate; HEIC/RAW/Video/PDF/MPO nicht -> T01 iPhone-Formate in Forschung praktisch nicht abdeckbar.
IOS-W1 Geschlossene Operationsmenge bestätigt (ChangePlan.swift:18-28); Undo löscht nur eigene Alben mit Guard (ChangeExecutor.swift:1253-1290, 745-800). Altpläne ohne deleteGuards: expected = aktueller Inhalt (ChangeExecutor.swift:757,776-779) -> Hypothese: Album mit Nutzerfotos könnte bei altem Plan entfernt werden (Medien bleiben; iOS-Dialog).
IOS-W2 Medien-Löschpfad existiert (SamplePhotos.swift:268 deleteAssets) — nur Beispielfotos (Name+Datum±1s, SampleLibrary.swift:274), iOS-Dialog. Gering.
IOS-P1 PRODUCT_SPEC Abnahmekriterium „Keine Daten verlassen das Gerät außer Koordinaten“ vs PRIVACY.md (Kartenkacheln verraten Reiseregion, iCloud, StoreKit). Doku-Widerspruch.
IOS-P2 CLGeocoder (in iOS 26 veraltet) in SystemServices.swift:37 — prüfen ob in deprecations.json.
CI-01 cca53fa push: macOS-Build übersprungen; Evidenz nur über PR-Kopf 0264697 (gleicher Tree): UI verdict (full) success, macOS build/tests success, CodeQL Swift „skipped“.
