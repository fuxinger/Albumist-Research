#!/usr/bin/env python3
"""A139 klein, Schritt 3: die Entscheidungsregel mit erfundenen Teilnehmern durchspielen, bevor echte Zahlen da sind.

Je Fall werden viele erfundene Prüfteile gezogen (Mengen wie gezählt, Fehler zweier Teilnehmer am selben Bild hängen zusammen,
Fotos desselben Kontos ähneln sich) und mit regel.py beurteilt. Ausgabe: wie oft welches Urteil kommt.

Aufruf: python3 regel_probe.py [Wiederholungen] [Konten im Prüfteil] [Fotos je Konto]
"""
import json, sys
from collections import Counter
from multiprocessing import Pool
from statistics import NormalDist

import numpy as np

import regel

N = NormalDist()
# Anteil der Ja-Fotos je Thema 1a im Reise-Satz (Annahme bis zur Beschriftungs-Probe) und Ja/Nein-Zahlen in COCO (Prüfteil, gezählt)
REISE = {"meer": .10, "berge": .10, "seen": .04, "wald": .05, "sonnenuntergang": .03, "sehenswuerdigkeiten": .15, "architektur": .25,
         "kunst": .05, "gerichte": .04, "boote": .05, "flugzeuge": .02, "zuege": .02}
COCO = {"meer": (722, 14350), "berge": (355, 14600), "gerichte": (985, 13300), "boote": (329, 15600), "flugzeuge": (473, 15500), "zuege": (547, 15400)}
APPLE, APPLE_FALSCH = .45, .003  # gefundene richtige und falsche Fotos von Apple heute (Annahme)
MINDESTENS = 40
# Fall: (Gewinn des eigenen Modells, Gewinn des besten Apple-Kopfs, zusätzliche falsche je 1.000, erwartetes Urteil)
FAELLE = {
    "viel besser als alles": (.25, .05, 0, "Eigenes Modell lohnt sich"),
    "nur die Regel war schwach": (.20, .20, 0, "Apple mit besserer Regel"),
    "alle gleich gut": (0, 0, 0, "Apple reicht"),
    "eigenes schlechter": (-.10, 0, 0, "Apple reicht"),
    "besser, aber viele falsche": (.25, .02, 5, "Unklar"),
    "knapp besser (4 Punkte)": (.04, .02, 0, "Unklar"),
}


def ziehen(z, wahr, gruppe, p_ja, p_nein, bild, konto):
    eigen = z.standard_normal(wahr.shape)
    hang = np.sqrt(.5) * bild + np.sqrt(.15) * konto[gruppe] + np.sqrt(.35) * eigen
    grenze = np.where(wahr == 1, N.inv_cdf(1 - p_ja), N.inv_cdf(1 - p_nein))
    return hang > grenze


def ein_lauf(auftrag):
    fall, start, konten, je = auftrag
    g_eigen, g_kopf, extra, _ = FAELLE[fall]
    z = np.random.default_rng([start, 7])
    aus = {}
    for quelle in ("reise", "coco"):
        if quelle == "reise":
            gruppe = np.repeat(np.arange(konten), je)
            haeufung = z.standard_normal((konten, len(REISE)))[gruppe] * np.sqrt(.4) + z.standard_normal((len(gruppe), len(REISE))) * np.sqrt(.6)
            wahr = (haeufung > np.array([N.inv_cdf(1 - p) for p in REISE.values()])).astype(np.int8)
            wahr = wahr[:, (wahr == 1).sum(0) >= MINDESTENS]  # seltenere Themen werden nur beschrieben
        else:
            je_thema = np.array(list(COCO.values()))
            n = int(je_thema.sum(1).max())
            gruppe = np.arange(n)
            wahr = np.full((n, len(COCO)), -1, np.int8)
            for t, (ja, nein) in enumerate(je_thema):
                o = z.permutation(n)
                wahr[o[:ja], t], wahr[o[ja:ja + nein], t] = 1, 0
        bild, konto = z.standard_normal(wahr.shape), z.standard_normal((gruppe.max() + 1, wahr.shape[1]))
        arm = lambda g, f=0: ziehen(z, wahr, gruppe, min(APPLE + g, .97), APPLE_FALSCH + f / 1000, bild, konto)
        a1, kopf = arm(0), arm(g_kopf)
        eigene = {"B": arm(g_eigen, extra), "C": arm(g_eigen - .05, extra), "D": arm(g_eigen - .05, extra)}
        v = lambda x, y: regel.vergleich(wahr, gruppe, x, y, start=start, ziehungen=1000)
        aus[quelle] = ({n: v(x, a1) for n, x in eigene.items()}, {"A2": v(kopf, a1)}, {n: v(x, kopf) for n, x in eigene.items()})
    r, c = aus["reise"], aus["coco"]

    # Gewinn aus dem Reise-Satz, falsche Fotos und Verluste je Thema aus COCO (dort gibt es genug Gegenbeispiele)
    def zusammen(k, n):
        return {"gewinn": r[k][n]["gewinn"], "falsche_je_1000": c[k][n]["falsche_je_1000"], "je_thema": c[k][n]["je_thema"]}
    richtung = {n: c[k][n]["gewinn"][0] for k in (0, 1) for n in c[k]}
    urteil, _ = regel.urteil({n: zusammen(0, n) for n in r[0]}, {"A2": zusammen(1, "A2")}, r[2], richtung)
    return fall, urteil, r[0]["B"]["gewinn"], c[0]["B"]["gewinn"], c[0]["B"]["falsche_je_1000"]


def main():
    mal = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    konten = int(sys.argv[2]) if len(sys.argv) > 2 else 75
    je = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    with Pool(4) as pool:
        laeufe = pool.map(ein_lauf, [(f, s, konten, je) for f in FAELLE for s in range(mal)], chunksize=4)
    print(f"Prüfteil: {konten} Konten × {je} Fotos, {mal} Wiederholungen je Fall")
    for fall, (_, _, _, soll) in FAELLE.items():
        l = [x for x in laeufe if x[0] == fall]
        breite = lambda k: round(float(np.mean([x[k][2] - x[k][1] for x in l])) / 2, 2)
        print(json.dumps({"fall": fall, "soll": soll, "urteile": dict(Counter(x[1] for x in l)), "halbe_spanne_reise": breite(2),
                          "halbe_spanne_coco": breite(3), "halbe_spanne_falsche": breite(4)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
