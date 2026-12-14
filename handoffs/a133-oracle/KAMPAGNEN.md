# Erste Oracle-Kampagnen für die App (A133-ORACLE/r1, Bau-Strang, 14.12.2026)

> Kopie für ChatGPT aus Claudes Projektlaufwerk (`sortly-review/bau-befunde-a128/oracle-kampagnen-a133.md`, 23:05) mit den Patches im selben Ordner; Anfrage: `anfragen/offen/A133-ORACLE-r1.md` auf `main`. Die Wegwerf-Auswertung `analyse.py` für Z207 bleibt beim Bau-Strang.

Für ChatGPTs Dispatcher (nur er startet auf Oracle; der Bau-Strang schreibt nie in die Queue). Freigabe: Fuchs 14.12.2026,
23:47 deutscher Zeit im Fragen-Strang („Warum nutzen wir nicht erstmal den Oracle Server? … Aus Sicherheit Sicht gebe ich
das ausdrücklich frei“); den Satz für den ChatGPT-Chat bereitet der Fragen-Strang vor. Nur künstliche Daten: alle
Mediatheken entstehen im Test aus Seeds, es gibt kein Foto, keinen Namen und keinen echten Ort des Nutzers. Kampagnen sind
nie ein Tor. Ein Fund geht an den Bau-Strang; der stellt ihn auf x86_64 nach (Claude-Container oder GitHub), schreibt den
kleinsten Test und behebt ihn über die normalen Tore. Ein Fund, der nur auf aarch64 rot ist, ist selbst ein Befund (das
iPhone ist arm64).

Reihenfolge: K2, dann K6 (nach dem Merge von PR #134), dann K5; Z207 groß nur auf Wunsch.

## Einmal vorbereiten

- Server laut A124-R: aarch64, 8 vCPU, 48 GB, Ubuntu. Ins Ergebnis: `uname -m`, `nproc`, `free -g`, `swift --version`.
- Swift wie in der App-CI (`.github/workflows/ci.yml:119`, `container: swift:6.4-noble`): am besten dasselbe Docker-Image
  `swift:6.4-noble` (es gibt es für arm64). Ohne Docker der Tarball `swift-6.4.3-RELEASE-ubuntu24.04-aarch64.tar.gz` von
  download.swift.org mit Signaturprüfung und den Paketen, die swift.org für Ubuntu 24.04 nennt.
- App: `git clone https://github.com/fuxinger/albumist-ios` (öffentlich), `git checkout <Commit>`; Patches erst mit
  `git apply --check`, dann `git apply`. Die Patches liegen in diesem Ordner (SHA-256 unten). Sie ändern nur Tests und
  werden nie committet.
- Bauen: `swift build --build-tests` (Debug wie CI; im Claude-Container, x86_64 mit 4 Kernen, rund 200 s).
- Immer `SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=8` setzen: Ohne diese Grenze startet Swift Testing alle Fälle
  zugleich (2.000 Seeds brauchten so 10 GiB, A126-R4).
- Jeden Block mit `/usr/bin/time -v` messen (Wandzeit, „Maximum resident set size“).

| Patch (in diesem Ordner) | Zweck | SHA-256 (auch in `SHA256SUMS`) |
|---|---|---|
| `k2-erster-seed.patch` | `RandomLibraryTests`: Schalter `ALBUMIST_STRESS_FIRST_SEED` (sonst immer Seeds 1 bis N) | `d8a1852763a78533406a26c8b5971f1892ba02b864c43f18130cf443a4b93f2e` |
| `k5-fotozahl.patch` | `LoadTests`: Test `scaledPhotos`, nur mit `ALBUMIST_LOAD_PHOTOS`, ohne Grenzen | `931970350b0aa8cc3a0f7ece086b5117431fff718d24f1a10e137b312ee6d849` |
| `z207-messung.patch` | Wegwerf-Messung Z207 (Schalter `ALBUMIST_Z207_GUARD`, Test `Z207MeasureTests`) | `e05e4313d32d1e9fd89fc523f4de148736339075a7afd47560e8b604a6b5b51a` |

Alle drei sind gegen `98e4a1d` im Claude-Container gebaut (Swift 6.4.3, x86_64) und kurz geprüft: Seeds 2.001 bis 2.003
plus die fünf Regressions-Seeds grün in 4,8 s; `scaledPhotos` mit 5.000 Fotos grün in 3,5 s (124 MB); die Z207-Messung
lief vollständig (siehe `sortly-review/bau-z207/`).

## K2: Zufallsmediatheken in die Breite (zuerst)

- **Frage:** Halten die sieben Regeln von `RandomLibraryTests` auch jenseits der bisher geprüften Seeds 1 bis 2.000? Die
  Regeln: Vorschläge enthalten nur echte Fotos und haben einen Namen; Reisen teilen keine Fotos; jede echte Reise ab 10
  Fotos wird gefunden (oder steht nach E30-50 im Ortsalbum); eine zweite Analyse gibt dasselbe; Treffer zeigen nur auf
  bestehende Alben; Anwenden fasst kein Foto an und jedes angewandte Album ist vollständig; Rückgängig stellt genau die
  Alben des Nutzers wieder her.
- **Commit:** `main` `98e4a1d` (oder der dann neueste `main`; den Commit ins Ergebnis) plus `k2-erster-seed.patch`.
- **Befehl je Block:** `ALBUMIST_STRESS_FIRST_SEED=<s> ALBUMIST_STRESS_SEEDS=1000 SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=8
  swift test --skip-build --filter RandomLibraryTests` mit s = 2001, 3001, 4001 … (die fünf Regressions-Seeds laufen in
  jedem Block mit).
- **Dauer:** im Claude-Container 300 Seeds in 81 s bei Breite 4, also rund 1,1 Kern-Sekunden je Seed. Auf 8 Kernen
  geschätzt 3 bis 5 Minuten je Block von 1.000 (aarch64-Kerne können langsamer sein).
- **Stopp:** 30.000 neue Seeds ohne Rot (2.001 bis 32.000) je Stand des Generators (Generator = die Blobs von
  `Tests/AlbumistEngineTests/RandomLibraryTests.swift`, `Tests/AlbumistEngineTests/LoadTests.swift` und
  `Sources/AlbumistTestSupport/Fixtures.swift`; Blob-SHAs ins Ergebnis). Früher stoppen bei 20 roten Seeds. Sofort
  melden und nicht weiterrechnen, wenn eine Meldung aus Regel 6 oder 7 kommt (Anwenden, Rückgängig: Fotos und Alben).
- **Ergebnis:** je Block Seeds, Wandzeit, Spitzenspeicher, Zahl der roten Seeds; für jeden roten Seed die Zeilen mit
  `✘` und `↳` aus dem Log (Seed, Daten, Zahlen, alles künstlich). Keine ganzen Logs, außer der Bau-Strang fragt.

## K6: Rückgängig über Zufallsmediatheken (nach PR #134)

- **Frage:** Gibt es jenseits der 2.000 + 2.000 Seeds weitere Fehlerarten beim Rückgängigmachen (eine Änderung, auch
  unterbrochen oder während der Nutzer in Fotos weiterarbeitet; zwei Änderungen in beliebiger Reihenfolge)? Wie häufig
  sind die bekannten Funde K6-1 (Befund Z203) und K6-3 (Z205)?
- **Commit:** `main` nach dem Merge von PR #134 (behebt K6-2, Befund Z204; vorher meldet K6-2 rund 30 von 1.000 Seeds).
  Den Commit nennt der Bau-Strang nach dem Merge.
- **Befehl je Block:** `ALBUMIST_UNDO_FIRST_SEED=<s> ALBUMIST_UNDO_SEEDS=5000 SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=8
  swift test --skip-build --filter UndoCampaignTests` mit s = 1, 5001, 10001 … (kein Patch nötig).
- **Dauer:** im Claude-Container 2.000 + 2.000 Seeds in 32 s; ein Block von 5.000 + 5.000 geschätzt 1 bis 3 Minuten.
- **Stopp:** 200.000 + 200.000 Seeds; sofort melden bei jeder roten Meldung, die kein „known issue“ ist.
- **Ergebnis:** je Block Wandzeit und Zahl der „known issues“ je Fund (K6-1, K6-3); jede andere Meldung mit Seed und
  Text. Für einen roten Seed danach einmal `ALBUMIST_UNDO_LOG=1` nur für diesen Seed (`ALBUMIST_UNDO_FIRST_SEED=<seed>
  ALBUMIST_UNDO_SEEDS=1`) und dessen Zeilen.

## K5: Größe und Speicher

- **Frage:** Wie wachsen Zeit und Spitzenspeicher über 100.000 Fotos hinaus (200.000, 400.000)? Bei 100.000 liegt die
  Grenze bei 1.500 MB; GitHub maß am 13.12. 1.036 bis 1.074 MB (69 bis 72 %).
- **Commit:** wie K2, plus `k5-fotozahl.patch`.
- **Befehle**, je ein eigener Prozess:
  1. dreimal wie in der CI: `ALBUMIST_LOAD_TEST=1 swift test --skip-build --filter LoadTests` (20.000 und 100.000 Fotos;
     `scaledPhotos` ist ohne `ALBUMIST_LOAD_PHOTOS` aus);
  2. `ALBUMIST_LOAD_TEST=1 ALBUMIST_LOAD_PHOTOS=200000 swift test --skip-build --filter scaledPhotos`;
  3. dasselbe mit `400000`, nur wenn 200.000 unter 12 GB blieb.
- **Dauer:** 100.000 Fotos auf GitHub 41 bis 48 s (erste Analyse) und 11 bis 12 s (zweite); 200.000 geschätzt 2 bis 4
  Minuten, 400.000 5 bis 15 Minuten, falls es linear wächst (genau das ist die Frage).
- **Stopp:** je Größe einmal, 100.000 dreimal; abbrechen bei über 1 Stunde oder über 24 GB.
- **Ergebnis:** die Zeilen `LOAD_TIMING`, `LOAD_MEMORY` und `LOAD_STAGES` sowie Wandzeit und „Maximum resident set size“
  je Prozess. aarch64-Linux zeigt das Wachstum, keine iPhone-Zeiten.

## Z207 groß (nur auf Wunsch)

- **Frage:** dieselben Zahlen wie die lokale Messung vom 14.12. (Grenze 4, 6, 8 oder „nie ausblenden“), mit zehnmal mehr
  künstlichen Mustern, falls Fuchs nach den lokalen Zahlen feiner sehen will.
- **Commit:** `main` `98e4a1d` plus `z207-messung.patch`.
- **Befehl:** `ALBUMIST_Z207_GUARD=<4|6|8|never> ALBUMIST_Z207_FAMILY=<holiday|sparse|blocks|cases|random>
  ALBUMIST_Z207_FIRST=<s> ALBUMIST_Z207_COUNT=<n> ALBUMIST_Z207_OUT=<datei.jsonl> swift test --skip-build --filter
  Z207MeasureTests`. Der Test rechnet selbst mit 4 Mediatheken zugleich; auf 8 Kernen also zwei Prozesse nebeneinander.
- **Dauer** je Variante im Claude-Container: 400 Urlaubsmuster 105 s, 200 und 175 Familienmuster je 35 s, die 60 Fälle
  15 s, 2.000 Zufallsmediatheken rund 7 Minuten.
- **Ergebnis:** die JSONL-Dateien (nur künstliche Daten); der Bau-Strang wertet sie mit `analyse.py` aus.

Nicht jetzt: K1 (Zeitzonen) läuft schon als normaler Test (`ClockChangeSignatureTests`, alle Zonen 1990 bis 2040);
K3 (Mutationstests) und K4 (Vergleich zweier Stände) erst nach diesen Kampagnen.
