"""Festes Vorgehen. Nur Originalfilme der ERSTEN Probe dienen zum Einstellen."""

import json, sys, math
from pathlib import Path
from film_pruefen import analyse, frames, info, REGELN
from referenz import filme


def score(e):
    return float(e["wert"] / REGELN[e["messung"]][1])


def lernen(root):
    roh = []
    for p, item in filme(root, True):
        if item["id"] not in ("103", "105", "106"):
            continue
        ts, fps, sz = info(p)
        a = analyse(frames(p, sz), ts, fps)
        roh.append(
            dict(
                id=item["id"],
                sekunden=a["dauer_s"],
                werte=[[e["klasse"], score(e)] for e in a["funde"]],
            )
        )
        print(item["id"], len(a["funde"]), flush=True)
    return roh


def grenzen(roh):
    minuten = sum(a["sekunden"] for a in roh) / 60
    antwort = {}
    # Die zuerst zusammengefassten Kandidaten bleiben bei allen Grenzwerten gleich.
    # Bei Gleichstand die gesamte Grenzgruppe ausschließen.
    for rate in ("1", "3", "10", "gesamt"):
        zeile = []
        for k in range(1, 9):
            werte = sorted(
                [w for a in roh for gruppe, w in a["werte"] if gruppe == k],
                reverse=True,
            )
            n = math.floor(minuten * (1 / 8 if rate == "gesamt" else int(rate)))
            zeile.append(math.nextafter(werte[n], math.inf) if len(werte) > n else 1.0)
        antwort[rate] = zeile
    return antwort


if __name__ == "__main__":
    roh = lernen(sys.argv[1])
    Path(sys.argv[2]).write_text(
        json.dumps(dict(lernen=roh, grenzen=grenzen(roh)), indent=2) + "\n"
    )
