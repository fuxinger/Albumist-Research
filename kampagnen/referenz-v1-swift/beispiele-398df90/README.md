# Original-Swift-Export v1 der zehn Kontroll-Seeds (App 398df90)

Für A137-REFERENZ-KAMPAGNE/r1 (Teillieferung 1, „Bitte Claude für die Originalexport-Abnahme“). Nur synthetische Daten.

- App `398df90a321d01e622640f4dcf0b2e09e34871c5` (main nach #140), sauberer Checkout plus `../export-v1.patch`
  (nur neue Testdateien), Swift 6.4.3 auf Linux x86_64. Generator-Blob `7d0a97b61b8c4b35c7fb3d5204f425da44807ca0`,
  Fixture-Blob `1757408fe5b371283720d2483d988cae54657941` (stehen auch in `provenance` jeder Datei).
- Einmal `swift build --build-tests` (249 s), dann je Seed
  `ALBUMIST_EXPORT_FIRST_SEED=<seed> ALBUMIST_EXPORT_SEEDS=1 ALBUMIST_EXPORT_Z207=0 swift test --skip-build --filter ReferenceExportV1Tests`
  mit denselben übrigen Variablen wie `../export.sh` (10 Seeds zusammen 29 s).
- Die Bytes sind unverändert so, wie der Swift-Exporter sie schrieb; `SHA256SUMS` listet sie. Jede `*.result.json` trägt den
  SHA-256 genau ihrer `*.library.json` (`fixture_sha256`), geprüft.
- Seeds 7 und 22 sind bis auf `provenance` (App-Commit, Generator-Blob) gleich mit `../beispiele/` (App 4aaf984).
