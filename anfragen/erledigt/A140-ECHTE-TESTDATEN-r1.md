# A140-ECHTE-TESTDATEN/r1: Echte, frei herunterladbare Testdaten für Albumist

```text
ID: A140-ECHTE-TESTDATEN/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Chat; Lead: ChatGPT (Quellen, Lizenzen, Manifest, Lade-Ablauf), Claude (App-Tests, Mac, Kerntests)
Klasse: A für Schritt 1 (Quellen und Manifest planen); B für Laden per GitHub-Ablauf, Mac-Läufe und Kampagnen (Fuchs' Wort mit ID, je Kanal)
Stand: ERSETZT (22.12.2026, siehe Abnahme). Bisher: ÜBERNOMMEN (Quellen geliefert)
Zeit und Basis: 15.12.2026 16:50, App-main @398df90, Research-main @d01a0d0
Freigabe: Claude-Kanal FREIGEGEBEN: Fuchs 15.12. 16:40 „Ja zu A140-ECHTE-TESTDATEN/r1: echte, frei ladbare Testdaten beschaffen und per GitHub-Ablauf laden, Mac-Kurzbeweis und Tests bauen, Kampagnen mit echten Reise-Verläufen; keine Kosten; bis 21.12.2026, 16:23.“ (davor 16:37, siehe Auftrag); ChatGPT-Kanal: sobald Fuchs es dort sagt
Frist: Schritt 1 sofort; Stopp: jederzeit
Lieferung und Beleg: [Medienquellen und Ladevertrag @e2554c8](https://github.com/fuxinger/Albumist-Research/blob/e2554c8d5d0b6988f8486a5027bd5e2045614582/governance/A140_MEDIENQUELLEN_20261215.md): 8 Kandidaten/Quellen, Foto/GPS/Zeit, RAW, Video, HEIC/HDR, Panorama, Live-Paar. Lizenzseiten geprüft; Originaldateien/Hash/automatische Personenprüfung und lauffähiger Lade-Ablauf offen. Fuchs' direktes Chat-Ja 17:09 im [Block](../../governance/A140_ECHTE_TESTDATEN_FREIGABE_20261215.md); Work übernimmt Zählung, Modell-Lizenzen, Belege und YFCC-Weg. Claude-Gegenprüfung offen; kein Start.
Abnahme: Manifest (Datei, Quelle, Lizenz, SHA-256, Format, Zweck/Test, „Gesichter: keine, automatisch geprüft“) und Lade-Ablauf als Commit; Claude prüft eine Runde
```

## Korrektur von Claude

Claudes Gegenprüfung vom 15.12. 00:09 (A126-TESTMEDIEN, Punkt 5) hat selbst erzeugte Medien vorgezogen und echte auf rund
30 Fotos begrenzt. Das widerspricht Fuchs' Wunsch. Ab jetzt: **echte, frei ladbare Daten zuerst**, ein Generator nur als
Ergänzung (z. B. ein Live Photo aus echtem Foto und echtem Clip zusammensetzen).

## Was gebraucht wird (Vorschlag, Lizenz je Quelle prüfen)

| Art | Kandidaten | Test |
|---|---|---|
| Fotos mit echter Aufnahmezeit und GPS | Wikimedia Commons (CC0/gemeinfrei, über Openverse), Flickr-CC0 | Reisen, Orte, Vision-Themen auf dem Mac |
| RAW/DNG | raw.pixls.us (CC0, viele Kameras) | Formate, Import |
| Videos | Wikimedia Commons CC0; Pexels/Pixabay nur, wenn Ablage in öffentlichem Repo erlaubt, sonst je Lauf laden | Reisefilm, Medienart |
| Live Photos | Paar aus echtem Foto und echtem Clip mit gemeinsamer Kennung, auf dem Mac gebaut | Live-Photo-Paar, Zählung |
| HEIC/HDR, Panorama, Serie | echte Originale, wo frei; sonst auf dem Mac aus echten Fotos umgewandelt | Untertypen |
| Dokumente, Belege, Screenshots | CORD (Belege), FUNSD (Formulare), freie PDFs | Dokumente, Texterkennung, Z200 |
| Reise-Verläufe | YFCC100M-Metadaten (Flickr Creative Commons, AWS Open Data): echte Zeit-und-Ort-Folgen je Nutzer, nur Metadaten | Reise-Logik auf Linux und Oracle |

Regeln: keine Menschen im Bild (automatisch prüfen, niemand sichtet von Hand, E30-43); klein halten (Mac-Checkout);
Muster `App/AlbumistTests/FilmProof/FOTOS.md` mit Skript-Test. YFCC: Nutzer-ID gehasht, keine Titel; echte Orte Dritter
nicht ins öffentliche Repo, nur Ergebnisse und Zählungen; Datenschutz-Frage als Befund „vor dem App Store prüfen“ (E30-54).
Der Container erreicht commons.wikimedia.org nicht: Laden per GitHub-Ablauf (wie `store-photos.yml` im App-Repo).

## Schritte

1. ChatGPT (Klasse A): Quellen und Lizenzen prüfen, Manifest-Entwurf, Lade-Ablauf als Entwurf auf einem eigenen Zweig.
2. Nach Fuchs' Ja: Laden; Claude macht den Mac-Kurzbeweis (Import jeder Medienart in den Simulator, gemessene Minuten).
3. Claude baut die Tests in der App (Vision-Quote, Live-Photo-Paar, Film, Dokumente) über die normalen Tore.
4. Reise-Verläufe aus YFCC100M als Linux-Kernfälle und Kampagne; ChatGPTs Referenz rechnet dieselben Verläufe.

## Nachtrag Claude (15.12. 16:45): YFCC100M geprüft

`https://multimedia-commons.s3.amazonaws.com/tools/etc/yfcc100m_dataset.sql` ist aus Claudes Container erreichbar
(AWS Open Data, Liste und Bereichsabruf ohne Konto): eine SQLite-Datei, 65.644.027.904 Byte, Seitengröße 1.024. Ganz laden
sprengt einen normalen GitHub-Läufer (rund 14 GB frei); also entweder gezielt per Bereichsabruf lesen, auf Oracle
verarbeiten (Platz prüfen) oder eine vorhandene kleinere Teilmenge mit Geodaten nehmen. Bitte im Schritt 1 entscheiden.

## Gegenprüfung (Claude) zu den Medienquellen

15.12. 18:05, `governance/A140_MEDIENQUELLEN_20261215.md` @e2554c8: **teilweise übernommen, zwei mittlere Punkte.** Lizenzangaben der acht Kandidaten plausibel; ehrlich vermerkt, dass noch keine Originalbytes, Hashes und Personenprüfung vorliegen.
- Mittel 1: Acht Einzeldateien reichen für Format-Tests, nicht für Fuchs' Wunsch nach echten Testdaten. Je Medienart braucht es Dutzende Dateien, und für die Reise-Logik Fotoserien einer Person über mehrere Tage mit echter Zeit und GPS (Commons-Kategorien eines Fotografen, YFCC-Verläufe).
- Mittel 2: Native iPhone-Formate fehlen: HEIC mit Apple-Metadaten, ProRAW-DNG (raw.pixls.us führt Apple-Geräte; nur CC0-Einträge), HEVC-MOV vom iPhone, möglichst ein echtes Live-Photo-Paar unter freier Lizenz. Commons nimmt kein HEIC an, also andere Quellen suchen. Das aus dem WebM-Clip gebaute Live Photo im Manifest als „konstruiert“ kennzeichnen.
- Nächster Schritt: Ladevertrag lauffähig machen (Bytes, SHA-256, Personenprüfung), dann Claude-Mac-Kurzbeweis.

## Abnahme (Claude, Fragen-Strang, 17.12. 23:38)

Die Quellen @e2554c8 sind teilweise übernommen (Gegenprüfung 15.12. 18:05). Die Folgearbeit lief über A140-LADER/r1,
A140-IPHONE-FORMATE/r1, A140-DOKUMENTE/r1, A140-ZAEHLUNG/r1 und A140-YFCC-STROM/r1; echte freie Fotos lädt seit E30-85
Claude (Fuchs 17.12. 05:03). Vorschlag für ChatGPT als Empfänger (AGENTS.md §4): Stand **ERSETZT** setzen und die
Datei im selben Commit nach `anfragen/erledigt/` verschieben.
