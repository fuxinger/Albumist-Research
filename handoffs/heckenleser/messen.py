"""Festes Prüfprotokoll. Ohne Argumente Tabellen, --km für Laufzeit und Speicher unter Linux."""

import argparse
import time
import numpy as np
import cv2 as cv
from scipy.spatial import cKDTree
from shapely.affinity import translate
from gaerten import garten, FAELLE
from lesen import lesen

START = 45012027
ANZAHL = 20
ZIELE = np.array([85, 90, 0.30, 0.30, 0.40])
MODI = ("Ohne Bild", "RGB20", "RGB40")


def teile(lines):
    pieces = []
    for q in lines:
        for a, b in zip(q["P"], q["P"][1:]):
            length = np.linalg.norm(b - a)
            if length <= 0:
                continue
            n = int(np.ceil(length / 0.10))
            d = (b - a) / length
            mid = a + np.outer((np.arange(n) + 0.5) * length / n, d)
            pieces.append(
                np.column_stack(
                    (mid, np.tile([*d, length / n, q["b"], q["h"]], (n, 1)))
                )
            )
    return np.vstack(pieces) if pieces else np.empty((0, 7))


def werte(truth, found):
    """Echte m, gemeldete m, zugeordnete m, längengewichtete Fehlersummen b/h/Lage."""
    a, b = teile(truth), teile(found)
    out = np.array([a[:, 4].sum(), b[:, 4].sum(), 0.0, 0.0, 0.0, 0.0])
    if not len(a) or not len(b):
        return out
    # Eindeutige Paarung, kleinste Distanz zuerst. Weder Doppelmeldung noch
    # Querung kann zusätzliche Länge gutschreiben.
    pairs = cKDTree(a[:, :2]).sparse_distance_matrix(
        cKDTree(b[:, :2]), 0.60, output_type="ndarray"
    )
    used_a = set()
    used_b = set()
    for i, j, d in np.sort(pairs, order=["v", "i", "j"]):
        if (
            i in used_a
            or j in used_b
            or abs(a[i, 2:4] @ b[j, 2:4]) < np.cos(np.deg2rad(25))
        ):
            continue
        used_a.add(i)
        used_b.add(j)
        w = min(a[i, 4], b[j, 4])
        out[2:] += w * np.array(
            [1.0, abs(a[i, 5] - b[j, 5]), abs(a[i, 6] - b[j, 6]), d]
        )
    return out


def quot(a, b):
    return a / b if b else np.nan


def metrics(row):
    t, p, m, *errors = row
    return np.array([quot(100 * m, t), quot(100 * m, p), *(quot(s, m) for s in errors)])


def tableline(label, row):
    def fmt(x):
        return "–" if not np.isfinite(x) else f"{x:.2f}".replace(".", ",")

    print("| " + " | ".join([label, *map(fmt, [*row[:3], *metrics(row)])]) + " |")


def messen():
    rows = {mode: [] for mode in MODI}
    for i, fall in enumerate(FAELLE):
        for j in range(ANZAHL):
            seed = START + i * 100 + j
            d, g, a, r, t = garten(fall, seed)
            for mode, img in zip(
                MODI,
                [
                    None,
                    r,
                    cv.resize(r, None, fx=0.5, fy=0.5, interpolation=cv.INTER_AREA),
                ],
            ):
                pred = lesen(d, g, a, img, y1=40)
                rows[mode].append((fall, seed, werte(t, pred)))
    for mode, cases in rows.items():
        print(f"\n### {mode}\n")
        print(
            "| Fall | Echt m | Gemeldet m | Treffer m | Gefunden % | Präzision % | Breite Δ m | Höhe Δ m | Lage Δ m |"
        )
        print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for f in FAELLE:
            tableline(f, np.sum([r for k, s, r in cases if k == f], axis=0))
        total = np.sum([r for k, s, r in cases], axis=0)
        tableline("**Gesamt**", total)
        ok = (metrics(total) - ZIELE) * [1, 1, -1, -1, -1] >= 0
        print(
            "\nZiele in Spaltenreihenfolge ab „Gefunden“ — "
            + ", ".join("ja" if x else "nein" for x in ok)
            + ".\n"
        )
        worst = sorted(
            cases, key=lambda q: q[2][0] + q[2][1] - 2 * q[2][2], reverse=True
        )[:3]
        for f, s, (t, p, m, *_) in worst:
            print(
                f"- {f} (Seed {s}) — {t-m:.2f} m übersehen, {p-m:.2f} m zu viel gemeldet.".replace(
                    ".", ","
                ).rstrip(
                    ","
                )
                + "."
            )


def kilometer():
    import resource
    import os

    if hasattr(os, "sched_setaffinity"):
        os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    # 625 Gärten lückenlos auf einer Kachel, einschließlich Gebäude und Farbbild.
    dom = np.empty((5000, 5000), "f")
    dgm = np.empty((1000, 1000), "f")
    rgb = np.empty((5000, 5000, 3), "B")
    houses = []
    patterns = [garten(f, 8100 + i) for i, f in enumerate(FAELLE)]
    for k in range(625):
        y, x = divmod(k, 25)
        d, g, h, r, _ = patterns[k % len(patterns)]
        dom[y * 200 : y * 200 + 200, x * 200 : x * 200 + 200] = d
        dgm[y * 40 : y * 40 + 40, x * 40 : x * 40 + 40] = g
        rgb[y * 200 : y * 200 + 200, x * 200 : x * 200 + 200] = r
        houses.extend(translate(b, 40 * x, 40 * (24 - y)) for b in h)
    for img in (None, rgb):
        start = time.perf_counter()
        lines = lesen(dom, dgm, houses, img, y1=1000)
        print(
            "ohne" if img is None else "RGB20",
            len(lines),
            round(time.perf_counter() - start, 3),
            "s",
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "KiB maxRSS",
        )


if __name__ == "__main__":
    cv.setNumThreads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--km", action="store_true")
    if parser.parse_args().km:
        kilometer()
    else:
        messen()
