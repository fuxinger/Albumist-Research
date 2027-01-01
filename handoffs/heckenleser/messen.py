"""Festes Prüfprotokoll. Ohne Argumente Tabellen, --km für Laufzeit und Speicher unter Linux."""

import argparse
import time
import numpy as np
import cv2 as cv
from scipy.spatial import cKDTree
from shapely.affinity import translate
from gaerten import garten, FAELLE, ALT
from lesen import lesen

START = 46012027
ANZAHL = 40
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


def knoten(truth, found):
    """Ecken, T- und Kreuzstöße. Ausfälle und echte Trennungen separat zählen."""
    from shapely import LineString, Point, union_all, get_parts

    def key(p):
        return tuple(np.round(p, 5))

    arms = {}
    for line in get_parts(
        union_all([LineString(q["P"]) for q in truth], grid_size=0.001)
    ):
        points = np.array(line.coords)
        for a, b in zip(points, points[1:]):
            if np.linalg.norm(a - b) < 0.001:
                continue
            u = (b - a) / np.linalg.norm(b - a)
            arms.setdefault(key(a), []).append(u)
            arms.setdefault(key(b), []).append(-u)
    parts = [LineString(q["P"]) for q in found]
    result = np.zeros(3, int)
    for p, directions in arms.items():
        if len(directions) < 2 or (
            len(directions) == 2 and directions[0] @ directions[1] < -0.8
        ):
            continue
        result[0] += 1
        zone = Point(p).buffer(1.8)
        nearby = [x.intersection(zone) for x in parts if x.intersects(zone)]
        tips = [Point(p + u) for u in directions]
        if any(not any(t.distance(x) <= 0.60 for x in nearby) for t in tips):
            result[1] += 1
            continue
        # Eine Kette aus Linien mit Lücken bis 50 cm muss alle Arme verbinden.
        reach = {i for i, x in enumerate(nearby) if tips[0].distance(x) <= 0.6}
        while True:
            expanded = reach | {
                i
                for i, x in enumerate(nearby)
                if any(x.distance(nearby[k]) <= 0.500001 for k in reach)
            }
            if expanded == reach:
                break
            reach = expanded
        if not all(any(t.distance(nearby[k]) <= 0.60 for k in reach) for t in tips):
            result[2] += 1
    return result


def messen(vergleich=None):
    if vergleich:
        from importlib.util import spec_from_file_location, module_from_spec

        spec = spec_from_file_location("basis45", vergleich)
        alt = module_from_spec(spec)
        spec.loader.exec_module(alt)
    rows = {mode: [] for mode in MODI}
    gaps = {mode: {} for mode in MODI}
    checks = {mode: 0 for mode in MODI}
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
                old = (
                    werte(t, alt.lesen(d, g, a, img, y1=40))
                    if vergleich
                    else np.zeros(6)
                )
                rows[mode].append((fall, seed, werte(t, pred), old))
                if fall in (
                    "Ecke",
                    "T-Stoß",
                    "U-Form",
                    "Ring mit Tor",
                    "Vier Gärten",
                    "Hausring",
                ):
                    gaps[mode].setdefault(fall, np.zeros(3, int))[:] += knoten(t, pred)
            if fall == "Baum":
                d, g, a, r, _ = garten(fall, seed, endet=True)
                for mode, img in zip(
                    MODI,
                    [
                        None,
                        r,
                        cv.resize(r, None, fx=0.5, fy=0.5, interpolation=cv.INTER_AREA),
                    ],
                ):
                    checks[mode] += any(
                        q["sicher"] == 0.30 for q in lesen(d, g, a, img, y1=40)
                    )
    for mode, cases in rows.items():
        print(f"\n### {mode}\n")
        print(
            "| Fall | Echt m | Gemeldet m | Treffer m | Fund 45 % | Fund 46 % | Präz. 45 % | Präz. 46 % | Δ b m | Δ h m | Δ Lage m |"
        )
        print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

        def table(label, selected):
            new, old = np.sum([[r, b] for f, s, r, b in selected], axis=0)
            a = metrics(old)
            b = metrics(new)
            cells = [*new[:3], a[0], b[0], a[1], b[1], *b[2:]]

            def fmt(x):
                return "–" if not np.isfinite(x) else f"{x:.2f}".replace(".", ",")

            print("| " + " | ".join([label, *map(fmt, cells)]) + " |")
            return b

        for f in FAELLE:
            table(f, [q for q in cases if q[0] == f])
        table("Alte Fälle", [q for q in cases if q[0] in ALT])
        all_metrics = table("**Gesamt**", cases)
        ok = (all_metrics - ZIELE) * [1, 1, -1, -1, -1] >= 0
        print(
            "\nGesamtziele für Fund, Präzision, Breite, Höhe und Lage — "
            + ", ".join("ja" if x else "nein" for x in ok)
            + ".\n"
        )
        print(
            "| Anschluss | Anzahl | Arm fehlt | Lücke > 50 cm bei vorhandenen Armen |"
        )
        print("|---|---:|---:|---:|")
        for f, v in gaps[mode].items():
            print(f"| {f} | {v[0]} | {v[1]} | {v[2]} |")
        print(
            f"\nPaarprobe mit Ende am Baum — {checks[mode]} von {ANZAHL} Gärten fälschlich verlängert.\n"
        )
        worst = sorted(
            cases, key=lambda q: q[2][0] + q[2][1] - 2 * q[2][2], reverse=True
        )[:3]
        for f, s, (t, p, m, *_), _ in worst:
            print(
                (
                    f"- {f} (Seed {s}) — {t-m:.2f} m übersehen, {p-m:.2f} m zu viel gemeldet"
                ).replace(".", ",")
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
    parser.add_argument(
        "--vergleich",
        help="Lokale unveränderte lesen.py aus Teil 45 für die beiden alten Spalten",
    )
    args = parser.parse_args()
    if args.km:
        kilometer()
    else:
        messen(args.vergleich)
