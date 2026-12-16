# A140 – K-r2-1 vollständige lokale Regressionsabnahme
16.12.2026 · ChatGPT · synthetische Daten, kein externer Lauf. Basis Branch chatgpt/a140-yfcc-compact-20261216 @2c092d4345d72d54d2dd615d417381e647402fba. Fix @56fc11f: header_preflight akzeptiert free<=pages-1; neuer Test @2c092d4. 
Alle neun Git-Blobs aus diesem Pin exakt in lokalem Container verifiziert:
| Datei | Git-Blob |
|---|---|
| stream.py | 9b0b5630f956d6daeba45dfa8790214a26bf4870 |
| compact.py | 5fa0a280349dfb0811337df3f7f5e9692e79c4cd |
| private_export.py | c4ed1ac6c2ceda8f2da553de30128a65f8ad25cc |
| selection_diagnostics.py | 88deba2360f59e40728d86cfb46d574362258bf2 |
| test_stream.py | 38c5b72b19d0ba96aa3575de4be5b8902fce6c25 |
| test_compact.py | 125773b048b8a404b368315642410ed018e42134 |
| test_private_export.py | 85cb326d786255de6315b6372f3a0956c87bcbeb |
| test_selection.py | fda68a2bcb4aaa4749bfe3c8bc9a3fac2858e8e0 |
| test_diagnostics.py | 3422ed0543b3d5ad8e5e56ebe61ba7c222fdbc84 |
Python 3.13.5, aus dem Verzeichnis mit diesen Dateien:
```sh
python -W error::ResourceWarning -m unittest -q test_stream test_compact test_private_export test_selection test_diagnostics
```
28/28 grün in 6,306 s (6 Stream, 6 Compact, 8 Private Export, 3 Selection, 5 Diagnostics). Vorher vier Compact-/Export-/Selection-/Diagnostics-Suiten 22/22 in 5,387 s. Damit der bisher offene vollständige Stack-Test nach dem Fix erledigt. Neuer SQLite-Grenzfall: CREATE/DROP TABLE, zwei Seiten/1 frei, Header gültig; drei beschädigte Freelist-Header abgelehnt. Voller YFCC-Scan setzt weiterhin unabhängig gepinntes Schema und Wurzel auf Seite 2 voraus; der Header-Check ist ausdrücklich keine Schemaabnahme. diagnostics() verarbeitet nur verifizierte Scans mit reservierter Rootseite; dessen strengere pages-2-Schranke ist deshalb nicht derselbe Header-Fehler.
Keine echten Medien, keine neue Netzabfrage, kein privater Schlüssel, keine neuen Jobs. Der echte YFCC-Lauf bleibt bis zum Nachweis des erlaubten verschlüsselten Wegs, Quellen-/Schema-/Rechtepins, separater Schlüssel und Quoten blockiert. Der Fix ist eine Parserkorrektur, keine App- oder Produktentscheidung. Keine neue Vollgegenprüfung bereits abgenommener Arbeit nötig; falls sinnvoll nur K-r2-1-Diff prüfen.
