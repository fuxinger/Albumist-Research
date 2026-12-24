#!/usr/bin/env python3
"""A183, Schritt 1: Lernfotos und Fotos seltener Motive aus Open Images V7 ziehen (Bilder CC BY 2.0, Labels von Menschen bestätigt oder verneint).

Nur Prüf- und Testteil von Open Images; dort sind die Labels am dichtesten von Hand geprüft. Zwei Mengen, nach Fotografen getrennt:
  lernen  je Motiv bestätigte Fotos (JA) und verneinte (halb so viele). „Bestätigt“ heißt dort nur „kommt im Bild vor“; ob diese Fotos beim Lernen
          helfen, entscheidet je Motiv die Überkreuz-Probe auf den beschrifteten Reisefotos (lernen.py), nicht das Label.
  selten  Prüfteil: je 50 bestätigte Fotos der elf Motive, von denen 2.000 Reisefotos zu wenige haben. Ob sie das Motiv wirklich zeigen, sagt erst
          die eigene Beschriftung (BESCHRIFTUNG.md aus A139).
Fotos, die A139 schon benutzt hat, sind ausgeschlossen.

Aufruf: python3 oi_liste.py <Ordner mit den CSV-Dateien von Open Images> <Ausgabe.tsv>
"""
import csv, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

A139 = Path(__file__).resolve().parent.parent / "a139/klein"
sys.path.insert(0, str(A139))
import reisen_ziehen
from stoerer_liste import adresse, vorhanden

reisen_ziehen.START = "A183-1"
los = reisen_ziehen.los

# Motiv: (Namen, deren Bestätigung zählt; Namen, von denen keiner bestätigt sein darf, wenn das Foto als „nein“ gilt)
MOTIVE = {
    "meer": ("ocean|beach|sea|coast", "shore|body of water|bay|cape"), "berge": ("mountain|mountain range|glacier|summit", "hill|alps|ridge|cliff|massif"),
    "seen": ("lake|loch|tarn|reservoir|pond", "body of water|sea|river"), "wald": ("forest|jungle|woodland|old-growth forest", "tree|rainforest|grove"),
    "sonne": ("sunset|sunrise|afterglow", "dusk|dawn|red sky at morning"), "sehen": ("monument|ruins|temple|castle|palace|statue|memorial", "landmark|historic site|tourist attraction"),
    "archi": ("architecture|church|cathedral|tower|skyscraper|bridge|castle", "building|facade|house"), "kunst": ("painting|sculpture|mural|graffiti|street art", "art|statue|exhibition"),
    "essen": ("dish|dessert|cake|pizza|meal", "food|cuisine"), "boote": ("boat|ship|sailboat|ferry", "watercraft|vehicle"), "flug": ("airplane|airliner", "aircraft"),
    "zug": ("train|tram|locomotive", "rolling stock|vehicle"), "hund": ("dog", "animal"), "katze": ("cat", "animal"), "pferd": ("horse", "animal"), "vogel": ("bird", "animal"),
    "auto": ("car", "vehicle"), "motorrad": ("motorcycle", "vehicle"), "fahrrad": ("bicycle", "vehicle"), "blumen": ("flower|wildflower|blossom", "flowering plant|petal"),
}
JA = {"seen": 500, "wald": 500, "sonne": 300, "sehen": 500, "archi": 500, "kunst": 500, "blumen": 500, "meer": 300, "berge": 300}  # sonst 150: COCO hat davon genug
SELTEN, JE_SELTEN = "seen sonne essen flug zug hund katze pferd vogel motorrad fahrrad".split(), 50


def main():
    quelle = Path(sys.argv[1])
    schon = {z["id"][1:] for d in ("stoerer.tsv", "menschenprobe.tsv") for z in csv.DictReader(open(A139 / d), delimiter="\t")}
    namen = defaultdict(set)
    for k, n in csv.reader(open(quelle / "oidv7-class-descriptions.csv")):
        namen[n.lower()].add(k)
    ids = {t: [set().union(*(namen[n] for n in teil.split("|"))) for teil in x] for t, x in MOTIVE.items()}
    ja, nein, von = defaultdict(set), defaultdict(set), {}
    for kurz, teil in (("val", "validation"), ("test", "test")):
        for z in csv.DictReader(open(quelle / f"oidv7-{kurz}-annotations-human-imagelabels.csv")):
            (ja if float(z["Confidence"]) == 1 else nein)[z["LabelName"]].add(z["ImageID"])
        for z in csv.DictReader(open(quelle / f"bilder-{teil}.csv")):
            if z["License"] == "https://creativecommons.org/licenses/by/2.0/" and z["ImageID"] not in schon:
                von[z["ImageID"]] = (teil, z["AuthorProfileURL"] or z["Author"], z["OriginalLandingURL"])
    ist_ja = {t: set().union(*(ja[k] for k in eng)) for t, (eng, _) in ids.items()}
    ist_nein = {t: set().union(*(nein[k] for k in eng)) - set().union(*(ja[k] for k in eng | weit)) for t, (eng, weit) in ids.items()}
    pruef = {i for i in von if los("fotograf", von[i][1]) % 5 == 0}  # ein Fünftel der Fotografen gehört dem Prüfteil
    zeilen, benutzt, konten = [], set(), defaultdict(int)
    with ThreadPoolExecutor(24) as pool:
        def ziehe(menge, zahl, zweck, t, wert):
            folge = sorted(menge & von.keys() - benutzt, key=lambda i: los(zweck, t, wert, i))
            da = 0
            for k in range(0, len(folge), 100):
                for i, ok in zip(folge[k:k + 100], pool.map(lambda i: vorhanden((von[i][0], i)), folge[k:k + 100])):
                    if ok and da < zahl and konten[zweck, t, von[i][1]] < 3:  # höchstens drei Fotos je Fotograf und Motiv
                        konten[zweck, t, von[i][1]] += 1
                        benutzt.add(i)
                        zeilen.append((zweck, t, wert, i))
                        da += 1
                if da == zahl:
                    break
            return da
        for t in SELTEN:
            print("selten", t, ziehe(ist_ja[t] & pruef, JE_SELTEN, "selten", t, "ja"), flush=True)
        for t in MOTIVE:
            n = JA.get(t, 150)
            print("lernen", t, "ja", ziehe(ist_ja[t] - pruef, n, "lernen", t, "ja"), "nein", ziehe(ist_nein[t] - pruef, n // 2, "lernen", t, "nein"),
                  "von", len(ist_ja[t] - pruef), len(ist_nein[t] - pruef), flush=True)
    foto = {}
    for i in von:
        foto.setdefault(von[i][1], len(foto))
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "adresse", "lizenz", "quelle", "teil", "gruppe", "gezogen", "motive", "seite"])
        for zweck, t, wert, i in zeilen:
            # alles, was Menschen über die 20 Motive zu diesem Foto gesagt haben; im Prüfteil bleibt es leer, dort zählt nur die eigene Beschriftung
            alle = " ".join(f"{m}={'j' if i in ist_ja[m] else 'n'}" for m in MOTIVE if i in ist_ja[m] or i in ist_nein[m]) if zweck == "lernen" else ""
            w.writerow([f"o{i}", adresse(von[i][0], i), "CC BY 2.0", "oi", zweck, f"o{foto[von[i][1]]}", f"{t}={wert}", alle, von[i][2]])
    print(len(zeilen), "Fotos")


if __name__ == "__main__":
    main()
