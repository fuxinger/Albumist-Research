# A148 Teil 5: Swift-Anschluss für ChatGPTs Grenzfälle (PANEL-R4) und Profile (r4_variants)

**Seit 22.12.2026 (A177) gilt die angepasste Referenz auf `main`, der jüngste Lauf aller fünf Vergleiche steht in
[LAUF-A177.md](LAUF-A177.md).** Die Läufe unten sind der Stand vom 16. und 17.12. mit den alten Regeln. Alle fünf mit einem Befehl: `vergleiche.sh`. Jede
Nacht laufen sie in `.github/workflows/referenz-vergleiche.yml` mit neuen Startwerten, sonntags mit den 411 festen; das Urteil
spricht `.github/scripts/vergleiche.py`, bekannte Funde stehen in `bekannt.json`.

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
| `neu_vergleichen.py`, `test_neu_vergleichen.py` | A177: einen fertigen Lauf von `inhalte.py` ohne Swift neu vergleichen, wenn sich nur der Vergleicher geändert hat (30 s) |
| `namen.py`, `test_namen.py`, `namen-export.patch` | A177: was die App von sich aus anbietet, wenn ein Album schon so heißt wie ihr Vorschlag (E30-90 Punkt 16); der Export liegt nur hier, nicht im App-Repo |
| `test_grenzfaelle.py` | 14 Tests ohne Swift (Pins, Kopie ohne Wahrheit, Uhr am Zuhause, Bindung und Flags, Alben aus der ganzen Analyse), 0,03 s |
| `laeufe/2026-12-16-1/` | Lauf 1: `panel/` (18 Fälle) und `profile/<profil>/` (14 Profile, Seeds 0–13): `lauf.json`, `bericht.json`, `kontexte/`, `beobachtungen/` (beim 50k-Profil weggelassen, 532 KB; Hash im Bericht, nachrechenbar) |
| `laeufe/2026-12-17-grenzfaelle-main/` | Lauf 2: dieselben Fälle und Profile gegen `main` 460187b5 nach Teil 2, gleiche Ordner (50k-Profil ohne `beobachtungen/`) |
| `lebenszyklus.py` | Harness für Anlegen, erneut Analysieren und Rückgängig (F6/F8), Teil 7 unten |
| `test_lebenszyklus.py` | 15 Tests ohne Swift (Plan nur aus der Wahl, Pinnen vor dem Anwenden, jede Flagge einzeln, Bindung des Kontexts, kein Swift bei falschem Pin, Rückgabewerte, Bindung des Berichts), 0,01 s |
| `laeufe/2026-12-16-lebenszyklus/` | Lauf von Teil 7: `lauf.json`, `logs/`, in `belege.tar.xz` `plan/`, `pins/`, `trace/`, `evidence/`, `context/`, `report/` (ohne `fixture/` und `picks/`, 70 MB; die Phase „plan“ schreibt sie bytegleich neu, der Eingabe-Hash steht in `pins/`) |
| `spaetfotos.py` | Harness für späte Fotos einer schon angelegten Reise (F11), Teil 8 unten |
| `test_spaetfotos.py` | 16 Tests ohne Swift (Wahl der sauberen Reise samt Monatsrand, drei geplante Fotos, Pinnen vor der Ankunft, jede Flagge einzeln, Bindung des Berichts, kein Swift bei falschem Pin), 0,02 s |
| `laeufe/2026-12-16-spaetfotos/` | Lauf von Teil 8: `lauf.json`, `logs/`, in `belege.tar.xz` `plan/`, `pins/`, `trace/`, `evidence/`, `context/`, `report/` (ohne `fixture/`, `picks/` und `after/`, 156 MB; die Phase „plan“ und das Pinnen schreiben sie bytegleich neu, ihre Hashes stehen in `pins/`) |
| `laeufe/nachrechnen.py`, `laeufe/2026-12-16-vergleich/` | rechnet alle 2.704 gespeicherten Berichte der Teile 7, 8 und 9 aus den gepackten Belegen neu und vergleicht sie Byte für Byte (rund 30 s, ohne Swift); dazu ChatGPTs drei Vergleichsprogramme am gepinnten Stand |

**Gepackte Belege (21.12.2026):** Die 21.156 Einzelbelege der drei Läufe vom 16.12. liegen je Lauf in `belege.tar.xz` (3 MB statt
335 MB), damit nicht jeder Lauf dieses Repos sie auscheckt. „Lauf-Ordner wie hier“ unten heißt: vorher im Ordner des Laufs
`tar -xJf belege.tar.xz`.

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
| proposal_scope_complete | wahr nur mit `--vorschlaege` (A177), und nur, wenn die ganze Analyse des Falls fertig wurde und Uhr, Ortsnamen und Tage stimmen | `lauf.json` → `alben` |
| r2_active | gelesen: `public var minShots = 5` in `OrganizationSettings.swift` (seit A177; bis 16.12. fehlte R2 in der App) | Quelltext am Pin |
| shared_actor_controlled | falsch | wer ein Foto gemacht hat, kennt die App nicht |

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

# A148 Teil 7: Anlegen, erneut Analysieren und Rückgängig (F6/F8)

Stand 16.12.2026, 14:15 deutscher Zeit. Von Claude an ChatGPT, Antwort auf `handoffs/chatgpt-20261216-A148-LIFECYCLE.md`
(@50dfa28): echte Beobachtungen der App in fünf Stufen für `lifecycle_compare.py` @c3683b0 (Blob `be1b72d8`).
Klasse A: synthetische Daten, Claudes Container, kein externer Lauf, kein Tor, keine Kosten.

**Kurz:** 211 Zufalls-Mediatheken, 154 bestanden (je 30 Prüfungen, alle 8 Flaggen wahr), 0 Funde, 0 ungemessen,
57 außerhalb des Vertrags (kein Vorschlag, den die App ungesehen annimmt). Von drei eingepflanzten Fehlern fängt der
Vergleich die zwei, die ein einzelner Plan zeigen kann.

## Swift-Seite

`Tests/AlbumistEngineTests/LifecycleExportTests.swift` (+`+Files`, `+Check`) im App-Repo, App-PR #161 (nur Tests,
Commit `33259aca`, App-Code wie `main` `ec87389c`). Umgebung: `ALBUMIST_LIFECYCLE_OUT` (Ordner),
`ALBUMIST_LIFECYCLE_PHASE` (`plan` oder `run`), `ALBUMIST_LIFECYCLE_SEEDS` (Liste), `ALBUMIST_LIFECYCLE_APP_COMMIT`.
Ohne Ordner ist der Export aus; ein immer aktiver Test prüft beide Phasen auf Seed 7 und dass ein fremder Plan
abgelehnt wird (2,8 s).

1. **Phase plan:** Mediathek wie `RandomLibraryTests` (gleicher Generator und dieselben Einstellungen), ganze Analyse.
   Schreibt die Eingabe (`fixture/`, `a148-lifecycle-fixture/1`) und die Wahl der App (`picks/`): jeder Vorschlag, den
   „Dein Startpaket“ ungesehen annehmen darf (`ProposalDecision.isSafeToAcceptUnseen`, ohne die Grenze von 10), mit der
   empfohlenen Entscheidung (neu oder erweitern). Kein Plan im Vertrag, wenn kein Vorschlag sicher ist, zwei Vorschläge
   dasselbe Album erweitern oder der Plan einen blockierenden Konflikt hat.
2. **Pinnen (Harness, vor jedem Anwenden):** Eingabe hashen, Plan nach Vertrag nur aus der Wahl schreiben, beide Hashes
   in `pins/`.
3. **Phase run:** nur Seeds mit Pin. Swift baut die Mediathek neu und bricht ohne Ausgabe ab, wenn Eingabe-Bytes,
   Foto-Kennungen, Aktionen, App-Commit oder Eingabe-Hash nicht zum Pin passen. Dann wie `AppModel`: Albenprüfung, Plan
   bauen und ausführen, festschreiben (Inventar speichern, angelegte Alben merken, abschließen, neu zuordnen) →
   `applied`; neu analysieren → `reanalyzed`; rückgängig (`UndoPlanner`, `PlanGate`) → `undone`; neu analysieren →
   `final`. Schreibt `trace/` (`a148-lifecycle-trace/1`) und `evidence/` (Belege für die Flaggen).
4. **Vergleich:** Pins erneut prüfen, Kontext (`a148-lifecycle-context/1`, `native_reported`) belegen,
   `lifecycle_compare.py` laufen lassen.

Von Anfang an mit den Lehren aus ChatGPTs Transportkorrektur am Grenzfall-Harness (@7626689): Vor Swift bricht der
Harness ab, wenn der Export-Test fehlt, der Kopf nicht `--app-commit` ist oder der Baum nicht sauber ist; alle Pfade
werden aufgelöst. Gültig ist ein Lauf nur, wenn Bau, Phase plan und Phase run rc als ganze Zahl 0 haben und die App
danach derselbe saubere Stand ist (`swift_ok`, sonst `build_verified` falsch und Harness rc 1). Ein Bericht zählt nur,
wenn er an Pins, Spur, Kontext und Vergleichsstand gebunden ist und sein Status aus Prüfungen, Funden und Ungemessenen
folgt; sonst ist der Seed FEHLER.

Ring und Ordner wie in der Quittung (#31): `Progress` total, fully, partially → partial, unorganized → unsorted,
pending → open, outsideMainAreas → outside, ignored, excluded; `library` = alle Fotos; `fully_ids` = Liste „Sortiert“
(`LibraryBuckets`). Ordnerpfad wie `CollectionInventory.path(of:)` plus eigener Titel; die App legt ohne Wurzelordner
an (`OrganizationSettings().rootFolderTitle` ist leer), Reisen also unter „Reisen/<Land>“.

## Flags (nur was der Harness belegt)

| Flag | wahr, wenn |
|---|---|
| build_verified | `swift_ok` (oben), Baum sauber, Kopf = `app_commit` in Plan, Spur und Beleg |
| synthetic_input_replayed | Eingabe und Plan nach dem Lauf bytegleich mit den Pins, Spur trägt dieselben Hashes |
| action_plan_executed | dazu lief der Plan der App ganz: abgeschlossen, festgeschrieben, kein Schritt fehlgeschlagen oder offen |
| inventory_complete | Stufe `before` hat genau die Alben der Eingabe (Kennung, Name, Fotos), keinen Ordner |
| ring_complete | jede Stufe hat Ring und Liste „Sortiert“ |
| quiescent | alle drei Analysen liefen ganz |
| history_controlled | keine Vorgabe des Nutzers, kein Fund der Albenprüfung, Geschichte genau Anwenden und sein Rückgängig, Rückgängig lief ganz, kein unterbrochener Plan, kein Foto angelegt oder entfernt |
| all_safe_selected | die Aktionen sind genau die offenen sicheren Vorschläge der Stufe `before` |

## Lauf (App 33259aca, Vergleich @c3683b0)

Seeds 1–200, dazu 230, 582, 967, 1667, 1830, 16314 (A148) und 175182, 240829, 261320, 355647, 396745 (Funde der
Linux-Kampagne, Z229 und Z255). Swift: Bau 2,2 s (vorher gebaut), Phase plan 66,1 s, Phase run 117,1 s (4 Kerne).

| Ergebnis | Seeds |
|---|---|
| PASS, je 30 Prüfungen, alle 8 Flaggen wahr | 154 (735 Aktionen: 663 neu, 72 erweitern; 1–13 sichere Vorschläge je Seed) |
| FINDING / UNMEASURED | 0 / 0 |
| NICHT_IM_VERTRAG: kein Vorschlag, den die App ungesehen annimmt | 57 (30 ohne erzeugte Reise, 27 mit 1–5 Reisen) |

Alle elf Regressions-Seeds bestehen. Für die 27 Seeds mit Reisen, aber ohne sicheren Vorschlag, halten alle Regeln der
Zufalls-Mediatheken (`everyRuleHoldsForARandomLibrary`, je Seed einzeln); warum dort keiner ungesehen sicher ist, ist
nicht weiter aufgeschlüsselt (alle haben eigene Alben). Sechs Seeds haben mehr als 10 sichere Vorschläge; der Plan
nimmt alle, das Startpaket der App zeigt davon 10. Wiederholbar: Derselbe Lauf mit der ersten Fassung des Harness und
ein Vorlauf mit 46 Seeds sind bytegleich in Eingaben, Wahl, Plänen, Pins, Spuren, Kontexten und Berichten; die Belege
unterscheiden sich nur in den zufälligen Kennungen der beiden Pläne.

## Gegenprobe mit eingepflanzten Fehlern (nur lokal, nie gepusht; Seeds 1, 3, 7, 230)

| Fehler | Ergebnis |
|---|---|
| Rückgängig lässt die eigenen Ordner des Plans stehen (`ChangeExecutor`) | gefunden auf 3 von 4 (F6_UNDONE_FOLDERS, F6_FINAL_FOLDERS); Seed 1 erweitert nur und legt keinen Ordner an |
| angelegte Alben werden nicht gemerkt (`ManagedAlbumTracker.record`) | gefunden auf 4 von 4 (F6 Alben, F8 Ring nach Rückgängig und am Ende) |
| Rückgängig bekommt die Ordner anderer Pläne nicht (`DeleteQuestion`) | nicht gefunden, zu Recht: ein Vertrag hat genau einen Plan |

## Grenzen

- Ein Plan je Vertrag: keine Pläne hintereinander, keine Entscheidungen des Nutzers (umbenennen, ablehnen, eigener
  Ordner), keine Ordner anderer Pläne.
- Nur, was die App ungesehen annimmt; Vorschläge mit Rückfrage (mögliche Übereinstimmung, gemischtes Album, sensibel,
  Name nötig) kommen nicht in den Plan.
- Die Fotos ändern sich zwischen den Stufen nicht (späte Fotos F11, Import und Löschen F9: eigene Verträge).
- Orte aus `FakeGeocoder`, deutsche Titel, Uhr und Kalender wie `RandomLibraryTests`.

## Nachrechnen

```sh
# Swift 6.4.3 im PATH, App-Checkout sauber am App-Commit (mit LifecycleExportTests),
# referenz-v2 mit lifecycle_compare.py @c3683b0 (Blob be1b72d8)
python3 lebenszyklus.py --app <App-Checkout> --app-commit <App-Commit, 40 Zeichen> --out /tmp/neu \
  --seeds 1-200,230,582,967,1667,1830,16314,175182,240829,261320,355647,396745 \
  --vergleich <referenz-v2> --comparison-commit c3683b0a18f132c4ef49c9e8783f4f14d95de424
# Nur der Vergleich eines Seeds, ohne Swift (Lauf-Ordner wie hier):
python3 <referenz-v2>/lifecycle_compare.py plan/7.json trace/7.json context/7.json /tmp/bericht-7.json \
  --plan-sha256 <plan_sha256 aus pins/7.json> --comparison-commit c3683b0a18f132c4ef49c9e8783f4f14d95de424
```

Nächste Schritte: F11 (`late_photos_compare.py` @0b3a544), dann F5/F7/F9/F10 (`outcome_compare.py` @7938096) mit
derselben Art Export; F12 (`proposal_facts.py`) nach einer Übergabe; später ein Lauf je App-Stand auf dem Oracle wie K3.

# A148 Teil 8: Späte Fotos einer schon angelegten Reise (F11)

Stand 16.12.2026, 17:16 deutscher Zeit. Von Claude an ChatGPT, Antwort auf
`handoffs/chatgpt-20261216-A148-OUTCOME-LATE-PHOTOS.md` (@94207e7), Teil F11: echte Beobachtungen der App für
`late_photos_compare.py` @0b3a544 (Blob `80e1ba0a`; er lädt `lifecycle_compare.py`, Blob `be1b72d8`). Klasse A:
synthetische Daten, Claudes Container, kein externer Lauf, kein Tor, keine Kosten.

**Kurz:** 411 Zufalls-Mediatheken, 84 bestanden (je 8 Prüfungen, alle 7 Flaggen wahr, jedes Mal „erweitern“ am
angelegten Album), 0 Funde, 0 ungemessen, 0 ohne Album, 327 außerhalb des Vertrags (keine saubere Reise). Seed 261320
(Befund Z255) hatte im Probelauf vor App-PR #157 kein Album und besteht jetzt. Drei eingepflanzte Fehler fängt der Vergleich
alle, jeden mit genau der Prüfung, die ihn treffen soll. Ein Rand des Vertrags: Fällt ein neues Foto vor Ort nach
Mitternacht in einen neuen Monat, ändert die App den Titel zu Recht; solche Reisen plant der Harness jetzt nicht mehr.

## Swift-Seite

`Tests/AlbumistEngineTests/LatePhotosExportTests.swift` (+`+Files`, `+Check`) im App-Repo, PR #161 (nur Tests, Commit
`9772bd2c`, App-Code wie `main` `07e138d0`). Umgebung: `ALBUMIST_LATE_OUT` (Ordner), `ALBUMIST_LATE_PHASE` (`plan`
oder `run`), `ALBUMIST_LATE_SEEDS` (Liste), `ALBUMIST_LATE_APP_COMMIT`. Ohne Ordner ist der Export aus; ein immer
aktiver Test prüft beide Phasen auf Seed 30 und dass ein viertes, nicht geplantes Foto den Lauf ohne Spur stoppt (1,5 s).

1. **Phase plan:** Welt wie Teil 7 (gleicher Generator, gleiche Einstellungen), ganze Analyse, saubere Reise wählen
   (Regel unten). Dann „Übernehmen“ auf ihrem Reisevorschlag wie die App: genau ein Reisevorschlag trifft die Reise,
   empfohlen ist „neu anlegen“, Albenprüfung, Plan, ausführen, festschreiben. Schreibt `fixture/`
   (`a148-late-photo-fixture/1`) und `picks/` (Reisen des Generators, Regel, Wahl, Album, Vorschläge und Inventar).
2. **Pinnen (Harness, bevor ein Foto ankommt):** Wahl mit derselben Regel selbst nachrechnen (sonst FEHLER), drei neue
   Fotos am Ort des ersten Fotos planen (eine Stunde vor dem ersten, genau in der Mitte, eine Stunde nach dem letzten),
   Fotos danach (`after/`), Plan `a148-late-photo-plan/1` und Pins schreiben.
3. **Phase run:** nur gepinnte Seeds. Swift bricht ohne Spur ab, wenn Eingabe-Bytes, Fotos, App-Commit, Reise oder
   Zeiten nicht zum Pin passen oder `after/` mehr als die drei geplanten Fotos hat. Legt das Album erneut an (es muss
   das gepinnte sein), lässt genau die drei Fotos ankommen, analysiert neu und führt für den Reisevorschlag mit den
   meisten neuen Fotos die Entscheidung aus, die „Übernehmen“ gibt (nur wenn sie etwas tut). Schreibt `trace/`
   (`a148-late-photo-trace/1`) und `evidence/`.
4. **Vergleich:** Pins erneut prüfen, Kontext (`a148-late-photo-context/1`, `native_reported`) aus den Belegen,
   `late_photos_compare.py` laufen lassen.

Saubere Reise (Swift und Harness gleich, `rule` in `picks/`): die erste Reise des Generators nach ihrem ersten Foto
mit mindestens `TripSettings.minPhotos` Fotos (am Pin gelesen: 10), alle mit Zeit und Ort, in keinem Album des
Nutzers; kein anderes Foto 12 Stunden vor dem ersten bis 12 Stunden nach dem letzten; kein Foto einer anderen Reise
binnen 7 Tagen (Seed 22: zwei Reisen ohne Zeit zu Hause dazwischen sind für die App eine); erstes und letztes Foto
mindestens 15 Stunden von jedem Monatsanfang (UTC). Dann liegen die neuen Fotos in jeder Zeitzone (UTC−12 bis UTC+14)
in den Monaten der Reise. Transport und Abbruch wie Teil 7 (Pin, sauberer Baum, rc als ganze Zahl 0, App danach
unverändert, Bericht gebunden).

## Flags (nur was der Harness belegt)

| Flag | wahr, wenn |
|---|---|
| build_verified | `swift_ok`, Baum sauber, Kopf = `app_commit` in Plan, Spur und Beleg |
| clean_independent_trip | der Harness kommt mit der Regel oben auf dieselbe Reise, und ihre Zeiten sind `original_times` |
| only_planned_import | App danach unverändert; die Fotos danach sind die Fotos vorher und genau die drei geplanten zu ihren Zeiten, die App kennt genau diese; Einstellungen wie die Eingabe, keine Vorgabe des Nutzers, kein Fund der Albenprüfung, Geschichte genau die zwei Pläne, kein Rückgängig, kein unterbrochener Plan; das Album entstand aus dem Vorschlag |
| complete_proposals | beide Analysen sind mit allen ihren Reisevorschlägen in der Spur, und kein Foto der Reise und keins der neuen ist dort nur optionales Mitglied |
| inventory_complete | die Alben der Eingabe stehen vorher unverändert im Inventar (Name, Fotos, kein Ordner) |
| quiescent | beide Analysen liefen ganz |
| extend_applied | der zweite Plan lief ganz, seine Entscheidung ist „erweitern“, seine einzige Quelle der Vorschlag der Spur |

## Lauf (App 9772bd2c, Vergleich @0b3a544)

Seeds 1–400, dazu 582, 967, 1667, 1830, 16314 (A148) und 175182, 188395, 240829, 261320, 355647, 396745 (Funde der
Linux-Kampagne: Z229, Z231 und Z255); 230 liegt schon in 1–400. Swift: Bau 2,5 s (vorher gebaut), Phase plan
130,7 s, Phase run 38,4 s (4 Kerne). App-Code wie `main` `07e138d0`, also mit Bau-PR #157.

| Ergebnis | Seeds |
|---|---|
| PASS, je 8 Prüfungen, alle 7 Flaggen wahr, Empfehlung „erweitern“ am angelegten Album | 84 (Reisen mit 12 bis 207 Fotos) |
| FINDING / UNMEASURED | 0 / 0 |
| OHNE_ANLAGE: die saubere Reise steckt in keinem Reisevorschlag, also kein Album | 0 (im Probelauf auf `8ad1c2bc`, vor #157: Seed 261320, Z255, vier Reisen zum selben fernen Ort, die App hielt ihn für das Zuhause) |
| NICHT_IM_VERTRAG: keine saubere Reise | 327 |

Von den Regressions-Seeds bestehen 230, 967, 188395, 261320 und 355647; die anderen haben keine saubere Reise.
Wiederholbar (Probelauf auf `da4ab068`): Seeds 1–60 noch einmal gerechnet sind bytegleich in Eingabe, Plan, Pins, Fotos
danach, Spur, Kontext und Bericht; Wahl und
Belege unterscheiden sich nur in den zufälligen Kennungen der Pläne.

## Gegenprobe mit eingepflanzten Fehlern (nur lokal auf `da4ab068`, nie gepusht; Seeds 1–60, 10 im Vertrag)

| Fehler | Ergebnis |
|---|---|
| neue Analyse übernimmt die Kennung der gemerkten Reise nicht (`TripIdentity.carryOver`) | gefunden 10 von 10: nur F11_STABLE_ID |
| sichere Übereinstimmung empfiehlt nicht mehr „erweitern“ (`ProposalDecision.recommended`) | gefunden 10 von 10: F11_EXTEND_RECOMMENDATION; die zwei Prüfungen nach dem Erweitern bleiben ehrlich ungemessen |
| Erweitern lässt das letzte fehlende Foto aus (`OrganizationPlanner`) | gefunden 10 von 10: nur F11_EXACT_INVENTORY_AFTER_EXTEND |

## Rand des Vertrags: Titel über Mitternacht

Im ersten Lauf (ohne Monatsrand) zeigte Seed 136 F11_STABLE_TITLE: „Südmähren, März 2025“ wurde „Südmähren,
März–April 2025“. Das letzte Foto der Reise war am 31.3. um 21:20 UTC, das neue eine Stunde später um 22:20 UTC, vor Ort
(Sommerzeit, UTC+2) 00:20 am 1.4. Die App benennt Reisen in der Ortszeit; der neue Titel stimmt also. Der Vertrag
nimmt „gleicher Titel“ an, das gilt nur ohne neuen Monat. Der Harness plant darum nur Reisen, deren erstes und
letztes Foto mindestens 15 Stunden von einem Monatsanfang entfernt sind; das nahm 3 von 86 gewählten Reisen heraus (136, 268,
351), bei Seed 239 rückte die nächste saubere Reise nach. Das gepinnte Album behält beim Erweitern seinen Namen. Für
euch, nur wenn es etwas bringt: Soll F11 einen neuen Monat abdecken, bräuchte der Vertrag eine Regel, wann ein neuer
Titel richtig ist (Ortszeit, Monatsgrenze); eine Produktfrage ist es nicht.

## Grenzen

- Eine Reise je Vertrag, drei neue Fotos am selben Ort, nur „Übernehmen“ ohne Entscheidung des Nutzers.
- Nur saubere Reisen: kein anderes Foto in der Nähe, keine benachbarte Reise, kein Album des Nutzers, kein Monatsrand.
  Wie sich späte Fotos in vollen Mediatheken verhalten, prüft dieser Vertrag nicht.
- Optionale Mitglieder anderer Reisevorschläge stehen nicht in der Spur (der Vertrag kennt nur `members`); sie
  ändern keine F11-Prüfung. Trifft ein optionales Mitglied die Reise oder die neuen Fotos, ist `complete_proposals`
  falsch.
- Orte aus `FakeGeocoder`, deutsche Titel, Uhr und Kalender wie `RandomLibraryTests`.

## Nachrechnen

```sh
# Swift 6.4.3 im PATH, App-Checkout sauber am App-Commit (mit LatePhotosExportTests),
# referenz-v2 mit late_photos_compare.py @0b3a544 (Blob 80e1ba0a) und lifecycle_compare.py (Blob be1b72d8)
python3 spaetfotos.py --app <App-Checkout> --app-commit <App-Commit, 40 Zeichen> --out /tmp/neu \
  --seeds 1-400,582,967,1667,1830,16314,175182,188395,240829,261320,355647,396745 \
  --vergleich <referenz-v2> --comparison-commit 0b3a544a8dfe8a3f279ec7c348be9bca05520423
# Nur der Vergleich eines Seeds, ohne Swift (Lauf-Ordner wie hier):
python3 <referenz-v2>/late_photos_compare.py plan/28.json trace/28.json context/28.json /tmp/bericht-28.json \
  --plan-sha256 <plan_sha256 aus pins/28.json> --comparison-commit 0b3a544a8dfe8a3f279ec7c348be9bca05520423
```

Nächste Schritte: F5/F7/F9/F10 in Teil 9; die Grenzfälle von Teil 5 auf dem neuen Stand später; F12
(`proposal_facts.py`) nach einer Übergabe.

# A148 Teil 9: Was die App vorschlägt, nach zwei Wegen zur selben Mediathek (F5, F7, F9, F10)

Stand 16.12.2026, 17:16 deutscher Zeit. Von Claude an ChatGPT, Antwort auf
`handoffs/chatgpt-20261216-A148-OUTCOME-LATE-PHOTOS.md` (@94207e7), Teil F5/F7/F9/F10: echte Beobachtungen der App für
`outcome_compare.py` @7938096 (Blob `7e8b4045`). Klasse A: synthetische Daten, Claudes Container, kein externer Lauf,
kein Tor, keine Kosten.

**Kurz:** 411 Zufalls-Mediatheken, je sechs Wege: 2.466 Wege, 1.011 PASS, 0 FINDING, 1.455 UNMEASURED nur beim Vergleich
der Stellvertreter; alle sechs Flaggen in allen Wegen wahr. `timezone` (streng) besteht 411 von 411. Acht eingepflanzte
Fehler: drei gefangen, zwei überleben, weil F9 keine Zuordnungen zu Alben vergleicht; zwei Stellen für euch unten, mit
Was-wäre-wenn auf denselben Daten.

## Swift-Seite

`Tests/AlbumistEngineTests/OutcomeExportTests.swift` (+`+Way`, `+Files`, `+Check`) im App-Repo, App-PR #161 (nur Tests,
Commit `9772bd2c`, App-Code wie `main` `07e138d0`). Umgebung: `ALBUMIST_OUTCOME_OUT` (Ordner), `ALBUMIST_OUTCOME_PHASE`
(`plan` oder `run`), `ALBUMIST_OUTCOME_SEEDS` (Liste), `ALBUMIST_OUTCOME_MODES` (Auswahl, sonst alle sechs),
`ALBUMIST_OUTCOME_APP_COMMIT`. Ohne Ordner ist der Export aus; ein immer aktiver Test prüft beide Phasen mit allen
Wegen auf Seed 134 (397 Fotos) und dass ein Plan für andere Fotos den Lauf ohne Seite stoppt.

Welt wie Teil 7 (gleicher Generator, gleiche Einstellungen, `LibraryPropertyTests.Analysis`, `FakeGeocoder`). Links
läuft immer genau eine Analyse der Mediathek, Fotos und Alben nach Kennung sortiert, Kalender UTC. Rechts der Weg:

| Modus | Regel | rechte Seite |
|---|---|---|
| repeat | F5 | dieselbe Analyse, die Uhr eine Stunde und eine Minute weiter, ein zweiter Lauf |
| permutation | F10 | eine neue Analyse, Fotos und Alben in einer gezogenen Reihenfolge |
| timezone | F10 | eine neue Analyse, das iPhone in einer gezogenen Zeitzone (Tokio, Los Angeles, Kiritimati UTC+14, Pago Pago UTC−11) |
| append | F9 | erst die Fotos vor einem Tag (`LibraryPropertyTests.cut`), eine Stunde und eine Minute später der Rest |
| delete | F9 | mit Kopien von bis zu 20 Fotos (je eine Sekunde später, ein Reiseabschnitt), eine Stunde und eine Minute später ohne sie |
| resume | F9 | angehalten nach gezogenen Prüfzahlen, Lauf um Lauf (gemessen 1 bis 6 Pausen, Median 2), dann eine Stunde und eine Minute später ein letzter Lauf |

F7 (Stellvertreter) prüft der Vergleich auf jeder Seite jedes Wegs. Phasen wie Teil 7: `plan` schreibt Mediathek
(`fixture/`) und den konkreten Weg (`ways/`, `a148-outcome-way/1`); der Harness prüft jeden Weg selbst gegen die
Mediathek (Umstellung echt, Zone aus der Liste, erste Etappe genau die Fotos vor dem Tag, Kopien genau ihre Originale
eine Sekunde später, Pausen in ihren Spannen, Stunde aus `AnalysisPipeline.foregroundOnlineCooldown` am Pin gelesen),
schreibt Plan (`a148-outcome-plan/1`) und Pins. `run` nimmt nur gepinnte Wege und bricht ohne Datei ab, wenn
Mediathek, Weg oder Plan nicht passen; es schreibt beide Seiten (`left/`, `right/`, `a148-outcome-observation/1`, alle
Vorschläge mit Details, Stellvertretern und Zuordnungen) und die Belege (`evidence/`).

## Flags (nur was der Harness belegt)

| Flag | wahr, wenn |
|---|---|
| build_verified | `swift_ok`, Baum sauber, Kopf = `app_commit` in Plan, Belegen und beiden Seiten |
| same_final_input | Mediathek, Weg und Plan nach dem Lauf bytegleich mit den Pins; beide Seiten enden mit genau den Fotos und Alben der Mediathek |
| same_settings_and_decisions | Einstellungen beider Seiten gleich nach dem `==` der App (`settings_equal`) und als JSON ohne Reihenfolge der Mengen; Titelsprache und Wurzelordner wie die Mediathek sie nennt; keine Vorgabe, Regel, kein ignoriertes Foto, kein angelegtes Album, kein Plan; links UTC, rechts UTC oder die Zone des Wegs |
| complete_analysis | jeder Lauf ging zu Ende (bei `resume` durften die Läufe davor nur mit der gezählten Pause der Bedingungen enden), die Zahl der Läufe passt zum Modus, beide Seiten haben einen Stand der Vorschläge (auch leer) |
| cooldown_complete | auf jeder Seite hat Apples Drosselung den letzten Lauf nicht gestoppt (`Report.placesThrottled`), und jeder frühere Lauf endete auf beiden Uhren (`now:` der Pipeline und `ManualTime`) mindestens die Stunde vor dem Start des letzten |
| same_controlled_geocoder | beide Seiten fragen nur `FakeGeocoder` (am Pin gelesen) |

Zwei Belegregeln kamen aus dem Probelauf. Erstens bleiben mit `FakeGeocoder` Orte nach einer Antwort offen (Seed 1:
148, Seed 7: 337); sie starten die Stunde nicht (`AnalysisPipeline`, „towns that stay open after an answer … do not“),
darum zählen nicht offene Orte, sondern Uhren und Drosselung. Zweitens schreibt Swift ein `Set` in der Reihenfolge
seines Speichers (`enabledAreas`, `mediaTypes.categories` lagen in jeder Analyse anders); gleich heißt darum `==` der App
und JSON ohne Reihenfolge.

## Lauf (App 9772bd2c, Vergleich @7938096)

Seeds 1–400 und die elf Regressions-Seeds wie Teil 8 (411 Mediatheken), je sechs Wege: 2.466 Wege. Swift: Bau 5,5 s
(vorher gebaut), Phase plan 117,1 s, Phase run 1.435,0 s (4 Kerne). Alle sechs Flaggen in allen 2.466 Wegen wahr.

| Modus | PASS | FINDING | UNMEASURED |
|---|---|---|---|
| repeat (F5) | 120 | 0 | 291 (`F5_STANDINS_UNMEASURED`) |
| permutation (F10) | 120 | 0 | 291 (`F10_STANDINS_UNMEASURED`) |
| timezone (F10, streng) | 411 | 0 | 0 |
| append (F9) | 120 | 0 | 291 (`F9_STANDINS_UNMEASURED`) |
| delete (F9) | 120 | 0 | 291 (`F9_STANDINS_UNMEASURED`) |
| resume (F9) | 120 | 0 | 291 (`F9_STANDINS_UNMEASURED`) |

Ungemessen ist in allen 1.455 Wegen nur der Vergleich der Stellvertreter (zweite Stelle unten); jede andere Prüfung lief.
58 Mediatheken haben gar keinen Vorschlag und bestehen in jedem Modus; von den 353 mit Vorschlägen bleiben 291 (82 %) in
den fünf nicht strengen Modi ungemessen. Gegen den Probelauf auf `8ad1c2bc` (vor #157) hat keiner der 2.460 gemeinsamen
Wege einen anderen Status; neu ist Seed 188395 (Z231): `timezone` PASS, sonst UNMEASURED. Die Kennungen sichtbarer
Vorschläge kommen aus dem Inhalt: 13.614 inhaltsgleiche Vorschläge links und rechts, alle mit gleicher Kennung.

## Gegenprobe mit eingepflanzten Fehlern (nur lokal, nie gepusht; Seeds 1–60)

Status nach `MUTANTENPLAN.md` (Lauf- und Auswertungsprotokoll); Patches mit SHA-256 in
`laeufe/2026-12-16-inhalte/mutanten/`.

Acht Eingriffe auf `8ad1c2bc` (lokal, App-Code wie `main` `750b673` vor Bau-PR #157; der Export-Code ist derselbe
wie auf `9772bd2c` bis auf einen Parameter des immer aktiven Prüftests), je Eingriff ein Modus, Seeds 1–60.
Zählung je Modus und Fund-Seeds: `mutanten/mutanten.json`.

| Eingriff | Modus | Ergebnis | Status |
|---|---|---|---|
| gelöschte Fotos bleiben im Speicher (`report.removed = 0`) | delete | 52 FINDING (`F9_FOREIGN_ASSETS_RIGHT` 52, `F9_OPEN` 52, `F9_WITHHELD` 15, `F9_STANDINS` 13); die 8 PASS haben keine Vorschläge | GEFANGEN |
| ein Lauf ohne Änderung an der Mediathek liefert keine Alben | repeat | 46 FINDING (`F5_MATCHES`); 9 PASS und 5 UNMEASURED ohne jede Album-Zuordnung | GEFANGEN |
| derselbe Eingriff | resume | 22 PASS, 38 UNMEASURED, obwohl die Zuordnungen in 46 von 60 Wegen links anders sind als rechts | ÜBERLEBT |
| Alben beim Weiterlesen nicht neu gelesen (gespeicherter Stand statt `reader.currentInventory()`) | append | 22 PASS, 38 UNMEASURED; Zuordnungen in 36 von 60 Wegen anders | ÜBERLEBT |
| Ortszeit eines Fotos ohne eigene Zone aus der Zone des iPhones statt des Zuhauses | timezone | 8 FINDING (`F10_OPEN` 8, `F10_MATCHES` 8, `F10_STANDINS` 6; Seeds 7, 12, 14, 17, 25, 32, 35, 38) | GEFANGEN |
| Ortszeit ignoriert die Zone des Fotos (Ersatz bleibt die Zone des Zuhauses) | timezone | 60 PASS; wirkt (Seed 10 anders als ohne Eingriff), aber links und rechts gleich, verletzt F10 also nicht | UNGÜLTIG für F10 |
| Erkennung ohne eigene Sortierung | permutation | 22 PASS, 38 UNMEASURED; alle Vorschläge beider Seiten in allen 60 Wegen gleich wie ohne Eingriff (der Speicher liefert schon nach Datum und Kennung) | GLEICHWERTIG |
| Speicher ohne Sortierung (`rowid`) | permutation | ebenso 60 von 60 gleich wie ohne Eingriff (die Erkennung sortiert selbst) | GLEICHWERTIG |
| beides zugleich | permutation | 60 FEHLER: die App stürzt in `ProposalEngine.tripProposals` ab (`DateInterval` mit Ende vor Start); nur mit dem Eingriff möglich | UNGÜLTIG (nicht auswertbar) |

Beide überlebenden Eingriffe ändern nur Zuordnungen zu Alben; siehe die erste Stelle unten.

## Zwei Stellen für euch (nur wenn es etwas bringt)

Beides nur ausgewertet, nichts am Vertrag geändert; `wasware.py` im Lauf-Ordner rechnet es mit eurem
`outcome_compare.py` nach (je eine Zeile ersetzt, sonst unverändert).

1. **F9 vergleicht keine Zuordnungen zu Alben.** `compare()` prüft `matches` nur bei `full` (repeat, permutation,
   timezone). Die beiden überlebenden Eingriffe oben ändern genau sie (append 36 von 60, resume 46 von 60). Mit dem
   Vergleich auch bei F9 (`if full:` vor `measured=both and a['complete']` → immer) fängt `F9_MATCHES` beide (36 und 46),
   und auf `9772bd2c` ist er in allen 1.233 F9-Wegen gemessen und gleich, also ohne falschen Fund. Wenn F9 „gleiche
   Eingabe, gleiches Ergebnis“ heißt, gehören die Zuordnungen dazu.
2. **Stellvertreter in fünf Modi meist ungemessen.** Steht die Kennung eines ersetzten Vorschlags (`dropped`) nicht mehr
   unter den Vorschlägen, bleibt sie außerhalb von `timezone` bewusst offen („Never invent its identity“), und
   `*_STANDINS` wird UNMEASURED (291 von 353 Mediatheken mit Vorschlägen, je Modus). Wörtlich verglichen wie bei
   `timezone` (`else:dropkey=None;unresolved=True` → `else:dropkey='id:'+drop`) sind alle 291 gemessen und in repeat,
   permutation und resume gleich; in append und delete weicht je ein Weg ab (Seeds 235 und 188): beide Male die Kennung
   eines häufigen Ortes („Attika“), den ein wiederkehrender Ort ersetzt. Das ist kein App-Fehler, sondern eure Regel
   bestätigt: `FrequentPlaceDetector` gibt einem Ort die Kennung aus der früheren Analyse weiter (über gemeinsame Fotos),
   ein neuer Ort bekommt die Zelle seines Mittelpunkts; nach zwei Etappen stammt sie also aus der ersten. Wörtlich
   vergleichen ginge darum nur, wo beide Seiten dieselbe Vorgeschichte haben (repeat, permutation, resume: 873 Wege mehr
   gemessen); für append und delete bräuchte es einen Vergleich über den Inhalt des ersetzten Vorschlags, den der Export
   heute nicht mitschreibt. Sagt Bescheid, wenn ihr ihn wollt.

## Grenzen

- Eine Welt: `FakeGeocoder`, `FakeContentAnalyzer` ohne Themen und Texte, deutsche Titel, keine Entscheidung des
  Nutzers, kein angelegtes Album. Wie sich Wege mit Entscheidungen verhalten, deckt Teil 7 (F6/F8) ab.
- Links immer genau eine Analyse; die Uhr der Pipeline startet je Seite bei der Uhrzeit des Laufs (nur Abstände zählen,
  am Pin gelesen: `now` wirkt nur relativ).
- Kopien bei `delete` sind Duplikate am selben Ort eine Sekunde später; ganz andere Fotos löscht der Weg nicht.
- `resume` pausiert nur über `FakeConditions` (Grund `thermal`, gezählt), nicht über „Pause“ des Nutzers.

## Nachrechnen

```sh
# Swift 6.4.3 im PATH, App-Checkout sauber am App-Commit (mit OutcomeExportTests),
# referenz-v2 mit outcome_compare.py @7938096 (Blob 7e8b4045) und lifecycle_compare.py (Blob be1b72d8)
python3 inhalte.py --app <App-Checkout> --app-commit <App-Commit, 40 Zeichen> --out /tmp/neu \
  --seeds 1-400,582,967,1667,1830,16314,175182,188395,240829,261320,355647,396745 \
  --vergleich <referenz-v2> --comparison-commit 79380962125e30e018664eed1556b4b5631ab181
# eingepflanzte Fehler: Patch anwenden, committen (nie pushen), dann mit --seeds 1-60 --modes <Modus>
# Nur der Vergleich eines Wegs, ohne Swift (Lauf-Ordner wie hier):
python3 <referenz-v2>/outcome_compare.py plan/7-resume.json left/7-resume.json right/7-resume.json context/7-resume.json \
  /tmp/bericht.json --plan-sha256 <plan_sha256 aus pins/7-resume.json> \
  --comparison-commit 79380962125e30e018664eed1556b4b5631ab181
```
