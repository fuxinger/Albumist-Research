#!/usr/bin/env python3
"""A139 klein: auswerten.py mit erfundenen Rohwerten prüfen, bevor es echte gibt.

Die Bildliste und die COCO-Wahrheit sind echt, Beschriftung und Vektoren erfunden. Eingepflanzt ist, wer gewinnt; die Reihenfolge der
Bilder ist bei jedem Teilnehmer eine andere und ein paar Bilder fehlen, damit ein Zuordnungsfehler auffällt. Danach rechnet
auswerten.py, und das Urteil der Aufgaben 1a, 1b und 2 muss zum eingepflanzten Sieger passen.
Aufruf: python3 probe_auswerten.py <bilder.tsv> <coco.npz> <Ordner> <Fall> <stoerer.tsv>   Fall: eigenes | apple-regel | gleich | herkunft
"""
import json, sys
from pathlib import Path

import auswerten as a  # vor numpy: stellt die Rechenkerne ein
import numpy as np

# Eingepflanzte Güte: A = Stärke des Apple-Labels, S = dasselbe für Störer, sonst Abstand des Themas vom Rauschen in Standardabweichungen
FAELLE = {"eigenes": {"A": 3.8, "S": 1.5, "A3": 3.5, "B": 7, "C": 3.5, "D": 3.5}, "apple-regel": {"A": 3.8, "S": 4, "A3": 7, "B": 4, "C": 4, "D": 4},
          "gleich": {"A": 5.2, "S": 3, "A3": 4, "B": 4, "C": 4, "D": 4},
          # B erkennt Störer genau so gut wie A3, kein Text hilft, B sieht aber die Quelle eines Bilds: darf nie als Sieger gelten
          "herkunft": {"A": 3.8, "S": 1, "A3": 6, "B": 6, "C": 4, "D": 4, "herkunft": 6}}
EIGENES, REGEL = "Eigenes Modell lohnt sich", "Apple mit besserer Regel"


def erfinde():
    bilder, coco, ordner, fall = a.tsv(sys.argv[1]), dict(np.load(sys.argv[2])), Path(sys.argv[3]), sys.argv[4]
    st, z = FAELLE[fall], np.random.default_rng(7)
    for n in ("apple", "modelle"):
        (ordner / n).mkdir(parents=True, exist_ok=True)
    namen = [*a.THEMEN, *a.STOERER, "mensch"]
    ids, quelle = np.array([b["id"] for b in bilder]), np.array([b["quelle"] for b in bilder])
    n = len(ids)
    wahr = z.random((n, len(namen))) < .06
    wahr[:, -1] = z.random(n) < .3
    platz = {i: k for k, i in enumerate(ids)}
    spalte = {t: k for k, t in enumerate(namen)}
    dabei = np.array([f"c{int(i):012}" in platz for i in coco["ids"]])  # eine gekürzte Liste genügt für einen schnellen Durchgang
    coco = {k: v if k == "themen" else v[dabei] for k, v in coco.items()}
    cz = np.array([platz[f"c{int(i):012}"] for i in coco["ids"]])
    cn = [str(x) for x in coco["themen"]]
    for t, (c, _) in a.THEMEN.items():
        if c:
            w = coco["wahr"][:, cn.index(c)]
            wahr[cz, spalte[t]] = np.where(w == -1, z.random(len(w)) < .5, w == 1)
    for t in a.STOERER:
        wahr[:, spalte[t]] = (quelle == "reise") & (z.random(n) < .01)
    echt = {b["id"]: b["art"] for b in a.tsv(sys.argv[5])}
    art = np.array([echt.get(i, "") for i in ids])
    for k in np.flatnonzero((quelle == "stoerer") & (art != "kein") & (z.random(n) > .3)):  # rund ein Drittel ist gar kein Störer
        wahr[k, spalte[art[k]]] = True
    with open(ordner / "themen.tsv", "w") as f:
        f.write("id\tthemen\n")
        for k in np.flatnonzero(np.isin(quelle, ["reise", "stoerer"])):
            f.write(f"{ids[k]}\t{' '.join(f'{t}=j' for t in namen if wahr[k, spalte[t]]) or '-'}\n")
    (ordner / "kappa.json").write_text(json.dumps({t: .9 for t in [*namen, "serien"]} | {"menschen": {"seen": [12, 14, 0, 6]}}))
    labelnamen = sorted({x for _, l in a.THEMEN.values() for x in l.split()} | set(a.DOKUMENT_LABELS) | {"restaurant", "dining_room", "people", "sky"})
    # Apple: je Thema ein Label, dessen Wert das Signal trägt; die feste Schwelle 0,8 lässt viele Fotos liegen
    ordnung = z.permutation(n)[: n - 7]
    sig = lambda s, m: 1 / (1 + np.exp(-(s * m[ordnung] - 3 + z.normal(size=(len(ordnung), m.shape[1])))))
    labels = np.full((len(ordnung), len(labelnamen)), .001, "<f4")
    p = sig(st["A"], wahr.astype(float))
    for t, (_, l) in a.THEMEN.items():
        labels[:, labelnamen.index(l.split()[0])] = p[:, spalte[t]]
    labels[:, labelnamen.index("receipt")] = sig(st["S"], wahr.astype(float))[:, [spalte[t] for t in a.STOERER]].max(1) * .55
    labels.tofile(ordner / "apple/labels.f32")
    richtung = lambda laenge: z.normal(size=(len(namen), laenge)) / np.sqrt(laenge)
    konto = np.unique([b["gruppe"] for b in bilder], return_inverse=True)[1]
    serie = np.arange(n)
    reihen = np.flatnonzero(quelle == "serie")
    serie[reihen] = reihen[(np.arange(len(reihen)) // 3) * 3]
    eigen = z.normal(size=(n, 48))
    def vektor(guete, laenge, ord_, herkunft=0):
        s = guete * 1.2 / np.sqrt(laenge)
        r, e = richtung(laenge), z.normal(size=(48, laenge)) / np.sqrt(laenge)
        rauschen = z.normal(size=(len(ord_), laenge)) / np.sqrt(laenge)
        woher = np.isin(quelle, ["reise", "serie"])[:, None] * z.normal(size=laenge) + (quelle == "coco")[:, None] * z.normal(size=laenge) if herkunft else 0
        return ((s * wahr.astype(float) @ r) + eigen[serie] @ e * .15 + herkunft * 1.2 / laenge * woher)[ord_] + 1.2 * rauschen, r
    vektor(st["A3"], 768, ordnung)[0].astype("<f4").tofile(ordner / "apple/abdruck.f32")
    (ordner / "apple/kopf.json").write_text(json.dumps({"labels": labelnamen, "abdruck_laenge": 768}))
    with open(ordner / "apple/werte.jsonl", "w") as f:
        for k in ordnung:
            f.write(json.dumps({"id": ids[k], "utility": bool(z.random() < .05), "aesthetik": float(z.normal())}) + "\n")
    o2 = z.permutation(n)
    for ziel, folge in (("modelle", o2), ("apple", ordnung)):
        (ordner / ziel / "liste.tsv").write_text("id\tpixel\n" + "".join(f"{ids[k]}\t{k}\n" for k in folge))
    texte = json.loads((a.HIER / "texte.json").read_text())
    suchen = json.loads((a.HIER / "anfragen.json").read_text())["anfragen"]
    for arm, datei, laenge in (("B", "siglip2", 768), ("C", "pe", 512), ("D", "dinov2", 384)):
        v, r = vektor(st[arm], laenge, o2, st.get("herkunft", 0) if arm == "B" else 0)
        t = []
        for name, saetze in texte.items():
            if name.startswith("suche"):
                q = suchen[int(name[5:])]
                w = sum(r[spalte[x]] for x in q["ja"]) - sum(r[spalte[x]] for x in q["nein"])
            else:
                w = r[spalte[name]] if name in spalte and "herkunft" not in st else z.normal(size=laenge)
            t += [w / np.linalg.norm(w)] * len(saetze)
        np.savez(ordner / f"modelle/{datei}.npz", bilder=(v / np.linalg.norm(v, axis=1, keepdims=True)).astype(np.float16), **({} if arm == "D" else {"texte": np.array(t)}))
    with open(ordner / "paare.tsv", "w") as f:
        f.write("a\tb\tgleich\tgruppe\n")
        for k in range(0, len(reihen) - 3, 3):
            x, y, u, v = reihen[k:k + 4]
            for p, q in ((x, y), (y, u), (x, u)):
                f.write(f"{ids[p]}\t{ids[q]}\tj\t{konto[p]}\n")
            f.write(f"{ids[x]}\t{ids[v]}\tn\t{konto[x]}\n")
    with open(ordner / "wahl.tsv", "w") as f:
        f.write("links\trechts\twahl\n" + "".join(f"{ids[p]}\t{ids[p + 1]}\t{z.choice(['links', 'rechts'])}\n" for p in reihen[:180:3]))
    for q, w in (("bilder.tsv", sys.argv[1]), ("coco.npz", sys.argv[2])):
        (ordner / q).write_bytes(Path(w).read_bytes())


def main():
    erfinde()
    ordner, fall = Path(sys.argv[3]), sys.argv[4]
    coco = sum(z["quelle"] == "coco" for z in a.tsv(sys.argv[1]))
    a.MIN_COCO = a.MIN_COCO * coco // 32_114  # gekürzte Liste, gleiche Themen
    sys.argv = ["auswerten.py", str(ordner), str(ordner / "ergebnis.json"), "--pruefteil"]
    a.main()
    e = json.loads((ordner / "ergebnis.json").read_text())
    kurz = lambda v: [round(x, 1) for x in v["gewinn"]] + [round(v["ohne_groesstes"][0], 1)]
    for k, q in (("1a", "reise"), ("1b", "coco"), ("2", "reise"), ("2", "sammlung")):
        t = e[k][q]
        print("  ", k, q, "gegen A1", {n: kurz(v) for n, v in t["gegen_A1"].items()}, "gegen", t["beste_apple_regel"], {n: kurz(v) for n, v in t["gegen_beste"].items()})
    print("   bei 5 je 1.000", {n: v["Mittel"] for n, v in e["1a"]["zusatz_gefunden_bei_5_falschen_je_1000"].items()}, "Störer", e["2"]["ja_im_pruefteil"], {q: e["2"][q]["davon_verliert_die_app_heute"] for q in ("reise", "sammlung")})
    print("   5", {n: round(v[0]) for n, v in e["5"]["unter_den_ersten_zehn"].items()}, "4", e["4"])
    falsch = [k for k in ("1a", "1b", "2") if (e[k]["urteil"][0] != {"eigenes": EIGENES, "apple-regel": REGEL}[fall] if fall in ("eigenes", "apple-regel") else e[k]["urteil"][0] == EIGENES)]
    print(fall, "FALSCH " + " ".join(falsch) if falsch else "richtig")
    raise SystemExit(bool(falsch))


if __name__ == "__main__":
    main()
