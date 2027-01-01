"""Kleines Netz ohne Fremdgewichte. Kalibrierung nur auf Validierungsorten."""

import argparse, math, time
from pathlib import Path
from collections import defaultdict
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from messen import pruefe, FORMEN, METRIK, lade, digest, dach, vergleich


def netz():
    layers = []
    n = 6
    for c in (24, 48, 80, 96):
        layers.extend([nn.Conv2d(n, c, 3, 2, 1), nn.GroupNorm(8, c), nn.SiLU()])
        n = c
    return nn.Sequential(
        *layers, nn.Flatten(), nn.Linear(n * 4 * 4, 128), nn.SiLU(), nn.Linear(128, 11)
    )


def eingabe(root, r):
    with np.load(root / f"{r['nr']}.npz") as a:
        b = a["bild"].astype("float32").transpose(2, 0, 1) / 255
    return np.concatenate([b, np.full_like(b[:1], r["breite_m"] / 40)])


def label(r):
    d = r["ref"]
    i = FORMEN.index(d["form"])
    a = math.radians((d.get("achse") or 0) * (1 if i == 3 else 2))
    return [
        i,
        math.cos(a),
        math.sin(a),
        d["traufe"] / 10,
        (d.get("hub") or 0) / 4,
        d["neigung"] / 45,
        int(r["fein"] and i != 5),
    ]


def verlust(y, t):
    f = t[:, 0].long()
    achse = ((f > 0) & (f < 5)).float()
    az = (1 - (F.normalize(y[:, 6:8], dim=1) * t[:, 1:3]).sum(1)) * achse
    z = (
        F.smooth_l1_loss(
            F.softplus(y[:, 8:]), t[:, 3:6], reduction="none", beta=0.1
        ).sum(1)
        * t[:, 6]
    )
    return F.cross_entropy(y[:, :6], f) + (az + z).mean()


def kandidat(r, y):
    prob = np.exp(y[:6] - y[:6].max())
    prob /= prob.sum()
    i = int(prob.argmax())
    if i == 5:
        raise ValueError("Mischform")
    grad = math.degrees(math.atan2(y[7], y[6])) / (1 if i == 3 else 2)
    e, h, n = np.logaddexp(0, y[8:]) * [10, 4, 45]
    d = dach(np.array(r["polygon"]), FORMEN[i], grad if i else 0, e, h if i else 0)
    if (
        e < 1.5
        or e > 100
        or (i and d["neigung"] < 5)
        or d["neigung"] > 70
        or abs(d["neigung"] - n) > 8
    ):
        raise ValueError("Geometrie unsicher")
    return d, str(i) + "/" + str(int(prob[i] >= 0.8))


@torch.inference_mode()
def prognosen(root, rows, model, device, batch):
    model.eval()
    for j in range(0, len(rows), batch):
        part = rows[j : j + batch]
        x = np.stack([eingabe(root, r) for r in part])
        for r, y in zip(part, model(torch.from_numpy(x).to(device)).cpu().numpy()):
            yield r, y


def kalibriere(root, rows, model, device, batch, frist):
    gruppen = defaultdict(list)
    for r, y in prognosen(root, rows, model, device, batch):
        if time.monotonic() >= frist:
            return None
        try:
            d, k = kandidat(r, y)
        except ValueError:
            continue
        with np.load(root / f"{r['nr']}.npz") as a:
            s = vergleich(
                np.array(r["polygon"]), d, r["ref"], a["x"], a["y"], a["z"], r["fein"]
            )
        gruppen[k].append(s["werte"])
    out = {}
    for k, g in gruppen.items():
        conf = {}
        for i, name in enumerate(METRIK):
            v = [a[i] for a in g if a[i] is not None]
            if v:
                conf[name] = dict(n=len(v), rate=float(np.mean(v)))
        out[k] = conf
    return out


def lernen(ordner, pfad, epochen=12, batch=64, stunden=7.5, device=None):
    if not 0 < stunden <= 7.5 or not 1 <= batch <= 256 or epochen < 1:
        raise ValueError("Budget")
    start = time.monotonic()
    root = Path(ordner)
    path = Path(pfad)
    m = lade(root / "index.json")
    fp = digest(root / "index.json")
    pruefe(root, m, ["train", "val"])

    def teil(s):
        return [
            r
            for r in m["rows"]
            if r["split"] == s and "ref" in r and "bildfehler" not in r
        ]

    train, val = teil("train"), teil("val")
    if not train or not val:
        raise ValueError("Lern- oder Validierungsort fehlt")
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(43)
    model = netz().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=0.001)
    epoch = cursor = 0
    alt = 0.0
    if path.exists():
        ck = torch.load(path, map_location="cpu", weights_only=True)
        if (ck["index"], ck["batch"], ck["epochen"]) != (fp, batch, epochen):
            raise ValueError("Anderer Lauf")
        if ck["kalibrierung"] is not None:
            return ck
        model.load_state_dict(ck["netz"])
        opt.load_state_dict(ck["opt"])
        epoch, cursor, alt = ck["epoch"], ck["cursor"], ck["sekunden"]
    ende = start + stunden * 3600 - alt

    def save(cal=None):
        obj = dict(
            netz=model.state_dict(),
            opt=opt.state_dict(),
            epoch=epoch,
            cursor=cursor,
            batch=batch,
            epochen=epochen,
            sekunden=alt + time.monotonic() - start,
            index=fp,
            pixel=m["pixel"],
            kalibrierung=cal,
        )
        tmp = path.with_suffix(".tmp")
        torch.save(obj, tmp)
        tmp.replace(path)
        return obj

    while epoch < epochen:
        order = np.random.default_rng(430 + epoch).permutation(len(train))
        while cursor < len(order):
            if time.monotonic() >= ende:
                return save()
            part = [train[j] for j in order[cursor : cursor + batch]]
            x = np.stack([eingabe(root, r) for r in part])
            t = torch.tensor(
                [label(r) for r in part], device=device, dtype=torch.float32
            )
            opt.zero_grad(set_to_none=True)
            loss = verlust(model(torch.from_numpy(x).to(device)), t)
            if not torch.isfinite(loss):
                raise ValueError("Lernfehler")
            loss.backward()
            opt.step()
            cursor += len(part)
            if (cursor // batch) % 100 == 0:
                save()
        epoch += 1
        cursor = 0
        save()
        print("Epoche", epoch, flush=True)
    if time.monotonic() >= ende:
        return save()
    return save(kalibriere(root, val, model, device, batch, ende))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ordner")
    p.add_argument("modell")
    p.add_argument("--epochen", type=int, default=12)
    p.add_argument("--batch", type=int, default=64)
    p.add_argument("--stunden", type=float, default=7.5)
    a = p.parse_args()
    ck = lernen(a.ordner, a.modell, a.epochen, a.batch, a.stunden)
    print(
        "Sekunden",
        round(ck["sekunden"]),
        "Kalibrierung vollständig",
        ck["kalibrierung"] is not None,
    )
