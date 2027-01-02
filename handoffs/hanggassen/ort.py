"""Kombinierte Zeitprobe mit Straßen und Geometrie, ohne Bildausgabe."""

import io, resource, sys, time
from contextlib import redirect_stdout
from types import SimpleNamespace as NS
from unittest.mock import patch
import numpy as np
import shapely
import test_hangdach as th
from test_hanggassen import geo, richten


def messen():
    g = 2.5
    x = (np.arange(400) + 0.5) * g
    z = (
        160 + 0.14 * x[None, :] + 0.05 * x[::-1, None] + 9 * np.sin(x[None, :] / 165)
    ).astype("f")
    p = [
        shapely.box(i, j, i + 16, j + 22)
        for i in range(60, 940, 20)
        for j in range(60, 935, 28)
    ]
    linien = [([(i, 50), (i, 950)], "service", 4) for i in range(78, 930, 60)]
    linien.extend(
        [([(50, j), (950, j)], "residential", 6) for j in range(85, 935, 140)]
    )

    def probe():
        haus = [(poly, dict(height=7.0, roof_shape="flat")) for poly in p]
        amt = NS(
            lesen=lambda *args: None,
            BETON=(9.0, 9.0, 9.0),
            wandzeilen=th.quelle("amtlich.py", {"wandzeilen"})["wandzeilen"],
        )
        bauen, w, r = th.zeichner(haus, amt)

        def boden(x, y):
            return geo.bil(h, 0.0, 1000.0, g, x, y)

        with patch.dict(sys.modules, haeuser=NS(REGEL={w.name: r})), redirect_stdout(
            io.StringIO()
        ):
            start = time.perf_counter()
            h = richten(z, g, p, False, linien)
            t = time.perf_counter()
            a = bauen(w, boden)
            end = time.perf_counter()
        assert len(a["haus"]) >= len(haus) and np.isfinite(a["tri"]).all()
        return [t - start, end - t, end - start]

    probe()
    runs = np.array([probe() for _ in range(9)])
    print(
        len(p),
        len(linien),
        "Median Sekunden Boden, Häuser, Gesamt",
        np.median(runs, axis=0),
        "RSS KiB",
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )


if __name__ == "__main__":
    messen()
