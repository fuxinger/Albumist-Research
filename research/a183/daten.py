"""A183: alle Fotos mit Apple-Werten und Beschriftung aus A139 und A183 in einer Tabelle.

Quellen: reise (YFCC-Reisen), coco, stoerer (A139), oi (Open Images, von Menschen geprüfte Labels). „teil“ ist lernen oder pruef. Wer lernt, ruft
lade(pruefteil=False): Dann kommen die Apple-Werte und Beschriftungen des Prüfteils gar nicht erst in den Speicher.

Gespeichert ist ein Label in der App ab 0,1 Sicherheit oder wenn Vision es selbst „sicher“ nennt (VisionAnalyzer.swift); alles andere kennt die
App nicht. `gespeichert` bildet genau das nach.
"""
import csv, json, sys
from pathlib import Path

import numpy as np

HIER = Path(__file__).resolve().parent
A139 = HIER.parent / "a139/klein"
sys.path.insert(0, str(A139))
from auswerten import DOKUMENT_LABELS, KATEGORIEN, STOERER, THEMEN  # noqa: E402  (dieselben Motive und Label-Listen wie in A139 und in der App)

LABELS = {t: v[1].split() for t, v in THEMEN.items()}
KATEGORIE = {t: next((k for k, l in KATEGORIEN.items() if l == LABELS[t]), None) for t in THEMEN} | {
    "katze": "animal.cat", "pferd": "animal.horse", "motorrad": "vehicle.motorcycle"}


def tsv(pfad):
    with open(pfad, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def apple(ordner, ids):
    """Apple-Werte der Fotos `ids` aus einem Ordner von zusammen.py, in dieser Reihenfolge; Fotos ohne Wert fehlen."""
    o = Path(ordner)
    kopf = json.loads((o / "kopf.json").read_text())
    n, breite, platz = len(kopf["labels"]), kopf["abdruck_laenge"], {}
    werte = [json.loads(z) for z in (o / "werte.jsonl").read_text().splitlines()]
    for k, w in enumerate(werte):
        if "fehler" not in w:
            platz[w["id"]] = k
    ids = [i for i in ids if i in platz]
    wo = np.array([platz[i] for i in ids], int)
    labels = np.fromfile(o / "labels.f32", "<f4").reshape(-1, n)[wo]
    abdruck = np.fromfile(o / "abdruck.f32", "<f4").reshape(-1, breite)[wo]
    spalte = {name: k for k, name in enumerate(kopf["labels"])}
    sicher = np.zeros(labels.shape, bool)
    for r, k in enumerate(wo):
        for name in werte[k]["sicher"]:
            sicher[r, spalte[name]] = True
    return kopf, ids, {"labels": labels, "gespeichert": np.where((labels >= .1) | sicher, labels, 0), "abdruck": abdruck / np.linalg.norm(abdruck, axis=1, keepdims=True),
                       "utility": np.array([bool(werte[k].get("utility", False)) for k in wo]), "aesthetik": np.array([werte[k].get("aesthetik", 0.) for k in wo], "f4")}


class Tabelle:
    """Spalten als Felder; auswahl(maske) gibt eine neue Tabelle."""

    def __init__(self, **felder):
        self.__dict__.update(felder)

    def __len__(self):
        return len(self.id)

    def auswahl(self, wo):
        return Tabelle(namen=self.namen, **{k: v[wo] for k, v in self.__dict__.items() if k != "namen"})

    def label(self, namen):
        """Höchster gespeicherter Wert dieser Labels; Namen, die Vision nicht kennt, zählen nicht."""
        return self.gespeichert[:, [self.namen.index(n) for n in namen if n in self.namen]].max(1, initial=0)


def lade(apple139, apple183, pruefteil):
    """pruefteil=False: nur Lernfotos. pruefteil=True: nur der Prüfteil von A183."""
    zeilen, wahr = [], {}
    if not pruefteil:
        for z in tsv(A139 / "bilder.tsv"):
            if z["quelle"] != "serie":
                zeilen.append((apple139, z["id"], z["quelle"], z["gruppe"]))
        for z in tsv(A139 / "themen.tsv"):
            wahr[z["id"]] = z["themen"]
    if apple183:
        zeilen += [(apple183, z["id"], z["quelle"], ("s" if pruefteil else "n") + z["gruppe"]) for z in tsv(HIER / "bilder.tsv") if (z["teil"] == "pruef") == pruefteil]
    if pruefteil:
        wahr = {z["id"]: z["themen"] for z in tsv(HIER / "themen.tsv")}
    felder, namen, teile = ["quelle", "gruppe"], None, []
    for ordner in dict.fromkeys(z[0] for z in zeilen):
        kopf, ids, werte = apple(ordner, [z[1] for z in zeilen if z[0] == ordner])
        if namen not in (None, kopf["labels"]):
            raise SystemExit("verschiedene Label-Listen von Vision")
        namen, von = kopf["labels"], {z[1]: z for z in zeilen}
        teile.append({"id": np.array(ids)} | {f: np.array([von[i][2 + k] for i in ids]) for k, f in enumerate(felder)} | werte)
    d = Tabelle(namen=namen, **{k: np.concatenate([t[k] for t in teile]) for k in teile[0]})
    stelle = {i: k for k, i in enumerate(d.id)}
    # Wahrheit je Motiv: 1 ja, 0 nein, -1 unklar oder unbekannt
    alle = [*THEMEN, *STOERER, "mensch"]
    w = np.full((len(d), len(alle)), -1, np.int8)
    for i, themen in wahr.items():
        if (r := stelle.get(i)) is not None:
            b = dict(x.split("=") for x in themen.split() if x != "-")
            w[r] = [{"j": 1, "u": -1}.get(b.get(t), 0) for t in alle]
    d.beschriftet = np.array([i in wahr for i in d.id])
    if not pruefteil:
        c = dict(np.load(A139 / "coco.npz"))
        spalte, reihe = {str(n): k for k, n in enumerate(c["themen"])}, {f"c{int(i):012}": k for k, i in enumerate(c["ids"])}
        ist = np.flatnonzero(d.quelle == "coco")
        r = np.array([reihe[i] for i in d.id[ist]], int)
        for k, t in enumerate(alle):
            if t in THEMEN and THEMEN[t][0]:
                w[ist, k] = c["wahr"][r, spalte[THEMEN[t][0]]]
        if apple183:
            for z in tsv(HIER / "bilder.tsv"):
                if z["quelle"] == "oi" and z["motive"] and z["id"] in stelle:
                    for x in z["motive"].split():
                        t, wert = x.split("=")
                        w[stelle[z["id"]], alle.index(t)] = wert == "j"
    d.wahr = w
    s = w[:, len(THEMEN):len(THEMEN) + len(STOERER)]
    d.stoerer = np.where(~d.beschriftet, -1, np.where((s == 1).any(1), 1, np.where((s == 0).all(1), 0, -1))).astype(np.int8)
    return d


MOTIVE = list(THEMEN)
# Diese elf Motive sind auf Reisen selten: Der Prüfteil hat für sie einen eigenen Satz (oi_liste.py), und für sie gelten strengere Grenzen (PLAN.md).
SELTEN = "seen sonne essen flug zug hund katze pferd vogel motorrad fahrrad".split()


def ist(d, motiv):
    return d.wahr[:, MOTIVE.index(motiv)]
