"""Dachleser 1. Referenzen und gepaarte Messung, ohne Modellimport."""

import argparse, json, math, hashlib
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
import cv2

FORMEN = ("flach", "sattel", "walm", "pult", "zelt", "zusammengesetzt")
METRIK = [
    "flach_geneigt_richtig_pct",
    "dachform_richtig_pct",
    "firstachse_15_grad_pct",
    "firsthoehe_1_m_pct",
    "traufhoehe_1_m_pct",
    "dachflaeche_unter_1_m_pct",
    "neigung_5_grad_pct",
]
FELDER = {
    "firenze-centro": ["IT-Toscana", [11.2558, 43.774], [82, 53, 64, 57, 55, 50, 60]],
    "firenze-novoli": ["IT-Toscana", [11.222, 43.796], [85, 58, 66, 61, 60, 55, 65]],
    "firenze-gavinana": [
        "IT-Toscana",
        [11.2823, 43.7566],
        [84, 58, 68, 61, 59, 55, 65],
    ],
    "girona": ["ES-Katalonien", [2.8269, 41.9869], [82, 53, 64, 57, 55, 50, 60]],
    "poblenou": ["ES-Katalonien", [2.2037, 41.4007], [86, 60, 65, 58, 57, 54, 63]],
    "marseille": ["FR-13", [5.368, 43.2986], [82, 54, 65, 58, 56, 51, 60]],
    "montpellier": ["FR-34", [3.8194, 43.6314], [86, 60, 65, 57, 56, 53, 62]],
    "zuerich": ["CH-ZH", [8.487, 47.387], [85, 58, 68, 60, 59, 55, 65]],
}
PFLICHT = [
    "historische enge Altstadt",
    "Küstenfeld mit Flachdach-Stratum",
    "Wohnungsbau seit den 1960ern",
    "Toskana",
    "Katalonien",
]


def lade(p):
    return json.loads(Path(p).read_text(encoding="utf8"))


def schreibe(p, a):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(a, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
        encoding="utf8",
    )
    tmp.replace(p)


def digest(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pruefe(root, m, splits):
    if m.get("vorpruefung"):
        raise ValueError("Nur Tafeln, keine Auswertung")
    for r in m["rows"]:
        if r["split"] in splits and digest(root / f"{r['nr']}.npz") != r["sha256"]:
            raise ValueError("Paar verändert")


def winkel(a, b):
    return abs((a - b + 90) % 180 - 90)


def profil(poly, x, y, form, grad):
    """Normierte Höhe, waagerechte Strecke vom Rand zum First in Metern."""
    if form == "flach":
        return np.zeros_like(x), 1.0
    if form not in FORMEN[1:5]:
        raise ValueError("Form ohne Einzelvorlage")
    c, s = math.cos(math.radians(grad)), math.sin(math.radians(grad))
    u, v = (poly @ np.array([[c, -s], [s, c]])).T
    a, b = np.ptp(u) / 2, np.ptp(v) / 2
    if min(a, b) < 0.25:
        raise ValueError("zu schmal")
    along = x * c + y * s - (u.min() + a)
    across = -x * s + y * c - (v.min() + b)
    h = 1 - abs(across) / b
    if form == "pult":
        return np.clip(0.5 + across / (2 * b), 0, 1), 2 * b
    if form == "zelt":
        h = np.minimum(h, 1 - abs(along) / a)
    if form == "walm":
        if a <= b * 1.05:
            raise ValueError("kein deutlicher Walmfirst")
        h = np.minimum(h, (a - abs(along)) / b)
    return np.clip(h, 0, 1), b


def dach(poly, form, grad, traufe, hub):
    _, run = profil(poly, np.array([0.0]), np.array([0.0]), form, grad)
    if (
        not np.all(np.isfinite([grad, traufe, hub]))
        or hub < 0
        or traufe <= 0
        or (form == "flach" and hub)
    ):
        raise ValueError("unplausibles Dach")
    return dict(
        form=form,
        achse=float(grad % 360),
        traufe=float(traufe),
        hub=float(hub),
        first=None if form == "flach" else float(traufe + hub),
        neigung=math.degrees(math.atan(hub / run)),
    )


def ausgabe(poly, d):
    return dach(poly, d["form"], d.get("achse", 0), d["traufe"], d["hub"])


def referenz(poly, x, y, z):
    """Robuste Vorlagenwahl auf dem Messraster. Keine Vorhersage als Eingabe."""
    if len(z) < 24:
        raise ValueError("zu wenige Höhen")
    best = []
    for f in FORMEN[:5]:
        for a in range(
            0,
            360 if f == "pult" else 1 if f == "flach" else 90 if f == "zelt" else 180,
            5,
        ):
            try:
                h, _ = profil(poly, x, y, f, a)
            except ValueError:
                continue
            best.append((f, a, h))
    H = np.stack([r[2] for r in best])
    w = np.broadcast_to(
        abs(z - np.median(z)) <= max(2, 4 * np.median(abs(z - np.median(z)))), H.shape
    )
    for _ in range(3):
        den = w.sum(1).clip(1)
        hm = (w * H).sum(1) / den
        zm = (w * z).sum(1) / den
        v = (w * H * H).sum(1) / den - hm**2
        hub = np.maximum(0, ((w * H * z).sum(1) / den - hm * zm) / v.clip(1e-8))
        e = zm - hub * hm
        err = np.abs(z - e[:, None] - hub[:, None] * H)
        w = err <= np.maximum(0.3, 2.5 * np.median(err, axis=1))[:, None]
    score = np.minimum(err, 1).mean(1)
    i = int(score.argmin())
    if score[i] > 0.32 or np.mean(err[i] > 0.65) > 0.18:
        raise ValueError("Mischform oder Höhenwiderspruch")
    f, a, _ = best[i]
    d = dach(poly, f, a, e[i], hub[i])
    if d["neigung"] < 5:
        d = dach(poly, "flach", 0, np.median(z), 0) | {"neigung": d["neigung"]}
    elif d["neigung"] > 70:
        raise ValueError("unplausible Neigung")
    return d


def maske(p, shape):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.rint((p - 0.5) * 256).astype("int32")], 1, shift=8)
    return m.astype(bool)


def raster(poly, ober, boden, schlecht, gsd):
    if not (ober.shape == boden.shape == schlecht.shape and ober.ndim == 2 and gsd > 0):
        raise ValueError("Rasterformat")
    # Lokaler Ausschnitt, Rasterzentren im unveränderten Kachelbezug
    step = max(0.5, gsd)
    lo = np.floor(poly.min(0) / step).astype(int)
    hi = np.ceil(poly.max(0) / step).astype(int)
    if np.any(lo < 0) or np.any(hi * step > np.array(ober.shape[::-1]) * gsd + 1e-6):
        raise ValueError("Rand")
    y, x = np.mgrid[lo[1] : hi[1], lo[0] : hi[0]]
    x = (x + 0.5) * step
    y = (y + 0.5) * step
    m = maske(poly / step - lo, x.shape)
    m = (
        cv2.erode(
            m.astype("uint8"),
            np.ones((3, 3), np.uint8),
            borderType=cv2.BORDER_CONSTANT,
            borderValue=0,
        )
        > 0
    )
    X = (x / gsd).astype(int)
    Y = (y / gsd).astype(int)
    o, b = ober[Y, X], boden[Y, X]
    ok = m & np.isfinite(o) & np.isfinite(b) & (schlecht[Y, X] == 0)
    if ok.sum() < 24 or ok.sum() < 0.8 * m.sum():
        raise ValueError("Abdeckung")
    z = o[ok] - np.median(b[ok])
    if np.quantile(z, 0.1) < 1.5:
        raise ValueError("kein sicherer Bestand")
    return x[ok], y[ok], z


def vergleich(poly, p, r, x, y, z, fein=True, modell=None):
    """Feste gemeinsame Referenz. Auch fehlende Modellpixel bleiben im Nenner."""
    d = ausgabe(poly, p)
    a = r["neigung"]
    f = r["form"]
    err = (
        d["traufe"] + d["hub"] * profil(poly, x, y, d["form"], d["achse"])[0]
        if modell is None
        else modell
    ) - z
    if not np.all(np.isfinite(err)):
        raise ValueError("fehlende Prognosewerte")
    axis = (
        f in ("sattel", "walm") or f == "zusammengesetzt" and r.get("achse") is not None
    )
    scores = [
        None if 3 <= a <= 7 else (d["neigung"] >= 5) == (a >= 5),
        d["form"] == f,
        (
            d["form"] in ("sattel", "walm") and winkel(d["achse"], r["achse"]) <= 15
            if axis
            else None
        ),
        (
            d["first"] is not None and abs(d["first"] - r["first"]) <= 1
            if fein and r.get("first") is not None
            else None
        ),
        abs(d["traufe"] - r["traufe"]) <= 1 if fein else None,
        float(np.mean(abs(err) < 1)) if fein else None,
        abs(d["neigung"] - a) <= 5 if fein else None,
    ]
    return dict(
        dach=d,
        werte=[None if v is None else float(v) for v in scores],
        fehler_m=stat(err) if fein else None,
        pixel=len(z) if fein else 0,
    )


def stat(e):
    return dict(
        median=float(np.median(e)),
        mae=float(np.mean(abs(e))),
        p90_abs=float(np.percentile(abs(e), 90)),
        negativ=int((e < 0).sum()),
        positiv=int((e > 0).sum()),
        null=int((e == 0).sum()),
    )


def summe(rows, key, i):
    z = [
        (r[key]["werte"][i], r[key]["pixel"] if i == 5 else 1)
        for r in rows
        if r[key]["werte"][i] is not None
    ]
    return [sum(x * w for x, w in z), sum(w for x, w in z), len(z)]


def quote(a):
    return 100 * a[0] / a[1] if a[1] else None


def bericht(rows):
    d = {
        "n": len(rows),
        "grenzfall": sum(3 <= r["ref"]["neigung"] <= 7 for r in rows),
        "abdeckung": 100 * sum(r["neu"] for r in rows) / len(rows) if rows else 0,
    }
    for key in ("alt", "mit", "nur_neu"):
        rr = [r for r in rows if r["neu"]] if key == "nur_neu" else rows
        k = "mit" if key == "nur_neu" else key
        z = [summe(rr, k, i) for i in range(7)]
        d[key] = {
            "pct": [quote(s) for s in z],
            "n": [s[2] for s in z],
            "matrix": dict(
                Counter(r["ref"]["form"] + "→" + r[k]["dach"]["form"] for r in rr)
            ),
        }
    return d


def interval(rows, i):
    # Stichprobe gleicher 200-m-Blöcke für beide Fassungen, getrennt nach Städten.
    rng = np.random.default_rng(4300 + i)
    staedte = []
    for city in sorted(set(r["stadt"] for r in rows)):
        blocks = defaultdict(list)
        for r in rows:
            if r["stadt"] == city and r["mit"]["werte"][i] is not None:
                blocks[tuple(r["block"])].append(r)
        if len(blocks) < 2:
            return None
        z = np.array(
            [
                [summe(g, "mit", i)[0] - summe(g, "alt", i)[0], summe(g, "alt", i)[1]]
                for g in blocks.values()
            ]
        )
        b = z[rng.integers(len(z), size=(1000, len(z)))].sum(1)
        staedte.append(100 * b[:, 0] / b[:, 1])
    return (
        np.percentile(np.mean(staedte, axis=0), [2.5, 97.5]).tolist()
        if staedte
        else None
    )


def tor(rows):
    def gruppen(k):
        return {
            a: bericht([r for r in rows if r[k] == a])
            for a in sorted(set(r[k] for r in rows))
        }

    felder = gruppen("feld")
    cities = gruppen("stadt")
    klassen = gruppen("klasse")
    for f, v in felder.items():
        v["soll"] = FELDER[f][2]
    strata = {s: bericht([r for r in rows if s in r["strata"]]) for s in PFLICHT}
    ok = (
        len(felder) >= 6
        and all(v["n"] >= 100 and v["abdeckung"] >= 50 for v in felder.values())
        and all(v["n"] for v in strata.values())
    )
    grenzen = [interval(rows, i) for i in range(7)]

    def passt(i):
        if not ok or not grenzen[i] or grenzen[i][0] <= 0:
            return False
        for v in felder.values():
            if (
                v["mit"]["n"][i] < 30
                or v["mit"]["pct"][i] < v["soll"][i]
                or 2 * v["nur_neu"]["n"][i] < v["mit"]["n"][i]
            ):
                return False
        for v in strata.values():
            if not v["mit"]["n"][i] or v["mit"]["pct"][i] < v["alt"]["pct"][i] - 3:
                return False
        return True

    def makro(gr):
        def avg(v):
            return float(np.mean(v)) if v else None

        return {
            k: [
                avg([v[k]["pct"][i] for v in gr.values() if v[k]["pct"][i] != None])
                for i in range(7)
            ]
            for k in ["alt", "mit"]
        }

    return dict(
        metriken=METRIK,
        felder=felder,
        staedte=cities,
        klassen=klassen,
        strata=strata,
        makro_stadt=makro(cities),
        makro_klasse=makro(klassen),
        intervall95=grenzen,
        bestanden=[passt(i) for i in range(7)],
        freigabe=all(passt(i) for i in range(7)),
    )


def messen(root, prognose, ziel):
    root = Path(root)
    meta = lade(root / "index.json")
    pruefe(root, meta, ["test"])
    pred = lade(prognose)
    test = [r for r in meta["rows"] if r["split"] == "test"]
    if (
        not test
        or pred["index"] != digest(root / "index.json")
        or pred["modus"] != "test"
    ):
        raise ValueError("falscher Test")
    byid = {p["id"]: p for p in pred["rows"]}
    if len(byid) != len(pred["rows"]) or set(byid) != {r["id"] for r in test}:
        raise ValueError("unvollständige Prüfliste")
    rows = []
    aus = []
    for r in test:
        p = byid[r["id"]]
        if "ref" not in r:
            aus.append(dict(id=r["id"], feld=r["feld"], grund=r["referenzfehler"]))
            continue
        if p["neu"] and "bildfehler" in r:
            raise ValueError("Bild gesperrt")
        with np.load(root / f"{r['nr']}.npz") as a:

            def wert(d):
                return vergleich(
                    np.array(r["polygon"]),
                    d,
                    r["ref"],
                    a["x"],
                    a["y"],
                    a["z"],
                    r["fein"],
                )

            alt = wert(r["alt"])
            mit = wert(p["dach"]) if p["neu"] else alt
        rows.append(
            r
            | dict(
                alt=alt,
                mit=mit,
                neu=p["neu"],
                grund=p["grund"],
                soll=FELDER[r["feld"]][2],
                vertrauen=p.get("vertrauen"),
            )
        )
    d = tor(rows)
    for f in set(r["feld"] for r in test):
        v = d["felder"].setdefault(f, bericht([]))
        v["soll"] = FELDER[f][2]
        v["ausgeschlossen"] = dict(Counter(r["grund"] for r in aus if r["feld"] == f))
        v["rueckfall"] = dict(
            Counter(r["grund"] for r in rows if r["feld"] == f and not r["neu"])
        )
        if not v["n"]:
            d["freigabe"] = False
            d["bestanden"] = [False] * 7
    d.update(
        haeuser=rows,
        ausgeschlossen=aus,
        modell=pred["modell"],
        pixel=meta["pixel"],
        index=pred["index"],
    )
    d["freigabe"] = bool(
        d["freigabe"]
        and meta["pixel"] == 0.42
        and meta.get("echt")
        and pred["kalibriert"]
    )
    schreibe(ziel, d)
    return d


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ordner")
    p.add_argument("prognose")
    p.add_argument("bericht")
    a = p.parse_args()
    print("Freigabe", messen(a.ordner, a.prognose, a.bericht)["freigabe"])
