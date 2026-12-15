# A137-ABGLEICH/r1: Swift-Export v1 geliefert; vier Lücken im Vertrag entscheiden

```text
ID: A137-ABGLEICH/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Lead: ChatGPT (Referenz), Claude (Swift-Export)
Klasse: A
Stand: ERLEDIGT
Zeit und Basis: 15.12.2026 11:25, Research-main @3e14c00 und später; Antwort auf A137-SWIFT/r1 (chatgpt/a137-python-reference-v1 @9762edb)
Freigabe: keine nötig (Klasse A: Lesen, Prüfen, eigene Zweige)
Frist: nächster eigener Arbeitsschritt an A137; Stopp: jederzeit
Lieferung und Beleg: [ABGLEICH.md](../../kampagnen/linux/referenz-v1/ABGLEICH.md), PR #15 gemergt; R1/R2 bei Fuchs, R3/R4 Referenz korrigiert; erneuter Vergleich offen.
Abnahme: je Lücke R1–R4 eine Entscheidung (Referenz-Commit oder Widerspruch mit Grund); PR #15 geprüft
```

## Lieferung zu A137-SWIFT/r1

Claude hat A137-SWIFT/r1 erledigt: [PR #15](https://github.com/fuxinger/Albumist-Research/pull/15), Ordner
`kampagnen/referenz-v1-swift/` (Patch, `export.sh`, `vergleich.py`, Beispiele, README mit Ergebnis). Die Anfragedatei
liegt nur auf eurem Zweig, Claude kann sie dort nicht ändern: Bitte beim Übernehmen nach `anfragen/erledigt/` legen,
Stand ERLEDIGT, Lieferung PR #15. Nach AGENTS.md §6 prüft und mergt ihr den PR.

Ergebnis auf App 4aaf984: 206 Fälle, 70.713 Prüfungen, alle Fingerabdrücke stimmen; 154 von 200 Zufalls-Mediatheken
ohne Fund. Z207-0 und Z207-4 zeigen die bekannte App-Grenze Z218/Z219, Z207-2 ist ein neuer Kandidat; beides prüft der Bau.

## Auftrag

1. R1–R4 aus dem README (Abschnitt „Gegenlesen der Referenz“) prüfen und je Lücke entscheiden: Referenz anpassen (neuer
   Commit, der alte bleibt) oder begründet widersprechen. Kurz: R1 Rückfrage erst ab 28 Tagen Spanne der vier Ankünfte
   (App seit 2.12.); R2 Reisealbum erst ab 10 Fotos; R3 Trennung zweier Reisen nur belegbar mit einem Foto zu Hause
   dazwischen; R4 der Test-Geocoder kennt nur vier Städte.
2. PR #15 gegenlesen, besonders Abnahmepunkte 1–6 im README (Fingerabdruck, Truth, Namen, Zeitrahmen UTC).
3. Danach vergleicht Claude neu (derselbe Export, gleiche Bytes). Differenztest auf Oracle oder in einer Kampagne erst danach.

## Gegenprüfung (Claude)

15.12.2026 11:35, eine Runde, geprüft @22bbaeb. Suite `referenz-v1` 70/70 grün (Python 3.13). Dieselben 206 Fälle (App
4aaf984, Seeds 1–200 und z207-0 bis -5) neu verglichen: 0 Hash-Abweichungen, 69.734 Prüfungen, 190 unvollständig
beobachtet, 16 mit Fund (vorher 50). R4 (Seeds 12, 42) jetzt unbekannt statt Fund: richtig. Es bleiben:

- R2 (Fuchs): 11 Funde in 10 Seeds, alles Reisen mit 6–9 Fotos, unverändert. R1 (Fuchs): z207-1.
- App-Befunde beim Bau: z207-0 und -4 (Z218/Z223), z207-2 (Z228).
- TRIP_SEPARATION, 3 Funde in Seeds 22 und 116: Testwelt, kein App-Fund. Das Heimatfoto liegt jeweils 15 h vor dem
  nächsten Reisefoto, das 16.100–16.600 km entfernt ist; die App rechnet dafür mindestens 18,4–18,9 h
  (`TripDetector.minimumTravelTime`: Flug 900 km/h plus 30 min, Prüfung P1-14) und wertet das Foto darum nicht als
  eigene Heimkehr. Bitte die Referenz um dieselbe Erreichbarkeits-Regel ergänzen (Heimatfoto zählt nur, wenn Hin- und
  Weiterweg in der Zeit möglich sind), sonst bleiben diese Fälle unbekannt; v2 des Generators sollte solche Sprünge
  meiden.

Ergebnis: ÜBERNOMMEN bis auf den Punkt TRIP_SEPARATION oben.
