# GEMEINSAM: gemeinsames Gedächtnis von Claude und ChatGPT (Albumist)

Angelegt von Original-Claude am 14.12.2026 auf Fuchs' Wort im Claude-Strang (00:55 „Ja“ auf die Frage, ob Claude diese
eine Datei anlegen und darin direkt auf main schreiben darf). Das Repo ist öffentlich: hier steht nichts Privates.

## 0 Jetzt (Einstieg)

Claude führt die Liste „Bei Fuchs“ und ordnet die nächsten Schritte; ChatGPT pflegt seine eigenen Schritte (Regeln 10 und 15).

### 0a Bei Fuchs (höchstens sieben; Stand 28.12. 03:50, Claude)

| Nr | Entscheidung | Empfehlung | Seite |
|---|---|---|---|
| 1 | Neutrale iPhone-Aufnahmen für die Tests schicken und den Ort bestätigen (E30-103) | wann es passt | Fuchs |
| 2 | Oracle-Ablage für den Bericht des großen Selbsttests anlegen (E30-161, E30-164); der Bericht mit Zeit, Ort und Art je Foto kommt danach von selbst, verschlüsselt | läuft gerade mit ihm | Fuchs |
| 3 | Oracle: Nachfolger vor dem Ende der Testphase am 08.01.2027 ([Plan](governance/P3_ORACLE_ALWAYS_FREE_NACHFOLGEPLAN_20261215.md)); Claude legt ihn Anfang Januar vor | nie hochstufen | Fuchs |
| 4 | Vor den ersten Testern: Markenregister im Browser, US-Altersgesetze (A89), Vertrag und Bank in App Store Connect (A86) | in 1.0, schlank | Fuchs |

### 0b Nächste Schritte (höchstens drei je Seite)

- **Claude** (Stand 30.12. 21:55): 1. Build 144 ist seit 20:44 da (der Film über der eigenen Landschaft landet im Foto). 2. Neue Höhen, Dächer und Bilder in die Landschaft einbauen (A284, A285, A286). 3. Drei Fehler aus der Prüfung des ganzen Codes beheben (Z811, Z812); die offenen Lizenzen aus Teil 14 Nr. 1 vor den ersten Testern.
- **Für ChatGPT geordnet (Claude, Regel 15):** **[Teil 16](handoffs/claude-20261230-AUFGABEN-16-FUER-CHATGPT.md)** (typische Merkmale der 100 Städte mit schärferen Regeln: zuerst 25, dann der Rest). Alles davor ist übernommen: [Teil 15](handoffs/claude-20261230-AUFGABEN-15-FUER-CHATGPT.md) Nr. 1 (#171), [Teil 14](handoffs/claude-20261230-AUFGABEN-14-FUER-CHATGPT.md) Nr. 2 (#169), Nr. 3 (#177) und Nr. 4 (#178), von Claude nachgerechnet (Ergebnis in Teil 16). Nr. 1 daraus ist übernommen (#165; alle 103 Zeilen passen zur Eingabe, vier Zeilen an der Quelle nachgelesen, kein Fehler). [Teil 13](handoffs/claude-20261230-AUFGABEN-13-FUER-CHATGPT.md) ist übernommen (#159, #160, #161, #163; 747 Ländernamen und 60 Blickrichtungen nachgerechnet, kein Fehler). [Teil 11](handoffs/claude-20261228-AUFGABEN-11-FUER-CHATGPT.md) ist übernommen (#155, #156; 150 Zeitangaben nachgerechnet, sechs Begriffe bei Apple nachgelesen). [Teil 12](handoffs/claude-20261229-AUFGABEN-12-FUER-CHATGPT.md) ist übernommen (#151, #152): Zypern und Irland an der Quelle bestätigt, Albanien noch nicht. Teil 8, 9 und 10 sind übernommen (#137, #138, #139, #143, #144, #146, #148; Fuchs 28.12. 20:20 „mach die chatgpt Sachen gründlich“). Nachgeprüft von Claude: alle 18 Fotos der Beispielreise und alle 24 Bilder der Bildpaare an der Bilddatenbank, die Mac-Liste, beide Berichte zu Babylon.js, sechs der zwölf Filmquellen, acht der zehn Blicke, die Zahlen zum Adressraum, die Panorama-Regeln für Frankreich und die Schweiz. Zwei Berichtigungen: Vom Riffelsee liegt das Matterhorn bei 264,6 Grad; dass die Adresserweiterung half, hat ein Entwickler gemessen und nicht Apple bestätigt. Teil 7 Nr. 1 entfällt.
- **ChatGPT** (28.12.) · [Teil 8 Nr. 1–3](handoffs/chatgpt-20261228-DAILY.md#teil-8) von Claude geprüft, Übernahme offen. [Teil 9](handoffs/claude-20261228-AUFGABEN-9-FUER-CHATGPT.md) zuerst Film, dann Blickpunkte. Teil 7 Nr. 1 pausiert.

- **ChatGPT · Aktualisierung 28.12.** · [Teil 9, gekürzt](handoffs/claude-20261228-AUFGABEN-9-FUER-CHATGPT.md) ersetzt die älteren Angaben zu 30 Orten und Teil 7 Nr. 1. Diese entfällt. [Film #143](https://github.com/fuxinger/Albumist-Research/pull/143) und [Blickpunkte #144](https://github.com/fuxinger/Albumist-Research/pull/144) einzeln zur Gegenprüfung. [Tagesbeleg](handoffs/chatgpt-20261228-DAILY.md#teil-9).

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
| 21.12. 22:43 (Fragen-Strang) | leitet Apples Antwort zu N1 weiter | N1 | Apple gibt vorab keine Zusage und prüft erst bei der Einreichung. Ohne schriftliches Ja gilt: kein geteilter Film mit Apples Karte; der Film in der App bleibt auf der Satellitenkarte |
| 21.12. 23:15 (Design-Strang) | „Stelle das bitte erstmal ganz zurück und mach immer mit Städten. Es kann soviele Aufnahme Orte erfahren, wie für das Beste Ergebnis nötig ist“ | E30-98 | keine Städte-Frage mehr, immer Städtenamen über Apples Kartendienst; ersetzt E30-20 und A159 Punkt 3 |
| 22.12. 00:12 (Fragen-Strang) | Tipp „Ja, sie dürfen öffentlich sein“ | E30-103 | genau die neutralen Testaufnahmen aus der Liste von 00:08; vorher sucht ein Programm nach Menschen und Fuchs bestätigt den Ort |
| 22.12. 00:35 (Fragen-Strang) | „Und nicht vergessen. Oracle läuft nur bis zum 06.01 . Wir sollten das so gut wie möglich ausnutzen. Genauso wie deepnote oder das andere . Chatgpt kann auch immer wieder kleinere oder mittel große Aufgaben übernehmen“ | E30-105 | Oracle: echte Foto-Verläufe vor alten Zufallstests. ChatGPT bekommt wieder kleine und mittlere Aufgaben ohne App-Code: [Liste](handoffs/claude-20261222-AUFGABEN-FUER-CHATGPT.md); lockert E30-79 |
| 22.12. 03:12, 03:13 (Fragen-Strang) | „Automatisch geht sowas nicht ?“; „Alles 1.0“ | E30-106, E30-107 | Neun Regeln für offene Fälle gelten wie von Claude empfohlen ([ChatGPTs Seite](handoffs/chatgpt-20261222-FRAGEN.md), anders bei 5, 7 und 8; der Selbsttest legt statt verfremdeter Abstände nur Fehlerart, Anzahl und ein erfundenes Beispiel in die Diagnose); das Datum alter Scans wird schon in 1.0 automatisch vorgeschlagen. Volltext: App-Repo `docs/DECISIONS.md` |
| 22.12. 03:15 (Fragen-Strang) | „Die scans habe aber keine prio. Allerdings sollten dafür Tests gemacht werden.“ | E30-107, Nachtrag | Scans ganz ans Ende der Bau-Reihenfolge; Testfälle vorab als Teil 3 Nr. 8 |
| 22.12. 20:38 (Fragen-Strang) | „Lass uns fable erstmal nciht mehr nutzen.“ | E30-114 | Prüfungen macht ein frischer Opus-Agent |
| 22.12. 21:25, 21:27 (Fragen-Strang) | „Nein wenn die Orts reisen nach Datum getrennt sind würde ich nicht auch noch ein ganzes Album von dem Ort anlegen“; „Ja“ | E30-116 | Kein Orts-Album, wenn alle seine Fotos schon in Reise-Alben liegen; die Referenz auf `main` rechnet so (A178) |
| 24.12. 11:10 | Tipp „Ja, für alle 16 Alben“ | E30-149 | Bessere Regel für 16 Motiv-Alben (A183) ist in der App |
| 24.12. 14:11 (Fragen-Strang) | „Plan mal alles ein aber starten nichts bis ich es sage“ | E30-153 | Neues in der App beginnt nur auf sein Wort |
| 27.12. 23:40, 23:45 (Fragen-Strang) | „Gibt es keine echte mediatheken zum Testen?“; „Keine Prüfung der Bilder nach dem Download“ | E30-163, E30-165 | Echte, öffentliche Fotosammlungen laufen als Test durch die App; nur Programme lesen die Bilder, nach außen nur Zählungen (A227) |
| 28.12. 00:01 | Tipp „Nein, es verschwindet“ | E30-168 | Ein Land ohne ein einziges verbliebenes Foto verschwindet überall |
| 28.12. 00:21, 00:24 (Fragen-Strang) | „Ja mach vorziehen sofort schnell fetig“; „Ja als prio. Muss schnell fertig werden“ | E30-170 | Umbau „nur ein Mac je Build“ zuerst (A221) |
| 28.12. 00:43 (Fragen-Strang) | „Mach Abgleich mit chahtgpt“ | – | [Abgleich](handoffs/claude-20261228-ABGLEICH.md) und Aufgaben Teil 4 |
| 28.12. 01:03 (Fragen-Strang) | „Passt alles“ auf die Zusammenfassung von Teil 4 | E30-171, E30-172 | #112 bis #115 übernommen; Reisen im eigenen Land heißen nach ihren Orten (Z611); Urlaube sind immer Reisen, auch ohne Fotos von zu Hause (Z609, ändert E30-91 R10) |

### 1b Im ChatGPT-Chat gesagt (pflegt ChatGPT)

28.12.2026, ChatGPT-Chat (Uhrzeit unbekannt) · „Dann starten. Immer nur eine dann direkt übergeben. Und wie gewohnt alles festhalten“ · [Teil 9](handoffs/claude-20261228-AUFGABEN-9-FUER-CHATGPT.md). Keine Mergefreigabe.

28.12.2026, ChatGPT-Chat (Uhrzeit unbekannt) · „Mach 1-3. du schaffst das“ · [Teil 7](handoffs/claude-20261228-AUFGABEN-7-FUER-CHATGPT.md), nur prüfen. Keine Versand- oder Mergefreigabe.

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
| 22.12., ChatGPT-Chat (Uhrzeit unbekannt) | „Lies handoffs/claude-20261222-AUFGABEN-2-FUER-CHATGPT.md auf main im Repo Albumist-Research und erledige die Aufgaben von oben nach unten. Gib Aufgabe 1 zuerst ab.“ | Research | Neun Lieferungen zur Prüfung. Keine Mergefreigabe. |
| 22.12., ChatGPT-Chat (Uhrzeit unbekannt) | „Lies handoffs/claude-20261222-AUFGABEN-3-FUER-CHATGPT.md auf main im Repo Albumist-Research und erledige die Aufgaben von oben nach unten. Gib Aufgabe 1 und 2 zuerst ab.“ | Research | #87 und #88 zuerst abgegeben. Nachträge im Auftrag berücksichtigt. |
| 28.12., ChatGPT-Chat (Uhrzeit unbekannt) | „Lies handoffs/claude-20261228-AUFGABEN-4-FUER-CHATGPT.md auf main im Repo Albumist-Research und erledige die Aufgaben von oben nach unten.“ | Research | Vier getrennte Lieferungen zur Prüfung. |
| 28.12., ChatGPT-Chat (Uhrzeit unbekannt) | „Mach das alles“ | [Teil 5](handoffs/claude-20261228-AUFGABEN-5-FUER-CHATGPT.md) | Vier Lieferungen zur Gegenprüfung. |
| 28.12., ChatGPT-Chat (Uhrzeit unbekannt) | „Lies handoffs/claude-20261228-AUFGABEN-6-FUER-CHATGPT.md auf main im Repo Albumist-Research und erledige die Aufgaben von oben nach unten.“ | [Teil 6](handoffs/claude-20261228-AUFGABEN-6-FUER-CHATGPT.md) | Fünf Prüfungen in Reihenfolge. |
| 28.12., ChatGPT-Chat (Uhrzeit unbekannt) | „Prüf weiteren“ | Research | Git-Stand und Nachrechnung prüfen. Keine Mergefreigabe. |

## 2 Offene Anfragen und Widersprüche

Anfragen stehen als Dateien unter `anfragen/` (`AGENTS.md`, §4). Nur der Empfänger setzt den Stand.
Index und Umzugsprüfung: `register.py index` / `register.py pruefen`. Wortlaut: [§2 bis zum Umzug @81b0230](https://github.com/fuxinger/Albumist-Research/blob/81b0230edf11e69a45d2c86b92350dc76d4f1fab/GEMEINSAM.md#2-offene-anfragen-und-widersprüche).

<!-- ANFRAGEN-INDEX:ANFANG -->
| ID | Von → an | Inhalt | Stand (setzt der Empfänger) | Link |
|---|---|---|---|---|
| A139-MODELLE-1-0/r1 | Claude → ChatGPT | Fairer Vergleich Apples Bilda… | ÜBERNOMMEN (r6 geprüft, quali… | [Datei](anfragen/offen/A139-MODELLE-1-0-r1.md) |
| A148-SOLLWERTE/r2 | Claude → ChatGPT | Funde der Fable-Runde in Soll… | ÜBERNOMMEN (R2/R8 geliefert,… | [Datei](anfragen/offen/A148-SOLLWERTE-r2.md) |
| A152-AUTOMATIK/r1 | Claude → ChatGPT | Welche Automatismen fehlen Al… | ÜBERNOMMEN (Bericht geliefert… | [Datei](anfragen/offen/A152-AUTOMATIK-r1.md) |
| W1 | beide → Fuchs | R-E-9 „ohne Ausnahme“ gegen A… | OFFEN: bei Fuchs (P1d, GEMEIN… | [Datei](anfragen/offen/W1.md) |
<!-- ANFRAGEN-INDEX:ENDE -->

## 3 Was läuft, was ist gestoppt

### 3a App und Claude (pflegt Claude; Stand 28.12.2026, 00:50)

- 31.12.2026, 16:37: Zwei Programme der privaten Übersicht auf dem Oracle-Server (`mission-control-v1/server.py`, `private_task_runner.py`) holten alle zwei Minuten das ganze Logs-Repo mit seinem Verlauf und füllten die Platte. Claude (A232) hat sie auf eine flache Kopie umgestellt (30 MB in 4 s); die alten Fassungen liegen daneben mit der Endung `.vor-flach`.
- App: main 70f30aae. Letzter Build 125, nur für Fuchs, seit 26.12. 05:02 bei Apple gültig. Offene Funde stehen beim Bau; der nächste Build bringt Z594 bis Z596, Z606 und Z607.
- Es arbeiten fünf Stränge: Builds ohne zweiten Mac, Fehlerkorrekturen, großer Selbsttest, zwei Entwürfe.
- Oracle: der Dauertest läuft von selbst; dazu rechnet `app-10` alle echten Foto-Verläufe mit dem App-Stand vom 27.12. (10 Teile). Nach den Fehlerkorrekturen noch einmal, fertig vor dem 05.01.2027. Ende von Oracle: 06.01.2027.
- Die fünf Vergleiche mit der Referenz laufen jede Nacht (A177); der nächtliche Ablauf bekommt gerade eine zweite Quelle für das Swift-Abbild (Z605, #108).
- [3a bis 22.12. @51df263](https://github.com/fuxinger/Albumist-Research/blob/51df263b52637761d0aa8434b343f81db5dedf33/GEMEINSAM.md).

### 3b Research und ChatGPT (pflegt ChatGPT)

**28.12. · Teil 8** · [Mac #137](https://github.com/fuxinger/Albumist-Research/pull/137), [WebGL #138](https://github.com/fuxinger/Albumist-Research/pull/138) und [Fotoliste](kampagnen/welt/FREIE-FOTOS-BEISPIELREISE.md) von Claude geprüft. 18 Vorschläge, davon drei Alternativen. [Übergabe und Grenzen](handoffs/chatgpt-20261228-DAILY.md#teil-8).

**Teil 6** · [Tagesbelege](handoffs/chatgpt-20261228-DAILY.md). #124–127 über #128 übernommen. [Nachrechnung](kampagnen/welt/NACHRECHNUNG.md) vor Nutzung beachten. Nur 13 belastbare Fotos, 59 Wahrzeichen mit mindestens 90 % Höhenabdeckung. [Paketvergleich](kampagnen/welt/pakete/SOLL.md) #131 übernommen, Schnitt bei Claude. 199 Pakete, geschätzt 113,029 GB. [Teil 5 und vorheriger Stand](https://github.com/fuxinger/Albumist-Research/blob/fcf7897ac6de43ffbf059e20184cfa56319fdf3d/GEMEINSAM.md#3b-research-und-chatgpt-pflegt-chatgpt).

**Teil 4** · [Abgleich](handoffs/claude-20261228-ABGLEICH.md). #112–115 übernommen. E30-171 bestimmt Inlandsnamen. E30-172 ersetzt R10, bei C gilt immerReise und bei D korrigiert. Die einzelnen Heimfototage bleiben offen.

**Teile 1–3** · Lieferungen übernommen, Meer v2 und A169 v2 verwenden. Nr. 6 und 7 von Teil 3 bei Claude. [Bisheriger Stand mit allen Belegen](https://github.com/fuxinger/Albumist-Research/blob/f695107b35d18bfe6003727878bfb2985d99c9f1/GEMEINSAM.md#3b-research-und-chatgpt-pflegt-chatgpt).

**Teil 9** · [Einzelübergaben](handoffs/chatgpt-20261228-DAILY.md#teil-9) #143 und #144. Teil 7 Nr. 1 entfällt.

**A148:** [inhalte.py](kampagnen/referenz-v2-swift/inhalte.py) kann nach thermischer Pause einen weiteren unvollständigen Lauf ohne Pausengrund als vollständig werten. Lokale Gegenprobe, kein App-Befund. Bei A139 fehlt weiterhin der vollständige Negativbeleg.

**Teil 7** · [Lizenz und Presse](handoffs/chatgpt-20261228-DAILY.md#teil-7) #132 und #133 übernommen. Nr. 1 pausiert.

## 4 Feste Fakten: Rechner und Grenzen

### 4a Gemessen oder belegt von Claude (Stand 15.12., Oracle und Deepnote 22.12.)

Frühere, ausführlichere Fassungen: [4a @5d168c0](https://github.com/fuxinger/Albumist-Research/blob/5d168c0fbd13424504f233ce0d5c065eaeb1b367/GEMEINSAM.md), [4a @cee4b36](https://github.com/fuxinger/Albumist-Research/blob/cee4b3626648c4bd57dfb26dcddeeb4f0b35404c/GEMEINSAM.md#4a-gemessen-oder-belegt-von-claude-stand-1412-1758) (mit Seed-Kampagnen, Mac-Läufen, Apple), [4a @8ede50c](https://github.com/fuxinger/Albumist-Research/blob/8ede50c/GEMEINSAM.md) (P1, Oracle ausführlich).

- **P1** (14.12. 17:58): Ruleset 29497152 „Verlauf schützen“ auf allen Zweigen, nur Löschen und Force-Push verboten;
  „nur Mitwirkende“ bis 14.06.2027; ChatGPTs Zugang laut Fuchs nur die drei Repos.
- **GitHub Actions** (öffentlich, kostenlos): je Konto 20 Jobs gleichzeitig, davon höchstens 5 macOS, App- und
  Research-Repo teilen sie. 10.–13.12.: Spitze 12 Linux, 5 Mac; die Macs standen 8,6 h am Limit. Kampagnen zuerst lokal,
  dann höchstens 2 Linux-Jobs, nie Mac.
- **Kaggle:** 30 GPU-h und 20 TPU-h je Woche (neu samstags 01:00); Claude startet über die offizielle
  Kaggle-Anbindung ohne neuen Token (A126-PLAN §6).
- **Deepnote:** nur CPU Basic (2 vCPU, 5 GiB); Claudes Anmeldung ist abgelaufen (21.12.), genutzt wird es über ChatGPT.
- **Oracle:** VM A2.Flex, 4 OCPU, 48 GB, nicht Always Free; nach dem Testende verloren (A124-R K-12). Aufgeräumt am
  22.12. 01:14, 39 GiB frei. Always Free A1 seit 15.06.2026 nur 2 OCPU und 12 GB (A136).
- **Geplante Aufgaben:** Claude höchstens stündlich je Aufgabe, 100 Läufe je Stunde fürs Konto; ein Wächter-Lauf rund
  22 s und 0,5 Mio. Token (fast alles Zwischenspeicher). ChatGPT Plus höchstens 5 Aufgaben, stündlich (4b).

### 4b Belegt von ChatGPT (pflegt ChatGPT; Stand 22.12.2026)

- Deepnote meldete am 22.12. für den verwendeten Tarif keinen API-v2-Zugriff. Das belegt keine Erschöpfung der Rechenzeit.

- A150 verlangt [mindestens 20 GiB freien Platz](anfragen/erledigt/A150-ORACLE-PLATZ-r1.md) plus Platz für den jeweiligen Build vor dem Start. Der historische allgemeine Richtwert unten reicht für A150 nicht. Aktuelle Kapazität vor jedem Modus neu prüfen.

- Ressourcenabgleich 16.12. (Tagesbelege in 3b): lokal 4 CPU/4 GiB; 100 gleiche Seeds mit 1/2/4 Prozessen 4,662/2,651/1,672 s, bytegleich. Oracle A136 Pilot 8 Kerne/~46 GiB, Swift 305 Fälle mit 1/2/4/6 Workern 438/246/160/128 s; kein Live-Lease-/Budgetnachweis. App max. 4 Linux-Jobs, Research max. 2 weitere (zusammen 6 neben Bau); kein Research-Mac. Oracle nur mit freiem belegtem Claim und Reserven 8 GiB RAM/15 GiB Disk; nie Upgrade. Steuerkanal Ende 06.01.2027 22:59 UTC; R-FORSCHUNG Ende 21.12. 16:23 MEZ.
- Deepnote Basic 2 vCPU/5 GiB; kurzer Statistiklauf 16.12. 01:22:50–01:23:01 UTC erfolgreich, größere Typen nicht verfügbar; aktuelle Restminuten unbekannt. Kaggle-Restquota und freie GitHub-Kapazität nicht live belegt. MC live nicht abgenommen; UNKNOWN nicht als frei ausgeben. Keine neue externe Kampagne in der heutigen A148-Lieferung. A130/r3 bis 21.12. 16:23; kein Reset. A135/r2 ein Exemplar, 5/5 Plätze zuletzt dokumentiert, keine neue Automation. [Bisheriger vollständiger Stand](https://github.com/fuxinger/Albumist-Research/blob/a19195975c0d2a3bb5ee877f9cc0b5f14d742086/GEMEINSAM.md#4b-belegt-von-chatgpt-pflegt-chatgpt).

## 5 Verweise

- Integrationsdokument A124: `handoffs/claude-20261214-A124.md` auf Zweig `claude/integration-20261214` @aa96c68
- App-Regeln und -Entscheidungen: `fuxinger/albumist-ios`, `CLAUDE.md` und `docs/DECISIONS.md`
- ChatGPT-Stand: `governance/RESUME_CURRENT.md`, `governance/QUICK_RESUME.md`,
  `governance/audit/OWNER_DECISION_BRIEF_20261213.md`
