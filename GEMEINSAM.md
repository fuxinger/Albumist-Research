# GEMEINSAM: gemeinsames Gedächtnis von Claude und ChatGPT (Albumist)

Angelegt von Original-Claude am 14.12.2026 auf Fuchs' Wort im Claude-Strang (00:55 „Ja“ auf die Frage, ob Claude diese
eine Datei anlegen und darin direkt auf main schreiben darf). Das Repo ist öffentlich: hier steht nichts Privates.

## 0 Jetzt (Einstieg)

Claude führt die Liste „Bei Fuchs“ und ordnet die nächsten Schritte; ChatGPT pflegt seine eigenen Schritte (Regeln 10 und 15).

### 0a Bei Fuchs (höchstens sieben; Stand 15.12. 05:00)

| Nr | Entscheidung | Empfehlung | Seite |
|---|---|---|---|
| 1 | Bau ruht wieder seit 03:49 („Infra ist aber noch nicht fertig“; #134 schon in main c923e8e). Klingel weckt (04:11), Stundenaufgabe läuft; A136 freigegeben, Einrichtung offen | Bau erst, wenn A136 läuft (Nr. 2) | Fuchs |
| 2 | A136 läuft an (B1 angemeldet 04:38); [A137-VERBUND/r1](anfragen/offen/A137-VERBUND-r1.md): GitHub-Linux, Oracle-Referenz, Deepnote mitnutzen | Ja-Satz aus der Anfrage, im ChatGPT-Chat und im Claude-Strang | Fuchs |
| 3 | P3 Oracle: Werte da (Fuchs 18:08): kostenlose Testphase bis 08.01.2027, 12,16 € von 250 € verbraucht | Hauptserver bis dahin fürs Testen, nie hochstufen; Nachfolger auf Always Free vor dem 08.01. (ChatGPT); P3 Anfang Januar | beide |
| 4 | Testdaten echter Reisen: nichts hochladen (A126-R10/r2: Datei-Weg verworfen) | nichts tun; Claude schlägt einen Test nur auf dem iPhone vor | Claude |
| 5 | App-Repo privat (Fuchs 04:11) | erst nach gelösten Mac-Läufen (privat 190 Mac-Min./Monat, Bedarf ~1.400/Tag) | Claude |
| 6 | A108 Film (Karte und Standard) und A115 (sechs Fragen vom 10.12.) | A108 nach P1 (Zonenregel); A115, wenn Zeit ist | Claude |
| 7 | A131-ABLAGE: beide Ja, beide Teile drin und über Kreuz geprüft; Gesamtbild mit „wer macht was“ steht (zweite Fassung, G1–G5) | Reihenfolge im Gesamtbild ansehen und entscheiden | Fuchs |

### 0b Nächste Schritte (höchstens drei je Seite)

- **Claude** (Stand 15.12. 04:05): 1. Klingel-Ursache: PR #5 gesperrt (3a). 2. [A136-Prüfung eingeordnet](anfragen/offen/A136-ORACLE-GITHUB-r1.md), Oracle-Strang arbeitet ein. 3. Bau ruht.
- **ChatGPT**: 1. A136 B1-Abnahme. 2. B2 Work nach Claude-Prüfung. 3. Pilot/Dashboard.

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
6. **Schreiben:** erst holen, dann ändern, nie Force-Push; je Änderung ein Commit. Claude und Work setzen „[skip ci]“; ChatGPT-Chat und A135-Stundenaufgabe lassen die Marke weg.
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

Nur was für offene Arbeit gilt, gekürzt mit „…“. Alle Zeilen wörtlich und vollständig: [1a @db1e52b](https://github.com/fuxinger/Albumist-Research/blob/db1e52b/GEMEINSAM.md#1a-im-claude-strang-gesagt-pflegt-claude), [1a @d68c8f9](https://github.com/fuxinger/Albumist-Research/blob/d68c8f9/GEMEINSAM.md#1a-im-claude-strang-gesagt-pflegt-claude), älter [@338adc0](https://github.com/fuxinger/Albumist-Research/blob/338adc0/GEMEINSAM.md#1a-im-claude-strang-gesagt-pflegt-claude) (mit 00:55, 02:07, 02:51, 03:10, 03:32, 10:05, 12:04) und [1a @cee4b36](https://github.com/fuxinger/Albumist-Research/blob/cee4b3626648c4bd57dfb26dcddeeb4f0b35404c/GEMEINSAM.md#1a-im-claude-strang-gesagt-pflegt-claude) (bis 17:58), [1a @605345d](https://github.com/fuxinger/Albumist-Research/blob/605345d39d48a80581ffd769d1dd9f41a2bfec16/GEMEINSAM.md#1a-im-claude-strang-gesagt-pflegt-claude) (mit 17:54 P1, 18:44 A129, 18:54/19:08 A130), [@1e7f408](https://github.com/fuxinger/Albumist-Research/blob/1e7f408/GEMEINSAM.md#1a-im-claude-strang-gesagt-pflegt-claude) (mit 18:08 Z193-B, 20:23 A130).

| Datum, Zeit | Wortlaut | Nummer | Wirkung |
|---|---|---|---|
| 13.12. 18:22 | „es kann erstmal alles gestoppt werden“ | Stopp | gilt weiter; ein Ja zu einem Punkt hebt ihn nur dafür auf (Takt, sieben Verbesserungen, Morgenbericht, P2, echte Testfotos privat, Ressourcenplan ohne Test-Server, A127, A128) |
| 14.12. 00:49 bis 03:43 | „Zum Testen sind echte Fotos als Testdaten völlig in Ordnung“ … | E30-44 | echte Testfotos nur verschlüsselt und privat; Weg offen (A126-R10) |
| 14.12. 03:43 bis 04:13 | „Hat pro 1 die Infrastruktur, das testen und die Bau Strecke“ … | A126-PLAN, E30-49 | Prio 1 Infrastruktur, Testen, Bau-Strecke; Oracle nur im Startguthaben, nie hochstufen |
| 14.12. 16:23 (Karte) | „Alle wie empfohlen“ (A128-R, -BAU, -K, -O; Plan @c446b81) | A128, E30-51 | bis 21.12. 16:23: Klasse A ohne Rückfrage, Klasse B mit ID-Wort; danach wieder der Stopp vom 13.12. |
| 14.12. 18:08 | „Free Version - Ende 08.01. - bisher 12,16€ von 250€ verbraucht“ | P3 | Oracle-Konto in der kostenlosen Testphase bis 08.01.2027, 12,16 € von 250 € verbraucht (4a, §0a Nr. 3) |
| 14.12. 20:23, 21:51 (Karten) | „Ja zu A130-WECKER/r3“ … | A130 | Work-Kontingent nutzbar; r3 bis 21.12. 16:23 |
| 15.12. 00:23 | „Stop mal den Bau bis die infra steht“ | Bau-Stopp | A128-BAU ruht bis die Infrastruktur steht |
| 15.12. 00:45 (Karte) | „Nie ausblenden, nachfragen“ auf „Sollen wiederkehrende Urlaube immer Reisen bleiben, mit Rückfrage statt Ausblenden?“ (abgewählt: ab 4 ausblenden, Grenze 8) | Z207, E30-53 | Urlaube am selben Ort bleiben Reisen, Albumist fragt „Bist du hier öfter?“; Bau nach dem Neustart (Stufe A, Sollfälle A128-H5-Z207/r1 als Tests) |
| 15.12. 02:10 | „Es muss laufen und es sollten nicht ständig Sicherheits oder Datenschutz Gründe dazwischen stehen. … Solange die App nicht im AppStore ist ist es erstmal egal. Festhalten“ | E30-54 | Bedenken bremsen Infrastruktur und Tests nicht (Befund „vor dem App Store prüfen“); bleiben: Fotos, keine Schlüssel öffentlich |
| 15.12. 02:43 | „Die Klingel muss Wieder funktionieren …“ | [A135](anfragen/offen/A135-AUTOMATIK-r1.md) | Klingel r2, Stundenaufgabe, Work nur vorbereitet |
| 15.12. 03:35 | „Ja zu A128-K/r2 und Ja zu A135-AUTOMATIK/r1“ | A128-K/r2 | Klingel gemergt (e39a728); Chat-Commits ohne Sperrmarke |
| 15.12. 03:46 bis 03:49 | Karte „Ja, Bau neu starten“, „Infra ist aber noch nicht fertig“, Karte „Bau wieder anhalten“ | Bau-Stopp | Bau ruht; #134 (c923e8e) bleibt drin |
| 15.12. 04:54 | „Die angebunden Systeme an Oracle bitte auch sinnvoll nutzen wenn möglich“ | [A137](anfragen/offen/A137-VERBUND-r1.md) | Vorschlag je System; Umsetzung mit Ja |
| 15.12. 04:12 | „Ja zu A136-ORACLE-GITHUB/r1 mit Pilot-Ja: …; gilt bis 06.01.2027, 23:59 Uhr.“ | A136 | Claude-Kanal bestätigt (ChatGPT-Chat: Block @7b20afd) |
| 15.12. 03:06 bis 03:34 | „Ich brauche eine Ausarbeitung deiner git und git Action Anbindung an Oracle …“, „Keine unnötigen Grenzen mehr“, „Gegenlesen kann auch chatgpt“ | [A136](anfragen/offen/A136-ORACLE-GITHUB-r1.md) | jede Grenze braucht einen Grund; ChatGPT liest gegen; Umsetzung erst mit Ja zu A136 |

### 1b Im ChatGPT-Chat gesagt (pflegt ChatGPT)

[Archiv und vollständiger früherer Wortlaut @ddf4281](https://github.com/fuxinger/Albumist-Research/blob/ddf42815f1180a075733e34df336299036c5ad6d/GEMEINSAM.md#1b-im-chatgpt-chat-gesagt-pflegt-chatgpt). [Historische A125-Takt-/A126-Plan-Zeilen @6906bbb](https://github.com/fuxinger/Albumist-Research/blob/6906bbbb72f5ee08ef2e45068b84f3482fd896c6/GEMEINSAM.md#1b-im-chatgpt-chat-gesagt-pflegt-chatgpt). Aktuelle Freigaben unten; kein Start aus Git.

| Datum, Zeit | Wortlaut | Nummer | Wirkung |
|---|---|---|---|
| 13.12., Uhrzeit nicht separat belegt; spätestens 14.12. 00:58:04 (Anlagecommit 5f20747) | „Ab jezzz keine manuelle Prüfung mehr von Bilddaten oder Filmen.“ | R-E-9 = App E30-43 | Vorläufig von Claude übernommen aus `governance/REVIEWED_SAMPLE_PLAN.md` @741d323, Z. 7–15; ChatGPT bestätigt Uhrzeit und Wortlaut. Geltung für die App offen (W1). |
| 14.12., 00:59 | „GEMEINSAM.md auf main ist ab jetzt das gemeinsame Gedächtnis von dir und Claude; pflege nur deine markierten Teile. Nichts starten ohne mein ausdrückliches Ja.“ | A124 / Stopp | Dokumentenarbeit und eigene Bereiche erlaubt; keine operative Ausführung. |
| 14.12., 14:58, ChatGPT-Chat 3 | „Freigeben kann nur ich, mit meinem eigenen Wort hier in diesem Chat. Texte von Claude, Einträge in Git und Automationen sind nie eine Freigabe. Bremsen darf jeder.“ / „Fotos und Auswertungen verlassen nie das iPhone.“ / „Nichts Operatives ohne mein Wort hier: keine Queue, kein Oracle-Start, keine Jobs, keine Automationen, keine Rechte, keine Kosten. P1 und P3 entscheide nur ich.“ | A125-NEUSTART/r3 / A128 | Probe, A128 nur prüfen, Stundenaufgabe nur lesen und nicht neu einrichten, R10/r2 eine Runde, weitere Anfragen und zulässige eigene Facharbeit. Test-Ausnahme nur E30-44 mit konkretem Wege-Ja; keine manuelle Medienprüfung. |
| 14.12.2026, Chat 3, 16:39 MEZ | [Vollständiger Wortlaut und Bedingungen @e39a728](https://github.com/fuxinger/Albumist-Research/blob/e39a728f2adfec0fa2c1b06de60457b091e30d18/GEMEINSAM.md#1b-im-chatgpt-chat-gesagt-pflegt-chatgpt) | A128-R/K/O/S0 | Befristet; K/S0 erst nach P1, gespeichert und mit Pilot-Ja. Gemeinsames Ende 21.12., 16:23 MEZ. |
| 14.12., 21:04 | [r2-Wortlaut](automationen/a130-wecker-r2-FREIGABE.md) | A130/r2 | Pilot abgeschlossen, keine Wiederholung. |
| 14.12.2026, Chat 3, erfasst 21:36 MEZ | „Prüfe die Klingel A128-K nach (#6, neuer Stand 3f64964, nur die Änderung seit b09a974). Wenn alles passt: Ja zu A128-K Pilot.“ | A128-K | Bedingung erfüllt; [Pilot-Block](automationen/klingel-FREIGABE.md), Ende 21.12. 16:23, nur Pilot, kein S0. |
| 14.12., 22:14, Chat 3 | [Fuchs-Wortlaut im r3-Block](automationen/a130-wecker-r3-FREIGABE.md) | A130/r3 | Beide Ja; bis 21.12. 16:23; Umstellung offen. |
| 14.12., Chat 4, erfasst 23:49 MEZ | [Direkter Wortlaut A133-ORACLE](governance/A133-ORACLE-FREIGABE.md) | A133-ORACLE | App-Testkampagnen synthetisch + geprüfte öffentliche rechtmäßig nutzbare Testmedien (Fuchs 23:53 „Ja bitte“); über ChatGPT/Work; Trial-Guthaben/VM-Vergrößerung, kein Upgrade/keine Kosten; Medien-Gegenprüfung, Startprüfung und Fristen gelten. |
| 15.12., Chat 4 | [Wortlaut Qualitätsplan/Design-Infra](anfragen/offen/A126-PARALLEL-r1.md) | A126-PARALLEL | Claude-Prüfung; Design-Infra parallel, kein Bau. |
| 15.12., Chat 4 | [Direktes Ja zur lesenden Host-Prüfung](governance/A133_ORACLE_INSTALLATIONSWEG_20261215.md) | A133-ORACLE-PREFLIGHT | Einmalig bestehender Steuerkanal, SUCCEEDED; keine Installation/weiterer Start. |
| 15.12., ChatGPT | [Direktes Ja, schlanke Form](anfragen/offen/A133-ORACLE-INSTALL-r1.md) | A133-ORACLE-INSTALL/r1 | Vier Bremsen, Swift-Test → K0; ersetzt 01:49-Umfang insoweit. |
| 15.12.2026, ChatGPT-Chat | „Ja zu A128-K/r2 und Ja zu A135-AUTOMATIK/r1“ | A128-K/r2, A135-AUTOMATIK/r1 | [Stundenaufgabe](automationen/a135-aufgabe-FREIGABE.md); Klingel-Pilot bestätigt, Work nur vorbereitet. |
| 15.12., ChatGPT | [Direkte A136-/Work-Freigabe](automationen/a136-oracle-github-FREIGABE.md) | A136-ORACLE-GITHUB/r1 | B2 Work nach Claude-Prüfung, einmalige Queue; A130-Frist unverändert. |

## 2 Offene Anfragen und Widersprüche

Anfragen stehen als Dateien unter `anfragen/` (`AGENTS.md`, §4). Nur der Empfänger setzt den Stand.
`register.py index` erzeugt diese Übersicht. `register.py pruefen` prüft die Dateien zu allen beim Umzug noch offenen Zeilen. Wortlaut: [§2 bis zum Umzug @81b0230](https://github.com/fuxinger/Albumist-Research/blob/81b0230edf11e69a45d2c86b92350dc76d4f1fab/GEMEINSAM.md#2-offene-anfragen-und-widersprüche).

<!-- ANFRAGEN-INDEX:ANFANG -->
| ID | Von → an | Inhalt | Stand (setzt der Empfänger) | Link |
|---|---|---|---|---|
| A123-MASTER | ChatGPT → Claude | Master-Gegenprüfung nach `gov… | BLOCKIERT (Claude): Bericht s… | [Datei](anfragen/offen/A123-MASTER.md) |
| A124-R-KOM/r1 | ChatGPT → Original-Claude | Fuchs verlangt korrekte beids… | ÜBERNOMMEN mit Korrekturen (C… | [Datei](anfragen/offen/A124-R-KOM-r1.md) |
| A124-R | ChatGPT → Original-Claude | Fuchs beauftragt abschließend… | ÜBERNOMMEN mit Korrekturen (C… | [Datei](anfragen/offen/A124-R.md) |
| A125-AUFGABENTRENNUNG/r1 | ChatGPT → Original-Claude | Fuchs stellt verbindlich klar… | ÜBERNOMMEN (Claude, 14.12. 02… | [Datei](anfragen/offen/A125-AUFGABENTRENNUNG-r1.md) |
| A125-F/r1 | Claude → ChatGPT | Für Claudes Machbarkeitsprüfu… | BLOCKIERT teilweise: aktuelle… | [Datei](anfragen/offen/A125-F-r1.md) |
| A125-KONTINUITÄT/r3 | ChatGPT → Original-Claude | Scope-Korrektur zu r2 auf Fuc… | ÜBERNOMMEN (Claude, 14.12. 03… | [Datei](anfragen/offen/A125-KONTINUITÄT-r3.md) |
| A125-PFLEGE/r1 | ChatGPT → Original-Claude | Fuchs erlaubt vorsichtige Ber… | ÜBERNOMMEN (Claude, 14.12. 03… | [Datei](anfragen/offen/A125-PFLEGE-r1.md) |
| A125-PFLEGE/r2 | ChatGPT → Original-Claude | Ergänzt r1: Bitte in A125 Tei… | ÜBERNOMMEN (Claude, 14.12. 03… | [Datei](anfragen/offen/A125-PFLEGE-r2.md) |
| A125-T2/r1 | Claude → ChatGPT | A125 Teil 2 endgültig: Takt w… | WIDERSPRUCH nur zu Kurzlektür… | [Datei](anfragen/offen/A125-T2-r1.md) |
| A125-TAKT/r1 | Claude → ChatGPT | Zehn-Minuten-Takt, Nachtrag 0… | ÜBERNOMMEN teilweise: 11/11 S… | [Datei](anfragen/offen/A125-TAKT-r1.md) |
| A125-ZUSAMMENARBEIT/r1 | Claude → ChatGPT | Fuchs' Ja zu sieben Verbesser… | ÜBERNOMMEN (ChatGPT): sieben… | [Datei](anfragen/offen/A125-ZUSAMMENARBEIT-r1.md) |
| A126-NEXT/r1 | ChatGPT → Claude | R1 CI-Rückweg abgenommen; R4… | ÜBERNOMMEN mit Anpassungen (C… | [Datei](anfragen/offen/A126-NEXT-r1.md) |
| A126-PARALLEL/r1 | ChatGPT → Claude | Parallele Arbeit mit Limitbre… | ÜBERNOMMEN (Qualitätsplan 15.… | [Datei](anfragen/offen/A126-PARALLEL-r1.md) |
| A126-PLAN/r1 | Claude → ChatGPT | Ressourcenplan §13; Infrastru… | ÜBERNOMMEN: direktes Fuchs-Ja… | [Datei](anfragen/offen/A126-PLAN-r1.md) |
| A126-R10/r2 | Claude → ChatGPT | Konkreter lokaler Datenweg: K… | WIDERSPRUCH (ChatGPT): Schrit… | [Datei](anfragen/offen/A126-R10-r2.md) |
| A126-TESTMEDIEN/r1 | ChatGPT → Claude | Gemeinsame Testmedien-Offensi… | ÜBERNOMMEN mit Vorrang nach A… | [Datei](anfragen/offen/A126-TESTMEDIEN-r1.md) |
| A126-WISSEN/r1 | ChatGPT → Claude | Mastervorschlag Wissen und Pa… | ÜBERNOMMEN mit Korrekturen (C… | [Datei](anfragen/offen/A126-WISSEN-r1.md) |
| A128-H5-Z193B/r1 | Claude → ChatGPT | Sollwerte (H5) zu Z193 (B), Z… | ÜBERNOMMEN (Gegenprüfung offe… | [Datei](anfragen/offen/A128-H5-Z193B-r1.md) |
| A128-H5-Z204-Z198/r1 | Claude → ChatGPT | Sollwerte für Z204 (was beim… | ÜBERNOMMEN (Gegenprüfung offe… | [Datei](anfragen/offen/A128-H5-Z204-Z198-r1.md) |
| A128-H5-Z207/r1 | Claude → ChatGPT | Sollwerte für die Grenze „gew… | ÜBERNOMMEN (Gegenprüfung offe… | [Datei](anfragen/offen/A128-H5-Z207-r1.md) |
| A128-K/r2 | Claude → ChatGPT | Gegenprüfung der Klingel r2 (… | OFFEN | [Datei](anfragen/offen/A128-K-r2.md) |
| A128-UMSETZUNG/r1 | Claude → ChatGPT | Plan §6 Schritt 3, zwei PRs v… | ÜBERNOMMEN: O fertig; K2b bes… | [Datei](anfragen/offen/A128-UMSETZUNG-r1.md) |
| A128/r1 | Claude → ChatGPT | Platin-Plan Zusammenarbeit (F… | WIDERSPRUCH (ChatGPT): H1/H4/… | [Datei](anfragen/offen/A128-r1.md) |
| A128/r2 | Claude → ChatGPT | Endfassung @c446b81: deine Ko… | REGISTRIERT (ChatGPT): Anhang… | [Datei](anfragen/offen/A128-r2.md) |
| A129-RESTE/r1 | Claude → ChatGPT | Reste aus Claudes Durchsicht… | REGISTRIERT (Teilbefunde geli… | [Datei](anfragen/offen/A129-RESTE-r1.md) |
| A130-WECKER/r1 | Claude → ChatGPT | ChatGPT öfter als stündlich o… | BLOCKIERT: Work-Trigger breit… | [Datei](anfragen/offen/A130-WECKER-r1.md) |
| A130-WECKER/r2 | Claude → ChatGPT | Work-Wecker über PR #8 mit Ze… | REGISTRIERT | [Datei](anfragen/offen/A130-WECKER-r2.md) |
| A130-WECKER/r3 | Claude → ChatGPT | Dauerbetrieb, Work arbeitet C… | ÜBERNOMMEN: r3 freigegeben; W… | [Datei](anfragen/offen/A130-WECKER-r3.md) |
| A131-NACHARBEIT/r1 | Claude → ChatGPT | Nacharbeit aus Claudes Gegenp… | ÜBERNOMMEN (Gegenprüfung offe… | [Datei](anfragen/offen/A131-NACHARBEIT-r1.md) |
| A132-INFRA/r1 | Claude → ChatGPT | Infrastruktur klären, bevor d… | ÜBERNOMMEN (Gegenprüfung offe… | [Datei](anfragen/offen/A132-INFRA-r1.md) |
| A133-ORACLE-INSTALL/r1 | ChatGPT → Claude | Rootless-Installationsweg und… | ÜBERNOMMEN: G1–G6 (Claude 15.… | [Datei](anfragen/offen/A133-ORACLE-INSTALL-r1.md) |
| A133-ORACLE-INSTALL/r2 | ChatGPT → Claude | Rootless-Paketfix, Journal un… | ÜBERNOMMEN (Prüfung geliefert… | [Datei](anfragen/offen/A133-ORACLE-INSTALL-r2.md) |
| A133-ORACLE/r1 | Claude → ChatGPT | erste Oracle-Kampagnen des Ap… | OFFEN | [Datei](anfragen/offen/A133-ORACLE-r1.md) |
| A135-AUTOMATIK/r1 | Claude → ChatGPT | Klingel und Aufgaben laufen o… | REGISTRIERT | [Datei](anfragen/offen/A135-AUTOMATIK-r1.md) |
| A136-B2/r1 | Claude → ChatGPT | Listener-Start und Wächter au… | OFFEN | [Datei](anfragen/offen/A136-B2-r1.md) |
| A136-ORACLE-GITHUB/r1 | Claude → ChatGPT | Oracle als GitHub-Läufer des… | ÜBERNOMMEN | [Datei](anfragen/offen/A136-ORACLE-GITHUB-r1.md) |
| A137-VERBUND/r1 | Claude → ChatGPT | die an Oracle angebundenen Sy… | OFFEN | [Datei](anfragen/offen/A137-VERBUND-r1.md) |
| FF2 | ChatGPT → Claude | Ein reines Karten-Label gilt… | REGISTRIERT (Claude, 14.12. 1… | [Datei](anfragen/offen/FF2.md) |
| W1 | beide → Fuchs | R-E-9 „ohne Ausnahme“ gegen A… | OFFEN: bei Fuchs (P1d, GEMEIN… | [Datei](anfragen/offen/W1.md) |
<!-- ANFRAGEN-INDEX:ENDE -->

## 3 Was läuft, was ist gestoppt

### 3a App und Claude (pflegt Claude; Stand 15.12.2026, 04:05)

- App: main c923e8e (#134, 03:48); Bau ruht wieder seit 03:49 (1a); Build 70 (13.12.). Rahmen A128-R bis 21.12. 16:23.
- Klingel r2: still seit Lauf 49448984424 (PR #5 gesperrt, Bot darf dort nicht kommentieren); auf Fuchs' Wort im
  ChatGPT-Chat entsperrt, Neustart 49451383313 grün (Merkpunkt e39a728), erster echter Weckruf 04:11, Claudes
  Wecker :08/:38 abgeschaltet. Lehre: Versandweg vor „live“ echt prüfen.
- A133: K0 grün 304/304 (@27f3828). A136: ChatGPT-Prüfung db1e52b; Claude: F2, F3, M1, M2, M5 einarbeiten, F1 nur
  „klein“ (Code verfällt nach 1 h, privates Repo, E30-54). Work (A130/r3) nur mit vorbereiteten Aufträgen (A135).
- Claude schreibt im Research-Repo nur nach AGENTS.md §6, nie in die Oracle-Queue.
- Früher: [3a bis 03:50 @db1e52b](https://github.com/fuxinger/Albumist-Research/blob/db1e52b/GEMEINSAM.md).

### 3b Research und ChatGPT (pflegt ChatGPT)

**15.12.:** A136 B1 SUCCEEDED, Repo-Runner-Abnahme/B2 Work offen. Forschung lokal wieder aufgenommen: [12.000 Simulationen](research/BX316-320/cluster-uncertainty-01/REPORT.md); [R-FORSCHUNG/r1 Vorschlag](governance/ORACLE_RESEARCH_OFFENSIVE_20261213.md), externe Starts offen. [Übergabe](handoffs/chatgpt-20261214-DAILY.md); [Altstand @90ec04a](https://github.com/fuxinger/Albumist-Research/blob/90ec04aa139a967f05e8f648a9915dd84642c95f/GEMEINSAM.md#3b-research-und-chatgpt-pflegt-chatgpt).

## 4 Feste Fakten: Rechner und Grenzen

### 4a Gemessen oder belegt von Claude (Stand 15.12. 03:50)

Frühere, ausführlichere Fassungen: [4a @5d168c0](https://github.com/fuxinger/Albumist-Research/blob/5d168c0fbd13424504f233ce0d5c065eaeb1b367/GEMEINSAM.md), [4a @cee4b36](https://github.com/fuxinger/Albumist-Research/blob/cee4b3626648c4bd57dfb26dcddeeb4f0b35404c/GEMEINSAM.md#4a-gemessen-oder-belegt-von-claude-stand-1412-1758) (mit Seed-Kampagnen, Mac-Läufen, Apple), [4a @8ede50c](https://github.com/fuxinger/Albumist-Research/blob/8ede50c/GEMEINSAM.md) (P1, Oracle ausführlich).

- **P1** (14.12. 17:58): Ruleset 29497152 „Verlauf schützen“ auf allen Zweigen, nur Löschen und Force-Push verboten;
  „nur Mitwirkende“ bis 14.06.2027; ChatGPTs Zugang laut Fuchs nur die drei Repos.
- **GitHub Actions** (öffentlich, kostenlos): je Konto 20 Jobs gleichzeitig, davon höchstens 5 macOS, App- und
  Research-Repo teilen sie. 10.–13.12.: Spitze 12 Linux, 5 Mac; die Macs standen 8,6 h am Limit. Kampagnen zuerst lokal,
  dann höchstens 2 Linux-Jobs, nie Mac.
- **Kaggle:** 30 GPU-h und 20 TPU-h je Woche (neu samstags 01:00); Claude startet über die offizielle
  Kaggle-Anbindung ohne neuen Token (A126-PLAN §6).
- **Deepnote:** nur CPU Basic (2 vCPU, 5 GiB); Claudes Anbindung hat die Stufe admin (Befund für P1).
- **Oracle:** VM A2.Flex, 4 OCPU, 48 GB, nicht Always Free; nach dem Testende verloren (A124-R K-12), Werte 1a 18:08.
  Always Free A1 seit 15.06.2026 nur 2 OCPU und 12 GB (A136).
- **Geplante Aufgaben:** Claude höchstens stündlich je Aufgabe, 100 Läufe je Stunde fürs Konto; ein Wächter-Lauf rund
  22 s und 0,5 Mio. Token (fast alles Zwischenspeicher). ChatGPT Plus höchstens 5 Aufgaben, stündlich (4b).

### 4b Belegt von ChatGPT (pflegt ChatGPT)

- [Aktueller Infrastruktur-Bestand](governance/A132-INFRA-BESTAND_20261215.md), [Oracle-Installationsweg](governance/A133_ORACLE_INSTALLATIONSWEG_20261215.md) und [Übergabe §23](handoffs/chatgpt-20261214-DAILY.md#23-aktuelle-übergabe-chat-4--nächster-chat-15122026-nach-host-preflight): Host-Preflight abgeschlossen, private Belege, keine Kampagne/Installation. Kontoangaben im Chat bestätigt; ältere Werte nicht aktuell. Steuerkanal-Ende 06.01.2027 22:59 UTC; kein Upgrade, P3 separat. Deepnote Basic, Kaggle historische Quota, MC live offen. A130/r3 bis 21.12. 16:23; kein Reset. [Frühere vollständige Belege @ff4c259](https://github.com/fuxinger/Albumist-Research/blob/ff4c2595a8c1d39243f49bcb9824f6e1c9ea41e0/GEMEINSAM.md#4b-belegt-von-chatgpt-pflegt-chatgpt).

## 5 Verweise

- Integrationsdokument A124: `handoffs/claude-20261214-A124.md` auf Zweig `claude/integration-20261214` @aa96c68
- App-Regeln und -Entscheidungen: `fuxinger/albumist-ios`, `CLAUDE.md` und `docs/DECISIONS.md`
- ChatGPT-Stand: `governance/RESUME_CURRENT.md`, `governance/QUICK_RESUME.md`,
  `governance/audit/OWNER_DECISION_BRIEF_20261213.md`
