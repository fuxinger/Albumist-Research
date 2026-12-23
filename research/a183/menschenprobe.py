#!/usr/bin/env python3
"""A183: Probe der Beschrifter gegen Menschen für „Sehenswürdigkeiten“ und „Architektur“.

In A139 scheiterten beide Motive an dieser Probe, weil sie zu locker gebaut war: Ein einziges Label („Gebäude“) sagt nur, dass irgendwo eins steht,
und ein verneintes „Denkmal“ schließt ein Schloss nicht aus. Hier zählt ein Foto als bestätigt, wenn Menschen mindestens zwei Labels des Motivs
bestätigt haben (bei Architektur eins davon „Architektur“ oder „Fassade“), und als verneint, wenn sie mindestens zwei verneint und keins bestätigt
haben. Je 14 bestätigte und 10 verneinte. Die Beschrifter sehen sie ohne Hinweis zwischen den anderen Fotos; sie zählen in keiner Kennzahl.

Aufruf: python3 menschenprobe.py <Ordner mit den CSV-Dateien von Open Images> <oi.tsv> <Ausgabe.tsv>
"""
import csv, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from oi_liste import A139, adresse, los, vorhanden

LABEL = {"sehen": ("monument|statue|ruins|temple|castle|palace|memorial|landmark|historic site|tourist attraction|archaeological site", None),
         "archi": ("architecture|building|facade|church|cathedral|tower|skyscraper|bridge|castle|palace|house", "architecture|facade")}
JA, NEIN = 14, 10


def main():
    quelle = Path(sys.argv[1])
    lies = lambda p: csv.DictReader(open(p, newline=""), delimiter="\t")
    weg = {z["id"][1:] for p in (A139 / "stoerer.tsv", A139 / "menschenprobe.tsv", sys.argv[2]) for z in lies(p)}
    namen = defaultdict(set)
    for k, n in csv.reader(open(quelle / "oidv7-class-descriptions.csv")):
        namen[n.lower()].add(k)
    ids = {t: [set().union(*(namen[n] for n in x.split("|"))) if x else None for x in v] for t, v in LABEL.items()}
    ja, nein = defaultdict(lambda: defaultdict(set)), defaultdict(lambda: defaultdict(set))
    for kurz, teil in (("val", "validation"), ("test", "test")):
        for z in csv.DictReader(open(quelle / f"oidv7-{kurz}-annotations-human-imagelabels.csv")):
            for t, (alle, _) in ids.items():
                if z["LabelName"] in alle and z["ImageID"] not in weg:
                    (ja if float(z["Confidence"]) == 1 else nein)[t][teil, z["ImageID"]].add(z["LabelName"])
    zeilen, benutzt = [], set()
    with ThreadPoolExecutor(16) as pool:
        for t, (_, kern) in ids.items():
            for wert, zahl, menge in (("ja", JA, [p for p, l in ja[t].items() if len(l) >= 2 and (not kern or l & kern)]),
                                      ("nein", NEIN, [p for p, l in nein[t].items() if len(l) >= 2 and p not in ja[t]])):
                folge = sorted(set(menge) - benutzt, key=lambda p: los("menschen", t, wert, p[1]))[:80]
                wahl = [p for p, ok in zip(folge, pool.map(vorhanden, folge)) if ok][:zahl]
                benutzt |= set(wahl)
                zeilen += [[f"m{p[1]}", t, wert, "CC BY 2.0", adresse(*p)] for p in wahl]
                print(t, wert, "von", len(menge), "gezogen", len(wahl))
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "thema", "mensch", "lizenz", "adresse"])
        w.writerows(zeilen)


if __name__ == "__main__":
    main()
