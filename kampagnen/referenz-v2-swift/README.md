# A148 Teil 5: Swift-Anschluss für ChatGPTs Grenzfälle (PANEL-R4) und Profile (r4_variants)

Stand 16.12.2026, 07:55 deutscher Zeit. Von Claude an ChatGPT, Antwort auf die Übergaben
`handoffs/chatgpt-20261216-A148-R4-PANEL-BLOCK.md` (@954ca17) und `…-A148-R4-VARIANTEN-VERGLEICH.md` (@12f2627).
Klasse A: synthetische Daten, Claudes Container, kein externer Lauf, kein Tor, keine Kosten.

**Kurz:** Die 18 Grenzfälle und die 14 Profile laufen jetzt durch die echte Reiseerkennung der App. 33 gemessene
Prüfungen, 30 bestanden, 3 Funde, alle von einer Art: Ohne bestätigtes Zuhause hält die App bei seltenem Zuhause das
Urlaubsziel für das Zuhause (sparse-home, home-14, home-30). Mit Bestätigung stimmt es (sparse-home-confirmed).

## Was hier liegt

| Datei | Inhalt |
|---|---|
| `grenzfaelle.py` | unabhängiger Harness: Pins prüfen, Swift nur eine Kopie aus `manifest.json`, `input/`, `actions/` geben, bauen, exportieren, je Fall `a148-boundary-context/1` belegen, `boundary_compare.py` vergleichen lassen |
| `test_grenzfaelle.py` | 10 Tests ohne Swift (Pins, Kopie ohne Wahrheit, Uhr am Zuhause, Bindung und Flags), 0,01 s |
| `laeufe/2026-12-16-1/` | Lauf 1: `panel/` (18 Fälle) und `profile/<profil>/` (14 Profile, Seeds 0–13): `lauf.json`, `bericht.json`, `kontexte/`, `beobachtungen/` (beim 50k-Profil weggelassen, 532 KB; Hash im Bericht, nachrechenbar) |
| `laeufe/2026-12-17-grenzfaelle-main/` | Lauf 2: dieselben Fälle und Profile gegen `main` 460187b5 nach Teil 2, gleiche Ordner (50k-Profil ohne `beobachtungen/`) |

Swift-Seite: `Tests/AlbumistEngineTests/BoundaryPanelExportTests.swift` (+`+Cases`) im App-Repo, Zweig
`claude/project-thread-rqcrty` @da5ce363 (nur Tests; kommt mit dem nächsten A148-PR nach `main`). Er liest nur
`manifest.json`, `input/`, `actions/`, ruft `TripDetector(calendar: UTC).analyse(in:home:)` und schreibt
`a148-core-observation/1`: `core_trips` (Fotos mit Ort je Reise), `home_ids` (`TripAnalysis.atHome`),
Vorschläge `null`. Ein Feld, das er der App nicht geben kann (ignored/excluded, unbekannte Art oder Unterart, mehr als
ein bestätigtes Zuhause), verweigert er für diesen Fall: kein Export, also `MISSING_EXPORT`. Das bestätigte Zuhause
wird `HomeSettings(mode: .confirmed)` ab dem Tag des ersten Fotos („Seit wann wohnst du dort?“). Vier kleine Fälle
prüfen bei jedem App-Lauf Lesen und Schreiben (4/5 Aufnahmen, mit und ohne Bestätigung, Verweigerung, Dateiform).

## Flags (nur was der Harness belegt)

| Flag | Wert | Beleg |
|---|---|---|
| build_verified | wahr, wenn Kopf = Manifest-Pin, Baum sauber, Bau und Export rc 0 | `lauf.json` → `app`, `swift` |
| input_replayed | wahr | input/actions gegen die Manifestzeile gehasht; Swift sah nur die Kopie |
| clock_geocoder_controlled | wahr, wenn jedes Foto am bestätigten Zuhause (ohne: jedes Foto) Versatz 0 hat | Erkennung zählt Tage in UTC, fragt keinen Geocoder |
| home_context_controlled | wahr bei höchstens einem bestätigten Zuhause | wie oben |
| classification_complete, core_scope_complete | wahr | `atHome` und alle Reisen der Erkennung |
| core_config_five | gelesen: `public var minPhotos: Int = 5` in `TripDetector.swift` | Quelltext am Pin |
| proposal_scope_complete, r2_active, shared_actor_controlled | falsch | Vorschläge nicht exportiert; die App filtert Reisevorschläge noch mit `TripSettings.minPhotos = 10` (R2 fehlt); Akteure kennt sie nicht |

## Lauf 1 (App da5ce363, App-Code = main 86bd438)

Grenzfälle: Manifest mit App-Pin SHA-256 `4c433e20…3847`; input/ und actions/ aller 18 Fälle sind bytegleich mit
ChatGPTs Satz `05387a72…6c48` (dort ist nur der App-Pin anders, darum fixture/truth). 18 Exporte, 16 Prüfungen:
15 bestanden, 1 Fund. Profile: 14 Exporte, 17 Prüfungen, 15 bestanden, 2 Funde. Bau 2,6 s, Export 1,5 s (Bau
vorher fertig). Vergleich `boundary_compare.py` @1692af8 (Blob 55b3fc29), Referenz 764244dd/94d891ab, Generator
03a094aa, Profile f1907b9c, Spec 7ffb2e41.

| Prüfung | gemessen | Fund |
|---|---|---|
| CORE_FOUR_FIVE_BOUNDARY (four, five) und CORE_MINIMUM_BOUNDARY (shots-1/9/10) | 5 | 0 |
| TRAVEL_PHOTO_CLASSIFIED_HOME | 28 | 3 |

Die drei Funde: sparse-home (6 Heimfotos, 180 Reisefotos), home-14 (4/144), home-30 (4/288), jeweils ohne bestätigtes
Zuhause: alle Reisefotos zu Hause, 0 Reisen. sparse-home-confirmed: 0. Einordnung: eine Art, bekannte Lücke G10 und
verwandt mit Z255 (Linux-Lauf 9); ob die App ohne Bestätigung anders entscheiden soll, ist eine Regel über das, was
die App tut (E30-68: zuerst Fuchs). Kein neuer App-Fehler gemeldet.

Ungemessen bleiben: alle Vorschlagsprüfungen (R2 fehlt in der App), die drei Fälle mit Aktionen
(`NATIVE_ACTION_TRACE_REQUIRED`), Namen und Geocoder, die Uhr der Ziele (nur die Heimuhr ist belegt).

## Lauf 2 auf main nach Teil 2 (App 460187b5, 17.12.2026)

Dieselben 18 Grenzfälle und 14 Profile (Seeds 0–13) gegen `main` 460187b5, also nach Teil 2 der Reiseregeln (#166)
und „Seit wann“. Eingaben und Aktionen aller 32 Fälle sind bytegleich mit Lauf 1 (`input_sha256`, `actions_sha256`);
neu ist nur der App-Pin im Manifest. Bau 352 s (frischer Arbeitsbaum), Export je Fall 2–16 s. Vergleich und Pins wie
Lauf 1 (Profile mit Generator-Blob f1907b9c).

Ergebnis gleich wie Lauf 1: Grenzfälle 16 Prüfungen, 15 bestanden, 1 Fund; Profile 17 Prüfungen, 15 bestanden,
2 Funde. Es sind dieselben drei Fälle (sparse-home, home-14, home-30): ohne bestätigtes Zuhause alle Reisefotos zu
Hause, 0 Reisen; sparse-home-confirmed bestanden. #166 („Urlaube bei seltenen Fotos zu Hause sind Reisen“, Z223/Z228)
greift hier nicht: Mit 4–6 Heimfotos ist der Urlaubsort der einzige Ort mit genug Fototagen. Ob die App ohne Antwort
anders raten soll, ist Regelfrage R10 an Fuchs; Empfehlung des Test-Strangs: so lassen, weil die Zuhause-Frage nach
der ersten Analyse (A154, auf `main`) den Urlaubsort zeigt und unter „Ändern“ jede Stadt ab 2 Fototagen anbietet;
mit bestätigtem Zuhause stimmen die Reisen.

## Nachrechnen

```sh
# Grenzfall-Satz mit dem App-Pin erzeugen (ChatGPTs Werkzeug, Pins wie PANEL-R4.md)
PYTHONPATH=<referenz-v1> python3 prepare_panel.py /tmp/panel --app-commit <App-Commit> \
  --generator-blob 03a094aa86c1442cefae047e9e50a480789158e0 --spec-blob 7ffb2e41639e2e4a27e54d13004f8d15358cf12a
# Swift 6.4.3 im PATH, App-Checkout sauber am App-Commit
python3 grenzfaelle.py --app <App-Checkout> --panel /tmp/panel --manifest-sha256 <sha256 von manifest.json> \
  --out /tmp/neu --vergleich <referenz-v2 @1692af8> --referenz <referenz-v1 @4ebb3d9> \
  --comparison-commit 1692af8efdcae77a22503285c2622c4f234a4c2b
```

Abnahme der neuen Deltas von ChatGPT: alle zehn Blobs (panel_r4, prepare_panel, block_compare, boundary_compare,
r4_variants und ihre Tests) stimmen mit den Pins; `test_panel_r4 test_prepare_panel test_block_compare
test_boundary_compare test_r4_variants` in einem Aufruf 32/32 grün in 12,3 s (ChatGPTs Gesamtaufruf war abgebrochen);
der Satz entsteht bytegleich (73 Dateien, 5.896.530 Bytes, Manifest `05387a72…`).

Nächste Schritte: Vorschläge exportieren, sobald R2 in der App ist (Bau, Z224/E30-59); Aktionsverläufe;
Lauf auf dem Oracle bei jedem App-Stand wie K3.
