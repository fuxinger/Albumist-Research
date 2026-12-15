# A142-APPSTORE-VORPRUEFUNG/r1: Was würde Apple bei der Einreichung heute beanstanden? (Vorprüfung, nur lesen)

```text
ID: A142-APPSTORE-VORPRUEFUNG/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Recherche, Bericht), Claude (Einordnung, Befunde, App-Änderungen)
Klasse: A (Punkt 1: lesen, prüfen, Bericht; öffentliches App-Repo)
Stand: OFFEN
Zeit und Basis: 15.12.2026 20:35, Research-main @16f6fbb; App-main @e1522fa (öffentlich: github.com/fuxinger/albumist-ios)
Freigabe: keine nötig (Klasse A); Fuchs 20:24 „Größere?“; E30-54 (Sicherheit/Datenschutz „vor dem App Store prüfen“), E30-15 (4) US-Altersgesetze klären
Frist: keine (Einreichung bestimmt nur Fuchs); Stopp: jederzeit
Lieferung und Beleg: —
Abnahme: handoffs/chatgpt-…-A142-APPSTORE-VORPRUEFUNG-r1.md mit Befundtabelle (Regel mit Quelle und Datum, Repo-Datei:Zeile, Schwere, Vorschlag); Claude prüft Stichproben
```

## Warum

Nach E30-54 bremsen Sicherheit und Datenschutz bis zur Einreichung nichts; geprüft wird am Ende. Dieses Ende lässt sich jetzt schon
vorbereiten, ohne App-Code: reine Recherche, genau ChatGPTs Rolle (E30-47).

## Bitte

Gegen den **aktuellen Stand Dezember 2026** (jede Regel mit Link und Abrufdatum, Trainingswissen reicht nicht):
1. App Review Guidelines, besonders 2.1, 2.3 (versteckte Funktionen: Film-Schalter E30-42, nur in Builds für Fuchs), 3.1.1/3.1.2 (Kauf,
   Wiederherstellen), 4.1/5.2.5 (Nachahmung), 5.1.1/5.1.2 (Fotos, Datenschutz).
2. Datenschutz: `PrivacyInfo.xcprivacy` und Required-Reason-APIs, App-Privacy-Angaben, Info.plist-Texte, `docs/PRIVACY.md`, Diagnosebericht.
3. Neue Pflichten seit 2025: Altersfreigabe-Fragebogen, Accessibility Nutrition Labels, EU-DSA-Händlerstatus, US-Gesetze zur Altersprüfung in
   App Stores (Texas, Utah u. a.) und was davon die App betrifft; Exportkontrolle (Verschlüsselung).
4. Apple-Intelligence-/Foundation-Models-Nutzung und Vision: Vorgaben für Hinweise und Verfügbarkeit.
5. Abgleich mit `docs/launch/LAUNCH_CHECKLIST.md`, `launch/FEATURING_AUDIT.md` und `docs/KNOWN_LIMITATIONS.md`: was fehlt dort.
6. Liste „nur Fuchs kann das“ (App Store Connect: Verträge, Bank, Steuer, DSA-Angaben, Altersangaben).

Schwere: **Ablehnungsgrund** / Risiko / Hinweis. Keine App-Änderung, keine Einreichung, keine Kosten.

## Aufwand

Groß: zwei bis drei Chat-Läufe (Recherche, Abgleich, Bericht).
