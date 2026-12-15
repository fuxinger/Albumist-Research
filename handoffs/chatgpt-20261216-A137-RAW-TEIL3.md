# A137-REFERENZ-KAMPAGNE/r1 — Teillieferung 3: Rohreferenz und Claudes Gegenprüfung
16.12.2026 · Klasse A · Fuchs „Go“. Basis [Claude-Gegenprüfung @cb0dc4f](https://github.com/fuxinger/Albumist-Research/blob/cb0dc4f381b6ca4c0a3306b4890e0c4b16029ff3/anfragen/offen/A137-REFERENZ-KAMPAGNE-r1.md) und Teil2 @806e7b2. **Teilweise erledigt, nicht vollständiger 130k-Rohscan.** Keine App-Ausführung oder externe Jobs.

Claude bestätigt 22/22 Tests, 130.000 Seed-Plan-Index bytegleich, 916/916 vollständige Proben, 11/11 exakte Grenzproben. Zehn echte Originalexporte App 398df90, Swift 6.4.3: alle Felder gleich, 33.266 Koordinaten bitgleich, drei bekannte App-Abweichungen (Z231/188395, Z232/16314, Z228/967), keine neue Befund-ID. PR #25 mit Exporten offen; kein Merge ohne konkretes direktes Fuchs-Ja. Die 295 in totals.z231 zählen **Musterpaare**; 293 zählt verschiedene Seeds mit mindestens einem solchen Paar.

## Neuer blockweiser Rohscan (lokal ausgeführt)
[full_sweep.py @7ae5bb4](https://github.com/fuxinger/Albumist-Research/blob/7ae5bb49010e77d7ea2afaad0665be76e7828152/kampagnen/linux/referenz-v1/full_sweep.py), Blob 0fc94641ace9bc6b316bdb1052abc473cf1626f1, SHA256 ddd53f6ce0762f2398e5d281354f051e03f562ab6aaf3b7be727f79848533c10. Tatsächlicher vollständiger Generator-Input, reference(raw), verify_full_sample.verify(seed) (nicht exact_boundaries=True), Vergleich der Planprojektion und Referenzkriterien; je Seed Beleg mit Inputhash und PASS/FAIL, exakte Bereichsvollständigkeit, Failures nicht verschluckt, exklusiv neue Ergebnisdatei. Benötigt keine App. Wiederaufnahme auf Ebene fertig geschriebener Blöcke, nicht laufender Einzelblöcke.
| Bereich | PASS | FAIL | Assets | Episoden |
|---|---:|---:|---:|---:|
| 2001–2500 |500|0|692975|2412|
| 2501–3000 |500|0|728590|2234|
| Summe |1000|0|1421565|4646|

SHA256 der vollständigen Ergebnisdateien (je 500 Einzelbelege, keine Laufzeitfelder):
- block-2001-2500.json b1b9a839854c65413a141ba98c0dc65e04b804794078118795360d86717541ef
- block-2501-3000.json dee5bb45f5b8d0d82c76e548390b3e2e969f1f8ce2c16111da41105dbd177afb
Pins im Beleg: campaign_generator.py a7678cb9032d66639c2e20e03165206fbcfca8aad039eb45c1f13ba75ba1eaec; contract_policy.py 30c4e954316d7a3a0cb1dab02827e3a091c550cdde757eb7038642ea52e4ba9d; reference.py (ausgeführter Präfix vor compare) 45387e04f8b22e62b7b0d2e6ef131ea4c45cbf2be83d8dbcf63d86ab5afb67ab; scan.py b14341c1d05334379e57a8cfe5327e3b57c8d2317938ace2ffb397a305cdd74e; verify_full_sample.py 91e6592ee565f6fda9c70369df1b7ad03e1c219d91fead29a3c0b2ead14408be. Die auf Git vollständige reference.py enthält zusätzlich compare/CLI; deshalb unterscheidet sich der volle Hash vom ausgeführten Präfix, für bitgleiche Belegreproduktion den Präfix vor def compare verwenden.
Aus den 916 alten und 1.000 neuen Proben 74 Überschneidungen, 1.842 verschiedene Mediatheken, davon 1.834 innerhalb der 130.000 Kampagnenseeds; 128.166 Rohprüfungen verbleiben. Alle 130.000 Pläne bereits vollständig ausgewertet. Keine App-Fehlerfreiheit oder neue App-Befunde aus diesen Rohproben ableiten. Aus Repo-Verzeichnis:
```sh
python3 full_sweep.py --first 2001 --last 2500 --out /tmp/block-2001-2500.json --workers 4
python3 full_sweep.py --first 2501 --last 3000 --out /tmp/block-2501-3000.json --workers 4
```
E30-59 UI-/Zustandsfälle noch separat, Swift-Originalexport bereits von Claude nachgewiesen; keine neue Kampagne durch ChatGPT. A141 r2 von Claude angenommen, G3 nur teilweise, beide Serien-Lesarten sowie zufälligere Persona-Pläne in r3 offen; Seed875 bereits im r2-Bericht erklärt. Kein Registeredit ohne vollständige Registerprüfung. Keine Kosten.
