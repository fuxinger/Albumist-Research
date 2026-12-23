#!/usr/bin/env python3
"""A183, Schritt 3: die eingefrorene Regel genau einmal auf dem frischen Prüfteil messen (PLAN.md) und mit der App von heute vergleichen.

Bei den elf seltenen Motiven zählen die gefundenen Fotos aus beiden Sätzen zusammen, die falschen zuerst auf den Reisefotos.
Bricht ab, wenn das Ergebnis schon existiert oder mehr als 1 % der Prüffotos keinen Apple-Wert haben.

Aufruf: python3 pruefen.py <regel.json> <Apple-Werte A183> <Ausgabe.json> --pruefteil
        python3 pruefen.py <regel.json> <Apple-Werte A139> <Ausgabe.json> --probe <probe.json>   (Generalprobe mit A139-Konten, die lernen.py --probe nicht sah)
"""
import hashlib, json, sys
from pathlib import Path

import numpy as np

from albumregel import punkte
from daten import DOKUMENT_LABELS, HIER, LABELS, MOTIVE, SELTEN, STOERER, THEMEN, ist, lade, tsv

ZIEHUNGEN = 10_000
RAND = .005  # 99-%-Intervalle, weil 20 Alben nebeneinander stehen
# Bedingungen für „umstellen“ (PLAN.md, „Prüfen“)
GEWINN = .10
FALSCH_JE_1000 = {False: 4., True: 2.5}  # auf den Reisefotos: häufige, seltene Motive; 2,5 je 1.000 reichen der App für ein Album
RICHTIG, KLAR = .85, .50  # Anteil richtiger an den eindeutigen, klar richtiger an allen Fotos im Album; es reicht auch, so gut zu sein wie heute ...
MIN_ALBUM = 20  # ... wenn das Album von heute mindestens so viele Fotos hat; KLAR gilt ab so vielen Fotos im neuen Album
FALSCH_SELTEN, JE_MOTIV = .02, 3  # im Satz seltener Motive: Anteil falscher, und Fotos je anderem seltenen Motiv (rund 50 je Motiv: Hunde bei „Katzen“)
DOKUMENTE, DOKUMENTE_WENIGER = ("beleg", "ticket", "karte", "dokument"), 2  # so viele Dokumente darf die Störer-Regel weniger erkennen als heute
MIN_WERTE = .99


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
    """Gefunden, falsche Fotos und Reinheit einer Regel. Unklare Fotos (y = -1) zählen nicht als falsch, aber auch nicht als klar richtig."""
    ja, nein = y == 1, y == 0
    return {"gefunden": anteil(drin, ja, z), "falsch": anteil(drin, nein, z), "richtig_im_album": anteil(ja, drin & (y != -1), z), "klar_im_album": anteil(ja, drin, z),
            "ja_unklar_nein": [int((drin & (y == k)).sum()) for k in (1, -1, 0)]}


def urteil(selten, gewinn, reise, satz=None):
    """„umstellen“ oder „bleibt wie heute“ und alle Gründe. reise, satz: {"heute": vergleich, "neu": vergleich} auf Reisefotos und dem Satz seltener Motive;
    satz["fremd"] zählt die Fotos im neuen Album, die ein anderes seltenes Motiv zeigen und dieses nicht."""
    neu, heute, dagegen = reise["neu"], reise["heute"], []
    wert = lambda v: v["wert"] if v else 1.

    def grund(name, mindestens):
        """So gut wie verlangt, oder so gut wie heute, wenn das Album von heute groß genug zum Vergleichen ist."""
        gross = heute[name] and heute[name]["von"] >= MIN_ALBUM
        return min(mindestens, heute[name]["wert"]) if gross else mindestens
    if gewinn is None or gewinn["wert"] < GEWINN or gewinn["intervall"][0] <= 0:
        dagegen.append("findet nicht sicher mehr")
    if 1000 * wert(neu["falsch"]) > FALSCH_JE_1000[selten]:
        dagegen.append("zu viele falsche Fotos")
    ja, unklar, nein = neu["ja_unklar_nein"]
    if selten:
        if nein and nein >= ja:
            dagegen.append("nicht mehr richtige als falsche Fotos")
        if satz is None or wert(satz["neu"]["falsch"]) > FALSCH_SELTEN or max(satz["fremd"].values(), default=0) > JE_MOTIV:
            dagegen.append("fremde Motive im Album")
    elif wert(neu["richtig_im_album"]) < grund("richtig_im_album", RICHTIG):
        dagegen.append("zu wenige richtige im Album")
    if ja + unklar + nein >= MIN_ALBUM and wert(neu["klar_im_album"]) < grund("klar_im_album", KLAR):
        dagegen.append("Motiv oft nur klein oder im Hintergrund")
    return ("bleibt wie heute" if dagegen else "umstellen"), dagegen


def urteil_stoerer(weniger_gute_verloren, dokumente_heute, dokumente_neu, mehr_erkannt):
    """umstellen, wenn sicher weniger gute Reisefotos verloren gehen, Dokumente höchstens zwei weniger und alle Störer zusammen nicht seltener erkannt werden."""
    dagegen = []
    if weniger_gute_verloren["intervall"][0] <= 0:
        dagegen.append("verliert nicht sicher weniger gute Fotos")
    if dokumente_neu < dokumente_heute - DOKUMENTE_WENIGER:
        dagegen.append("erkennt weniger Dokumente")
    if mehr_erkannt["wert"] < 0:
        dagegen.append("erkennt weniger Störer")
    return ("bleibt wie heute" if dagegen else "umstellen"), dagegen


def pruefsumme(pfad):
    return hashlib.sha256(Path(pfad).read_bytes()).hexdigest()


def main():
    ziel = Path(sys.argv[3])
    regel, probe = json.loads(Path(sys.argv[1]).read_text()), "--probe" in sys.argv
    if not probe and "--pruefteil" not in sys.argv:
        raise SystemExit("Der Prüfteil wird genau einmal gerechnet: --pruefteil")
    if not probe and ziel.exists():
        raise SystemExit(f"{ziel} gibt es schon: Der Prüfteil wird genau einmal gerechnet")
    if probe:
        d = lade(sys.argv[2], None, pruefteil=False)
        soll = json.loads(Path(sys.argv[sys.argv.index("--probe") + 1]).read_text())
        d = d.auswahl(np.isin(d.id, soll))
    else:
        d = lade(None, sys.argv[2], pruefteil=True)
        soll = [z["id"] for z in tsv(HIER / "bilder.tsv") if z["teil"] == "pruef"]
    print(f"Prüffotos mit Apple-Wert: {len(d)} von {len(soll)}")
    if len(d) < MIN_WERTE * len(soll):
        raise SystemExit("zu viele Prüffotos ohne Apple-Wert: nichts gerechnet")
    if not d.beschriftet.all():
        raise SystemExit("Prüffotos ohne Beschriftung")
    r, s = d.quelle == "reise", d.quelle == "oi"
    saetze = {"reise": (d.auswahl(r), ziehungen(d.gruppe[r], 1))}
    if s.any():
        saetze["selten"] = (d.auswahl(s), ziehungen(d.gruppe[s], 2))
    bericht = {"probe": probe, "regel": pruefsumme(sys.argv[1]), "apple": pruefsumme(Path(sys.argv[2]) / "werte.jsonl"), "fotos": {n: len(x) for n, (x, _) in saetze.items()} | {"soll": len(soll)},
               "konten": len(np.unique(d.gruppe[r])), "alben": {}}
    werte = {}
    for t in MOTIVE:
        a, teile, alle = regel["alben"][t], {}, []
        for name, (x, z) in saetze.items():
            y, p, heute = ist(x, t), punkte(a, x), x.label(LABELS[t]) >= .8
            neu = p > a["schwelle"]
            teile[name] = {"ja": int((y == 1).sum()), "heute": vergleich(heute, y, z), "neu": vergleich(neu, y, z)}
            teile[name]["fremd"] = {a: int((neu & (y == 0) & (ist(x, a) == 1)).sum()) for a in SELTEN if a != t}
            if name == "reise" or t in SELTEN:
                alle.append((neu, heute, y == 1, z))
            werte[f"{name}_{t}_punkte"], werte[f"{name}_{t}_heute"] = p.astype("f4"), heute
        neu, heute, ja = (np.concatenate([v[k] for v in alle]) for k in range(3))
        teile["ja"] = int(ja.sum())
        teile["gewinn"] = unterschied(neu, heute, ja, np.concatenate([v[3] for v in alle], 1)) if ja.any() else None
        teile["urteil"], teile["dagegen"] = urteil(t in SELTEN, teile["gewinn"], teile["reise"], teile.get("selten"))
        bericht["alben"][t] = teile
    x, z = saetze["reise"]
    p, heute = punkte(regel["stoerer"], x), x.utility | (x.label(DOKUMENT_LABELS) >= .5)
    neu = p > regel["stoerer"]["schwelle"]
    art = {a: x.wahr[:, len(THEMEN) + k] == 1 for k, a in enumerate(STOERER)}
    dokument = np.any([art[a] for a in DOKUMENTE], 0)
    b = {"heute": vergleich(heute, x.stoerer, z), "neu": vergleich(neu, x.stoerer, z), "arten": {a: [int((heute & m).sum()), int((neu & m).sum()), int(m.sum())] for a, m in art.items()},
         "mehr_erkannt": unterschied(neu, heute, x.stoerer == 1, z), "weniger_gute_verloren": unterschied(heute, neu, x.stoerer == 0, z)}
    b["urteil"], b["dagegen"] = urteil_stoerer(b["weniger_gute_verloren"], int((heute & dokument).sum()), int((neu & dokument).sum()), b["mehr_erkannt"])
    bericht["stoerer"] = b
    werte |= {"reise_stoerer_punkte": p.astype("f4"), "reise_stoerer_heute": heute} | {f"{n}_id": x.id for n, (x, _) in saetze.items()}
    ziel.write_text(json.dumps(bericht, indent=1, ensure_ascii=False) + "\n")
    np.savez_compressed(ziel.with_suffix(".npz"), **werte)
    q = lambda v: f"{100 * v['wert']:3.0f}" if v else "  –"
    print("Satz, richtige Fotos | heute, neu: gefunden von 100, im Album ja/unklar/nein")
    for t, a in bericht["alben"].items():
        for name in saetze:
            print(f"{t:9}{name:7}{a[name]['ja']:4} | " + " | ".join(f"{q(a[name][n]['gefunden'])}  {'/'.join(map(str, a[name][n]['ja_unklar_nein'])):11}" for n in ("heute", "neu")))
        g = a["gewinn"]
        if "selten" in a and t in SELTEN and any(a["selten"]["fremd"].values()):
            print(f"{'':9}fremde Motive im Satz seltener Motive:", {k: v for k, v in a["selten"]["fremd"].items() if v})
        print(f"{'':9}→ {a['urteil']}", f"(+{100 * g['wert']:.0f}, sicher {100 * g['intervall'][0]:.0f} bis {100 * g['intervall'][1]:.0f}, {a['ja']} Fotos)" if g else "", "; ".join(a["dagegen"]))
    print("Störer heute/neu/alle", b["arten"], "gute verloren je 1.000", [round(1000 * b[n]["falsch"]["wert"]) for n in ("heute", "neu")], b["weniger_gute_verloren"], "→", b["urteil"], "; ".join(b["dagegen"]))


if __name__ == "__main__":
    main()
