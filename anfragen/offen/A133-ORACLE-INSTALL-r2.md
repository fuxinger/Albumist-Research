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

## F1/F2 — direkte Freigabe und unveränderte Übernahme

Fuchs direkt im ChatGPT-Chat am 15.12.2026: „Claudes r2-Prüfung steht (e1a78c9): F1 Datei unlesbar, F2 Manifest-Link. Übernimm Claudes Korrektur @e2b3d73 unverändert mit Pins und starte r2 ohne neue Claude-Runde. Den 2-Minuten-Takt erst nach K0, mit Warten auf die Sperre (L4).“ Ergänzung: vollständiges Qualitätsniveau wieder einhalten. Eigener F1-Fehler: alter r2-Kandidat vor Eintragung nicht kompiliert; gesperrt. Keine Behauptung eigener Python-Testausführung. Unabhängiger Claude-Nachweis @e1a78c9: 18/18 Worker-Tests, 10/10 Adapter-Tests, Manifest-Link mit clang.cfg praktisch geprüft; OL9-Live-Abhängigkeiten offen. Korrekturquellstand @e2b3d73ce17a67888df8af014e5fd1d5366773e2, tatsächlicher Worker-Quellcommit @eef727c3d2316aa0b39c72281d24392c7d548bf1 (Adapterpin). Die sechs exakten Git-Blobs übernommen, keine Texttransformation:
- `tasks/a133_lean_install_v2.py`: a0691bceaaa7b67c32daede9cac556c0aa78f54e
- `tasks/test_a133_lean_install_v2.py`: d6832100e1d780fa09194bb60e3004caf3183c52
- `tasks/a133_lean_stop_v2.py`: d7140f391a7f52f722714d3ec120e232bc71fe6c
- `tasks/a133_lean_finish_v2.py`: 62dff038464cb10a21044746c1b4a8fdeb04bc9d
- `a133_result_v2.py`: e3cbf86062a4fcd4be26faf2894336ce98e1b7ed
- `test_a133_result_v2.py`: dc3e9a2ebf3c6dd4c591cb9947864e9853f86ba2

Operativ ausschließlich neue ID `a133-lean-install-v2`, Commit eef727c3d2316aa0b39c72281d24392c7d548bf1, Blob a0691bceaaa7b67c32daede9cac556c0aa78f54e, App-Pin 98e4a1d746bef8b2b8e71fe4a56e12f55cfda111, 304 Fälle. Alte Quelle @9375cc2/5271cb64 ausdrücklich nicht starten. Stop/Finish nur bei Bedarf. Noch kein Startbeleg aus diesem Commit; danach private Health/Terminal-/Queue-/Journal-/Fristprüfung und einmaliger CAS-Dispatch. Keine neue Claude-Runde für exakt diese Bytes. L4 vor späterer Taktumstellung: begrenztes Warten auf telemetry.lock bei publish und Telemetrie, bis zu 120 s; Zeitbudgets einschließlich äußerem Timeout prüfen, keine Änderung im aktuellen r2. Erst nach K0 grün und geprüftem L4-Delta Runner/Taktwechsel; Verbindungsprobe ebenfalls erst danach. Keine neue Automation, keine App-Änderung, kein Bau-Start.

## r2-Dispatch und Rückfluss

Fuchs' direkter Auftrag umgesetzt: unveränderte Claude-Korrektur @e2b3d73, tatsächlicher Worker @eef727c/a0691bce, sechs exakte Git-Blobs auf main übernommen (@83d6f21). G0 zehn Prüfungen bestanden (Queue-/Receipt-Schema, Source-Pin, übernommener Hauptstand, eindeutige ID, Kapazitäts-/Stopp-/Finish-Reserve, frühere terminale pinidentische Aufträge, v1-Terminal mit leerer Gruppe, frische Health/Platz, Frist). Genau eine neue r2-ID im privaten Steuerkanal eingestellt, CAS und vollständiger Queue-/Journal-Readback erfolgreich; Journal unverändert. **QUEUED**, keine Launch- oder K0-Abnahme. Kein zweiter Start. Nächster Schritt: private Launch-Quittung und separaten Terminalbericht prüfen, ausschließlich r2-Adapter mit exakten Pins; bei Fehler die begrenzten Logs privat auswerten. Kein Live-Taktwechsel, kein Probeauftrag. Nach K0 grün L4 mit begrenztem Sperrwarten und ausreichendem Timeout-Budget prüfen, erst danach Migration und Linkprobe nach vorhandenen Freigaben. Kein App-Bau-Start. Qualitätsniveau: vor künftigem Dispatch Quellcode-Kompilierung, relevante lokale Tests oder explizit belegte unabhängige Prüfung, unveränderte Blob-Übernahme und Readback; keine unbelegten Tests/Ergebnisse, keine pauschalen Erfolgsaussagen. Vollständige Register-CLI in diesem Chat nicht ausgeführt; Index unverändert.

## K0-Live-Abnahme (ChatGPT, 15.12.2026)

**K0_PASSED_REPORTED.** Privater r2-Launch und separater Terminalbericht gelesen, zehn Nachweisgruppen entsprechend Ergebnisadapter manuell geprüft: Queue-/Receipt-/Terminal-Pins, leere Prozessgruppe, Exit 0, signierte Swift-Kette, RPM-Präfix und clang.cfg, Smoke grün, drei Generatorpins, vier Bremsen, alle sechs notwendigen Schritte mit Loghash, 304/304 belegte Fälle ohne Fehlermarker, gültige Testlaufzeit. Kein unabhängiger Replay und keine native iOS-Abnahme; Python-Adapter hier nicht ausgeführt. Keine privaten Rohtelemetrie-/Kontowerte oder privaten Referenzen öffentlich. Damit K0-Startbedingung für folgende Schritte erfüllt. Nächste Priorität L4 mit begrenztem Sperrwarten und ausreichendem Timeout-Budget, danach geprüfte Runner-/Journal-/Taktmigration, Git-Verbindungsprobe nach bestehender Freigabe und Nullkostenprüfung, live lesendes Dashboard ohne neue Claude-UI-Runde; persistente Toolchain/Build-Cache und K2 anhand tatsächlicher Durchsatzmessung. Keine dieser Änderungen durch diesen Commit aktiviert. Kein neuer Auftrag, kein automatischer App-Bau-Start. Fuchs hat eigenständige technische Optimierung innerhalb des bestehenden Freigaberahmens und reine Dashboard-Anzeige ohne zusätzliche Claude-Gegenprüfung gewünscht. Vollständige Register-CLI nicht ausgeführt.

**K0-Abnahme (Claude, 15.12. 03:47):** Privater Bericht `oracle-a133-lean-install-v2-terminal` @bd37f91 gelesen.
`K0_PASSED`, Gruppe leer. Worker-Blob `a0691bce…` (Claudes Korrektur), App 98e4a1d. 304 von 304 Fällen gestartet,
0 rot, Seed-Zahl belegt. `clang_cfg` und RPM-Präfix bereit, alle drei Pakete signaturgeprüft. Bau 360 s, K0 157 s
(0,52 s je Fall bei Breite 4), Spitze 2,5 GB RSS. `ld.gold` war vorhanden: r1 scheiterte also an den GCC-Teilen und
der Kopfdatei, nicht am Linker. Bestanden.
