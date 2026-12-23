#!/usr/bin/env python3
"""A183, nur beschreibend (PLAN.md): Alltagsbilder, macOS 26 und der Ausblick auf Stufe 2. Ändert nichts an Regel oder Urteil.

  python3 zusatz.py alltag <regel.json> <Apple-Werte A139> <alltag.tsv>
      Motive ohne COCO-Angaben: wie viele der 32.112 COCO-Bilder nimmt die neue Regel ins Album, und je Motiv bis zu 40 davon zum Beschriften
  python3 zusatz.py mac26 <regel.json> <Apple-Werte A139> <Ordner a183-apple-mac26>
      dieselben 1.000 Reisefotos auf macOS 26 und 27: gleiche Labels, gleiche Alben? Eine Regel trägt auf 26, wenn sich höchstens zwei Fotos oder
      10 % ihres Albums ändern; sonst bleibt dort die Regel von heute
  python3 zusatz.py stufe2 <Apple-Werte A139> <Apple-Werte A183> <nahe.json> <Ausgabe.json> --pruefteil
      alle 1.303 Labels und Fingerabdruck, gelernt aus denselben Fotos, dieselben Grenzen für die Schwelle, auf dem Prüfteil
"""
import csv, json, sys
from pathlib import Path

import numpy as np

from albumregel import punkte
from beschriften import los
from daten import A139, LABELS, MOTIVE, THEMEN, apple, ist, lade, tsv, Tabelle

JE_MOTIV = 40


def alltag(regel, werte, aus):
    regel = json.loads(Path(regel).read_text())
    d = lade(werte, None, pruefteil=False)
    d = d.auswahl(d.quelle == "coco")
    bild = {z["id"]: z for z in tsv(A139 / "bilder.tsv")}
    zeilen = []
    for t in MOTIVE:
        if THEMEN[t][0]:
            continue
        a = regel["alben"][t]
        neu, heute = punkte(a, d) > a["schwelle"], d.label(LABELS[t]) >= .8
        wahl = sorted(d.id[neu], key=lambda i: los("alltag", t, i))[:JE_MOTIV]
        zeilen += [[f"{i}", t, bild[i]["adresse"], bild[i]["lizenz"], bild[i]["sha256"], bild[i]["pixel"]] for i in wahl]
        print(f"{t:9} im Album neu {1000 * neu.mean():5.1f} je 1.000 Alltagsbilder ({neu.sum()}), heute {1000 * heute.mean():5.1f}; zum Beschriften {len(wahl)}")
    with open(aus, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "motiv", "adresse", "lizenz", "sha256", "pixel"])
        w.writerows(zeilen)


def tabelle(ordner, ids):
    kopf, da, w = apple(ordner, ids)
    return kopf, Tabelle(namen=kopf["labels"], id=np.array(da), **w)


def mac26(regel, alt, neu):
    regel = json.loads(Path(regel).read_text())
    ids = [z["id"] for z in tsv(Path(__file__).with_name("mac26.tsv"))]
    ka, a = tabelle(alt, ids)
    kb, b = tabelle(Path(neu) / "teil", ids)
    a, b = a.auswahl(np.isin(a.id, b.id)), b.auswahl(np.isin(b.id, a.id))
    print(len(a), "von", len(ids), "Fotos auf beiden Systemen")
    print("macOS", ka["macos"], "gegen", kb["macos"], "| Labels", ka["revision_labels"], kb["revision_labels"], "| Fingerabdruck", ka["revision_abdruck"], kb["revision_abdruck"])
    print("nur auf 27:", sorted(set(ka["labels"]) - set(kb["labels"])), "| nur auf 26:", sorted(set(kb["labels"]) - set(ka["labels"])))
    gemeinsam = [n for n in ka["labels"] if n in set(kb["labels"])]
    x, y = a.labels[:, [ka["labels"].index(n) for n in gemeinsam]], b.labels[:, [kb["labels"].index(n) for n in gemeinsam]]
    print("Labels: größte Abweichung", float(np.abs(x - y).max()), "| Anteil über 0,05 bei gespeicherten Werten", float((np.abs(x - y)[(x >= .1) | (y >= .1)] > .05).mean()))
    print("isUtility verschieden", int((a.utility != b.utility).sum()), "| Fingerabdruck größter Abstand", float(np.linalg.norm(a.abdruck - b.abdruck, axis=1).max()) if a.abdruck.shape == b.abdruck.shape else "andere Länge")
    kennt, regeln = set(kb["labels"]), regel["alben"] | {"Störer": regel["stoerer"]}
    for t, r in regeln.items():
        fehlt = sorted({*r["gewichte"], *r.get("hoechstes_von", [])} - kennt)
        if fehlt:
            print(f"{t:9} trägt nicht: macOS 26 kennt {fehlt} nicht")
            continue
        p, q = punkte(r, a) > r["schwelle"], punkte(r, b) > r["schwelle"]
        anders = int((p != q).sum())
        print(f"{t:9} im Album 27: {p.sum():3}  26: {q.sum():3}  verschieden: {anders:3}  {'trägt' if anders <= max(2, .1 * p.sum()) else 'trägt nicht'}")


def stufe2(alt, neu, nahe, aus):
    import os, warnings
    warnings.filterwarnings("ignore")
    from multiprocessing import get_context
    d = lade(alt, neu, pruefteil=False)
    d = d.auswahl(~np.isin(d.id, [*json.loads(Path(nahe).read_text()), *(z["id"] for z in tsv(Path(__file__).with_name("ausschluss.tsv")))]))
    p = lade(None, neu, pruefteil=True)
    stufe2_eins.daten = (d, p)
    with get_context("fork").Pool(int(os.environ.get("KERNE", os.cpu_count()))) as pool:
        erg = dict(pool.map(stufe2_eins, MOTIVE, chunksize=1))
    Path(aus).write_text(json.dumps(erg, indent=1) + "\n")
    for t, e in erg.items():
        print(f"{t:9}", e)


def stufe2_eins(t):
    from sklearn.preprocessing import StandardScaler
    from lernen import FALTEN, GEWICHT, grenze, logit
    d, p = stufe2_eins.daten
    y, klar = (ist(d, t) == 1).astype(int), np.flatnonzero((ist(d, t) != -1) & (d.quelle != "oi"))
    voll = lambda x: np.concatenate([np.log(x.labels + 1e-4), x.abdruck], 1).astype("f4")
    x, g = voll(d), np.array([GEWICHT.get(q, 1.) for q in d.quelle])
    falte = np.array([los("falte", v) % FALTEN for v in d.gruppe])

    def lerne(wo):
        s = StandardScaler().fit(x[wo])
        w, b = logit(s.transform(x[wo]), y[wo], g[wo], .003)
        return lambda z: s.transform(z) @ w + b
    k = np.full(len(y), np.nan)
    for f in range(FALTEN):
        a = np.flatnonzero((falte == f) & ((ist(d, t) != -1) | d.beschriftet))
        k[a] = lerne(klar[falte[klar] != f])(x[a])
    s = grenze(d, t, k, (d.quelle == "reise") & d.beschriftet)
    drin, yp, reise = lerne(klar)(voll(p)) > s, ist(p, t), p.quelle == "reise"
    teil = lambda m: {"ja": int((yp[m] == 1).sum()), "gefunden": float(drin[m & (yp == 1)].mean()) if (yp[m] == 1).any() else None, "falsch": int((drin & m & (yp == 0)).sum())}
    return t, {"reise": teil(reise), "selten": teil(~reise)}


if __name__ == "__main__":
    if sys.argv[1] == "stufe2" and "--pruefteil" not in sys.argv:
        raise SystemExit("rechnet auf dem Prüfteil: erst nach pruefen.py, mit --pruefteil")
    {"alltag": alltag, "mac26": mac26, "stufe2": stufe2}[sys.argv[1]](*[a for a in sys.argv[2:] if a != "--pruefteil"])
