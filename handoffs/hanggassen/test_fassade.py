"""Am ausgegebenen Netz prüfen, ohne Renderer oder private Ortsdatei."""

import json
from functools import lru_cache
import numpy as np
import shapely
from waende import bauen_netz
from test_hanggassen import geo, richten

NEIGUNG = (0.0, 0.05, 0.15, 0.30, 0.45)


def modell(s, reihe):
    # Der mittlere Bau hat auch in der Reihe beidseits eine 4-m-Gasse.
    orte = [(80.0, 80.0)]
    if reihe:
        orte += [
            (80.0 + i * 16, 80.0 + j * 16)
            for i in range(-2, 3)
            for j in range(-2, 3)
            if i or j
        ]
    haus = [
        (shapely.box(x - 6, y - 6, x + 6, y + 6), dict(height=9.0, roof_shape="flat"))
        for x, y in orte
    ]
    if reihe:
        g = 0.5
        a = (np.arange(320) + 0.5) * g
        z = np.broadcast_to(100.0 + s * (a - 80.0), (320, 320)).astype("f").copy()
        h = richten(z, g, [p for p, _ in haus])

        def boden(x, y):
            return geo.bil(h, 0.0, 160.0, g, x, y)

    else:

        def boden(x, y):
            return 100.0 + s * (x - 80.0)

    return bauen_netz(haus, boden), boden


def dreiecke(a, art):
    k = (a["tatt"] >> 24) == art
    ids = a["tatt"][k] & 0xFFFFFF
    tri = a["tri"][k].reshape(-1, 3, 3).astype(float)
    tri[:, 1:] += tri[:, :1]
    return tri, ids


def schnitt(a, boden):
    dach, i = dreiecke(a, 2)
    z = dach[i == 0, :, 2]
    assert len(z) > 0 and np.ptp(z) < 1.0e-4
    traufe = z.max()
    tri, ids = dreiecke(a, 0)
    # Nur die vier Seiten des mittleren Hauses, nur Wand unter der Traufe.
    innen = (np.abs(tri[:, :, :2] - 80.0) < 6.01).all(axis=(1, 2))
    aus = []
    for j in np.unique(ids[innen]):
        t = tri[innen & (ids == j)].reshape(-1, 3)
        xy = np.unique(t[:, :2], axis=0)
        assert len(xy) == 2
        x, y = np.linspace(*xy, 241).T
        g = boden(x, y)
        h = a["haus"][j]
        nt = round((float(h[11]) - 1) * 8192) & 63
        aus.append(
            (
                float(h[0]),
                float(h[1]),
                nt,
                float(g.min()),
                float(g.max()),
                float(t[:, 2].min()),
                float(x.mean()),
                float(h[6]),
                float(h[7]),
            )
        )
    assert len(aus) >= 4
    return traufe, np.asarray(aus)


def messung():
    erg = []
    for reihe in (False, True):
        for s in NEIGUNG:
            a, b = modell(s, reihe)
            z, r = schnitt(a, b)
            erg.append(
                dict(
                    reihe=reihe,
                    prozent=int(round(s * 100)),
                    dach_m=round(float(z - 100.0), 5),
                    sockel_max_m=round(float(max(r[:, 0] - r[:, 3])), 5),
                    reihen_tal=int(r[r[:, 6].argmin(), 2]),
                    reihen_berg=int(r[r[:, 6].argmax(), 2]),
                    schnitte=int(sum(r[:, 0] < r[:, 4] - 0.001)),
                    abschnitte=len(r),
                )
            )
    return erg


if __name__ == "__main__":
    print(json.dumps(messung(), indent=2))


@lru_cache(None)
def daten(s, reihe):
    a, b = modell(s, reihe)
    z, r = schnitt(a, b)
    return z, r, a


def test_traufe_gegen_ursprung():
    for reihe in (True, False):
        for s in NEIGUNG:
            z, r, a = daten(s, reihe)
            # Original aus der separaten Referenzmessung auf dem ungepatchten Stand.
            soll = 109.0 - (1.25 * s if reihe else 0.0)
            assert abs(z - soll) <= 0.05, (reihe, s, z, soll)
            assert abs(a["haus"][0, :2].sum() - z) < 0.001
            np.testing.assert_allclose(r[:, 0] + r[:, 1], z, atol=0.001, rtol=0)


def test_tiefe_und_sockel():
    for reihe in (True, False):
        for s in NEIGUNG:
            z, r, _ = daten(s, reihe)
            assert max(r[:, 5]) < min(r[:, 3])
            assert max(r[:, 0] - r[:, 3]) <= 1.5, (reihe, s, r)


def test_ganze_fensterreihen():
    for reihe in (True, False):
        for s in NEIGUNG:
            z, r, _ = daten(s, reihe)
            # Der gesamte Fensterbereich liegt über dem höchsten Boden der jeweiligen Teilwand.
            assert np.all(r[:, 0] >= r[:, 4] - 0.001)
            assert np.all(r[:, 7] > 1.7) and not r[:, 8].any()
            assert np.all(r[:, 2] >= 1)
            assert np.all((r[:, 1] - 0.5) / r[:, 2] >= 2.35 - 0.001)
            if s == 0.45:
                assert r[r[:, 6].argmin(), 2] == 4
                assert r[r[:, 6].argmax(), 2] == 2


def test_ebene_ungeteilt():
    for reihe in (True, False):
        z, r, _ = daten(0.0, reihe)
        assert len(r) == 4
        np.testing.assert_allclose(
            r[:, :3], np.tile([100.0, 9.0, 3.0], (4, 1)), atol=0.001, rtol=0
        )
