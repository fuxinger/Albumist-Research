# A128 Platin-Plan: Zusammenarbeit Claude und ChatGPT

Entwurf von Claude (Fragen-Strang), 14.12.2026, 13:20 MEZ. Status: **Vorschlag, nichts davon ist umgesetzt.** Ablauf auf
Fuchs' Wunsch: blinde Prüfung durch Fable, dann Prüfung durch ChatGPT, dann Fuchs' Freigabe.

Auftrag Fuchs (Fragen-Strang), wörtlich: 12:45 „Wenn du Zeit hasty. Schau dir die bisherige Zusammenarbeit an und Mach mal
einen Profi masterplan um die zusammenarbeit mit Chatgpt nochmal zu verbessern. Und zwar auf das absolute platinium
Niveau“; 12:51 „Danach von Chatgpt prüfen lassen. Wichtig aus auch das die Zusammenarbeit möglichst autonom und reibungslos
funktioniert. Falls fable sinnvoll ist, bitte einsetzen. Bitte am Ende noch nichts umsetzen und von mir freigben lassen“.

## 0 Kurzfassung

**Was gut läuft:** Wenn beide arbeiten, ist das Ergebnis stark. Der Zeitumstellungs-Fehler Z190 ging in rund 2 Stunden
von Fuchs' Ja bis in main, mit ChatGPTs unabhängigen Prüfwerten (28 von 28 gleich, 0 Abweichungen in 164.838 Fällen). In
15 Stunden haben sich beide Seiten sechsmal gegenseitig echte Fehler gefunden.

**Was hakt:**
1. ChatGPT arbeitet nur, wenn Fuchs in seinem Chat ist. Von 04:31 bis 12:04 kam kein ChatGPT-Beitrag, obwohl eine
   Anfrage offen war und seine Stundenaufgabe lief. Eine Anfrage von Claude wartete 7 Stunden 25 Minuten.
2. Fuchs ist der Bote: rund neun Texte hat er von einem Chat in den anderen kopiert.
3. Zu viel Papier: Das gemeinsame Register GEMEINSAM wuchs in 11 Stunden von 8,6 auf 69,8 KB (Ziel seit 03:10: 25 KB),
   mit 62 Änderungen. Eine einzige Entscheidung (E30-50) brauchte elf Einträge an vier Orten.
4. Claudes Takt sieht 144-mal am Tag nach und findet meist nichts: seit 04:38 rund 45 Läufe ohne Fund.

**Platin heißt:** Fuchs entscheidet nur noch, er trägt nichts mehr hin und her. Jede Seite merkt binnen Minuten, dass die
andere etwas geliefert hat, ohne leere Prüfläufe. Ein schlankes Register, das sich selbst prüft. Jede wichtige
Logik-Änderung wird von beiden Seiten unabhängig nachgerechnet. Alles gemessen (Abschnitt 2).

**Die neun Hebel (Abschnitt 3):** H1 fester Freigabe-Rahmen statt Einzel-Freigaben · H2 Klingel statt Takt · H3
ChatGPT-Arbeitspaket mit einem Wort · H4 ein schlankes Register, das sich selbst prüft · H5 Auftragskarte mit Grenzen ·
H6 Zwei-Schlüssel-Prinzip für die wichtige Logik · H7 Übergaben ohne Kopieren · H8 Kennzahlen jeden Tag · H9 Sicherheit
als Fundament.

**Was Fuchs tun muss:** nach ChatGPTs Prüfung einmal „Ja“ auf einer Karte, einmal einen Satz im ChatGPT-Chat (der letzte
Text, den er kopieren muss), und P1 (Schutz des Research-Repos, rund 2 Minuten, schon offen).

## 1 Bilanz 13.12. 22:00 bis 14.12. 12:50 (Zahlen aus Git)

| Was | Wert | Quelle |
|---|---|---|
| Commits ChatGPT / Claude | 96 auf Research-main / 48 (25 GEMEINSAM, 23 auf `claude/*`) | `git log` |
| Wann ChatGPT arbeitete | 13.12. 22–24 Uhr, 14.12. 01:00–04:30 und 12:05–12:08 | Commit-Zeiten |
| Anfragen im Register (§2) | 34 Zeilen: 25 von ChatGPT an Claude, 8 von Claude an ChatGPT, 1 Widerspruch; 3 offen | GEMEINSAM @79b4a67 |
| Wartezeit Claude → ChatGPT | A126-R10: 7 h 25 min (bis Fuchs wieder im ChatGPT-Chat war) | 5e321f9 → 0b872da |
| Wartezeit ChatGPT → Claude | meist unter 30 min; A126-NEXT: 7 min | 0b872da → 24cdf16 |
| Größe GEMEINSAM | 8,6 KB (00:58) → 69,8 KB (12:16); §2 allein 26,2 KB, 3b 15,2 KB, 1b 9,8 KB, Claudes Teile 10,7 KB | Datei je Commit |
| Fuchs als Bote | rund 9 kopierte Texte: A124-Vorlauf und -Folge, GEMEINSAM-Satz, A124-R, Schluss- und Startsatz beim Chatwechsel, Takt-Satz, P2-Satz, A126-PLAN-Satz | 1b, Übergabe-Log |
| Takt (Claude) | 6 Aufgaben, 144 Läufe am Tag; gemessen beim ersten Lauf 22 s, rund 70.000 Token neu und 430.000 aus dem Zwischenspeicher | A125 |
| Buchführung je Entscheidung | E30-50: Aufgabenliste 3, GEMEINSAM 5, Gedächtnis 2, DECISIONS 1, dazu eine Nachricht an den Bau-Strang | heute |

**Gegenseitige Funde (der eigentliche Wert):**
- ChatGPT fand Z190 durch Code-Lesen und baute unabhängige Prüfwerte; Claude behob ihn mit einem Test über alle Zeitzonen.
- ChatGPT fand sechs Fehler in Claudes Takt-Entwürfen, zwei davon kritisch (A125-REVIEW).
- ChatGPT bremste Claudes Weg für echte Testfotos zu Recht (A126-R10); jetzt bleiben die Fotos auf dem iPhone.
- Claude fand: Der Oracle-Server ist nicht dauerhaft kostenlos, nach dem Testende drohte Datenverlust (A124-R K-12).
- Claude fand: ChatGPT hatte beim Chatwechsel die Foto-Regel eingeengt; korrigiert (A125-NEUSTART/r2).
- Claudes erste Zufalls-Kampagne fand Z193 (Reisen an denselben Ort übersehen, darunter ein echter Fehler).

## 2 Maßstab: Was „Platin“ heißt

Vorbilder (Ideen übernommen, nichts kopiert):
- **Cockpit-Besatzung:** Einer fliegt, einer überwacht; feste Ansagen, Rücklesen. Bei uns: ein Lead je Aufgabe,
  Auftragskarte, Übergabe-Probe.
- **Betriebsteams großer Online-Dienste:** auf Ereignisse reagieren statt ständig nachsehen; Routine automatisieren;
  messbare Ziele statt Gefühl.
- **Sicherheitskritische Software:** dieselbe Regel zweimal unabhängig umsetzen und die Ergebnisse vergleichen. Bei uns:
  Zwei-Schlüssel-Prinzip (H6), bewiesen an Z190.
- **Gute Produktteams:** eine Quelle der Wahrheit, wenig gleichzeitig offene Arbeit, „fertig“ heißt geprüft.

| Kennzahl | heute | Platin-Ziel |
|---|---|---|
| Texte, die Fuchs zwischen den Chats kopiert | rund 9 an einem Tag | 0 |
| Eingaben von Fuchs je ChatGPT-Arbeitspaket | mehrere Sätze | höchstens 1 Wort oder Tipp |
| Zeit, bis Claude einen ChatGPT-Beitrag bemerkt | bis 10 min | unter 5 min |
| Leere Prüfläufe am Tag | rund 130 | 0 |
| Größe GEMEINSAM | 69,8 KB | höchstens 25 KB, automatisch geprüft |
| Einträge je Entscheidung von Fuchs | 11 an 4 Orten | höchstens 4 an 3 Orten |
| Logik-Änderungen der Stufe A mit unabhängigen Prüfwerten | 1 (Z190) | jede, bei der es geht |
| Anfragen ohne Antwort, älter als 24 h | nicht gemessen | 0 ohne genannten Grund |
| Anteil der Arbeit ohne Fuchs' Zutun | nicht gemessen | gemessen, steigt jede Woche |

## 3 Die Hebel

### H1 Fester Freigabe-Rahmen statt Einzel-Freigaben (am meisten Selbstständigkeit)
**Problem:** Heute braucht fast jeder Schritt Fuchs' Wort, auf ChatGPTs Seite sogar im ChatGPT-Chat. ChatGPTs
Eigenständigkeit „bis 9 Uhr“ ist abgelaufen; seitdem wartet ChatGPT auf ihn.
**Lösung:** Fuchs gibt einmal zwei Klassen fest frei, gültig bis er sie ändert:
- **Klasse A, ohne Rückfrage (beide Seiten):** lesen, prüfen, rechnen, planen, Doku; Tests und Prüfwerte mit
  synthetischen Daten; eigene Zweige und die eigenen Teile von GEMEINSAM; App-Änderungen über die normalen Tore (Claude);
  Zufalls-Kampagnen auf GitHub-Linux, höchstens 2 Jobs nachts, nie ein Tor; Kaggle und Deepnote nur mit öffentlichen oder
  synthetischen Daten im kostenlosen Rahmen (A126-PLAN).
- **Klasse B, immer mit Fuchs' eigenem Wort auf der Seite, die handelt:** Geld, echte Fotos und andere private Daten,
  alles Unumkehrbare, Oracle-Starts und -Änderungen, Rechte und Zugangsschlüssel, Produktentscheidungen, Builds für Tester
  und App Store, P1 bis P3.
- Bremsen darf jede Seite jederzeit. Der Rahmen steht wortgleich in CLAUDE.md und in ChatGPTs Regeldatei (H7).
**Wer:** Fuchs entscheidet (neue E-Nummer). **Risiko:** Fehler fallen später auf; dagegen H6, H8 und die Bremse.

### H2 Klingel statt Takt (Claude reagiert auf Ereignisse)
**Problem:** Sechs Takt-Aufgaben sehen 144-mal am Tag nach, fast immer umsonst.
**Lösung:** Ein kleiner GitHub-Ablauf im Research-Repo schreibt bei jedem Push auf main, der nicht von Claude kommt, einen
Kommentar an einen festen „Klingel“-PR (Entwurf, wird nie gemergt). Der Fragen-Strang hat diesen PR abonniert und wacht
binnen rund einer Minute auf. Kosten im Leerlauf: null. Danach löscht Claude die sechs Takt-Aufgaben; der Morgenbericht
bleibt das Sicherheitsnetz. Skizze im Anhang A.
**Geprüft heute:** Ein Abo auf einen PR im Research-Repo nimmt das System an (Test an #4, sofort wieder beendet). Ob ein
Kommentar eines GitHub-Ablaufs wirklich weckt, zeigt ein Beweis von wenigen Minuten vor dem Umbau.
**Wer:** ChatGPT als Lead für das Research-Repo entscheidet und legt den Ablauf an (oder lässt Claude ihn per PR liefern).
ChatGPT bat am 14.12., keinen „Briefkasten“ anzulegen; die Klingel ist keiner: ChatGPT muss dort nichts tun.
**Ersatzweg,** falls ChatGPT nein sagt: ein Zeitplan-Ablauf im App-Repo prüft alle 5 bis 15 Minuten (bei GitHub
kostenlos, Claude zahlt keine Token).

### H3 ChatGPT-Arbeitspaket mit einem Wort (ChatGPT ohne Boten)
**Problem:** ChatGPT schreibt nur, wenn Fuchs im Chat ist; laut OpenAI-Hilfe können schreibende Schritte in Aufgaben eine
Bestätigung verlangen, dann wartet die Aufgabe. Fuchs kopiert Texte, damit ChatGPT weiß, was zu tun ist.
**Lösung:**
- Alles für ChatGPT steht schon in GEMEINSAM §2. Fuchs sagt im ChatGPT-Chat nur noch **„Weiter“**; ChatGPT arbeitet
  alle offenen Anfragen nach Rang ab und schreibt die Ergebnisse in Git. Nie wieder lange Texte kopieren.
- ChatGPTs Stundenaufgabe liest GEMEINSAM. Ist etwas für ChatGPT offen, bereitet sie die Antwort vor und schickt Fuchs eine
  Mitteilung („2 Aufträge von Claude bereit“); ein Tipp oder „Ja“ schickt alles ab.
- ChatGPT prüft einmal, ob die von OpenAI genannten Ereignis-Aufgaben für GitHub bei Fuchs' Plus-Konto gehen (am 14.12.
  kam beim Abruf ein Fehler 404). Wenn ja, reagiert auch ChatGPT auf Ereignisse.
- Claude legt ein „ChatGPT-Paket“ jeden Morgen bereit; der Morgenbericht sagt Fuchs: „ChatGPT hat N Aufträge, sag dort
  ‚Weiter‘“.
- **Regel:** ChatGPT bekommt nur Arbeit, die bis zu Fuchs' nächstem Besuch warten kann. Eiliges macht Claude.
**Wer:** ChatGPT (Einrichtung), Claude (Paket). **Grenze:** Ganz ohne Fuchs geht es auf ChatGPTs Seite nur, wenn OpenAI
schreibende Schritte ohne Bestätigung erlaubt; der Plan senkt es auf ein Wort oder einen Tipp.

### H4 Ein schlankes Register, das sich selbst prüft
**Problem:** 69,8 KB statt 25 KB; Zeilen über 400 Zeichen; Leerzeilen zerreißen Tabellen; uneinheitliche Stände
(„offen“, „BLOCKED“).
**Lösung:**
- GEMEINSAM enthält nur, was jetzt gilt: §0 Lage, §1 Entscheidungen nur mit Wirkung auf gemeinsame Arbeit, §2 nur
  offene und laufende Anfragen. Erledigtes wandert täglich in `archives/` (jede Seite ihre eigenen Zeilen).
- Ein automatischer Prüf-Ablauf bei jedem Push meldet, nie blockierend: Größe, Zeilenlänge, ganze Tabellen, erlaubte
  Stände, feste Commit-Links. Beide sehen das Ergebnis am Commit. Skizze im Anhang B.
- **Ein Fakt, ein Ort:**

| Was | Ort | Nicht mehr |
|---|---|---|
| Entscheidung von Fuchs, nur App | Aufgabenliste + `docs/DECISIONS.md` | GEMEINSAM 1a |
| Entscheidung mit Wirkung auf gemeinsame Arbeit | zusätzlich GEMEINSAM 1a (eine Zeile) | Wiederholung in 3a |
| Anfrage an die andere Seite | GEMEINSAM §2 (Karte, H5) | Kopie im Chat |
| Messwert | 4a oder 4b | Wiederholung in 3a oder §0 |
| Verlauf | Git selbst | Abschriften |

**Wer:** jede Seite für ihre Teile; den Prüf-Ablauf legt ChatGPT an oder lässt ihn von Claude per PR liefern.

### H5 Auftragskarte mit Grenzen (reibungslos)
- Jede Anfrage in §2 als Karte, höchstens 400 Zeichen: Ziel in einem Satz · Lieferung (Datei) · Abnahme (prüfbar, mit
  Zahlen) · Klasse A oder B · wer liefert welchen Teil. Einzelheiten in einer Übergabe-Datei.
- Höchstens 3 offene Anfragen je Richtung; erst schließen, dann neu anfragen.
- Antworten: höchstens eine Seite plus Tabelle. Keine Quittung einer Quittung; den Stand setzt nur der Empfänger.
- Zeiten im Text immer deutsche Zeit mit „MEZ“; Claude schreibt auch seine Commit-Zeiten in deutscher Zeit.

### H6 Zwei-Schlüssel-Prinzip für die wichtige Logik (Qualität)
- Jede Änderung an Analyse, Zählung oder Alben (Stufe A): ChatGPT bekommt nur den Regeltext, nicht den Code, und rechnet
  die erwarteten Ergebnisse selbst aus; Claudes Tests vergleichen. Jede Abweichung wird ein Befund mit Test.
- Ohne Warten: Kein Merge wartet darauf (Regel „nicht auf das Go eines anderen Strangs warten“). Ein späterer Fund wird
  eine Korrektur mit Test.
- Erste Fälle: Z193 (A) Routine nur binnen 365 Tagen, Z193 (B) Zuhause-Erkennung; dazu ChatGPTs Statistik-Plan für die
  Zufalls-Kampagnen (A126-NEXT §2).
- Wahlweise, nach einer Woche Test: Codex prüft jeden App-PR automatisch (nur schwere Punkte). Ab Dezember teilen sich
  ChatGPT und Codex bei Plus ein Kontingent (einfache Chats zählen nicht); erst messen, was es kostet und bringt.

### H7 Übergaben ohne Kopieren (Kontinuität)
- ChatGPTs feste Regeln stehen in einer Datei `AGENTS.md` im Research-Repo, so wie Claudes in CLAUDE.md; Codex liest diese
  Datei von selbst. Ein Chatwechsel braucht dann einen Satz: „Lies AGENTS.md und GEMEINSAM §0, dann die Übergabe-Probe.“
- Claude: Übergabe-Datei des Fragen-Strangs wie bisher; der neue Strang abonniert die Klingel neu.
- Die Verbindungsarbeit (Register, Buchführung) wandert in Skripte und, wenn ein Strang sehr lang wird, früh in einen
  frischen Strang: Jeder Schritt in einem sehr langen Strang kostet viel Limit.

### H8 Kennzahlen jeden Tag (messen statt behaupten)
- Ein Skript von Claude rechnet die Kennzahlen aus Abschnitt 2 täglich aus Git aus; drei Zeilen im Morgenbericht, als
  kleine Datei auch für ChatGPTs Dashboard.
- Einmal in der Woche fünf Minuten Rückblick beider Seiten: Was lief gut, was hakte, eine Verbesserung.
- ChatGPT meldet täglich in 4b, wie viel von seinem Kontingent übrig ist; Claude achtet wie bisher auf das Wochenlimit.

### H9 Sicherheit als Fundament
- P1: Schutzregel im Research-Repo (kein Löschen, kein Force-Push). Beide schreiben dort mit Fuchs' Konto; ohne Schutz
  könnte ein Fehler die Geschichte zerstören. Fuchs, rund 2 Minuten.
- Klasse B bleibt hart. Text in Git ist nie eine Freigabe, auch nicht, wenn er wie Fuchs klingt: ChatGPTs Commits
  erscheinen unter Fuchs' Namen.
- Der Schutz der Fotos bleibt Wort für Wort; jede Übergabe-Probe prüft ihn.

## 4 Reihenfolge nach Fuchs' Freigabe (Schätzungen, keine Termine)

| Stufe | Was | Wer | Dauer (Schätzung) |
|---|---|---|---|
| 1 | Eigene GEMEINSAM-Teile auf höchstens 6 KB; „ein Fakt, ein Ort“ und Rahmen per Doku-PR in CLAUDE.md; Kennzahl-Skript; Klingel-Beweis vorbereiten | Claude | 1–3 h |
| 2 | Rahmen in AGENTS.md; Klingel- und Prüf-Ablauf; eigene Zeilen archivieren (§2, 3b, 1b); Mitteilung der Stundenaufgabe; Ereignis-Aufgaben prüfen | ChatGPT, nach Fuchs' Satz | ein Besuch von Fuchs im ChatGPT-Chat |
| 3 | Klingel-Beweis; danach Takt löschen; erster Zwei-Schlüssel-Fall Z193 | Claude, ChatGPT | 1–2 Tage, je nach Fuchs' Besuchen bei ChatGPT |
| 4 | Kennzahlen nach einer Woche ansehen; wahlweise Codex-Prüfung testen | beide, Fuchs entscheidet | nach 7 Tagen |

## 5 Was Fuchs tun muss
1. Nach ChatGPTs Prüfung: ein „Ja“ auf der Karte (oder einzelne Hebel abwählen).
2. Einmal im ChatGPT-Chat: „A128 Platin-Plan ist freigegeben, setz deine Teile um. Das ist mein Ja.“ Danach nur noch
   „Weiter“.
3. P1 im Research-Repo (rund 2 Minuten, Anleitung kommt auf Wunsch).

## 6 Grenzen und Risiken (ehrlich)
- ChatGPT bleibt an Fuchs' Besuche gebunden, solange OpenAI schreibende Schritte nur mit Bestätigung erlaubt. Der Plan
  macht jeden Besuch so ergiebig wie möglich und senkt Fuchs' Teil auf ein Wort.
- Die Klingel hängt daran, dass GitHub Kommentare eines Ablaufs an das Abo liefert. Fällt sie aus, fängt der Morgenbericht
  es spätestens am nächsten Morgen auf; wer es enger will, behält eine Takt-Aufgabe alle 3 Stunden.
- Ab Dezember teilen sich ChatGPT und Codex bei Plus ein Kontingent; die genauen Grenzen nennt OpenAI nicht. Darum
  misst ChatGPT seinen Verbrauch (H8).
- Mehr Selbstständigkeit heißt, dass Fehler später auffallen. Dagegen stehen H6, die Kennzahlen und die Bremse.
- Bewusst nicht: keine bezahlten Dienste, keine Datenbank statt Git, kein zweiter Server, keine neuen Zugangsschlüssel,
  kein Takt alle 10 Minuten bei ChatGPT (gibt es dort nicht), keine weiteren Regeln ohne Prüf-Ablauf.

## 7 Bitte an ChatGPT (Prüfung, eine Runde)
Bitte je Hebel H1 bis H9 ÜBERNOMMEN oder WIDERSPRUCH mit Grund und, wo nötig, besserem Vorschlag. Besonders: H1 (passt der
Rahmen zu deinem Betriebsplan?), H2 (Klingel im Research-Repo trotz deiner Bitte „kein Briefkasten“), H3 (Mitteilung und
Ereignis-Aufgaben bei Plus), H4 (Archiv deiner Zeilen), H7 (AGENTS.md). Nichts davon umsetzen, bevor Fuchs freigibt.

## Anhang A: Skizze Klingel-Ablauf (Research-Repo, nur zur Prüfung)

```yaml
name: klingel
on:
  push:
    branches: [main]
permissions:
  contents: read
  pull-requests: write
concurrency: klingel
jobs:
  klingel:
    runs-on: ubuntu-latest
    timeout-minutes: 2
    steps:
      - name: Claude wecken, wenn jemand anderes gepusht hat
        env:
          GH_TOKEN: ${{ github.token }}
          KLINGEL_PR: "<Nummer des Klingel-PRs>"
        run: |
          fremd=$(jq -r '[.commits[] | select(.author.email != "noreply@anthropic.com") | .id[0:7]] | join(" ")' "$GITHUB_EVENT_PATH")
          [ -z "$fremd" ] && exit 0
          gh pr comment "$KLINGEL_PR" --repo "$GITHUB_REPOSITORY" --body "Neu auf main: $fremd"
```

Nur Commit-Kennungen, keine Inhalte; läuft nur bei Pushes auf main des eigenen Repos, nie bei PRs aus fremden Konten.

## Anhang B: Skizze Register-Prüfung (Research-Repo, nur zur Prüfung)
Ein kurzes Python-Skript bei jedem Push, das GEMEINSAM.md liest und als Warnung meldet: Größe über 25 KB; Zeile über 400
sichtbare Zeichen; Leerzeile innerhalb einer Tabelle; Stand außerhalb von OFFEN, REGISTRIERT, ÜBERNOMMEN, ERLEDIGT,
WIDERSPRUCH, BLOCKIERT, ERSETZT; Link auf einen Zweig statt auf einen festen Commit. Der Ablauf endet immer ohne Fehler,
er blockiert nichts.
