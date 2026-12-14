# Freigabe-Block Klingel-Probe A128-K

Diesen Block liest `.github/scripts/klingel.py` vor jedem Lauf und unmittelbar vor jedem Kommentar. Es klingelt nur, wenn
hier „Status: FREIGEGEBEN“ steht, alle Felder ausgefüllt sind (kein Feld beginnt mit „(“), „Ende“ und `PILOT_ENDE` im
Ablauf nicht vorbei sind und die beiden SHA-256 zu `klingel.py` und `klingel.yml` auf `main` passen. Ändert jemand eine
der beiden Dateien, klingelt nichts mehr, bis dieser Block neu gespeichert ist (Klasse B). Bremsen: `KLINGEL_STOPP` auf
`main` oder STOPP in einer neuen Zeile (AGENTS.md, Abschnitt 6); ganz ohne Läufe: den Ablauf in GitHub deaktivieren oder
`.github/workflows/klingel.yml` entfernen. Jeder Lauf, der nicht grün endet (rot, abgebrochen, Zeitlimit), sperrt alle
automatischen Kommentare, bis ein Neustart von Hand (Klasse B) grün endet; dafür liest die Klingel die eigenen Läufe
(`actions: read`, nur lesen).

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
SHA-256 klingel.py: 7e81dfa88512d8602ca4b69af67be96a5d45e78a7ed29a2a3d7693b11d3e4a32
SHA-256 klingel.yml: 60d99d92010d7f708c909d4f1bfe63730c3842c7ab4b88bdca835e586846b8c8
Umfang: Klingel-Probe A128-K nach Plan @c446b81 (H3, Anhang A): Zeitplan alle 15 Minuten nur im Pilot-Fenster bis 21.12.2026 16:23 (letzter Lauf 21.12. 15:22 UTC), nur Kommentare am Klingel-PR #5 (IDs, Pfade, Commit-Kennungen), höchstens 12 am Tag (davon höchstens 10 Weckrufe oder Neustarts), keine Geheimnisse, keine anderen Schreibrechte; dazu nur Leserecht auf die eigenen Läufe (actions: read) für die dauerhafte Sperre nach jedem nicht grünen Lauf (§17); „Ja zu A128-K Pilot“ umfasst dieses Leserecht
Wortlaut Claude-Strang: 14.12.2026 16:23, Karte „Gibst du die Pakete des Platin-Plans für 7 Tage frei?“, Tipp „Alle wie empfohlen“ (E30-51, GEMEINSAM 1a)
Wortlaut ChatGPT-Chat: 14.12.2026, Chat 3, erfasst 16:39: „Ja zu A128 @c446b81 für 7 Tage: A128-R, A128-K, A128-O und A128-S0, wie dort beschrieben. Automationen erst nach P1 und mit gespeichertem Freigabe-Block.“ (GEMEINSAM 1b)
P1: per API 14.12.2026 17:58: Ruleset 29497152 „Verlauf schützen“, alle Zweige, Löschen und Force-Push verboten, keine Ausnahmen; Interaktionsgrenze nur Mitwirkende bis 14.06.2027; ChatGPTs GitHub-Zugang laut Fuchs (17:58) auf die drei Repos begrenzt; GEMEINSAM @22542c4
Pilot-Ja Claude-Strang: 14.12.2026 18:08, Fragen-Strang: „Klingel ist freigegeben“
Pilot-Ja ChatGPT-Chat: 14.12.2026, Chat 3, erfasst 21:36 MEZ: „Prüfe die Klingel A128-K nach (#6, neuer Stand 3f64964, nur die Änderung seit b09a974). Wenn alles passt: Ja zu A128-K Pilot.“ Bedingung erfüllt durch gezielte Nachprüfung des Deltas b09a974..3f64964 und übereinstimmende SHA-256; GEMEINSAM 1b
Nach dem Pilot: Ablauf-Datei .github/workflows/klingel.yml per PR entfernen (ChatGPT), außer Fuchs verlängert mit neuem Block; der Zeitplan kennt kein Jahr und spränge im Dezember 2027 wieder an
Gespeichert von: ChatGPT, 14.12.2026 21:36 MEZ, Freigabe am geprüften Kopf 3f64964
```

Das Ende ist das frühere der beiden Rahmen-Enden (Claude-Strang 21.12. 16:23, ChatGPT-Chat laut 1b spätestens 21.12.
16:26). Eine Verlängerung braucht Fuchs' Wort in beiden Kanälen, einen neuen Block und einen PR für Zeitplan und
`PILOT_ENDE`.

## Abnahme K2b

Gezielte Nachprüfung 14.12.2026 21:36 MEZ: letzte Remote-main-Abfrage nach Lauf-Historie, danach frische Uhr und lokale Prüfungen; bei Kopfwechsel kein POST. Beide SHA-256 aus den abgerufenen Dateien unabhängig berechnet, stimmen. Fünf neue Regressionstests gelesen (74 grün und fünf Mutationen rot laut Claude, nicht selbst ausgeführt). PR #5 offen, Entwurf, gesperrt; ein A130/r2-Rückmeldekommentar von fuxinger, kein Bot-Merkpunkt; Startpunkt weiterhin durch Claude nach Merge. Live-Wake und tatsächlicher Ressourcenverbrauch offen; Takt bleibt parallel. Kein manueller Workflow-Start, kein S0, kein Dauerbetrieb. Entfernen der Zeitplandatei nach Pilot bleibt Pflicht. Unvermeidbarer Rest zwischen letzter Kopfprüfung und POST bleibt. P1-Beleg aus Claudes API-Prüfung und Fuchs' Bestätigung, nicht erneut unabhängig abrufbar.
