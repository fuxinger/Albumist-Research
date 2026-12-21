#!/usr/bin/env python3
"""A139 klein, Aufgabe 2: Störer mit von Menschen bestätigtem Label aus Open Images V7 ziehen (Bilder CC BY 2.0).

Eingabe: Ordner mit train*.csv, val.csv und test.csv, vorgefiltert aus oidv7-<teil>-annotations-human-imagelabels.csv
(https://storage.googleapis.com/openimages/v7/) mit grep -E '/m/(04gcl9|03g5n9|024gjb|02py351|015bv3|0bkqqh|04jph85|01mqdt),'.
Genommen wird je Art eine feste Zahl Bilder, die im öffentlichen Bildspeicher liegen, ein Drittel Entwicklung, zwei
Drittel Prüfteil. Das Label heißt dort nur „kommt im Bild vor“; ob ein Bild ein Störer ist, sagt erst die eigene Beschriftung.
Dazu „kein“: Bilder derselben Sammlung mit bestätigten Labels, aber keinem Text-Label (aus den ganzen Dateien für val und test).
Ohne sie könnte ein Kopf lernen, die Sammlung zu erkennen statt des Belegs.
Aufruf: python3 stoerer_liste.py <Ordner> <Ordner mit ganzen val.csv und test.csv> <Ausgabe.tsv>
"""
import csv, sys, time, urllib.error, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from reisen_ziehen import los

ARTEN = {"beleg": (("/m/04gcl9", "/m/03g5n9"), 270), "karte": (("/m/024gjb",), 380), "ticket": (("/m/02py351",), 100),
         "dokument": (("/m/015bv3",), 300), "schild": (("/m/0bkqqh", "/m/04jph85", "/m/01mqdt"), 300)}

# Alles, was Text trägt: Werbung, Dokument, Marke, Kennzeichen, Plakatwand, Verkehrsschild, Plakat, Speisekarte, Tafel, Ticket, Schrift, Karte,
# Beleg, Straßenschild, Etikett, Zahl, Zeitung, Papier, Text, Beschilderung, Buch, Logo, Handschrift, Banner
TEXT = set("""011s0 015bv3 01cd9 01jfm_ 01knjb 01mqdt 01n5jq 024gjb 02d9qx 02py351 03gq5hm 04_tb 04gcl9 04jph85 05c0n6k 05fwb 05jnl 0641k
07s6nbt 0bkqqh 0bt_c3 0dwx7 0gkxy13 0m9cj 03g5n9 04gcl9""".split())
KEIN = 400


def adresse(teil, i):
    return f"https://open-images-dataset.s3.amazonaws.com/{teil}/{i}.jpg"


def vorhanden(p):
    for versuch in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(adresse(*p), method="HEAD"), timeout=30) as a:
                return a.status == 200
        except urllib.error.HTTPError as f:
            if f.code in (403, 404):
                return False
        except OSError:  # Verbindung abgebrochen: noch einmal, sonst hinge die Auswahl vom Netz ab
            pass
        time.sleep(2 ** versuch)
    raise OSError(f"nicht prüfbar: {p}")


def main():
    art_von = {m: art for art, (ids, _) in ARTEN.items() for m in ids}
    gefunden = defaultdict(set)
    for datei in sorted(Path(sys.argv[1]).glob("*.csv")):
        teil = {"val": "validation", "test": "test"}.get(datei.stem, "train")
        for z in csv.reader(datei.open()):
            if len(z) >= 4 and z[2] in art_von and float(z[3]) == 1:
                gefunden[art_von[z[2]]].add((teil, z[0]))
    mit_label, mit_text = set(), set()
    for name, teil in (("val", "validation"), ("test", "test")):
        with (Path(sys.argv[2]) / f"{name}.csv").open() as f:
            next(f)
            for zeile in f:
                bild, _, label, sicher = zeile.rstrip().split(",")
                if float(sicher) == 1:
                    (mit_text if label[3:] in TEXT else mit_label).add((teil, bild))
    gefunden["kein"] = mit_label - mit_text
    zeilen, benutzt = [], set()
    with ThreadPoolExecutor(24) as pool:
        for art, zahl in [*((a, n) for a, (_, n) in ARTEN.items()), ("kein", KEIN)]:
            reihe = sorted(gefunden[art] - benutzt, key=lambda p: los("stoerer", p[1]))
            wahl = []
            for k in range(0, len(reihe), 200):
                wahl += [p for p, da in zip(reihe[k:k + 200], pool.map(vorhanden, reihe[k:k + 200])) if da]
                if len(wahl) >= zahl:
                    break
            for p in wahl[:zahl]:
                benutzt.add(p)
                zeilen.append([f"o{p[1]}", "pruef" if los("stoerer-teil", p[1]) % 3 else "entwicklung", art, "CC BY 2.0", adresse(*p)])
            print(art, "bestätigt", len(gefunden[art]), "gezogen", min(len(wahl), zahl))
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "teil", "art", "lizenz", "adresse"])
        w.writerows(zeilen)


if __name__ == "__main__":
    main()
