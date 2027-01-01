"""Parametrische Einzelgärten. Wahrheiten in Metern vor Abtastung und Messfehlern."""

import cv2 as cv
import numpy as np
from shapely.geometry import Polygon

FAELLE = (
    "Hang",
    "Ecke",
    "Tor",
    "Doppel",
    "Hauswand",
    "Baum",
    "Niedrig",
    "Hoch",
    "Schatten",
    "Mauer",
    "Zaun",
    "Autos",
    "Gartenhaus",
    "Holzstapel",
    "Stützmauer",
    "Hausrand",
    "Waldrand",
    "Mais",
    "Wein",
    "Busch",
)
ALT = FAELLE
VERBUND = (
    "Gerade",
    "T-Stoß",
    "U-Form",
    "Ring mit Tor",
    "Vier Gärten",
    "Bogen",
    "Hausring",
    "Waldanschluss",
)
FAELLE = ALT + VERBUND
N = 200


def garten(fall, seed, *, endet=False):
    """40 × 40 m, Rückgabe DOM20, DGM1, Polygonliste, RGB, Wahrheit."""
    if fall not in FAELLE:
        raise ValueError(fall)
    rng = np.random.default_rng(seed)
    U = rng.uniform
    angle = U(0, np.pi * 2)
    R = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    center = U(18, 22, 2)

    def world(x, y):
        return np.array([x, y]) @ R.T + center

    def grid(n):
        xx = (np.arange(n) + 0.5) * 40 / n
        X, Y = np.meshgrid(xx, 40 - xx)
        return (np.stack([X, Y], axis=-1) - center) @ R

    u, v = grid(N).transpose(2, 0, 1)
    slope = U(0.12, 0.32) if fall == "Hang" else U(-0.055, 0.055)
    side = U(-0.065, 0.065)

    def ground(uv):
        x, y = uv.transpose(2, 0, 1)
        return (
            715
            + slope * x
            + side * y
            + 0.09 * np.sin(x / 4)
            + (fall == "Stützmauer") * 1.6 * (y > 0)
        )

    dgm = ground(grid(N // 5)) + rng.normal(0, 0.045, (N // 5, N // 5))
    ground20 = ground(np.stack([u, v], axis=2))
    z = np.zeros_like(u)
    rgb = np.zeros((N, N, 3), "f") + [104, 138, 63]
    buildings = []
    truth = []
    L = U(7.5, 12)
    B = U(0.72, 1.48)
    H = 0.6 if fall == "Niedrig" else 3.0 if fall == "Hoch" else U(1.05, 2.4)
    crown = (U(51, 80), U(82, 120), U(38, 68))

    def box(a, b, c, d):
        return (u >= a) & (u <= b) & (v >= c) & (v <= d)

    def obj(mask, h, color):
        z[mask] = np.broadcast_to(h, z.shape)[mask]
        rgb[mask] = color

    def hedge(a, b, y=0, vertical=False):
        x, t = (v, u) if vertical else (u, v)

        def point(i):
            return world(y, i) if vertical else world(i, y)

        truth.append(dict(P=np.array([point(a), point(b)]), b=B, h=H))
        radius = B / 2 + 0.045 * np.sin(x * 3.1)
        obj(
            (abs(t - y) < radius) & (x >= a) & (x <= b),
            H + 0.06 * np.cos(2 * x) - 0.09 * ((t - y) / radius) ** 4,
            crown,
        )

    def house(a, b, c, d):
        obj(box(a, b, c, d), U(5, 9), [144, 88, 60])
        offset = U(-0.22, 0.22, 2)
        buildings.append(
            Polygon([world(x, y) + offset for x, y in [(a, c), (b, c), (b, d), (a, d)]])
        )

    # Im Hintergrund ein zweites Objekt und ein schräges Schattenband.
    house(-6, 1, -12, -8)
    obj((u - 9) ** 2 + (v + 7) ** 2 < 1.6, 1.4, [54, 93, 42])
    shadow = abs(v + 0.35 * u + U(-4, 4)) < U(1.2, 3.8)
    if fall in VERBUND:
        # Gleicher Messfehler wie bei den alten Gärten, unterschiedliche
        # Maße und Lage. Für die neuen Formen Platz im selben 40-m-Feld schaffen.
        z.fill(0)
        rgb[:] = [104, 138, 63]
        buildings.clear()

        def arm(p, q):
            a, c = np.asarray(p, float), np.asarray(q, float)
            length = np.linalg.norm(c - a)
            dx, dy = (c - a) / length
            t = (u - a[0]) * dx + (v - a[1]) * dy
            off = (v - a[1]) * dx - (u - a[0]) * dy
            use = (
                (abs(off) < B / 2 + 0.035 * np.sin(t * 2))
                & (t >= -B * 0.25)
                & (t <= length + B * 0.25)
            )
            obj(use, H + 0.06 * np.cos(2 * t), crown)
            truth.append(dict(P=np.array([world(*a), world(*c)]), b=B, h=H))

        def walk(*pts):
            for a, b in zip(pts, pts[1:]):
                arm(a, b)

        X, Y = U(8, 11.7), U(6.7, 10)
        if fall == "Gerade":
            arm((-L, 0), (L, 0))
        elif fall == "T-Stoß":
            arm((-X, 0), (X, 0))
            a = U(-2, 2)
            arm((a, 0), (a, Y))
        elif fall == "U-Form":
            walk((-X, Y), (-X, -Y), (X, -Y), (X, Y))
            house(-3, 4, -2, 4)
        elif fall in ("Ring mit Tor", "Hausring"):
            if fall == "Hausring":
                walk((-X, -Y), (X, -Y), (X, Y), (-X, Y), (-X, -Y))
                house(-5, 5, Y - 5 - B / 2, Y - B / 2)
            else:
                walk((-1.15, -Y), (-X, -Y), (-X, Y), (X, Y), (X, -Y), (1.15, -Y))
                house(-4, 3, -3, 3)
        elif fall == "Vier Gärten":
            arm((-X, 0), (X, 0))
            for a in (-X, 0, X):
                arm((a, -Y), (a, Y))
            for a in (-X + 2, 2):
                for b in (-Y + 1.6, 1.8):
                    house(a, a + 3.5, b, b + 3)
        elif fall == "Bogen":
            radius = U(10, 14)
            theta = np.linspace(-1.06, 1.06, 17)
            walk(*np.c_[radius * np.sin(theta), radius * (np.cos(theta) - 0.75)])
        else:
            arm((-X, 0), (4, 0))
            for a in np.arange(-8, 9, 2.4):
                obj(
                    (u - U(7, 8)) ** 2 + (v - a) ** 2 < U(3.1, 4.2) ** 2,
                    U(6, 13),
                    [58, 82, 44],
                )
    elif fall == "Tor":
        opening = U(1.35, 2.15)
        hedge(-L, -opening / 2)
        hedge(opening / 2, L)
    elif fall == "Ecke":
        hedge(-L, 4)
        hedge(0, L, 4, True)
    elif fall == "Doppel":
        gap = U(0.58, 1.15)
        hedge(-L, L)
        hedge(-L, L, B + gap)
    elif fall in FAELLE[:8]:
        # Negative Paarprobe mit identischem Baum und Ende am Kronenrand.
        hedge(-L, -0.04 * L if fall == "Baum" and endet else L)
        if fall == "Hauswand":
            house(-L + 0.5, L - 0.5, B / 2, B / 2 + 6)
        if fall == "Baum":
            r2 = (u - L * 0.45) ** 2 + (v - 0.7) ** 2
            obj(
                r2 < (0.49 * L) ** 2,
                5 + np.sqrt(np.maximum(0, (0.49 * L) ** 2 - r2)),
                [43, 80, 40],
            )
    elif fall == "Schatten":
        shadow |= box(-L, L, -1.2, 1.2)
    elif fall in ("Mauer", "Zaun", "Holzstapel", "Stützmauer"):
        width = {
            "Mauer": U(0.32, 0.84),
            "Zaun": U(0.12, 0.28),
            "Holzstapel": U(0.7, 1.35),
            "Stützmauer": 0.44,
        }[fall]
        extent = U(1.5, 3.8) if fall == "Holzstapel" else L
        obj(box(-extent, extent, -width / 2, width / 2), U(1.05, 2.1), [130, 118, 99])
    elif fall == "Autos":
        for i in [-10, -5, 0, 5, 10]:
            obj(box(i - 2.1, i + 2.1, -0.9, 0.9), U(1.25, 1.85), U(48, 180, 3))
    elif fall == "Gartenhaus":
        obj(box(-2, 2, -1.5, 1.5), 2.6, [114, 70, 44])
    elif fall == "Hausrand":
        house(-L, L, 0, 7)
    elif fall == "Waldrand":
        for i in range(-10, 11, 3):
            obj((u - i) ** 2 + (v - 4) ** 2 < U(3, 5) ** 2, U(6, 14), [58, 82, 44])
    elif fall == "Mais":
        obj(box(-L, L, -3, 9), 2.15 + rng.normal(0, 0.24, u.shape), [140, 165, 52])
    elif fall == "Wein":
        for y in np.arange(-4, 7, U(1.8, 2.7)):
            obj(box(-L, L, y - 0.45, y + 0.45), 1.65, [64, 113, 44])
    else:
        r2 = u * u + v * v
        obj(r2 < 3.6, 1.8 * np.sqrt(np.maximum(0, 1 - r2 / 3.6)), [65, 104, 48])
    # Entstehung aus Fotos nur angenähert. Alle Fehlerparameter sind Modellannahmen.
    rgb[shadow] *= 0.54
    rgb = np.clip(
        cv.GaussianBlur(rgb, (5, 5), 0.72) + rng.normal(0, 9, rgb.shape), 0, 255
    ).astype("B")
    blurred = cv.GaussianBlur(z, (9, 9), U(0.84, 1.22))
    # Gemeinsamer Versatz relativ zu Hausumrissen und DGM, Luftbild separat.
    transform = np.eye(2, 3)
    transform[:, 2] = U(-1.35, 1.35, 2)
    surf = cv.warpAffine(blurred, transform, (N, N), borderMode=cv.BORDER_REFLECT)
    dom = (
        ground20
        + surf
        + U(-0.10, 0.10)
        + rng.normal(size=z.shape) * np.where(shadow, 0.155, 0.066)
    )
    holes = rng.random(z.shape) < np.where(shadow, 0.038, 0.005)
    for i in range(7):
        x, y = U(-12, 12, 2)
        holes |= (u - x) ** 2 + (v - y) ** 2 < U(0.16, 0.55) ** 2
    dom[holes] = np.nan
    return dom.astype("f"), dgm.astype("f"), buildings, rgb, truth
