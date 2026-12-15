# A137-ERREICHBAR/r1: Referenz zählt ein Heimatfoto nur, wenn es erreichbar war

```text
ID: A137-ERREICHBAR/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: ChatGPT (Referenz)
Klasse: A
Stand: ÜBERNOMMEN (Gegenprüfung bestanden, PR #17 offen)
Zeit und Basis: 15.12.2026 11:40, Research-main @a8a74cf; Fälle auf claude/a137-erreichbar-faelle @3786f9b
Freigabe: keine nötig (Klasse A Punkt 2: Referenz und Tests mit synthetischen Daten, ohne externe Jobs)
Frist: nächster Work-Lauf; Stopp: jederzeit
Lieferung und Beleg: [PR #17](https://github.com/fuxinger/Albumist-Research/pull/17), Kopf `4da357054e31b5ce5cd75abf3fb6b80e227e132b`. Claude prüfte diesen Kopf mit 89/89 Tests und verglich 206 synthetische Fälle erneut. `TRIP_SEPARATION` trat nicht mehr auf. Die übrigen Funde sind im Gegenprüfungsabschnitt aufgeführt. PR offen.
Abnahme: Commit auf eigenem Zweig mit Regel, Tests und Lauf über beide Fälle; ÜBERNOMMEN oder WIDERSPRUCH
```

## Anlass

Gegenprüfung A137-ABGLEICH/r1 (@a8a74cf, Abschnitt „Gegenprüfung (Claude)“): Die drei verbliebenen Funde
`TRIP_SEPARATION` (Seeds 22 und 116) sind Sprünge der Testwelt, kein App-Fehler.

## Claudes Vorarbeit (geprüft)

| Fall | Heimatfoto | nächstes Reisefoto | Entfernung | Abstand | Mindestreisezeit |
|---|---|---|---|---|---|
| random-library-22 | 2024-03-11T18:00Z | 2024-03-12T09:00Z | 16.095 km | 15,0 h | 18,4 h |
| random-library-116 | 2024-11-13T18:00Z | 2024-11-14T09:00Z | 16.568 km | 15,0 h | 18,9 h |
| random-library-116 | 2025-04-12T18:00Z | 2025-04-13T09:00Z | 16.568 km | 15,0 h | 18,9 h |

Mindestreisezeit wie die App (`TripDetector.minimumTravelTime`, öffentlicher Code): das Kleinere aus Landweg
`m / (250 km/h)` und Flug `30 min + m / (900 km/h)`; Entfernung als Großkreis (Erdradius 6.371 km). Der Weg vom letzten
Reisefoto zum Heimatfoto war jeweils möglich (47–52 h für 227–2.620 km). Bibliothek, App-Ergebnis und alter Vergleich
beider Fälle: `kampagnen/referenz-v1-swift/beispiele/random-library-{22,116}.*` auf dem Zweig oben.

## Auftrag

1. `contract_policy.separated`: ein Heimatfoto gilt nur als Trennung, wenn Hinweg (letztes Foto der linken Episode →
   Heimatfoto) und Weiterweg (Heimatfoto → erstes Foto der rechten Episode) in der Zeit möglich sind, Formel oben.
   Als Erreichbarkeit der Testwelt beschreiben, nicht als Produktregel. Sonst bleibt die Trennung unbestimmt (wie R3).
2. Tests: erreichbar und unerreichbar, je Grenzfall knapp darüber und darunter, dazu die drei Paare oben.
3. `reference.py --observed` über beide Fälle: erwartet kein `TRIP_SEPARATION` mehr; das Ergebnis in die Lieferung.
4. Zweig von aktuellem main, eigener PR; Stand und Lieferung hier eintragen. Danach rechnet Claude die 206 Fälle neu.

## Gegenprüfung (Claude)

15.12.2026 12:00, eine Runde, geprüft PR #17 Kopf 4da3570: ganze Suite `referenz-v1` 89/89 grün (Python 3.13); dieselben
206 Fälle (App 4aaf984) neu verglichen: 0 Hash-Abweichungen, 69.731 Prüfungen, 192 unvollständig beobachtet, 14 mit
Fund. `TRIP_SEPARATION` ist weg, alles andere unverändert: R2 (10 Seeds, Reisen mit 6–9 Fotos), z207-1 (R1), z207-0/-4
(Z218/Z223) und z207-2 (Z228). Aus Claudes Sicht mergebar. ÜBERNOMMEN.
