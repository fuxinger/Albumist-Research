"""Lokale Messung. GeoTIFF und CityGML aus quellen.json unverändert im Datenordner."""

import hashlib, sys, json, time, resource
from pathlib import Path
import xml.etree.ElementTree as ET
import rasterio, shapely, cv2
import numpy as np
from test_hanggassen import richten, szene, reihe


def haeuser(path, x0, y0):
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag.endswith("}GroundSurface"):
            for poly in el.findall(".//{*}Polygon"):
                rings = []
                for l in poly.findall(".//{*}posList"):
                    xy = np.fromstring(l.text, sep=" ").reshape(-1, 3)[:, :2] - [x0, y0]
                    rings.append(xy)
                if rings:
                    q = shapely.Polygon(rings[0], rings[1:])
                    if (
                        q.area > 8
                        and q.is_valid
                        and min(q.bounds[:2]) > 40
                        and max(q.bounds[2:]) < 960
                    ):
                        yield q
        if el.tag.endswith("}cityObjectMember"):
            el.clear()


def profile(p):
    # Messmaske allein aus den amtlichen Grundrissen. Innenhöfe nicht ausgeschlossen.
    m = np.zeros((1000, 1000), np.uint8)
    for haus in p:
        ringe = [haus.exterior, *haus.interiors]
        cv2.fillPoly(
            m,
            [
                np.rint((np.asarray(r.coords) * [1, -1] + [0, 1000] - 0.5) * 16).astype(
                    "i"
                )
                for r in ringe
            ],
            1,
            shift=4,
        )
    for k in (0, 1):
        a = m if k == 0 else m.T
        for breite in range(2, 9):
            zeile = np.ones((1, breite + 2), np.float32)
            zeile[:, 1:-1] = -1
            j, i = np.where(cv2.filter2D(a, cv2.CV_32F, zeile, anchor=(0, 0)) > 1.99)
            ok = (i > 40) & (i < 950) & (j > 40) & (j < 960)
            j, i = j[ok], i[ok]
            l = i + 1 + (breite - min(5, breite)) // 2
            r = l + min(4, breite - 1)
            yield (j, l, r, k)


def werte(h, z, mask):
    e = abs(h - z)
    hoehe = []
    quer = []
    for j, l, r, k in mask:
        d = (h - z).T if k else h - z
        hoehe.extend((e.T if k else e)[j, (r + l) // 2])
        quer.extend(4 * abs(d[j, r] - d[j, l]) / (r - l))
    return dict(
        n=len(quer),
        mae=float(np.mean(hoehe)),
        p95=float(np.percentile(quer, 95)),
        ok=float(np.mean(np.array(quer) <= 0.5)),
    )


def grid(z, n):
    return cv2.resize(
        z, (n, n), interpolation=cv2.INTER_AREA if len(z) > n else cv2.INTER_LINEAR
    )


def echt(root, tile):
    paths = [root / o["url"].split("/")[-1] for o in quellen if tile in o["url"]]
    with rasterio.open(next(p for p in paths if p.suffix == ".tif")) as f:
        assert f.res == (1.0, 1.0) and f.crs.to_epsg() == 25832
        z = f.read(1)
        assert z.min() > 0
        p = list(
            haeuser(
                next(p for p in paths if p.suffix == ".gml"),
                f.bounds.left,
                f.bounds.bottom,
            )
        )
    mask = list(profile(p))
    print(tile, len(p), flush=True)
    for n, mess in [(1000, True), (400, True), (400, False)]:
        a = grid(z, n)
        t = []
        for _ in range(6):
            start = time.perf_counter()
            h = richten(a, 1000 / n, p, mess)
            t.append(time.perf_counter() - start)
        print(
            n,
            mess,
            round(float(np.median(t[1:])), 4),
            werte(grid(h, 1000), z, mask),
            flush=True,
        )
    print("MaxRSS KiB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    quellen = json.loads(Path(__file__).with_name("quellen.json").read_text())
    for o in quellen:
        f = root / o["url"].split("/")[-1]
        with f.open("rb") as fp:
            if hashlib.file_digest(fp, "sha256").hexdigest() != o["sha256"]:
                raise ValueError(f.name)
    print("72 Fälle MAE, P95", reihe())
    z, p, x, y = szene()
    h = richten(z, 0.5, p)
    print("Schnitt 30 %", np.round(h[160, 156:164], 3), flush=True)
    for tile in ("304_5603", "370_5680", "431_5636"):
        echt(root, tile)
