#!/usr/bin/env python3
"""A139 klein, Aufgabe 3: 60 Bildpaare aus den Serien ziehen, die Fuchs einmal blind vergleicht (PLAN.md, „Bestes Foto“).

Festgelegt, bevor er wählt: 60 zufällige Konten, je ein zufälliges Paar aus paare.tsv, auch „fast dasselbe“ und unklar, weil die App unter
genau solchen Fotos wählen muss. Links und rechts sind ausgelost. Werte der Teilnehmer spielen keine Rolle und werden nicht gelesen.

Aufruf: python3 wahl_auswahl.py > wahl_paare.tsv
"""
import csv, sys
from pathlib import Path

import numpy as np

ANZAHL = 60


def main():
    with open(Path(__file__).with_name("paare.tsv"), newline="") as f:
        paare = list(csv.DictReader(f, delimiter="\t"))
    z = np.random.default_rng(139)
    w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    w.writerow(["nr", "links", "rechts"])
    for nr, g in enumerate(z.permutation(sorted({p["gruppe"] for p in paare}))[:ANZAHL], 1):
        p = z.choice([k for k, p in enumerate(paare) if p["gruppe"] == g])
        links, rechts = z.permutation([paare[p]["a"], paare[p]["b"]])
        w.writerow([nr, links, rechts])


if __name__ == "__main__":
    main()
