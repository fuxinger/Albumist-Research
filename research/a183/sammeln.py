#!/usr/bin/env python3
"""A183: die Mac-Teile prüfen und zusammensetzen, danach Lernfotos aussortieren, die einem Prüffoto fast gleichen.

  python3 sammeln.py teile <Ordner mit a183-apple-0 …> <Anker-Ordner eines A139-Teils> <Ausgabeordner>
      gleiche Prüfsummen der Bildpunkte, alle Macs mit derselben Fassung, Anker-Bilder auf allen Macs und gegenüber A139 gleich;
      bricht ab, wenn ein Teil fehlt oder mehr als 1 % der Lern- oder der Prüffotos keinen Wert haben
  python3 sammeln.py nahe <Apple-Werte A139> <Ausgabeordner von „teile“> <nahe.json>
      Kennungen aller Lernfotos, deren Fingerabdruck höchstens 0,40 von einem Prüffoto entfernt ist (A180: „fast gleich“)
"""
import json, sys
from pathlib import Path

import numpy as np

from daten import A139, HIER, apple, tsv
import zusammen

NAHE = .40
MIN_WERTE = .99  # wie pruefen.py


def anker(ordner):
    kopf, ids, w = apple(ordner, sorted(z["id"] for z in tsv(A139 / "kurzbeweis.tsv")[:50]))
    return kopf, ids, w


def teile(ordner, alt, ziel):
    t = [p for p in sorted(Path(ordner).glob("a183-apple-*")) if p.name != "a183-apple-mac26"]
    soll = {f"a183-apple-{k}" for k in range(json.loads((HIER / "mac-auftrag.json").read_text())["teile"])}
    if {p.name for p in t} != soll:
        raise SystemExit(f"fehlende oder fremde Teile: {sorted(soll ^ {p.name for p in t})}")
    bilder = tsv(HIER / "bilder.tsv")
    zusammen.apple(t, Path(ziel), bilder)
    for name in ("lernen", "pruef"):
        ids = [z["id"] for z in bilder if z["teil"] == name]
        da = len(apple(ziel, ids)[1])
        print(f"{name}: {da} von {len(ids)} Fotos mit Wert")
        if da < MIN_WERTE * len(ids):
            raise SystemExit("zu viele Fotos ohne Apple-Wert: Teil noch einmal rechnen")
    (ka, ia, a), (kn, i_n, n) = anker(alt), anker(t[0] / "anker")
    gleich = {k: float(np.abs(a[k].astype(float) - n[k].astype(float)).max()) for k in ("labels", "abdruck", "aesthetik", "utility")}
    print("Anker gegen A139:", len(ia), "Bilder, größte Abweichung", gleich, "| macOS", ka["macos"], "→", kn["macos"], "| Labels gleich benannt", ka["labels"] == kn["labels"])
    if ia != i_n or ka["labels"] != kn["labels"] or max(gleich.values()) > .001:
        raise SystemExit("Apple rechnet anders als in A139: nicht zusammen lernen")


def nahe(alt, neu, aus):
    zeilen = tsv(HIER / "bilder.tsv")
    pruef = apple(neu, [z["id"] for z in zeilen if z["teil"] == "pruef"])
    weg = {}
    for ordner, ids in ((neu, [z["id"] for z in zeilen if z["teil"] == "lernen"]), (alt, [z["id"] for z in tsv(A139 / "bilder.tsv") if z["quelle"] != "serie"])):
        _, ids, w = apple(ordner, ids)
        for k in range(0, len(ids), 4000):
            # Einheitsvektoren: Abstand² = 2 - 2 · Skalarprodukt
            abstand = np.sqrt(np.clip(2 - 2 * w["abdruck"][k:k + 4000] @ pruef[2]["abdruck"].T, 0, None))
            for r, s in enumerate(abstand.argmin(1)):
                if abstand[r, s] <= NAHE:
                    weg[ids[k + r]] = [pruef[1][s], round(float(abstand[r, s]), 3)]
    Path(aus).write_text(json.dumps(weg, indent=0) + "\n")
    print(len(weg), "Lernfotos gleichen einem Prüffoto und fallen weg:", dict(list(weg.items())[:10]))


if __name__ == "__main__":
    {"teile": teile, "nahe": nahe}[sys.argv[1]](*sys.argv[2:])
