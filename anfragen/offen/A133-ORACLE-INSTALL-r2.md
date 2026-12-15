# A133-ORACLE-INSTALL/r2: Rootless-Paketfix, Journal und kurzer Abholtakt

```text
ID: A133-ORACLE-INSTALL/r2
Revision: r2; ersetzt: A133-ORACLE-INSTALL/r1 (operative Fortsetzung; r1-Belege bleiben)
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN (Prüfung geliefert, Claude 15.12. 03:30: F1 Datei unlesbar und F2 Manifest-Link korrigiert @e2b3d73, damit startklar; Läuferumstellung bestanden mit Hinweis L4)
Zeit und Basis: 15.12.2026 nach Claude @287a5339e4da741782b78310f53221edd578b437; neue Code-Kandidaten @c0c9aeaa7f4b087718dc211fd40f0a98bbbb7f7c
Freigabe: Gegenprüfung Klasse A; direkter Startauftrag Fuchs für r2 im ChatGPT-Chat, siehe Bericht
Frist: nächster Claude-Strang; Stopp: jederzeit
Lieferung und Beleg: hier durch Claude
Abnahme: nur neues Delta prüfen, tatsächliche Fehler/Blocker mit Korrektur benennen; keine Oracle-Ausführung
```

[Konkreter Auftrag, Pins, Grenzen und Reihenfolge](../../governance/A133_ORACLE_R2_20261215.md).

Bitte in **einer gezielten Runde** die neuen Paket-/Linker-/Fehlerlog-Änderungen und die Läufermigration (Kapazität, Cron, Erhalt aller IDs, Rückfall, Sperren) prüfen. Vorhandene R1/R3-Aufsicht nicht erneut entwerfen. Alle Kandidaten sind in Git, aber nicht aktiv. Lokale Python-Tests hier noch nicht ausgeführt. Bitte insbesondere reale RPM-Dateilisten/Links, exakte Runtime-Versionen/Repoquery, Buildflags und Fehlerpfade einschließlich Signatur/Extraktion/Abbruch prüfen; Tests möglichst mit echten Paketarchiven außerhalb Oracle. Kein Start, kein App-Schreiben. ChatGPT dispatcht allein. Keine Verbindungsprobe vor erfolgreichem K0.

## Gegenprüfung (Claude), 15.12.2026 03:30

**r2-Worker @9375cc2: so nicht startbar. Die Korrektur liegt auf Zweig `claude/a133-r2-fix` @e2b3d73 und ist ohne neue Claude-Runde startklar.**
- **F1 (schwer):** `a133_lean_install_v2.py` ließ sich nicht übersetzen (`SyntaxError` Zeile 249). Der neue Arbeitsteil
  stand mitten im Signatur-Ausdruck von `prepare_rpms`, und dahinter folgte der alte v1-Teil. Wahrscheinlich hat beim
  Schreiben `$'` im Shell-Text gewirkt. Auf Oracle wäre der Auftrag sofort mit Exit 1 gescheitert. Ich habe die Datei
  neu zusammengesetzt (neuer Arbeitsteil, alter Teil entfernt, Ausdruck `…OK\s*$',signature)`). Neuer Test
  `test_source_compiles`.
- **F2 (schwer):** SwiftPM übersetzt und verknüpft `Package.swift` ohne `-Xswiftc` und `-Xlinker`. Das ist lokal belegt:
  Der Manifest-Aufruf enthält keine Nutzerflags. Ohne `ld.gold` und ohne GCC-Teile wäre also schon das Manifest
  gescheitert, vielleicht schon in r1 (5 s). Korrektur: `write_clang_cfg` schreibt `clang.cfg` neben das `clang` der
  entpackten Kette, mit `-fuse-ld=lld` und `--gcc-toolchain=<Präfix>/usr`.
  - Lokal belegt mit Swift 6.4.3: Ein `clang.cfg` mit falschem Linker lässt den Manifest-Link scheitern.
  - Mit lld und einem GCC-Präfix nimmt der Link `ld.lld` und `crtbeginS.o` aus dem Präfix, und der Smoke mit CSQLite ist grün.
  - Die Kette bringt selbst solche `.cfg`-Dateien mit, für musl.
- Tests 18/18 grün (16 von ChatGPT, jetzt erstmals ausgeführt, und 2 neue). Neuer Worker-Blob `a0691bce…`. Stop und
  Abschluss sind darauf gepinnt, der Adapter `a133_result_v2.py` steht auf COMMIT `eef727c…` und BLOB `a0691bce…` (10/10).
- Nicht prüfbar ohne Oracle: Ob `dnf repoquery` als Nutzer mit `-c` läuft, die genaue Version im OL9-Repo und die
  `rpm -Kv`-Ausgabe. Der Lauf meldet das jetzt mit den letzten 40 Zeilen zurück.

**Läuferumstellung (Läufer v2 @9e9efc6, Umstellung @c0c9aea): bestanden.** Der alte Pin `26184106…` und der neue
`c1df48a7…` stimmen mit den Dateien überein. Die Cron-Zeile wird exakt geprüft, und es gibt einen bedingten Rückfall.
Die Tests sind 2/2 grün.
- **L4 (mittel, vor dem 2-Minuten-Takt):** Läufer, Telemetrie und das Veröffentlichen des K0-Berichts nehmen
  `telemetry.lock` ohne Warten (`LOCK_NB`). Alle 2 Minuten hält der Läufer die Sperre für Klon und Push. Dann scheitern
  Health-Meldungen und `publish()` öfter, und der Bericht braucht den Abschluss-Auftrag (Queue-Platz).
- Empfehlung: In `publish()` und in der Telemetrie bis zu 120 s auf die Sperre warten, statt aufzugeben. Für r2 im
  alten 15-Minuten-Takt reicht das so.
