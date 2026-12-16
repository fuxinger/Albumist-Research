# A137-REFERENZ-KAMPAGNE/r1 — Teillieferung 4: weitere 2.000 Rohreferenzläufe
16.12.2026 · Klasse A · Fuchs im Chat „Weiter mit den nächsten drei“. Basis main @206aea56ed1423c106cd9a89cca82d0a99381cb3, [Teil3 @367be7e](https://github.com/fuxinger/Albumist-Research/blob/367be7eddcf54d7c2d05bfebf4943e690216050a/handoffs/chatgpt-20261216-A137-RAW-TEIL3.md). Keine App-Ausführung, keine externen Jobs, keine Kosten.

Gepinnter [full_sweep.py @7ae5bb4](https://github.com/fuxinger/Albumist-Research/blob/7ae5bb49010e77d7ea2afaad0665be76e7828152/kampagnen/linux/referenz-v1/full_sweep.py), dieselben lokalen Dateien wie Teil3. Vier weitere vollständige, disjunkte Blöcke: Generator + reference(raw) + Vergleich der Planprojektion, per Seed Inputhash/PASS/FAIL. Kein exact_boundaries=True für alle Seeds, keine Beobachtung der App-Regeln 1–7. Ergebnisse tatsächlich lokal gerechnet:
| Seeds | PASS | FAIL | Assets | Episoden | SHA256 Beleg |
|---|---:|---:|---:|---:|---|
|3001–3500|500|0|728635|2320|89a82fde7edbb2f431544adf07edc83c22d3cf655e3007b22ef4f5aefde887fd|
|3501–4000|500|0|713446|2301|0b2ee53bb3c949a133f68ad88ce2270edbadfdc687c9ae53d5753e4461a10146|
|4001–4500|500|0|701130|2429|3ded9f9ccd7556e9912efc1558347141c5d5ab1769b10a9da4fe1096a02fd0bd|
|4501–5000|500|0|726673|2263|d016e146f16a9ca8fbcfc71730e2bf35126d24c3936c4bb3d124e119cf3bbb62|
|Summe|2000|0|2869884|9313|—|

Exakt mit vorheriger 916er-Probe und beiden 500er-Blöcken dedupliziert: 13 der 2000 bereits geprüft, 1987 neu, insgesamt 3829 verschiedene Fixtures, davon 3821 innerhalb der 130.000 Kampagnenseeds. 126.179 verbleiben. Der vollständige 130.000-Planindex und dessen unabhängige Gegenprüfung bleiben unverändert. Kein neuer App-Befund aus Referenz-Übereinstimmung. Vollständige Einzelbelege als ZIP im Fuchs-Chat: Albumist_A137_Rohreferenz_Bloecke_3001-5000.zip, 99178 Byte, SHA256 61977905a36eeec9f5b9fe0e144d8951811618fdef9fe0cd63afdd0091f6b1b3, CRC aller vier Dateien grün. Reproduktion aus Teil3-Verzeichnis mit --first/--last je Tabellenzeile, --workers 4, exklusiver neuer JSON-Pfad. Keine wiederholte Vollkopie der Belege in öffentliches Git.

Weiterhin offen: vollständige restliche Rohprüfung, E30-59 tatsächliche UI-/Zustandsprüfungen im App-Strang, PR25 ohne explizites Fuchs-Ja nicht gemergt. Keine Registeränderung, vollständiger Registerlauf nicht belegt.
