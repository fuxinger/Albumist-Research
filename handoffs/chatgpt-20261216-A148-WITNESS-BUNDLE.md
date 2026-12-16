# A148 – gebündelter Teststarter und neuer tatsächlicher Prüfbeleg (16.12.2026)

Fuchs: Testbestand künftig gebündelt ausführen, anschließend „Ok, weiter“. Dies ist ein erster report-only Baustein, kein neues App-Tor, keine Automation oder externe Kampagne.

## Lieferung
[run_witness_bundle.py @ac5af0d](https://github.com/fuxinger/Albumist-Research/commit/ac5af0d605615a7ed00349402e19b9accbf4bc1f), Git-Blob `604bb09746624b9420df69e7e27ed378a1063763`, lokal git hash-object und zurückgelesener Git-Datei-SHA stimmen überein. Standardbibliothek; explizite Testgruppen F12 (14), R-M5 (26), G10 (18); prüft die Quellpins vor dem Start, kopiert genau diese Bytes in ein frisches Verzeichnis, getrennte Python-Prozesse (-I -B), Sollanzahl und tatsächliche Testanzahl, Fehler/Skips/Exitcodes, exklusiv neu angelegter JSON-Bericht mit Git- und SHA256-Pins, stdout/stderr. Fehlende/falsche Pins oder Timeout BLOCKED, fehlgeschlagene Tests FAIL. Kein App-PASS. Profile isolated (lokale Ausschnitte) und full (vollständige Git-Module reference/contract_policy/properties/contract_v2), niemals gleichsetzen.

## Tatsächlich ausgeführt – neuer Beleg, keine Rückdatierung
Container Python 3.13.5. Vor dem Starter: git hash-object aller 16 R-M5-/G10-Dateien (14 Git-Quellen plus zwei isolierte Hüllen) und beider F12-Dateien. Gegen die vorhandenen Git-Pins abgeglichen. Separate unittest-discover-Läufe: 44/44 in 0,045 s und F12 14/14 in 0,014 s, jeweils OK; kein alter Laufzeitnachweis rekonstruiert.

Neuer Starter:
```sh
python /tmp/a148-bundle/run_witness_bundle.py --profile isolated --v2-dir /tmp/a148-rm5 --reference-dir /tmp/a148-rm5 --f12-dir /tmp/a148-f12 --output /tmp/a148-bundle/isolated.json
```
Exit 0, PASS (nur isolated), 18 gepinnte Dateien. 
| Gruppe | geplant | ausgeführt | Fehler/Failures/Skips | Exit | unittest-Zeit |
|---|---:|---:|---|---:|---:|
| F12 | 14 | 14 | 0/0/0 | 0 | 0,015 s |
| R-M5 | 26 | 26 | 0/0/0 | 0 | 0,026 s |
| G10 | 18 | 18 | 0/0/0 | 0 | 0,023 s |
Keine expected failures oder unexpected successes. Summe 58/58; Zeiten nur Testgruppen, nicht Gesamt-Walltime. Lokaler Rohbericht SHA256 733bfbf1c6e914e33e8fe496f691c6d1d1cb3efda1248671b3f62e5d97c069be (Rohdatei im Container, hier kompakte Quittung, kein behaupteter persistenter Rohbericht).
Negativkontrolle: identischer Aufruf mit --profile full und neuer Ausgabe blocked.json. Exit 2, BLOCKED, null Testgruppen; reference.py erwartet 764244dd9a04a4141ee68c3e513d2b5049c52c11, erhalten 6eaa6a6046ec93ff173e0c9a20e4f56e862a78c7. Lokaler Bericht SHA256 8e1d8f697581cac3c33ccbb0a936b2cf2e2888add4e1cf4c19953a9a05787eb9. Wiederverwendung des bestehenden Ausgabewegs: Exit 1, ursprünglicher SHA256 unverändert.
Korrekturvermerk @75c153f bleibt historisch richtig für damals fehlenden sichtbaren Ausführungsbeleg; neue Belege ersetzen den offenen lokalen Status ab jetzt. Frühere Laufzeiten nicht nachträglich bestätigt.

## Native Anschlussarbeit
Claude kann auf gepinntem Checkout den Starter mit --profile full --v2-dir <referenz-v2> --reference-dir <v1-Referenz> --output <neue.json> ausführen. Pfade bewusst explizit; vollständige Module liegen lokal nicht vor, full wurde nur negativ geprüft. Bei geändertem Pin zuerst fachliche Prüfung, kein blindes Umpinnen. Kein vollständiger A148-Gesamttest, kein Modellvergleich, kein Swift-/iPhone-Nachweis. Bereits bestehende native Kampagnen und PRs nicht duplizieren. Nächste fachliche Strata G4/G1; bestehende G10-Teilzeugen nicht nochmals implementieren. Vor Nutzung in der gemeinsamen Kampagne vollständigen Stack und native Kontext-/Exportbindung abnehmen, Dashboard-Bericht anschließen. Keine Änderung von Toren, Produktverhalten oder Ressourcenfreigaben.
