"""Wände im echten Netz des vorhandenen Hangdach-Tests nachmessen."""

import io, sys
from contextlib import redirect_stdout
from types import SimpleNamespace as NS
from unittest.mock import patch
import numpy as np
import shapely
import test_hangdach as th
from test_hanggassen import geo, szene, richten


def stadt():
    haeuser = []
    raster = []
    for b in (1.5, 2.0, 3.0, 4.0, 6.0, 8.0):
        for s in (0.05, 0.15, 0.3, 0.45):
            for winkel in (0, 45, 90):
                z, p, x, y = szene(b, s, winkel)
                raster.append(richten(z, 0.5, p))
                for q in p:
                    a, b0, c, d = q.bounds
                    off = (len(raster) - 1) * 160
                    haeuser.append(
                        (
                            shapely.box(a + off, b0, c + off, d),
                            dict(height=6.0, roof_shape="flat"),
                        )
                    )

    def boden(x, y):
        ix = np.clip((x / 160).astype(int), 0, len(raster) - 1)
        out = np.zeros(len(x))
        for i in np.unique(ix):
            k = ix == i
            out[k] = geo.bil(raster[i], 160 * i, 160, 0.5, x[k], y[k])
        return out

    return haeuser, boden


def bauen_netz(haus, boden):
    amt = NS(
        lesen=lambda *args: None,
        BETON=(9.0, 9.0, 9.0),
        wandzeilen=th.quelle("amtlich.py", {"wandzeilen"})["wandzeilen"],
    )
    bauen, w, r = th.zeichner(haus, amt)
    with patch.dict(sys.modules, haeuser=NS(REGEL={w.name: r})), redirect_stdout(
        io.StringIO()
    ):
        a = bauen(w, boden, umkreis=16000.0)
    return a


def pruefen():
    haus, boden = stadt()
    a = bauen_netz(haus, boden)
    mask = a["tatt"] >> 24 == 0
    ids = a["tatt"][mask] & 0xFFFFFF
    tri = a["tri"][mask].reshape(-1, 3, 3).astype(float)
    tri[:, 1:] += tri[:, :1]
    zu = shapely.STRtree([p for p, _ in haus]).nearest(
        shapely.points(tri[:, :, :2].mean(1))
    )
    assert np.array_equal(np.unique(zu), np.arange(len(haus)))
    anschnitt = set()
    sockel = []
    for j in np.unique(ids):
        k = ids == j
        i = int(zu[k][0])
        t = tri[k].reshape(-1, 3)
        xy = np.unique(t[:, :2], axis=0)
        assert len(xy) == 2
        w = a["haus"][j]
        # Brandwände und fensterlose Teilwände enthalten keine Fenster.
        if int(w[9]) == 5 or w[7] > 0.5:
            continue
        z = boden(
            *np.linspace(
                *xy, 1 + max(2, int(np.ceil(np.linalg.norm(xy[1] - xy[0]) / 0.05)))
            ).T
        )
        if w[0] < z.max() - 0.001:
            anschnitt.add(i)
        sockel.append(float(w[0] - z.min()))
    result = []
    for i, (p, _) in enumerate(haus):
        xy = shapely.get_coordinates(shapely.segmentize(p.exterior, 0.25))
        z = boden(*xy.T)
        fuss = tri[zu == i, :, 2].min()
        basis, wand = a["haus"][i, :2]
        result.append(
            [fuss > z.min() + 0.01, basis + wand < z.max() - 0.01, i in anschnitt]
        )
    print(
        len(result),
        "Häuser, Luft, über Traufe, über Fensterbezug",
        np.sum(result, axis=0),
    )
    assert sockel and max(sockel) <= 1.5
    print(
        len(sockel),
        "Teilwände mit Fensterbezug, davon Sockel > 1,5 m",
        sum(x > 1.5 for x in sockel),
        "Maximum",
        max(sockel),
    )
    return np.array(result)


if __name__ == "__main__":
    assert not pruefen().any()
