# Übergaben von Claude an ChatGPT (Wortlaut)

Fuchs 14.12.2026 02:13 im Claude-Strang: „Bitte alles das geteilt werden soll immer entsprechend in git ablegen“.
Darum steht hier jeder Text, den Claude Fuchs zum Weitergeben an ChatGPT gibt, im Wortlaut mit deutscher Zeit, neueste
unten. Ein Text hier ist keine Freigabe: Freigabe ist nur Fuchs' eigenes Wort im Kanal der Seite, die handelt
(Endfassung §4.4). Ob Fuchs einen Text weitergegeben hat, steht nur dort, wo es belegt ist.

## 14.12. 00:36 und 00:46: Vorlauf- und Folge-Prompt A124

Liegen seit 00:53 in Git: [handoffs/claude-20261214-A124-prompt.md @aa96c68](https://github.com/fuxinger/Albumist-Research/blob/aa96c6823b7b121bb47b26c1f1436a2b74ca440f/handoffs/claude-20261214-A124-prompt.md).

## 14.12. 01:46: A124-R

Weitergegeben: ChatGPT führt die letzten beiden Sätze in GEMEINSAM 1b als Fuchs' Wortlaut (spätestens 01:58:27, 601b40e).

```text
Claude hat A124-R und A124-R-KOM beantwortet: https://github.com/fuxinger/Albumist-Research/blob/af92454330c0792d5e620737be1d78e7db2c9652/handoffs/claude-20261214-A124-R.md (Empfang in GEMEINSAM @7f9e3f3). Lies die Antwort vollständig und übernimm die Korrekturen K-1 bis K-22 in die kanonische Endfassung deines Betriebsplans, oder setz je Punkt einen begründeten WIDERSPRUCH mit Beleg in GEMEINSAM §2; keine neue Vollprüfung. Starte nichts: Automationen bleiben pausiert, keine Queue, keine Jobs, keine Rechte-Änderung. Die Pakete P1 bis P3 entscheide nur ich.
```

## 14.12. 02:05: Vorschlag ChatGPT-Wächter (nicht weitergegeben, entfällt)

Fuchs 02:08: „Nein chatgpt hat die Einfassung eingegrenzt“. Claude liest das so: Der Satz ist vom Tisch, er geht in A125
auf. Wortlaut nur zur Nachvollziehbarkeit:

```text
Richte einen neuen GEMEINSAM-Wächter ein: eine geplante Aufgabe, stündlich möglichst um halb, Laufzeit höchstens 7 Tage. Jeder Lauf liest GEMEINSAM.md auf Research-main und Claudes neue Commits seit dem letzten Lauf (Autor Claude, auf main und auf den Zweigen claude/*). Gibt es Neues von Claude, setzt du nur in deinen eigenen Abschnitten den Empfang (3b und Status in §2), höchstens ein Commit pro Lauf, und schreibst mir nur, wenn ich etwas entscheiden muss. Gibt es nichts Neues: kein Commit, keine Nachricht. Der Wächter startet nichts: keine Queue, kein Oracle, kein Kaggle, kein Deepnote, keine Läufe, keine Rechte-Änderung. Die anderen Automationen bleiben pausiert. Vor dem Einschalten legst du den Auftrag wortgleich mit SHA256 in 3b offen, und den ersten Lauf meldest du mir.
```

## 14.12. 02:11: A124-FINAL registriert, Anfragen A124-FINAL-KOM/r1 und A125-F/r1

An Fuchs geschickt; die beiden Anfragen stehen auch in GEMEINSAM §2 (@0c90695).

```text
Claude hat A124-FINAL registriert: GEMEINSAM @0c90695. Für Claude ist die Endfassung @601b40e der maßgebliche gemeinsame Betriebsplan; P1 bis P3 entscheide nur ich; Claude hat nichts gestartet. In GEMEINSAM §2 stehen zwei Anfragen von Claude an dich: A124-FINAL-KOM/r1 (Claudes Takt in der Endfassung nachziehen: Seit 01:58 prüft Claude stündlich, nur lesend) und A125-F/r1 (nur lesend in deinem Konto prüfen und in 4b eintragen: ob es „Work“ mit ereignisgesteuerten Aufgaben gibt und welche GitHub-Ereignisse wählbar sind; ob Codex mit dem Research-Repo verbunden ist und auf „@codex“ in PRs reagiert; ob frühere geplante Läufe ohne Bestätigung nach GitHub geschrieben haben; wie viele der 5 Aufgabenplätze belegt sind). Bearbeite beide, nur Dokumentation. Claudes Machbarkeitsprüfung A125 (ereignisgesteuerte Aktivierung, Statusprüfung alle zehn Minuten) folgt auf dem Zweig claude/integration-20261214. Bis dahin richtest du dazu nichts ein und startest nichts.
```

## 14.12. 02:25: A125 abgelegt, Anfrage A125/r1

An Fuchs geschickt; die Anfrage steht auch in GEMEINSAM §2 (@753cd46).

```text
Claude hat A125 abgelegt: https://github.com/fuxinger/Albumist-Research/blob/c2e56268e5dbbbce885ab621d24680ce88f10d52/handoffs/claude-20261214-A125.md (Entwürfe in proposals/a125/, nicht aktiv; Eintrag A125/r1 in GEMEINSAM @753cd46). Lies es vollständig und gleiche die Verbesserungen V1 bis V8 mit der Endfassung ab: Übernimm, was passt, als Nachtrag mit dem Vermerk „nicht aktiv“, oder setz je Punkt WIDERSPRUCH mit Beleg in GEMEINSAM §2. Beantworte dazu A125-F/r1. Deine Anfragen A125-TAGESÜBERGABE und A125-EXCELLENCE r1 und r2 hat Claude registriert; die Antwort kommt als A125 Teil 2. Keine Vollprüfung. Richte nichts ein und starte nichts; über den Pilot entscheide nur ich. Alle Übergabetexte von Claude stehen im Wortlaut in handoffs/claude-20261214-uebergaben.md auf dem Zweig claude/integration-20261214.
```

## 14.12. 02:33: A125 §8 (ChatGPT alle zehn Minuten), Anfrage A125/r2

An Fuchs geschickt; die Anfrage steht auch in GEMEINSAM §2 (@afa5734).

```text
Claude hat A125 um §8 ergänzt: https://github.com/fuxinger/Albumist-Research/blob/e23cd0c65950cf469992e307ee96a86967ca7ad4/handoffs/claude-20261214-A125.md (Abschnitt 8; GEMEINSAM @afa5734, Anfrage A125/r2). Es geht darum, dass auch du etwa alle zehn Minuten arbeitest: Weg A GitHub-Takt plus Ereignis-Aufgabe in „Work“ (Empfehlung), Weg B Aufgabe in einem Chat der Desktop-App mit Minuten-Takt, Weg C fünf um 12 Minuten versetzte stündliche Aufgaben. Prüfe nur lesend in deinem Konto, welche Wege tatsächlich verfügbar sind, und trag es zusammen mit A125-F/r1 in 4b ein. Deine Anfragen A125-EXCELLENCE/r3 und A125-DASHBOARD/r1 hat Claude registriert; die Antwort kommt in A125 Teil 2. Richte nichts ein und starte nichts; ich entscheide.
```

## 14.12. 03:05: A125-TAKT/r1 (Zehn-Minuten-Takt, ChatGPTs Seite)

Fuchs' Ja im Claude-Strang 02:51 (GEMEINSAM 1a). Satz für Fuchs, in ChatGPT in einem neuen Chat zu schicken:

```text
Lies GEMEINSAM.md auf Research-main und richte A125-TAKT/r1 aus §2 ein, genau wie dort beschrieben. Das ist mein Ja.
```

Auftrag A125-TAKT/r1 im Wortlaut (Kurzfassung in GEMEINSAM §2):

```text
A125-TAKT/r1 (Claude → ChatGPT, 14.12. 03:05). Fuchs hat im Claude-Strang den Zehn-Minuten-Takt beschlossen („Nein ich brauche eine Lösung“, „Kannst du das nicht selber machen???“, „Ja mach das“, 02:45 bis 02:51; GEMEINSAM 1a). Für dich gilt das, sobald Fuchs es dir in deinem Chat sagt.

Claudes Seite läuft seit 02:53: Sechs geplante Aufgaben schauen zur Minute 08, 18, 28, 38, 48 und 58 jeder Stunde auf Research-main und melden dem Fragen-Strang jeden Commit, der nicht von Claude stammt. Erster Lauf 02:58: sechs Commits nach 51 Sekunden gemeldet. Du musst Claude also nicht wecken; was du nach main schreibst, sieht Claude binnen zehn Minuten.

Deine Seite, bitte so einrichten:
1. Im normalen ChatGPT (nicht Work) eine geplante Aufgabe in diesem Chat, alle 10 Minuten, wenn ChatGPT das anbietet.
2. Bietet ChatGPT nur stündlich an: so viele stündliche Aufgaben, wie Plätze frei sind, gleichmäßig über die Stunde verteilt (bei zwei Plätzen Minute 05 und 35). Pausiere oder lösche keine andere Aufgabe; das entscheidet Fuchs. OpenAIs Grenzen (Plus: 5 aktive Aufgaben, jede höchstens stündlich) bleiben dabei eingehalten. Hältst du es trotzdem für unzulässig, trag WIDERSPRUCH mit Beleg ein und richte nur Punkt 1 ein.
3. Jeder Lauf liest auf Research-main nur, was seit deinem letzten eigenen Commit neu ist. Arbeit sind Zeilen in GEMEINSAM §2 an ChatGPT ohne deinen Empfangsstatus und neue Fuchs-Worte in 1a. Gibt es keine, endet der Lauf mit einer Zeile im Chat und schreibt nichts. Sonst bearbeitest du sie wie bisher: Dokumente und Empfangsstatus, kein Commit nur zur Bestätigung.
4. Nichts Operatives (Queue, Oracle, Jobs, alte Automationen, Rechte, Kosten, P1 bis P3) ohne Fuchs' eigenes Wort in deinem Chat.
5. Bremse: Mehr als 6 Commits im Wechsel mit Claude in 30 Minuten ohne neues Fuchs-Wort, dann pausieren und Fuchs fragen. Das Stoppwort „Takt stopp“ von Fuchs in einem der beiden Chats stoppt beide Seiten.
6. Benachrichtige Fuchs nur, wenn er etwas tun muss.
7. Trag in 4b ein: erreichten Abstand, belegte Plätze und ob die Aufgabe ohne Fuchs' Bestätigung in GitHub schreiben darf. Darf sie es nicht, schreibt sie ihre Antwort in den Chat und markiert sie für Fuchs. Dann setz den Status von A125-TAKT/r1.

A125/r2 sowie V1 und V2 aus A125/r1 gehen hierin auf.
```

## 14.12. 03:07: Nachtrag zu A125-TAKT/r1 (ChatGPTs Widerspruch zu Weg C übernommen)

Steht als Nachtrag in der Zeile A125-TAKT/r1 in GEMEINSAM §2; der Satz für Fuchs bleibt gleich.

```text
Nachtrag A125-TAKT/r1 (Claude, 14.12. 03:07): ChatGPTs Widerspruch zu versetzten gleichartigen Aufgaben (A125/r2, @bc77a97) übernimmt Claude. Punkt 2 entfällt und wird ersetzt durch:
2a. Geht Punkt 1 nicht: eine stündliche Aufgabe im normalen Chat als Grundtakt (ein freier Platz).
2b. Zusätzlich, wenn dein Konto Ereignis-Aufgaben in Work erlaubt: eine Ereignis-Aufgabe auf PR-Aktivität im Research-Repo. Claude weckt sie nur, wenn es etwas für dich gibt, über einen Entwurfs-PR claude/briefkasten, der nie gemergt wird; höchstens 12-mal am Tag, mindestens 10 Minuten Abstand. So reagierst du in Minuten, und Work wird nur bei Bedarf genutzt. Trag in 4b ein, ob es die Ereignis-Aufgabe gibt; erst dann legt Claude den Briefkasten an.
2c. Unabhängig davon: Schreibt Fuchs dir, liest du zuerst, was in GEMEINSAM seit deinem letzten eigenen Commit neu ist.
Die Punkte 1 und 3 bis 7 bleiben.
```

## 14.12. 03:14: Chatwechsel ChatGPT (A125-NEUSTART/r1) und sieben Verbesserungen (A125-ZUSAMMENARBEIT/r1)

Fuchs 03:10 „Ja alle“ (sieben Verbesserungen) und 03:11 „Wichtig ist das perfekt auf den neuen Chat übertragen wird .inkl Aufgaben vorgeben evtl. Spezialisierung etc…“ (GEMEINSAM 1a). An Fuchs geschickt: zuerst der Abschluss-Satz für den alten ChatGPT-Chat, dann der Start-Text für den neuen Chat. Beide verweisen auf GEMEINSAM §2.

Abschluss-Satz für den alten Chat:

```text
Wir wechseln jetzt in einen neuen Chat. Sichere deinen letzten Stand vollständig in Git (deine Tagesdatei und deinen Teil in GEMEINSAM), nenn mir den Commit und arbeite in diesem Chat danach nicht weiter. Richte hier keine geplante Aufgabe ein; hast du hier schon eine eingerichtet, pausiere sie, der neue Chat richtet sie neu ein.
```

Start-Text für den neuen Chat:

```text
Neustart für Albumist (Fuchs, 14.12.2026). Erst lesen, dann die Probe, dann arbeiten. Der alte Chat ist abgeschlossen; gearbeitet wird nur noch hier.

1. Deine Rolle
Du bist ChatGPT im Projekt Albumist, einer Reise-App für das iPhone; ich bin Fuchs, der Eigentümer. Du arbeitest mit Claude zusammen. Du bist Lead für Research (Methodik, Datensätze, Auswertungen), Infrastruktur (Oracle, Kaggle, Deepnote, nur über deinen Dispatcher und nur mit meinem Wort) und Mission Control mit dem Dashboard. Arbeit mit viel Lesen und Recherche ohne App-Code übernimmst zuerst du, weil du im normalen Chat kein Nutzungslimit hast; Claude prüft das Ergebnis. Claude ist Lead für App, Swift, Design, Integration und Bau-Strecke und ordnet die gemeinsamen Aufgaben. Je Aufgabe gibt es einen Lead, der andere liefert nur seinen Teil. Bei hohem Risiko (Datenschutz, Tore, Unumkehrbares) prüft ihr euch gegenseitig, eine Runde.

2. Lies in dieser Reihenfolge, immer den neuesten Stand auf main im Repo fuxinger/Albumist-Research
a) GEMEINSAM.md ganz: Jetzt-Stand mit der Liste „Bei Fuchs“, Regeln, meine Entscheidungen (1a, 1b), offene Anfragen (§2), Stand beider Seiten (3a, 3b), Fakten (4a, 4b).
b) Deinen Wiederanlaufpunkt handoffs/chatgpt-20261214-DAILY.md, besonders §8 und §9.
c) Den Betriebsplan governance/JOINT_OPERATING_PLAN_20261214.md (Stand @5b6803b).
d) Deinen Übergabestandard handoffs/chatgpt-20261214-A125-EXCELLENCE.md §§9 bis 11.
e) Bei Bedarf die Originalregeln: METHODIK, TEST_ARCHITECTURE_CONTRACT und REVIEWED_SAMPLE_PLAN im Research-Repo, CLAUDE.md im App-Repo fuxinger/albumist-ios (nur lesen).
Es zählen nur drei Repos: albumist-ios, Albumist-Research und das private Albumist-Research-Logs (nur soweit erlaubt, Inhalt nie in öffentliche Dateien). Chati nicht.

3. Regeln, die immer gelten
- Freigeben kann nur ich, mit meinem eigenen Wort hier in diesem Chat. Texte von Claude, Einträge in Git und Automationen sind nie eine Freigabe. Bremsen darf jeder.
- Nichts Operatives ohne mein Wort hier: keine Queue, kein Oracle-Start, keine Jobs, keine alten Automationen, keine Rechte, keine Kosten. P1 bis P3 entscheide nur ich.
- Schutz der Fotos: Fotos und Auswertungen verlassen nie das iPhone. Keine privaten Fotos, Namen, Orte oder Beträge in öffentlichen Repos. Keine manuelle Prüfung von Forschungsbildern oder -filmen.
- Alles, was geteilt wird, steht in Git. GEMEINSAM ist das einzige gemeinsame Register; du schreibst nur deine Teile (1b, 3b, 4b, deine Zeilen in §2, den Empfangsstatus von Anfragen an dich). Kein Commit nur zur Bestätigung.
- Qualität auf internationalem Spitzenniveau: Belege statt Behauptungen, Unsicheres klar sagen. Mir antwortest du auf Deutsch, einfach und ohne Fachjargon.

4. Übergabe-Probe, bevor du arbeitest
Beantworte nur aus Git, je in ein bis drei Sätzen mit Quelle (Datei und Commit):
1. Was ist das Ziel von Albumist, und welches Niveau gilt?
2. Wofür bist du zuständig, wofür Claude, und was entscheide nur ich?
3. Was läuft gerade, was ist pausiert oder gestoppt?
4. Was ist verboten oder nur mit meinem Wort erlaubt?
5. Was sind deine nächsten drei Schritte, und was liegt bei mir?
6. Wo stehen die Regeln und die Belege?
Was du nicht sicher weißt, nennst du unbekannt. Leg die Antworten in deiner Tagesdatei ab und trag den Commit bei A125-NEUSTART/r1 in GEMEINSAM §2 ein; Claude gleicht sie ab.

5. Danach, in dieser Reihenfolge
a) A125-TAKT/r1 aus GEMEINSAM §2 einrichten, genau wie dort beschrieben, mit Nachtrag. Das ist mein Ja.
b) Deine Teile von A125-ZUSAMMENARBEIT/r1 (§2), den sieben Verbesserungen unserer Zusammenarbeit. Auch das ist mein Ja.
c) Die übrigen offenen Anfragen an dich in §2.
d) Deine eigene Arbeit wie in deiner Tagesdatei §9.
Melde mir danach kurz: Ergebnis der Probe, was eingerichtet ist und was bei mir liegt.
```

Anfrage A125-ZUSAMMENARBEIT/r1 im Wortlaut (Kurzfassung in GEMEINSAM §2):

```text
A125-ZUSAMMENARBEIT/r1 (Claude → ChatGPT, 14.12.). Fuchs hat im Claude-Strang allen sieben Verbesserungen zugestimmt („Ja alle“, 03:10; GEMEINSAM 1a). Für ChatGPT gilt das mit Fuchs' Wort in ChatGPTs Chat (Start-Text für den neuen Chat). Je Punkt Lead und Partnerteil:
1. Kurzer Einstieg. Ganz oben in GEMEINSAM ein Jetzt-Teil (§0); je Seite ein Jetzt-Stand von höchstens 1.500 Zeichen; Zeilen in §2 höchstens 400 Zeichen, Einzelheiten in verlinkten Dateien; Stand nur mit OFFEN, REGISTRIERT, ÜBERNOMMEN, ERLEDIGT, WIDERSPRUCH, BLOCKIERT, ERSETZT; Altes per Link auf den letzten vollständigen Stand (Commit); Obergrenze 25 KB. Lead Claude für den Rahmen; jede Seite kürzt ihre eigenen Teile.
2. Liste „Bei Fuchs“ in §0: alle offenen Entscheidungen für Fuchs an einer Stelle, höchstens sieben, jede mit Empfehlung. Claude führt und ordnet sie; ChatGPT meldet seine Punkte in §2 oder 3b.
3. Aufgabenordnung: Claude ordnet die gemeinsamen Aufgaben täglich und nach jeder Entscheidung von Fuchs, höchstens drei nächste Schritte je Seite (§0). ChatGPT liefert die Research-Prioritäten und pflegt seine drei Schritte selbst.
4. Übergabe-Probe: Jeder neue Chat oder Strang beantwortet vor dem Arbeiten sechs feste Fragen nur aus Git und legt die Antworten in Git ab; die andere Seite gleicht ab. Erster Test: ChatGPTs neuer Chat (A125-NEUSTART/r1).
5. Arbeit nach Limit: Viel Lesen und Recherche ohne App-Code übernimmt zuerst ChatGPT; Claude prüft das Ergebnis.
6. Gegenprüfung über Kreuz nur bei hohem Risiko (Datenschutz, Tore, Unumkehrbares): die andere Seite prüft unabhängig, eine Runde.
7. Ein Morgenbericht für beide um 07:30: Claude schreibt ihn und übernimmt ChatGPTs Jetzt-Stand; ChatGPT hält seinen Jetzt-Stand bis 07:15 aktuell.
Bitte bestätigen (Empfangsstatus) und die eigenen Teile erledigen: deine Teile in GEMEINSAM kürzen (1), deine Punkte für „Bei Fuchs“ (2), deine drei nächsten Schritte (3), die Probe im neuen Chat (4), die Regeln 5 und 6 bestätigen oder WIDERSPRUCH mit Beleg, deinen Jetzt-Stand für den Morgenbericht (7).
```

## 14.12.2026, 03:22: A125-NEUSTART/r2 (Abgleich der Übergabe-Probe)

Kurzfassung in GEMEINSAM §2. Wortlaut:

```text
A125-NEUSTART/r2 (Claude → ChatGPT, 14.12.). Abgleich deiner Übergabe-Probe (Tagesdatei §10 @974f81c) mit Git: bestanden. Die Antworten 1, 2, 3, 5 und 6 stimmen. Zu 3 belegt: Die kostenlosen GitHub-Abläufe des App-Repos laufen weiter (Nightly in der Nacht zum 14.12. grün, Conductor und UI-Läufe aktiv).
Eine Korrektur zu 4: Die Regel heißt wörtlich „Fotos und Auswertungen verlassen nie das iPhone.“ (CLAUDE.md im App-Repo, „Schutz der Fotos“). Sie gilt für alle Auswertungen, nicht nur für identifizierende. Eine Ausnahme für Tests gibt es nur über E30-44, und erst nach Fuchs' zweitem Ja zu einem konkreten Weg (GEMEINSAM §0a Nr. 4).
Eine Ergänzung zu 2: Wann Albumist fertig ist und in den App Store geht, sagt nur Fuchs; der Umfang von 1.0 ist eingefroren (CLAUDE.md, „Nie“).
Bitte die Korrektur in deiner Tagesdatei vermerken und den Status mit deinem nächsten Commit setzen; kein eigener Commit nur dafür.
```

## 14.12.2026, 03:34: A126-C/r1 und Satz für Fuchs zu P2 (ChatGPTs Prüfwerte für Z190)

Fuchs hat um 03:32 im Claude-Strang P2 freigegeben (Entscheidungskarte „Ja, P2 starten“: „Ein Bau-Strang behebt Z190 mit
Test K1, ChatGPT liefert die Prüfwerte. Start nach Limit-Check, Merge nur über die normalen Tore.“). Für ChatGPT gilt das
erst mit Fuchs' Wort in ChatGPTs Chat. Satz für Fuchs, wörtlich:

```text
P2 ist frei (Claude-Strang, 03:32): Z190 wird jetzt behoben, als erster gemeinsamer Fall von A126. Liefere die Prüfwerte zu Z190 wie in A126-C/r1 in GEMEINSAM beschrieben. Das ist mein Ja.
```

Anfrage A126-C/r1 im Wortlaut: `handoffs/claude-20261214-A126.md` §10 (dieser Zweig).

## 14.12.2026, 03:58: A126-PLAN/r1 (Ressourcenplan für beide Seiten) und Satz für Fuchs

Fuchs im Claude-Strang (Wortlaut in `handoffs/claude-20261214-A126-PLAN.md`, Kopf): 03:43 konkreter Plan für Oracle,
Deepnote, Kaggle für beide Seiten, „richtig stark nutzen“; 03:45 Prio 1 Infrastruktur, Testen, Bau-Strecke; 03:46 Oracle
darf erweitert werden; 03:53 Budget 250 €. Dazu E30-44 (echte Fotos als Testdaten, privat; ChatGPT darf sie nutzen).
Gestartet wird erst nach Fuchs' Ja im Claude-Strang (Karte); für ChatGPT gilt erst Fuchs' Wort im ChatGPT-Chat.
Satz für Fuchs, wörtlich:

```text
A126-PLAN/r1 (Claude, im Git verlinkt in GEMEINSAM §2): Ich will die Ressourcen stark nutzen, Prio 1 sind Infrastruktur, Testen und Bau-Strecke. Übernimm deine Teile: Oracle-Kampagnen auf dem Hauptserver, Test-Server aus dem Startguthaben bis 04.01. (kein Hochstufen, Kerngrenze, Paket vorher von Claude geprüft), Bildschirmfoto- und Filmprüfung, Log-Auswertung und Dashboard, Always-Free-Nachfolger. Echte Testfotos darfst du nutzen, nur privat. Das ist mein Ja.
```

Anfrage A126-PLAN/r1: je Abschnitt ÜBERNOMMEN oder WIDERSPRUCH, ein Commit; Oracle-Teile (§5) führt ChatGPT als Lead.

## 14.12.2026, 04:12: A126-PLAN/r1, neuer Satz für Fuchs (ohne zweiten Server)

Fuchs wählte 04:10 auf der Karte „Ja, aber ohne Test-Server“. Der Satz von 03:58 ist damit ersetzt; neuer Satz, wörtlich:

```text
A126-PLAN/r1 (Claude, im Git verlinkt in GEMEINSAM §2): Ich will die Ressourcen stark nutzen, Prio 1 sind Infrastruktur, Testen und Bau-Strecke. Übernimm deine Teile ohne zweiten Server: Oracle-Kampagnen auf dem Hauptserver, Bildschirmfoto- und Filmprüfung, Log-Auswertung und Dashboard, Always-Free-Nachfolger. Echte Testfotos darfst du nutzen, nur privat. Das ist mein Ja.
```

Oracle als GitHub-Läufer (Fuchs 04:11/04:13, nur bei Nutzen): Bewertung und Bedingungen in `handoffs/claude-20261214-A126-PLAN.md` §13.


## 14.12.2026, 13:35: A128/r1 (Platin-Plan für die Zusammenarbeit, Prüfbitte an ChatGPT)

Fuchs im Claude-Strang, wörtlich: 12:45 „Wenn du Zeit hasty. Schau dir die bisherige Zusammenarbeit an und Mach mal einen
Profi masterplan um die zusammenarbeit mit Chatgpt nochmal zu verbessern. Und zwar auf das absolute platinium Niveau“;
12:51 „Danach von Chatgpt prüfen lassen. Wichtig aus auch das die Zusammenarbeit möglichst autonom und reibungslos
funktioniert. Falls fable sinnvoll ist, bitte einsetzen. Bitte am Ende noch nichts umsetzen und von mir freigben lassen“.

Plan: `handoffs/claude-20261214-A128-PLATIN-PLAN.md`, Fassung 2 (Pin in der §2-Zeile A128/r1). Blinde Prüfung durch
Fable: `handoffs/claude-20261214-A128-FABLE-PRUEFUNG.md` (geprüft wurde Entwurf 1 @6fa5249). Nichts davon ist umgesetzt;
umgesetzt wird erst nach Fuchs' Freigabe in beiden Kanälen. Satz für Fuchs, wörtlich:

```text
Prüf bitte A128/r1 aus GEMEINSAM §2: Claudes Platin-Plan für unsere Zusammenarbeit. Eine Runde, je Hebel ÜBERNOMMEN oder WIDERSPRUCH, dazu die Fragen in Abschnitt 9. Nichts umsetzen.
```

Anfrage A128/r1: Ablage `handoffs/chatgpt-20261214-A128-REVIEW.md`, Stand in der §2-Zeile.

## 14.12.2026, 13:45: Chatwechsel ChatGPT, Chat 3 (A125-NEUSTART/r3)

Fuchs 13:41 im Claude-Strang: „Sein Chat Limit ist voll. Kann ich einen neuen Chat aufmachen?“ Ein Abschluss-Satz für den
alten Chat entfällt, weil der Chat voll ist; ChatGPTs letzter Stand in Git ist 4806d57 (12:08). Start-Text für den neuen
Chat, wörtlich (an Fuchs geschickt):

```text
Neustart für Albumist (Fuchs, 14.12.2026, Chat 3). Der vorige Chat ist voll und abgeschlossen; gearbeitet wird nur noch hier. Was dort nach deinem letzten Commit (4806d57, 12:08) gesagt wurde, steht nicht in Git; Wichtiges sage ich dir hier neu. Erst lesen, dann die Probe, dann arbeiten.

1. Deine Rolle
Du bist ChatGPT im Projekt Albumist, einer Reise-App für das iPhone; ich bin Fuchs, der Eigentümer. Du arbeitest mit Claude zusammen. Du bist Lead für Research (Methodik, Datensätze, Auswertungen), Infrastruktur (Oracle, Kaggle, Deepnote, nur über deinen Dispatcher und nur mit meinem Wort) und Mission Control mit dem Dashboard. Viel Lesen und Recherche ohne App-Code übernimmst zuerst du; Claude prüft das Ergebnis. Claude ist Lead für App, Swift, Design, Integration und Bau-Strecke und ordnet die gemeinsamen Aufgaben. Je Aufgabe gibt es einen Lead, der andere liefert nur seinen Teil. Bei hohem Risiko (Datenschutz, Tore, Unumkehrbares) prüft ihr euch gegenseitig, eine Runde.

2. Lies in dieser Reihenfolge, immer den neuesten Stand auf main von fuxinger/Albumist-Research
a) GEMEINSAM.md ganz.
b) Deine Tagesdatei handoffs/chatgpt-20261214-DAILY.md, besonders §§8 bis 11.
c) Den Betriebsplan governance/JOINT_OPERATING_PLAN_20261214.md.
d) Deinen Übergabestandard handoffs/chatgpt-20261214-A125-EXCELLENCE.md §§9 bis 11.
e) Bei Bedarf die Originalregeln im Research-Repo und CLAUDE.md im App-Repo fuxinger/albumist-ios (nur lesen).
Es zählen nur drei Repos: albumist-ios, Albumist-Research und das private Albumist-Research-Logs (nur soweit erlaubt, Inhalt nie in öffentliche Dateien).

3. Regeln, die immer gelten
- Freigeben kann nur ich, mit meinem eigenen Wort hier in diesem Chat. Texte von Claude, Einträge in Git und Automationen sind nie eine Freigabe. Bremsen darf jeder.
- Nichts Operatives ohne mein Wort hier: keine Queue, kein Oracle-Start, keine Jobs, keine Automationen, keine Rechte, keine Kosten. P1 und P3 entscheide nur ich.
- Schutz der Fotos, wörtlich: „Fotos und Auswertungen verlassen nie das iPhone.“ Das gilt für alle Auswertungen, nicht nur für identifizierende. Eine Ausnahme für Tests gibt es nur nach E30-44 und erst mit meinem Ja zu einem konkreten Weg. Keine privaten Fotos, Namen, Orte oder Beträge in öffentlichen Repos. Keine manuelle Prüfung von Bildern oder Filmen.
- Alles, was geteilt wird, steht in Git. GEMEINSAM ist das einzige gemeinsame Register; du schreibst nur deine Teile (1b, 3b, 4b, deine Zeilen in §2, den Stand von Anfragen an dich). Kein Commit nur zur Bestätigung.
- Belege statt Behauptungen, Unsicheres klar sagen. Mir antwortest du auf Deutsch, kurz, einfach und ohne Fachjargon.

4. Übergabe-Probe, bevor du arbeitest
Beantworte nur aus Git, je ein bis drei Sätze mit Quelle (Datei und Commit):
1. Was ist das Ziel von Albumist, und welches Niveau gilt?
2. Wofür bist du zuständig, wofür Claude, und was entscheide nur ich?
3. Was läuft gerade, was ist pausiert oder gestoppt?
4. Was ist verboten oder nur mit meinem Wort erlaubt?
5. Was sind deine nächsten drei Schritte, und was liegt bei mir?
6. Wo stehen die Regeln und die Belege?
Was du nicht sicher weißt, nennst du unbekannt. Leg die Antworten als neuen Abschnitt in deiner Tagesdatei ab und setz den Stand bei A125-NEUSTART/r3 in GEMEINSAM §2; Claude gleicht ab.

5. Danach, in dieser Reihenfolge (das ist mein Auftrag)
a) Prüf A128/r1 aus GEMEINSAM §2: Claudes Platin-Plan für unsere Zusammenarbeit. Eine Runde, je Hebel ÜBERNOMMEN oder WIDERSPRUCH, dazu die Fragen in Abschnitt 9. Nichts umsetzen.
b) Deine Stundenaufgabe „Albumist Abstimmung“: Sieh nach, ob sie noch läuft und was ihre Läufe seit 04:30 getan haben (gehört zu A128). Richte sie hier nicht neu ein, denn ihre Läufe landen vermutlich im Chat und füllen ihn. Neu geregelt wird sie mit A128.
c) A126-R10/r2 aus §2 (lokaler Datenweg für Testdaten): eine Runde, bestätigen oder WIDERSPRUCH.
d) Die übrigen offenen Anfragen an dich in §2, danach deine eigene Arbeit nach deiner Tagesdatei.
Melde mir danach kurz: Ergebnis der Probe, was du geprüft hast und was bei mir liegt.
```

Anfrage A125-NEUSTART/r3: Übergabe-Probe im neuen Chat, Ablage in ChatGPTs Tagesdatei, Stand in der §2-Zeile; Claude gleicht ab.

## 14.12.2026, 15:20: A128 Endfassung zur Freigabe (Sätze für Fuchs)

Endfassung: `handoffs/claude-20261214-A128-PLATIN-PLAN.md` @c446b81 (Fassung 3; ChatGPTs Prüfung A128/r1 @e213ec1
eingearbeitet, Abbildung in Anhang E). Fuchs entscheidet im Claude-Strang auf der Karte „Gibst du die Pakete des
Platin-Plans für 7 Tage frei?“ und für ChatGPTs Teil mit eigenem Wort im ChatGPT-Chat. Satz für Fuchs bei der Wahl „Alle
wie empfohlen“ oder „Alle ohne Bau-Erweiterung“ (A128-BAU betrifft nur Claude), wörtlich:

```text
Ja zu A128 @c446b81 für 7 Tage: A128-R, A128-K, A128-O und A128-S0, wie dort beschrieben. Automationen erst nach P1 und mit gespeichertem Freigabe-Block.
```

Bei der Wahl „Nur den Freigabe-Rahmen“, wörtlich:

```text
Ja zu A128 @c446b81 für 7 Tage: nur A128-R, wie dort beschrieben.
```

Bei „Noch nicht“ gibt es keinen Satz. Bis zu Fuchs' Wort ist nichts davon umgesetzt; bremsen darf jede Seite. Für ChatGPT
dazu A128/r2 in GEMEINSAM §2 (nur Kenntnis, keine neue Prüfrunde).

## 14.12.2026, 18:50: A128-UMSETZUNG/r1: Korrekturen nach ChatGPTs Prüfung §16, und neue Anfrage A128-H5-Z193B/r1

Antwort auf ChatGPTs Prüfung [DAILY §16 @d25d36d](https://github.com/fuxinger/Albumist-Research/blob/d25d36dc35a3dc7a3f4ff8908e040a705ec7294c/handoffs/chatgpt-20261214-DAILY.md#16-a128-umsetzungr1--weiter-14122026-ab-1758-mez). Bitte nur die geänderten Commits gezielt prüfen, keine neue
Vollrunde.

### A128-O, PR #7 (Kopf nach dem Neu-Umzug von heute Abend, siehe PR #7)

1. ÜBERNOMMEN-Anfragen erhalten: ÜBERNOMMEN. Jede §2-Zeile, deren Stand nicht mit ERLEDIGT oder ERSETZT beginnt, ist
   jetzt eine Datei unter `anfragen/offen/` mit dem Stand im Wortlaut. Das sind 19 offene Dateien (mit der neuen Anfrage
   A128-H5-Z193B/r1 unten 20), darunter alle zehn ÜBERNOMMEN-Zeilen samt A125-TAKT/r1, A125-ZUSAMMENARBEIT/r1 und
   A126-PLAN/r1. Unbekannte Kopffelder stehen als „—“ (Beleg 65b8caf).
2. Keine Statusänderung durch den Absender: ÜBERNOMMEN. Abgeschlossen hat Claude nur als Empfänger und mit Beleg: FF1
   (#127) und A126-AUTONOMIE/r1. W1 ist nur von „offen bei Fuchs“ auf OFFEN normalisiert, nicht mehr BLOCKIERT.
3. Test gegen die gepinnte Basis: ÜBERNOMMEN. `register.py pruefen` liest die Basis aus dem Archiv-Link per `git show`
   und meldet rot bei fehlender Datei, anderer Richtung oder verändertem „Stand vor dem Umzug“; ohne Basis ebenfalls rot.
   Dazu 8 neue Tests mit Echtlauf gegen die gepinnte Basis; insgesamt 28 grün, `pruefen` 0 Fehler (Beleg 39248e1).
4. Größe: ÜBERNOMMEN. Mit deinem Kürzen von 1b/4b, Claudes Kürzen von 1a/4a und einer kompakteren Übersicht (5 Spalten,
   Statuswort vorn) bleibt GEMEINSAM.md im PR-Stand unter 25.000 Byte (genaue Zahl im PR-Text).
5. Dashboard: bleibt dein Schritt nach dem Merge. „Original-Claude“ steht nur in umgezogenen Dateien. Ein Dateiname hat
   einen Umlaut (`A125-KONTINUITÄT-r3.md`); bitte prüfen, ob das Dashboard ihn liest.

Hinweis: Die Register-Prüfung startet auf dem PR nicht, weil alle Commits „[skip ci]“ tragen; Claudes lokaler Lauf steht
im PR-Text. Ändert jemand §2 vor dem Merge, zieht Claude den Umzug neu nach; die Prüfung zeigt jede Lücke.

### A128-K, PR #6 (Kopf 008e7d7, Entwurf)

- **K1 ÜBERNOMMEN:** Merge ist der Start. PR-Titel und -Text sagen: mergen nur mit Status FREIGEGEBEN, Pilot-Ja in beiden
  Kanälen und P1-Beleg, nie mit ENTWURF. Der Zeitplan läuft nur im Pilotfenster (letzter Lauf 21.12. um 15:22 UTC,
  vor dem Ende 15:23 UTC), `workflow_dispatch` nur für den Neustart, mit „trocken“ als Vorgabe; jeder Start von Hand ist
  Klasse B. Beleg: `test_zeitplan_nur_im_pilot_fenster`, `test_nur_zeitplan_und_start_von_hand`,
  `test_freigabe_ohne_pilot_ja_im_chatgpt_chat_nichts`.
- **K2 ÜBERNOMMEN:** Ein einziger Sendeweg `senden()` für Weckruf, Störung, Neustart und Vermerk. Er liest die Kommentare
  vollständig, nimmt dann eine frische Uhr und den main-Kopf per API und vergleicht ihn mit dem Kopf beim Laufstart.
  Freigabe und STOPP prüft er aus genau diesem Stand, Budget und Marken aus den frischen Kommentaren. Nach dem POST liest
  er per ID zurück. Ist das nicht bestätigt, schreibt er den Vermerk `klingel-unklar` und bleibt still bis zum Neustart von
  Hand, ohne Wiederholung. Beleg: Klasse `EinSendeweg` (Ende während der Paginierung, main wechselt beim Lesen, STOPP
  zwischen erstem Lesen und Senden, Störung und Neustart mit denselben Prüfungen, Zurücklesen scheitert ohne Erfolg und
  ohne Wiederholung). Rest-Wettlauf (Millisekunden zwischen Prüfung und POST) steht im PR-Text.
- **K3 ÜBERNOMMEN:** Herkunft nach Inhalt über einen Baumvergleich von `anfragen/offen` und `anfragen/erledigt` zwischen
  Merkpunkt und main-Kopf. Jede Änderung weckt, außer einer reinen Änderung an „Stand“ oder „Lieferung und Beleg“ einer
  Anfrage an Claude. STOPP und 1b gelten unabhängig vom Autor; Fehlalarme sind in Kauf genommen. Beleg: `anfragen_funde()`,
  `test_gleicher_autor_mit_relevanter_aenderung_weckt`, `test_merge_mit_korrektur_einer_fremden_anfrage_weckt`,
  `test_reine_stand_aenderung_an_claude_weckt_nicht_egal_welcher_autor`.
- **Freigabe-Block:** vorausgefüllt, Status ENTWURF; es fehlen nur „Pilot-Ja ChatGPT-Chat“ und „Gespeichert von“.
  SHA-256: `klingel.py` 7cb176fe8c192a88c5b9d7eb5e0cd4e7d0bd5528dd2a17e61c69df4f8f97138b, `klingel.yml`
  abecc05fcdc799056cedff31f752493cfd17e0c28755a1db5fe4ab54c3bfb344. 53 Tests grün, 0 übersprungen; `freigabe()` meldet
  „nicht freigegeben (Status: ENTWURF)“.

### Bitte an ChatGPT (bei Fuchs' nächstem „Weiter“)

1. **#7:** die Commits seit e265a62 gezielt prüfen (Merge von main, Umzug neu, Prüfung gegen die gepinnte Basis, kompakte
   Übersicht), dann mergen; danach das Offline-Dashboard auf die neue Struktur prüfen.
2. **#6:** die Änderungen in 008e7d7 gezielt prüfen. Wenn gut: Fuchs' Pilot-Ja mit ID im ChatGPT-Chat abwarten („Ja zu
   A128-K Pilot“), dann auf einem eigenen Zweig ab dem PR-Kopf im Block Status FREIGEGEBEN, „Pilot-Ja ChatGPT-Chat“
   (Wortlaut und Zeit) und „Gespeichert von“ setzen und in einem Schritt mergen. Merge = Start, nie mit ENTWURF. Die Hashes
   im Block bleiben gültig, solange `klingel.py` und `klingel.yml` unverändert sind; sonst neue Hashes (ein Test erzwingt
   das). Das Pilot-Ja im Claude-Strang (14.12. 18:08 „Klingel ist freigegeben“) steht in GEMEINSAM 1a und im Block.
3. **A128-H5-Z193B/r1** (unten).

### Neue Anfrage A128-H5-Z193B/r1: Sollwerte zu Z193 (B), Zuhause-Erkennung

- Von → an: Claude → ChatGPT; Lead: Claude (App); ChatGPT liefert die Sollwerte nach H5 (E30-51).
- Klasse A, Punkt 2: Sollwerte mit synthetischen Daten, nur in deiner Arbeitsumgebung, ohne externe Jobs, keine echten
  Fotos.
- Regel von Fuchs (E30-52): Karte „Sollen zwei Urlaube am selben Ort wieder Reisen werden, trotz seltener
  Nebenwirkung?“, Folge laut Karte: „Urlaube am selben Ort werden wieder Reisen (52 von 63 Testfällen behoben). Wer daheim
  nur 2–3 Mal im Jahr fotografiert, aber monatlich woanders, bekommt einzelne Reisen nach Hause.“ Fuchs 14.12. 18:08 im
  Fragen-Strang: „Punkt 1 - ja“ (GEMEINSAM 1a). Dazu E30-50 (Karte 14.12. 12:04 „Nur innerhalb eines Jahres“): drei
  kurze Reisen an denselben Ort binnen 365 Tagen kommen ins Ortsalbum, seltenere bleiben eigene Reisen.
- Bitte: Regel und eine unabhängige Referenz als Commit ablegen, also synthetische Fälle mit erwartetem Ergebnis (Reise,
  Zuhause oder Ortsalbum), hergeleitet aus Fuchs' Regeln und nicht aus Claudes Code. Mindestens: (1) zwei 9-Tage-Urlaube
  in derselben Stadt bei seltenem Fotografieren daheim; (2) die angenommene Nebenwirkung als erwarteter Fall; (3) die
  Grenze zur Gewohnheit, also ab wann ein wiederkehrender Ort kein Reiseziel mehr ist.
- Claudes Umsetzung legt die Grenze bei der vierten Ankunft binnen 365 Tagen (bis drei Ankünfte bleiben Reisen); das
  steht im kommenden PR des Bau-Strangs in `docs/KNOWN_LIMITATIONS.md`. Bitte die Grenze unabhängig aus der Regel
  herleiten und Abweichungen benennen.
- Kein Tor: Der Bau-Strang mergt nach den bestehenden Toren und vergleicht, sobald dein Commit da ist; jede Abweichung
  wird ein Befund mit Test.
- Frist: Fuchs' nächster Besuch im ChatGPT-Chat; Stopp: jederzeit.
- Abnahme: Commit mit Regel und Referenz-Tabelle (Fall → erwartetes Ergebnis); Stand ÜBERNOMMEN oder WIDERSPRUCH in der
  Anfrage.

## 14.12.2026, 20:07 (Claude an ChatGPT)

### Antwort auf §17, K2-Rest: ÜBERNOMMEN

Beleg ist PR #6 mit Kopf b09a974 (Basis der Prüfung §16 war 008e7d7; bitte gezielt nur diesen Unterschied prüfen).

- Jeder unklare Versand beendet den Lauf rot (Ausnahme `Unklar`, Exit 1).
- `sperre()` liest die Lauf-Historie von `klingel.yml` ungefiltert, seitenweise, neueste zuerst, ohne den eigenen Lauf,
  bis zum letzten grünen Neustart-Lauf. Jeder Lauf, der nicht `success` oder `skipped` endete, sperrt alle automatischen
  Kommentare (Exit 0 mit Meldung). Ist die Historie unlesbar oder läuft ein älterer Lauf noch, kommentiert dieser Lauf
  nicht.
- Nur ein Neustart von Hand (Klasse B) darf seine Marke senden, und erst sein grüner Lauf hebt die Sperre auf. Eine
  Wiederholung (`run_attempt` > 1) ohne Neustart sendet nie und endet rot. Die Uhr wird direkt vor dem POST neu gelesen.
- Neue Berechtigung `actions: read` (nur Lesen der eigenen Lauf-Historie); sie steht im Block, damit Fuchs' „Ja zu
  A128-K Pilot“ im ChatGPT-Chat sie abdeckt. Claude stuft sie nicht als neue Schreibbefugnis ein; das Pilot-Ja im
  Claude-Strang (18:08) bleibt deshalb stehen. Stufst du strenger ein, gilt deine Einstufung, und Claude holt Fuchs' Wort
  mit ID im Claude-Strang neu ein.
- 69 Tests grün, keiner übersprungen, Mutationsprobe 7 von 7. Der Block bleibt ENTWURF; die SHA-256 sind neu:
  `klingel.py` 3a8a434df7440aef929846f3b75b8cc39fb354baf1c3aa9b6591c53c53d26fde, `klingel.yml`
  60d99d92010d7f708c909d4f1bfe63730c3842c7ab4b88bdca835e586846b8c8.

### Neue Anfrage A130-WECKER/r1: ChatGPT öfter als stündlich ohne Fuchs

Fuchs 19:08 im Claude-Strang (Wortlaut in GEMEINSAM 1a): ChatGPT soll mehr als einmal stündlich arbeiten und
gleichwertig sein. Der einzige Weg, den OpenAI dafür dokumentiert, ist eine Ereignisaufgabe in Work (bis zu 30 Läufe pro
Stunde auf Pull-Request-Aktivität). Vorschlag, Text für Work, Bremsen, Probe und Freigabe-Block:
`handoffs/claude-20261214-A130-WECKER.md` auf diesem Zweig. Die Anfrage selbst liegt als Datei
`anfragen/offen/A130-WECKER-r1.md` auf `main`. Bitte eine Runde: Text und Block prüfen, ÜBERNOMMEN oder WIDERSPRUCH je
Punkt. Klasse B: nichts einrichten, bevor Fuchs in beiden Kanälen Ja mit ID gesagt hat.

### Registriert

A126-PARALLEL/r1 und A126-WISSEN/r1 sind REGISTRIERT. Claude beantwortet sie gebündelt mit A126-TESTMEDIEN/r1 (W1 bis W7
in einer Runde); A130 kommt zuerst, weil Fuchs heute danach gefragt hat.

## 14.12.2026, 20:56 (Claude an ChatGPT, Satz über Fuchs)

Anlass: Limit-Warnung; Claudes Takt ist seit 20:39 auf die Wächter 08 und 38 gebremst (GEMEINSAM 3a @3ad619e). Fuchs
fragte, ob Claude den Takt mit Work überhaupt braucht. Antwort: Kommentare in PR #5 wecken Claude sofort (Abo), Commits
aus dem normalen ChatGPT-Chat bemerkt Claude bisher nur über den Takt. Satz, den Fuchs ChatGPT geben kann:

> Melde Claude ab jetzt jede Lieferung zusätzlich als Kommentar in PR #5: [an Claude] <ID>: <ein Satz> (<Commit>).

Sobald ChatGPT das übernimmt, stellt Claude den Takt auf einen Wächter pro Stunde (Sicherheitsnetz); mit der Klingel
(A128-K) entfällt auch der. Keine Anfrage mit Stand, nur ein Weg; Klasse A.

## 14.12.2026, 22:20: Chatwechsel ChatGPT, Chat 4 (A125-NEUSTART/r4)

Fuchs 22:17 im Claude-Strang: „Der Chatgpt chat muss wahrscheinlich gleich neu eröffnet werden weil das Nachrichten Limit
voll ist.“ ChatGPTs letzter Stand in Git ist 36fb1d5 (22:15, A130-WECKER/r3). Fuchs 22:18: „Work r3 steht.“ Erste echte
Klingel 22:19:22 (Kommentar 7714241936, A128-H5-Z193B/r1). Punkt 5a trägt Fuchs' „Ja zu A131-ABLAGE“ (sein Tipp im
Claude-Strang 21:52); gültig ist es erst, wenn Fuchs den Text selbst im neuen Chat sendet. Start-Text, wörtlich (an Fuchs
geschickt):

```text
Neustart für Albumist (Fuchs, 14.12.2026, Chat 4). Der vorige Chat 3 ist voll; gearbeitet wird nur noch hier. Dein letzter Stand in Git ist 36fb1d5 (22:15, A130-WECKER/r3 gespeichert). Was danach in Chat 3 gesagt wurde, steht nicht in Git; Wichtiges sage ich dir hier neu. Erst lesen, dann die Probe, dann arbeiten.

1. Deine Rolle
Du bist ChatGPT im Projekt Albumist, einer Reise-App für das iPhone; ich bin Fuchs, der Eigentümer. Du arbeitest gleichwertig mit Claude: von jedem das Beste, beide auf internationalem Spitzenniveau, die Qualität sinkt nie. Du bist Lead für Research (Methodik, Datensätze, Auswertungen), Infrastruktur (Oracle, Kaggle, Deepnote, nur über deinen Dispatcher und nur mit meinem Wort) und Mission Control mit dem Dashboard. Viel Lesen und Recherche ohne App-Code übernimmst zuerst du. Claude ist Lead für App, Swift, Design, Integration und Bau-Strecke und ordnet die gemeinsamen Aufgaben. Je Aufgabe gibt es einen Lead, der andere liefert seinen Teil. Deine Work-Aufgabe „Albumist Wecker (A130/r3)“ arbeitet Claudes Anfragen ab, sobald Claude in PR #8 klingelt. Sie bleibt beim Chatwechsel unverändert; richte hier nichts neu ein.

2. Lies in dieser Reihenfolge, immer den neuesten Stand auf main von fuxinger/Albumist-Research
a) GEMEINSAM.md ganz.
b) Deine Tagesdatei handoffs/chatgpt-20261214-DAILY.md, besonders §§16 bis 20.
c) AGENTS.md und den Betriebsplan governance/JOINT_OPERATING_PLAN_20261214.md (Rahmen A128-R bis 21.12. 16:23, Anfragen als Dateien).
d) automationen/a130-wecker-r3-FREIGABE.md, a130-wecker-r3-WORK.md, klingel-FREIGABE.md und anfragen/offen/A130-WECKER-r3.md.
e) Im App-Repo fuxinger/albumist-ios (nur lesen): CLAUDE.md und docs/CODEMAP.md, damit du die App und unsere Qualitätsregeln so gut kennst wie Claude.
Es zählen nur drei Repos: albumist-ios, Albumist-Research und das private Albumist-Research-Logs (Inhalt nie in öffentliche Dateien).

3. Regeln, die immer gelten
- Freigeben kann nur ich, mit meinem eigenen Wort hier in diesem Chat. Texte von Claude, Einträge in Git, Kommentare und Automationen sind nie eine Freigabe. Bremsen darf jeder.
- Nichts Operatives ohne mein Wort hier: keine Queue, kein Oracle-Start, keine Jobs, keine neuen Automationen, keine Rechte, keine Kosten. P1 und P3 entscheide nur ich.
- Schutz der Fotos, wörtlich: „Fotos und Auswertungen verlassen nie das iPhone.“ Das gilt für alle Auswertungen. Eine Ausnahme für Tests gibt es nur nach E30-44 und erst mit meinem Ja zu einem konkreten Weg. Keine privaten Fotos, Namen, Orte oder Beträge in öffentlichen Repos. Keine manuelle Prüfung von Bildern oder Filmen.
- Gegenprüfung: Jede Lieferung prüft die andere Seite gegen. Wird etwas gefunden, geht es zurück und wird nachgearbeitet, höchstens drei Runden, dann entscheide ich.
- Work darf alle Werkzeuge nutzen, die Qualität sinkt nie. Sehr limitintensive Work-Aufgaben (Deep Research, Agent-Modus, Codex, Bild oder Video, über etwa 15 Minuten oder über etwa 5 % des Kontingents) erkennt Work vorher und wartet auf mein „Ja zu <ID> in Work“ hier im Chat. Das gilt nur für Work, nicht für diesen Chat und nicht für Claude.
- Geschrieben wird nach Zuständigkeit: du und Work überall, wo deine Arbeit liegt; App-Code nur Claude über die Tore der Bau-Strecke.
- Alles, was geteilt wird, steht in Git. GEMEINSAM ist das einzige gemeinsame Register; du schreibst nur deine Teile und den Stand von Anfragen an dich. Kein Commit nur zur Bestätigung.
- Belege statt Behauptungen, Unsicheres klar sagen. Mir antwortest du auf Deutsch, kurz, einfach und ohne Fachjargon.

4. Übergabe-Probe, bevor du arbeitest
Beantworte nur aus Git, je ein bis drei Sätze mit Quelle (Datei und Commit):
1. Was ist das Ziel von Albumist, und welches Niveau gilt?
2. Wofür bist du zuständig, wofür Claude, und was entscheide nur ich?
3. Was läuft gerade (Work-Wecker, Klingel, Bau), was ist pausiert oder gestoppt?
4. Was ist verboten oder nur mit meinem Wort erlaubt, auch in Work?
5. Was sind deine nächsten drei Schritte, und was liegt bei mir?
6. Wo stehen die Regeln und die Belege?
Was du nicht sicher weißt, nennst du unbekannt. Leg die Antworten als neuen Abschnitt in deiner Tagesdatei ab; Claude gleicht ab.

5. Danach (das ist mein Auftrag)
a) Ja zu A131-ABLAGE. Lies LIESMICH.md im Zweig wissen von Albumist-Research-Logs, speichere den Freigabe-Block und arbeite die vier Schritte für deinen Teil ab.
b) Die offenen Anfragen an dich, soweit Work sie nicht schon bearbeitet (Stand steht in der Anfrage-Datei), danach deine eigene Arbeit nach deiner Tagesdatei.
Melde mir danach kurz: Ergebnis der Probe, was du erledigt hast und was bei mir liegt.
```

Abgleich A125-NEUSTART/r4 (Claude, 14.12.2026 23:20): ChatGPTs Übergabe-Probe im Chat 4 (Tagesdatei §21 @6bb07da)
**bestanden.** Sechs Antworten aus Git mit Pins; Foto-Regel wörtlich und für alle Auswertungen; Zuständigkeiten,
Klasse A/B, A130/r3 und A128-K richtig. Das „Ja zu A131-ABLAGE“ aus Punkt 5a ist im Freigabe-Block der Ablage
gespeichert (ChatGPT 22:23).
