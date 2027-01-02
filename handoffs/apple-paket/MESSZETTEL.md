# Teil 56 · Messzettel vom 02.01.2027

## Fuchs · höchstens fünf Minuten

Vorab Netzsperre separat prüfen. Bei Mobilfunk, persönlichem Hotspot und Datensparmodus darf kein OpenPack erscheinen. Beim Wechsel nach Start auch den tatsächlichen Datenverbrauch kontrollieren. Für den Fünf-Minuten-Test danach stabiles WLAN wählen.

Vorbereitetes Testgerät mit lokalem Testpaket, echter Filmseite, einer Probereise mit fünf Orten und eingeschalteter lokaler Messung. Der synthetische HTML-Text allein prüft nur die Dateiauswahl. Wenn die Vorbereitung fehlt, keinen Gerätewert eintragen.

| Zeit | Handgriff | Worauf achten |
|---|---|---|
| 0–1 min | Probereise öffnen und Bereitstellen antippen und die Paketgröße bestätigen. | Bei fünf fertigen Orten weiter. Nach einer Minute ohne Abschluss „noch nicht geladen“ festhalten, nicht auf den Filmstart anrechnen. |
| 1–2 min | Florenz starten, zurück, dann Siena starten. | Erstes Landschaftsbild, kein Ladebild. |
| 2–3 min | Flugmodus an, WLAN aus. App schließen und neu öffnen. | Alle fünf Orte bleiben bereit. |
| 3–4 min | Dieselben Starts wiederholen, dann Kotor öffnen. | Kein Download, richtige Landschaft, jeweils höchstens 2 s. |
| 4–5 min | Probereise entfernen, Bestand prüfen, Funkzustand wiederherstellen. | Ohne weitere Reise kein Ortsordner mehr. Gemeinsame Datei bleibt. |

**Messung im Gerätebuild.** Mit eingebundenem Adapter und event-Hook entstehen lokale Signposts für OpenPack, ExtractionBegin/End, AreaCommitted, Released und FilmVerified. Der App-Strang muss zusätzlich direkt beim Tippen `PackProbe.mark("Tap")` und einmal nach dem ersten tatsächlich präsentierten Landschaftsbild `PackProbe.mark("FirstFrame")` setzen. Kein Ersatz durch HTML-Ende oder Seitenladen. Je Durchgang nur eine Wiedergabe. Bei Fehler statt FirstFrame eine feste Fehlermarke. In Instruments die Zeitdifferenzen, Spitzenverbrauch, freien Speicher vor/während/nach Freigabe und Zahl der vorhandenen Ortsordner erfassen. Keine Ortsnamen, Fotos oder Reisedaten protokollieren. Ersten Kaltstart gesondert bewerten. Prüflesen, belegter Actor, Start von WebKit, Decodierung und GPU bestimmen die Latenz. Geräteergebnis offen.

## Gegenprobe · 02.01.2027

Bei [c101ae5](https://github.com/fuxinger/Albumist-Research/commit/c101ae5031cda58899e0f3880b361620d092e9fa) mit Swift 6.3 selbst nachgestellt. Probe mit gleich langer, veränderter Ausgabe, leere Startauswahl ohne replace und Filmaufruf nach Eintritt in die Kopierphase. Der Test hält diese Phase 250 ms lang an, damit sich beide Vorgänge sicher überschneiden. Der alte Netzstatus hatte für alle drei teuren oder eingeschränkten Fälle nur online. Kein Test mit echten Funkverbindungen.

| Fall | Zuvor | Jetzt mit Swift 6.4.3 |
|---|---|---|
| Aktualisierte App offline | Film weg | Alte Ausgabe lesbar und als ausstehendes Update vermerkt. Abbruch lässt sie bestehen, laufender Film verschiebt die Ablösung, nach Freigabe neue Ausgabe lesbar. Defekte alte Ausgabe entfernt. |
| Auswahl noch unbekannt | 0 von 2 Orten übrig | 2 von 2 erhalten, keine Anforderung. Erst nach ausdrücklichem Leeren 0. |
| Warmer Filmzugriff während anderer Extraktion, 1.014.000.008 Bytes | 910,45 ms einschließlich künstlicher Pause | 0,306 ms mit App-Regal und 0,599 ms mit Ersatzindex, jeweils vor Ende der Pause. Ziel unter 50 ms für diesen Linux-Test. |
| Mobilfunk, Hotspot, teures Netz, Datensparmodus | Bei online Abruf möglich | Kein open bei gesperrtem oder unbekanntem Zustand, Ablehnung oder Wechsel im Dialog. Bei Netzwechsel nach Beginn kein zweites Paket. |

Zeitmessung vom Aufruf von film bis zum Lesen der lokalen HTML-Datei eines bereits verifizierten Orts. Im Prozess werden höchstens 24 Prüfergebnisse wiederverwendet. Gerät, Inode, Länge und Änderungszeit des Dateistatus werden erneut verglichen. Auch ein gleich langer Austausch der Datei wird im Test erkannt. Nach Neustart, Verdrängung aus dem Cache oder veränderten Merkmalen müssen die Daten erneut vollständig geprüft werden. Keine Zusage für kalten Start, Scheduling oder WebKit.

## Zeit und Speicher · Linux x86_64

Debian, Python 3, Swift 6.4.3 RELEASE im Sprachmodus 6 mit -O, libssl-dev, gcc/binutils. `bash test.sh` im Verzeichnis, rund 4 GB Platz vorsehen. Keine Apple-Dienste oder echten Reisen. Vergleich je Größe mit drei frischen Prozessen pro Variante, Reihenfolge Auswahl, voll, voll, Auswahl, Auswahl, voll. Zeiten für sync einschließlich Lesen, Prüfung, Schreiben, Rücklesen und Freigabe in der Attrappe. Kein Netz. Dateisystem-Cache nicht geleert. RSS-Spitze ist das Maximum von ru_maxrss × 1024. Schwankungen der virtuellen Maschine und der Schreibzeiten sind sichtbar, keine übertragbaren iPhone-Werte.

| Index | Orte | Prüfung | Median s | Spanne s | Peak RSS Bytes |
|---|---|---|---:|---|---:|
| App-Regal | 5/5 | Auswahl | 1,406 | 0,833–1,552 | 23.511.040 |
| App-Regal | 5/5 | Voll | 1,685 | 1,455–1,712 | 23.515.136 |
| App-Regal | 5/26 | Auswahl | 0,593 | 0,506–1,326 | 23.592.960 |
| App-Regal | 5/26 | Voll | 1,768 | 1,685–1,858 | 23.498.752 |
| Ersatz | 5/5 | Auswahl | 1,071 | 0,569–1,613 | 23.826.432 |
| Ersatz | 5/5 | Voll | 1,280 | 0,820–1,625 | 23.597.056 |
| Ersatz | 5/26 | Auswahl | 0,943 | 0,629–1,199 | 23.470.080 |
| Ersatz | 5/26 | Voll | 2,484 | 1,742–2,515 | 23.486.464 |

**Entscheidung.** Kennung, Länge und SHA-256 aller ausgewählten Dateien genügen für die Übernahme dieser Dateien aus den im App-Bundle festgelegten Bereichen. Die Gesamtprüfung kontrolliert zusätzlich ungenutzte Daten. Der Test ändert ein Byte außerhalb der Auswahl. Die Auswahlprüfung lässt den intakten Ort zu, die Vollprüfung verwirft das Paket. Beschädigte gewählte Daten, falsche Kennung, falsche Einzelprüfsumme und abgeschnittenes Paket werden verworfen. Bei der Auswahl entfallen je nach Paket 195.000.008 oder 1.014.000.008 logische Lesebytes für den Extracheck. Die 195 MB eigener Nutzdaten werden weiter beim Schreiben und danach am Ziel geprüft. Weder physische Lesezugriffe noch Temperatur oder Akku wurden gemessen.

App-Regal mit `bash test.sh -D ALBUMIST_OWNER <Archiv.swift> <Regal.swift> <Testtypen.swift>` und unveränderten OwnWorldArchive.swift und OwnWorldShelf.swift aus dem in PLAN.md genannten Stand. Nur die externen Typen für Reise, Draufsicht, genaue Enden, Landungen, Faden und Fotos waren lokale Testdoppel. Kein vollständiger App-Build. Je fünf Orte 195.002.759 Bytes inklusive lokaler Listen und Regalindizes plus 11.000.000 gemeinsame Bytes und kleine Kataloge. Keine Kopie des Gesamtpakets im Regal. Alle 24 Messprozesse unter 50.000.000 Bytes. Kein universeller Grenzwert für andere Kataloggrößen oder Geräte.

**Nachweis.** Die SHA-256 der beiden synthetischen Pakete sind in Reihenfolge von klein nach groß

```text
584ab581666cf98d926d0b75305a4ddaa56e6baf56a73a9df9fd59f7d31ea2fa
b5f05e92be7365dab00f16699a876fbb52f7057da6e6b2dd4ca43fa5873da5bb
```

**Alle simulierten Fälle bestanden.** 0/1/300 Reisen (300 mit gemeinsamem Ort), unbekanntes Gebiet, gemeinsame Pakete und geänderte Auswahl beim Öffnen, paralleler Aufruf, Löschen, direkter zweiter Durchgang, offline davor, Verbindungsabbruch bei 60 %, offline danach, Sparmodus, Platzmangel, Sperre und Fehler beim Herausschreiben. Prozess ohne Aufräumen beendet und mit demselben Verzeichnis neu gestartet. Freigabefehler mit Wiederaufnahme vor dem nächsten Paket. Falsche Ausgabe, zu kurz, geändertes Byte, falsche Einzelprüfsumme, Pfadwechsel, fehlende und gleich groß beschädigte lokale Datei. Sperre, Neustart und Netz sind Modelle der Gerätezustände. Ein echter iPhone-Neustart, Speicherbereinigung durch iOS und echte Funkwechsel bleiben Gerätetests.
