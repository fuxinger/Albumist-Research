#!/usr/bin/env python3
"""A139 klein: die Teile von Apple (Mac) und den eigenen Modellen (Linux) zu einem Ordner für auswerten.py zusammensetzen.

Prüft dabei: jedes Bild der eingefrorenen Liste höchstens einmal, gleiche Prüfsumme der Bildpunkte wie in der Liste, alle Teile mit
derselben macOS-, Vision- und Modell-Fassung, gleiche Text-Vektoren, und die 50 Anker-Bilder auf jedem Mac mit gleichen Werten.

Aufruf: python3 zusammen.py <bilder.tsv> <Ordner mit Apple-Teilen> <Ordner mit Modell-Teilen> <Ausgabeordner>
"""
import csv, json, shutil, sys
from pathlib import Path

import numpy as np

MODELLE = ("siglip2", "pe", "dinov2")


def tsv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def pruefe(bilder, listen, wer):
    soll = {z["id"]: z["pixel"] for z in bilder}
    da = [z for liste in listen for z in liste]
    if len({z["id"] for z in da}) != len(da) or any(soll[z["id"]] != z["pixel"] for z in da):
        raise SystemExit(f"{wer}: Bild doppelt oder andere Bildpunkte")
    print(wer, "Bilder", len(da), "von", len(soll), "fehlen", sorted(set(soll) - {z["id"] for z in da})[:10])


def apple(teile, ziel, bilder):
    koepfe = [json.loads((t / "teil/kopf.json").read_text()) for t in teile]
    fest = lambda k: {n: k[n] for n in ("labels", "abdruck_laenge", "macos", "revision_labels", "revision_aesthetik", "revision_abdruck")}
    if any(fest(k) != fest(koepfe[0]) for k in koepfe):
        raise SystemExit("Macs mit verschiedenen Fassungen")
    ziel.mkdir(parents=True, exist_ok=True)
    pruefe(bilder, [tsv(t / "teil/liste.tsv") for t in teile], "Apple")
    # Anker nach Kennung ordnen: die Reihenfolge der Ausgabe ist die der Liste, aber sicher ist sicher
    def anker(t):
        w = [json.loads(z) for z in (t / "anker/werte.jsonl").read_text().splitlines()]
        o = np.argsort([x["id"] for x in w])
        lies = lambda n, breite: np.fromfile(t / f"anker/{n}.f32", "<f4").reshape(-1, breite)[o]
        return lies("labels", len(koepfe[0]["labels"])), lies("abdruck", koepfe[0]["abdruck_laenge"]), np.array([[w[k]["aesthetik"], w[k]["utility"]] for k in o], float)
    a = [anker(t) for t in teile]
    abweichung = [max(float(np.abs(x[k] - a[0][k]).max()) for x in a) for k in range(3)]
    print("Anker auf", len(a), "Macs: größte Abweichung Labels, Fingerabdruck, Ästhetik/Störer:", abweichung)
    if not (abweichung[0] <= .001 and abweichung[1] <= .01 and abweichung[2] <= .001):  # so fällt auch nan auf
        raise SystemExit("Macs rechnen verschieden")
    for name in ("labels.f32", "abdruck.f32", "werte.jsonl"):
        with open(ziel / name, "wb") as f:
            for t in teile:
                f.write((t / "teil" / name).read_bytes())
    schreibe_liste(ziel, [z for t in teile for z in tsv(t / "teil/liste.tsv")])
    (ziel / "kopf.json").write_text(json.dumps(koepfe[0] | {"bilder": sum(k["bilder"] for k in koepfe), "sekunden": sum(k["sekunden"] for k in koepfe)}))


def schreibe_liste(ziel, zeilen):
    with open(ziel / "liste.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, list(zeilen[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)


def modelle(teile, ziel, bilder):
    ziel.mkdir(parents=True, exist_ok=True)
    berichte = [json.loads((t / "bericht.json").read_text()) for t in teile]
    fest = lambda b: {n: (m["fassung"], m["gewichte"], m["lizenztext"]) for n, m in b["modelle"].items()} | {n: b[n] for n in ("torch", "transformers", "open_clip")}
    if any(fest(b) != fest(berichte[0]) for b in berichte):
        raise SystemExit("Teile mit verschiedenen Modell-Fassungen")
    pruefe(bilder, [tsv(t / "liste.tsv") for t in teile], "Eigene Modelle")
    schreibe_liste(ziel, [z for t in teile for z in tsv(t / "liste.tsv")])
    for m in MODELLE:
        z = [dict(np.load(t / f"{m}.npz")) for t in teile]
        if "texte" in z[0] and max(np.abs(x["texte"] - z[0]["texte"]).max() for x in z) > 1e-3:
            raise SystemExit(f"{m}: Text-Vektoren verschieden")
        np.savez(ziel / f"{m}.npz", bilder=np.concatenate([x["bilder"] for x in z]), **({"texte": z[0]["texte"]} if "texte" in z[0] else {}))
    shutil.copy(teile[0] / "bericht.json", ziel / "bericht.json")


def main():
    bilder, a, m, ziel = tsv(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    teile = lambda o, muster: sorted(p.parent for p in o.glob(muster))
    modelle(teile(m, "*/bericht.json"), ziel / "modelle", bilder)
    if (teile_apple := [p.parent for p in teile(a, "*/teil/kopf.json")]):
        apple(teile_apple, ziel / "apple", bilder)


if __name__ == "__main__":
    main()
