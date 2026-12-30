# Layer „Merkmale“ (A287): the form of one entry (version 1, 30.12.2026)

What makes a place recognisable is DATA: the drawing program (A286) reads these entries and paints by rule. One entry = one feature in one area. Checked and read with `schicht.py` (Logs repo, `a232/merkmale/`). Ten filled examples: `beispiele.json`.

```json
{
 "id": "gb-telefonzelle-rot",
 "gebiet": {"stufe": "land", "land": "GB"},
 "art": "strasse.telefonzelle",
 "werte": [{"form": "K6, 2.51 m hoch", "farbe": "#94272C", "farbe_von": "norm", "anteil": 1.0}],
 "menge": {"je": "gesamt", "zahl": 8000, "wo": "gehweg"},
 "wann": null,
 "sicher": 3,
 "beleg": [{"quelle": "…", "adresse": "https://…", "gelesen": "2026-12-30", "sagt": "one own sentence, no copied text", "lizenz": "Tatsache"}],
 "satz": "Rote Telefonzellen stehen einzeln am Gehweg."
}
```

| Field | Meaning |
|---|---|
| `id` | lower case, `land-ort-art-was`, never reused |
| `gebiet` | `stufe`: `land`, `region`, `ort` or `viertel`. `land`: ISO code, always. `name` and `wikidata` (Q number) for everything below `land`. Place: `kreis` [longitude, latitude, radius in m] or `umriss` [[longitude, latitude], …]. Example: only the old town is blue, so the entry is the old town and not the whole town |
| `art` | from the list below, nothing else. Missing something? Write `neu.…` and say in `satz` what it is |
| `werte` | the mixture. Each: `farbe` (hex, the painted surface in neutral daylight), `stoff` or `form`, and `anteil` 0 to 1. The sum may be below 1: the rest stays as the program draws it today. `farbe_von`: `gemessen`, `norm` (colour standard, say which) or `geschaetzt` |
| `menge` | `je`: `haeuser` (then `zahl` = share 0 to 1), `km_strasse`, `km_ufer`, `km2`, `haus`, `feldflaeche` (share), `verkehr` (share of the cars), `gesamt` (number in the whole area). `wo`: `wand`, `dach`, `gehweg`, `fahrbahn`, `platz`, `wasser`, `steg`, `strand`, `feldrand`, `hang`, `hof`, `feld`. `klasse` when no number is known: `fast_alle` 0.9, `die_meisten` 0.7, `viele` 0.4, `einige` 0.15, `wenige` 0.05. `nur`: limits, for example `{"stockwerke_ab": 6}`, `{"stockwerke_bis": 2}` or `{"gegend": "laendlich"}` (also `alter_ortskern`, `hafen`, `strand`) |
| `wann` | `{"monate": [4, 5]}` or `{"tageszeit": "nacht"}`, else null |
| `sicher` | 1 measured (photo, satellite) · 2 named by the free map · 3 known as typical from a named source |
| `beleg` | at least one source per entry, opened and read, with date. Facts may be taken, sentences and pictures not |
| `satz` | one plain German sentence saying what one sees |

## Kinds (`art`)
- **Houses:** `wand.farbe` `wand.stoff` (putz, backstein, naturstein, lehm, holz, fachwerk, fliesen, glas, beton, wellblech) `dach.farbe` `dach.stoff` (ziegel, schiefer, holz, stroh, blech, stein, flach_hell, flach_grau, gruen) `dach.form` (flach, sattel, steil, walm, mansarde, pagode, kuppel, zwiebel, tonne, kegel, treppengiebel) `fenster.laeden` `fenster.rahmen` `tuer.farbe` `balkon` `dach.aufsatz` (wassertonne, wassertank, sonnenkessel, kamin, windturm)
- **Single buildings that repeat:** `bau.windmuehle` `bau.wassermuehle` `bau.leuchtturm` `bau.minarett` `bau.kirchturm` `bau.kapelle` `bau.pagode` `bau.stupa` `bau.schrein` `bau.torii` `bau.trullo` `bau.speicher` `bau.pfahlhaus` `bau.jurte` `bau.strandhuette` `bau.scheune` `bau.stadtmauer` `bau.ruine`
- **Street:** `strasse.telefonzelle` `strasse.briefkasten` `strasse.kiosk` `strasse.laterne` `strasse.brunnen` `strasse.markt` `strasse.belag` (kopfstein, klinker, platten, sand, erde) `strasse.sonnenschirm` `strasse.wandbild` `strasse.wegkreuz`
- **Traffic:** `verkehr.taxi` `verkehr.bus` `verkehr.strassenbahn` `verkehr.dreirad` `verkehr.minibus` `verkehr.roller` `verkehr.fahrrad` `verkehr.kutsche` `verkehr.seilbahn`
- **Water:** `wasser.boot` `wasser.hausboot` `wasser.faehre` `wasser.gracht` `wasser.steg` `wasser.fischernetz`
- **Land:** `land.pflanze` `land.allee` `land.feld` `land.hecke` `land.trockenmauer` `land.terrasse` `land.boden` `land.tier`
- **Light:** `licht.farbe` `licht.laterne` `licht.schrift`

Not here because others own them: real field outlines with crop, tree genus, palms and coast type (A284), single famous trees, sand, snow, waterfalls (A285), landmarks and mountains (`geo-datenbank-a232/sehenswert/`). An entry of `land.pflanze` or `land.feld` only says „typical here, drawn like this“ and gives way as soon as real data lies there.

## Rules for reading
1. Per `art` the smaller area wins: viertel before ort before region before land. In the same area `sicher` 1 before 2 before 3.
2. A house whose own colour is known (label in the map, aerial photo for the roof) keeps it. The entry fills only the rest, and every filled house counts as „ergänzt“.
3. Which house gets which colour comes from its place (`wurf.Wurf`), never from a running dice. Where `karte` names a grid of chances (example: blueness from the satellite), the chance per place comes from there.
4. Things with an exact place in the map stand there; `menge` is only for the others.
5. `sicher` 3 is never used for a landmark, and nothing is drawn from an entry without `beleg`.

## Never
Typical PEOPLE, clothing, poverty, war, protest. Brands, logos and writing. Something that existed only once or only in the past. Christmas and other festivals. Landmarks. Sources with NC or SA except the free map in its own file.

## Files (never merged on disk, `schicht.lesen` joins them in memory)
| File | Content | Licence |
|---|---|---|
| `merkmale-wissen.json` | entries with `sicher` 3 | own work, facts with sources |
| `merkmale-karte.json` | counted in the free map, `sicher` 2 | ODbL, always its own file |
| `merkmale-mess.json` | measured colours, `sicher` 1 | own work, per entry the source of the photos |
| `merkmale-punkte.parquet` | exact places of things the map names | ODbL, always its own file |
