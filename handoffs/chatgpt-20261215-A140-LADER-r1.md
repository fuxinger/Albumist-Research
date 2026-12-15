# A140-LADER/r1 – technischer Lader, Datenzulassung blockiert

Stand 15.12.2026; Basis @1a0af98. Auftrag @1a0af98, Freigabe A140-ECHTE-TESTDATEN/r1 bis 21.12. 16:23, keine Kosten. Keine Medien manuell gesichtet; keine echten Dateien heruntergeladen.

## Lieferung
- `research/a140/loader/load.py` @3b4f56d: HTTPS-Allowlist, Redirect erneut prüfen, begrenzte Dateigröße und Anzahl, strikt gepinnte Größe/SHA-256, Lizenz- und Filterbeleg vor Download, temporär, Löschung; nur Hash-/Statusbeleg öffentlich.
- `test_load.py` @ce5a749: vier lokale Tests grün (identische Git-Blobs); korrekte und falsche Hashes, Größen, Host/Redirect und fehlende Zulassung.
- `media-manifest.json` @c0622167: **NOT_RUNNABLE, 0 zugelassene Dateien**. `.github/workflows/a140-pinned-media-pilot.yml` @8a378e55: manueller 10-Dateien-Pilot auf eigenem Zweig, gesperrt durch Manifest. Keine Ausführung. Ein öffentliches Actions-Artefakt darf nur Hash-Belege enthalten, keine Medien.
- Prüffolge: Originalquelle/Lizenz pro Datei → Originalbytes und tatsächliche Format-/Metadatenprüfung → automatischer Personen-/Gesichtsfilter für sämtliche Frames (unabhängiges Modell, Revision, Schwellen, Eingabe-Hash) → Freigabe der gepinnten Zeile → Pilot. Der Lader validiert die Attestation, führt den Filter oder Decoder nicht selbst aus. Diese Vorstufe fehlt noch.

## Auswahlbestand / nächste Zulassung
| Klasse | Ziel | nachweislich zugelassen |
|---|---:|---:|
| Foto mit GPS | 30 | 0 |
| Video | 30 | 0 |
| RAW | 30 | 0 |
| HDR | 30 | 0 |
| Panorama | 30 | 0 |
| Dokument | 30 | 0 |
| Reise-Serien | 5 | 0 |
| native iPhone-Formate zusätzlich | HEIC, ProRAW, HEVC, Live Photo | 0 |

Quellenhinweise, keine zugelassenen Dateien: raw.pixls.us (native Apple iPhone 12 Pro ProRAW; Einzellizenz pro Datei zu verifizieren), heic.digital/samples (iPhone-HEIC, Nutzungshinweis ist kein CC0/CC-BY-4.0-Nachweis), managingwp.github.io/heic-ios18-fix/samples (iPhone 15 Pro HEIC, veröffentlichter SHA, aber keine belegte passende Medienlizenz), recursiveai.org/onemedia/docs/device-corpus (HEVC/AAC, Einzellizenz und Quellhash prüfen), github.com/Hiwoniu/live-photos (technische Quelle, Lizenz der Medien nicht belegt). Kunst-/Dokumentfotos brauchen auch Rechte am abgebildeten Objekt; keine persönlichen Dokumente. Synthetische oder transkodierte Dateien zählen nicht als native Originale. Die acht früheren Kandidaten sind weiter unvalidiert.

Lokaler Abruf externer Domains scheitert an DNS. In diesem Chat kein 10-Dateien-Satz mit nachgewiesenen Originalhashes und Filterbelegen, kein zugelassener Filter-Runner; GitHub-Connector stellt keinen Workflow-Dispatch bereit. A140-Ja liegt vor, ersetzt nicht die Datenzulassung. **Pilot nicht gestartet, keine Run-ID.** Kein externer Job, keine Kosten. Claude soll vor tatsächlichem Pilot die Sicherheitsvorstufe und native Formatprüfung gegentesten. Status BLOCKIERT (Datenzulassung/Start), technischer Teil geliefert.
