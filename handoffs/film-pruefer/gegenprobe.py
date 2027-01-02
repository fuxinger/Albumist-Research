"""Festes Prüfprotokoll. Ein Aufruf über sieben andere Filme. Keine Medienablage."""

import argparse, json, random
from pathlib import Path
from collections import Counter
import numpy as np
import cv2 as cv
from film_pruefen import analyse, info, frames
from referenz import filme

SEED = 5402917


def impfen(bilder, start, klasse, stufe, versuch, rng):
    h, w = bilder[0].shape[:2]
    x, y = int(w * rng.uniform(0.25, 0.55)), int(h * rng.uniform(0.25, 0.55))
    ergebnis = list(bilder)
    for j in range(start, len(bilder)):
        a = bilder[j].copy()
        k = j - start
        if klasse == 1:
            if k < (1, 3, 7)[stufe]:
                a = bilder[start - 1]
        elif klasse == 2:
            delta = max(1, round(w * (0.008, 0.04, 0.12)[stufe]))
            a = cv.warpAffine(
                a,
                np.float32([[1, 0, delta], [0, 1, 0]]),
                (w, h),
                borderMode=cv.BORDER_REFLECT,
            )
        elif klasse == 3:
            # Vorhandenes Detail aus derselben Szene schlagartig einblenden.
            r = int(h * (0.09, 0.23, 0.38)[stufe])
            a[y : y + r, x : x + r] = a[-r:, :r].copy()
        elif klasse == 4:
            r = int(0.30 * h)
            b = a[y : y + r, x : x + r]
            m = (7, 22, 44)[stufe] * (-1 if k % 2 else 1)
            b[:] = np.clip(b.astype("i2") + m, 0, 255)
        elif klasse == 5:
            r = round(h * (0.09, 0.21, 0.38)[stufe])
            a[y : y + r, x : x + r] = 0
        elif klasse == 6:
            if versuch % 2 == 0:
                r = int(w * (0.17, 0.43, 0.66)[stufe])
                b = (w - r) // 2
                a[:, b : b + r] = cv.GaussianBlur(
                    a[:, b : b + r], (0, 0), (1.2, 3.0, 6.0)[stufe]
                )
            else:
                # Eine gekachelte Textur nimmt mehr und mehr des Bilds ein.
                r = int(w * (0.38, 0.80, 1.0)[stufe])
                a[:, :r] = np.tile(a[:, x : x + 23], (1, r // 23 + 1, 1))[:, :r]
        elif klasse == 7:
            v = (7, 24, 53)[stufe]
            a = np.clip(
                a.astype("i2") + (v if versuch % 2 else [v, 0, -v]), 0, 255
            ).astype("B")
        elif klasse == 8:
            # Kamerasimulation ohne Telemetrie. Nur noch den unteren Bildstreifen sehen.
            a = cv.resize(a[int(h * (0.34, 0.58, 0.76)[stufe]) :], (w, h))
        ergebnis[j] = a
    return ergebnis


def pruefen(root):
    rng = random.Random(SEED)
    faelle = []
    leerlauf = []
    for ix, (p, item) in enumerate(filme(root, True)):
        ts, fps, sz = info(p)
        # Reproduzierbar verteilte Startpunkte, unabhängig vom Bildinhalt.
        auswahl = []
        for k in range(1, 9):
            for s in range(3):
                for v in range(10):
                    if (v + k + 3 * s) % 7 != ix:
                        continue
                    vor = round(0.32 * fps)
                    lang = round((3.45 if k == 8 else 0.48) * fps)
                    start = rng.randrange(
                        vor + round(0.3 * fps), len(ts) - lang - round(0.3 * fps)
                    )
                    auswahl.append((k, s, v, start, vor, lang, rng.randrange(2**32)))
        # Nur die benötigten Ausschnitte behalten, alle Bilder einmal unverändert messen.
        indices = {
            i
            for _, _, _, start, vor, lang, _ in auswahl
            for i in range(start - vor, start + lang)
        }
        cache = {}

        def eingang():
            for i, x in enumerate(frames(p, sz)):
                if i in indices:
                    cache[i] = x
                yield x

        basis = analyse(eingang(), ts, fps)
        leerlauf.append(
            dict(
                id=item["id"],
                sekunden=basis["dauer_s"],
                bilder=len(ts),
                meldungen=len(basis["funde"]),
                je_messung=dict(Counter(e["messung"] for e in basis["funde"])),
            )
        )
        for k, s, v, start, vor, lang, seed in auswahl:
            a, b = start - vor, start + lang
            original = [cache[i] for i in range(a, b)]
            neu = impfen(original, vor, k, s, v, random.Random(seed))

            def fund(clip):
                result = analyse(clip, ts[a:b] - ts[a], fps)
                return [
                    e["messung"]
                    for e in result["funde"]
                    if e["klasse"] == k
                    and abs(e["von_s"] + ts[a] - ts[start]) <= 0.5
                    and e["bild"] >= vor
                ]

            alt = fund(original)
            neu_fund = fund(neu)
            faelle.append(
                dict(
                    id=item["id"],
                    klasse=k,
                    stufe=s,
                    versuch=v,
                    bild=start,
                    sekunde=float(ts[start]),
                    alt=alt,
                    neu=neu_fund,
                    treffer=bool(set(neu_fund) - set(alt)),
                )
            )
        print(item["id"], len(faelle), flush=True)
    assert len(faelle) == 240
    return dict(seed=SEED, unveraendert=leerlauf, faelle=faelle)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ordner")
    parser.add_argument("ziel", type=Path)
    args = parser.parse_args()
    result = pruefen(args.ordner)
    args.ziel.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
