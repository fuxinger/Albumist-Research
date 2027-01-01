"""Auswertung bleibt getrennt von der Anwendung."""

import argparse
from pathlib import Path
import torch
from lernen import netz, kandidat, prognosen
from messen import pruefe, lade, schreibe, digest, METRIK


def sicher(d, conf):
    # Empirische Trefferanteile im Validierungsfach, keine Einzelfallgarantie.
    for i, minimum in enumerate((0.9, 0.7, 0.75, 0.7, 0.7, 0.65, 0.7)):
        if i == 2 and d["form"] not in ("sattel", "walm"):
            continue
        if i == 3 and d["form"] == "flach":
            continue
        v = conf.get(METRIK[i])
        if not v or v["n"] < 30 or v["rate"] < minimum:
            return False
    return True


def lesen(ordner, modell, ziel, pruefen=False, bericht=None):
    root = Path(ordner)
    m = lade(root / "index.json")
    fp = digest(root / "index.json")
    modus = "test" if pruefen else "lesen"
    pruefe(root, m, [modus])
    rows = [r for r in m["rows"] if r["split"] == modus]
    if not rows:
        raise ValueError("Keine passenden Häuser")
    ck = torch.load(modell, weights_only=True, map_location="cpu")
    sha = digest(modell)
    if ck["pixel"] != m["pixel"] or (pruefen and ck["index"] != fp):
        raise ValueError("Andere Bildstufe oder Prüfung")
    cal = ck["kalibrierung"]
    b = lade(bericht) if bericht and not pruefen else {}
    ok = pruefen or (
        m["pixel"] == 0.42
        and b.get("freigabe") is True
        and b.get("modell") == sha
        and b.get("index") == ck["index"]
    )
    out = {}
    for r in rows:
        grund = r.get("bildfehler") or (
            "kein bestandener Test" if not ok else "Kalibrierung fehlt"
        )
        out[r["id"]] = dict(
            id=r["id"],
            quelle=r["quelle"],
            datum=r["datum"],
            dach=r["alt"],
            neu=False,
            grund=grund,
            vertrauen={},
        )
    if ok and cal:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        net = netz()
        net.load_state_dict(ck["netz"])
        net.to(device)
        for r, y in prognosen(
            root, [r for r in rows if "bildfehler" not in r], net, device, 64
        ):
            o = out[r["id"]]
            try:
                d, k = kandidat(r, y)
            except ValueError as e:
                o["grund"] = str(e)
                continue
            conf = cal.get(k, {})
            o.update(vertrauen=conf, fach=k)
            if sicher(d, conf):
                o.update(neu=True, dach=d, grund="Validierung bestanden")
            else:
                o["grund"] = "zu wenig Belege oder zu unsicher"
    result = dict(
        version=1,
        index=fp,
        modell=sha,
        modus=modus,
        kalibriert=bool(cal),
        rows=list(out.values()),
    )
    schreibe(ziel, result)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ordner")
    p.add_argument("modell")
    p.add_argument("ziel")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--pruefen", action="store_true")
    g.add_argument("--bericht")
    a = p.parse_args()
    d = lesen(a.ordner, a.modell, a.ziel, a.pruefen, a.bericht)
    print(sum(r["neu"] for r in d["rows"]), "von", len(d["rows"]), "neu")
