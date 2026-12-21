#!/usr/bin/env python3
"""A139 klein, Kurzbeweis: Sind Apples Werte bei einer Wiederholung gleich, sind sie je Bild verschieden, wie schnell sind sie?

Aufruf: python3 apple_vergleich.py <Lauf 1> <Lauf 2> [weitere Läufe über einen Anfangsteil der Liste]
"""
import json, struct, sys
from pathlib import Path


def lies(ordner):
    o = Path(ordner)
    kopf = json.loads((o / "kopf.json").read_text())
    werte = [json.loads(z) for z in (o / "werte.jsonl").read_text().splitlines()]
    def feld(name, breite):
        roh = (o / name).read_bytes()
        return [struct.unpack_from(f"<{breite}f", roh, k * breite * 4) for k in range(len(roh) // (breite * 4))] if breite else []
    return kopf, werte, feld("labels.f32", len(kopf["labels"])), feld("abdruck.f32", kopf["abdruck_laenge"])


def unterschied(a, b):
    groesster, anders = 0.0, 0
    for x, y in zip(a, b):
        d = max((abs(p - q) for p, q in zip(x, y)), default=0)
        groesster, anders = max(groesster, d), anders + (d > 0)
    return groesster, anders


def main():
    laeufe = [lies(p) for p in sys.argv[1:]]
    kopf, werte, labels, abdruck = laeufe[0]
    print("A139_KOPF", json.dumps({k: v for k, v in kopf.items() if k != "labels"} | {"labelnamen": len(kopf["labels"])}, ensure_ascii=False))
    print("A139_VERSCHIEDEN", json.dumps({"labels": len(set(labels)), "abdruck": len(set(abdruck)), "aesthetik": len({w.get("aesthetik") for w in werte}),
                                          "utility_ja": sum(w.get("utility") is True for w in werte), "bilder": len(werte),
                                          "fehler": sum("fehler" in w for w in werte)}))
    for nr, (k2, w2, l2, a2) in enumerate(laeufe[1:], 2):
        aes = max((abs(x.get("aesthetik", 0) - y.get("aesthetik", 0)) for x, y in zip(werte, w2)), default=0)
        print("A139_WIEDERHOLUNG", json.dumps({"lauf": nr, "bilder": len(w2), "gleichzeitig": k2["gleichzeitig"], "labels_max_und_anzahl": unterschied(labels, l2),
              "abdruck_max_und_anzahl": unterschied(abdruck, a2), "aesthetik_max": aes, "ja_nein_bei_0.8_anders":
              sum(any((p >= .8) != (q >= .8) for p, q in zip(x, y)) for x, y in zip(labels, l2)),
              "utility_anders": sum(x.get("utility") != y.get("utility") for x, y in zip(werte, w2))}))
    for nr, (k, w, _, _) in enumerate(laeufe, 1):
        mitte = [sorted(x["ms"][t] for x in w if len(x["ms"]) == 3)[len(w) // 2] for t in range(3)] if w else []
        print("A139_ZEIT", json.dumps({"lauf": nr, "bilder": len(w), "gleichzeitig": k["gleichzeitig"], "sekunden": round(k["sekunden"], 1),
                                       "ms_je_bild_gesamt": round(1000 * k["sekunden"] / max(len(w), 1), 1), "mitte_ms_labels_aesthetik_abdruck": mitte}))
    print("A139_BEISPIEL", json.dumps([[w["id"], [f"{kopf['labels'][i]} {l[i]:.2f}" for i in sorted(range(len(l)), key=lambda i: -l[i])[:4]]]
                                       for w, l in list(zip(werte, labels))[100:200:12]]))


if __name__ == "__main__":
    main()
