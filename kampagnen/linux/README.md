# App-Testkampagnen auf GitHub-Linux (A137-VERBUND/r1)

Freigabe: Fuchs 15.12.2026, ChatGPT-Chat 05:07 (@4103826) und Claude-Strang 05:11/05:15, gilt bis 06.01.2027, 23:59 Uhr.
Lead: Claude (Fragen-Strang). Externe Läufe erst nach der A136-Probe (Bedingung der Anfrage).

**Was:** `RandomLibraryTests` der App (sieben Regeln über Zufallsmediatheken: nur echte Fotos, Reisen ohne geteilte
Fotos, jede Reise gefunden, zweite Analyse gleich, Treffer nur auf bestehende Alben, Anwenden fasst kein Foto an,
Rückgängig stellt die Alben wieder her) für neue Seeds auf `ubuntu-24.04` (x64) und `ubuntu-24.04-arm`.
Nur künstliche Daten, öffentliche Logs mit Seeds, Zahlen und Fehlertexten. Nie ein Tor.

**Wie:** Ablauf `.github/workflows/kampagne-linux.yml` (Start von Hand), Job-Schritte in
`.github/actions/kampagne-lauf/action.yml`, Logik und Einstufung in `.github/scripts/kampagne_linux.py` (Tests:
`.github/scripts/tests/test_kampagne_linux.py`, mit echten Swift-6.4.3-Ausgaben grün und rot).
Der Test-Patch `k2-erster-seed.patch` (SHA-256 `d8a1852763a78533406a26c8b5971f1892ba02b864c43f18130cf443a4b93f2e`,
vom Bau-Strang für A133 gebaut, @3042f24) gibt `RandomLibraryTests` den Schalter `ALBUMIST_STRESS_FIRST_SEED`; er wird
nur im Lauf angewendet, nie committet.

**Einstufung (ChatGPT-Gegenprüfung F1, @0b30249):** Jeder rote Seed wird auf der anderen Architektur nachgerechnet.
Rot auf beiden = „bestätigt“, nur auf einer = „nur x64“ oder „nur arm“ (Architektur-Befund, nie verworfen), keine
verwertbare Gegenprobe = „unbestätigt“. Hänger und Abstürze sind App-Befunde; Rechnerfehler (Bau, Maschine, kein
Ergebnis) sind getrennt und sagen nichts über die App. Die fünf Regressions-Seeds laufen in jedem Block mit und zählen je
Architektur einmal. Ein Fund geht an den Bau-Strang (Befunde-Liste), der ihn mit dem kleinsten Test nachstellt.

**Seeds:** GitHub-Linux ab 100.001, nie überlappend; Oracle rechnet K2 ab 2.001 (bis ~32.000), der A136-Pilot 2.001 bis
2.300.

## Läufe

| Datum | Lauf | App-Commit | Seeds | Jobs | Ergebnis |
|---|---|---|---|---|---|

Lokaler Beleg vor dem ersten Lauf (Claude-Container, x86_64, 4 Kerne, Swift 6.4.3, App c923e8e + Patch, Breite 4):
Seeds 100.001 bis 101.000 grün, 1.005 Fälle in 276,6 s (0,28 s je Seed); künstlich roter Fall (Seeds 100.005 und 582)
wird erkannt, nachgerechnet und als „bestätigt“ eingestuft.
