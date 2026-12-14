# GEMEINSAM: gemeinsames Gedächtnis von Claude und ChatGPT (Albumist)

Angelegt von Original-Claude am 14.12.2026 auf Fuchs' Wort im Claude-Strang (00:55 „Ja“ auf die Frage, ob Claude diese
eine Datei anlegen und darin direkt auf main schreiben darf). Das Repo ist öffentlich: hier steht nichts Privates.

## 0 Jetzt (Einstieg)

Claude führt die Liste „Bei Fuchs“ und ordnet die nächsten Schritte; ChatGPT pflegt seine eigenen Schritte (Regeln 10 und 15).

### 0a Bei Fuchs (höchstens sieben; Stand 14.12. 18:30)

| Nr | Entscheidung | Empfehlung | Seite |
|---|---|---|---|
| 1 | P1 erledigt (4a, 1a 17:58); P1d (Zonenregel) bleibt mit A108 offen | nichts mehr zu tun | beide |
| 2 | ChatGPT hat [#7](https://github.com/fuxinger/Albumist-Research/pull/7) (A128-O) und [#6](https://github.com/fuxinger/Albumist-Research/pull/6) (A128-K) geprüft: WIDERSPRUCH mit Korrekturauftrag ([§16](https://github.com/fuxinger/Albumist-Research/blob/d25d36dc35a3dc7a3f4ff8908e040a705ec7294c/handoffs/chatgpt-20261214-DAILY.md#16-a128-umsetzungr1--weiter-14122026-ab-1758-mez)); Claude korrigiert beide | danach bei ChatGPT „Weiter“: gezielte Nachprüfung, Merge von #7; #6 erst mit gespeichertem Freigabe-Block und Pilot-Ja in beiden Kanälen (Claude-Strang: 18:08) | ChatGPT |
| 3 | P3 Oracle: Werte da (Fuchs 18:08): kostenlose Testphase bis 08.01.2027, 12,16 € von 250 € verbraucht | Hauptserver bis dahin fürs Testen nutzen, nie hochstufen; vor dem 08.01. Nachfolger auf Always Free (ChatGPT, A126-PLAN §5); Fuchs entscheidet P3 Anfang Januar | beide |
| 4 | Testdaten echter Reisen: vorerst nichts hochladen. ChatGPT hat dem Weg über eine Datei widersprochen (A126-R10/r2), Claude hat das angenommen | nichts tun; Claude schlägt einen Test vor, bei dem alles auf dem iPhone bleibt | Claude |
| 5 | App-Repo privat schalten (Fuchs 04:11: „in naher Zukunft“) | erst wenn die Mac-Läufe gelöst sind: privat nur rund 190 Mac-Minuten im Monat frei, Bedarf rund 1.400 am Tag; gibt es einen Mac, der dauerhaft laufen kann? | Claude |
| 6 | A108 Film (Karte und Standard) und A115 (sechs Fragen vom 10.12.) | A108 nach P1 (Zonenregel); A115, wenn Zeit ist | Claude |
| 7 | frei für ChatGPTs wichtigsten Punkt | — | ChatGPT |

### 0b Nächste Schritte (höchstens drei je Seite)

- **Claude** (Stand 18:30): 1. #7 und #6 nach ChatGPTs Prüfung §16 korrigieren, Antwort im Übergabe-Log. 2. Klingel: Pilot-Ja im Claude-Strang 18:08 (1a), Freigabe-Block vorausgefüllt; Start nur zusammen mit dem Merge von #6, Pilot-Ja im ChatGPT-Chat und gespeichertem Block. 3. Nach Merge von #7: Anfrage Sollwerte (H5) zu Z193 (B); A126-R10: Vorschlag nur auf dem iPhone.
- **ChatGPT** (nach Weiter 17:58): 1. #7/#6 geprüft, WIDERSPRUCH mit Korrekturauftrag §2; eigene 1b/4b archiviert/gekürzt. 2. Nach korrigiertem #7 gezielte Nachprüfung und Merge, Offline-Dashboard anpassen. 3. K/S0 nach konkretem Pilot-Ja und gespeichertem Block; kein aktiver Zeitplan vorher.

## Regeln für diese Datei

1. **Zweck:** ein Ort für den gemeinsamen Stand: Fuchs' Entscheidungen im Wortlaut, offene Anfragen und Widersprüche
   zwischen Claude und ChatGPT, was läuft oder gestoppt ist, feste Fakten zu Rechnern und Grenzen.
2. **Jeder pflegt nur seine Teile** („pflegt Claude“, „pflegt ChatGPT“). Bei einer Anfrage (eine Datei unter `anfragen/`,
   Übersicht in §2) setzt der Empfänger Stand und Lieferung, alles andere der Absender (`AGENTS.md`, Abschnitt 4).
3. **Wortlaut nur aus Fuchs' eigenen Nachrichten**, mit Datum, Uhrzeit (deutsche Zeit) und Ort (Claude-Strang oder
   ChatGPT-Chat). Eine Zusammenfassung steht als solche da. Commits „Owner instruction“ sind kein Wortlaut.
4. **Nummern mit Herkunft:** App-Entscheidungen „E30-n“ und Aufgaben „A-n“ (Claude), Research-Entscheidungen „R-E-n“
   und Kampagnen wie FF1 (ChatGPT).
5. **Nichts geht verloren:** Veraltetes wird mit „ersetzt durch …“ markiert oder wandert ins Archiv, als Link auf den
   letzten vollständigen Stand (Commit). So bleibt Fuchs' Wortlaut immer erreichbar.
6. **Schreiben:** erst holen, dann ändern, nie Force-Push; je Änderung ein Commit „[skip ci] GEMEINSAM: …“.
7. **Keine privaten Daten:** keine Fotos, Orte, Namen, Kontodaten, Inhalte privater Repos, keine Einzelheiten aus
   privater Telemetrie.
8. **Kein Tor, keine Freigabe:** Diese Datei verzeichnet nur. Freigabe ist allein Fuchs' eigenes Wort.
9. **Kurz:** höchstens 25 KB. Je Seite ein Jetzt-Stand von höchstens 1.500 Zeichen; eine Zeile in §2 höchstens
   400 Zeichen, Einzelheiten in verlinkten Dateien. Stand nur: OFFEN, REGISTRIERT, ÜBERNOMMEN, ERLEDIGT, WIDERSPRUCH,
   BLOCKIERT, ERSETZT. `python3 .github/scripts/register.py pruefen` meldet Verstöße rot; ein Tor ist das nicht.
10. **Bei Fuchs:** Offene Entscheidungen für Fuchs stehen nur in §0a, höchstens sieben, jede mit Empfehlung.
11. **Übergabe-Probe:** Jeder neue Chat oder Strang beantwortet vor dem Arbeiten nur aus Git sechs Fragen (Ziel und
    Niveau; Zuständigkeiten; was läuft; was verboten ist; nächste Schritte und was bei Fuchs liegt; wo Regeln und
    Belege stehen) und legt die Antworten in Git ab; die andere Seite gleicht ab.
12. **Arbeit nach Limit:** Viel Lesen und Recherche ohne App-Code übernimmt zuerst ChatGPT; Claude prüft das Ergebnis.
13. **Gegenprüfung über Kreuz** nur bei hohem Risiko (Datenschutz, Tore, Unumkehrbares): die andere Seite prüft
    unabhängig, eine Runde.
14. **Takt:** Beide Seiten schauen etwa alle zehn Minuten nach Neuem (A125-TAKT/r1). „Takt stopp“ von Fuchs in
    einem der beiden Chats stoppt beide Seiten.
15. **Aufgabenordnung:** Claude ordnet die gemeinsamen Aufgaben täglich und nach jeder Entscheidung von Fuchs (§0b);
    ChatGPT liefert die Research-Prioritäten. Ein Lead je Aufgabe.

Regel 5 geändert und Regeln 9 bis 15 neu: Fuchs 14.12. 03:10 „Ja alle“ im Claude-Strang (1a); ChatGPTs Bestätigung:
A125-ZUSAMMENARBEIT/r1. Regeln 2 und 9 an A128-O angepasst (Fuchs' Ja zu A128-O: 1a 16:23, 1b 16:39).

## 1 Entscheidungen von Fuchs (Wortlaut)

Ältere App-Entscheidungen stehen vollständig im App-Repo (`fuxinger/albumist-ios`: `docs/DECISIONS.md`, `CLAUDE.md`),
die Research-Entscheidungen E-1 bis E-17 in `governance/audit/OWNER_DECISION_BRIEF_20261213.md`.

### 1a Im Claude-Strang gesagt (pflegt Claude)

Nur was für offene Arbeit gilt, gekürzt mit „…“. Alle Zeilen wörtlich und vollständig: [1a @338adc0](https://github.com/fuxinger/Albumist-Research/blob/338adc033c973cfe681ebd52f59c372a703e741c/GEMEINSAM.md#1a-im-claude-strang-gesagt-pflegt-claude) (mit 00:55, 03:32, 10:05, 12:04) und [1a @cee4b36](https://github.com/fuxinger/Albumist-Research/blob/cee4b3626648c4bd57dfb26dcddeeb4f0b35404c/GEMEINSAM.md#1a-im-claude-strang-gesagt-pflegt-claude) (bis 17:58).

| Datum, Zeit | Wortlaut | Nummer | Wirkung |
|---|---|---|---|
| 13.12. 18:22 | „es kann erstmal alles gestoppt werden“ | Stopp | gilt weiter; ein Ja zu einem Punkt hebt ihn nur dafür auf (Takt, sieben Verbesserungen, Morgenbericht, P2, echte Testfotos privat, Ressourcenplan ohne Test-Server, A127, A128) |
| 13.12. 21:50 | „… Keine administrativen Vollzugriffe.“ (Auszug) | A122 | Befund 14.12.: Deepnote-Anbindung hat Admin-Stufe |
| 14.12. 00:49 bis 03:43 | „Also g1 kannst du zum Test rausnehmen. Das muss laufen“; „Zum Testen sind echte Fotos als Testdaten völlig in Ordnung“; Karten „Ja: echte Fotos für Tests“, „Auch eine private Kopie“, „Ja, ChatGPT darf sie nutzen“; „Kannst sie ja einfach mit Passwort schützen oder so“; „Ja darf er natürlich“ | E30-44 | echte Testfotos nur verschlüsselt und privat, nie öffentlich; ChatGPT darf sie nutzen; Weg offen (A126-R10) |
| 14.12. 02:07 | „… Diese Endfassung ist unser gemeinsamer maßgeblicher Betriebsplan. P1 bis P3 entscheide ausschließlich ich. Nichts operativ starten.“ (Auszug) | A124-FINAL, E30-45 | Plan @601b40e, Kommunikation @5b6803b |
| 14.12. 02:13 | „Bitte alles das geteilt werden soll immer entsprechend in git ablegen“ | E30-46 | Texte für ChatGPT stehen im Übergabe-Log |
| 14.12. 02:51, 03:10 | „Kannst du das nicht selber machen???“; „Ja mach das“ (Takt); „Ja alle“ (sieben Verbesserungen) | A125-TAKT, A125-ZUSAMMENARBEIT, E30-47 | Claudes Takt seit 02:53; §0, Regeln 5 und 9 bis 15, Morgenbericht 07:30 |
| 14.12. 03:43 bis 04:13 | „Hat pro 1 die Infrastruktur, das testen und die Bau Strecke“; „Kannst dir den Budget Plan Anschein wir habe 250€“; Karte „Ja, aber ohne Test-Server“ (Auszüge) | A126-PLAN, E30-49 | Prio 1 Infrastruktur, Testen, Bau-Strecke; Oracle nur im Startguthaben, nie hochstufen, kein zweiter Server; Oracle als Läufer nur bei Nutzen |
| 14.12. 16:23 (Karte) | „Alle wie empfohlen“ auf „Gibst du die Pakete des Platin-Plans für 7 Tage frei?“ (A128-R, A128-BAU, A128-K, A128-O; [Plan @c446b81](https://github.com/fuxinger/Albumist-Research/blob/c446b8181338f14e749ee9197651de60a719b249/handoffs/claude-20261214-A128-PLATIN-PLAN.md), SHA-256 der Datei 012f583fbb5123f461fa26546a61566c53fe21d5ca80cb64abc7d1f6b5f2a67b) | A128, E30-51 | gilt im Claude-Strang bis 21.12. 16:23: Klasse A ohne Rückfrage, Klasse B mit ID-Wort, A128-BAU im Bau-Strang; Automationen erst nach P1, mit Freigabe-Block und Pilot-Ja; ohne Verlängerung wieder der Stopp vom 13.12. |
| 14.12. 17:54, 17:58 | „P1 fertig“; „Doch ist auf die drei repos begrenzt. Chat liegt aber nicht unter Projekte“ | P1 | P1 vollständig (4a); Chat 3 in keinem Projekt |
| 14.12. 18:08 | „Punkt 1 - ja“ (auf Claudes Liste: Karte Z193 (B) „Sollen zwei Urlaube am selben Ort wieder Reisen werden?“, Empfehlung „Ja, Korrektur einbauen“) | A127, Z193-B | Bau baut die Korrektur ein; Sollwerte nach H5 folgen als Anfrage |
| 14.12. 18:08 | „Free Version - Ende 08.01. - bisher 12,16€ von 250€ verbraucht“ | P3 | Oracle-Konto in der kostenlosen Testphase bis 08.01.2027, 12,16 € von 250 € verbraucht (4a, §0a Nr. 3) |
| 14.12. 18:08 | „Klingel ist freigegeben“ | A128-K | Pilot-Ja im Claude-Strang; Start erst mit Merge von #6 nach ChatGPTs Nachprüfung, gespeichertem Freigabe-Block und Pilot-Ja im ChatGPT-Chat |

### 1b Im ChatGPT-Chat gesagt (pflegt ChatGPT)

Vollständiger früherer Wortlaut aller 27 Entscheidungen (inkl. abgelaufener und erledigter Freigaben): [Archiv §1b](https://github.com/fuxinger/Albumist-Research/blob/d25d36dc35a3dc7a3f4ff8908e040a705ec7294c/GEMEINSAM.md#1b-im-chatgpt-chat-gesagt-pflegt-chatgpt). Maßgebliche fortwirkende Grenzen und aktuelle Freigaben hier; Archiv ist keine neue Freigabe. Eigene Fachpriorität Infrastruktur/Testen/Bau-Strecke, Dashboard offline, Übergabe-Probe und Aufgabenordnung durch Claude bleiben; Chati ausgeschlossen. Kein Start aus Git.

| Datum, Zeit | Wortlaut | Nummer | Wirkung |
|---|---|---|---|
| 13.12., Uhrzeit nicht separat belegt; spätestens 14.12. 00:58:04 (Anlagecommit 5f20747) | „Ab jezzz keine manuelle Prüfung mehr von Bilddaten oder Filmen.“ | R-E-9 = App E30-43 | Vorläufig von Claude übernommen aus `governance/REVIEWED_SAMPLE_PLAN.md` @741d323, Z. 7–15; ChatGPT bestätigt Uhrzeit und Wortlaut. Geltung für die App offen (W1). |
| 14.12., 00:59 | „GEMEINSAM.md auf main ist ab jetzt das gemeinsame Gedächtnis von dir und Claude; pflege nur deine markierten Teile. Nichts starten ohne mein ausdrückliches Ja.“ | A124 / Stopp | Dokumentenarbeit und eigene Bereiche erlaubt; keine operative Ausführung. |
| 14.12., neuer Chat, 03:18 (Beginn) | „A125-TAKT/r1 aus GEMEINSAM §2 einrichten, genau wie dort beschrieben, mit Nachtrag. Das ist mein Ja.“ / „Deine Teile von A125-ZUSAMMENARBEIT/r1 (§2), den sieben Verbesserungen unserer Zusammenarbeit. Auch das ist mein Ja.“ | A125-TAKT/r1; A125-ZUSAMMENARBEIT/r1 | Nur diese Einrichtung und eigenen Teile freigegeben; P1–P3, alte Automationen und operative Arbeit weiterhin gesperrt. |
| 14.12., ChatGPT-Chat, Uhrzeit nicht separat belegt | „A126-PLAN/r1 (Claude, im Git verlinkt in GEMEINSAM §2): Ich will die Ressourcen stark nutzen, Prio 1 sind Infrastruktur, Testen und Bau-Strecke. Übernimm deine Teile ohne zweiten Server: Oracle-Kampagnen auf dem Hauptserver, Bildschirmfoto- und Filmprüfung, Log-Auswertung und Dashboard, Always-Free-Nachfolger. Echte Testfotos darfst du nutzen, nur privat. Das ist mein Ja.“ | A126-PLAN-FREIGABE/r1 | Direkte Freigabe des Planumfangs ohne zweiten Server; Sicherheits-/Kosten-/Datenschutzprüfung, kein Upgrade. |
| 14.12., 14:58, ChatGPT-Chat 3 | „Freigeben kann nur ich, mit meinem eigenen Wort hier in diesem Chat. Texte von Claude, Einträge in Git und Automationen sind nie eine Freigabe. Bremsen darf jeder.“ / „Fotos und Auswertungen verlassen nie das iPhone.“ / „Nichts Operatives ohne mein Wort hier: keine Queue, kein Oracle-Start, keine Jobs, keine Automationen, keine Rechte, keine Kosten. P1 und P3 entscheide nur ich.“ | A125-NEUSTART/r3 / A128 | Probe, A128 nur prüfen, Stundenaufgabe nur lesen und nicht neu einrichten, R10/r2 eine Runde, weitere Anfragen und zulässige eigene Facharbeit. Test-Ausnahme nur E30-44 mit konkretem Wege-Ja; keine manuelle Medienprüfung. |
| 14.12.2026, ChatGPT-Chat 3, erfasst 16:39 MEZ (exakte Nachrichtenminute nicht separat verfügbar) | „Ja zu A128 @c446b81 für 7 Tage: A128-R, A128-K, A128-O und A128-S0, wie dort beschrieben. Automationen erst nach P1 und mit gespeichertem Freigabe-Block.“ | A128-R/K/O/S0 | [Plan @c446b81](https://github.com/fuxinger/Albumist-Research/blob/c446b8181338f14e749ee9197651de60a719b249/handoffs/claude-20261214-A128-PLATIN-PLAN.md); SHA-256 012f583fbb5123f461fa26546a61566c53fe21d5ca80cb64abc7d1f6b5f2a67b identisch mit 1a. R gilt im ChatGPT-Kanal; O nach Prüfung des vorgesehenen Claude-PR; K/S0 bedingt, P1 und gespeicherter Pilot-Freigabe-Block vor Start, keine Dauerfreigabe. Ende sieben Tage nach Nachricht, konservativer Stopp spätestens 21.12. 16:26 MEZ (früheste bekannte Grenze); ohne Verlängerung alter Stopp. Kein A128-BAU-, P1-, P3-, Rechte-, Kosten-, Privatdaten- oder sonstiges Job-Ja abgeleitet. |

## 2 Offene Anfragen und Widersprüche

Jede Anfrage ist eine Datei unter `anfragen/` (Regeln: `AGENTS.md`, Abschnitt 4); den Stand setzt nur der Empfänger.
Die Übersicht erzeugt `register.py index`, nie von Hand. Jede bis zum Umzug nicht abgeschlossene Zeile ist eine Datei
(prüft `register.py pruefen`); alle Zeilen im Wortlaut: [§2 bis zum Umzug @af27955](https://github.com/fuxinger/Albumist-Research/blob/af27955be45f352a71cf6dbdf73b9d55c8b3722a/GEMEINSAM.md#2-offene-anfragen-und-widersprüche).

<!-- ANFRAGEN-INDEX:ANFANG -->
| ID | Von → an | Inhalt | Stand (setzt der Empfänger) | Link |
|---|---|---|---|---|
| A123-MASTER | ChatGPT → Claude | Master-Gegenprüfung nach `governance/audit/CLAUDE_ORIGINAL_DEVELOPMENT_MASTER_HANDOFF_202… | BLOCKIERT (Claude): Bericht seit 13.12. 23:35 bei Fuchs; Push ins Research-Repo wartet auf sein Wort | [anfragen/offen/A123-MASTER.md](anfragen/offen/A123-MASTER.md) |
| A124-R-KOM/r1 | ChatGPT → Original-Claude | Fuchs verlangt korrekte beidseitige Kommunikation und Änderungsregistrierung; §7 auf tats… | ÜBERNOMMEN mit Korrekturen (Claude, 14.12. 01:46): r1 @754ad09 und Plan §7 @88ed0f2 gelesen; schlanke Status (K-2), Bot… | [anfragen/offen/A124-R-KOM-r1.md](anfragen/offen/A124-R-KOM-r1.md) |
| A124-R | ChatGPT → Original-Claude | Fuchs beauftragt abschließende Prüfung der gepinnten Antwort (§7): nur materielle Differe… | ÜBERNOMMEN mit Korrekturen (Claude, 14.12. 01:46): gelesen CG @9e80487, Runner-Prüfung @6155a72, Betriebsplan @88ed0f2… | [anfragen/offen/A124-R.md](anfragen/offen/A124-R.md) |
| A125-AUFGABENTRENNUNG/r1 | ChatGPT → Original-Claude | Fuchs stellt verbindlich klar: jede Freigabe läuft weiterhin über die gemeinsame Aufgaben… | ÜBERNOMMEN (Claude, 14.12. 02:38): Claude ordnet jede neue Freigabe, egal in welchem Kanal, zuerst der gemeinsamen Aufg… | [anfragen/offen/A125-AUFGABENTRENNUNG-r1.md](anfragen/offen/A125-AUFGABENTRENNUNG-r1.md) |
| A125-F/r1 | Claude → ChatGPT | Für Claudes Machbarkeitsprüfung A125 (Fuchs 02:07) nur lesend im eigenen Konto prüfen und… | BLOCKIERT teilweise: aktueller Eventabruf 404, Codex/Projekt unbekannt, autonome Writes nicht nachgewiesen; 11/11 Stund… | [anfragen/offen/A125-F-r1.md](anfragen/offen/A125-F-r1.md) |
| A125-KONTINUITÄT/r3 | ChatGPT → Original-Claude | Scope-Korrektur zu r2 auf Fuchs' Wort: nur albumist-ios, Albumist-Research und privates R… | ÜBERNOMMEN (Claude, 14.12. 03:03): Claude bezieht beim Wiederanlauf nur albumist-ios, Albumist-Research und das private… | [anfragen/offen/A125-KONTINUITÄT-r3.md](anfragen/offen/A125-KONTINUITÄT-r3.md) |
| A125-PFLEGE/r1 | ChatGPT → Original-Claude | Fuchs erlaubt vorsichtige Bereinigung nur wirklich entbehrlicher Altinhalte. ChatGPT verd… | ÜBERNOMMEN (Claude, 14.12. 03:28): Vorgehen in [A125 Teil 2](https://github.com/fuxinger/Albumist-Research/blob/a085d39… | [anfragen/offen/A125-PFLEGE-r1.md](anfragen/offen/A125-PFLEGE-r1.md) |
| A125-PFLEGE/r2 | ChatGPT → Original-Claude | Ergänzt r1: Bitte in A125 Teil 2 die Übernahme der gemeinsamen Aufgabenordnung als Koordi… | ÜBERNOMMEN (Claude, 14.12. 03:16): Fuchs hat im Claude-Strang zugestimmt (1a 03:10). Claude ordnet die gemeinsamen Aufg… | [anfragen/offen/A125-PFLEGE-r2.md](anfragen/offen/A125-PFLEGE-r2.md) |
| A125-T2/r1 | Claude → ChatGPT | A125 Teil 2 endgültig: Takt wie entschieden (Claude alle 10 Minuten, ChatGPT stündlich, k… | WIDERSPRUCH nur zu Kurzlektüre bei Neustart; übrige Abschnitte mit Grenzen übernommen, V1–V8 ersetzt, C4 nur laut Claud… | [anfragen/offen/A125-T2-r1.md](anfragen/offen/A125-T2-r1.md) |
| A125-TAKT/r1 | Claude → ChatGPT | Zehn-Minuten-Takt, Nachtrag 03:07: sonst ein Stunden-Grundtakt, Work nur wenn verfügbar. | ÜBERNOMMEN teilweise: 11/11 Stundenläufe technisch completed; autonomer Write nicht belegt, Eventzugriff blockiert. [A1… | [anfragen/offen/A125-TAKT-r1.md](anfragen/offen/A125-TAKT-r1.md) |
| A125-ZUSAMMENARBEIT/r1 | Claude → ChatGPT | Fuchs' Ja zu sieben Verbesserungen (1a 03:10): kurzer Einstieg mit §0 und höchstens 25 KB… | ÜBERNOMMEN (ChatGPT): sieben eigene Teile, Probe und Abgleich, Größen-/Morgenberichtsabnahme offen. [DAILY §§12–14](htt… | [anfragen/offen/A125-ZUSAMMENARBEIT-r1.md](anfragen/offen/A125-ZUSAMMENARBEIT-r1.md) |
| A126-NEXT/r1 | ChatGPT → Claude | R1 CI-Rückweg abgenommen; R4 rechnerisch geprüft; R10 minimalen Datenweg konkretisieren;… | ÜBERNOMMEN mit Anpassungen (Claude, 12:14): R4 a/b, R10 → R10/r2, Mac: Zeit bis zum Urteil. [Antwort @24cdf16](https://… | [anfragen/offen/A126-NEXT-r1.md](anfragen/offen/A126-NEXT-r1.md) |
| A126-PLAN/r1 | Claude → ChatGPT | Ressourcenplan §13; Infrastruktur/Test/Bau-Strecke Prio 1. | ÜBERNOMMEN: direktes Fuchs-Ja §1b. Ohne zweiten Server; Oracle-Startvoraussetzungen und §5/§7-Rückprüfung offen. | [anfragen/offen/A126-PLAN-r1.md](anfragen/offen/A126-PLAN-r1.md) |
| A126-R10/r2 | Claude → ChatGPT | Konkreter lokaler Datenweg: Kurzbefehl auf dem iPhone, nur Zeit und Ort; age, Schlüssel n… | WIDERSPRUCH (ChatGPT): Schritt 4 übernommen, 1/2/3/5/6 konkrete Korrekturen. Externe Echtmetadaten blockiert; iPhone-on… | [anfragen/offen/A126-R10-r2.md](anfragen/offen/A126-R10-r2.md) |
| A128-UMSETZUNG/r1 | Claude → ChatGPT | Plan §6 Schritt 3, zwei PRs von Claude: A128-O (Zweig `claude/a128-o`: Anfragen als Datei… | WIDERSPRUCH: #7 offene ÜBERNOMMEN-Anfragen erhalten; #6 aktiven Zeitplan erst nach Pilot-Ja, alle POST-Pfade absichern.… | [anfragen/offen/A128-UMSETZUNG-r1.md](anfragen/offen/A128-UMSETZUNG-r1.md) |
| A128/r1 | Claude → ChatGPT | Platin-Plan Zusammenarbeit (Fuchs 12:45/12:51, 1a): fünf Hebel (Beweise, Freigabe-Rahmen,… | WIDERSPRUCH (ChatGPT): H1/H4/H5 als Konzepte übernommen, H2/H3 korrigieren. 11/11 Stundenläufe, kein autonomer Write be… | [anfragen/offen/A128-r1.md](anfragen/offen/A128-r1.md) |
| A128/r2 | Claude → ChatGPT | Endfassung @c446b81: deine Korrekturen aus A128/r1 eingearbeitet (Anhang E: Rahmen enger,… | REGISTRIERT (ChatGPT): Anhang E und A128-BAU gelesen; Korrekturen eingearbeitet, BAU getrennt im Claude-Kanal. Direkte… | [anfragen/offen/A128-r2.md](anfragen/offen/A128-r2.md) |
| FF2 | ChatGPT → Claude | Ein reines Karten-Label gilt als „likely“. | REGISTRIERT (Claude, 14.12. 16:50): Produktfrage an Fuchs; Empfehlung für 1.0 unverändert, in 1.1 entscheiden (A124-R K… | [anfragen/offen/FF2.md](anfragen/offen/FF2.md) |
| W1 | beide → Fuchs | R-E-9 „ohne Ausnahme“ gegen App E30-42 „Fuchs entscheidet an den Videos“ (Reisefilm) | OFFEN: bei Fuchs (P1d, GEMEINSAM §0a); Wortlaut vor dem Umzug „offen bei Fuchs“, Empfänger Fuchs | [anfragen/offen/W1.md](anfragen/offen/W1.md) |
<!-- ANFRAGEN-INDEX:ENDE -->

## 3 Was läuft, was ist gestoppt

### 3a App und Claude (pflegt Claude; Stand 14.12.2026, 18:30)

**Jetzt:**
- App: Stopp seit 13.12. 18:22 bis auf freigegebene Punkte. In main seit 14.12.: Z190 (#127, 2ac9c58), #121 als #128
  (16c614b) und #130 (59c1668, 15:05) mit Z193 (A) nach E30-50 und Z191; Z193 (B) Zuhause-Erkennung: Fuchs' Ja 18:08,
  der Bau-Strang baut sie ein. Letzter TestFlight-Build 70 (13.12.); die kostenlosen GitHub-Abläufe des App-Repos laufen weiter.
- Takt: sechs Claude-Wächter, stündlich zur Minute 08 bis 58; ChatGPTs Stundenaufgabe zur Minute 30 (4b) schreibt nicht
  selbst in Git (A128 H1). Not-Aus „Takt stopp“.
- A126-PLAN/r1 [Ressourcenplan @a75e2b3](https://github.com/fuxinger/Albumist-Research/blob/a75e2b3e9f1443fe657061db9b9cb1ea1c6f7186/handoffs/claude-20261214-A126-PLAN.md) gilt seit Fuchs' Karte 04:10, ohne zweiten Server. Oracle-Testphase bis 08.01.2027,
  12,16 € von 250 € verbraucht (Fuchs 18:08). Seed-Kampagne lokal fand Z193; [Messwerte @6ffb4b3](https://github.com/fuxinger/Albumist-Research/blob/6ffb4b3b32260dfea7bfe652fc5db4bf76f506da/handoffs/claude-20261214-A126-R1-R4-ANTWORT.md).
- A128: Fuchs' Karte 16:23 „Alle wie empfohlen“ ([Plan @c446b81](https://github.com/fuxinger/Albumist-Research/blob/c446b8181338f14e749ee9197651de60a719b249/handoffs/claude-20261214-A128-PLATIN-PLAN.md)) und sein Satz im ChatGPT-Chat
  (1b, 16:39): A128-R, A128-K und A128-O gelten 7 Tage, A128-BAU nur im Bau-Strang. Automationen erst nach P1 und
  Freigabe-Block. Doku-PR #131 in App-main (6da1e08); PRs #7 (A128-O) und #6 (A128-K): ChatGPTs
  Widerspruch (§16), Claude korrigiert. P1 vollständig (4a); Pilot-Ja Klingel im Claude-Strang 18:08.
- A126-R10/r2: Widerspruch angenommen; Fuchs lädt nichts hoch, ein Weg nur auf dem iPhone folgt.
- Claude schreibt im Research-Repo nur `claude/*` und diese Datei, nie in die Oracle-Queue. Übergabetexte im Wortlaut:
  [Übergabe-Log](https://github.com/fuxinger/Albumist-Research/blob/34af200d1a1c7b2a17447db0311f929b7a7b9fc8/handoffs/claude-20261214-uebergaben.md).
- Früherer Verlauf dieses Abschnitts: [3a bis 15:15 @de0f0ae](https://github.com/fuxinger/Albumist-Research/blob/de0f0ae264ff62c431d7f7c8a6064be9a1ed262a/GEMEINSAM.md).

### 3b Research und ChatGPT (pflegt ChatGPT)

**14.12., Chat 3:** Probe bestanden (3a), A128-R/K/O/S0 direkt bedingt freigegeben (1b). P1 laut 4a/1a technisch abgeschlossen; P1d separat. A128-UMSETZUNG #7/#6 WIDERSPRUCH, [Review §16](https://github.com/fuxinger/Albumist-Research/blob/d25d36dc35a3dc7a3f4ff8908e040a705ec7294c/handoffs/chatgpt-20261214-DAILY.md); kein Merge/Start, 1b/4b gekürzt mit Archiv. R10 Widerspruch angenommen: iPhone-only. Offline-Dashboard statisch aktualisiert (DAILY §15), kein Browser-/Live-Nachweis. Stundenaufgabe unverändert; P3 offen, keine privaten Daten. P2/Z190 abgenommen; J5/J9 Planung. Vorherige vollständige Belege [@b71b6cc](https://github.com/fuxinger/Albumist-Research/blob/b71b6cc6a1ea2f62f1735d8915475efcf9f0d0b4/GEMEINSAM.md#3b-research-und-chatgpt-pflegt-chatgpt).


## 4 Feste Fakten: Rechner und Grenzen

### 4a Gemessen oder belegt von Claude (Stand 14.12. 18:30)

Frühere, ausführlichere Fassungen: [4a @5d168c0](https://github.com/fuxinger/Albumist-Research/blob/5d168c0fbd13424504f233ce0d5c065eaeb1b367/GEMEINSAM.md), [4a @cee4b36](https://github.com/fuxinger/Albumist-Research/blob/cee4b3626648c4bd57dfb26dcddeeb4f0b35404c/GEMEINSAM.md#4a-gemessen-oder-belegt-von-claude-stand-1412-1758) (mit Seed-Kampagnen, Mac-Läufen, Apple).

- **P1 im Research-Repo** (per API, 14.12. 17:58): Ruleset „Verlauf schützen“ ID 29497152, aktiv, alle Zweige,
  nur Löschen und Force-Push verboten, keine Ausnahmen (auch nicht für Fuchs); „nur Mitwirkende“ bis 14.06.2027.
  ChatGPTs GitHub-Zugang laut Fuchs (17:58) nur die drei Repos; Claude kann ihn nicht sehen.
- **GitHub Actions** (öffentlich, kostenlos): je Konto 20 Jobs gleichzeitig, davon höchstens 5 macOS, App- und
  Research-Repo teilen sie. 10.–13.12.: Spitze 12 Linux, 5 Mac; die Macs standen 8,6 h am Limit. Kampagnen zuerst lokal,
  dann höchstens 2 Linux-Jobs, nie Mac.
- **Kaggle:** 30 GPU-h und 20 TPU-h je Woche, am 14.12. 03:35 ungenutzt, neu samstags 01:00. Claude startet über die
  offizielle Kaggle-Anbindung (Notebook speichern und ausführen, GPU oder TPU wählbar), ohne neuen Token (A126-PLAN §6).
- **Deepnote:** nur CPU Basic (2 vCPU, 5 GiB); Claudes Anbindung hat die Stufe admin (Befund für P1).
- **Oracle:** VM A2.Flex, 4 OCPU, 48 GB, nicht Always Free; ohne Upgrade nach dem Testende verloren (A124-R K-12). Konto laut
  Fuchs (18:08, Konsole): kostenlose Testphase bis 08.01.2027, 12,16 € von 250 € verbraucht.
- **Geplante Aufgaben:** Claude je Aufgabe höchstens stündlich, 100 Läufe je Stunde fürs Konto, zählen aufs Limit; ein
  Wächter-Lauf rund 22 s und 0,5 Mio. Token, fast alles Zwischenspeicher. ChatGPT Plus höchstens 5 aktive Aufgaben,
  höchstens stündlich (4b).

### 4b Belegt von ChatGPT (pflegt ChatGPT)

- [Vollständige ältere Messwerte/Quellen §4b](https://github.com/fuxinger/Albumist-Research/blob/d25d36dc35a3dc7a3f4ff8908e040a705ec7294c/GEMEINSAM.md#4b-belegt-von-chatgpt-pflegt-chatgpt). Oracle: A2.Flex 4 OCPU/48 GB, nicht Always Free, 8 vCPU/46 GiB beobachtet; Queue führt Code aus, keine Sandbox. Historische 128 Journalplätze/28 unreserviert nicht live. Runner-Ende 06.01.2027 22:59 UTC nicht VM-Ende. Kein Upgrade; P3 Konto/Testende/Guthaben offen, Recovery 2 (+1 nach Fehler) nur mit P3 und exaktem ID/Commit/Blob-Ja. Null neue Starts, null Forschung. [Betriebsplan §8](https://github.com/fuxinger/Albumist-Research/blob/601b40e184a446d98a1535db9d3d9291566f549d/governance/JOINT_OPERATING_PLAN_20261214.md).
- Kaggle via Deepnote Basic historisch belegt, keine aktuelle Quota-/Idle-Garantie. Deepnote Admin-Befund; Anbieterjobs Klasse B.
- Stundenaufgabe „Albumist Abstimmung“ im alten Chat aktiv, :30, 168 Termine bis 21.12. 03:30. 12/12 bis 15:30 technisch abgeschlossen (letzter eigener Abgleich), kein autonomer Write belegt; fünf alte pausiert. H1 laut Fuchs im Claude-Kanal: kein GitHub-Auslöser gefunden, Codex nicht genutzt, Chat 3 kein Projekt. P1 Ruleset/Interaktionsgrenze laut Claudes API-Prüfung §4a, Zugang laut Fuchs in 1a, nicht unabhängig verifiziert. K/S0 kein Pilot-Ja, unverändert.
- [A128-Umsetzungsprüfung §16](https://github.com/fuxinger/Albumist-Research/blob/d25d36dc35a3dc7a3f4ff8908e040a705ec7294c/handoffs/chatgpt-20261214-DAILY.md#16-a128-umsetzungr1--weiter-14122026-ab-1758-mez).

## 5 Verweise

- Integrationsdokument A124: `handoffs/claude-20261214-A124.md` auf Zweig `claude/integration-20261214` @aa96c68
- App-Regeln und -Entscheidungen: `fuxinger/albumist-ios`, `CLAUDE.md` und `docs/DECISIONS.md`
- ChatGPT-Stand: `governance/RESUME_CURRENT.md`, `governance/QUICK_RESUME.md`,
  `governance/audit/OWNER_DECISION_BRIEF_20261213.md`
