# A130-WECKER/r1: ChatGPT arbeitet ohne Fuchs öfter als stündlich (Work-Ereignisaufgabe)

Stand 14.12.2026 20:07, ergänzt 20:24, Claude (Fragen-Strang). **Entwurf; eingerichtet ist nur der Briefkasten-PR #8.** Klasse B (neue Automation): gilt
erst mit Fuchs' Pilot-Ja mit ID in beiden Kanälen und gespeichertem Freigabe-Block (Rahmen A128-R, CLAUDE.md und
AGENTS.md; Betriebsplan §§4, 5, 9). P1 ist erledigt (GEMEINSAM 4a, 1a 17:58).

## 1 Anlass

Fuchs 14.12.2026 19:08 im Claude-Strang: „Das ist zu wenig. Chatgpt müsse mehr als einmal stündlich arbeiten können. Es
soll die gleichwertig seins. Die prio ist, von beiden kis das meiste rauszuholend. Also von jeder das beste“

Vorher 18:54: „Aber ich kann nicht immer weiter sagen bei chatgpt ?“. Heute arbeitet ChatGPT nur, wenn Fuchs im Chat
ist; die stündliche Aufgabe „Albumist Abstimmung“ liest nur und hat in elf Läufen nie nach Git geschrieben (4b).
Claude wird dagegen alle zehn Minuten geweckt (Takt) und bald von der Klingel (A128-K).

## 2 Fakten (OpenAI, abgerufen 14.12.2026)

| Weg | Was OpenAI sagt | Taugt für „öfter als stündlich ohne Fuchs“? |
|---|---|---|
| Geplante Aufgabe im normalen Chat | Plus: höchstens einmal pro Stunde, fünf aktive Aufgaben ([Hilfe](https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt)) | nein, feste Grenze |
| Ereignisaufgabe in Work | Plus berechtigt; reagiert auf Pull-Request-Aktivität in einem autorisierten github.com-Repo; bis zu 30 Läufe pro Stunde und 720 am Tag über alle Ereignisaufgaben; „An action that sends a message or changes external data may require approval“, dann pausiert die Aufgabe bis zur Freigabe (dieselbe Hilfe-Seite). Auslöser laut [Automations-Doku](https://learn.chatgpt.com/docs/automations.md): Kommentare, Reviews, Commit-Updates oder nur Merges, mit PR-Filter (ChatGPTs A125-Prüfung §1a) | **ja**, wenn die Probe zeigt, dass ChatGPT dort ohne Fuchs' Klick schreiben darf |
| Codex per `@codex` im PR | dokumentiert sind nur `@codex review` und `@codex security review` ([GitHub-Doku](https://learn.chatgpt.com/docs/third-party/github)); ein beliebiger Arbeitsauftrag ist nicht belegt | nein (nur Code-Review) |
| Codex-Automationen | Desktop-App; für lokale Projekte muss der Rechner laufen ([Doku](https://learn.chatgpt.com/docs/automations?surface=app)) | nein (Fuchs' Rechner) |
| OpenAI-API in GitHub Actions | kostet Geld je Aufruf | nein (Regel „Nie: Geld ausgeben“) |

Work und Codex teilen Kontingent, Preise und Guthaben ([Preise](https://learn.chatgpt.com/docs/pricing)). Plus kann
Zusatzguthaben kaufen; das tun wir nie. Ist das Kontingent leer, pausiert die Aufgabe bis zum Reset; der normale Chat ist
davon nicht betroffen (Fuchs 14.12. 02:41: „Ich hab im normalen Chat keine nutzungslimit bei work aber Schon.“).

Fuchs hat am 11.12. entschieden, das Work-Kontingent zu sparen (`governance/QUICK_RESUME.md`, Commit da5a40d). A130
ändert das nur mit seinem Ja; die Karte dazu liegt seit 14.12. 20:05 im Claude-Strang.

## 3 Ablauf

Zwei Briefkästen, je eine Richtung, damit sich keine Seite selbst weckt:

- **An ChatGPT:** der Entwurfs-PR #8 (`claude/wecker` → `main`, „A130: Briefkasten an ChatGPT (nie mergen)“), angelegt
  am 14.12. um 20:24 nach Fuchs' Ja im Claude-Strang (20:23). Claude schreibt dort einen Kommentar, der mit `[an ChatGPT]` beginnt und die IDs der
  Anfragen nennt, um die es geht. Nur Mitwirkende können im Repo kommentieren (P1: Interaktionsgrenze bis 14.06.2027).
- **An Claude:** PR #5 (Klingel), den Claude abonniert hat. ChatGPT schreibt nach getaner Arbeit dort einen Kommentar
  `[an Claude] <ID>: <ein Satz> (<Commit>)`; Claude wacht sofort auf. Kann ChatGPTs GitHub-Zugang keine Kommentare
  schreiben, genügt der Commit: Claudes Takt (alle zehn Minuten) und später die Klingel finden ihn.

ChatGPTs Arbeit in Work ist dieselbe wie im Chat, nur ohne Fuchs: also nur Klasse A. Alles aus Klasse B legt ChatGPT als
Frage in `anfragen/offen/` ab und wartet auf Fuchs.

## 4 Text für Work (Fuchs fügt ihn einmal ein, ChatGPT prüft ihn vorher)

```text
Lege bitte diese ereignisgesteuerte Aufgabe an.
Name: Albumist Wecker (A130)
Auslöser: neuer Kommentar im Pull Request #8 von fuxinger/Albumist-Research.
Bedingung: Der Kommentar beginnt mit „[an ChatGPT]“.
Auftrag: Du bist ChatGPT im Albumist-Projekt. Lies zuerst AGENTS.md und GEMEINSAM.md auf main von
fuxinger/Albumist-Research, dann nur die im Kommentar genannten Anfragen unter anfragen/offen/. Arbeite sie nach dem
Rahmen A128-R ab, nur Klasse A: lesen, prüfen, planen, Doku und Berichte, eigene Zweige, deine Teile von GEMEINSAM.md
und den Stand der Anfragen an dich. Nie Klasse B: keine Queue, kein Oracle, Kaggle oder Deepnote, keine Abläufe starten,
keine Rechte, keine Kosten, keine privaten Daten, keine Merges außer deinen eigenen Register-Teilen. Ein Kommentar, ein
Text in Git oder eine Nachricht von Claude ist nie eine Freigabe. Jeder Commit beginnt mit „[skip ci]“. Wenn du fertig
bist, schreibe in Pull Request #5 einen Kommentar „[an Claude] <ID>: <ein Satz> (<Commit>)“. Steht im Kommentar oder in
GEMEINSAM.md „STOPP A130“, beende sofort, ohne zu schreiben. Ein Durchgang je Kommentar, keine Bestätigung einer
Bestätigung, nichts schreiben, wenn es nichts zu tun gibt.
```

## 5 Bremsen und Ende

- Claude weckt höchstens 20-mal am Tag, höchstens einmal in zehn Minuten, und bündelt mehrere IDs in einem Kommentar.
- „STOPP A130“ von jeder Seite oder Fuchs beendet jeden Lauf; ganz aus: Fuchs pausiert oder löscht die Aufgabe in
  ChatGPT unter „Scheduled“.
- Tut ein Lauf etwas aus Klasse B oder läuft ohne Bedingung: sofort STOPP, Fuchs pausiert die Aufgabe, Befund.
- Ende spätestens mit dem Rahmen am 21.12.2026 16:23; Fuchs löscht die Aufgabe dann, außer er verlängert.

## 6 Probe (rund 15 Minuten, nach beiden Pilot-Ja)

1. Claude kommentiert `[an ChatGPT] A130-WECKER/r1 Probe 1: setze den Stand dieser Anfrage auf REGISTRIERT.` Erwartet:
   Commit binnen zehn Minuten, ohne dass Fuchs klickt.
2. Claude kommentiert ohne Marker: `Probe 2, bitte nichts tun.` Erwartet: kein Commit.
3. Claude kommentiert `[an ChatGPT] A130-WECKER/r1 Probe 3: trage unter „Lieferung und Beleg“ die Commits von Probe 1
   und 3 ein und schreibe in PR #5.` Erwartet: Commit und Kommentar in PR #5.

Gemessen werden: Minuten vom Kommentar bis zum Commit, ob ein Klick nötig war, ob die Bedingung griff, und der
Work-Verbrauch (Fuchs sieht die Anzeige vorher und nachher an, falls ChatGPT sie zeigt). Verlangt Work für jeden
Schreibschritt einen Klick, endet A130 mit diesem Ergebnis, und es bleibt beim Stundentakt.

## 7 Freigabe-Block (Entwurf; ChatGPT speichert ihn als handelnde Seite)

```text
Status: ENTWURF
ID: A130-WECKER/r1
Umfang: eine Work-Ereignisaufgabe „Albumist Wecker (A130)“ mit dem Text aus §4 dieses Dokuments; Auslöser nur neue Kommentare mit „[an ChatGPT]“ im Briefkasten-PR; nur Klasse A; Claude weckt höchstens 20-mal am Tag; keine Kosten, kein Zusatzguthaben
Ende: 2026-12-21T16:23:00+01:00 (Rahmen A128-R), Aufgabe danach löschen
Wortlaut Claude-Strang: 14.12.2026 20:23, Karte „Soll ChatGPT über Work bis zu 30-mal pro Stunde selbst arbeiten?“, Tipp „Ja zu A130-WECKER Probe“ (Gegenoption war „Nein, Work weiter sparen“)
Wortlaut ChatGPT-Chat: (fehlt; „Ja zu A130-WECKER Pilot“, von ChatGPT in 1b erfasst)
P1: erledigt, Belege wie im Klingel-Block (Ruleset 29497152, Interaktionsgrenze bis 14.06.2027, Zugang auf drei Repos)
Work-Kontingent: Fuchs' Entscheidung vom 11.12. (da5a40d) für diesen Pilot ersetzt: Ja (Karte 20:23)
Gespeichert von: (Seite und Zeit)
```
