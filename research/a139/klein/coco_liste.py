#!/usr/bin/env python3
"""A139 klein: aus COCO 2017 und COCO-Stuff je Bild und Thema ja (1), nein (0) oder unklar (-1) ableiten.

Nur Bilder, deren Lizenzfeld gewerbliche Nutzung ohne Bearbeitungsverbot erlaubt (4 CC BY, 5 CC BY-SA, 7 ohne bekannte
Rechte, 8 US-Regierung). „ja“ heißt: Das Thema füllt mindestens 5 % der Fläche
(kleinere Dinge im Hintergrund meint weder das Album noch die Beschriftung). „nein“ heißt: weder das Thema
noch eine Klasse, die ihm ähnelt oder es verdecken kann, ist markiert. Alles dazwischen ist unklar und zählt nicht mit.

Aufruf: python3 coco_liste.py <Ordner mit instances_*.json und stuff_*.json> <Ausgabe.npz>
"""
import json, re, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

LIZENZ_OK = {4, 5, 7, 8}
# Thema: (Klassen für „ja“, Mindestanteil der Fläche, weitere Klassen, die ein „nein“ ausschließen)
THEMEN = {
    "meer": ({155}, .05, {178, 148, 154}), "berge": ({135}, .05, {127, 150, 160}),
    "gerichte": ({54, 58, 59, 60, 61, 153}, .05, {52, 53, 55, 56, 57, 121, 122, 170, 51}),
    "boote": ({9}, .05, set()), "flugzeuge": ({5}, .05, set()), "zuege": ({7}, .05, {147}),
    "hunde": ({18}, .05, set()), "katzen": ({17}, .05, set()), "pferde": ({19}, .05, set()), "voegel": ({16}, .05, set()),
    "autos": ({3}, .05, {6, 8}), "motorraeder": ({4}, .05, set()), "fahrraeder": ({2}, .05, set()),
    "blumen": ({119}, .05, {64, 86, 142, 122}),
}
# Klassen, die Text tragen: ohne sie ist ein Bild ein Gegenbeispiel für die Störer (Stoppschild, Bildschirme, Telefon, Buch, Banner, Pappe, Papier)
MIT_TEXT = [13, 72, 73, 77, 84, 92, 100, 139]
EINTRAG = re.compile(rb'"area": ([0-9.e+-]+), ?"iscrowd": \d, ?"image_id": (\d+), ?"bbox": \[[^\]]*\], ?"category_id": (\d+)')


def flaechen(datei):
    roh = datei.read_bytes()
    treffer = EINTRAG.findall(roh)
    if len(treffer) != roh.count(b'"image_id": '):
        raise ValueError(f"{datei.name}: nicht alle Einträge gelesen")
    return np.array([(int(b), int(k), float(a)) for a, b, k in treffer])


def main():
    ordner, ziel = Path(sys.argv[1]), Path(sys.argv[2])
    namen = [f"{art}_{teil}2017.json" for teil in ("train", "val") for art in ("instances", "stuff")]
    bilder = {}
    for teil in ("train", "val"):
        kopf = (ordner / f"instances_{teil}2017.json").read_bytes()
        von = kopf.index(b'"images": ') + 10
        for b in json.JSONDecoder().raw_decode(kopf[von:kopf.index(b'"annotations": ')].decode())[0]:
            bilder[b["id"]] = (teil, b["license"], b["width"] * b["height"])
    with Pool(4) as pool:
        eintraege = np.concatenate(pool.map(flaechen, [ordner / n for n in namen]))
    ids = np.array(sorted(bilder))
    groesse = np.array([bilder[i][2] for i in ids], float)
    anteil = np.zeros((len(ids), 184), np.float32)
    np.add.at(anteil, (np.searchsorted(ids, eintraege[:, 0].astype(int)), eintraege[:, 1].astype(int)), eintraege[:, 2])
    anteil /= groesse[:, None]
    mit_stuff = anteil[:, 92:].sum(1) > 0
    ok = np.array([bilder[i][1] in LIZENZ_OK for i in ids]) & mit_stuff
    wahr = np.full((len(ids), len(THEMEN)), -1, np.int8)
    for k, (ja, mindest, stoert) in enumerate(THEMEN.values()):
        a = anteil[:, sorted(ja)].sum(1)
        wahr[a >= mindest, k] = 1
        wahr[(a == 0) & (anteil[:, sorted(stoert)].sum(1) == 0 if stoert else True), k] = 0
    np.savez_compressed(ziel, ids=ids[ok], val=np.array([bilder[i][0] == "val" for i in ids])[ok],
                        lizenz=np.array([bilder[i][1] for i in ids])[ok], wahr=wahr[ok], themen=list(THEMEN), textfrei=anteil[ok][:, MIT_TEXT].sum(1) == 0)
    print("Bilder gesamt", len(ids), "ohne Flächen-Angaben", int((~mit_stuff).sum()), "Lizenz erlaubt", int(ok.sum()),
          "davon val", int((ok & np.array([bilder[i][0] == "val" for i in ids])).sum()))
    for k, name in enumerate(THEMEN):
        w = wahr[ok, k]
        print(f"{name:12} ja {int((w == 1).sum()):6} nein {int((w == 0).sum()):6} unklar {int((w == -1).sum()):6}")


if __name__ == "__main__":
    main()
