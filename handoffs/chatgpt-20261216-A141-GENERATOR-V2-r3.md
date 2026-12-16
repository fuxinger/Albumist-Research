# A141 — Generator v2/r3: variable Reisepläne und beide Serien-Lesarten
16.12.2026 · Klasse A · A141-GENERATOR-V2/r1 (gleiche ID, Arbeitsfassung r3) · Fuchs im Chat „Go“. Basis [Claude-Gegenprüfung @ba26896](https://github.com/fuxinger/Albumist-Research/blob/ba2689631dfeec629d87f762bb0380bddfde4908/anfragen/offen/A141-GENERATOR-V2-r1.md): r2 angenommen, G-1/G-2 umgesetzt, Seed 875 erklärt und akzeptiert; G-3 Reisezahl/Abstände noch zu variieren, beide Serien-Lesarten getrennt führen. Kein schwerer Befund. r1/r2 bleiben unverändert reproduzierbar. Keine App-/Swift-Ausführung, keine externen Jobs, keine Kosten.

## 1. G-3: zufällige Reiseanzahl, Dauer, Ziel, Abstand
[plan_r3.py @72cdcf8](https://github.com/fuxinger/Albumist-Research/blob/72cdcf8d7fbf0f997a8721ce91ae55bb24f218be/kampagnen/generator-v2/plan_r3.py), Blob fbc9e80e26c6bb24e11f988255e75dfc741cdafe, SHA256 745040ebe2c6be9813eabef34b552be73fd32db71d22e7735d4b30531779aa54. Stratifizierte synthetische Stressverteilung, nicht repräsentativ. Bestehende SplitMix64-Modulo-Rejection-Implementierung, zusätzlicher Planner verbraucht deterministische Draws; Reihenfolge in Code normativ. Jeder Seed: Persona=seed%10, alter Shift-Draw wird aus Kompatibilitätsgründen konsumiert, aber nicht mehr für Startdatum genutzt. Stochastische Reiseanzahl inklusive folgender Grenzen:
| Persona | Zahl | gezielt erhaltene Eigenschaften |
|---|---:|---|
| sparse |1–3| erster Besuch mit exakt 4/5 nativen unabhängigen GPS-Aufnahmen |
| commuter |2–6| Pendel-Ort getrennt, Europa |
| family |7–10| vier längere und drei kurze Wiederholungsaufenthalte, optionale andere Ziele |
| world |3–7| UTC+14/−10 zwingend enthalten, lange variable Reisen |
| semester |3–7| drei Phasen vor/in/nach temporärem Zuhause, Antwort |
| retired |3–9| europäische Ziele, variable Dauer, enge Reiseübergänge |
| move |5–8| vier Besuche vor späterem Umzug, Nein/Widerruf, weitere variable Reisen |
| archive |0–3| auch ganz ohne Reise |
| large |1–5| hohe Medienanzahl, europäische und Fernziele |
| repeat |8–11| vier kurze und vier lange wiederkehrende Aufenthalte, variable Zusatzreisen |
Planung je Phase: zufällige Reihenfolge (außer erster Schwellenreise), Dauer und Ziele innerhalb persona-spezifischer Grenzen; 3–8 Tage Grundabstand, zufällige Verteilung restlicher freier Tage über Start/Ende/Abstände. In ausgewählten europäischen Profilen mit expliziter Testwahrscheinlichkeit ein Abstand von exakt einem foto-freien Tag (2 Tage zwischen letztem/erstem Reisetag). Nachts/GPS/Burst/rapid/Heimatintervalle wie r2. Bewusst kein physikalischer Anspruch aus synthetischem Zeitmodell. Auch zwei Aufenthalte am selben Ziel ohne Heimfoto können nicht sicher aus Fotos getrennt werden: Planwahrheit != beobachtbare Wahrheit, bei realer App-Auswertung mit R3-Unsicherheit behandeln. Kein Fehler allein aus fehlender Trennung. Wiederholungsanker erzwingen bestimmte Muster, Reiseverteilungen nicht aus Bevölkerung geschätzt. Noch keine Kalibrierung mit A140.

## 2. Zwei Serien-Lesarten ohne neue Produktentscheidung
[generator_r3.py @ce34502](https://github.com/fuxinger/Albumist-Research/blob/ce345020190e86337e85c59a3e769772d96cae72/kampagnen/generator-v2/generator_r3.py), Blob cbb121e105af86a01978f18e8d9b037d8c2708c3, SHA256 6f47342b1dfaad7a0ac8d768fd8ae8e2e9b4046bd24352e38d0beafdd666d37a. a137-library/1 unverändert, a141-burst-observations/1 mit vollständiger Map nativer synthetischer Burst-ID bzw. null, a141-truth/4 als separater Sidecar (mit plan_blob). Beide Soll-Lesarten pro Episode: native Burst-ID einmal, schnelle unabhängige Einzelaufnahmen einzeln (bisherige independent_gps/decision/question); alternativ eine modellierte Aufnahmegruppe einmal (alternative_grouped_capture mit independent_gps/possible_with_live/decision/question). Letzteres ist eine **bedingte Soll-Lesart aus den erzeugten Capture-Ereignissen**, keine implementierte oder validierte zeitbasierte Serien-Heuristik. Eine echte Zeitabstandsregel kann auch benachbarte, unabhängig erzeugte Ereignisse zusammenfassen. Ihre exakte Definition und Prüfung obliegt Bau/Z232; keine Auswahl anhand App-Ergebnissen. Keine Capture-Event-ID für schnelle Einzelfotos in Observation. Wahrheit/Plan nie als App-Analyseeingabe nutzen (v1 truth-Feld nur für Referenz/Exporter, App muss es ignorieren).
Seed 0: 6 GPS-Fotodateien, 4 unabhängige Aufnahmen in beiden Lesarten, kein eigener Vorschlag. Seed 10: 5 GPS-Fotodateien, native 5 -> eigener Vorschlag; modellierte Gruppierung 4 -> kein eigener Vorschlag. Das ist der gezielte Diskriminator, keine Änderung der Fuchs-Schwelle 5. R1/R2-Routine/Wiederholungsbedingungen für beide Lesarten separat ausgerechnet; Live Photo Eligibility weiterhin unbestimmt, wenn entscheidend.

## 3. Tatsächliche lokale Prüfung
[verify_r3.py @c19a47e](https://github.com/fuxinger/Albumist-Research/blob/c19a47ee7215e7879c8f472cc83f7f3cf1696f55/kampagnen/generator-v2/verify_r3.py), Blob 4021060c39c27baf584ba76969eeb17714f5fb8a, SHA256 85189baa52e4390a463954152735f64a2ae27d1366cf468c51a7421f3fffdc8d; unabhängige Rekonstruktion aus Ereignis-/Asset-Partition und Distanz/Datum für beide Serien-Lesarten, gleiche teilweise gemeinsamen Uhrzeit-/Geometrieanker wie r2. Vollständiges reference(raw) aus gepinntem A137-Verzeichnis @4ebb3d9 (Präfix vor compare), keine App-Ausführung.
[test_r3.py @469ab7e](https://github.com/fuxinger/Albumist-Research/blob/469ab7e7485dcf1764a9a137a3821170cc80cc61/kampagnen/generator-v2/test_r3.py), Blob e597cc1f1abb14369f89833d460cfa4ef064d95e, SHA256 bf652b0152d45286301f24171a0dd7d4cc3216759b2af4adda981a6902297ba0. 5/5 Testmethoden lokal in 3,783 s: 10.000 vollständige **Reisepläne** (ohne Asset-Generierung), für jede Persona sämtliche vorgesehenen Reiseanzahlen erreicht, variierende Abstände, Ziele, Dauer, keine Überlappungen oder Reise am jeweiligen Heimatort; 4/5-Diskriminatoren, falscher Alternativwert abgelehnt, keine Wahrheit in Observation, deterministische Wiederholung. Vier Git-Codeblobs mit lokal ausgeführten Dateien exakt verglichen. 10k Planprüfung beinhaltet die 1.000 folgenden Seeds, nicht als 11.000 unabhängige Mediatheken darstellen.
1.000 **vollständige** Mediatheken, Seeds 0–999 (100 pro Persona), zehn 100er-Blöcke, vier Prozesse, lokal gemessene Summe 133,265 s. Alle Wahrheitsprüfungen und v1-Aufrufe erfolgreich, Unterschiede wie nachfolgend gezählt.
| Kennzahl | Ergebnis |
|---|---:|
| Assets |7.329.818|
| Fotos inkl. Live/Screenshots |7.204.747|
| Aufnahme-Ereignisse |5.020.379|
| Burst-Ereignisse |984.461|
| Rapid-Ereignisse |170.795|
| Nacht-Assets |220.938|
| UTC-/Ortsdatum-Abweichungen |206.083|
| Ohne GPS |751.638|
| Screenshots |222.469|
| Ohne Datum |10.963|
| Reiseepisoden |5.083|
| eigene Reise-Soll-Episoden (native) |4.285|
| Kurzroutine |700|
| keine eigene Reise |94|
| Live-Photo-Schwelle unbestimmt |4|
| enge Reiseübergänge |174|
| Episoden mit unterschiedlicher GPS-Ereigniszahl |4.058|
| Episoden mit unterschiedlichem decision-Sollwert |52|
| kleinste/größte Bibliothek |120 / 60.752|
Die 52 sind Fälle mit unterschiedlichem Soll-Entscheidungstyp zwischen den Lesarten, keine App-Fehler, kein Vergleich der Qualität der späteren Heuristik. Die 174 zählen enge Reiseübergänge gemäß Verify-Datumsgrenze; kein Nachweis echter Heimkehr oder zwei real trennbarer Reisen. 4 Live-Photo-Fälle bleiben offene Produktregel (Seeds 50/s-e1, 540/s-e2, 610/s-e2, 880/s-e1). Gegen v1: 110 Episoden mit nicht darstellbarer Burst-Unabhängigkeit, je 200 Mediatheken mit Heimat- bzw. Antwort-Historie außerhalb v1 (überlappende Gruppen), 4 offene Policy-Fälle; keine weiteren Differenzkategorien im implementierten Vergleich. Keine vollständige v1.1-Referenz, keine E30-59 UI-/Undo-Beobachtung. Nicht repräsentativ, keine App-Fehlerquote.

## 4. Wiederholung und Übergabe
[20 Beispiele / 60 SHA256 @79466fc](https://github.com/fuxinger/Albumist-Research/blob/79466fcae88497d1d2638af058da6ab00cadd2f1/kampagnen/generator-v2/example_hashes_r3.json), Blob a9c593de144bd079c53a059b9ae7a0f238dcbbc9, SHA256 c6990a0cc70d223372ffaead243681ac50865a4948f2c634062860d0923c5da8. 145.546 Assets, 109 Reisen, 19.724 Burst-Ereignisse, 3.381 Rapid, 4.452 Nacht-Assets, 3.870 UTC-Tageswechsel, 3 enge Übergänge. Alle 60 Dateien erneut erzeugt, Hashgleichheit zu 1.000er-Auswertung. ZIP an Fuchs: Albumist_A141_Generator_V2_r3.zip, 4.144.475 B, 68 Dateien, CRC grün, SHA256 fdde0cfffb4973685f03820d1cca33d35abe9dfa4b8d704b96743dc7c244ae15; full.json mit 1.000 Einzelbelegen SHA256 2262961028ae64a9ad047be8e45a79a58d89809bc45eb702619a2ee92e0abb5f. Laufzeitfelder nicht deterministisch. Spec-Pin 4f32339ec7d3a34d9cf645af496dc149411125c3 ist ursprüngliche Basis; neue Planner-/Generator-Pins und dieser Nachtrag maßgeblich für r3. Im ZIP reference.py/contract_policy.py vom lokal gepinnten A137-Stand, kein Produktionscode. 
```sh
cd kampagnen/generator-v2
python3 -m unittest -v test_r3
python3 verify_r3.py --reference-dir /tmp/pinned-a137-v1 --first 0 --count 20 --workers 4 --out /tmp/r3-20.json --examples-dir /tmp/r3-examples
python3 verify_r3.py --reference-dir /tmp/pinned-a137-v1 --first 0 --count 1000 --workers 4 --out /tmp/r3-1000.json
```
Claude: r3 statt r2 portieren, beide Soll-Lesarten bei Z232 prüfen, nicht still die Heuristik als Produktentscheidung festlegen. Vollständige echte Swift-Bytegleichheit erst nach Port/kanonischer Serialisierung, keine Behauptung hier. R3 G3 und duale Sollwerte geliefert, Gegenprüfung/Swift-Port und v1.1-Vertrag offen. A140 privater Writer/Integrität und A137 verbleibender Rohscan unverändert offen; PR25 keine explizite Merge-Freigabe. Kein Registeredit (vollständige Registerprüfung lokal weiterhin nicht belegt). Keine Kosten, keine App-Änderung.
