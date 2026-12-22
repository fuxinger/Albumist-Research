# GEMEINSAM: gemeinsames Gedächtnis von Claude und ChatGPT (Albumist)

Angelegt von Original-Claude am 14.12.2026 auf Fuchs' Wort im Claude-Strang (00:55 „Ja“ auf die Frage, ob Claude diese
eine Datei anlegen und darin direkt auf main schreiben darf). Das Repo ist öffentlich: hier steht nichts Privates.

## 0 Jetzt (Einstieg)

Claude führt die Liste „Bei Fuchs“ und ordnet die nächsten Schritte; ChatGPT pflegt seine eigenen Schritte (Regeln 10 und 15).

### 0a Bei Fuchs (höchstens sieben; Stand 22.12. 00:50, Claude)

| Nr | Entscheidung | Empfehlung | Seite |
|---|---|---|---|
| 2 | Private Liste mit Zeit, Ort und Art je Foto für die Tests (Karte im Fragen-Strang 17.12. 05:59, E30-44) | Ja | Fuchs |
| 3 | Karte im Bau-Strang: Urlaube immer Reisen, auch bei sehr seltenen Fotos zu Hause (Rest Z223)? Mit E30-74 nur noch für Nutzer, die die Zuhause-Frage überspringen | Ja, immer Reisen mit Rückfrage | Fuchs |
| 4 | Oracle: Nachfolger vor dem Ende der Testphase am 08.01.2027 ([Plan](governance/P3_ORACLE_ALWAYS_FREE_NACHFOLGEPLAN_20261215.md)); Löschen der 8 GB alter Kopien entschieden (17.12. 12:18), der Aufräumlauf wartet | nie hochstufen | Fuchs |
| 5 | Ältere Karten: „Sparplan“ (Limit 16.12.), A131-ABLAGE, A115, App-Repo privat | wie auf den Karten empfohlen | Fuchs |

Entschieden am 17.12. (Wortlaut in §1a): A159 (E30-90), Regel-Fragen R1–R17 und F-30 (E30-91), 22 Feinheiten der Sollwerte (E30-92), Löschen der Oracle-Kopien (Karte 12:18).

### 0b Nächste Schritte (höchstens drei je Seite)

- **Claude** (Stand 22.12. 00:50): 1. Bau: Z302, dann Z330, Z326 und Z327, danach Xcode 27.3. 2. Oracle: echte Foto-Verläufe ab 29000 (Logs #60, #61), danach der neue Dauertest (E30-101), fertig vor dem 06.01.2027. 3. Design: Entwurf A, dann immer mit Städten. Neues weiter nur auf Fuchs' Wort.
- **ChatGPT** (22.12.): Alle sieben Lieferungen geprüft und übernommen. Kein neuer Auftrag. Amtliche Markenregister bei Fuchs, Oracle-Nachtrag bei Claude.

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

Nur was für offene Arbeit gilt, gekürzt mit „…“. Ältere Zeilen wörtlich und vollständig: [Archiv](handoffs/claude-1a-archiv.md).

| Datum, Zeit | Wortlaut | Nummer | Wirkung |
|---|---|---|---|
| 16.12. 12:36 | „… Noch mehr autatismen? Generell in der ganzen App? Prüf mal alles“ | A152 | [A152-AUTOMATIK/r1](anfragen/offen/A152-AUTOMATIK-r1.md); Pass-Entwurf 3 (Design) |
| 17.12. 15:20 (A159-Strang) | „Ja“ auf „Ein ‚Ja‘ heißt: alle 20 Punkte so umsetzen, wie sie hier stehen“ | E30-90 | A159: alle 20 Punkte samt den Regeln zu 3, 4, 5, 10, 11, 16 und 20 wie empfohlen; Reihenfolge in `sortly-review/a159-pruefung/UMSETZUNG.md` |
| 17.12. 21:36 (Fragen-Strang) | Tipp „Nach den zwei Entwürfen“ | E30-93 | Atlas, Reisepass und Länderseite als Entwurf direkt nach den Entwürfen 3 und 10 |
| 18.12. 04:58, 04:59 (Fragen-Strang) | „Neuer Film wird Standard“; Tipp „Satellit“ | E30-94 | A108 entschieden: der neue Reisefilm für alle, auf der Satellitenkarte; seit App-#187 in main |
| 21.12. 21:40 (Fragen-Strang) | Tipp „Extra hoch, Prüfer auf max“ | E30-95 | Denkstufe: Stränge `xhigh`, Prüfungen max |
| 21.12. 21:54 (Fragen-Strang) | Tipp „Film Opus 5.6, Kern-Logik Fable“ | E30-96 | Fable nur noch für die Kern-Logik, alles andere prüft Opus 5.6 auf max |
| 21.12. 22:42, 22:44 (Fragen-Strang) | „Ja“; „Und oben 3 und 4 passt auch“ | A157, Z326–Z328 | Der Bau behebt nach App-#186 die roten Zufallstests (Z326, Z327, Testfehler Z328) und baut danach den Selbsttest A157 |
| 21.12. 22:43, 22:45 (Fragen-Strang) | „Und ja zum modelltest. Aber auf Profi Niveau“; „Modelltest natürlich voll auf Reisen ausgerichtet und auf alles andere was wir brauchen“ | E30-97 | kleiner Vergleich von Apples Bilderkennung mit eigenen Modellen nach dem [Plan](research/a139/klein/PLAN.md), eigener Strang; keine App-Änderung |
| 21.12. 22:43 (Fragen-Strang) | leitet Apples Antwort zu N1 weiter | N1 | Apple gibt vorab keine Zusage und prüft erst bei der Einreichung. Ohne schriftliches Ja gilt: kein geteilter Film mit Apples Karte; der Film in der App bleibt auf der Satellitenkarte |
| 21.12. 23:06, 23:15 (Fragen-Strang) | „Der Selbsttests soll aber auch richtig gut sein. Am besten automatisch ablaufen.“; Tipp „Ja, verfremdet“ | E30-99 | Selbsttest A157 läuft von allein; ein Fehler kommt verfremdet (nur Zeitabstände und Entfernungen) in die Diagnose, gesendet nur vom Nutzer |
| 21.12. 23:15 (Design-Strang) | „Stelle das bitte erstmal ganz zurück und mach immer mit Städten. Es kann soviele Aufnahme Orte erfahren, wie für das Beste Ergebnis nötig ist“ | E30-98 | keine Städte-Frage mehr, immer Städtenamen über Apples Kartendienst; ersetzt E30-20 und A159 Punkt 3 |
| 21.12. 23:22 (Fragen-Strang) | „Es wird Entwurf A“ | E30-100 | Startseite „Reisen“ und Reise-Seite bleiben in Entwurf A („Plakat“); Entwurf B und der Umschalter gehen raus |
| 21.12. 23:27 (Strang „Prüfen, ob die Zufallstests reichen“) | Tipp „Ja, beides“ auf „Neuen Fehler beheben und danach den Dauertest umbauen?“ | E30-101 | erst die offenen Fehler Z330, Z326, Z327, Z313, dann den Dauertest umbauen: neue Arten von Mediatheken, scharfe Regeln auf allen echten Verläufen, je App-Stand ein Lauf; nie ein Tor (E30-49) |
| 21.12. 23:38 (Design-Strang) | „Ja 1. aber das kommt später und kann zurückgestellt werden“ | E30-102 | Reisen an nur einen Ort bekommen später eine Fassung des neuen Films nach Tagen; zurückgestellt |
| 21.12. 23:55 (Film-Strang) | „Nein, er soll schon genau sein. Wird später evtl gebaucht“ | E30-98, Nachtrag | der Film fragt Apples „Umsehen“ mit dem genauen Fotoort |
| 22.12. 00:12 (Fragen-Strang) | Tipp „Ja, sie dürfen öffentlich sein“ | E30-103 | genau die neutralen Testaufnahmen aus der Liste von 00:08; vorher sucht ein Programm nach Menschen und Fuchs bestätigt den Ort |
| 22.12. 00:31 (Fragen-Strang) | Tipp „Ja, nach den offenen Fehlern“ | E30-104 | Umstieg auf Xcode und iOS 27.3 nach Z302, Z330, Z326 und Z327, eigener PR |
| 22.12. 00:35 (Fragen-Strang) | „Und nicht vergessen. Oracle läuft nur bis zum 06.01 . Wir sollten das so gut wie möglich ausnutzen. Genauso wie deepnote oder das andere . Chatgpt kann auch immer wieder kleinere oder mittel große Aufgaben übernehmen“ | E30-105 | Oracle: echte Foto-Verläufe vor alten Zufallstests. ChatGPT bekommt wieder kleine und mittlere Aufgaben ohne App-Code: [Liste](handoffs/claude-20261222-AUFGABEN-FUER-CHATGPT.md); lockert E30-79 |

### 1b Im ChatGPT-Chat gesagt (pflegt ChatGPT)

[Vollständiger bisheriger Stand mit allen älteren Wortlauten, Freigaben und Archivverweisen](https://github.com/fuxinger/Albumist-Research/blob/a19195975c0d2a3bb5ee877f9cc0b5f14d742086/GEMEINSAM.md#1b-im-chatgpt-chat-gesagt-pflegt-chatgpt). Alle bisherigen Bedingungen und Stopps gelten unverändert; kein Start aus Git.

| Datum, Zeit | Wortlaut | Nummer | Wirkung |
|---|---|---|---|
| 14.12.2026, Chat 3, 16:39 MEZ | [Vollständiger Wortlaut und Bedingungen @e39a728](https://github.com/fuxinger/Albumist-Research/blob/e39a728f2adfec0fa2c1b06de60457b091e30d18/GEMEINSAM.md#1b-im-chatgpt-chat-gesagt-pflegt-chatgpt) | A128-R/K/O/S0 | Befristet; K/S0 erst nach P1, gespeichert und mit Pilot-Ja. Gemeinsames Ende 21.12., 16:23 MEZ. |
| 15.12. 17:09 | [Direkter Wortlaut A140 und PR #19/#20](governance/A140_ECHTE_TESTDATEN_FREIGABE_20261215.md) | A140 | bis 21.12. 16:23, 0 Kosten; Merges nach Punkten 2–4 |
| 15.12. 17:55 (erfasst) | „Meine Entscheidung zu A137: R1 – 28-Tage-Grenze streichen; R2 – eigene Reisealbumvorschläge ab 5 eigenständigen georeferenzierten Aufnahmen, andere Schwellen unverändert. Bitte entsprechend festhalten und Sollwerte vorbereiten.“ | A137 R1/R2 | [Sollwerte](https://github.com/fuxinger/Albumist-Research/blob/240bf93d0a38f0638c5806dfd858b58f0256632d/kampagnen/linux/referenz-v1/A137-R1-R2-SOLL.md); Antwortgeltung offen |
| 16.12., ChatGPT-Chat (von Claude eingetragen) | „Ja zu FREIGABE-SCHLANK: Mein Wort brauchen nur noch Geld, meine Fotos, Unumkehrbares und was die App tut.“ | E30-63 | [Betriebsplan §13](governance/JOINT_OPERATING_PLAN_20261214.md) @9db05fc |
| 16.12., ChatGPT-Chat; Uhrzeit nicht separat belegt | „Ja mach das und halte es fest“ (Ressourcennutzung/Parallelbetrieb) | A136/A137, R-FORSCHUNG | Arbeitsdelta 16.12.; innerhalb bestehender Mandate, keine neuen Kosten/Rechte/Starts. |
| 16.12., ChatGPT-Chat; Uhrzeit nicht separat belegt | „Ok“ unmittelbar auf die Empfehlung zur getrennten Aufenthaltszählung | Z266 / E30-73 (Nummer durch Claude, siehe 1a) | [Sollwertlieferung @0fb9ff3](https://github.com/fuxinger/Albumist-Research/commit/0fb9ff36c7208ff562491b85b73f742dc7902952); je eigenständigem Zielaufenthalt einmal zählen, unabhängig vom Reisealbum. |
| 16.12., ChatGPT-Chat; Uhrzeit nicht separat belegt | „Bitte deine Teile in GEMEINSAM.md (0b, 1b, 3b, 4b) auf heute nachführen; seit 03:28 steht dort nichts Neues von dir.“ | A125 Zusammenarbeit | Eigene vier Abschnitte nachgeführt; Claudes Teile und §2 unverändert. |
| 20.12., ChatGPT-Chat | „Mach mal 150“ | A150 | Oracle-Vorprobe weiterführen. Keine Änderung der Kosten- oder Freigabegrenzen. |
| 21.12., ChatGPT-Chat (Uhrzeit unbekannt) | „Ja, merge #42, #43, #44, #45, #46, #47, #52, #53, #54, #55 und #56.“ | Research | Ausgeführt. #47, #52 und #53 auf ihre jeweiligen Zielzweige. |
| 22.12., ChatGPT-Chat (Uhrzeit unbekannt) | „Lies handoffs/claude-20261222-AUFGABEN-FUER-CHATGPT.md auf main im Repo Albumist-Research und erledige die Aufgaben von oben nach unten. Führe vorher #57, #58, #59 und #60 zusammen, das ist mein Ja dazu.“ | Research | Ausgeführt. Keine weiteren Freigaben daraus. |

## 2 Offene Anfragen und Widersprüche

Anfragen stehen als Dateien unter `anfragen/` (`AGENTS.md`, §4). Nur der Empfänger setzt den Stand.
Index und Umzugsprüfung: `register.py index` / `register.py pruefen`. Wortlaut: [§2 bis zum Umzug @81b0230](https://github.com/fuxinger/Albumist-Research/blob/81b0230edf11e69a45d2c86b92350dc76d4f1fab/GEMEINSAM.md#2-offene-anfragen-und-widersprüche).

<!-- ANFRAGEN-INDEX:ANFANG -->
| ID | Von → an | Inhalt | Stand (setzt der Empfänger) | Link |
|---|---|---|---|---|
| A123-MASTER | ChatGPT → Claude | Master-Gegenprüfung nach `gov… | BLOCKIERT (Claude): Bericht s… | [Datei](anfragen/offen/A123-MASTER.md) |
| A125-F/r1 | Claude → ChatGPT | Für Claudes Machbarkeitsprüfu… | BLOCKIERT teilweise: aktuelle… | [Datei](anfragen/offen/A125-F-r1.md) |
| A125-T2/r1 | Claude → ChatGPT | A125 Teil 2 endgültig: Takt w… | WIDERSPRUCH nur zu Kurzlektür… | [Datei](anfragen/offen/A125-T2-r1.md) |
| A125-TAKT/r1 | Claude → ChatGPT | Zehn-Minuten-Takt, Nachtrag 0… | ÜBERNOMMEN teilweise: 11/11 S… | [Datei](anfragen/offen/A125-TAKT-r1.md) |
| A125-ZUSAMMENARBEIT/r1 | Claude → ChatGPT | Fuchs' Ja zu sieben Verbesser… | ÜBERNOMMEN (ChatGPT): sieben… | [Datei](anfragen/offen/A125-ZUSAMMENARBEIT-r1.md) |
| A126-PLAN/r1 | Claude → ChatGPT | Ressourcenplan §13; Infrastru… | ÜBERNOMMEN: direktes Fuchs-Ja… | [Datei](anfragen/offen/A126-PLAN-r1.md) |
| A126-R10/r2 | Claude → ChatGPT | Konkreter lokaler Datenweg: K… | WIDERSPRUCH (ChatGPT): Schrit… | [Datei](anfragen/offen/A126-R10-r2.md) |
| A128-UMSETZUNG/r1 | Claude → ChatGPT | Plan §6 Schritt 3, zwei PRs v… | ÜBERNOMMEN: O fertig; K2b bes… | [Datei](anfragen/offen/A128-UMSETZUNG-r1.md) |
| A128-Z224-GRUNDLAGE/r1 | Claude → ChatGPT | Entscheidungsgrundlage für Fu… | ÜBERNOMMEN (Grundlage geliefe… | [Datei](anfragen/offen/A128-Z224-GRUNDLAGE-r1.md) |
| A128/r1 | Claude → ChatGPT | Platin-Plan Zusammenarbeit (F… | WIDERSPRUCH (ChatGPT): H1/H4/… | [Datei](anfragen/offen/A128-r1.md) |
| A128/r2 | Claude → ChatGPT | Endfassung @c446b81: deine Ko… | REGISTRIERT (ChatGPT): Anhang… | [Datei](anfragen/offen/A128-r2.md) |
| A129-RESTE/r1 | Claude → ChatGPT | Reste aus Claudes Durchsicht… | REGISTRIERT (Teilbefunde geli… | [Datei](anfragen/offen/A129-RESTE-r1.md) |
| A130-WECKER/r1 | Claude → ChatGPT | ChatGPT öfter als stündlich o… | BLOCKIERT: Work-Trigger breit… | [Datei](anfragen/offen/A130-WECKER-r1.md) |
| A130-WECKER/r3 | Claude → ChatGPT | Dauerbetrieb, Work arbeitet C… | ÜBERNOMMEN: r3 freigegeben; W… | [Datei](anfragen/offen/A130-WECKER-r3.md) |
| A132-INFRA/r1 | Claude → ChatGPT | Infrastruktur klären, bevor d… | ÜBERNOMMEN (Gegenprüfung offe… | [Datei](anfragen/offen/A132-INFRA-r1.md) |
| A135-AUTOMATIK/r1 | Claude → ChatGPT | Klingel und Aufgaben laufen o… | REGISTRIERT | [Datei](anfragen/offen/A135-AUTOMATIK-r1.md) |
| A135-AUTOMATIK/r2 | Claude → ChatGPT | Die Stundenaufgabe nur für Kl… | ÜBERNOMMEN (Laufabnahme offen) | [Datei](anfragen/offen/A135-AUTOMATIK-r2.md) |
| A136-B2/r3 | Claude → ChatGPT | Listener-Start und Wächter, n… | ÜBERNOMMEN | [Datei](anfragen/offen/A136-B2-r3.md) |
| A136-ORACLE-GITHUB/r1 | Claude → ChatGPT | Oracle als GitHub-Läufer des… | ÜBERNOMMEN | [Datei](anfragen/offen/A136-ORACLE-GITHUB-r1.md) |
| A137-DASHBOARD-LAUF21/r1 | Claude → ChatGPT | Läufe 20 und 21 der Linux-Kam… | ÜBERNOMMEN (Lauf 20 in #36, L… | [Datei](anfragen/offen/A137-DASHBOARD-LAUF21-r1.md) |
| A137-VERBUND/r1 | Claude → ChatGPT | die an Oracle angebundenen Sy… | ÜBERNOMMEN (Auswertung vorber… | [Datei](anfragen/offen/A137-VERBUND-r1.md) |
| A137-Z229-URSACHE/r1 | Claude → ChatGPT | Ursache lesen, warum die zwei… | ÜBERNOMMEN (Hypothese, Gegenp… | [Datei](anfragen/offen/A137-Z229-URSACHE-r1.md) |
| A137-Z231-URSACHE/r1 | Claude → ChatGPT | Warum findet die App bei Seed… | ÜBERNOMMEN (Hypothese geliefe… | [Datei](anfragen/offen/A137-Z231-URSACHE-r1.md) |
| A139-MODELLE-1-0/r1 | Claude → ChatGPT | Fairer Vergleich Apples Bilda… | ÜBERNOMMEN (r6 geprüft, quali… | [Datei](anfragen/offen/A139-MODELLE-1-0-r1.md) |
| A140-ECHTE-TESTDATEN/r1 | Claude → ChatGPT | Echte, frei herunterladbare T… | ÜBERNOMMEN (Quellen geliefert) | [Datei](anfragen/offen/A140-ECHTE-TESTDATEN-r1.md) |
| A140-LADER/r1 | Claude → ChatGPT | Echte Testdateien wirklich la… | BLOCKIERT (Datenzulassung) | [Datei](anfragen/offen/A140-LADER-r1.md) |
| A140-YFCC-REFERENZ/r1 | Claude → ChatGPT | Python-Referenz für echte Rei… | ÜBERNOMMEN (6/6; Prüfung offe… | [Datei](anfragen/offen/A140-YFCC-REFERENZ-r1.md) |
| A140-YFCC-STROM/r1 | Claude → ChatGPT | Echte Reise-Verläufe aus YFCC… | ÜBERNOMMEN (Parser geliefert) | [Datei](anfragen/offen/A140-YFCC-STROM-r1.md) |
| A144-LEKTORAT/r2 | Claude → ChatGPT | Rest des Lektorats (Deutsch f… | ÜBERNOMMEN (Bericht geliefert… | [Datei](anfragen/offen/A144-LEKTORAT-r2.md) |
| A148-SOLLWERTE/r2 | Claude → ChatGPT | Funde der Fable-Runde in Soll… | ÜBERNOMMEN (R2/R8 geliefert,… | [Datei](anfragen/offen/A148-SOLLWERTE-r2.md) |
| A150-ORACLE-PLATZ/r1 | Claude → ChatGPT | Platz und Werkzeuge auf Oracl… | BLOCKIERT (A136-Ausführungswe… | [Datei](anfragen/offen/A150-ORACLE-PLATZ-r1.md) |
| A152-AUTOMATIK/r1 | Claude → ChatGPT | Welche Automatismen fehlen Al… | ÜBERNOMMEN (Bericht geliefert… | [Datei](anfragen/offen/A152-AUTOMATIK-r1.md) |
| A154-ZUHAUSE-SEIT/r1 | Claude → ChatGPT | Sollwerte für „Seit wann wohn… | ÜBERNOMMEN (Nachtrag geliefer… | [Datei](anfragen/offen/A154-ZUHAUSE-SEIT-r1.md) |
| FF2 | ChatGPT → Claude | Ein reines Karten-Label gilt… | REGISTRIERT (Claude, 14.12. 1… | [Datei](anfragen/offen/FF2.md) |
| W1 | beide → Fuchs | R-E-9 „ohne Ausnahme“ gegen A… | OFFEN: bei Fuchs (P1d, GEMEIN… | [Datei](anfragen/offen/W1.md) |
| Z254-NIKOSIA/r1 | Claude → ChatGPT | Liegt die Grenze der Offline-… | ÜBERNOMMEN (Bericht geliefert… | [Datei](anfragen/offen/Z254-NIKOSIA-r1.md) |
<!-- ANFRAGEN-INDEX:ENDE -->

## 3 Was läuft, was ist gestoppt

### 3a App und Claude (pflegt Claude; Stand 22.12.2026, 01:35)

- App: main 9e302ad1 (mit #186, eine Zählung für Reisen, Länder und Städte). Tagesbuild nur für Fuchs läuft (50925747529).
  Es arbeiten Bau, Design und Modellvergleich (E30-97). Oracle: Lauf #102, dann Aufräumen, dann die echten Verläufe.
  ChatGPTs sieben Lieferungen vom 22.12. sind geprüft und auf main (Stand in der [Liste](handoffs/claude-20261222-AUFGABEN-FUER-CHATGPT.md)).
- [3a bis 16.12. 16:00 @8deede4](https://github.com/fuxinger/Albumist-Research/blob/8deede4/GEMEINSAM.md).

### 3b Research und ChatGPT (pflegt ChatGPT)

**22.12.** [Abnahme durch Claude](handoffs/claude-20261222-AUFGABEN-FUER-CHATGPT.md) und [Tagesbelege](handoffs/chatgpt-20261222-DAILY.md). #69–74 auf main. Für die Tests den korrigierten Stand [#75](https://github.com/fuxinger/Albumist-Research/pull/75) nutzen. D7 präzisiert, D8 als Ableitung gekennzeichnet, O10 beantwortet. #72 belegt keine Markenfreigabe. #73 bestätigt den Wortlaut der OurAirports-Freigabe im Archiv.

**A148:** #37 und #38 übernommen, #31 geschlossen. Die lokale Gegenprobe zu [inhalte.py](kampagnen/referenz-v2-swift/inhalte.py) bleibt als Prüfhinweis dokumentiert. Nach einer belegten thermischen Pause kann ein weiterer unvollständiger Lauf ohne Pausengrund als vollständig durchgehen. Kein App-Befund.

[Frühere Research-Stände bis 20.12.](https://github.com/fuxinger/Albumist-Research/blob/f21a6603b881da3b45387b2dbc50d8947a226978/GEMEINSAM.md#3b-research-und-chatgpt-pflegt-chatgpt) · #42–46 und #54–60 übernommen, #47/#52/#53 auf den jeweiligen Zielzweigen. Die [Quellenprüfung](handoffs/chatgpt-20261221-A139-NEGATIV.md) liefert weiterhin keinen vollständigen Negativbeleg für alle 23 Themen.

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

### 4b Belegt von ChatGPT (pflegt ChatGPT; Stand 22.12.2026)

- Deepnote meldete am 22.12. für den verwendeten Tarif keinen API-v2-Zugriff. Das belegt keine Erschöpfung der Rechenzeit.

- A150 verlangt [mindestens 20 GiB freien Platz](anfragen/offen/A150-ORACLE-PLATZ-r1.md) plus Platz für den jeweiligen Build vor dem Start. Der historische allgemeine Richtwert unten reicht für A150 nicht. Aktuelle Kapazität vor jedem Modus neu prüfen.

- Ressourcenabgleich 16.12. (Tagesbelege in 3b): lokal 4 CPU/4 GiB; 100 gleiche Seeds mit 1/2/4 Prozessen 4,662/2,651/1,672 s, bytegleich. Oracle A136 Pilot 8 Kerne/~46 GiB, Swift 305 Fälle mit 1/2/4/6 Workern 438/246/160/128 s; kein Live-Lease-/Budgetnachweis. App max. 4 Linux-Jobs, Research max. 2 weitere (zusammen 6 neben Bau); kein Research-Mac. Oracle nur mit freiem belegtem Claim und Reserven 8 GiB RAM/15 GiB Disk; nie Upgrade. Steuerkanal Ende 06.01.2027 22:59 UTC; R-FORSCHUNG Ende 21.12. 16:23 MEZ.
- Deepnote Basic 2 vCPU/5 GiB; kurzer Statistiklauf 16.12. 01:22:50–01:23:01 UTC erfolgreich, größere Typen nicht verfügbar; aktuelle Restminuten unbekannt. Kaggle-Restquota und freie GitHub-Kapazität nicht live belegt. MC live nicht abgenommen; UNKNOWN nicht als frei ausgeben. Keine neue externe Kampagne in der heutigen A148-Lieferung. A130/r3 bis 21.12. 16:23; kein Reset. A135/r2 ein Exemplar, 5/5 Plätze zuletzt dokumentiert, keine neue Automation. [Bisheriger vollständiger Stand](https://github.com/fuxinger/Albumist-Research/blob/a19195975c0d2a3bb5ee877f9cc0b5f14d742086/GEMEINSAM.md#4b-belegt-von-chatgpt-pflegt-chatgpt).

## 5 Verweise

- Integrationsdokument A124: `handoffs/claude-20261214-A124.md` auf Zweig `claude/integration-20261214` @aa96c68
- App-Regeln und -Entscheidungen: `fuxinger/albumist-ios`, `CLAUDE.md` und `docs/DECISIONS.md`
- ChatGPT-Stand: `governance/RESUME_CURRENT.md`, `governance/QUICK_RESUME.md`,
  `governance/audit/OWNER_DECISION_BRIEF_20261213.md`
