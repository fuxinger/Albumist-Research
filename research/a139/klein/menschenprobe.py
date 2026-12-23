#!/usr/bin/env python3
"""A139 klein: Probe der Beschrifter gegen Menschen für die Reise-Themen, die COCO nicht kennt.

Bilder aus Open Images V7 (Prüf- und Testteil, CC BY 2.0), bei denen Menschen das Label bestätigt oder verneint haben. Sie laufen ohne
Hinweis zwischen den Reisefotos mit (beschriftung.py) und zählen in keiner Aufgabe. „Bestätigt“ heißt dort nur „kommt im Bild vor“.
Aufruf: python3 menschenprobe.py <Ordner mit ganzen val.csv und test.csv> <Ausgabe.tsv>
"""
import csv, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from reisen_ziehen import los
from stoerer_liste import adresse, vorhanden

# Thema der Beschriftung: Label (See, Wald, Sonnenuntergang, Denkmal, Ruine und Schloss, Gebäude, Skulptur und Gemälde)
LABEL = {"seen": ("04h4w",), "wald": ("02zr8",), "sonne": ("01b2w5",), "sehen": ("02ljgl", "03d1rd", "0d5gx"), "archi": ("0cgh4",), "kunst": ("06msq", "05qdh")}
JA, NEIN = 14, 6


def main():
    von = {f"/m/{m}": t for t, l in LABEL.items() for m in l}
    da = defaultdict(set)
    for name, teil in (("val", "validation"), ("test", "test")):
        with (Path(sys.argv[1]) / f"{name}.csv").open() as f:
            next(f)
            for zeile in f:
                bild, _, label, sicher = zeile.rstrip().split(",")
                if label in von:
                    da[von[label], float(sicher) == 1].add((teil, bild))
    zeilen, benutzt = [], set()
    with ThreadPoolExecutor(16) as pool:
        for t in LABEL:
            for ja, zahl in ((True, JA), (False, NEIN)):
                reihe = sorted(da[t, ja] - da[t, not ja] - benutzt, key=lambda p: los("menschen", p[1]))[:60]
                wahl = [p for p, ok in zip(reihe, pool.map(vorhanden, reihe)) if ok][:zahl]
                benutzt |= set(wahl)
                zeilen += [[f"m{p[1]}", t, "ja" if ja else "nein", "CC BY 2.0", adresse(*p)] for p in wahl]
                print(t, "ja" if ja else "nein", "bestätigt", len(da[t, ja]), "gezogen", len(wahl))
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "thema", "mensch", "lizenz", "adresse"])
        w.writerows(zeilen)


if __name__ == "__main__":
    main()
