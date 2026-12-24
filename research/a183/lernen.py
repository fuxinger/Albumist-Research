#!/usr/bin/env python3
"""A183, Schritt 2: die neue Album-Regel lernen (PLAN.md). Sieht nie ein Foto des Prüfteils.

Je Album eine logistische Regression auf den gespeicherten Labels: erst wählt eine L1-Dämpfung wenige Labels, dann werden nur diese neu gewichtet.
Alles fünffach überkreuz, ganze Konten bleiben zusammen. Zwei Fragen entscheidet die Überkreuz-Probe auf den beschrifteten Reisefotos für alle
Alben gemeinsam: Helfen die Open-Images-Fotos, und helfen unbeschriftete Reisefotos, die ein stärkerer Lehrer (alle Labels und Fingerabdruck)
beschriftet? Die Schwelle setzen die Überkreuz-Punkte (grenze). „Unklar“ (klein oder im Hintergrund) lernt mit kleinem Gewicht als „gehört nicht ins Album“.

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
from daten import DOKUMENT_LABELS, HIER, KATEGORIE, LABELS, MOTIVE, SELTEN, STOERER, THEMEN, ist, lade, tsv

FALTEN, MIN_FOTOS = 5, 15
GEWICHT = {"reise": 5., "coco": 1., "stoerer": 1.}
UNKLAR = .3  # Gewicht unklarer Fotos beim Lernen, als „gehört nicht ins Album“
ZUTATEN = [(oi, lehrer) for lehrer in (0., 2.5) for oi in (0., 1., 3.)]  # Gewicht der Open-Images-Fotos, der vom Lehrer beschrifteten Reisefotos; einfachste zuerst
VORSPRUNG = .005  # so viel mittlere Präzision muss eine aufwendigere Zutat besser sein
FALSCH_REISE = {False: .002, True: .001}  # falsche je Reisefoto ohne das Motiv: häufige, seltene Motive
FALSCH_ALLTAG = .002  # dasselbe auf COCO
VERWANDT, MIN_VERWANDT = .02, 100  # je anderem COCO-Motiv (Hunde im Katzen-Album) höchstens dieser Anteil seiner Fotos
VERWANDTE_LABELS = {"pferd": "cow"}  # kein Album, aber leicht zu verwechseln: COCO-Bilder, auf denen Apple das mindestens zur Hälfte sieht
KLAR, MIN_ALBUM = .6, 10  # so viele Reisefotos im Album zeigen das Motiv klar, wenn überhaupt so viele darin sind
STOERER_VERLUST = .02  # gute Reisefotos, die als Störer gelten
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

    def eins(self, y, klar, zutat, dazu, unklar=(), c1=.15):
        """Lernt aus den Fotos `klar` und mit kleinem Gewicht aus `unklar`; dazu: weitere Spalten (n × k). Rückgabe: gewählte Labels, Gewichte (Labels, dann dazu), Achse."""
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
        if len(unklar):
            xs, ys, gs = np.concatenate([xs, x[unklar]]), np.concatenate([ys, np.zeros(len(unklar), int)]), np.concatenate([gs, UNKLAR * g[unklar]])
        w, _ = logit(xs, ys, gs, c1, l1=True)
        s = np.flatnonzero(np.abs(w[:len(self.kandidaten)]) > 1e-6)
        spalten = [*s, *range(len(self.kandidaten), x.shape[1])]
        w, b = logit(xs[:, spalten], ys, gs, 1.)
        return self.kandidaten[s], w, b

    def wert(self, modell, dazu, wo):
        s, w, b = modell
        return np.concatenate([self.m[np.ix_(wo, s)], dazu[wo]], 1) @ w + b

    def kreuz(self, y, klar, zutat, dazu, unklar=()):
        """Überkreuz-Punkte der Fotos `klar` und `unklar`; das Modell einer Falte hat ihre Konten nie gesehen, auch der Lehrer nicht."""
        p, unklar = np.full(len(y), np.nan), np.asarray(unklar, int)
        for f in range(FALTEN):
            aus = np.concatenate([m[self.falte[m] == f] for m in (klar, unklar)])
            if len(aus):
                p[aus] = self.wert(self.eins(y, klar[self.falte[klar] != f], zutat, dazu, unklar[self.falte[unklar] != f]), dazu, aus)
        return p


def schwelle(p_nein, anteil):
    """Kleinste Schwelle, über der höchstens dieser Anteil der falschen Fotos liegt."""
    n = np.sort(p_nein)[::-1]
    return float(n[min(int(anteil * len(n)), len(n) - 1)])


def grenze(d, t, p, reise):
    """Schwelle eines Albums aus den Überkreuz-Punkten p: die kleinste, die alle vier Grenzen einhält (PLAN.md, „Lernen“)."""
    w, coco = ist(d, t), d.quelle == "coco"
    s = schwelle(p[reise & (w == 0)], FALSCH_REISE[t in SELTEN])
    if (coco & (w != -1)).any():
        s = max(s, schwelle(p[coco & (w == 0)], FALSCH_ALLTAG))
        for anderes in MOTIVE:
            m = coco & (w == 0) & (ist(d, anderes) == 1)
            if anderes != t and m.sum() >= MIN_VERWANDT:
                s = max(s, schwelle(p[m], VERWANDT))
        if t in VERWANDTE_LABELS:
            m = coco & (w == 0) & (d.label([VERWANDTE_LABELS[t]]) >= .5)
            if m.any():
                s = max(s, schwelle(p[m], VERWANDT))
    r = np.flatnonzero(reise & (p > s))
    r = r[np.argsort(-p[r])]
    klar = np.cumsum(w[r] == 1) / np.arange(1, len(r) + 1)
    gut = np.flatnonzero(klar >= KLAR)
    behalten = max(gut[-1] + 1 if len(gut) else 0, MIN_ALBUM - 1)  # nirgends klar genug: weniger als zehn Reisefotos im Album
    return float(p[r[behalten]]) if behalten < len(r) else s


def album(auftrag):
    lerner, (t, zutat, fertig) = album.lerner, auftrag
    d, w = lerner.d, ist(lerner.d, t)
    y, klar = (w == 1).astype(int), np.flatnonzero(w != -1)
    coco = d.quelle == "coco"
    unklar = np.flatnonzero((w == -1) & (lerner.reise | (coco & (coco & (w != -1)).any())))
    dazu = mass(d.label(LABELS[t]))[:, None].astype("f4") * 3
    p = lerner.kreuz(y, klar, zutat, dazu, unklar)
    r, c = klar[lerner.reise[klar]], klar[coco[klar]]
    s = grenze(d, t, p, lerner.reise)
    heute = d.label(LABELS[t]) >= .8

    def zahlen(drin):
        im = lerner.reise & drin
        verwandt = {a: float(drin[m].mean()) for a in MOTIVE if a != t and (m := coco & (w == 0) & (ist(d, a) == 1)).sum() >= MIN_VERWANDT} if len(c) else {}
        return {"gefunden": float(drin[r][y[r] == 1].mean()), "ja_unklar_nein": [int((im & (w == k)).sum()) for k in (1, -1, 0)], "falsch_je_1000": float(1000 * drin[r][y[r] == 0].mean()),
                "alltag_gefunden": float(drin[c][y[c] == 1].mean()) if len(c) else None, "alltag_falsch_je_1000": float(1000 * drin[c][y[c] == 0].mean()) if len(c) else None,
                "verwandt": max(verwandt.items(), key=lambda v: v[1]) if verwandt else None}
    aus = {"motiv": t, "zutat": zutat, "ja": int(y[r].sum()), "guete": float(average_precision_score(y[r], p[r])) if y[r].any() else None,
           "schwelle": s, "neu": zahlen(np.nan_to_num(p, nan=-99.) > s), "heute": zahlen(heute)}
    if fertig:
        k, g, b = lerner.eins(y, klar, zutat, dazu, unklar)
        aus["regel"] = {"album": KATEGORIE[t], "achse": b, "gewichte": {d.namen[n]: float(v) for n, v in zip(k, g)}, "hoechstes_von": [n for n in LABELS[t] if n in d.namen],
                        "hoechstes_gewicht": float(3 * g[-1]), "schwelle": s}
    return aus


def stoerer(lerner):
    """Eine Regel für alles, was wegen seines Textes fotografiert wurde: gespeicherte Labels, Apples „utility“ und Ästhetik-Wert."""
    d, y = lerner.d, (lerner.d.stoerer == 1).astype(int)
    klar = np.flatnonzero((d.stoerer != -1) & np.isin(d.quelle, ["reise", "stoerer"]))
    dazu = np.stack([2 * d.utility, 3 * d.aesthetik], 1).astype("f4")
    # Je Quelle nach der Zahl ihrer Fotos, darin Störer und gute Fotos gleich viel, unter den Störern jede Art nach der Wurzel ihrer Zahl: Sonst entscheiden die Schilder.
    arten = d.wahr[klar, len(THEMEN):len(THEMEN) + len(STOERER)] == 1
    art = np.where(arten.any(1), arten.argmax(1), -1)
    gewicht = np.zeros(len(klar))
    for q in ("reise", "stoerer"):
        m = d.quelle[klar] == q
        gewicht[m & (art == -1)] = m.sum() / 2 / (m & (art == -1)).sum()
        zahl = {a: (m & (art == a)).sum() for a in np.unique(art[m]) if a >= 0}
        for a, n in zahl.items():
            gewicht[m & (art == a)] = m.sum() / 2 * n ** .5 / sum(v ** .5 for v in zahl.values()) / n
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
    s = schwelle(p[r & ~yk], STOERER_VERLUST)

    def zahlen(drin):
        return {n: {"gute_verloren": float(drin[m & ~yk].mean()), "erkannt": {a: [int((drin & m & (art == k)).sum()), int((m & (art == k)).sum())] for k, a in enumerate(STOERER)}}
                for n, m in (("reise", r), ("sammlung", ~r))}
    return {"heute": zahlen(heute), "neu": zahlen(p > s)}, {
        "achse": b, "gewichte": {d.namen[lerner.kandidaten[k]]: float(v) for k, v in zip(sp[:-2], w)}, "utility": float(2 * w[-2]), "aesthetik": float(3 * w[-1]), "schwelle": s}


def main():
    warnings.filterwarnings("ignore")
    start, ziel = time.time(), Path(sys.argv[3])
    ziel.mkdir(parents=True, exist_ok=True)
    d = lade(sys.argv[1], None if sys.argv[2] == "-" else sys.argv[2], pruefteil=False)
    d = d.auswahl(~np.isin(d.id, [z["id"] for z in tsv(HIER / "ausschluss.tsv")]))  # dieselben Fotografen wie im Prüfteil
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
        beste = next(z for z in zutaten if guete[z] >= max(guete.values()) - VORSPRUNG)  # die einfachste, die fast so gut ist wie die beste
        print("Zutaten (Open Images, Lehrer) und mittlere Güte:", {str(z): round(100 * v, 2) for z, v in guete.items()}, "→", beste, flush=True)
        fertig = [a for a in alle if a["zutat"] == beste] if len(zutaten) == 1 else pool.map(album, [(t, beste, True) for t in MOTIVE], chunksize=1)
    bericht_s, regel_s = stoerer(lerner)
    regel = {"fassung": "a183-2", "vision": "ClassifyImageRequest revision2", "zutat": beste, "alben": {a["motiv"]: a.pop("regel") for a in fertig}, "stoerer": regel_s}
    (ziel / "regel.json").write_text(json.dumps(regel, indent=1, ensure_ascii=False) + "\n")
    (ziel / "lernen.json").write_text(json.dumps({"guete": {str(k): v for k, v in guete.items()}, "alben": fertig, "stoerer": bericht_s, "alle_zutaten": alle}, indent=1, default=str) + "\n")
    z = lambda v, f=100: "  –" if v is None else f"{f * v:5.1f}" if f == 1 else f"{f * v:3.0f}"

    def kurz(k):
        fremd = f"{k['verwandt'][0]} {z(k['verwandt'][1])}" if k["verwandt"] else ""
        return f"{z(k['gefunden'])}  {'/'.join(map(str, k['ja_unklar_nein'])):11} {z(k['falsch_je_1000'], 1)} | {z(k['alltag_gefunden'])} {z(k['alltag_falsch_je_1000'], 1)} {fremd:12}"
    print("Überkreuz: gefunden von 100, im Album ja/unklar/nein, falsch je 1.000 | Alltag gefunden, falsch je 1.000, am meisten Fotos (von 100) aus einem fremden Motiv")
    for a in fertig:
        print(f"{a['motiv']:9}{a['ja']:4} ja, {len(regel['alben'][a['motiv']]['gewichte']):2} Labels || heute {kurz(a['heute'])} || neu {kurz(a['neu'])}")
    for n, b in bericht_s.items():
        print("Störer", n, {q: (f"gute verloren {1000 * v['gute_verloren']:.0f} je 1.000", " ".join(f"{a} {x}/{y}" for a, (x, y) in v["erkannt"].items())) for q, v in b.items()})
    print(round(time.time() - start), "s")


if __name__ == "__main__":
    main()
