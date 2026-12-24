#!/usr/bin/env python3
"""A183: die Seite „vorher und nachher je Album“ für Fuchs aus dem einmaligen Ergebnis bauen. Rechnet keine Regel und kein Urteil, zeigt nur, was in ergebnis.json/.npz steht.

Gezeigt werden nur Fotos ohne erkennbare Menschen (Beschriftung „mensch“ weder ja noch unklar und nicht in gesperrt.tsv), zufällig gezogen (los), höchstens eins je
Konto und Reihe. Falsche Fotos werden sonst alle gezeigt. Jedes Foto verlinkt seine Quelle. Motive mit weniger als WENIG passenden Reisefotos stehen in einer
eigenen Gruppe: Dort zählen die Fotos des Zusatzsatzes aus Open Images mit, und die Zahl nur auf Reisefotos steht daneben.

  python3 bauen.py <regel.json> <ergebnis.json> <alltag.json> <PNG Reise> <PNG Open Images> <reisesatz.tsv> <Ordner bilder-*.csv von Open Images> <Ausgabeordner> [--entwurf]
"""
import csv, json, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent))
from beschriften import los  # noqa: E402
from daten import MOTIVE, tsv  # noqa: E402

NAME = dict(meer="Meer", berge="Berge", seen="Seen", wald="Wald", sonne="Sonnenuntergänge", sehen="Sehenswürdigkeiten", archi="Architektur", kunst="Kunst", essen="Gerichte", boote="Boote",
            flug="Flugzeuge", zug="Züge", hund="Hunde", katze="Katzen", pferd="Pferde", vogel="Vögel", auto="Autos", motorrad="Motorräder", fahrrad="Fahrräder", blumen="Blumen")
MOSAIK, FELD, HOEHE, JE_REIHE, WENIG = 100, 132, 320, 8, 30


def main(regel, ergebnis, alltag, png_reise, png_oi, reisesatz, oi, ziel, entwurf):
    regel, bericht = json.loads(Path(regel).read_text()), json.loads(Path(ergebnis).read_text())
    w = np.load(Path(ergebnis).with_suffix(".npz"))
    ziel = Path(ziel)
    (ziel / "img").mkdir(parents=True, exist_ok=True)
    zeile = {z["id"]: z for z in tsv(HIER.parent / "bilder.tsv")}
    foto = {z["adresse"]: z["foto"] for z in tsv(reisesatz)}
    themen = {z["id"]: dict(x.split("=") for x in z["themen"].split() if x != "-") for z in tsv(HIER.parent / "themen.tsv")}
    ids, zusatz = [str(i) for i in w["reise_id"]], [str(i) for i in w["selten_id"]]
    landung = {}
    for p in sorted(Path(oi).glob("bilder-*.csv")):
        with open(p, encoding="utf-8", newline="") as f:
            landung |= {"o" + z["ImageID"]: z["OriginalLandingURL"].rstrip("/").rsplit("/", 1)[-1] for z in csv.DictReader(f) if "o" + z["ImageID"] in set(zusatz)}
    fehlt = [i for i in zusatz if not landung.get(i, "").isdigit()]
    if fehlt:
        raise SystemExit(f"ohne Quelle: {fehlt[:5]}")
    quelle = lambda i: "https://www.flickr.com/photo.gne?id=" + (landung.get(i) or foto[zeile[i]["adresse"]])
    bild = lambda i: Path(png_oi if i in landung else png_reise) / f"{i}.png"
    gesperrt = {z["id"] for z in tsv(HIER / "gesperrt.tsv")}
    ohne_menschen = {i for i in ids + zusatz if "mensch" not in themen[i] and i not in gesperrt}
    drin = {}
    for t in MOTIVE:
        drin[t] = {}
        for satz, wer in (("reise", ids), ("selten", zusatz)):
            heute, neu = w[f"{satz}_{t}_heute"].astype(bool), w[f"{satz}_{t}_punkte"] > regel["alben"][t]["schwelle"]
            drin[t] |= {i: (bool(h), bool(n)) for i, h, n in zip(wer, heute, neu, strict=True)}

    def datei(i):
        with Image.open(bild(i)) as b:
            return {"i": i, "b": round(b.width * HOEHE / b.height), "q": quelle(i)}

    def streifen(t, reihen):
        """Alle Fotos eines Albums nebeneinander in einer Datei; jedes Foto merkt sich seinen Abstand von links."""
        links = 0
        for f in (f for r in reihen for f in r):
            f["x"], links = links, links + f["b"]
        bogen = Image.new("RGB", (links, HOEHE))
        for f in (f for r in reihen for f in r):
            with Image.open(bild(f.pop("i"))) as b:
                bogen.paste(b.convert("RGB").resize((f["b"], HOEHE), Image.Resampling.LANCZOS), (f["x"], 0))
        bogen.save(ziel / f"img/{t}.jpg", quality=80)
        return {"richtig": reihen[0], "klein": reihen[1], "falsch": reihen[2]}

    def reihe(t, auswahl, zahl):
        """Zufällig, höchstens ein Foto je Konto."""
        aus, konten = [], set()
        for i in sorted(auswahl, key=lambda i: los("seite", t, i)):
            if zeile[i]["gruppe"] not in konten and len(aus) < zahl:
                konten.add(zeile[i]["gruppe"])
                aus.append(datei(i))
        return aus
    alben, summe = [], np.zeros(3, int)
    album = lambda t, wer, k, was: [i for i in wer if themen[i].get(t, "n") == k and was(*drin[t][i])]
    alt, neu, dazu, heraus = lambda h, n: h, lambda h, n: n, lambda h, n: n and not h, lambda h, n: h and not n
    for t in MOTIVE:
        a, um = bericht["alben"][t], bericht["alben"][t]["urteil"] == "umstellen"
        stand = {}
        for satz, wer in (("reise", ids), ("beide", ids + zusatz)):
            stand[satz] = {"ja": sum(themen[i].get(t) == "j" for i in wer), "heraus": len(album(t, wer, "j", heraus)), "heute": [len(album(t, wer, k, alt)) for k in "jun"],
                           "neu": [len(album(t, wer, k, neu)) for k in "jun"]}
        r = stand["reise"]
        for was in ("heute", "neu"):
            if a["reise"][was]["ja_unklar_nein"] != r[was] or a["selten"][was]["ja_unklar_nein"] != [b - x for b, x in zip(stand["beide"][was], r[was])]:
                raise SystemExit(f"{t}: Zählung passt nicht zu ergebnis.json")
        summe += [r["ja"], r["heute"][0], r["neu" if um else "heute"][0]]
        selten = r["ja"] < WENIG
        zeig = {k: album(t, ids + zusatz if selten else ids, k, dazu) for k in "jun"}
        frei = {k: [i for i in v if i in ohne_menschen] for k, v in zeig.items()}
        alben.append({"t": t, "name": NAME[t], "um": um, "selten": selten, "reise": r, "beide": stand["beide"], "dazu": {k: len(v) for k, v in zeig.items()}}
                     | (streifen(t, [reihe(t, frei["j"], JE_REIHE), reihe(t, frei["u"], 3), [datei(i) for i in frei["n"]]]) if um else {}))
    beide = [[sum(drin["sehen"][i][k] and drin["archi"][i][k] for i in ids), sum(drin["sehen"][i][k] for i in ids)] for k in (0, 1)]
    paare = [(i, t) for t in MOTIVE for i in ids if i in ohne_menschen and themen[i].get(t) == "j"]
    je_foto, mosaik = set(), []
    for i, t in sorted(paare, key=lambda p: los("mosaik", *p)):
        if i not in je_foto and len(mosaik) < MOSAIK:
            je_foto.add(i)
            um = bericht["alben"][t]["urteil"] == "umstellen"
            h, n = drin[t][i]
            mosaik.append({"i": i, "t": NAME[t], "h": h, "n": n if um else h, "q": quelle(i)})
    bogen = Image.new("RGB", (10 * FELD, 10 * FELD))
    for k, m in enumerate(mosaik):
        with Image.open(bild(m.pop("i"))) as b:
            bogen.paste(ImageOps.fit(b.convert("RGB"), (FELD, FELD), Image.Resampling.LANCZOS), (k % 10 * FELD, k // 10 * FELD))
    bogen.save(ziel / "img/mosaik.jpg", quality=82)
    s = bericht["stoerer"]
    daten = {"entwurf": entwurf, "alben": alben, "mosaik": mosaik, "summe": [int(v) for v in summe], "fotos": bericht["fotos"]["reise"], "schloss": beide,
             "alltag": {t: v for t, v in json.loads(Path(alltag).read_text()).items() if bericht["alben"][t]["urteil"] == "umstellen"},
             "stoerer": {"urteil": s["urteil"], "gute": [round(1000 * s[n]["falsch"]["wert"]) for n in ("heute", "neu")], "arten": s["arten"]}}
    html = (HIER / "vorlage.html").read_text(encoding="utf-8").replace("/*DATEN*/null", json.dumps(daten, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"))
    (ziel / "index.html").write_text(html, encoding="utf-8")
    print(len(list((ziel / "img").iterdir())), "Bilder,", round(sum(p.stat().st_size for p in ziel.rglob("*") if p.is_file()) / 1e6, 1), "MB,", "Summe", daten["summe"])


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--entwurf"]
    main(*a, "--entwurf" in sys.argv)
