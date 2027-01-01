"""Gerade Gartenhecken und rechtwinklige Ecken aus lokalen Rasterdaten. Meter, Nord oben."""

import argparse
import json
from contextlib import ExitStack
from pathlib import Path
import cv2 as cv
import numpy as np
import rasterio as rio
from rasterio.features import rasterize
from rasterio.merge import merge
from rasterio.transform import from_origin
from shapely.geometry import shape
from scipy.spatial import cKDTree

D = 0.2
K = np.ones((3, 3), np.uint8)


def _maske(dom, dgm, haeuser, x0, y1):
    """Bandweise rechnen. Der Überlappungsbereich ist größer als alle Filterradien zusammen."""
    m, n = dom.shape
    z = cv.resize(np.asarray(dgm, np.float32), (n, m), interpolation=cv.INTER_LINEAR)
    np.subtract(dom, z, out=z)
    mask = np.zeros((m, n), np.uint8)
    buildings = [(shape(g) if isinstance(g, dict) else g).buffer(0.04) for g in haeuser]
    if buildings:
        rasterize(
            buildings, out=mask, default_value=1, transform=from_origin(x0, y1, D, D)
        )
    houses = mask.copy()
    for i in range(0, m, 512):
        a, b = max(0, i - 16), min(m, i + 512 + 16)
        t = z[a:b]
        valid = np.isfinite(t)
        weights = cv.GaussianBlur(valid.astype("f"), (5, 5), 0.72)
        f = cv.GaussianBlur(np.where(valid, t, 0), (5, 5), 0.72) / np.maximum(
            0.05, weights
        )
        # Lokale halbe Höhe begrenzt das Auslaufen hoher Kronen in den Weg.
        peak = cv.dilate(np.where(f <= 3.55, f, 0), np.ones((5, 5), np.uint8))
        roof = cv.dilate(houses[a:b], np.ones((11, 11), np.uint8))
        candidate = (
            (f >= np.where(roof, 0.58, np.maximum(0.32, 0.49 * peak)))
            & (f <= 3.55)
            & (weights > 0.36)
        )
        near = cv.dilate((f > 4.0).astype("B"), np.ones((3, 3), np.uint8))
        sel = candidate.astype("B")
        # Nur isolierte Löcher schließen. Durchgehende Wege bleiben offen.
        sel[cv.filter2D(sel, -1, K) >= 7] = 1
        sel[(near != 0) | ~valid & (weights < 0.05)] = 0
        mask[i : i + 512] = sel[i - a : i - a + 512]
    mask[houses != 0] = 0
    return z, mask


def _segmente(q):
    """Pixelzentren einer Komponente auf ein oder zwei tragende Streifen aufteilen."""
    center = q.mean(axis=0)
    pts = q - center
    _, axes = np.linalg.eigh(pts.T @ pts)
    u = axes[:, -1]
    v = np.array([-u[1], u[0]])
    a, b = pts @ u, pts @ v
    if np.ptp(b) < 12:
        yield q
        return
    # Ein kurzer Steg durch Rauschen kann zwei parallele Hecken verbinden.
    if np.ptp(a) > 2.6 * np.ptp(b) and np.ptp(b) < 24:
        hist, limits = np.histogram(
            b, bins=np.arange(np.floor(b.min()), np.ceil(b.max()) + 1)
        )
        gap = 3 + np.argmin(hist[3:-3])
        if hist[gap] < 0.26 * np.median(hist):
            split = b < limits[gap] + 0.5
            if min(split.sum(), (~split).sum()) >= 42:
                yield q[split]
                yield q[~split]
                return
    hull = cv.convexHull(pts.astype("f")).reshape(-1, 2)
    # Beim L ist die längste Hüllkante oft die Diagonale. Beide Schenkel testen.
    edges = np.roll(hull, -1, axis=0) - hull
    best = 0
    for side in edges[np.argsort(-np.linalg.norm(edges, axis=1))[:6]]:
        if np.linalg.norm(side) < 12:
            continue
        u = side / np.linalg.norm(side)
        v = np.array([-u[1], u[0]])
        a, b = pts @ u, pts @ v

        def mode(w):
            freq, e = np.histogram(w, bins=np.arange(w.min() - 6, w.max() + 8))
            return e[np.convolve(freq, np.ones(9), "same").argmax()] + 0.5

        da, db = np.abs(a - mode(a)), np.abs(b - mode(b))
        score = np.mean(np.minimum(da, db) < 5.2)
        if score > best:
            best = score
            cols = da < db
    if best > 0.86 and min(cols.sum(), (~cols).sum()) >= 42:
        yield q[cols]
        yield q[~cols]


def _linie(q, z, rgb, factor):
    """Robuste Quermaße aus Halbmeter- bis Meterabschnitten im Hauptachsensystem."""
    center = q.mean(axis=0)
    p = q - center
    _, axes = np.linalg.eigh(p.T @ p)
    u = axes[:, -1]
    along = p @ u
    lo, hi = np.percentile(along, [1, 99])
    length = (hi - lo) * D + 0.2
    if length < 3.6:
        return
    num = max(4, int(length))
    bins = np.clip(((along - lo) * num / (hi - lo)).astype(int), 0, num - 1)
    widths = np.bincount(bins, minlength=num) * D**2 * num / length
    width = float(np.median(widths))
    # Neben einem hohen Objekt wird der innere Rand von der Dachmaske gekappt.
    x, y = q.T

    def high(sign):
        dx, dy = np.rint(sign * axes[:, 0] * (width / 2 + 0.68) / D).astype(int)
        return np.mean(
            z[(y + dy).clip(0, z.shape[0] - 1), (x + dx).clip(0, z.shape[1] - 1)] > 4.0
        )

    clipped = max(high(1), high(-1)) > 0.37
    if not ((0.41 if clipped else 0.64) <= width <= 1.87 and length >= 3.9 * width):
        return
    if np.mean(abs(widths - width) > 0.42 * width) > 0.31:
        return
    across = p @ axes[:, 0]
    if np.percentile(abs(across), 95) * D > width * 0.73 + 0.12:
        return
    heights = z[y, x]
    good = np.isfinite(heights)
    if good.mean() < 0.73:
        return
    h = float(np.percentile(heights[good], 70))
    if not 0.45 <= h <= 3.40:
        return
    local = np.zeros(num)
    np.maximum.at(local, bins[good], heights[good])
    if np.median(abs(local - np.median(local))) > 0.28:
        return
    green = None
    if rgb is not None:
        r, g, b = rgb[y // factor, x // factor, :3].astype("f").T
        colors = r + g + b > 15
        if colors.mean() > 0.5:
            green = float(np.mean(((g > 1.085 * r) & (g > 1.10 * b))[colors]))
            if green < 0.48:
                return
    confidence = (
        0.52 + 0.19 * min(1, length / (12 * width)) - 0.18 * np.std(widths) / width
    )
    if green is not None:
        confidence += 0.24 * green
    ends = center + np.outer([lo - 0.5, hi + 0.5], u)
    return ends, width + (0.24 if clipped else 0), h, float(np.clip(confidence, 0, 1))


def _reihen(lines):
    """Mindestens drei ähnlich lange, eng parallele Zeilen sprechen für Anbau."""
    if len(lines) < 3:
        return set()
    ends = np.array([l[0] for l in lines]) * D
    centers = ends.mean(axis=1)
    vectors = ends[:, 1] - ends[:, 0]
    lengths = np.linalg.norm(vectors, axis=1)
    dirs = vectors / lengths[:, None]
    reject = set()
    for i, neighbors in enumerate(
        cKDTree(centers).query_ball_tree(cKDTree(centers), 6)
    ):
        if len(neighbors) < 3:
            continue
        u = dirs[i]
        diff = centers[neighbors] - centers[i]
        sides = diff @ np.array([-u[1], u[0]])
        aligned = (
            (np.abs(dirs[neighbors] @ u) > 0.993)
            & (abs(diff @ u) < 0.26 * lengths[i])
            & (abs(lengths[neighbors] - lengths[i]) < 0.28 * lengths[i])
        )
        if np.any(aligned & (sides > 0.8) & (sides < 3.3)) and np.any(
            aligned & (sides < -0.8) & (sides > -3.3)
        ):
            reject.update(
                j for j, ok, t in zip(neighbors, aligned, sides) if ok and abs(t) < 3.3
            )
    return reject


def lesen(dom, dgm, haeuser=(), luft=None, x0=0.0, y1=0.0):
    """DOM20 und DGM1 gleicher Ausdehnung, Fehlwerte NaN. RGB uint8 H×W×3 optional.
    Hauspolygone im selben metrischen System. (x0,y1) ist die äußere NW-Ecke."""
    m, n = dom.shape
    if (m, n) != tuple(5 * s for s in dgm.shape):
        raise ValueError("DGM1 passt nicht zum DOM20")
    factor = 1
    if luft is not None:
        factor = 1 if luft.shape[:2] == (m, n) else 2
        if (
            luft.ndim != 3
            or luft.shape[2] != 3
            or tuple(factor * s for s in luft.shape[:2]) != (m, n)
            or luft.dtype != np.uint8
        ):
            raise ValueError("RGB 20/40 cm, uint8 erwartet")
    z, mask = _maske(dom, dgm, haeuser, x0, y1)
    _, labels, stats, _ = cv.connectedComponentsWithStats(mask, connectivity=8)
    del mask
    lines = []
    for i in np.flatnonzero(
        (stats[:, 4] >= 38) & (stats[:, 4] <= 30000) & (stats[:, 2:4].max(axis=1) >= 13)
    ):
        if not i:
            continue
        x, y, w, h, area = map(int, stats[i])
        if area > 13 * (w + h):
            continue
        row, col = np.nonzero(labels[y : y + h, x : x + w] == i)
        for q in _segmente(np.column_stack((col + x, row + y))):
            line = _linie(q, z, luft, factor)
            if line is not None:
                lines.append(line)
    skip = _reihen(lines)
    result = []
    for i, (ends, b, h, s) in enumerate(lines):
        if i in skip:
            continue
        start, end = (ends + 0.5) * [D, -D] + [x0, y1]
        P = np.linspace(start, end, 1 + int(np.ceil(np.linalg.norm(end - start) / 2)))
        result.append(dict(P=P, b=b, h=h, sicher=s))
    return result


def aus_dateien(dom, dgm, haeuser=(), luft=None):
    """Je Ebene eine Liste lokaler, gleich ausgerichteter GeoTIFFs, erst mosaikieren."""
    reference = None

    def layer(paths, rgb=False):
        nonlocal reference
        with ExitStack() as stack:
            sources = [
                stack.enter_context(rio.open(Path(p).resolve(strict=True)))
                for p in paths
            ]
            first = sources[0]
            crs = first.crs
            if not crs or not crs.is_projected or crs.linear_units_factor[1] != 1:
                raise ValueError("Metrisches KBS erforderlich")
            step = first.transform.a
            if not any(
                abs(step - k) < 1e-8
                for k in ((0.2, 0.4) if rgb else ((1.0,) if reference else (0.2,)))
            ):
                raise ValueError("Falsches Rastermaß")
            for src in sources:
                t = src.transform
                if (
                    src.crs != crs
                    or t.b
                    or t.d
                    or abs(t.a - step) > 1e-8
                    or abs(t.e + step) > 1e-8
                ):
                    raise ValueError("Uneinheitliche Gitter")
                shifts = (
                    np.array([t.c - first.transform.c, t.f - first.transform.f]) / step
                )
                if not np.allclose(shifts, np.round(shifts), rtol=0, atol=1e-6):
                    raise ValueError("Rasterversatz")
                if rgb and src.dtypes[:3] != ("uint8",) * 3:
                    raise ValueError("8-Bit-RGB erforderlich")
            bounds = (
                min(s.bounds.left for s in sources),
                min(s.bounds.bottom for s in sources),
                max(s.bounds.right for s in sources),
                max(s.bounds.top for s in sources),
            )
            if reference is None:
                reference = (crs, bounds)
            if crs != reference[0] or not np.allclose(
                bounds, reference[1], rtol=0, atol=1e-6
            ):
                raise ValueError("Unterschiedliche Lage oder Ausdehnung")
            data, _ = merge(
                sources,
                indexes=[1, 2, 3] if rgb else [1],
                dtype="uint8" if rgb else "float32",
                nodata=0 if rgb else np.nan,
            )
            return data.transpose(1, 2, 0) if rgb else data[0]

    surface = layer(dom)
    ground = layer(dgm)
    color = layer(luft, True) if luft else None
    return lesen(surface, ground, haeuser, color, reference[1][0], reference[1][3])


if __name__ == "__main__":
    cv.setNumThreads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dom", nargs="+", required=True)
    parser.add_argument("--dgm", nargs="+", required=True)
    parser.add_argument("--luft", nargs="+")
    parser.add_argument(
        "--haeuser",
        type=Path,
        required=True,
        help="FeatureCollection in Rasterkoordinaten",
    )
    args = parser.parse_args()
    buildings = [
        f["geometry"]
        for f in json.loads(args.haeuser.read_text(encoding="utf-8"))["features"]
    ]
    print(
        json.dumps(
            aus_dateien(args.dom, args.dgm, buildings, args.luft),
            default=lambda p: p.tolist(),
            allow_nan=False,
        )
    )
