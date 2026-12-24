#!/usr/bin/env python3
"""A183: die Seite „vorher und nachher je Album“ für Fuchs aus dem einmaligen Ergebnis bauen. Rechnet keine Regel und kein Urteil, zeigt nur, was in ergebnis.json/.npz steht.

Gezeigt werden nur freie Reisefotos ohne Menschen (Beschriftung „mensch“ weder ja noch unklar), zufällig gezogen (los), höchstens eins je Konto und Reihe.
Falsche Fotos werden alle gezeigt; wie viele wegen Menschen fehlen, steht dabei. Jedes Foto verlinkt seine Quelle.

Bei seltenen Motiven (SELTEN) kommen die Fotos des Zusatzsatzes aus Open Images dazu, sonst zählen nur die Reisefotos.

  python3 bauen.py <regel.json> <ergebnis.json> <alltag.json> <PNG Reise> <PNG Open Images> <reisesatz.tsv> <Ordner bilder-*.csv von Open Images> <Ausgabeordner> [--entwurf]
"""
import csv, json, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent))
from beschriften import los  # noqa: E402
from daten import MOTIVE, SELTEN, tsv  # noqa: E402

NAME = dict(meer="Meer", berge="Berge", seen="Seen", wald="Wald", sonne="Sonnenuntergänge", sehen="Sehenswürdigkeiten", archi="Architektur", kunst="Kunst", essen="Gerichte", boote="Boote",
            flug="Flugzeuge", zug="Züge", hund="Hunde", katze="Katzen", pferd="Pferde", vogel="Vögel", auto="Autos", motorrad="Motorräder", fahrrad="Fahrräder", blumen="Blumen")
MOSAIK, FELD, HOEHE, JE_REIHE = 100, 132, 320, 8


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
    ohne_menschen = {i for i in ids + zusatz if "mensch" not in themen[i]}
    drin = {}
    for t in MOTIVE:
        drin[t] = {}
        for satz, wer in (("reise", ids), ("selten", zusatz)):
            heute, neu = w[f"{satz}_{t}_heute"].astype(bool), w[f"{satz}_{t}_punkte"] > regel["alben"][t]["schwelle"]
            drin[t] |= {i: (bool(h), bool(n)) for i, h, n in zip(wer, heute, neu, strict=True)}

    def datei(i):
        name = f"img/{i}.jpg"
        if not (ziel / name).exists():
            with Image.open(bild(i)) as b:
                b = b.convert("RGB")
                b.resize((round(b.width * HOEHE / b.height), HOEHE), Image.Resampling.LANCZOS).save(ziel / name, quality=80)
        with Image.open(ziel / name) as b:
            return {"d": name, "b": b.width, "q": quelle(i)}

    def reihe(t, auswahl, zahl):
        """Zufällig, höchstens ein Foto je Konto."""
        aus, konten = [], set()
        for i in sorted(auswahl, key=lambda i: los("seite", t, i)):
            if zeile[i]["gruppe"] not in konten and len(aus) < zahl:
                konten.add(zeile[i]["gruppe"])
                aus.append(datei(i))
        return aus
    alben, summe = [], np.zeros(3, int)
    for t in MOTIVE:
        a, um = bericht["alben"][t], bericht["alben"][t]["urteil"] == "umstellen"
        ja = [i for i in ids if themen[i].get(t) == "j"]
        h, n = sum(drin[t][i][0] for i in ja), sum(drin[t][i][1] for i in ja)
        summe += [len(ja), h, n if um else h]
        saetze, wer = (("reise", "selten"), ids + zusatz) if t in SELTEN else (("reise",), ids)
        album = lambda k, was: [i for i in wer if themen[i].get(t, "n") == k and was(*drin[t][i])]
        dazu = {k: album(k, lambda h, n: n and not h) for k in "jun"}
        zahl = lambda was: [sum(a[s][was]["gefunden"]["zahl"] for s in saetze if a[s][was]["gefunden"]), sum(a[s]["ja"] for s in saetze)]
        inhalt = {was: [len(album(k, lambda h, n: n if was == "neu" else h)) for k in "jun"] for was in ("heute", "neu")}
        if any(inhalt[was][0] != zahl(was)[0] for was in inhalt):
            raise SystemExit(f"{t}: Zählung passt nicht zu ergebnis.json")
        alben.append({"t": t, "name": NAME[t], "um": um, "dagegen": a["dagegen"], "heute": zahl("heute"), "neu": zahl("neu"), "im_heute": inhalt["heute"], "im_neu": inhalt["neu"], "von": len(wer),
                      "heraus": len(album("j", lambda h, n: h and not n)), "selten": t in SELTEN, "dazu": {k: len(v) for k, v in dazu.items()},
                      "richtig": reihe(t, [i for i in dazu["j"] if i in ohne_menschen], JE_REIHE), "klein": reihe(t, [i for i in dazu["u"] if i in ohne_menschen], 3),
                      "falsch": [datei(i) for i in dazu["n"] if i in ohne_menschen]})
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
    daten = {"entwurf": entwurf, "alben": alben, "mosaik": mosaik, "summe": [int(v) for v in summe], "fotos": bericht["fotos"]["reise"], "alltag": [sum(v[k] for t, v in json.loads(Path(alltag).read_text()).items() if bericht["alben"][t]["urteil"] == "umstellen") for k in range(3)], "konten": bericht["konten"],
             "stoerer": {"urteil": s["urteil"], "gute": [round(1000 * s[n]["falsch"]["wert"]) for n in ("heute", "neu")], "arten": s["arten"]}}
    html = (HIER / "vorlage.html").read_text(encoding="utf-8").replace("/*DATEN*/null", json.dumps(daten, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"))
    (ziel / "index.html").write_text(html, encoding="utf-8")
    print(len(list((ziel / "img").iterdir())), "Bilder,", round(sum(p.stat().st_size for p in ziel.rglob("*") if p.is_file()) / 1e6, 1), "MB,", "Summe", daten["summe"])


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--entwurf"]
    main(*a, "--entwurf" in sys.argv)
