"""Messwerte reproduzieren. Dateien lokal unter ihrer ID, keine Downloads."""

import argparse, hashlib, json
from pathlib import Path
import numpy as np
from film_pruefen import ROOT, analyse, info, frames


def filme(root, blind):
    for item in json.loads((ROOT / "quellen.json").read_text()):
        if item["gruppe"] == "Blindprobe 2":
            continue
        if (item["gruppe"] == "Prüfung") != blind:
            continue
        p = Path(root) / item["id"]
        with p.open("rb") as f:
            h = hashlib.sha256()
            for block in iter(lambda: f.read(1048576), b""):
                h.update(block)
        if h.hexdigest() != item["sha256"]:
            raise ValueError("Prüfsumme " + item["id"])
        yield p, item


def rechnen(root):
    rows = []
    for p, item in filme(root, False):
        ts, fps, sz = info(p)
        for nr, (i, j) in item["schnitte"].items():
            if j > len(ts):
                raise ValueError(nr)
            # Exakter Index trotz gerundeter Containerzeit.
            start = max(0, float(ts[i]) - 0.0001)
            a = analyse(frames(p, sz, start, j - i), ts[i:j] - ts[i], fps)
            if a["maxima"]["doppel"] is None and a["maxima"]["takt"] is not None:
                a["maxima"]["doppel"] = 0.0
            rows.append(
                dict(
                    nr=int(nr),
                    gruppe=item["gruppe"],
                    quelle=item["id"],
                    dauer_s=a["dauer_s"],
                    maxima=a["maxima"],
                )
            )
            print(nr, end=" ", flush=True)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ordner")
    parser.add_argument("ziel", type=Path)
    args = parser.parse_args()
    args.ziel.write_text(
        json.dumps(rechnen(args.ordner), indent=2, ensure_ascii=False, allow_nan=False)
        + "\n",
        encoding="utf-8",
    )
