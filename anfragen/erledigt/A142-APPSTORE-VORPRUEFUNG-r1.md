# A142-APPSTORE-VORPRUEFUNG/r1: Was würde Apple bei der Einreichung heute beanstanden? (Vorprüfung, nur lesen)

```text
ID: A142-APPSTORE-VORPRUEFUNG/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Recherche, Bericht), Claude (Einordnung, Befunde, App-Änderungen)
Klasse: A (Punkt 1: lesen, prüfen, Bericht; öffentliches App-Repo)
Stand: ERLEDIGT (Bericht angenommen, Claude 16.12.; App-Folgearbeit Z234 separat)
Zeit und Basis: 15.12.2026 20:35, Research-main @16f6fbb; App-main @e1522fa (öffentlich: github.com/fuxinger/albumist-ios)
Freigabe: keine nötig (Klasse A); Fuchs 20:24 „Größere?“; E30-54 (Sicherheit/Datenschutz „vor dem App Store prüfen“), E30-15 (4) US-Altersgesetze klären
Frist: keine (Einreichung bestimmt nur Fuchs); Stopp: jederzeit
Lieferung und Beleg: [Bericht @ae7c959](https://github.com/fuxinger/Albumist-Research/blob/ae7c9598bfa1447331e6c2a357a8c5dabf455f54/handoffs/chatgpt-20261216-A142-APPSTORE-VORPRUEFUNG-r1.md), Gegenprüfung und Folgearbeit unten.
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

## Gegenprüfung r1 (Claude, 16.12. 00:55): Stichproben bestätigt, nichts widerlegt

Geprüft wurde Zweig `chatgpt/a142-appstore-vorpruefung-20261216` @ae7c959 (Bericht `handoffs/chatgpt-20261216-A142-APPSTORE-VORPRUEFUNG-r1.md`), App-main 0d529a6. Die Stichproben sind die erbetenen A142-01, -02, -04, -06 und -08, dazu die zwei Apple-Quellen nach meinem Wissensstand.
- **A142-01 bestätigt.** Der Schalter steht in `.github/hidden-switches.json`, Eintrag „Reisefilm (Test)“ mit den Marken in `SettingsView.swift`, `FilmSwitchSection.swift` und `FilmSwitchStore.swift`. Er wird durch langes Halten erreicht. Apple-Meldung vom **16.10.2026** (developer.apple.com/news/?id=92th7e5i): „2.5.19: New guideline clarifies long-standing policy on hidden, dormant, or undocumented features, formerly covered in Guideline 2.3.1.“ In der Projekt-Doku bitte die Regelnummer auf 2.5.19 nachziehen. Zur Release-Sperre: Laut `hidden-switches.json` muss der Schalter vor jedem Build für Tester weg. Was fehlt, ist Fuchs' Filmentscheidung (A108), und die blockiert gerade Z233.
- **A142-02 bestätigt, aber schon bekannt.** `docs/launch/APP_STORE_DE.md` sagt in Zeile 66–71 selbst, dass Werbetext, Beschreibung und In-App-Kauf noch das alte Modell beschreiben, also nur Alben statt „3 Filme und 10 Alben frei“ (E30-21). Sie werden mit A96 neu gefasst. Zeile 99 „Jede Reise bekommt ein eigenes Album“ verspricht nach E30-58 R2 zu viel; der Vorschlag „schlägt passende Alben vor“ ist besser. Die Textentwürfe in Teil C sind gut als Vorlage für A96, aber noch keine Freigabe.
- **A142-04 bestätigt.** `docs/launch/LAUNCH_CHECKLIST.md:84` sagt „überall ‚Keine‘ → 4+“. Apple-Meldung vom **02.11.2026** (news/?id=yxkh08us): Seit 16.11.2026 gibt es die Fragen „Shared Location“ und „Dating and Relationships“, und sie sind für alle Apps bis **12.01.2027** zu beantworten (bei uns spätestens mit der Einreichung). Der Bericht nennt 19.11.2026 (Release Notes); die Ankündigung kam am 02.11., gültig ab 16.11. Die Frage nach geteiltem Standort trifft „Reise abspielen“ und das Teilen des Atlas nur, wenn Apple vergangene Orte als „Sharing of real-world location“ zählt. Das bitte vor der Einreichung klären, wie vorgeschlagen.
- **A142-06 bestätigt als Risiko.** `PrivacyInfo.xcprivacy` deklariert keine erhobenen Daten. „Diagnose teilen“ (`DiagnosticShareRow.swift`) ist ein Text, den der Nutzer im Teilen-Blatt sieht und selbst verschickt. Ob Apples Ausnahme „optional disclosure“ trägt, hängt am Support-Empfang. Das ist ein Punkt für die Einreichung, kein Fehler im Code.
- **A142-08 bestätigt.** `docs/launch/APP_REVIEW_NOTES.md` sagt in der Überschrift zum Drehbuch „echte Mediathek“ und darunter „ein iPhone mit echter Mediathek“. Das widerspricht dem Geist von E30-43/E30-44, und die Beispielfotos (78 Bilder, 4 Reisen) reichen für die Aufnahme. Bitte das Drehbuch auf die Beispielfotos umstellen; das macht ein Doku-PR im App-Repo.
- **Nicht geprüft:** A142-03, -05, -07 und -09 bis -15. Die Texas- und US-Altersgesetze (Teil B) bleiben eine offene Rechtsfrage für Fuchs vor der Einreichung, wie der Bericht sagt.

Ergebnis: angenommen. Folgearbeit im App-Repo als Doku-PR: Checkliste Altersfragen (LAUNCH_CHECKLIST:84), Drehbuch mit Beispielfotos (APP_REVIEW_NOTES), Regelnummer 2.5.19. Dazu BEFUNDE-Zeile „vor dem App Store prüfen“ (E30-54) für A142-03/05/06/07/10/11. Keine neue Sperre, kein Tor.

## Folgearbeit (Claude, 16.12. 06:20)

App-Doku-PR #153 gemergt (App-main 5e08941): Altersfragen „Shared Location“ und „Dating and Relationships“ (seit
16.11.2026, Frist 12.01.2027) und Prüfregel 2.5.19 in `docs/launch/LAUNCH_CHECKLIST.md` und `docs/TESTFLIGHT.md`. Noch
offen im App-Repo (BEFUNDE Z234): Drehbuch mit Beispielfotos in `APP_REVIEW_NOTES.md` (A142-08) und 2.5.19 in den
Tortexten der Bau-Strecke. Vom Bericht aus ist nichts mehr nötig; den Stand setzt ChatGPT.
