#!/usr/bin/env python3
"""A183, Schritt 2: die neue Album-Regel lernen (PLAN.md). Sieht nie ein Foto des Prüfteils.

Je Album eine logistische Regression auf den gespeicherten Labels: erst wählt eine L1-Dämpfung wenige Labels, dann werden nur diese neu gewichtet.
Alles fünffach überkreuz, ganze Konten bleiben zusammen. Zwei Fragen entscheidet die Überkreuz-Probe auf den beschrifteten Reisefotos für alle
Alben gemeinsam: Helfen die Open-Images-Fotos, und helfen unbeschriftete Reisefotos, die ein stärkerer Lehrer (alle Labels und Fingerabdruck)
beschriftet? Die Schwellen setzen die Überkreuz-Punkte: „fest“ höchstens 2, „locker“ höchstens 5 falsche je 1.000 Reisefotos.

Aufruf: python3 lernen.py <Apple-Werte A139> <Apple-Werte A183> <Ausgabeordner> <nahe.json von sammeln.py>
        python3 lernen.py <Apple-Werte A139> - <Ausgabeordner> --probe
  --probe: ohne neue Werte; ein Drittel der A139-Konten bleibt als erfundener Prüfteil draußen (probe.json nennt sie)
"""
import json, os, sys, time, warnings
from multiprocessing import get_context
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.preprocessing import StandardScaler

from albumregel import mass
from beschriften import los
from daten import DOKUMENT_LABELS, KATEGORIE, LABELS, MOTIVE, ist, lade

FALTEN, MIN_FOTOS = 5, 15
GEWICHT = {"reise": 5., "coco": 1., "stoerer": 1.}
ZUTATEN = [(oi, lehrer) for oi in (0., 1., 3.) for lehrer in (0., 2.5)]  # Gewicht der Open-Images-Fotos, der vom Lehrer beschrifteten Reisefotos
STUFEN = {"fest": .002, "locker": .005}  # falsche je Reisefoto ohne das Motiv
ALLTAG = 2.5  # COCO zeigt viel mehr Tiere, Fahrzeuge und Essen als eine Mediathek: dort sind 2,5-mal so viele falsche erlaubt
STOERER_VERLUST = {"fest": .01, "locker": .02}  # gute Reisefotos, die als Störer gelten
MIN_JA = 40  # Alben mit mindestens so vielen Reisefotos entscheiden über die Zutaten


def logit(x, y, g, c, l1=False):
    m = LogisticRegression(C=c, max_iter=500, **(dict(l1_ratio=1., solver="liblinear", random_state=0) if l1 else {})).fit(x, y, g)
    return m.coef_[0], float(m.intercept_[0])


class Lerner:
    def __init__(self, d):
        self.d = d
        self.m = mass(d.gespeichert).astype("f4")
        basis = np.isin(d.quelle, ["reise", "coco"])
        self.kandidaten = np.flatnonzero((d.gespeichert[basis] > 0).sum(0) >= MIN_FOTOS)
        self.voll = np.concatenate([np.log(d.labels + 1e-4), d.abdruck], 1).astype("f4")
        self.falte = np.array([los("falte", g) % FALTEN for g in d.gruppe])
        self.reise = (d.quelle == "reise") & d.beschriftet
        self.offen = np.flatnonzero((d.quelle == "reise") & ~d.beschriftet)

    def lehrer(self, y, klar):
        """Wahrscheinlichkeit je unbeschriftetem Reisefoto, gelernt aus den Fotos `klar`."""
        s = StandardScaler().fit(self.voll[klar])
        w, b = logit(s.transform(self.voll[klar]), y[klar], np.array([GEWICHT.get(q, 1.) for q in self.d.quelle[klar]]), .003)
        return 1 / (1 + np.exp(-(s.transform(self.voll[self.offen]) @ w + b)))

    def eins(self, y, klar, zutat, dazu, c1=.15):
        """Lernt aus den Fotos `klar`; dazu: weitere Spalten (n × k). Rückgabe: gewählte Labels, Gewichte (Labels, dann dazu), Achse."""
        oi, lehrer = zutat
        x = np.concatenate([self.m[:, self.kandidaten], dazu], 1)
        g = np.array([oi if q == "oi" else GEWICHT[q] for q in self.d.quelle])
        rein = klar[g[klar] > 0]
        xs, ys, gs = x[rein], y[rein], g[rein]
        if lehrer and len(self.offen):
            p = self.lehrer(y, rein)
            xs = np.concatenate([xs, x[self.offen], x[self.offen]])
            ys = np.concatenate([ys, np.ones(len(p), int), np.zeros(len(p), int)])
            gs = np.concatenate([gs, lehrer * p, lehrer * (1 - p)])
        w, _ = logit(xs, ys, gs, c1, l1=True)
        s = np.flatnonzero(np.abs(w[:len(self.kandidaten)]) > 1e-6)
        spalten = [*s, *range(len(self.kandidaten), x.shape[1])]
        w, b = logit(xs[:, spalten], ys, gs, 1.)
        return self.kandidaten[s], w, b

    def wert(self, modell, dazu, wo):
        s, w, b = modell
        return np.concatenate([self.m[np.ix_(wo, s)], dazu[wo]], 1) @ w + b

    def kreuz(self, y, klar, zutat, dazu):
        """Überkreuz-Punkte aller Fotos mit bekannter Wahrheit; das Modell einer Falte hat ihre Konten nie gesehen, auch der Lehrer nicht."""
        p = np.full(len(y), np.nan)
        for f in range(FALTEN):
            aus = klar[self.falte[klar] == f]
            if len(aus):
                p[aus] = self.wert(self.eins(y, klar[self.falte[klar] != f], zutat, dazu), dazu, aus)
        return p


def schwelle(p_nein, anteil):
    """Kleinste Schwelle, über der höchstens dieser Anteil der falschen Fotos liegt."""
    n = np.sort(p_nein)[::-1]
    return float(n[min(int(anteil * len(n)), len(n) - 1)])


def album(auftrag):
    lerner, (t, zutat, fertig) = album.lerner, auftrag
    d, y = lerner.d, (ist(lerner.d, t) == 1).astype(int)
    klar = np.flatnonzero(ist(d, t) != -1)
    dazu = mass(d.label(LABELS[t]))[:, None].astype("f4") * 3
    p = lerner.kreuz(y, klar, zutat, dazu)
    r, c = klar[lerner.reise[klar]], klar[d.quelle[klar] == "coco"]
    aus = {"motiv": t, "zutat": zutat, "ja": int(y[r].sum()), "guete": float(average_precision_score(y[r], p[r])) if y[r].any() else None, "stufen": {}}
    for name, anteil in STUFEN.items():
        s = schwelle(p[r][y[r] == 0], anteil)
        if len(c):
            s = max(s, schwelle(p[c][y[c] == 0], ALLTAG * anteil))
        drin, cd = p[r] > s, p[c] > s
        aus["stufen"][name] = {"schwelle": s, "gefunden": float(drin[y[r] == 1].mean()), "richtig": float(y[r][drin].mean()) if drin.any() else None,
                               "falsch_je_1000": float(1000 * drin[y[r] == 0].mean()), "alltag_gefunden": float(cd[y[c] == 1].mean()) if len(c) else None,
                               "alltag_falsch_je_1000": float(1000 * cd[y[c] == 0].mean()) if len(c) else None}
    h = d.label(LABELS[t])[r] >= .8
    aus["heute"] = {"gefunden": float(h[y[r] == 1].mean()), "richtig": float(y[r][h].mean()) if h.any() else None, "falsch_je_1000": float(1000 * h[y[r] == 0].mean())}
    if fertig:
        s, w, b = lerner.eins(y, klar, zutat, dazu)
        aus["regel"] = {"album": KATEGORIE[t], "achse": b, "gewichte": {d.namen[k]: float(v) for k, v in zip(s, w)}, "hoechstes_von": [n for n in LABELS[t] if n in d.namen],
                        "hoechstes_gewicht": float(3 * w[-1]), "schwelle": {n: v["schwelle"] for n, v in aus["stufen"].items()}}
    return aus


def stoerer(lerner):
    """Eine Regel für alles, was wegen seines Textes fotografiert wurde: gespeicherte Labels, Apples „utility“ und Ästhetik-Wert."""
    d, y = lerner.d, (lerner.d.stoerer == 1).astype(int)
    klar = np.flatnonzero((d.stoerer != -1) & np.isin(d.quelle, ["reise", "stoerer"]))
    dazu = np.stack([2 * d.utility, 3 * d.aesthetik], 1).astype("f4")
    g = {q: {a: (d.quelle[klar] == q).sum() / 2 / max(((d.quelle[klar] == q) & (y[klar] == a)).sum(), 1) for a in (0, 1)} for q in ("reise", "stoerer")}
    gewicht = np.array([g[q][a] for q, a in zip(d.quelle[klar], y[klar])])
    x = np.concatenate([lerner.m[:, lerner.kandidaten], dazu], 1)

    def lerne(wo):
        w, _ = logit(x[klar[wo]], y[klar[wo]], gewicht[wo], .15, l1=True)
        s = np.flatnonzero(np.abs(w[:-2]) > 1e-6)
        sp = [*s, x.shape[1] - 2, x.shape[1] - 1]
        return (sp, *logit(x[klar[wo]][:, sp], y[klar[wo]], gewicht[wo], 1.))
    p = np.zeros(len(klar))
    for f in range(FALTEN):
        aus = lerner.falte[klar] == f
        sp, w, b = lerne(~aus)
        p[aus] = x[klar[aus]][:, sp] @ w + b
    sp, w, b = lerne(np.ones(len(klar), bool))
    r, yk = d.quelle[klar] == "reise", y[klar] == 1
    heute = d.utility[klar] | (d.label(DOKUMENT_LABELS)[klar] >= .5)
    bericht = {"heute": {"erkannt": float(heute[r & yk].mean()), "gute_verloren": float(heute[r & ~yk].mean())}, "stufen": {}}
    for name, anteil in STOERER_VERLUST.items():
        s = schwelle(p[r & ~yk], anteil)
        bericht["stufen"][name] = {"schwelle": s, "erkannt": float((p[r & yk] > s).mean()), "gute_verloren": float((p[r & ~yk] > s).mean()),
                                   "sammlung_erkannt": float((p[~r & yk] > s).mean()), "sammlung_gute_verloren": float((p[~r & ~yk] > s).mean())}
    return bericht, {"achse": b, "gewichte": {d.namen[lerner.kandidaten[k]]: float(v) for k, v in zip(sp[:-2], w)}, "utility": float(2 * w[-2]), "aesthetik": float(3 * w[-1]),
                     "schwelle": {n: v["schwelle"] for n, v in bericht["stufen"].items()}}


def main():
    warnings.filterwarnings("ignore")
    start, ziel = time.time(), Path(sys.argv[3])
    ziel.mkdir(parents=True, exist_ok=True)
    d = lade(sys.argv[1], None if sys.argv[2] == "-" else sys.argv[2], pruefteil=False)
    if "--probe" in sys.argv:
        draussen = np.array([q == "reise" and los("probe", g) % 3 == 0 for q, g in zip(d.quelle, d.gruppe)])
        (ziel / "probe.json").write_text(json.dumps(sorted(d.id[draussen].tolist())))
        d = d.auswahl(~draussen)
    else:  # Lernfotos, die einem Prüffoto fast gleichen
        d = d.auswahl(~np.isin(d.id, list(json.loads(Path(sys.argv[4]).read_text()))))
    album.lerner = lerner = Lerner(d)
    print({q: int((d.quelle == q).sum()) for q in np.unique(d.quelle)}, "beschriftete Reisefotos", int(lerner.reise.sum()), "Labels zur Wahl", len(lerner.kandidaten), flush=True)
    zutaten = [z for z in ZUTATEN if (z[0] == 0 or (d.quelle == "oi").any()) and (z[1] == 0 or len(lerner.offen))]
    with get_context("fork").Pool(int(os.environ.get("KERNE", os.cpu_count()))) as pool:
        alle = pool.map(album, [(t, z, len(zutaten) == 1) for z in zutaten for t in MOTIVE], chunksize=1)
        guete = {z: float(np.mean([a["guete"] for a in alle if a["zutat"] == z and a["ja"] >= MIN_JA])) for z in zutaten}
        beste = max(guete, key=guete.get)
        print("Zutaten (Open Images, Lehrer) und mittlere Güte:", {str(z): round(100 * v, 2) for z, v in guete.items()}, "→", beste, flush=True)
        fertig = [a for a in alle if a["zutat"] == beste] if len(zutaten) == 1 else pool.map(album, [(t, beste, True) for t in MOTIVE], chunksize=1)
    bericht_s, regel_s = stoerer(lerner)
    regel = {"fassung": "a183-1", "vision": "ClassifyImageRequest revision2", "zutat": beste, "alben": {a["motiv"]: a.pop("regel") for a in fertig}, "stoerer": regel_s}
    (ziel / "regel.json").write_text(json.dumps(regel, indent=1, ensure_ascii=False) + "\n")
    (ziel / "lernen.json").write_text(json.dumps({"guete": {str(k): v for k, v in guete.items()}, "alben": fertig, "stoerer": bericht_s, "alle_zutaten": alle}, indent=1, default=str) + "\n")
    z = lambda v, f=100: "  –" if v is None else f"{f * v:5.1f}" if f == 1 else f"{f * v:3.0f}"
    print(f"{'':9}  ja Labels | heute gef/richtig | " + " | ".join(f"{n}: gef/richtig, falsch je 1.000, Alltag gef/falsch" for n in STUFEN))
    for a in fertig:
        print(f"{a['motiv']:9}{a['ja']:4} {len(regel['alben'][a['motiv']]['gewichte']):5}  | {z(a['heute']['gefunden'])}/{z(a['heute']['richtig'])}        | " + " | ".join(
            f"{z(s['gefunden'])}/{z(s['richtig'])} {z(s['falsch_je_1000'], 1)}  {z(s['alltag_gefunden'])}/{z(s['alltag_falsch_je_1000'], 1)}" for s in a["stufen"].values()))
    print("Störer", json.dumps(bericht_s), len(regel_s["gewichte"]), "Labels")
    print(round(time.time() - start), "s")


if __name__ == "__main__":
    main()
