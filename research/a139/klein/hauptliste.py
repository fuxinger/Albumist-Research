#!/usr/bin/env python3
"""A139 klein: die Bildliste des Hauptlaufs aus den drei Quellen zusammenstellen, eine Zeile je Bild.

  python3 hauptliste.py <reisesatz.tsv> <coco.npz> <stoerer.tsv> <roh.tsv>
      Spalten: id, adresse, lizenz, quelle (reise, serie, coco, stoerer), teil, gruppe (Konto oder Bild: Einheit von Teilung und Bootstrap)
  python3 hauptliste.py summen <roh.tsv> <liste.tsv von bilder_holen.py> <bilder.tsv>
      ergänzt sha256 und pixel; nicht ladbare Bilder und Kopien mit gleichen Bildpunkten fallen weg und werden genannt
"""
import csv, sys

import numpy as np

from kurzbeweis_liste import coco_adresse, coco_teil

COCO_LIZENZ = {4: "CC BY 2.0", 5: "CC BY-SA 2.0", 7: "ohne bekannte Rechte", 8: "US-Regierung"}


def summen(roh, geladen, ziel):
    lies = lambda p: list(csv.DictReader(open(p, newline="", encoding="utf-8"), delimiter="\t"))
    da, gesehen, zeilen = {z["id"]: z for z in lies(geladen)}, {}, []
    for z in lies(roh):
        if z["id"] not in da:
            print("nicht ladbar", z["id"])
        elif (pixel := da[z["id"]]["pixel"]) in gesehen:
            print("Kopie", z["id"], "von", gesehen[pixel])
        else:
            gesehen[pixel] = z["id"]
            zeilen.append(z | {"sha256": da[z["id"]]["sha256"], "pixel": pixel})
    with open(ziel, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(zeilen[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    print(len(zeilen), "Bilder")


def main():
    reisesatz, coco, stoerer, ziel = sys.argv[1:]
    lies = lambda p: csv.DictReader(open(p, newline="", encoding="utf-8"), delimiter="\t")
    zeilen = [(z["id"], z["adresse"], z["lizenz"], "reise" if z["zweck"] == "motiv" else "serie", z["teil"], z["reise"]) for z in lies(reisesatz)]
    d = dict(np.load(coco))
    for i, val, lizenz in zip(d["ids"], d["val"], d["lizenz"]):
        name = f"c{int(i):012}"
        zeilen.append((name, coco_adresse(i, val), COCO_LIZENZ[int(lizenz)], "coco", coco_teil(i), name))
    zeilen += [(z["id"], z["adresse"], z["lizenz"], "stoerer", z["teil"], z["id"]) for z in lies(stoerer)]
    if len({z[0] for z in zeilen}) != len(zeilen):
        raise SystemExit("Kennung doppelt")
    with open(ziel, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "adresse", "lizenz", "quelle", "teil", "gruppe"])
        w.writerows(zeilen)
    for q in ("reise", "serie", "coco", "stoerer"):
        print(q, {t: sum(z[3] == q and z[4] == t for z in zeilen) for t in ("entwicklung", "pruef")})


if __name__ == "__main__":
    summen(*sys.argv[2:]) if sys.argv[1] == "summen" else main()
