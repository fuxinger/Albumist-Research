#!/usr/bin/env python3
"""A139 klein, Schritt 3: die Entscheidungsregel mit erfundenen Teilnehmern durchspielen, mit den Mengen des echten Prüfteils.

Jeder Teilnehmer hat je Bild einen Wert: Thema ja/nein plus Rauschen, das zur Hälfte allen gemeinsam ist und teils am Konto hängt. Damit
macht auch das Setzen der Grenze Fehler wie in Wirklichkeit.
Aufruf: python3 regel_probe.py [Wiederholungen] [Ziehungen]
"""
import os, sys
from collections import Counter
from multiprocessing import Pool
from statistics import NormalDist

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

import regel

# Häufigkeit je Thema auf Reisen (Probe mit 100 Fotos) und Ja/Nein-Mengen im COCO-Prüfteil
REISE = {"archi": .21, "berge": .14, "sehen": .08, "meer": .07, "kunst": .04, "wald": .04, "seen": .03, "sonne": .015, "flug": .01, "boote": .01, "essen": .01, "zug": .005}
COCO = {"meer": (690, 14350), "berge": (369, 14600), "essen": (989, 13300), "flug": (390, 15500), "zug": (490, 15400)}
ALLTAG = {"hund": (322, 15300), "katze": (399, 15400), "pferd": (328, 15400), "auto": (448, 13600), "motorrad": (306, 15400)}
ALLTAG_REISE = {"hund": .03, "katze": .005, "pferd": .01, "auto": .08, "motorrad": .03}
APPLE, EIGENE = ["A1s", "A2", "A3", "A4"], ["B", "C", "D"]
N = NormalDist()
# Fall: (gefunden bei gleicher Fehlerquote: Apple heute, beste Apple-Regel, bestes eigenes Modell, übrige), erwartetes Urteil
FAELLE = {
    "alle gleich, Schwelle heute zu streng": ((20, 50, 50, 50), "Apple mit besserer Regel"),
    "eigenes 3 besser als die beste Regel": ((20, 50, 53, 45), "Apple mit besserer Regel"),
    "eigenes 10 besser": ((20, 50, 60, 45), "Eigenes Modell lohnt sich"),
    "eigenes 20 besser": ((20, 50, 70, 45), "Eigenes Modell lohnt sich"),
    "eigenes 30 besser": ((20, 50, 80, 45), "Eigenes Modell lohnt sich"),
    "alle wie heute": ((50, 50, 50, 50), "Apple reicht"),
}


def lauf(a):
    aufgabe, (heute, regel_gut, eigen, rest), start, ziehungen, q = a
    REISE_, COCO_ = (REISE, COCO) if aufgabe == "1a" else (ALLTAG_REISE, ALLTAG)
    T = len(REISE_)
    z = np.random.default_rng([start, 11])
    d = {n: N.inv_cdf(1 - q) + N.inv_cdf(p / 100) for n, p in
         {"A1s": regel_gut, "A2": rest, "A3": rest, "A4": regel_gut, "B": eigen, "C": rest, "D": rest}.items()}
    d["A1"] = N.inv_cdf(1 - q) + N.inv_cdf(heute / 100)
    konto = np.repeat(np.arange(200), 10)
    h = z.normal(size=(200, T))[konto] * .4 ** .5 + z.normal(size=(2000, T)) * .6 ** .5
    wr = h > np.array([N.inv_cdf(1 - p) for p in REISE_.values()])
    gr, gc = regel.gewichte(konto, 1, ziehungen), regel.gewichte(np.arange(16_000), 2, ziehungen)
    Q = {"reise": {n: [] for n in d}, "coco": {n: [] for n in d}}
    for t, name in enumerate(REISE_):
        ja = wr[:, t]
        cj, cn = COCO_.get(name, (0, 0))
        w = np.concatenate([ja, np.arange(cj + cn) < cj])
        gruppe = np.concatenate([konto, 200 + np.arange(cj + cn)])
        gemein, je_konto = z.normal(size=len(w)) * .5 ** .5, z.normal(size=200 + cj + cn)[gruppe] * .15 ** .5
        s = {n: gemein + je_konto + z.normal(size=len(w)) * .35 ** .5 + x * w for n, x in d.items()}
        g = np.concatenate([gr, gc[:, :cj + cn]], 1)
        nein = np.flatnonzero(~w)
        erlaubt = g[:, nein[s["A1"][nein] > N.inv_cdf(1 - q)]].sum(1, dtype=np.int32)
        for n in d:
            grenze = np.full(len(g), N.inv_cdf(1 - q)) if n == "A1" else regel.grenzen(s[n][nein], erlaubt, g[:, nein])
            if ja.sum() >= 40:
                Q["reise"][n].append(regel.anteil(s[n][:2000][ja], grenze, gr[:, ja]))
            if cj:
                Q["coco"][n].append(regel.anteil(s[n][2000:2000 + cj], grenze, gc[:, :cj]))
    Q = {k: {n: np.stack(v, 1) for n, v in w.items()} for k, w in Q.items() if w["A1"]}
    haupt, zweit = ("reise", "coco") if aufgabe == "1a" else ("coco", "reise")
    v, c = ({n: regel.vergleich(w[n], w["A1"]) for n in APPLE + EIGENE} if w else None for w in (Q[haupt], Q.get(zweit)))
    beste = max(APPLE, key=lambda n: v[n]["gewinn"][0])
    b = {n: regel.vergleich(Q[haupt][n], Q[haupt][beste]) for n in EIGENE}
    b2 = {n: regel.vergleich(Q[zweit][n], Q[zweit][beste]) for n in EIGENE} if zweit in Q else None
    x = b["B"]["gewinn"]
    return regel.urteil({n: v[n] for n in EIGENE}, {n: v[n] for n in APPLE}, b, c, b2)[0], x[0], (x[2] - x[1]) / 2


def main():
    wie_oft, ziehungen = int(sys.argv[1]) if len(sys.argv) > 1 else 20, int(sys.argv[2]) if len(sys.argv) > 2 else 400
    with Pool() as pool:
        for aufgabe in sys.argv[3:] or ("1a", "1b"):
            for q in (.0003, .001):
                print(f"Aufgabe {aufgabe}, Apple heute zeigt {1000 * q} falsche Fotos je 1.000")
                for name, (punkte, soll) in FAELLE.items():
                    e = pool.map(lauf, [(aufgabe, punkte, k, ziehungen, q) for k in range(wie_oft)], chunksize=1)
                    print(f"  {name:38} soll „{soll}“: {dict(Counter(x[0] for x in e))}; B gegen beste Regel {np.mean([x[1] for x in e]):.1f}, halbe Spanne {np.mean([x[2] for x in e]):.1f}", flush=True)


if __name__ == "__main__":
    main()
