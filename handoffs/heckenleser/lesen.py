"""Gerade, verzweigte und gebogene Gartenhecken aus lokalen Rasterdaten. Meter, Nord oben."""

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


# Zhang-Suen: Jede der beiden Teilrunden löscht nur einfache Randpixel.
# Bitfolge ab Norden im Uhrzeigersinn, Zentrum separat.
_CODE = np.array([[128, 1, 2], [64, 0, 4], [32, 16, 8]], np.float32)


def _tabellen():
    nb = ((np.arange(256)[:, None] >> np.arange(8)) & 1).astype(bool)
    n, _, e, _, s, _, w, _ = nb.T
    count = nb.sum(axis=1)
    simple = (
        (count >= 2) & (count <= 6) & ((nb & ~np.roll(nb, 1, axis=1)).sum(axis=1) == 1)
    )
    return [np.uint8(~(simple & ~v)) for v in (e & s & (n | w), n & w & (e | s))]


_KEEP = _tabellen()


def _gerippe(fleck):
    # Kleine Löcher erzeugen sonst zusätzliche Ringe. Einen durchgehenden
    # Weg oder ein Tor niemals mit einer flächigen Schließung überbrücken.
    a = np.pad(fleck.astype("B"), 1)
    _, hole, stats, _ = cv.connectedComponentsWithStats(1 - a, connectivity=4)
    small = stats[:, 4] <= 12
    a[small[hole]] = 1
    del hole, stats
    for _ in range(12):
        before = cv.countNonZero(a)
        for keep in _KEEP:
            a &= cv.LUT(cv.filter2D(a, -1, _CODE, borderType=cv.BORDER_CONSTANT), keep)
        if cv.countNonZero(a) == before:
            break
    # Breite Restflächen sind keine Linien.
    a[cv.filter2D(a, -1, K) >= 7] = 0
    return a[1:-1, 1:-1]


def _knicke(path, loop):
    """Ecken vom abgerundeten Gerippe zum Schnitt der inneren Achsen verschieben."""
    knots = cv.approxPolyDP(np.float32(path), 2.85, loop).reshape(-1, 2).astype(float)
    if len(knots) < 3:
        return knots
    points = np.array(path, float)
    if loop:
        points = points[:-1]
        idx = np.argmin(np.linalg.norm(points - knots[0], axis=1))
        points = np.roll(points, -idx, axis=0)
        points = np.vstack([points, points[0]])
        knots = np.vstack([knots, knots[0]])
    lookup = {tuple(p): i for i, p in enumerate(points)}
    cuts = [0] + [lookup[tuple(p)] for p in knots[1:-1]] + [len(points) - 1]
    fits = []
    for lo, hi in zip(cuts, cuts[1:]):
        margin = min(5, (hi - lo) // 5)
        part = points[lo + margin : hi + 1 - margin]
        c = part.mean(axis=0)
        v = np.linalg.eigh((part - c).T @ (part - c))[1][:, -1]
        fits.append((c, v))
    for j in range(0 if loop else 1, len(fits)):
        a, u = fits[j - 1]
        b, v = fits[j]
        if abs(u @ v) > 0.64:
            continue
        point = a + u * np.linalg.solve(np.column_stack([u, -v]), b - a)[0]
        if np.linalg.norm(point - knots[j]) < 5:
            knots[j] = point
    if loop:
        knots[-1] = knots[0]
    return knots


def _wege(fleck):
    """Graph ohne diagonale Abkürzungen. Jede Kante nur einmal besuchen."""
    y, x = np.nonzero(_gerippe(fleck))
    vertices = list(zip(x.tolist(), y.tolist()))
    graph = {p: set() for p in vertices}
    for x, y in vertices:
        for i, j in ((1, 0), (0, 1), (1, 1), (-1, 1)):
            q = (x + i, y + j)
            if q not in graph:
                continue
            if i and j and ((x + i, y) in graph or (x, y + j) in graph):
                continue
            graph[x, y].add(q)
            graph[q].add((x, y))

    def follow(p, q):
        path = [p, q]
        while q != path[0] and len(graph[q]) == 2:
            p, q = q, next(v for v in graph[q] if v != p)
            path.append(q)
        return path

    # Kurze Seitensporne an rauen Kanten entfernen.
    for p in vertices:
        if len(graph[p]) == 1:
            path = follow(p, next(iter(graph[p])))
            if len(path) <= 8 and len(graph[path[-1]]) >= 3:
                for a, b in zip(path, path[1:]):
                    graph[a].remove(b)
                    graph[b].remove(a)
    seen = set()
    for p in sorted(vertices, key=lambda v: len(graph[v]) == 2):
        for q in sorted(graph[p]):
            if (p, q) in seen:
                continue
            path = follow(p, q)
            for a, b in zip(path, path[1:]):
                seen.add((a, b))
                seen.add((b, a))
            if len(path) < 9:
                continue
            loop = path[0] == path[-1]
            knots = _knicke(path, loop)
            for i, (a, b) in enumerate(zip(knots, knots[1:])):
                yield a, b, i == 0 and len(graph[path[0]]) == 1, i == len(
                    knots
                ) - 2 and len(graph[path[-1]]) == 1


def _profil(a, b, start, end, mask, z, rgb, factor):
    """Querprofile auf einem einzelnen Arm, ohne Nachbararme mitzuzählen."""
    length = np.linalg.norm(b - a)
    if length < (13 if start and end else 8):
        return
    u = (b - a) / length
    normal = np.array([-u[1], u[0]])
    t = np.linspace(1, length - 1, max(5, int(length / 1.5)))
    center = a + t[:, None] * u
    offsets = np.arange(-8, 9)
    m, n = mask.shape

    def coords(P):
        x, y = np.rint(P).astype(int).T
        return y.clip(0, m - 1), x.clip(0, n - 1)

    y, x = coords(center[:, None, :] + offsets[:, None] * normal)
    inside = mask[y, x].T.astype(bool)
    # Erster Austritt zu jeder Seite. Eine zweite, nahe Hecke bleibt separat.
    left = np.cumprod(inside.astype(int)[:, 7::-1], axis=1).sum(axis=1)
    right = np.cumprod(inside.astype(int)[:, 9:], axis=1).sum(axis=1)
    widths = (left + right + 1) * D
    ok = inside[:, 8] & (widths >= 0.39) & (widths <= 1.99)
    if ok.mean() < 0.57:
        return
    mid = center + ((right - left) / 2)[:, None] * normal
    yy, xx = coords(mid)
    profile = z[yy, xx]
    valid = ok & np.isfinite(profile)
    if valid.mean() < 0.52:
        return
    h = float(np.median(profile[valid]))
    if not 0.43 <= h <= 3.45 or np.median(abs(profile[valid] - h)) > 0.30:
        return
    width = float(np.median(widths[ok]))
    if np.median(abs(widths[ok] - width)) > 0.41:
        return
    near = any(
        np.mean(z[coords(mid + sign * normal * (width / 2 + 0.64) / D)] > 4) > 0.36
        for sign in (-1, 1)
    )
    if width < 0.59 and (not near or h < 0.95 or length < 26):
        return
    if start and end and (length * D < 3.1 or length * D < 3.4 * width):
        return
    green = None
    if rgb is not None:
        use = valid[:, None] & (offsets >= -left[:, None]) & (offsets <= right[:, None])
        r, g, bv = rgb[y.T[use] // factor, x.T[use] // factor].astype("f").T
        usable = r + g + bv > 15
        if usable.mean() > 0.5:
            green = float(np.mean(((g > 1.085 * r) & (g > 1.10 * bv))[usable]))
            if green < 0.48:
                return
    ends = np.array([a, b], float)
    # Nur freie Enden bis zum sichtbaren Rand verlängern. Innere Knoten
    # haben auf allen beteiligten Armen exakt dieselben Koordinaten.
    for j, free in enumerate((start, end)):
        if free:
            direction = (2 * j - 1) * u
            for _ in range(5):
                new = ends[j] + direction
                if not (0 <= new[0] < n and 0 <= new[1] < m and mask[coords(new)]):
                    break
                ends[j] = new
    return (
        ends,
        width + (0.24 if near else 0),
        h,
        float(0.44 + 0.21 * valid.mean() + 0.24 * (green or 0)),
    )


def _verbinden(lines, mask):
    """Gerundete Knicke und kurze Verbindungsstücke am Achsenschnitt vereinigen.
    Nur im selben Fleck, mit zwei Richtungen und Rückhalt im Höhenbild.
    """
    if len(lines) < 2:
        return lines
    nodes = np.array([l[0] for l in lines]).reshape(-1, 2)
    span = nodes[1::2] - nodes[::2]
    length = np.linalg.norm(span, axis=1)
    directions = span / length[:, None]
    anchors = np.flatnonzero(np.repeat(length >= 14, 2))
    if len(anchors) < 2:
        return lines
    search = cKDTree(nodes)
    used = set()
    for i in anchors:
        if i in used:
            continue
        near = [
            k for k in sorted(search.query_ball_point(nodes[i], 12)) if k not in used
        ]
        arms = [k for k in near if length[k // 2] >= 14]
        if len(arms) < 2:
            continue
        normals = directions[np.array(arms) // 2][:, ::-1] * [1, -1]
        if np.max(abs(normals @ directions[i // 2])) < 0.57:
            continue
        meet = np.linalg.lstsq(
            normals, (normals * nodes[arms]).sum(axis=1), rcond=None
        )[0]
        if np.linalg.norm(nodes[arms] - meet, axis=1).max() > 10:
            continue
        if np.max(abs((normals * (nodes[arms] - meet)).sum(axis=1))) > 2:
            continue
        # Der Anschluss darf keine leere Gasse abkürzen.
        samples = np.linspace(nodes[arms], meet, 9)
        x, y = np.moveaxis(np.rint(samples).astype(int), -1, 0)
        if (
            x.min() < 0
            or y.min() < 0
            or x.max() >= mask.shape[1]
            or y.max() >= mask.shape[0]
        ):
            continue
        if np.min(mask[y, x].mean(axis=0)) < 0.75:
            continue
        for k in near:
            lines[k // 2][0][k % 2] = meet
            used.add(k)
    return [l for l in lines if np.linalg.norm(l[0][0] - l[0][1]) >= 4]


def _lokal(fleck, x, y, mask, z, rgb, factor):
    lines = []
    for a, b, start, end in _wege(fleck):
        line = _profil(a + [x, y], b + [x, y], start, end, mask, z, rgb, factor)
        if line is not None:
            lines.append(line)
    return _verbinden(lines, mask)


def _segmente(q):
    """Pixelzentren einer Komponente auf Geraden und parallele Bänder prüfen."""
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


def _unter_krone(ends, width, height, z, rgb, factor):
    """Verdeckte Fortsetzung nur mit grünem Gegenstück hinter einer einzelnen Krone.
    Eigene, als unsicher gekennzeichnete Linie. Ohne Foto keine Ergänzung.
    """
    if rgb is None or height < 0.85:
        return
    m, n = z.shape
    length = np.linalg.norm(ends[1] - ends[0])
    if length < 24:
        return
    for p, q in (ends, ends[::-1]):
        u = (q - p) / length
        v = np.array([-u[1], u[0]])
        # Erst prüfen, ob die Achse überhaupt auf einen hohen Gegenstand trifft.
        x, y = np.rint(q + 6 * u).astype(int)
        if not (0 <= x < n and 0 <= y < m and z[y, x] > 4.0):
            continue
        samples = np.arange(0, 77)
        off = np.array([-1.5, -1.2, -0.9, -0.22, 0, 0.22, 0.9, 1.2, 1.5]) * width / D
        grid = q + samples[:, None, None] * u + off[None, :, None] * v
        x, y = np.moveaxis(np.rint(grid).astype(int), -1, 0)
        if np.any((x < 0) | (x >= n) | (y < 0) | (y >= m)):
            continue
        values = z[y, x]
        high = np.count_nonzero(values[:, 3:6] > 4.0, axis=1) >= 2
        k = np.flatnonzero(high)
        if not len(k):
            continue
        runs = np.split(k, np.where(np.diff(k) > 2)[0] + 1)
        core = runs[0]
        if core[0] > 6 or not 11 <= len(core) <= 60 or core[-1] > 1.45 * length:
            continue
        color = rgb[y // factor, x // factor].astype(float)
        crown = color[core, 4]
        if (
            np.mean(
                (crown[:, 1] > 1.12 * crown[:, 0]) & (crown[:, 1] > 1.1 * crown[:, 2])
            )
            < 0.72
        ):
            continue
        # Längsprofile an der 4-m-Kante ausrichten, um die Rundung der
        # Baumkrone nicht mit einem schmalen Austritt zu verwechseln.
        edge = core[-1]
        ends_at = []
        for column in values.T:
            ii = np.flatnonzero(column[: edge + 5] > 4)
            if not len(ii):
                break
            ends_at.append(ii[-1])
        if (
            len(ends_at) != 9
            or np.ptp(ends_at) > 10
            or max(ends_at) + 9 >= len(samples)
        ):
            continue
        idx = np.array(ends_at)[None, :] + np.arange(1, 5)[:, None]
        band = color[idx, np.arange(9)]
        profile = values[idx, np.arange(9)]
        # Der Reststreifen ist dunkler als seine beiden Flanken und erhöht.
        bright = band.mean(axis=2)
        center = np.median(bright[:, 3:6], axis=1)
        flank = np.minimum(
            np.median(bright[:, :3], axis=1), np.median(bright[:, 6:], axis=1)
        )
        difference = flank - center
        # Beim Schatten einer Seite zusätzlich den Kontrast relativ zum
        # weiter dahinter liegenden Boden jeder Spur vergleichen.
        ground = np.median(color[idx + 5, np.arange(9)].mean(axis=2), axis=0)
        relative = bright / np.maximum(ground, 25)
        contrast = np.median(relative[:, [0, 1, 2, 6, 7, 8]], axis=1) - np.median(
            relative[:, 3:6], axis=1
        )
        if not (
            (np.sum(difference > 9) >= 2 and np.mean(difference) > 7)
            or (
                np.sum(contrast > 0.14) >= 2
                and np.mean(contrast) > 0.11
                and np.median(ground[3:6]) > 40
            )
        ):
            continue
        if np.count_nonzero((profile[1:, 3:6] > 0.55) & (profile[1:, 3:6] < 3.5)) < 3:
            continue
        if np.median(band[:3, 3:6, 1] - band[:3, 3:6, 0]) < 8:
            continue
        yield np.array([q, q + u * (edge + 3)]), width, height, 0.30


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
    lines = []
    for i in np.flatnonzero((stats[:, 4] >= 38) & (stats[:, 2:4].max(axis=1) >= 13)):
        if not i:
            continue
        x, y, w, h, area = map(int, stats[i])
        fleck = labels[y : y + h, x : x + w] == i
        # Große Verbünde ohne globalen Formtest direkt in lokale Arme zerlegen.
        if area > 30000:
            lines.extend(_lokal(fleck, x, y, mask, z, luft, factor))
            continue
        row, col = np.nonzero(fleck)
        straight = []
        for q in _segmente(np.column_stack((col + x, row + y))):
            line = _linie(q, z, luft, factor)
            if line is not None:
                straight.append(line)
        if straight:
            lines.extend(straight)
        elif min(w, h) >= 3 and area >= 60:
            lines.extend(_lokal(fleck, x, y, mask, z, luft, factor))
    skip = _reihen(lines)
    kept = [line for i, line in enumerate(lines) if i not in skip]
    hidden = [
        extra
        for ends, b, h, s in kept
        for extra in _unter_krone(ends, b, h, z, luft, factor)
    ]
    result = []
    for ends, b, h, s in kept + hidden:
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
