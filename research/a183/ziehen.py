#!/usr/bin/env python3
"""A183, Schritt 1: frische Reisefotos ziehen. Dieselbe Ziehung wie in A139 (reisen_ziehen.py, Startwert A139-klein-1), nur weiter hinten in
derselben zufälligen Reihenfolge der Konten: 1 bis 300 hat A139 verbraucht, 301 bis 500 sind der neue Prüfteil, 501 bis 800 bleiben
unbeschriftet und dienen nur dem Lernen. Kein Konto liegt in zwei Mengen. Nur die zehn Motivfotos je Reise, keine Serien.

Aufruf: python3 ziehen.py <Ausgabe von reisen_ziehen.py mit 800 Konten> <oi.tsv> <Ausgabe.tsv>
"""
import csv, sys
from pathlib import Path

A139 = Path(__file__).resolve().parent.parent / "a139/klein"


def lies(pfad):
    with open(pfad, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    alle = lies(Path(sys.argv[1]) / "reisesatz.tsv")
    alt = {z["id"]: z for z in lies(A139 / "bilder.tsv") if z["quelle"] in ("reise", "serie")}
    # Gegenprobe: Die ersten 300 Konten müssen dieselben Fotos ergeben wie in A139, sonst ist es eine andere Ziehung
    vorn = {z["adresse"] for z in alle if int(z["reise"][1:]) <= 300}
    if not {z["adresse"] for z in alt.values()} <= vorn:
        raise SystemExit("andere Ziehung als in A139")
    zeilen = []
    for z in alle:
        n = int(z["reise"][1:])
        if n > 300 and z["zweck"] == "motiv" and z["adresse"] not in vorn:
            zeilen.append([z["adresse"], z["lizenz"], "reise", "pruef" if n <= 500 else "lernen", f"r{n:03}"])
    zeilen = [[f"z{k:05}", *z, "", ""] for k, z in enumerate(zeilen, 1)]
    zeilen += [[z["id"], z["adresse"], z["lizenz"], "oi", {"selten": "pruef"}.get(z["teil"], z["teil"]), z["gruppe"], z["gezogen"], z["motive"]] for z in lies(sys.argv[2])]
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "adresse", "lizenz", "quelle", "teil", "gruppe", "gezogen", "motive"])
        w.writerows(zeilen)
    for q, t in sorted({(z[3], z[4]) for z in zeilen}):
        print(q, t, sum((z[3], z[4]) == (q, t) for z in zeilen))


if __name__ == "__main__":
    main()
