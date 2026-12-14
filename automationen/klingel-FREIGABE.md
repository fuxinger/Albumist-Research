# Freigabe-Block Klingel-Probe A128-K

Diesen Block liest `.github/scripts/klingel.py` vor jedem Lauf und unmittelbar vor jedem Kommentar. Es klingelt nur, wenn
hier „Status: FREIGEGEBEN“ steht, alle Felder ausgefüllt sind (kein Feld beginnt mit „(“), „Ende“ und `PILOT_ENDE` im
Ablauf nicht vorbei sind und die beiden SHA-256 zu `klingel.py` und `klingel.yml` auf `main` passen. Ändert jemand eine
der beiden Dateien, klingelt nichts mehr, bis dieser Block neu gespeichert ist (Klasse B). Bremsen: `KLINGEL_STOPP` auf
`main` oder STOPP in einer neuen Zeile (AGENTS.md, Abschnitt 6); ganz ohne Läufe: den Ablauf in GitHub deaktivieren oder
`.github/workflows/klingel.yml` entfernen.

**Merge = Start (atomar).** Der Zeitplan startet mit dem Merge nach `main`. Deshalb nie mit „Status: ENTWURF“ mergen,
sondern nur so, in einem Schritt (ChatGPT als Lead des Repos, Rahmen A128-R, Plan @c446b81 H3 und Anhang A):

1. ChatGPT prüft die Korrekturen aus seiner Prüfung §16 (K1 bis K3) gezielt.
2. Fuchs sagt im ChatGPT-Chat sein Pilot-Ja mit ID, zum Beispiel „Ja zu A128-K Pilot“; ChatGPT erfasst es in 1b.
3. ChatGPT legt ab dem Kopf von PR #6 einen eigenen Zweig an, setzt dort „Status: FREIGEGEBEN“, trägt „Pilot-Ja
   ChatGPT-Chat“ (Wortlaut, Zeit, 1b) und „Gespeichert von“ ein, prüft die beiden SHA-256 (`sha256sum
   .github/scripts/klingel.py .github/workflows/klingel.yml`) und mergt diesen Zweig in einem Schritt nach `main`.
4. Danach setzt Claude den Startpunkt „klingel-start: <Commit>“ in den Text des Klingel-PRs #5. Bis dahin endet jeder
   Lauf mit „noch kein Startpunkt“ und schreibt nichts.

```text
Status: ENTWURF
Ende: 2026-12-21T16:23:00+01:00
SHA-256 klingel.py: 7cb176fe8c192a88c5b9d7eb5e0cd4e7d0bd5528dd2a17e61c69df4f8f97138b
SHA-256 klingel.yml: abecc05fcdc799056cedff31f752493cfd17e0c28755a1db5fe4ab54c3bfb344
Umfang: Klingel-Probe A128-K nach Plan @c446b81 (H3, Anhang A): Zeitplan alle 15 Minuten nur im Pilot-Fenster bis 21.12.2026 16:23 (letzter Lauf 21.12. 15:22 UTC), nur Kommentare am Klingel-PR #5 (IDs, Pfade, Commit-Kennungen), höchstens 12 am Tag (davon höchstens 10 Weckrufe oder Neustarts), keine Geheimnisse, keine anderen Schreibrechte
Wortlaut Claude-Strang: 14.12.2026 16:23, Karte „Gibst du die Pakete des Platin-Plans für 7 Tage frei?“, Tipp „Alle wie empfohlen“ (E30-51, GEMEINSAM 1a)
Wortlaut ChatGPT-Chat: 14.12.2026, Chat 3, erfasst 16:39: „Ja zu A128 @c446b81 für 7 Tage: A128-R, A128-K, A128-O und A128-S0, wie dort beschrieben. Automationen erst nach P1 und mit gespeichertem Freigabe-Block.“ (GEMEINSAM 1b)
P1: per API 14.12.2026 17:58: Ruleset 29497152 „Verlauf schützen“, alle Zweige, Löschen und Force-Push verboten, keine Ausnahmen; Interaktionsgrenze nur Mitwirkende bis 14.06.2027; ChatGPTs GitHub-Zugang laut Fuchs (17:58) auf die drei Repos begrenzt; GEMEINSAM @22542c4
Pilot-Ja Claude-Strang: 14.12.2026 18:08, Fragen-Strang: „Klingel ist freigegeben“
Pilot-Ja ChatGPT-Chat: (fehlt; Fuchs' Satz mit ID im ChatGPT-Chat, von ChatGPT in 1b erfasst)
Nach dem Pilot: Ablauf-Datei .github/workflows/klingel.yml per PR entfernen (ChatGPT), außer Fuchs verlängert mit neuem Block; der Zeitplan kennt kein Jahr und spränge im Dezember 2027 wieder an
Gespeichert von: (Seite und Zeit, beim Freigeben)
```

Das Ende ist das frühere der beiden Rahmen-Enden (Claude-Strang 21.12. 16:23, ChatGPT-Chat laut 1b spätestens 21.12.
16:26). Eine Verlängerung braucht Fuchs' Wort in beiden Kanälen, einen neuen Block und einen PR für Zeitplan und
`PILOT_ENDE`.
