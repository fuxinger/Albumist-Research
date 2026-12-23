#!/usr/bin/env python3
"""A139 klein: Nachtrag, NICHT im Plan. Nach dem Ergebnis geschrieben (23.12.2026), nur beschreibend, ohne Urteil und ohne Intervall.

1. Sehenswürdigkeiten, Architektur und Sonnenuntergang tragen im Reise-Satz kein Urteil (Menschenprobe). Hier stehen nur die Anteile.
2. Meer: Die Grenze hängt an wenigen Fotos. Zwei davon sind strittig (ein Surfer in einer Welle und Kinder in einem Boot am Wasser stehen in
   COCO-Stuff als „kein Meer“). Hier steht, was ohne sie herauskäme.
3. Störer, wenn nur 1 von 100 guten Reisefotos verloren gehen darf statt so viele wie heute.

Aufruf: python3 nachtrag.py ergebnis/ergebnis.npz > ergebnis/nachtrag.json
"""
import json, sys

import numpy as np

ARME = ("A1s", "A2", "A3", "A4", "B", "C", "D")
STRITTIG = ("c000000286430", "c000000221012")


def main():
    z = np.load(sys.argv[1])
    werte, quelle = {a: z[a] for a in ARME}, z["quelle"]
    themen, wahr = list(z["themen"]), dict(zip(z["wahr_themen"], z["wahr"].T))

    def gefunden(spalte, ja, nein, heute=None, anteil=None):
        k = int((nein & heute).sum()) if anteil is None else int(anteil * nein.sum())
        grenze = {a: np.sort(w[nein, spalte])[::-1][k] for a, w in werte.items()}
        aus = {"richtige": int(ja.sum()), "erlaubte_falsche": k, "unter": int(nein.sum())}
        if heute is not None:
            aus["A1"] = round(100 * float(heute[ja].mean()), 1)
        return aus | {a: round(100 * float((w[ja, spalte] > grenze[a]).mean()), 1) for a, w in werte.items()}

    aus = {"hinweis": "nachträglich, nur beschreibend, kein Urteil", "ohne_urteil": {}, "meer": {}, "stoerer_1_von_100": {}}
    reise = quelle == "reise"
    for t in ("sehen", "archi", "sonne"):
        i = themen.index(t)
        aus["ohne_urteil"][t] = gefunden(i, (wahr[t] == 1) & reise, (wahr[t] == 0) & reise, z["A1s"][:, i] >= np.float32(.8))
    i, ohne = themen.index("meer"), ~np.isin(z["id"], STRITTIG) & np.isin(quelle, ("reise", "coco"))
    for name, m in (("wie_im_plan", np.isin(quelle, ("reise", "coco"))), ("ohne_zwei_strittige", ohne)):
        for q in ("reise", "coco"):
            aus["meer"][f"{name}_{q}"] = gefunden(i, (wahr["meer"] == 1) & (quelle == q), (wahr["meer"] == 0) & m, z["A1s"][:, i] >= np.float32(.8))
    arten = np.stack([wahr[t] for t in ("beleg", "ticket", "karte", "dokument", "schild")])
    beschriftet = np.isin(quelle, ("reise", "stoerer"))
    gut, heute = beschriftet & (arten == 0).all(0) & reise, z["utility"] | (z["dokument"] >= np.float32(.5))
    aus["gute_reisefotos_heute_verloren"] = [int((gut & heute).sum()), int(gut.sum())]
    for t in ("ticket", "dokument", "schild"):
        ja = (wahr[t] == 1) & beschriftet
        aus["stoerer_1_von_100"][t] = {"heute_bei_mehr_verlust": round(100 * float(heute[ja].mean()), 1)} | gefunden(themen.index("stoerer"), ja, gut, anteil=.01)
    print(json.dumps(aus, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
