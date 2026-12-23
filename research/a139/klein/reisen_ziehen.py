#!/usr/bin/env python3
"""A139 klein: echte Reisen aus den YFCC-Metadaten ziehen (ohne ein Bild anzusehen und ohne nach Motiv zu suchen).

Zuhause: das 0,25-Grad-Feld mit den meisten Aufnahmetagen (mindestens 15) eines Kontos mit mindestens 30 Aufnahmetagen.
Reise: Fotos mehr als 80 km vom Zuhause, ohne Pause über 72 Stunden, an 2 bis 30 Tagen, mit mindestens 24 frei nutzbaren Fotos
(CC0, gemeinfrei, CC BY, CC BY-SA). Je Konto höchstens eine Reise. Gezogen werden Konten, dann je Konto eine Reise, dann
Fotos, alles mit festem Startwert über Kurzwerte der Fotonummern: derselbe Bestand gibt immer dieselbe Auswahl.

Aufruf: python3 reisen_ziehen.py <Ordner von yfcc_scan.py> <Ausgabeordner> [Konten]
"""
import csv, hashlib, json, sys
from pathlib import Path

import numpy as np

START = "A139-klein-1"
JE_REISE, SERIEN, SERIE_LAENGE, SERIE_MINUTEN = 10, 2, 3, 3
LIZENZNAME = {1: "CC BY 2.0", 2: "CC BY-SA 2.0", 3: "CC0 1.0", 4: "Public Domain Mark 1.0"}


def los(*teile):
    return int.from_bytes(hashlib.sha256("|".join(map(str, (START, *teile))).encode()).digest()[:8], "big")


def bildadresse(z):
    quelle = f"http://farm{z['farm']}.staticflickr.com/{z['server']}/{z['foto']}_{int(z['geheim']):010x}.jpg"
    k = "".join("%x" % b for b in hashlib.md5(quelle.encode()).digest())
    return f"https://multimedia-commons.s3-us-west-2.amazonaws.com/data/images/{k[:3]}/{k[3:6]}/{k}.jpg"


def reisen(z):
    """Reisen eines Kontos (nach Zeit sortiert) als Listen von Zeilennummern."""
    tag = z["minute"] // 1440
    if len(np.unique(tag)) < 30:
        return []
    feld = np.floor(z["breite"] / .25).astype(np.int64) * 10_000 + np.floor(z["laenge"] / .25).astype(np.int64)
    paare = np.unique(np.stack([feld, tag]), axis=1)[0]
    felder, tage = np.unique(paare, return_counts=True)
    if tage.max() < 15:
        return []
    daheim = feld == felder[tage.argmax()]
    lat0, lon0 = np.radians(np.median(z["breite"][daheim])), np.radians(np.median(z["laenge"][daheim]))
    lat, lon = np.radians(z["breite"].astype(float)), np.radians(z["laenge"].astype(float))
    h = np.sin((lat - lat0) / 2) ** 2 + np.cos(lat) * np.cos(lat0) * np.sin((lon - lon0) / 2) ** 2
    fern = np.flatnonzero(12742 * np.arcsin(np.sqrt(np.clip(h, 0, 1))) > 80)
    if len(fern) < 24:
        return []
    ergebnis = []
    for r in np.split(fern, np.flatnonzero(np.diff(z["minute"][fern]) > 72 * 60) + 1):
        frei = r[(z["lizenz"][r] >= 1) & (z["lizenz"][r] <= 4)]
        n = len(np.unique(tag[r]))
        if len(frei) >= 24 and 2 <= n <= 30 and tag[r[-1]] - tag[r[0]] <= 30:
            ergebnis.append(frei)
    return ergebnis


def main():
    quelle, ziel = Path(sys.argv[1]), Path(sys.argv[2])
    konten_ziel = int(sys.argv[3]) if len(sys.argv) > 3 else 150
    ziel.mkdir(mode=0o700, parents=True, exist_ok=True)
    teile = []
    for datei in sorted(quelle.glob("teil-*.npy")):
        z = np.load(datei)
        teile.append(z[(z["genau"] >= 11) & (z["genau"] <= 16) & (z["minute"] >= 12784 * 1440) & (z["minute"] < 16192 * 1440)
                       & (np.abs(z["breite"]) + np.abs(z["laenge"]) > .01)])
    alles = np.concatenate(teile)
    alles = alles[np.lexsort((alles["foto"], alles["minute"], alles["konto"]))]
    grenzen = np.flatnonzero(np.diff(alles["konto"])) + 1
    gruppen = [g for g in np.split(np.arange(len(alles)), grenzen) if len(g) >= 40]
    kandidaten = []
    for g in gruppen:
        z = alles[g]
        if ((z["lizenz"] >= 1) & (z["lizenz"] <= 4)).sum() < 24:
            continue
        liste = reisen(z)
        if liste:
            kandidaten.append((los("konto", int(z["foto"].min())), g, liste))
    kandidaten.sort(key=lambda k: k[0])
    zeilen = []
    for nummer, (_, g, liste) in enumerate(kandidaten[:konten_ziel], 1):
        z = alles[g]
        r = min(liste, key=lambda x: los("reise", int(z["foto"][x[0]])))
        teil = "entwicklung" if nummer % 2 and nummer < 200 else "pruef"  # 100 Konten Entwicklung, 200 Prüfteil
        gezogen = sorted(r, key=lambda i: los("foto", int(z["foto"][i])))[:JE_REISE]
        benutzt = set(gezogen)
        for i in gezogen:
            zeilen.append((f"r{nummer:03}", teil, "motiv", "", z[i]))
        # Serien für „bestes Foto“ und „fast gleiche“: aufeinanderfolgende Fotos im Abstand von höchstens 3 Minuten
        serien = []
        for a in sorted(range(len(r) - SERIE_LAENGE + 1), key=lambda i: los("serie", int(z["foto"][r[i]]))):
            fenster = r[a:a + SERIE_LAENGE]
            if (np.diff(z["minute"][fenster]) <= SERIE_MINUTEN).all() and not benutzt & set(fenster):
                serien.append(fenster)
                benutzt |= set(fenster)
            if len(serien) == SERIEN:
                break
        for s, fenster in enumerate(serien, 1):
            for i in fenster:
                zeilen.append((f"r{nummer:03}", teil, "serie", f"r{nummer:03}-{s}", z[i]))
    with open(ziel / "reisesatz.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "reise", "teil", "zweck", "serie", "foto", "lizenz", "adresse"])
        for k, (reise, teil, zweck, serie, z) in enumerate(zeilen, 1):
            w.writerow([f"y{k:05}", reise, teil, zweck, serie, int(z["foto"]), LIZENZNAME[int(z["lizenz"])], bildadresse(z)])
    laengen = [len(l[2]) for l in kandidaten]
    print(json.dumps({"fotos_mit_ort_und_zeit": len(alles), "konten": len(grenzen) + 1, "konten_mit_reise": len(kandidaten),
                      "reisen": sum(laengen), "gezogen_konten": min(konten_ziel, len(kandidaten)), "zeilen": len(zeilen),
                      "motiv": sum(z[2] == "motiv" for z in zeilen), "serien": len({z[3] for z in zeilen if z[3]}),
                      "lizenzen": {n: sum(int(z[4]["lizenz"]) == k for z in zeilen) for k, n in LIZENZNAME.items()}}, indent=1))


if __name__ == "__main__":
    main()
