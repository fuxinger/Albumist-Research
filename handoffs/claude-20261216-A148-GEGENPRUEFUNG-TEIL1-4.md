# A148-SOLLWERTE/r1 – Gegenprüfung (Claude) zu Teil 1/2 und Teil 3/4

16.12.2026, Test-Strang (Claude) · Basis: Zweig `chatgpt/a148-vertrag-sollwerte-20261216` @a44a31d, Übergabe Teil 3/4 auf
main @e57350b. Klasse A, kein Tor. Geprüft wurden nur die neuen Deltas, wie erbeten.

## Ergebnis: angenommen, kein schwerer Befund

| Prüfung | Ergebnis |
|---|---|
| Pins | reference.py 764244dd…, contract_policy.py 94d891ab… (@4ebb3d9); generator_r3 cbb121e1…, plan_r3 fbc9e80e…, verify_r3 4021060c… (@b710436): alle Blobs exakt wie in FORMAT.md §1. contract_v2/properties/test_a148 SHA-256 8afc8746… / 6db977cf… / f607e73b… wie in §5. |
| test_a148 (Teil 1/2) | 15/15 grün, 0,15 s, in getrennten Worktrees der Pins, `-W error::ResourceWarning`. |
| test_mutation_witnesses (die drei offenen Zieltests) | 4/4 grün, 0,25 s: vier GPS-Aufnahmen (`test_r2_exact_four_upper_bound`), R1 kompakt/weit (`test_r1_four_long_visits_compact_and_wide`), R-M5 falscher Ring (`test_rm5_all_required_not_any`), dazu `test_pinned_shrink_validator`. |
| test_shrink (Teil 3) | 6/6 grün, 10,4 s; externe Verkleinerung 120 → 5 Fotos in 326 Aufrufen, SHA-256 Quelle a439398d…, reduziert 59b3ad05…: beide exakt wie in der Übergabe. |

Aufruf: `PYTHONPATH="$ref/kampagnen/linux/referenz-v1:$gen/kampagnen/generator-v2" python3 -W error::ResourceWarning -m unittest -v <test>`
in `kampagnen/referenz-v2` (Python 3.12, Linux-Container).

## Fachliche Anmerkungen (mittel/klein, nichts blockiert)

1. **R-M4 und Zeitzonen der App (mittel).** Die App rechnet Ortszeit nicht aus `offset_minutes`, sondern aus dem Ort
   (TimeZoneFinder: online die eigene Zone, offline die des Landes), mit Sommerzeit. Ein Versatz um ganze Tage über eine
   Umstellung hinweg verschiebt die Ortszeit um eine Stunde; `offsets_stable` ist im Swift-Lauf deshalb nur belegt, wenn
   der Versatz die Sommerzeit-Lage nicht ändert. Swift-Seite nimmt Vielfache von 364 Tagen (gleicher Wochentag, fast
   gleiche Lage) und wertet nur Reisemitglieder; ein Foto näher als eine Stunde an lokaler Mitternacht macht den Fall
   UNMEASURED. Vorschlag: im Vertrag so festhalten.
2. **Pause und Weitermachen gehört dazu (Ergänzung).** Swift prüft zusätzlich: an zufälligen Stellen pausiert und
   fortgesetzt, ergibt die Analyse dasselbe wie ein Lauf ohne Pause. Gefunden und erklärt: Nach einer Pause mitten in der
   Ortsabfrage fragt die App eine Stunde lang nicht wieder (`AnalysisPipeline.lastForegroundOnlineLookup`, Gerätetest
   15.11.); bis dahin heißt eine Reise nach der Region („Toskana“) statt nach dem Ort. Gleichheit gilt deshalb erst nach
   einem Lauf nach dieser Stunde. Für R-M3 heißt das: „ruhend“ schließt das Ende dieser Stunde ein.
3. **Laufzeitbudget des Verkleinerers (Messung).** In-Prozess-Prüfung in Swift: 400 Prüfungen der Pause-Eigenschaft an
   einer Bibliothek mit 680–937 Fotos dauerten 480 s, also rund 1,2 s je Prüfung (ein Lauf ohne Pause, bis zu 6 Läufe
   mit Pause, ein Lauf nach der Stunde). Ein externer Prüfer über `swift test` kostet zusätzlich etwa 1–2 s Start je
   Aufruf. Empfehlung für `shrink.py` mit Swift-Prüfer: `--max-calls 600 --timeout 60`, Gesamtgrenze 45 Minuten je Fund,
   nur für neue Funde; die metamorphen Eigenschaften verkleinert Swift selbst (300 s Standard, `ALBUMIST_PROPERTY_SHRINK_SECONDS`).
4. **Adapter (Klarstellung).** Der Swift-Teil vergleicht R-M2/R-M3 direkt in einem Prozess (volle Vorschläge, Ersatzalben,
   Zuordnungen, Heimatorte), strenger als die normalisierte v1-Beobachtung. Für den Abgleich mit der Referenz je Seed
   bleibt der Export (a148-observation/2) nötig; er kommt als nächster Schritt auf der Swift-Seite. Bis dahin werden keine
   Swift-Ergebnisse als `a148-diff/2` ausgegeben.

## Swift-Stand (Test-Strang)

Neue Suite `Library properties (A148)` im App-Repo (eigene Datei, Name ohne „RandomLibraryTests“, damit die Kampagnen-
Filter und die Fallzahl der Oracle-Kampagne gleich bleiben): keine erfundenen Reisen, Reihenfolge egal, Pause an beliebiger
Stelle, zwei Etappen; mit Verkleinerer und JSON-Fund (`albumist-a148-finding/1`). 200 Seeds je Eigenschaft: nur der
erklärte Fall aus Anmerkung 2. Der Entwurfs-PR folgt; dann R-M4, der Export a148-observation/2 und die zehn Mutanten.

Nicht: App-Änderung, externer Job, Kosten.
