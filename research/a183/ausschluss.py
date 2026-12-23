#!/usr/bin/env python3
"""A183: Lernfotos, die von einem Menschen stammen, der auch im Prüfteil fotografiert hat → ausschluss.tsv (Kennung, Grund). lernen.py lässt sie weg.

Open Images nennt zu jedem Foto Fotografen und Flickr-Adresse, der YFCC-Scan zu jeder Fotonummer das Konto. Ein Fotograf gehört zu einem Konto, wenn
eins seiner Open-Images-Fotos dort liegt. Das gelingt nur für rund ein Fünftel der Fotografen: Reste bleiben möglich.
Ausgeschlossen wird immer die Lernseite. Dazu Open-Images- und Störer-Fotos von Konten der beschrifteten Reisefotos aus A139, damit niemand in
zwei Falten der Überkreuz-Probe steht.

  python3 ausschluss.py <YFCC-Scan: Ordner mit teil-*.npy> <reisesatz.tsv> <Open-Images-Tabelle bilder-*.csv>...
"""
import csv, re, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from daten import A139, HIER, tsv


def main(scan, reisesatz, *tabellen):
    foto, konto = [], []
    for f in sorted(Path(scan).glob("teil-*.npy")):
        z = np.load(f)
        foto.append(z["foto"].copy())
        konto.append(z["konto"].copy())
    foto, konto = np.concatenate(foto), np.concatenate(konto)
    ordnung = np.argsort(foto)
    foto, konto = foto[ordnung], konto[ordnung]

    def zu_konto(nummern):
        n = np.array(nummern, np.int64)
        p = np.minimum(np.searchsorted(foto, n), len(foto) - 1)
        return np.where(foto[p] == n, konto[p], 0)
    zeilen = tsv(reisesatz)
    von_reise = defaultdict(set)
    for z, k in zip(zeilen, zu_konto([z["foto"] for z in zeilen])):
        von_reise[z["reise"]].add(int(k))
    if any(len(v) != 1 or 0 in v for v in von_reise.values()):
        raise SystemExit("Reise ohne eindeutiges Konto")
    fotograf, konten = {}, defaultdict(set)
    bilder = [z for t in tabellen for z in csv.DictReader(open(t, encoding="utf-8"))]
    for z, k in zip(bilder, zu_konto([(re.findall(r"/(\d{6,})/?", z["OriginalLandingURL"]) or ["0"])[-1] for z in bilder])):
        fotograf["o" + z["ImageID"]] = wer = z["AuthorProfileURL"] or z["Author"]
        if k:
            konten[wer].add(int(k))
    bekannt = len(konten)
    neu, alt = tsv(HIER / "bilder.tsv"), tsv(A139 / "bilder.tsv")
    reise = {z["id"]: min(von_reise[z["gruppe"]]) for z in neu + alt if z["quelle"] == "reise"}
    beschriftet = {reise[z["id"]] for z in alt if z["quelle"] == "reise"}

    def menschen(i):
        return {reise[i]} if i in reise else {fotograf[i], *konten[fotograf[i]]} if i in fotograf else set()
    pruef = {m for z in neu if z["teil"] == "pruef" for m in menschen(z["id"])}
    aus = {}
    for z in [z for z in neu if z["teil"] == "lernen"] + [z for z in alt if z["quelle"] in ("reise", "stoerer")]:
        m = menschen(z["id"])
        if m & pruef:
            aus[z["id"]] = f"{z['quelle']}: Mensch im Prüfteil"
        elif z["quelle"] != "reise" and m & beschriftet:
            aus[z["id"]] = f"{z['quelle']}: Mensch in den beschrifteten Reisefotos"
    with open(HIER / "ausschluss.tsv", "w", encoding="utf-8") as f:
        f.write("id\tgrund\n" + "".join(f"{i}\t{g}\n" for i, g in sorted(aus.items())))
    print(Counter(aus.values()), "| Fotografen mit bekanntem Konto", bekannt, "von", len(set(fotograf.values())))


if __name__ == "__main__":
    main(*sys.argv[1:])
