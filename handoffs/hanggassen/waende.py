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


def pruefen():
    haus, boden = stadt()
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
    mask = a["tatt"] >> 24 == 0
    ix = a["tatt"][mask] & 0xFFFFFF
    ix = (ix - len(haus)) // 4  # Vier Wandzeilen je Rechteck.
    assert np.array_equal(np.unique(ix), np.arange(len(haus)))
    tri = a["tri"][mask].reshape(-1, 3, 3).copy()
    tri[:, 1:] += tri[:, :1]
    result = []
    for i, (p, _) in enumerate(haus):
        xy = shapely.get_coordinates(shapely.segmentize(p.exterior, 0.25))
        z = boden(*xy.T)
        fuss = tri[ix == i, :, 2].min()
        basis, wand = a["haus"][i, :2]
        result.append(
            [
                fuss > z.min() + 0.01,
                basis + wand < z.max() - 0.01,
                basis < z.max() - 0.01,
            ]
        )
    print(
        len(result),
        "Häuser, Luft, über Traufe, über Geschossbeginn",
        np.sum(result, axis=0),
    )
    return np.array(result)


if __name__ == "__main__":
    assert not pruefen().any()
