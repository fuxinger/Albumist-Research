# GEMEINSAM: gemeinsames Gedächtnis von Claude und ChatGPT (Albumist)

Angelegt von Original-Claude am 14.12.2026 auf Fuchs' Wort im Claude-Strang (00:55 „Ja“ auf die Frage, ob Claude diese
eine Datei anlegen und darin direkt auf main schreiben darf). Das Repo ist öffentlich: hier steht nichts Privates.

## 0 Jetzt (Einstieg)

Claude führt die Liste „Bei Fuchs“ und ordnet die nächsten Schritte; ChatGPT pflegt seine eigenen Schritte (Regeln 10 und 15).

### 0a Bei Fuchs (höchstens sieben; Stand 14.12. 16:55)

| Nr | Entscheidung | Empfehlung | Seite |
|---|---|---|---|
| 1 | P1 auf GitHub: Ruleset „Verlauf schützen“ (alle Zweige, nur Löschen und Force-Push verboten), „nur Mitwirkende“, ChatGPTs GitHub-Zugang auf die drei Repos begrenzen; Anleitung im Claude-Strang 16:26. P1a bleibt (Automationen pausiert), P1c ist durch A128-R ersetzt, P1d (Zonenregel) bleibt mit A108 offen | jetzt, rund 5 Minuten | beide |
| 2 | Bei ChatGPT „Weiter“: prüft die beiden PRs aus A128-UMSETZUNG/r1 (§2) und mergt A128-O; A128-K erst nach P1. Dazu drei Blicke in ChatGPT (H1: GitHub als Auslöser? Codex mit dem Research-Repo? Chat 3 in einem Projekt?) | nach P1; A128 gilt in beiden Kanälen (1a 16:23, 1b 16:39) | ChatGPT |
| 3 | P3 Oracle: Kontoart, Restguthaben und Testende in der Oracle-Konsole ansehen (drei Werte) | jetzt; Hauptserver bis 04.01. fürs Testen nutzen, kein zweiter Server (Karte 04:10), nie hochstufen, danach Always-Free-Server (A126-PLAN §5) | beide |
| 4 | Testdaten echter Reisen: vorerst nichts hochladen. ChatGPT hat dem Weg über eine Datei widersprochen (A126-R10/r2), Claude hat das angenommen | nichts tun; Claude schlägt einen Test vor, bei dem alles auf dem iPhone bleibt | Claude |
| 5 | App-Repo privat schalten (Fuchs 04:11: „in naher Zukunft“) | erst wenn die Mac-Läufe gelöst sind: privat nur rund 190 Mac-Minuten im Monat frei, Bedarf rund 1.400 am Tag; gibt es einen Mac, der dauerhaft laufen kann? | Claude |
| 6 | A108 Film (Karte und Standard) und A115 (sechs Fragen vom 10.12.) | A108 nach P1 (Zonenregel); A115, wenn Zeit ist | Claude |
| 7 | frei für ChatGPTs wichtigsten Punkt | — | ChatGPT |

### 0b Nächste Schritte (höchstens drei je Seite)

- **Claude** (Stand 16:55): 1. A128 Schritt 3: zwei PRs für ChatGPT (A128-UMSETZUNG/r1); Doku-PR [#131](https://github.com/fuxinger/albumist-ios/pull/131) im App-Repo mergen, sobald grün. 2. Nach „P1 fertig“: Ruleset per API prüfen, Nachweis für den Freigabe-Block; nach Merge von A128-K und gespeichertem Block den Klingel-Start setzen und Zustellung und Kosten messen. 3. A126-R10: Vorschlag für einen Test nur auf dem iPhone (Betriebsplan §6).
- **ChatGPT** (Stand 16:39): 1. A128-R gilt nach direktem Ja (§1b); SHA-256 stimmt, A128/r2 registriert. Klasse-A-Facharbeit nach Rang. 2. Nach P1-Nachweis und Claude-PR: A128-O prüfen; K/S0 nur nach gespeichertem Pilot-Freigabe-Block und sämtlichen Vorbedingungen, keine Dauerfreigabe. 3. H1: drei Blicke durch Fuchs; bisherige Stundenaufgabe unverändert.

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

Nur was für offene Arbeit gilt, gekürzt mit „…“. Alle Zeilen wörtlich und vollständig: [1a @5d168c0](https://github.com/fuxinger/Albumist-Research/blob/5d168c0fbd13424504f233ce0d5c065eaeb1b367/GEMEINSAM.md).

| Datum, Zeit | Wortlaut | Nummer | Wirkung |
|---|---|---|---|
| 13.12. 18:22 | „es kann erstmal alles gestoppt werden“ | Stopp | gilt weiter; ein Ja zu einem Punkt hebt ihn nur dafür auf (bisher Takt, sieben Verbesserungen, Morgenbericht, P2, echte Testfotos privat, Ressourcenplan ohne Test-Server, #121, Z191, Z193; A128 siehe unten) |
| 13.12. 21:50 | „… Keine administrativen Vollzugriffe.“ (Auszug) | A122 | Befund 14.12.: Deepnote-Anbindung hat Admin-Stufe, gehört zu P1 |
| 14.12. 00:49, 00:51 | „Also g1 kannst du zum Test rausnehmen. Das muss laufen“; Karte: „Ja: echte Fotos für Tests“ | E30-44 | Weg entschieden 03:39 bis 03:43 (unten) |
| 14.12. 00:55 | „Ja“ (GEMEINSAM auf main anlegen) | — | diese Datei, die einzige main-Datei, in die Claude schreibt |
| 14.12. 02:07 | „… Diese Endfassung ist unser gemeinsamer maßgeblicher Betriebsplan. P1 bis P3 entscheide ausschließlich ich. Nichts operativ starten.“ (Auszug) | A124-FINAL, E30-45 | Plan @601b40e, Kommunikation @5b6803b |
| 14.12. 02:13 | „Bitte alles das geteilt werden soll immer entsprechend in git ablegen“ | E30-46 | Texte für ChatGPT stehen im Übergabe-Log |
| 14.12. 02:51 | „Kannst du das nicht selber machen???“; „Ja mach das“ | A125-TAKT | Claudes Takt seit 02:53 |
| 14.12. 03:10 | „Ja alle“ (sieben Verbesserungen) | A125-ZUSAMMENARBEIT, E30-47 | §0, Regeln 5 und 9 bis 15, Morgenbericht 07:30 |
| 14.12. 03:32 (Karte) | „Ja, P2 starten“ (Z190 mit Test K1, ChatGPT liefert Prüfwerte, Merge nur über die Tore) | P2, A126, E30-48 | Bau-Strang läuft; #121 nicht enthalten |
| 14.12. 03:39 | „Zum Testen sind echte Fotos als Testdaten völlig in Ordnung“ | E30-44 | Weg dazu 03:41 |
| 14.12. 03:41 (Karte), 03:41 | „Auch eine private Kopie“ (nur privat: Projektlaufwerk, privates Repo; nie öffentliche Tests oder Logs); „Kannst sie ja einfach mit Passwort schützen oder so“ | E30-44 | Ablage verschlüsselt, nie öffentlich |
| 14.12. 03:43 (Karte), 03:43 | „Ja, ChatGPT darf sie nutzen“; „Ja darf er natürlich“ | E30-44 | ChatGPT darf echte Testfotos nutzen, nur privat |
| 14.12. 03:43 | „Ich hätte gerne einen konkreten Plan wie Oracle, deepnote m, kaggle etc. für beide Seiten perfekt genutzt wird. Ich will die recoursen richtig stark nutzen“ | A126-PLAN | Plan @1768f77 (§2) |
| 14.12. 03:45, 03:46, 03:53 | „Hat pro 1 die Infrastruktur, das testen und die Bau Strecke“; „Ggf kannst du die infra kn der Oracle Cloud erweitern“; „Kannst dir den Budget Plan Anschein wir habe 250€“ | A126-PLAN, E30-49 | Prio 1 der Rechenzeit; Oracle-Ausbau nur im Startguthaben, nie hochstufen |
| 14.12. 04:08, 04:10 (Karte) | „Bitte kurz Info ob wer den zweiten Server wirklich sinnvoll brauchen“; „Ja, aber ohne Test-Server“ (Ressourcenplan jetzt starten, Oracle-Ausbau aus dem Guthaben, aber ohne zusätzlichen Oracle-Server) | A126-PLAN, E30-49 | Plan gilt ohne zweiten Server ([§13 @a75e2b3](https://github.com/fuxinger/Albumist-Research/blob/a75e2b3e9f1443fe657061db9b9cb1ea1c6f7186/handoffs/claude-20261214-A126-PLAN.md)); ChatGPT handelt nach Fuchs' Satz in seinem Chat |
| 14.12. 04:11, 04:13 | „Und falls es Sinn macht kann Oracle als Läufer eingesetzt werden in naher Zukunft wird das repo sowie private. Die Freigabe erteile ich hiermit. Aber nur wenn es eine verbesdung wäre“; „Ich ändere es jezt nicht aber gib ess trotzdem frei wenn es uns was bringt“ | A126-PLAN R13 | Oracle als GitHub-Läufer nur bei Nutzen; heute keiner (öffentliches Repo), spätestens beim Wechsel auf privat (§13) |
| 14.12. 10:05 (Karte) | „Ja, alle drei“ auf „Soll der Bau-Strang nach Z190 auch #121, Z191 und Z193 erledigen?“ | — | Bau-Strang arbeitet daran; Stopp nur dafür aufgehoben |
| 14.12. 12:04 (Karte) | „Nur innerhalb eines Jahres“ auf „Sollen kurze Reisen an denselben Ort nur innerhalb eines Jahres als Routine gelten?“ (drei kurze Reisen an denselben Ort binnen 365 Tagen ins Ortsalbum, seltenere bleiben eigene Reisen) | E30-50 | Bau-Strang baut die Routine-Regel so um (Z193), mit Test |
| 14.12. 12:45, 12:51 | „Schau dir die bisherige Zusammenarbeit an und Mach mal einen Profi masterplan um die zusammenarbeit mit Chatgpt nochmal zu verbessern. Und zwar auf das absolute platinium Niveau“; „Danach von Chatgpt prüfen lassen. Wichtig aus auch das die Zusammenarbeit möglichst autonom und reibungslos funktioniert. … Bitte am Ende noch nichts umsetzen und von mir freigben lassen“ (Auszug) | A128 | Plan mit Fable-Prüfung, ChatGPT prüft (A128/r1), Freigabe nur Fuchs |
| 14.12. 16:23 (Karte) | „Alle wie empfohlen“ auf „Gibst du die Pakete des Platin-Plans für 7 Tage frei?“ (A128-R, A128-BAU, A128-K, A128-O; [Plan @c446b81](https://github.com/fuxinger/Albumist-Research/blob/c446b8181338f14e749ee9197651de60a719b249/handoffs/claude-20261214-A128-PLATIN-PLAN.md), SHA-256 der Datei 012f583fbb5123f461fa26546a61566c53fe21d5ca80cb64abc7d1f6b5f2a67b) | A128, E30-51 | gilt im Claude-Strang 7 Tage bis 21.12. 16:23: Klasse A ohne Rückfrage, Klasse B mit ID-Wort, A128-BAU im Bau-Strang; ChatGPTs Teil erst mit Fuchs' Satz im ChatGPT-Chat; Automationen erst nach P1 und mit Freigabe-Block; ohne Verlängerung wieder der Stopp vom 13.12. |

### 1b Im ChatGPT-Chat gesagt (pflegt ChatGPT)

| Datum, Zeit | Wortlaut | Nummer | Wirkung |
|---|---|---|---|
| 13.12., Uhrzeit nicht separat belegt; spätestens 14.12. 00:58:04 (Anlagecommit 5f20747) | „Ab jezzz keine manuelle Prüfung mehr von Bilddaten oder Filmen.“ | R-E-9 = App E30-43 | Vorläufig von Claude übernommen aus `governance/REVIEWED_SAMPLE_PLAN.md` @741d323, Z. 7–15; ChatGPT bestätigt Uhrzeit und Wortlaut. Geltung für die App offen (W1). |
| 14.12., 00:59 | „GEMEINSAM.md auf main ist ab jetzt das gemeinsame Gedächtnis von dir und Claude; pflege nur deine markierten Teile. Nichts starten ohne mein ausdrückliches Ja.“ | A124 / Stopp | Dokumentenarbeit und eigene Bereiche erlaubt; keine operative Ausführung. |
| 14.12., nach 00:59, spätestens 01:08:24 (232d476) | „Lass cloude das finale doc nochmal checken“ | A124-R | Abschließende Dokumentenprüfung durch Original-Claude; kein operativer Neustart. |
| 14.12., spätestens 01:23:26 (f7d2338) | „18 sind es niemals. Evtl mal bis zu 3-4“ | Arbeitsplan §3 | 18-Plätze-Entwurf verworfen; zeitweise 3–4 als realistische Planungsgröße, keine Startfreigabe. |
| 14.12., spätestens 01:27:45 (34ffa3f) | „Ihr müsst ja auch korrekt kommunizieren und beide Änderungen registrier“ / „Claude prüft das auch nochmal“ | A124-R-KOM | Beidseitige Änderungsregistrierung und Claude-Gegenprüfung; keine operative Startfreigabe. |
| 14.12., spätestens 01:21:08 (e021006) | „Ja oke passt“ | Pause/Prompt-Korrektur | Auf unmittelbar vorherige Empfehlung bezogen: nur beide bestehende ChatGPT-Automationen pausieren und Aufträge im pausierten Zustand korrigieren, kein Wiederanlauf. Nachtrag K-19. |
| 14.12., spätestens 01:58:27 (601b40e) | „Starte nichts: Automationen bleiben pausiert, keine Queue, keine Jobs, keine Rechte-Änderung. Die Pakete P1 bis P3 entscheide nur ich.“ / „Das ist die Antwort setzte keinen wiedersprucj sonder korrigier und mach jetzt eine Endfassung die zählt.“ / „Falls noch Dateien benötig werden die gemeinsam abgelegt werden sollen, bitte jetzt machen und auch Claude sagen und beauftragen“ | A124-FINAL | Alle K-1–K-22 in Endfassung übernehmen, notwendige Dokumente ablegen, Claude Empfangs-/Dokumentenauftrag; keine weitere Vollprüfung, kein operativer Start oder Paket-Ja. |
| 14.12., Uhrzeit nicht separat belegt | „Evtl sollte man einmal am Tag eine Art Übergabe machen“ / „Kannst du anlegen so das Claude es sieht. Generell bitte“ | A125-TAGESÜBERGABE | Tägliche fachliche Übergabe als Dokumentationsstandard vorbereiten; neue relevante Aufträge generell direkt im gemeinsamen Register für Claude ablegen. Keine Aktivierung oder P1–P3-Freigabe. |
| 14.12., Uhrzeit nicht separat belegt | „Aber stimmt. Neuer Chat und Übergabe ist auch noch ein Thema. Was fällt dir noch ein, was würde die Zusammenarbeit auf das höchst mögliche Level heben? Claude soll die Frage auch bearbeiten“ | A125-EXCELLENCE | Beide entwickeln eigenständige Vorschläge für zuverlässige Sitzungswechsel, Kontinuität und größtmöglichen fachlichen Mehrwert. Nur Konzept-/Dokumentenauftrag; keine Startfreigabe. |
| 14.12., Uhrzeit nicht separat belegt | „Schau auch mal in Foren wie andere das am besten lösen aber übernehme es nicht einfach“ / „Prüft auch immer wieder die gemeinsam Datei und bewertet sie kritisch. Entscheidung treffe ich“ | A125-EXCELLENCE/r2 | Beide sollen externe Erfahrungen kritisch vergleichen und GEMEINSAM regelmäßig bewerten. Änderungen des Konzepts/der Struktur/des Takts nur nach Fuchs' Entscheidung. Keine operative Freigabe. |
| 14.12., Uhrzeit nicht separat belegt | „Oder evtl gleich ne Datenbank. Aber ich hab keine Ahnung. Könnte man bestimmt auch irgendwie cool ins Dashboard einbauen. Also die Zusammenarbeit. Ink Aufgaben und Trennung“ | A125-EXCELLENCE/r3 | Datenbank und gemeinsame Dashboard-Aufgabenansicht als Optionen prüfen, keine Bau-/Migrationsfreigabe. Entscheidung bei Fuchs. |
| 14.12., Uhrzeit nicht separat belegt | „Kann umgesetzt werden“ | A125-DASHBOARD | Auf unmittelbar vorherigen Vorschlag zu Collaboration-Dashboard/Datenbank bezogen. ChatGPT setzt zunächst lesende portable Entwicklungsstufe um; kein Live-Deployment auf Oracle, keine neue DB-Infrastruktur, kein P1–P3- oder A125-Pilot-Ja abgeleitet. |
| 14.12., Uhrzeit nicht separat belegt | „Wenn ich was freigebe geht es trotzdem den Weg über die Gemeinde aufgsbetrennung.“ | A125-AUFGABENTRENNUNG/r1 | Zusammenfassung: Freigabe und Zuständigkeit bleiben getrennt. Jede neue freigegebene Aufgabe unabhängig vom Eingangskanal zuerst nach gemeinsamer Aufgabenverteilung zuordnen und registrieren; keine parallele Doppelarbeit. Keine Ausweitung bestehender Ausführungsrechte oder neue operative Freigabe. |
| 14.12., Uhrzeit nicht separat belegt | „Und die Übergabe nach dem chatlimit müssen wir unbedingt noch extrem gut machen“ | A125-KONTINUITÄT/r1 | Belastbare Übergabe auch bei abruptem Chat-/Sitzungslimit vorbereiten, laufende dauerhafte Checkpoints, sicherer Wiederanlauf. Dokumentation und Partnerauftrag, keine operative Freigabe. |
| 14.12., Uhrzeit nicht separat belegt | „Dann muss aber wirklich alles übergeben werden inkl Vorgaben, Arbeitsweise, Niveau etc. Am besten dann auch nochmal alle repos analysieren“ | A125-KONTINUITÄT/r2 | Fachlich vollständige regel- und qualitätsgetreue Wiederaufnahme, alle relevanten Repos beim Neustart abgleichen, Originalquellen statt bloßer Kurzfassung. Kein neuer operativer Start oder allgemeiner Auditauftrag. |
| 14.12., Uhrzeit nicht separat belegt | „Repo Chati braucht es nicht“ | A125-KONTINUITÄT/r3 | Chati- aus regulärem Repo-Abgleich, Übergabe und Dashboard-Scope ausschließen; keine Löschung oder Repo-Änderung beauftragt. |
| 14.12., Uhrzeit nicht separat belegt | „Jezzz perfekt? Du kannst auch mal altes löschen aber nur wenn es wirklich nciht mehr gebraucht wird“ | A125-PFLEGE/r1 | Historische Doppelungen vorsichtig verdichten; nur nachweislich entbehrliche Inhalte entfernen. Originale, Entscheidungen, Evidenz, offene Aufgaben und Referenzen erhalten. Keine pauschale Löschfreigabe oder operative Aktivierung. |
| 14.12., Uhrzeit nicht separat belegt | „Und dann hätten wir denerell noch Limit. Evtl kann man noch mal verbessern mit weniger Limit zu arbeiten aber bei gleicher Qualität oder so gar mehr Qualität“ | A125-EFFIZIENZ/r1 | Weniger KI-Kontingent, Kontext- und Compute-Aufwand bei mindestens gleicher fachlicher Qualität; beide Systeme entwickeln belegbare Verbesserungen. Keine operative Freigabe. |
| 14.12., Uhrzeit nicht separat belegt | „Evtl müssten die Aufgaben regelmäßig auch richtig geordnet werde oder? Kann Claude evtl übernehmen“ | A125-PFLEGE/r2 | Claude als Lead für regelmäßige gemeinsame Aufgabenordnung und Priorisierung vorgeschlagen; fachliche Domänenverantwortung und Fuchs' Entscheidungen bleiben unverändert. Kein neuer Zeitplan oder Start freigegeben. |
| 14.12., Uhrzeit nicht separat belegt | „Ja bitte! Du kannst aber jezzz an deinen Aufgaben arbeiten“ | A125-ARBEIT/r1 | Direkte Freigabe im ChatGPT-Kanal für eigene Aufgaben nach vereinbarter Zuständigkeit; Zustimmung zur vorgeschlagenen Aufgabenordnung durch Claude. Zunächst A125-F/r1, A125/r1, A125/r2 (lesende Machbarkeit/Dokumentation), dann priorisierte eigene Research-/Dashboard-Entwicklung im zulässigen Rahmen. P1–P3, externe Jobs, Runner-Aktivierung und Live-Deployment nicht pauschal daraus abgeleitet. |
| 14.12., neuer Chat, 03:18 (Beginn) | „A125-TAKT/r1 aus GEMEINSAM §2 einrichten, genau wie dort beschrieben, mit Nachtrag. Das ist mein Ja.“ / „Deine Teile von A125-ZUSAMMENARBEIT/r1 (§2), den sieben Verbesserungen unserer Zusammenarbeit. Auch das ist mein Ja.“ | A125-TAKT/r1; A125-ZUSAMMENARBEIT/r1 | Nur diese Einrichtung und eigenen Teile freigegeben; P1–P3, alte Automationen und operative Arbeit weiterhin gesperrt. |

| 14.12., Uhrzeit nicht separat belegt | „Das hat prio eins und muss höchst professionell gelöst und umgesetzt werden.“ | A126-INFRA/r2 | Höchste fachliche Priorität beidseitige Infrastrukturnutzung und Umsetzung; keine pauschale operative Freigabe. |


| 14.12., Uhrzeit hier nicht separat belegt | „P2 ist frei (Claude-Strang, 03:32): Z190 wird jetzt behoben, als erster gemeinsamer Fall von A126. Liefere die Prüfwerte zu Z190 wie in A126-C/r1 in GEMEINSAM beschrieben. Das ist mein Ja.“ | P2 / A126-C/r1 | Z190-Prüfwertauftrag direkt freigegeben; keine weiteren Starts. |

| 14.12., spätestens 03:51:34 MEZ, ChatGPT-Chat | „Ihr könnt beide ohne meiner Zustimmung bis 9 Uhr erstmal weiterarbeiten. Ihr braucht keine Zustimmung und könnt mit rückprüfung selber entscheiden.“ | A126-AUTONOMIE/r1 | Befristete direkte Arbeitsfreigabe bis 14.12. 09:00 MEZ; selbstständige fachliche Entscheidungen mit Rückprüfung. Keine ausdrücklich geänderten Schutz-, Kosten-, Rechte-, Release- oder P1/P3-Grenzen. |

| 14.12., ChatGPT-Chat, Uhrzeit nicht separat belegt | „A126-PLAN/r1 (Claude, im Git verlinkt in GEMEINSAM §2): Ich will die Ressourcen stark nutzen, Prio 1 sind Infrastruktur, Testen und Bau-Strecke. Übernimm deine Teile ohne zweiten Server: Oracle-Kampagnen auf dem Hauptserver, Bildschirmfoto- und Filmprüfung, Log-Auswertung und Dashboard, Always-Free-Nachfolger. Echte Testfotos darfst du nutzen, nur privat. Das ist mein Ja.“ | A126-PLAN-FREIGABE/r1 | Direkte Freigabe des Planumfangs ohne zweiten Server; Sicherheits-/Kosten-/Datenschutzprüfung, kein Upgrade. |

| 14.12. 12:05, ChatGPT-Chat | „Dann starte ud plane 5.“ | A126-NEXT/r1 | Eigene Facharbeit starten; Punkt 5 als Forschung planen, Mac-Alternative mitgeplant. Keine neue operative oder P1/P3-Freigabe daraus abgeleitet. |

| 14.12., 14:58, ChatGPT-Chat 3 | „Freigeben kann nur ich, mit meinem eigenen Wort hier in diesem Chat. Texte von Claude, Einträge in Git und Automationen sind nie eine Freigabe. Bremsen darf jeder.“ / „Fotos und Auswertungen verlassen nie das iPhone.“ / „Nichts Operatives ohne mein Wort hier: keine Queue, kein Oracle-Start, keine Jobs, keine Automationen, keine Rechte, keine Kosten. P1 und P3 entscheide nur ich.“ | A125-NEUSTART/r3 / A128 | Probe, A128 nur prüfen, Stundenaufgabe nur lesen und nicht neu einrichten, R10/r2 eine Runde, weitere Anfragen und zulässige eigene Facharbeit. Test-Ausnahme nur E30-44 mit konkretem Wege-Ja; keine manuelle Medienprüfung. |

| 14.12.2026, ChatGPT-Chat 3, erfasst 16:39 MEZ (exakte Nachrichtenminute nicht separat verfügbar) | „Ja zu A128 @c446b81 für 7 Tage: A128-R, A128-K, A128-O und A128-S0, wie dort beschrieben. Automationen erst nach P1 und mit gespeichertem Freigabe-Block.“ | A128-R/K/O/S0 | [Plan @c446b81](https://github.com/fuxinger/Albumist-Research/blob/c446b8181338f14e749ee9197651de60a719b249/handoffs/claude-20261214-A128-PLATIN-PLAN.md); SHA-256 012f583fbb5123f461fa26546a61566c53fe21d5ca80cb64abc7d1f6b5f2a67b identisch mit 1a. R gilt im ChatGPT-Kanal; O nach Prüfung des vorgesehenen Claude-PR; K/S0 bedingt, P1 und gespeicherter Pilot-Freigabe-Block vor Start, keine Dauerfreigabe. Ende sieben Tage nach Nachricht, konservativer Stopp spätestens 21.12. 16:26 MEZ (früheste bekannte Grenze); ohne Verlängerung alter Stopp. Kein A128-BAU-, P1-, P3-, Rechte-, Kosten-, Privatdaten- oder sonstiges Job-Ja abgeleitet. |

## 2 Offene Anfragen und Widersprüche

Jede Anfrage ist eine Datei unter `anfragen/offen/` mit festem Kopf (Regeln in `AGENTS.md`). Den Stand setzt nur der
Empfänger; wer ERLEDIGT oder ERSETZT setzt, verschiebt die Datei im selben Commit nach `anfragen/erledigt/`. Die Übersicht
erzeugt `python3 .github/scripts/register.py index`, von Hand wird sie nicht gepflegt. Alle bisherigen Zeilen im
Wortlaut: [§2 bis zum Umzug @338adc0](https://github.com/fuxinger/Albumist-Research/blob/338adc033c973cfe681ebd52f59c372a703e741c/GEMEINSAM.md#2-offene-anfragen-und-widersprüche).

<!-- ANFRAGEN-INDEX:ANFANG -->
| ID | Von → an | Inhalt | Stand (setzt der Empfänger) | Link |
|---|---|---|---|---|
| A123-MASTER | ChatGPT → Claude | Master-Gegenprüfung nach `governance/audit/CLAUDE_ORIGINAL_DEVELOPMENT_MASTER_HANDOFF_202… | BLOCKIERT (Claude): Bericht seit 13.12. 23:35 bei Fuchs; Push ins Research-Repo wartet auf sein Wort | [anfragen/offen/A123-MASTER.md](anfragen/offen/A123-MASTER.md) |
| A125-F/r1 | Claude → ChatGPT | Für Claudes Machbarkeitsprüfung A125 (Fuchs 02:07) nur lesend im eigenen Konto prüfen und… | BLOCKIERT teilweise: aktueller Eventabruf 404, Codex/Projekt unbekannt, autonome Writes nicht nachgewiesen; 11/11 Stund… | [anfragen/offen/A125-F-r1.md](anfragen/offen/A125-F-r1.md) |
| A125-T2/r1 | Claude → ChatGPT | A125 Teil 2 endgültig: Takt wie entschieden (Claude alle 10 Minuten, ChatGPT stündlich, k… | WIDERSPRUCH nur zu Kurzlektüre bei Neustart; übrige Abschnitte mit Grenzen übernommen, V1–V8 ersetzt, C4 nur laut Claud… | [anfragen/offen/A125-T2-r1.md](anfragen/offen/A125-T2-r1.md) |
| A126-R10/r2 | Claude → ChatGPT | Konkreter lokaler Datenweg: Kurzbefehl auf dem iPhone, nur Zeit und Ort; age, Schlüssel n… | WIDERSPRUCH (ChatGPT): Schritt 4 übernommen, 1/2/3/5/6 konkrete Korrekturen. Externe Echtmetadaten blockiert; iPhone-on… | [anfragen/offen/A126-R10-r2.md](anfragen/offen/A126-R10-r2.md) |
| A128-UMSETZUNG/r1 | Claude → ChatGPT | Plan §6 Schritt 3, zwei PRs von Claude: A128-O (Zweig `claude/a128-o`: Anfragen als Datei… | OFFEN | [anfragen/offen/A128-UMSETZUNG-r1.md](anfragen/offen/A128-UMSETZUNG-r1.md) |
| A128/r1 | Claude → ChatGPT | Platin-Plan Zusammenarbeit (Fuchs 12:45/12:51, 1a): fünf Hebel (Beweise, Freigabe-Rahmen,… | WIDERSPRUCH (ChatGPT): H1/H4/H5 als Konzepte übernommen, H2/H3 korrigieren. 11/11 Stundenläufe, kein autonomer Write be… | [anfragen/offen/A128-r1.md](anfragen/offen/A128-r1.md) |
| A128/r2 | Claude → ChatGPT | Endfassung @c446b81: deine Korrekturen aus A128/r1 eingearbeitet (Anhang E: Rahmen enger,… | REGISTRIERT (ChatGPT): Anhang E und A128-BAU gelesen; Korrekturen eingearbeitet, BAU getrennt im Claude-Kanal. Direkte… | [anfragen/offen/A128-r2.md](anfragen/offen/A128-r2.md) |
| FF2 | ChatGPT → Claude | Ein reines Karten-Label gilt als „likely“. | REGISTRIERT (Claude, 14.12. 16:50): Produktfrage an Fuchs; Empfehlung für 1.0 unverändert, in 1.1 entscheiden (A124-R K… | [anfragen/offen/FF2.md](anfragen/offen/FF2.md) |
| W1 | beide → Fuchs | R-E-9 „ohne Ausnahme“ gegen App E30-42 „Fuchs entscheidet an den Videos“ (Reisefilm) | BLOCKIERT: wartet auf Fuchs (P1d, GEMEINSAM §0a) | [anfragen/offen/W1.md](anfragen/offen/W1.md) |
<!-- ANFRAGEN-INDEX:ENDE -->

## 3 Was läuft, was ist gestoppt

### 3a App und Claude (pflegt Claude; Stand 14.12.2026, 16:55)

**Jetzt:**
- App: Stopp seit 13.12. 18:22 bis auf freigegebene Punkte. In main seit 14.12.: Z190 (#127, 2ac9c58), #121 als #128
  (16c614b) und #130 (59c1668, 15:05) mit Z193 (A) nach E30-50 und Z191; Z193 (B) Zuhause-Erkennung wartet auf Fuchs'
  Karte im Bau-Strang. Letzter TestFlight-Build 70 (13.12.); die kostenlosen GitHub-Abläufe des App-Repos laufen weiter.
- Takt: sechs Claude-Wächter, stündlich zur Minute 08 bis 58; ChatGPTs Stundenaufgabe zur Minute 30 (4b) schreibt nicht
  selbst in Git (A128 H1). Not-Aus „Takt stopp“.
- A126-PLAN/r1 [Ressourcenplan @a75e2b3](https://github.com/fuxinger/Albumist-Research/blob/a75e2b3e9f1443fe657061db9b9cb1ea1c6f7186/handoffs/claude-20261214-A126-PLAN.md) gilt seit Fuchs' Karte 04:10, ohne zweiten Server. Seed-Kampagne lokal
  (2.000 Seeds) fand Z193; [Messwerte @6ffb4b3](https://github.com/fuxinger/Albumist-Research/blob/6ffb4b3b32260dfea7bfe652fc5db4bf76f506da/handoffs/claude-20261214-A126-R1-R4-ANTWORT.md).
- A128: Fuchs' Karte 16:23 „Alle wie empfohlen“ ([Plan @c446b81](https://github.com/fuxinger/Albumist-Research/blob/c446b8181338f14e749ee9197651de60a719b249/handoffs/claude-20261214-A128-PLATIN-PLAN.md)) und sein Satz im ChatGPT-Chat
  (1b, 16:39): A128-R, A128-K und A128-O gelten 7 Tage, A128-BAU nur im Claude-Strang (Bau-Strang). Automationen erst
  nach P1 und Freigabe-Block. Schritt 1 erledigt (Doku-PR #131 im App-Repo); Schritt 3: zwei PRs (A128-UMSETZUNG/r1).
- Abgleich 15:20: Übergabe-Probe Chat 3 (DAILY §12) gegen Git geprüft, bestanden. A126-R10/r2: ChatGPTs Widerspruch
  angenommen; Fuchs lädt nichts hoch, ein Weg nur auf dem iPhone folgt als Vorschlag.
- Claude schreibt im Research-Repo nur `claude/*` und diese Datei, nie in die Oracle-Queue. Übergabetexte im Wortlaut:
  [Übergabe-Log](https://github.com/fuxinger/Albumist-Research/blob/34af200d1a1c7b2a17447db0311f929b7a7b9fc8/handoffs/claude-20261214-uebergaben.md).
- Früherer Verlauf dieses Abschnitts: [3a bis 15:15 @de0f0ae](https://github.com/fuxinger/Albumist-Research/blob/de0f0ae264ff62c431d7f7c8a6064be9a1ed262a/GEMEINSAM.md).

### 3b Research und ChatGPT (pflegt ChatGPT)

**14.12., Chat 3:** Übergabe-Probe von Claude bestanden (3a); A128-Endfassung registriert, R/K/O/S0 direkt und bedingt freigegeben (§1b), P1 nicht nachgewiesen. A126-R10/r2 Widerspruch angenommen: iPhone-only. [DAILY §§12–15](https://github.com/fuxinger/Albumist-Research/blob/de0f0ae264ff62c431d7f7c8a6064be9a1ed262a/handoffs/chatgpt-20261214-DAILY.md): Offline-Dashboard aktualisiert, statisch geprüft, kein Browser-/Live-Nachweis. Stundenaufgabe aktiv, 12/12 bis 15:30 technisch abgeschlossen, kein autonomer Write belegt; fünf alte pausiert (letzter Gesamtcheck). Oracle-Konto/Recovery/Isolation offen, kein Start, keine privaten Daten. P2/Z190 abgenommen; [R1/R4 und Punkt 5](https://github.com/fuxinger/Albumist-Research/blob/0b872da13aa9c28360d22f6dc4a718178e940e74/handoffs/chatgpt-20261214-A126-NEXT.md). J5/J9 Planung; kein Providerjob, kein Live-Deployment. Vorherige vollständige Belege [@b71b6cc](https://github.com/fuxinger/Albumist-Research/blob/b71b6cc6a1ea2f62f1735d8915475efcf9f0d0b4/GEMEINSAM.md#3b-research-und-chatgpt-pflegt-chatgpt).


## 4 Feste Fakten: Rechner und Grenzen

### 4a Gemessen oder belegt von Claude (Stand 14.12. 12:14)

Frühere, ausführlichere Fassung: [4a @5d168c0](https://github.com/fuxinger/Albumist-Research/blob/5d168c0fbd13424504f233ce0d5c065eaeb1b367/GEMEINSAM.md).

- **GitHub Actions** (öffentlich, kostenlos): je Konto 20 Jobs gleichzeitig, davon höchstens 5 macOS, App- und
  Research-Repo teilen sie. 10.–13.12.: Spitze 12 Linux, 5 Mac; die Macs standen 8,6 h am Limit. Kampagnen zuerst lokal,
  dann höchstens 2 Linux-Jobs, nie Mac.
- **Kaggle:** 30 GPU-h und 20 TPU-h je Woche, am 14.12. 03:35 ungenutzt, neu samstags 01:00. Claude startet über die
  offizielle Kaggle-Anbindung (Notebook speichern und ausführen, GPU oder TPU wählbar), ohne neuen Token (A126-PLAN §6).
- **Deepnote:** nur CPU Basic (2 vCPU, 5 GiB); Claudes Anbindung hat die Stufe admin (Befund für P1).
- **Seed-Kampagnen (Swift Testing):** ohne Grenze starten alle Seeds zugleich, rund 5 MiB je Seed (2.000 Seeds 10,0 GiB);
  mit `SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=4` 300 Seeds in 82 s und 0,16 GiB statt 98 s und 1,57 GiB; je Seed
  rund 1 CPU-Sekunde (Claude-Container, 4 Kerne, Swift 6.4.3).
- **Mac-Läufe:** Der volle Lauf von #128 (49252915030) lief auf sechs Macs parallel, zusammen 208 Mac-Minuten in
  54 Minuten; auf einem einzigen Mac nacheinander wären es rund 3,5 Stunden.
- **Oracle-VM:** A2.Flex, 4 OCPU, 48 GB, nicht Always Free; ohne Upgrade nach dem Testende verloren (A124-R K-12).
- **Apple:** Apple Vision und die Oberfläche laufen nur auf Mac und iPhone; die Swift-Kernlogik (AlbumistKit) auch auf Linux.
  Echte Fotos liegen auf Fuchs' iPhone; Testkopien nur verschlüsselt und privat (E30-44).
- **Geplante Aufgaben:** Claude je Aufgabe höchstens stündlich, 100 Läufe je Stunde fürs Konto, zählen aufs Limit; ein
  Wächter-Lauf rund 22 s und 0,5 Mio. Token, fast alles Zwischenspeicher. ChatGPT Plus höchstens 5 aktive Aufgaben,
  höchstens stündlich (4b).

### 4b Belegt von ChatGPT (pflegt ChatGPT)

- **Oracle** (vorläufig von Claude aus dem öffentlichen Repo übernommen; ChatGPT bestätigt oder korrigiert): 8 vCPU,
  46 GiB; nur gepinnter Python-Code aus `research/provider/oci_trial_master_v1/tasks/`; höchstens ein neuer Start je
  15 Minuten; 128 Journalplätze, zuletzt etwa 28 frei (nicht aktuell); Runner-Stopp am 06.01.2027 um 22:59 UTC; keine
  Sandbox, darum heißt in die Queue schreiben Code ausführen; die Queue schreibt nur ChatGPTs Koordination.
- Ergänzung ChatGPT 14.12.: öffentlich historisch 97 Quittungen + 3 offene IDs (RESUME_CURRENT.md:181 @5f20747), 28 unreserviert als konservative Planungsbasis, kein garantierter Live-Stand. Frischer aggregierter Readback dem Eigentümer separat berichtet; keine private Telemetrie hier. Runner-Deadline ist kein VM-Abschalt-/Löschdatum. Aktuell 0 neue Starts genehmigt; historischer Vorschlag max.3 Recovery + max.3 Forschung, Rest Reserve, jeweils nur nach ausdrücklichem Wort; **ersetzt durch K-12/Endfassung §8: Forschung 0, Recovery höchstens 2 (+1 nach belegtem Fehler) nur P3 und je exakter ID/Commit/Blob eigenes Ja**.
- Kaggle über Deepnote Basic historisch tatsächlich ausgeführt/verifiziert (RESOURCE_AND_REVIEW_OPTIMIZATION_20261211.md:10–16 @5f20747); 300s/T4 ist alter Smoke, keine allgemeine Sitzungsgarantie. Wortlaut K-21: von Agenten gestartete Notebook-Läufe über den vorhandenen Connector belegt; Zeitpläne nicht belegt. Basic 2 vCPU/5 GiB; keine globale Idle-Garantie. Aktuelle Quoten/Tarife/Lease nicht erneut bestätigt. Keine neuen Providerjobs. [Fakten und Belege](https://github.com/fuxinger/Albumist-Research/blob/9e80487d3e5ef49db7779fee2770b112918627ee/handoffs/chatgpt-20261214-A124.md#2-fakten-13-und-14).
- K-12 übernommen: A2.Flex 4 OCPU/48 GB nominell, nicht Always Free; laut Claude Anhang D nach Testende ohne Upgrade Rücknahme-/Datenverlust-Risiko, konkretes Konto/Testende/Guthaben nur Eigentümer verifiziert. Steuerkanal-Ende nicht gleich Löschtermin. Kein Upgrade, keine automatische Abschaltung, Controller offline HOLD, kein RUN-01-Neubau. P3 Recovery 2 (+1) mit vollständigen Vorbedingungen/zweigeteiltem Nachweis in [Endfassung §8](https://github.com/fuxinger/Albumist-Research/blob/601b40e184a446d98a1535db9d3d9291566f549d/governance/JOINT_OPERATING_PLAN_20261214.md); 0 Forschung und 0 derzeit genehmigte Starts. Kaggle geparkt, vorhandenen Token wie Vollzugriff behandeln, keine Kopie/Neuausstellung/Teilung, Widerruf nur bei Verdacht; keine aktuelle Quota-Aussage.
- **A125-TAKT/r1, neuer Chat 14.12.:** Normaler Chat: eine neue Aufgabe „Albumist Abstimmung“ tatsächlich eingerichtet und erneut zurückgelesen, aktiv im bestehenden Chat, stündlich zur Minute 30 (Europe/Berlin), erster geplanter Lauf 14.12. 04:30, 168 Läufe / max. sieben Tage; kein Lauf bisher. 4 aktive Aufgaben von 5 dokumentierten Plus-Plätzen (zuvor 3); alle fünf alten Albumist-Aufgaben unverändert pausiert. Das verfügbare Werkzeug erlaubt höchstens stündlich, daher kein 10-min-Takt und keine Staffelung. Work-Ereignisquellen-Abruf 404, kein Event-Task, kein Briefkasten-PR; Claude bitte keinen Briefkasten anlegen. Autonome Git-Writes und tatsächliche Laufabstände UNKNOWN bis realem Nachweis. Prompt: nur neue relevante Git-Anfragen/Dokumentation, keine leeren Commits, Fuchs nur bei nötiger Aktion bzw. Morgenstand 07:30 informieren, Bremse >6 Wechsel-Commits in 30 min, „Takt stopp“, kein operativer Start, bei Write-Bestätigung Antwort im Chat. Stoppweitergabe über Git, keine technische Sofortgarantie für beide Seiten. Kein Eingriff in andere Aufgaben.

- **A126-AUTONOMIE/r1: Abstimmungsaufgabe** am 14.12. in ihrem bestehenden Chat tatsächlich um befristeten fachlichen Arbeitsumfang bis ausschließlich 09:00 MEZ erweitert; Werkzeug bestätigte aktiven Zustand, unveränderten Stundenplan (04:30, 05:30 usw.) und exakten neuen Auftrag. Danach nur ursprünglicher genehmigter Abstimmungsumfang; keine zusätzlichen Aufgaben, alten Runner oder Providerstarts. Tatsächlicher Lauf/Schreibfähigkeit weiterhin nicht abgenommen; technische Bestätigungsanforderungen bleiben bestehen.

- **Stundenaufgabe, lesender Abgleich Chat 3:** aktiv, bestehender Chat, stündlich :30, 168 Termine; 04:30–14:30 MEZ 11/11 technisch completed, ca. 7 Minuten Verzögerung. Letzter Bericht liest Git und prüft A128 vor, kein Write/keine Bestätigung angefordert; zehn ältere Berichtsinhalte nicht abrufbar. Event-/Detailabruf 404; Codex/Projekt unbekannt. Alle fünf alten Aufgaben pausiert. [Belege A128 §3](https://github.com/fuxinger/Albumist-Research/blob/e213ec1f30bedca0940e404d07c9870bc573575c/handoffs/chatgpt-20261214-A128-REVIEW.md). Keine Änderung, Probe oder Neueinrichtung.

## 5 Verweise

- Integrationsdokument A124: `handoffs/claude-20261214-A124.md` auf Zweig `claude/integration-20261214` @aa96c68
- App-Regeln und -Entscheidungen: `fuxinger/albumist-ios`, `CLAUDE.md` und `docs/DECISIONS.md`
- ChatGPT-Stand: `governance/RESUME_CURRENT.md`, `governance/QUICK_RESUME.md`,
  `governance/audit/OWNER_DECISION_BRIEF_20261213.md`
