#!/usr/bin/env python3
"""A139 klein, Schritt 1: die 200 Bilder des Kurzbeweises, alle aus dem Entwicklungsteil (der Prüfteil bleibt unberührt).

100 Reisefotos (die ersten zehn Reisen des Entwicklungsteils, je zehn Fotos; dieselben 100 bekommt die Beschriftungs-Probe) und
100 COCO-Bilder (je Thema sieben Ja-Bilder, der Rest zufällig).
Aufruf: python3 kurzbeweis_liste.py <reisesatz.tsv> <coco.npz> <Ausgabe.tsv>
"""
import csv, sys

import numpy as np

from reisen_ziehen import los


def coco_teil(i):
    return "pruef" if los("coco", int(i)) % 2 else "entwicklung"


def coco_adresse(i, val):
    return f"https://s3.amazonaws.com/images.cocodataset.org/{'val' if val else 'train'}2017/{int(i):012}.jpg"


def main():
    with open(sys.argv[1], newline="") as f:
        reise = [z for z in csv.DictReader(f, delimiter="\t") if z["teil"] == "entwicklung" and z["zweck"] == "motiv"][:100]
    d = dict(np.load(sys.argv[2]))
    reihe = sorted((k for k in range(len(d["ids"])) if coco_teil(d["ids"][k]) == "entwicklung"), key=lambda k: los("kurz", int(d["ids"][k])))
    wahl = []
    for t in range(len(d["themen"])):
        wahl += [k for k in reihe if d["wahr"][k, t] == 1 and k not in wahl][:7]
    wahl += [k for k in reihe if k not in wahl][:100 - len(wahl)]
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "adresse"])
        w.writerows([z["id"], z["adresse"]] for z in reise)
        w.writerows([f"c{int(d['ids'][k]):012}", coco_adresse(d["ids"][k], d["val"][k])] for k in wahl)
    print(len(reise), "Reisefotos,", len(wahl), "COCO-Bilder")


if __name__ == "__main__":
    main()
