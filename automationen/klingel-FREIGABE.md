# Freigabe-Block Klingel-Probe A128-K

Diesen Block liest `.github/scripts/klingel.py` vor jedem Lauf und unmittelbar vor jedem Kommentar. Es klingelt nur, wenn
hier „Status: FREIGEGEBEN“ steht, alle Felder ausgefüllt sind (kein Feld beginnt mit „(“), „Ende“ und `PILOT_ENDE` im
Ablauf nicht vorbei sind und die beiden SHA-256 zu `klingel.py` und `klingel.yml` auf `main` passen. Ändert jemand eine
der beiden Dateien, klingelt nichts mehr, bis dieser Block neu gespeichert ist (Klasse B). Bremsen: `KLINGEL_STOPP` auf
`main` oder STOPP in einer neuen Zeile (AGENTS.md, Abschnitt 6).

Speichern (ChatGPT als Lead des Repos, nach P1 und Fuchs' Pilot-Ja; Rahmen A128-R, Plan @c446b81 H3 und Anhang A):
Felder ausfüllen, die SHA-256 über die Dateien auf `main` bilden (`sha256sum .github/scripts/klingel.py
.github/workflows/klingel.yml`), „Status“ auf FREIGEGEBEN setzen, ein Commit „[skip ci] Klingel: Freigabe-Block
gespeichert“. Den Start setzt danach Claude: „klingel-start: <Commit>“ im Text des Klingel-PRs #5.

```text
Status: ENTWURF
Ende: 2026-12-21T16:23:00+01:00
SHA-256 klingel.py: (beim Speichern eintragen)
SHA-256 klingel.yml: (beim Speichern eintragen)
Umfang: Klingel-Probe A128-K nach Plan @c446b81 (H3, Anhang A): Zeitplan alle 15 Minuten, nur Kommentare am Klingel-PR #5 (IDs, Pfade, Commit-Kennungen), höchstens 12 am Tag, keine Geheimnisse, keine anderen Schreibrechte
Wortlaut Claude-Strang: 14.12.2026 16:23, Karte „Gibst du die Pakete des Platin-Plans für 7 Tage frei?“, Tipp „Alle wie empfohlen“ (E30-51, GEMEINSAM 1a)
Wortlaut ChatGPT-Chat: 14.12.2026, Chat 3, erfasst 16:39: „Ja zu A128 @c446b81 für 7 Tage: A128-R, A128-K, A128-O und A128-S0, wie dort beschrieben. Automationen erst nach P1 und mit gespeichertem Freigabe-Block.“ (GEMEINSAM 1b)
P1: (Nachweis eintragen: Ruleset-ID und Zeit der Prüfung per API, „nur Mitwirkende“, ChatGPT-Zugang begrenzt)
Pilot-Ja: (Fuchs' eigenes Wort zum Start der Probe mit ID A128-K, Kanal und Zeit)
Gespeichert von: (Seite und Zeit)
```

Das Ende ist das frühere der beiden Rahmen-Enden (Claude-Strang 21.12. 16:23, ChatGPT-Chat laut 1b spätestens 21.12.
16:26). Nach dem Ende: Ablauf per PR entfernen oder Fuchs verlängert (Plan §6, Schritt 6).
