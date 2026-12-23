#!/usr/bin/env python3
"""A183: Bögen für die blinde Beschriftung des neuen Prüfteils bauen und die Antworten zusammenführen. Regeln: BESCHRIFTUNG.md aus A139, unverändert,
damit alte und neue Fotos nach demselben Maß beschriftet sind.

  bogen <bilder.tsv> <menschenprobe.tsv> <kontrolle.tsv> <Ziel> <PNG-Ordner>...
      Pakete zu 99 Fotos: fotos-1 (alle, gemischt) und fotos-2 (ein zufälliges Drittel, ganze Konten, andere Reihenfolge, zweiter Beschrifter).
      Gemischt sind Prüfteil, Menschenprobe und Kontrolle (100 Reisefotos aus A139, deren Beschriftung schon feststeht).
  streit <Ziel> <Antworten> <PNG-Ordner>...
      Bögen und Fragen für den dritten Beschrifter
  lesen <Ziel> <Antworten> <menschenprobe.tsv> <kontrolle.tsv> <Ausgabeordner>
      themen.tsv (nur Prüfteil) und kappa.json (Einigkeit, Menschenprobe, Kontrolle gegen A139)
"""
import csv, json, sys
from pathlib import Path

A139 = Path(__file__).resolve().parent.parent / "a139/klein"
sys.path.insert(0, str(A139))
import beschriftung as b
import reisen_ziehen

reisen_ziehen.START = "A183-1"
los = reisen_ziehen.los


def bogen(bilder, menschen, kontrolle, ziel, *png):
    ziel, suche = Path(ziel), b.finder(*png)
    konto = {z["id"]: z["gruppe"] for z in b.satz(bilder) if z["teil"] == "pruef" and z["quelle"] == "reise"}
    wer = [z["id"] for z in b.satz(bilder) if z["teil"] == "pruef"] + [z["id"] for p in (menschen, kontrolle) for z in b.satz(p)]
    konten = sorted(set(konto.values()), key=lambda r: los("zweit", r))
    zweit = set(konten[:len(konten) // 3])
    soll = {}
    for nr in (1, 2):
        dabei = [i for i in wer if nr == 1 or (konto[i] in zweit if i in konto else los("zweit", i) % 3 == 0)]
        soll |= b.pakete(f"fotos-{nr}", b.fotos(sorted(dabei, key=lambda i: los(f"bogen-{nr}", i)), "fg"[nr - 1]), suche, ziel)
    (ziel / "soll.json").write_text(json.dumps(soll, indent=0))
    print({n: len(v) for n, v in soll.items()})


def streit(ziel, ordner, *png):
    ziel = Path(ziel)
    soll = {n: v for n, v in json.loads((ziel / "soll.json").read_text()).items() if not n.startswith("streit")}
    offen = b.fragen(ziel, ordner, "fotos", b.THEMEN)[2]
    neu = b.pakete("streit-fotos", b.fotos(sorted(offen, key=lambda i: los("streit", i)), "h"), b.finder(*png), ziel)
    for paket, nummern in neu.items():
        (ziel / paket / "fragen.txt").write_text("".join(f"{n} {' '.join(offen[k])}\n" for n, k in nummern.items()))
    (ziel / "soll.json").write_text(json.dumps(soll | neu, indent=0))
    print("uneinig bei", len(offen), "Fotos,", sum(map(len, offen.values())), "Felder")


def lesen(ziel, ordner, menschen, kontrolle, aus):
    eins, zwei, offen = b.fragen(ziel, ordner, "fotos", b.THEMEN)
    drei = b.antworten(ziel, ordner, "streit-fotos-", b.THEMEN)
    if {i: set(t) for i, t in offen.items()} != {i: set(w) for i, w in drei.items()}:
        raise SystemExit("streit-fotos: beantwortet nicht genau die offenen Fragen")
    kappa = {t: b.kappa([(eins[i].get(t, "n") == "j", zwei[i].get(t, "n") == "j") for i in zwei]) for t in b.THEMEN}
    for i, w in drei.items():
        eins[i] |= w
    probe, alt = {z["id"]: z for z in b.satz(menschen)}, {z["id"]: dict(x.split("=") for x in z["themen"].split() if x != "-") for z in b.satz(kontrolle)}
    kappa["menschen"] = {}
    for t in dict.fromkeys(z["thema"] for z in probe.values()):
        zaehle = lambda m: [sum(eins[i].get(t, "n") == x for i, z in probe.items() if z["thema"] == t and z["mensch"] == m) for x in "jun"]
        kappa["menschen"][t] = {"bestaetigt_jun": zaehle("ja"), "verneint_jun": zaehle("nein")}
    felder = [(alt[i].get(t, "n"), eins[i].get(t, "n")) for i in alt for t in b.THEMEN]
    kappa["kontrolle"] = {"felder": len(felder), "gleich": sum(x == y for x, y in felder), "ja_gegen_nein": sum({x, y} == {"j", "n"} for x, y in felder),
                          "ja_alt": sum(x == "j" for x, _ in felder), "ja_neu": sum(y == "j" for _, y in felder), "ja_beide": sum(x == y == "j" for x, y in felder)}
    aus = Path(aus)
    (aus / "kappa.json").write_text(json.dumps(kappa, indent=0, ensure_ascii=False) + "\n")
    with open(aus / "themen.tsv", "w") as f:
        f.write("id\tthemen\n")
        for i, w in sorted(eins.items()):
            if i not in probe and i not in alt:
                f.write(f"{i}\t{' '.join(f'{t}={w[t]}' for t in b.THEMEN if w.get(t, 'n') != 'n') or '-'}\n")
    print(json.dumps(kappa, ensure_ascii=False))


if __name__ == "__main__":
    {"bogen": bogen, "streit": streit, "lesen": lesen}[sys.argv[1]](*sys.argv[2:])
