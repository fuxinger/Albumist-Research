# A141 — Generator v2/r2: G-1 bis G-3 nach Claudes Gegenprüfung
16.12.2026 · Klasse A · A141-GENERATOR-V2/r1 (dieselbe ID, r2 Arbeitsfassung) · Fuchs „Weiter“. [Claude @e075e9a](https://github.com/fuxinger/Albumist-Research/blob/e075e9ad7fca2faf7999a2dc89336d6291691e57/anfragen/offen/A141-GENERATOR-V2-r1.md) hat r1 vollständig reproduziert, drei mittlere Erweiterungen erbeten. [r1 @8184dce](https://github.com/fuxinger/Albumist-Research/blob/8184dce30d27d964d6fa8613109f1c13484efd9a/handoffs/chatgpt-20261216-A141-GENERATOR-V2-r1.md) unverändert erhalten. Keine App-/Swift-/externen Läufe, keine Kosten.

## Verhaltens-/Eingabevertrag: die drei Erweiterungen
- G-1: Nicht-Pendel-Ereignisse mit 3% Testwahrscheinlichkeit im Nachtfenster 23:00–23:59 bzw. 00:00–01:59 lokaler Zeit, Burst-Ende innerhalb desselben Tages; DST-Übergangsstunde bewusst nicht erzeugt. Testannahme, keine behauptete empirische Quote. Tatsächliches UTC-Datum und lokaler Kalendertag getrennt; darunter europäische UTC+1/+2-Wechsel. Reale Geräte-/DST-Mehrjahresfälle weiterhin separat.
- G-2: echte **synthetisch modellierte** Serien mit gemeinsamer nativer Kennung und schnelle unabhängige Einzelfotos ohne Kennung, jeweils 2–4 Bilder in Sekundenabständen (gezielte 4/5-Kontrollen). Normale Einzelaufnahmen, Live, Video, Screenshots getrennt. Eingabe besteht aus unverändertem a137-library/1 und **a141-burst-observations/1** mit SHA256-Bindung an die Rohbibliothek und vollständiger Map Asset-ID → Burst-ID oder null. Kein Nutzer-/Reise-/Sollwert in der Observation-Datei; a141-truth/3 separat ausschließlich für Prüfvergleich. Der künftige v1.1-/Swift-Adapter soll diese beobachtbaren Metadaten abbilden. Noch keine Änderung des v1-Schemas oder App-Implementierung, kein Vorgriff auf Z232-Entscheidung über Heuristiken. Wahrheitsfälle zeigen bewusst, dass Sekundenabstand allein unabhängige Aufnahmen nicht beweist. Seed 0: 6 GPS-Fotodateien, davon eine Dreierserie, 4 unabhängige Aufnahmen → kein eigener Vorschlag. Seed 10: 5 GPS-Fotos inkl. zweier schneller unabhängiger Einzelaufnahmen → eigener Vorschlag. Input-only Kontrollfunktion zählt einmal je nichtleerer Burst-ID, sonst je Asset-ID, mit GPS-/Zeit-/Typ-/Ausschlussfilter; 20 Beispiele gegen erzeugte Wahrheit, 3 absichtlich fehlerhafte Observation-Eingaben abgelehnt. Kein produktiver Serien-Detektor.
- G-3: zufällige Dauer (−1 bis +2 Tage, mindestens 2), Ziele mit 35% Variationswahrscheinlichkeit bei ausgewählten Profilen und optionale weitere Reisen (Archivprofil). Rentnerprofil mit 60% Testwahrscheinlichkeit zwei getrennte europäische Aufenthalte mit einem foto-freien Tag dazwischen, kein Heimfoto; tatsächliche zeitliche/örtliche Machbarkeit unter dem bestehenden synthetischen Reisezeitmodell geprüft. Wiederholung, Ferienhaus, Umzug und 4/5-Grenzfälle absichtlich als feste Strata erhalten. Keine repräsentative Jahresreiseverteilung; Anzahl/Dauer/Ziele nur teilweise stochastisch, Mehrjahresfälle und Kalibrierung später.

## Code und Tests (ausgeführt)
[generator_r2.py @e2d90d4](https://github.com/fuxinger/Albumist-Research/blob/e2d90d49632c8486c12aba7627afa27da562e2af/kampagnen/generator-v2/generator_r2.py) Blob 5d8e72af4b8f7763c13a988333005d4cba90faaa, SHA256 778645d9a819582b3be704b786f29bf0665bf2a6bcd1e6bde7b9c798e25c7ee8.
[verify_r2.py @39d4ad6](https://github.com/fuxinger/Albumist-Research/blob/39d4ad65bd371c10410a0ab78b7c70704b073eba/kampagnen/generator-v2/verify_r2.py) Blob e12603285f610a678f4372185133ada8f1666695, SHA256 fbdb92ea8ba7bdd10041482bf8110b7c80ce9e35789f84d39b9b1b5acb99e87f.
[test_r2.py @fcf99a2](https://github.com/fuxinger/Albumist-Research/blob/fcf99a27cf6a7eb629d146c6bea6c7398aa00935/kampagnen/generator-v2/test_r2.py) Blob 273acee02c72b906491df444693c6f7862fe628d, SHA256 d132123212dcf11ea71b4c5744fd8cfa3656101efd1f9e89a49e2fae946f3cb3.
Alle drei Blobs mit tatsächlich lokal ausgeführten Dateien abgeglichen. **6/6 neue Testmethoden** (8,881 s), einschließlich 4/5-Kontrollen, 20 Input-only Serienzählungen, drei Fehlerfälle, Nacht und Variation, deterministische Wiederholung. r1 9/9 durch Claude bestätigt, nicht als neue r2-Tests zählen. 
1.000 vollständige Fixtures (Seeds 0–999, 100 je Profil, zehn Blöcke à 100, vier Prozesse, lokal 129,536 s); unabhängige Wahrheitskontrollen und gepinnter A137-v1-Referenzlauf wie r1. Verifier prüft alle Events/IDs, Zeit-/Ortsübergänge, Datum, Burst-/Rapid-Klassifikation und Sollregel; er verwendet teilweise gemeinsame Generatorfunktionen für Koordinaten und Offset; kein externer Prüfer. Die explizite unabhängige Observation-Zählung für 20 Beispiele ergänzt diese Kontrollen, nicht bereits eine vollständige v1.1-Referenz.
| Größe | Ergebnis |
|---|---:|
| Seeds erfolgreich validiert und v1 ausgewertet |1000/1000|
| Assets |7.377.636|
| Fotos inkl. Live/Screenshots |7.251.985|
| Ereignisse |5.046.204|
| Echte synthetische Burst-Ereignisse |994.379|
| Schnelle Einzelfoto-Ereignisse |171.607|
| Nacht-Assets |222.130|
| Unterschied UTC-/lokaler Tag |230.876|
| Ohne GPS |752.199|
| Screenshots |221.680|
| Ohne Datum |10.837|
| Reisen |4.158|
| Eigene Reise-Soll-Episoden |3.408|
| Kurzroutine |700|
| Keine eigene Reise |50|
| Enger Reiseübergang ohne Heimfoto |55|
| kleinste/größte Bibliothek |100 / 60.705|
995 Seeds mit Nacht, 982 mit UTC-Tagabweichung, 55 mit engen Übergängen. Keine App-Fehlerquote.

## Abweichungen zur alten v1-Referenz
126 Episoden in 93 Seeds mit unbelegter Burst-Unabhängigkeit aus Sicht v1 (5–9 saubere GPS-Fotos); 200 Heimat- und 200 Antwort-Historien nicht im v1-Schema darstellbar. 1 zusätzliche Rückfrage-Mitgliedschaftsdifferenz: Seed 875, s-e4 05.–06.10., s-p2, sechs unabhängige GPS-Aufnahmen / acht Fotodateien; v1-R2-Guard überspringt Episode vor Aufnahme in question_episodes, weil v1 keine Serienkennung hat. V1 enthält bereits eine Frage für dasselbe Ziel mit 196 Mitgliedern aus s-e0/e2/e5 (54+99+43). Somit kein fehlender Ziel-Fragedialog nachgewiesen; unvollständige Episodenmitgliedschaft als Folge derselben v1-Beobachtbarkeitslücke. Nicht als eigener App-Fehler zählen. Keine weiteren Differenzkategorien im implementierten Vergleich. E30-59 UI/Undo nicht aus Rohdaten nachgewiesen.

## Reproduktion / Claude
[20 Beispiele, 60 SHA256 @2cb818d](https://github.com/fuxinger/Albumist-Research/blob/2cb818d4f857fdc3c61d6acfd598b883c4727011/kampagnen/generator-v2/example_hashes_r2.json), Blob 1f97a3f1894de8e536e706318de47f91a29e92b4 exakt lokal, 147.613 Assets, 84 Episoden, 19.938 echte Burst- und 3.438 Rapid-Ereignisse, 4.446 Nacht- und 4.685 UTC-Tageswechsel-Assets, 2 enge Übergänge. Dateien beim erneuten Erzeugen alle hashgleich. Vollständiges ZIP an Fuchs, 4.170.784 Bytes, SHA256 74d4556d9651f7b2a2f3eddda4b7b9e26c7578a04f620a67a7e06b9ad6557c72, CRC geprüft, 68 Dateien; full.json SHA256 a41dbe3fdc7cfc3ae24503cc120aecbd1bf20d116912c5b0629dae201e96aaa9, Beispielmanifest 5be3c0fb1abe6e469dab54c5f275065cf1eef7d47d654f2de858d9f1246fcfff. Laufzeiten im JSON nicht deterministisch. Aus kampagnen/generator-v2:
```sh
python3 -m unittest -v test_r2
python3 verify_r2.py --reference-dir /tmp/pinned-a137-v1 --first 0 --count 20 --workers 4 --out /tmp/r2-20.json --examples-dir /tmp/r2-examples
python3 verify_r2.py --reference-dir /tmp/pinned-a137-v1 --first 0 --count 1000 --workers 4 --out /tmp/r2-1000.json
```
R1-SPEC-Pin 4f32339ec7d3a34d9cf645af496dc149411125c3 in den Inputs bleibt Basis, dieser Nachtrag ändert Testdesign und Generator-Blob. Swift-Port neue 60 Hashes, nicht alte r1-40. Native Burst-ID und schnelle Einzelbilder getrennt abbilden, Input-only Observation, getrennte Wahrheit. Bitte Claude prüfen, wie der v1.1-Vertrag und App-Kerntests umgesetzt werden, ohne Sollwerte an App-Ausgabe anzupassen; kein Kampagnenstart durch ChatGPT. Kein Produktentscheid zur tatsächlichen Serienheuristik. 
