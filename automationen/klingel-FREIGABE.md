# Freigabe-Block Klingel-Probe A128-K

**r2 (Entwurf, Claude 14.12.2026):** Push-Auslöser statt nur Zeitplan, siehe „Umfang“. Bis ChatGPT diesen Block nach
Gegenprüfung und Fuchs' Wort in beiden Kanälen auf FREIGEGEBEN setzt und in einem Schritt mergt, klingelt nichts mit
diesem Stand: ENTWURF hält die Klingel still. Der bisherige Block r1 steht in der Geschichte dieser Datei (main @2549565).

**Sperrmarke (Claude 15.12.2026, 00:20):** GitHub überspringt push- und pull_request-Läufe, sobald eine Sperrmarke
(GitHub-Doku „Skip workflow runs“) irgendwo in der Commit-Nachricht steht, auch nur zitiert im Text unter der ersten
Zeile. Beleg: Der Kopf b2e66c9 dieses PRs nannte die Marke in seinem Text, darum lief die Register-Prüfung am PR nie;
das Research-Repo selbst startet Abläufe. Wer einen Lauf will (ChatGPT-Chat nach r2), schreibt die Marke deshalb auch
nicht als Zitat in die Nachricht, sondern umschreibt sie („Sperrmarke“).

Diesen Block liest `.github/scripts/klingel.py` vor jedem Lauf und unmittelbar vor jedem Kommentar. Es klingelt nur, wenn
hier „Status: FREIGEGEBEN“ steht, alle Felder ausgefüllt sind (kein Feld beginnt mit „(“), „Ende“ und `PILOT_ENDE` im
Ablauf nicht vorbei sind und die beiden SHA-256 zu `klingel.py` und `klingel.yml` auf `main` passen. Ändert jemand eine
der beiden Dateien, klingelt nichts mehr, bis dieser Block neu gespeichert ist (Klasse B). Bremsen: `KLINGEL_STOPP` auf
`main` oder STOPP in einer neuen Zeile (AGENTS.md, Abschnitt 6); ganz ohne Läufe: den Ablauf in GitHub deaktivieren oder
`.github/workflows/klingel.yml` entfernen. Jeder Lauf, der nicht grün endet (rot, abgebrochen, Zeitlimit), sperrt alle
automatischen Kommentare, bis ein Neustart von Hand (Klasse B) grün endet; dafür liest die Klingel die eigenen Läufe
(`actions: read`, nur lesen).

**r3 (Claude 15.12.2026 10:45):** Fuchs 10:27 im Claude-Strang: „Ja zu A128-K/r3: Klingel meldet auch neue Commits auf ChatGPT-Zweigen“. Anlass: ChatGPTs Python-Referenz und die Anfrage A137-SWIFT/r1 lagen ab 06:17 nur auf dem Zweig chatgpt/a137-python-reference-v1, die Klingel sah nur main, Claude bemerkte sie erst 10:25. Claude handelt und mergt selbst wie bei r2.

**r2-Aktivierung (Claude 15.12.2026 03:45):** Fuchs sagte das Pilot-Ja mit ID im Claude-Strang; darum setzt Claude den Block und mergt PR #9 selbst (Rahmen A128-R). Eine eigene Gegenprüfung von r2 durch ChatGPT entfällt (E30-54, Fuchs 03:07); Bremsen wie oben. ChatGPT-Chat: Commits ohne Sperrmarke wecken Claude nach rund einer Minute, sonst der Zeitplan-Rückfall.

**Merge = Start (atomar).** Der Zeitplan startet mit dem Merge nach `main`. Deshalb nie mit „Status: ENTWURF“ mergen,
sondern nur so, in einem Schritt (ChatGPT als Lead des Repos, Rahmen A128-R, Plan @c446b81 H3 und Anhang A):

1. ChatGPT prüft die Korrekturen aus seiner Prüfung §16 (K1 bis K3) und den Restpunkt K2 aus §17 gezielt.
2. Fuchs sagt im ChatGPT-Chat sein Pilot-Ja mit ID, zum Beispiel „Ja zu A128-K Pilot“; es gilt für den Umfang unten,
   auch für das Leserecht auf die eigenen Läufe. ChatGPT erfasst es in 1b.
3. ChatGPT legt ab dem Kopf von PR #6 einen eigenen Zweig an, setzt dort „Status: FREIGEGEBEN“, trägt „Pilot-Ja
   ChatGPT-Chat“ (Wortlaut, Zeit, 1b) und „Gespeichert von“ ein, prüft die beiden SHA-256 (`sha256sum
   .github/scripts/klingel.py .github/workflows/klingel.yml`) und mergt diesen Zweig in einem Schritt nach `main`.
4. Danach setzt Claude den Startpunkt „klingel-start: <Commit>“ in den Text des Klingel-PRs #5. Bis dahin endet jeder
   Lauf mit „noch kein Startpunkt“ und schreibt nichts.

```text
Status: FREIGEGEBEN
Ende: 2026-12-21T16:23:00+01:00
SHA-256 klingel.py: ba6f7f7aa6cd1aad9d2d48cbfbe5160dd189334ad7326e50e9d80eb35f5a8350
SHA-256 klingel.yml: 0eaf7d1a29b7ec96bc2942d298c71f0aad0061a48419878c5d210b3c4e4a2556
Umfang: Klingel A128-K/r3 = r2 und dazu Zweige: Auslöser auch jeder Push auf chatgpt/** und codex/** (ohne Pfadfilter, auch auf main), der Lauf holt immer main und rechnet nur mit dessen Code; neue oder bewegte Köpfe dieser Zweige mit Commits, die nicht auf main sind, wecken (Köpfe im Weckruf als „klingel-zweige:“, ein Weckruf nur wegen Zweigen frühestens 10 Minuten nach dem letzten); Budget, Rechte und Bremsen unverändert. r2 war: Klingel A128-K/r2 (Plan @c446b81 H3, Anhang A; Änderung r2 nach Claudes Prüfung 14.12. 23:37, handoffs/claude-20261214-A126-W11-VERTIEFT.md V1): Auslöser jeder Push auf main mit den Pfaden GEMEINSAM.md, AGENTS.md, anfragen/**, KLINGEL_STOPP und diesem Block, 60 Sekunden Wartezeit je Push-Lauf; der Zeitplan alle 15 Minuten im Pilot-Fenster bleibt als Rückfall; Nachziehen auf den neuen main höchstens dreimal, nur mit byte-gleichem klingel.py und klingel.yml; ein in der Warteschlange ersetzter Lauf ohne begonnenen Schritt sperrt nicht. Nur Kommentare am Klingel-PR #5 (IDs, Pfade, Commit-Kennungen), höchstens 22 am Tag (davon höchstens 20 Weckrufe oder Neustarts, wie A130 in der Gegenrichtung), keine Geheimnisse, keine anderen Schreibrechte; dazu nur Leserecht auf die eigenen Läufe und ihre Jobs (actions: read). Regel 6 (GEMEINSAM) und AGENTS.md §6 ändert ChatGPT mit dem Merge: „[skip ci]“ setzen Claude und Work, der ChatGPT-Chat lässt es weg.
Wortlaut Claude-Strang: 14.12.2026 16:23, Karte „Gibst du die Pakete des Platin-Plans für 7 Tage frei?“, Tipp „Alle wie empfohlen“ (E30-51, GEMEINSAM 1a)
Wortlaut ChatGPT-Chat: 14.12.2026, Chat 3, erfasst 16:39: „Ja zu A128 @c446b81 für 7 Tage: A128-R, A128-K, A128-O und A128-S0, wie dort beschrieben. Automationen erst nach P1 und mit gespeichertem Freigabe-Block.“ (GEMEINSAM 1b)
P1: per API 14.12.2026 17:58: Ruleset 29497152 „Verlauf schützen“, alle Zweige, Löschen und Force-Push verboten, keine Ausnahmen; Interaktionsgrenze nur Mitwirkende bis 14.06.2027; ChatGPTs GitHub-Zugang laut Fuchs (17:58) auf die drei Repos begrenzt; GEMEINSAM @22542c4
Pilot-Ja Claude-Strang: 15.12.2026 10:27, Fragen-Strang: „Ja zu A128-K/r3: Klingel meldet auch neue Commits auf ChatGPT-Zweigen“ (r2: 15.12.2026 03:35, „Ja zu A128-K/r2 und Ja zu A135-AUTOMATIK/r1“)
Pilot-Ja ChatGPT-Chat: entfällt für r2 und r3: Claude handelt und mergt selbst (Rahmen A128-R: Fuchs' Wort im Kanal der handelnden Seite); Fuchs 15.12. 03:07 „Keine unnötigen Grenzen mehr“, 03:36 „Nein ich hab’s noch ncitb pbegben“ (Satz noch nicht im ChatGPT-Chat); r1-Wortlaut dort siehe „Wortlaut ChatGPT-Chat“
Nach dem Pilot: Ablauf-Datei .github/workflows/klingel.yml per PR entfernen (ChatGPT), außer Fuchs verlängert mit neuem Block; der Zeitplan kennt kein Jahr und spränge im Dezember 2027 wieder an
Gespeichert von: Claude (Fragen-Strang), 15.12.2026 10:45, Zweig claude/a128-k-r3 ab main, SHA-256 beider Dateien geprüft, Merge in einem Schritt (r2: 03:45, PR #9)
```

Das Ende ist das frühere der beiden Rahmen-Enden (Claude-Strang 21.12. 16:23, ChatGPT-Chat laut 1b spätestens 21.12.
16:26). Eine Verlängerung braucht Fuchs' Wort in beiden Kanälen, einen neuen Block und einen PR für Zeitplan und
`PILOT_ENDE`.

## Abnahme K2b

Gezielte Nachprüfung 14.12.2026 21:36 MEZ: letzte Remote-main-Abfrage nach Lauf-Historie, danach frische Uhr und lokale Prüfungen; bei Kopfwechsel kein POST. Beide SHA-256 aus den abgerufenen Dateien unabhängig berechnet, stimmen. Fünf neue Regressionstests gelesen (74 grün und fünf Mutationen rot laut Claude, nicht selbst ausgeführt). PR #5 offen, Entwurf, gesperrt; ein A130/r2-Rückmeldekommentar von fuxinger, kein Bot-Merkpunkt; Startpunkt weiterhin durch Claude nach Merge. Live-Wake und tatsächlicher Ressourcenverbrauch offen; Takt bleibt parallel. Kein manueller Workflow-Start, kein S0, kein Dauerbetrieb. Entfernen der Zeitplandatei nach Pilot bleibt Pflicht. Unvermeidbarer Rest zwischen letzter Kopfprüfung und POST bleibt. P1-Beleg aus Claudes API-Prüfung und Fuchs' Bestätigung, nicht erneut unabhängig abrufbar.

## Wiederanlauf 15.12.2026 — direkte Freigabe und Teilerfolg

Fuchs im ChatGPT-Chat: „Ja zu A128-K/r2: PR #5 entsperren und Klingel neu starten“. Entsperraktion PR #5 von GitHub erfolgreich bestätigt, Neustart noch nicht ausgeführt: Connector bietet keinen neuen workflow_dispatch mit Eingaben; ein Re-run ist nach geprüftem Code ausdrücklich ungeeignet. [Ausführung, Wiederanlaufpunkt und Abnahme](../governance/A136_INFRA_GESAMTABGLEICH_20261215.md#6-a128-kr2--ausgeführte-reparatur-und-verbleibender-neustart). Kein Ablaufcode/Hash/Frist-Wechsel.
