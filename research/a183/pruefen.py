#!/usr/bin/env python3
"""A183, Schritt 3: die eingefrorene Regel genau einmal auf dem frischen Prüfteil messen (PLAN.md) und mit der App von heute vergleichen.

Aufruf: python3 pruefen.py <regel.json> <Apple-Werte A183> <Ausgabe.json> --pruefteil
        python3 pruefen.py <regel.json> <Apple-Werte A139> <Ausgabe.json> --probe <probe.json>   (Generalprobe mit A139-Konten, die lernen.py --probe nicht sah)
"""
import json, sys
from pathlib import Path

import numpy as np

from albumregel import punkte
from daten import DOKUMENT_LABELS, LABELS, MOTIVE, STOERER, ist, lade

ZIEHUNGEN = 10_000
RAND = .005  # 99-%-Intervalle, weil 20 Alben nebeneinander stehen
MIN_JA = 40  # so viele richtige Reisefotos braucht ein Album für ein Urteil aus dem Reise-Satz, sonst zählt der Satz seltener Motive ...
MIN_SELTEN = 30  # ... und der braucht mindestens so viele
GEWINN, FALSCH_JE_1000, RICHTIG = .10, 5., .85  # Bedingungen für „umstellen“


def ziehungen(gruppe, seed):
    """Gewichte je Foto und Ziehung (10.000 × n), ganze Konten mit Zurücklegen."""
    g, nr = np.unique(gruppe, return_inverse=True)
    z = np.random.default_rng(seed).multinomial(len(g), np.full(len(g), 1 / len(g)), ZIEHUNGEN).astype(np.float32)
    return z[:, nr]


def intervall(x):
    x = x[np.isfinite(x)]
    return [round(float(v), 4) for v in np.quantile(x, [RAND, 1 - RAND])] if len(x) else None


def anteil(drin, menge, z):
    """Anteil von `drin` in `menge` mit Intervall."""
    if not menge.any():
        return None
    with np.errstate(invalid="ignore", divide="ignore"):
        q = (z @ (drin & menge).astype(np.float32)) / (z @ menge.astype(np.float32))
    return {"wert": round(float(drin[menge].mean()), 4), "von": int(menge.sum()), "zahl": int((drin & menge).sum()), "intervall": intervall(q)}


def unterschied(neu, alt, menge, z):
    with np.errstate(invalid="ignore", divide="ignore"):
        q = (z @ ((neu.astype(np.float32) - alt.astype(np.float32)) * menge)) / (z @ menge.astype(np.float32))
    return {"wert": round(float(neu[menge].mean() - alt[menge].mean()), 4), "intervall": intervall(q)}


def vergleich(drin, y, z):
    """Gefunden, falsche Fotos und Reinheit einer Regel; unklare Fotos (y = -1) zählen weder richtig noch falsch, ihre Zahl steht dabei."""
    ja, nein = y == 1, y == 0
    return {"gefunden": anteil(drin, ja, z), "falsch": anteil(drin, nein, z), "richtig_im_album": anteil(ja, drin & (y != -1), z), "unklar_im_album": int((drin & (y == -1)).sum())}


def urteil(reise, selten):
    """„umstellen“ nur, wenn mehr gefunden wird und falsche Fotos selten bleiben; sonst „bleibt wie heute“ mit dem Grund."""
    satz = reise if reise["ja"] >= MIN_JA else selten if selten and selten["ja"] >= MIN_SELTEN else None
    if satz is None:
        return "bleibt wie heute", "zu wenige Fotos für ein Urteil"
    neu, heute = reise["fest"], reise["heute"]
    if satz["gewinn"]["wert"] < GEWINN or satz["gewinn"]["intervall"][0] <= 0:
        return "bleibt wie heute", "findet nicht sicher mehr"
    if 1000 * neu["falsch"]["wert"] > FALSCH_JE_1000:
        return "bleibt wie heute", "zu viele falsche Fotos"
    if reise["ja"] >= MIN_JA:
        rein, vorher = neu["richtig_im_album"]["wert"], (heute["richtig_im_album"] or {"wert": 1})["wert"]
        if rein < min(RICHTIG, vorher):
            return "bleibt wie heute", "zu wenige richtige im Album"
    return "umstellen", "Reise-Satz" if satz is reise else "Satz seltener Motive"


def urteil_stoerer(b):
    """umstellen, wenn sicher weniger gute Reisefotos verloren gehen und nicht weniger Störer erkannt werden als heute (5 Punkte Spielraum)."""
    weniger, mehr = b["weniger_gute_verloren"], b["mehr_erkannt"]
    return "umstellen" if weniger["intervall"][0] > 0 and mehr["wert"] >= -.05 else "bleibt wie heute"


def main():
    regel, probe = json.loads(Path(sys.argv[1]).read_text()), "--probe" in sys.argv
    if not probe and "--pruefteil" not in sys.argv:
        raise SystemExit("Der Prüfteil wird genau einmal gerechnet: --pruefteil")
    if probe:
        d = lade(sys.argv[2], None, pruefteil=False)
        d = d.auswahl(np.isin(d.id, json.loads(Path(sys.argv[sys.argv.index("--probe") + 1]).read_text())))
    else:
        d = lade(None, sys.argv[2], pruefteil=True)
    if not d.beschriftet.all():
        raise SystemExit("Prüffotos ohne Beschriftung")
    r, s = d.quelle == "reise", d.quelle == "oi"
    saetze = {"reise": (d.auswahl(r), ziehungen(d.gruppe[r], 1))}
    if s.any():
        saetze["selten"] = (d.auswahl(s), ziehungen(d.gruppe[s], 2))
    bericht = {"probe": probe, "fotos": {n: len(x) for n, (x, _) in saetze.items()}, "konten": len(np.unique(d.gruppe[r])), "alben": {}}
    werte = {}
    for t in MOTIVE:
        a, teile = regel["alben"][t], {}
        for name, (x, z) in saetze.items():
            y, p, heute = ist(x, t), punkte(a, x), x.label(LABELS[t]) >= .8
            teile[name] = {"ja": int((y == 1).sum()), "heute": vergleich(heute, y, z)}
            for stufe, grenze in a["schwelle"].items():
                teile[name][stufe] = vergleich(p > grenze, y, z)
            if (y == 1).any():
                teile[name]["gewinn"] = unterschied(p > a["schwelle"]["fest"], heute, y == 1, z)
            werte[f"{name}_{t}_punkte"], werte[f"{name}_{t}_heute"] = p.astype("f4"), heute
        teile["urteil"], teile["grund"] = urteil(teile["reise"], teile.get("selten"))
        bericht["alben"][t] = teile
    x, z = saetze["reise"]
    p, heute = punkte(regel["stoerer"], x), x.utility | (x.label(DOKUMENT_LABELS) >= .5)
    bericht["stoerer"] = {"heute": vergleich(heute, x.stoerer, z)} | {n: vergleich(p > g, x.stoerer, z) for n, g in regel["stoerer"]["schwelle"].items()}
    fest = p > regel["stoerer"]["schwelle"]["fest"]
    bericht["stoerer"]["mehr_erkannt"] = unterschied(fest, heute, x.stoerer == 1, z)
    bericht["stoerer"]["weniger_gute_verloren"] = unterschied(heute, fest, x.stoerer == 0, z)
    bericht["stoerer"]["urteil"] = urteil_stoerer(bericht["stoerer"])
    werte |= {"reise_stoerer_punkte": p.astype("f4"), "reise_stoerer_heute": heute} | {f"{n}_id": x.id for n, (x, _) in saetze.items()}
    Path(sys.argv[3]).write_text(json.dumps(bericht, indent=1, ensure_ascii=False) + "\n")
    np.savez_compressed(Path(sys.argv[3]).with_suffix(".npz"), **werte)
    q = lambda v: f"{100 * v['wert']:3.0f}" if v else "  –"
    print("Satz, ja | heute: gefunden, richtig, falsche | fest: ... | locker: ...")
    for t, a in bericht["alben"].items():
        for name in saetze:
            k = a[name]
            print(f"{t:9}{name:7}{k['ja']:4} | " + " | ".join(f"{q(k[n]['gefunden'])} {q(k[n]['richtig_im_album'])} {k[n]['falsch']['zahl']:3}" for n in ("heute", "fest", "locker")),
                  f"| Gewinn {100 * k['gewinn']['wert']:3.0f} {[round(100 * v) for v in k['gewinn']['intervall']]}" if "gewinn" in k and k["gewinn"]["intervall"] else "")
        print(f"{'':9}→ {a['urteil']} ({a['grund']})")
    b = bericht["stoerer"]
    print("Störer", {n: (q(b[n]["gefunden"]), "gute verloren", round(100 * b[n]["falsch"]["wert"], 1)) for n in ("heute", "fest", "locker")}, b["mehr_erkannt"], b["weniger_gute_verloren"], "→", b["urteil"])


if __name__ == "__main__":
    main()
