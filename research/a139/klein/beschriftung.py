#!/usr/bin/env python3
"""A139 klein: Bögen für die Beschriftung bauen und die Antworten der Beschrifter zusammenführen (BESCHRIFTUNG.md).

  bogen <bilder.tsv> <reisesatz.tsv> <menschenprobe.tsv> <PNG-Ordner> <PNG-Ordner Menschenprobe> <Ziel>
      Pakete: fotos-1 (Reisefotos, Störer-Sammlung und Menschenprobe gemischt), fotos-2 (ein zufälliges Drittel davon für den zweiten
      Beschrifter, andere Reihenfolge), serien-1 und serien-2 (Fast-gleich-Paare).
  streit <Ziel von bogen> <Antworten> <reisesatz.tsv> <PNG-Ordner> <PNG-Ordner Menschenprobe>
      Bögen und Fragen für den dritten Beschrifter, wo zwei sich uneinig sind
  lesen <Ziel von bogen> <Antworten> <reisesatz.tsv> <menschenprobe.tsv> <Ausgabeordner>
      themen.tsv, paare.tsv, kappa.json und die Probe gegen Menschen

Auf den Bögen stehen neutrale Nummern (f0001 …), damit die Kennung die Herkunft nicht verrät; soll.json nennt je Paket Nummer und Kennung.
Antworten liegen als <Paket>.txt in einem Ordner: fotos-1-01.txt, fotos-2-01.txt, serien-1-01.txt, streit-fotos-01.txt. Jedes Paket muss genau die
Nummern aus soll.json enthalten, in derselben Reihenfolge; sonst bricht das Zusammenführen ab.
"""
import csv, json, sys
from pathlib import Path

from reisen_ziehen import los

THEMEN = ("meer berge seen wald sonne sehen archi kunst essen boote flug zug hund katze pferd vogel auto motorrad fahrrad blumen "
          "beleg ticket karte dokument schild mensch").split()
PAARE = ("ab", "bc", "ac")
ARTEN = (("fotos", THEMEN), ("serien", PAARE))
FELD, KOPF, JE_PAKET = 512, 34, 99


def satz(pfad):
    with open(pfad, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def male(felder, png, ziel):
    """Ein Bogen: drei mal drei Felder (Beschriftung, Bild-Kennung)."""
    from PIL import Image, ImageDraw, ImageFont
    s = Image.new("RGB", (3 * FELD, 3 * (FELD + KOPF)), "white")
    d, schrift = ImageDraw.Draw(s), ImageFont.load_default(26)
    for k, (text, bild) in enumerate(felder):
        x, y = k % 3 * FELD, k // 3 * (FELD + KOPF)
        with Image.open(png / f"{bild}.png") as im:
            d.text((x + 8, y + 2), text, fill="black", font=schrift)
            s.paste(im, (x + (FELD - im.width) // 2, y + KOPF + (FELD - im.height) // 2))
    s.save(ziel, quality=92)


def pakete(name, felder, png, ziel):
    """felder: Liste (Nummer, Kennung, Buchstabe, Bild); je Paket höchstens JE_PAKET Bilder. Rückgabe: Paket -> {Nummer: Kennung} in Reihenfolge."""
    soll = {}
    for p in range(0, len(felder), JE_PAKET):
        paket = f"{name}-{p // JE_PAKET + 1:02}"
        (ziel / paket).mkdir(parents=True, exist_ok=True)
        teil = felder[p:p + JE_PAKET]
        for b in range(0, len(teil), 9):
            male([(f"{n} {x}".strip(), i) for n, _, x, i in teil[b:b + 9]], png, ziel / paket / f"bogen-{b // 9 + 1:02}.jpg")
        soll[paket] = {n: k for n, k, _, _ in teil}
    return soll


def fotos(kennungen, buchstabe):
    return [(f"{buchstabe}{k + 1:04}", i, "", i) for k, i in enumerate(kennungen)]


def reihen(serien, namen, buchstabe):
    return [(f"{buchstabe}{k + 1:04}", s, x, i) for k, s in enumerate(namen) for x, i in zip("ABC", serien[s])]


def finder(*ordner):
    """Bild einer Kennung aus dem ersten Ordner, der es hat."""
    class Suche:
        def __truediv__(self, name):
            return next(p for o in ordner if (p := Path(o) / name).exists())
    return Suche()


def bogen(bilder, reisesatz, menschen, png, png_menschen, ziel):
    ziel, suche = Path(ziel), finder(png, png_menschen)
    da = {z["id"] for z in satz(bilder)}
    wer = [z["id"] for z in satz(bilder) if z["quelle"] in ("reise", "stoerer")] + [z["id"] for z in satz(menschen)]
    konto = {z["id"]: z["reise"] for z in satz(reisesatz)}
    # Das zweite Drittel: ganze Konten beim Reise-Satz, sonst einzelne Bilder
    konten = sorted(set(konto.values()), key=lambda r: los("zweit", r))
    zweit = set(konten[:len(konten) // 3])
    serien = {}
    for z in satz(reisesatz):
        if z["serie"] and z["id"] in da:
            serien.setdefault(z["serie"], []).append(z["id"])
    ganz = [s for s, b in serien.items() if len(b) == 3]
    soll = {}
    for nr in (1, 2):
        dabei = [i for i in wer if nr == 1 or (konto[i] in zweit if i in konto else los("zweit", i) % 3 == 0)]
        soll |= pakete(f"fotos-{nr}", fotos(sorted(dabei, key=lambda i: los(f"bogen-{nr}", i)), "fg"[nr - 1]), suche, ziel)
        namen = sorted((s for s in ganz if nr == 1 or konto[serien[s][0]] in zweit), key=lambda s: los(f"bogen-{nr}", s))
        soll |= pakete(f"serien-{nr}", reihen(serien, namen, "st"[nr - 1]), suche, ziel)
    (ziel / "soll.json").write_text(json.dumps(soll, indent=0))
    print({n: len(v) for n, v in soll.items()})


def antworten(ziel, ordner, name, felder):
    """Alle Antworten der Pakete `name`, streng gegen soll.json geprüft."""
    soll, aus = json.loads((Path(ziel) / "soll.json").read_text()), {}
    for paket in sorted(p for p in soll if p.startswith(name)):
        zeilen = [z.split() for z in (Path(ordner) / f"{paket}.txt").read_text(encoding="utf-8").splitlines() if z.strip()]
        if [z[0] for z in zeilen] != list(soll[paket]):
            fremd, fehlt = {z[0] for z in zeilen} - set(soll[paket]), set(soll[paket]) - {z[0] for z in zeilen}
            raise SystemExit(f"{paket}: Nummern passen nicht zum Bogen; fremd {sorted(fremd)[:5]}, fehlt {sorted(fehlt)[:5]}, Zeilen {len(zeilen)} von {len(soll[paket])}")
        for z in zeilen:
            werte = dict(t.split("=") for t in z[1:] if t != "-")
            if len(z) < 2 or not set(werte) <= set(felder) or not set(werte.values()) <= {"j", "u", "n"}:
                raise SystemExit(f"{paket}: {' '.join(z)}")
            aus[soll[paket][z[0]]] = werte
    return aus


def uneinig(eins, zwei, felder):
    return {i: [t for t in felder if eins[i].get(t, "n") != zwei[i].get(t, "n")] for i in sorted(set(eins) & set(zwei))
            if any(eins[i].get(t, "n") != zwei[i].get(t, "n") for t in felder)}


def fragen(ziel, ordner, art, felder):
    eins, zwei = antworten(ziel, ordner, f"{art}-1-", felder), antworten(ziel, ordner, f"{art}-2-", felder)
    return eins, zwei, uneinig(eins, zwei, felder)


def streit(ziel, ordner, reisesatz, png, png_menschen):
    ziel, serien = Path(ziel), {}
    soll = {n: v for n, v in json.loads((ziel / "soll.json").read_text()).items() if not n.startswith("streit")}
    for z in satz(reisesatz):
        if z["serie"]:
            serien.setdefault(z["serie"], []).append(z["id"])
    for art, felder in ARTEN:
        offen = fragen(ziel, ordner, art, felder)[2]
        folge = sorted(offen, key=lambda i: los("streit", i))
        neu = pakete(f"streit-{art}", fotos(folge, "h") if art == "fotos" else reihen(serien, folge, "u"), finder(png, png_menschen), ziel)
        for paket, nummern in neu.items():
            (ziel / paket / "fragen.txt").write_text("".join(f"{n} {' '.join(offen[k])}\n" for n, k in nummern.items()))
        soll |= neu
        print(art, "uneinig bei", len(offen))
    (ziel / "soll.json").write_text(json.dumps(soll, indent=0))


def kappa(paare):
    n = len(paare)
    gleich = sum(a == b for a, b in paare) / n
    a, b = sum(p[0] for p in paare) / n, sum(p[1] for p in paare) / n
    zufall = a * b + (1 - a) * (1 - b)
    return None if zufall == 1 else round((gleich - zufall) / (1 - zufall), 2)


def lesen(ziel, ordner, reisesatz, menschen, aus):
    aus, fertig, einig = Path(aus), {}, {}
    for art, felder in ARTEN:
        eins, zwei, offen = fragen(ziel, ordner, art, felder)
        drei = antworten(ziel, ordner, f"streit-{art}-", felder)
        if {i: set(t) for i, t in offen.items()} != {i: set(w) for i, w in drei.items()}:
            raise SystemExit(f"streit-{art}: beantwortet nicht genau die offenen Fragen")
        paare = {t: [(eins[i].get(t, "n") == "j", zwei[i].get(t, "n") == "j") for i in zwei] for t in felder}
        einig |= {t: kappa(p) for t, p in paare.items()} if art == "fotos" else {"serien": kappa([x for p in paare.values() for x in p])}
        print(art, len(eins), "doppelt", len(zwei), "uneinig", len(offen))
        for t in felder:
            print(f"  {t:9} ja {sum(v.get(t) == 'j' for v in eins.values()):4} unklar {sum(v.get(t) == 'u' for v in eins.values()):4}"
                  f"  doppelt ja {sum(a for a, _ in paare[t]):3}/{sum(b for _, b in paare[t]):3} Kappa {kappa(paare[t])}")
        for i, w in drei.items():
            eins[i] |= w
        fertig[art] = eins
    probe = {z["id"]: z for z in satz(menschen)}
    einig["menschen"] = {}
    for t in dict.fromkeys(z["thema"] for z in probe.values()):
        zaehle = lambda m: [sum(fertig["fotos"][i].get(t, "n") == x for i, z in probe.items() if z["thema"] == t and z["mensch"] == m) for x in "jun"]
        print("Probe gegen Menschen", t, "bestätigt (ja, unklar, nein)", zaehle("ja"), "verneint", zaehle("nein"))
        einig["menschen"][t] = [sum(zaehle("ja")[:2]), sum(zaehle("ja")), zaehle("nein")[0], sum(zaehle("nein"))]
    (aus / "kappa.json").write_text(json.dumps(einig, indent=0))
    with open(aus / "themen.tsv", "w") as f:
        f.write("id\tthemen\n")
        for i, w in sorted(fertig["fotos"].items()):
            if i not in probe:
                f.write(f"{i}\t{' '.join(f'{t}={w[t]}' for t in THEMEN if w.get(t, 'n') != 'n') or '-'}\n")
    serien = {}
    for z in satz(reisesatz):
        if z["serie"]:
            serien.setdefault(z["serie"], []).append(z)
    with open(aus / "paare.tsv", "w") as f:
        f.write("a\tb\tgleich\tgruppe\n")
        for s, w in sorted(fertig["serien"].items()):
            z = dict(zip("abc", serien[s]))
            for p in PAARE:
                f.write(f"{z[p[0]]['id']}\t{z[p[1]]['id']}\t{w.get(p, 'n')}\t{z[p[0]]['reise']}\n")


if __name__ == "__main__":
    {"bogen": bogen, "streit": streit, "lesen": lesen}[sys.argv[1]](*sys.argv[2:])
