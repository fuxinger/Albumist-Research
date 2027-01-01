"""Lokale Eingaben prüfen, Referenzen blind erzeugen und Bildpaare schreiben."""

import argparse, math
from pathlib import Path
import cv2
import numpy as np
from messen import (
    FELDER,
    FORMEN,
    ausgabe,
    lade,
    schreibe,
    digest,
    raster,
    referenz,
    maske,
)


def getrennt(tiles, vorpruefung=False):
    seen = {}
    houses = set()
    frames = []
    ids_seen = set()
    for t in tiles:
        split = t["split"]
        if t["id"] in ids_seen:
            raise ValueError("doppelte Kachel")
        ids_seen.add(t["id"])
        if split not in ("train", "val", "test", "lesen"):
            raise ValueError("Split")
        if (
            t.get("rechte") is not True
            or t.get("bezug_ok") is not True
            or not all(
                t.get(k) for k in ("quelle", "datum", "flug", "gebiet", "stadt", "id")
            )
        ):
            raise ValueError("Quelle oder Bezug")
        if not t["lizenzen"] or not set(t["lizenzen"]) <= set(
            [
                "Apache-2.0",
                "MIT",
                "BSD-2-Clause",
                "BSD-3-Clause",
                "CC-BY-4.0",
                "CC-BY-3.0",
            ]
        ):
            raise ValueError("Lizenz")
        city = t["stadt"].casefold().strip()
        region = t["gebiet"].casefold().strip()
        if split in ("train", "val") and region in {
            v[0].casefold() for v in FELDER.values()
        }:
            raise ValueError("Sperrgebiet")
        if split == "test":
            f = t["feld"]
            reg, mitte, _ = FELDER[f]
            if (
                reg != t["gebiet"]
                or t["mitte"] != mitte
                or city
                != (
                    "firenze"
                    if f.startswith("firenze")
                    else "barcelona" if f == "poblenou" else f
                )
            ):
                raise ValueError("Prüffeld")
            if t["hoehenart"] != "laser" or not (
                vorpruefung or t["blind_abgenommen"] is True
            ):
                raise ValueError("Prüfreferenz")
        ids = [
            ("stadt", city),
            ("gebiet", region),
            ("flug", t["flug"]),
            ("bild", t["bild"]),
            ("kachel", t["id"]),
        ]
        for h in t["haeuser"]:
            if h["id"] in houses:
                raise ValueError("Haus doppelt")
            houses.add(h["id"])
            ids.append(("gruppe", h["gruppe"]))
        for k in ids:
            if not k[1] or seen.setdefault(k, split) != split:
                raise ValueError("Split-Konflikt " + str(k))
        l, b, r, o = t["box"]
        if not l < r or not b < o:
            raise ValueError("Box")
        for s, x, y, u, v in frames:
            if (
                s != split
                and math.hypot(max(0, l - u, x - r), max(0, b - v, y - o)) < 5000
            ):
                raise ValueError("5 km Puffer")
        frames.append((split, l, b, r, o))


def bildstufe(img, g, target=0.42):
    if not (0 < g <= target + 1.0e-6):
        raise ValueError("Auflösung gröber als Ziel")
    h, w = img.shape[:2]
    # Gleicher Ursprung und gemeinsame Auflösung für alle Umrisse.
    scale = g / target
    a = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    ok, b = cv2.imencode(".jpg", a, [cv2.IMWRITE_JPEG_QUALITY, 85])
    if not ok:
        raise ValueError("JPEG")
    return cv2.imdecode(b, cv2.IMREAD_COLOR)


def merkmal(img, poly, g):
    p = poly / g
    lo = np.floor(p.min(0)).astype(int)
    hi = np.ceil(p.max(0)).astype(int)
    size = int(max(hi - lo) + 2 * math.ceil(5 / g))
    origin = (lo + hi - size) // 2
    if min(origin) < 0 or np.any(origin + size > img.shape[1::-1]):
        raise ValueError("Bildrand")
    x, y = origin
    a = img[y : y + size, x : x + size]
    gray = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    contrast = float(np.percentile(gray, 95) - np.percentile(gray, 5))
    sharp = float(cv2.Laplacian(gray, cv2.CV_32F).std() / max(contrast, 1))
    if contrast < 20 or sharp < 0.045:
        raise ValueError("unscharf oder kontrastarm")
    q = p - origin
    m = maske(q, gray.shape).astype("uint8")
    if m.sum() < 64:
        raise ValueError("kleines Dach")
    edge = cv2.Canny(gray, 25, 70)
    if not edge.any():
        raise ValueError("keine Bildkante")
    dist = cv2.distanceTransform(255 - edge, cv2.DIST_L2, 5)
    # Die Zahl der Stützstellen bleibt für alle Verschiebungen konstant.
    rim = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    D = int(math.ceil(4 / g))
    yy, xx = np.where(rim)
    if min(yy.min(), xx.min(), size - 1 - yy.max(), size - 1 - xx.max()) < D:
        raise ValueError("Suchrand")
    dy, dx = np.mgrid[-D : D + 1, -D : D + 1]
    cost = cv2.matchTemplate(
        np.minimum(dist, 3).astype("float32"),
        rim[D:-D, D:-D].astype("float32"),
        cv2.TM_CCORR,
    ) / len(xx)
    iy, ix = np.unravel_index(cost.argmin(), cost.shape)
    u, v = int(dx[iy, ix]), int(dy[iy, ix])
    if max(abs(u), abs(v)) >= D or cost[iy, ix] > 1.35:
        raise ValueError("keine sichere Deckung")
    if (
        cost[(dx - u) ** 2 + (dy - v) ** 2 >= max(4, (1 / g) ** 2)].min() - cost[iy, ix]
        < 0.08
    ):
        raise ValueError("mehrdeutige Deckung")
    rgb = cv2.warpAffine(
        a,
        np.float32([[1, 0, -u], [0, 1, -v]]),
        (size, size),
        borderMode=cv2.BORDER_REPLICATE,
    )
    rgb = cv2.resize(rgb, (64, 64), interpolation=cv2.INTER_AREA)
    m = cv2.resize(m, (64, 64), interpolation=cv2.INTER_NEAREST) * 255
    lines = np.zeros_like(m)
    seg = cv2.HoughLinesP(
        cv2.Canny(cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY), 25, 70),
        1,
        np.pi / 180,
        10,
        minLineLength=9,
        maxLineGap=2,
    )
    if seg is not None:
        for x0, y0, x1, y1 in seg.reshape(-1, 4):
            cv2.line(lines, (x0, y0), (x1, y1), 255)
    return np.dstack((rgb[:, :, ::-1], m, lines)), dict(
        versatz_m=[u * g, v * g], schaerfe=sharp, breite_m=size * g
    )


def referenzdaten(h, t, poly, A):
    if h.get("bestand") != "gleich" or h.get("kanten_ok") is not True:
        raise ValueError("Bestand oder Kanten offen")
    g = t["z_m"]
    x, y, z = raster(poly, *A, g)
    fein = g <= 0.5 and t["z_unsicherheit"] <= 0.5
    if "kontrolle" in h:
        ref = h["kontrolle"]
        if ref["form"] not in FORMEN or not h.get("doppelt_geprueft"):
            raise ValueError("Kontrolle offen")
    else:
        ref = referenz(poly, x, y, z)
    return x, y, z, ref, fein


def bereite(manifest, ordner, target=0.42, produktion=False, vorpruefung=False):
    src = Path(manifest).parent
    out = Path(ordner)
    tiles = lade(manifest)
    getrennt(tiles, vorpruefung)
    if not tiles or any((t["split"] == "lesen") != produktion for t in tiles):
        raise ValueError("Betriebsart")
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    fingerprints = {}
    for t in tiles:
        for key in (["bild"] if produktion else ["bild", "dsm"]):
            fp = digest(src / t[key])
            if fingerprints.setdefault(fp, t["split"]) != t["split"]:
                raise ValueError("Datenkopie zwischen Orten")
        raw = cv2.imread(str(src / t["bild"]))
        if raw is None:
            raise ValueError("Bild fehlt")
        problem = None
        try:
            if (
                "basilicat" in t["gebiet"].casefold()
                or "basilikat" in t["gebiet"].casefold()
                or t["gebiet"] == "IT-77"
            ):
                raise ValueError("Basilikata")
            img = bildstufe(raw, t["bild_m"], target)
        except ValueError as e:
            problem = str(e)
        if not produktion:
            A = [
                np.load(src / t[k], allow_pickle=False, mmap_mode="r")
                for k in ("dsm", "dtm", "ausschluss")
            ]
            if not t.get("hoehen_datum") or t["z_unsicherheit"] < 0:
                raise ValueError("Höhennachweis")
        for h in t["haeuser"]:
            p = np.asarray(h["polygon"], float)
            if p.ndim != 2 or p.shape[1] != 2 or not np.isfinite(p).all() or len(p) < 3:
                raise ValueError("Umriss")
            row = dict(
                id=h["id"],
                split=t["split"],
                feld=t.get("feld", t["id"]),
                stadt=t["stadt"].strip().casefold(),
                block=((np.array(t["anker"]) + p.mean(0) * [1, -1]) // 200)
                .astype(int)
                .tolist(),
                strata=sorted(set(t.get("strata", []) + h.get("strata", []))),
                polygon=p.tolist(),
                quelle=t["quelle"],
                datum=t["datum"],
                kachel=t["id"],
                alt=ausgabe(p, h["alt"]),
                nr=len(rows) + 1,
            )
            rows.append(row)
            data = {}
            if not produktion:
                try:
                    x, y, z, ref, fein = referenzdaten(h, t, p, A)
                    row.update(ref=ref, fein=fein, klasse=ref["form"])
                    data.update(x=x, y=y, z=z)
                except ValueError as e:
                    row["referenzfehler"] = str(e)
            try:
                if problem:
                    raise ValueError(problem)
                if h.get("sichtbar") is not True:
                    raise ValueError("verdeckt")
                a, info = merkmal(img, p, target)
                data["bild"] = a
                row.update(info)
            except ValueError as e:
                row["bildfehler"] = str(e)
            datei = out / (str(row["nr"]) + ".npz")
            np.savez_compressed(datei, **data)
            row["sha256"] = digest(datei)
    meta = dict(
        version=1,
        vorpruefung=vorpruefung,
        echt=not vorpruefung and all(t.get("echt") is True for t in tiles),
        pixel=target,
        manifest=digest(manifest),
        rows=rows,
    )
    schreibe(out / "index.json", meta)
    return meta


def tafel(root, rows):
    # Kein Modellwert und keine Zielklasse auf der Prüftafel.
    dst = Path(root) / "tafeln"
    dst.mkdir(exist_ok=True)
    for i in range(0, len(rows), 20):
        canvas = np.full((5 * 180, 4 * 320, 3), 245, np.uint8)
        for j, r in enumerate(rows[i : i + 20]):
            y = (j // 4) * 180
            x = (j % 4) * 320
            with np.load(Path(root) / (str(r["nr"]) + ".npz")) as a:
                if "bild" in a:
                    b = a["bild"]
                    im = b[:, :, 2::-1].copy()
                    cv2.drawContours(
                        im,
                        cv2.findContours(
                            b[:, :, 3], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
                        )[0],
                        -1,
                        (0, 255, 255),
                        1,
                    )
                    canvas[y : y + 150, x : x + 150] = cv2.resize(im, (150, 150))
                if "z" in a:
                    z = a["z"]
                    q = np.column_stack([a["x"], a["y"]])
                    xy = np.rint(140 * (q - q.min(0)) / max(np.ptp(q, axis=0))).astype(
                        int
                    )
                    for (u, v), c in zip(
                        xy,
                        np.clip(30 + 210 * (z - z.min()) / max(1, np.ptp(z)), 0, 255),
                    ):
                        cv2.circle(
                            canvas,
                            (x + 160 + int(u), y + 5 + int(v)),
                            2,
                            (int(c),) * 3,
                            -1,
                        )
            cv2.putText(canvas, str(r["nr"]), (x + 6, y + 172), 0, 0.6, (0, 0, 0), 1)
        if not cv2.imwrite(str(dst / f"{i//20:04}.png"), canvas):
            raise OSError("Tafel")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("manifest")
    p.add_argument("ordner")
    p.add_argument("--lesen", action="store_true")
    p.add_argument("--vorpruefung", action="store_true")
    p.add_argument("--pixel", type=float, choices=[0.42, 0.2], default=0.42)
    p.add_argument("--tafeln", action="store_true")
    a = p.parse_args()
    d = bereite(a.manifest, a.ordner, a.pixel, a.lesen, a.vorpruefung)
    if a.tafeln or a.vorpruefung:
        tafel(a.ordner, d["rows"])
    print(len(d["rows"]), "Häuser")
