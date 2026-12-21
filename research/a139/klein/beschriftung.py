#!/usr/bin/env python3
"""A139 klein: Bögen für die Beschriftung bauen und die Antworten der Beschrifter zusammenführen (BESCHRIFTUNG.md).

  bogen <reisesatz.tsv> <PNG-Ordner> <Ziel>    Pakete mit Bögen: fotos-1 (alle Reisefotos), fotos-2 (zufälliges Drittel der Konten für
                                               den zweiten Beschrifter, andere Reihenfolge), serien-1 und serien-2 (Fast-gleich-Paare)
  streit <Antworten> <Ziel> <PNG-Ordner> <reisesatz.tsv>  Bögen und Fragen für den dritten Beschrifter, wo zwei sich uneinig sind
  lesen <reisesatz.tsv> <Antworten> <Ziel>     themen.tsv, paare.tsv und Übereinstimmung je Thema

Antworten liegen als <Paket>.txt in einem Ordner: fotos-1-01.txt, fotos-2-01.txt, serien-1-01.txt, streit-fotos.txt, …
"""
import csv, sys
from pathlib import Path

from reisen_ziehen import los

THEMEN = ("meer berge seen wald sonne sehen archi kunst essen boote flug zug hund katze pferd vogel auto motorrad fahrrad blumen "
          "beleg ticket karte dokument schild mensch").split()
PAARE = ("ab", "bc", "ac")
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
    """felder: Liste (Beschriftung, Bild); je Paket höchstens JE_PAKET Bilder, dazu die Liste der Nummern in Reihenfolge."""
    for p in range(0, len(felder), JE_PAKET):
        ordner = ziel / f"{name}-{p // JE_PAKET + 1:02}"
        ordner.mkdir(parents=True, exist_ok=True)
        teil = felder[p:p + JE_PAKET]
        for b in range(0, len(teil), 9):
            male(teil[b:b + 9], png, ordner / f"bogen-{b // 9 + 1:02}.jpg")


def bogen(reisesatz, png, ziel):
    png, ziel = Path(png), Path(ziel)
    zeilen = [z for z in satz(reisesatz) if (png / f"{z['id']}.png").exists()]
    konten = sorted({z["reise"] for z in zeilen}, key=lambda r: los("zweit", r))
    zweit = set(konten[:len(konten) // 3])
    for nr in (1, 2):
        wer = [z for z in zeilen if nr == 1 or z["reise"] in zweit]
        fotos = sorted((z["id"] for z in wer if z["zweck"] == "motiv"), key=lambda i: los(f"bogen-{nr}", i))
        pakete(f"fotos-{nr}", [(i, i) for i in fotos], png, ziel)
        serien = {}
        for z in wer:
            if z["serie"]:
                serien.setdefault(z["serie"], []).append(z["id"])
        ganz = sorted((s for s, b in serien.items() if len(b) == 3), key=lambda s: los(f"bogen-{nr}", s))
        pakete(f"serien-{nr}", [(f"{s} {x}", i) for s in ganz for x, i in zip("ABC", serien[s])], png, ziel)


def antworten(ordner, name, felder):
    aus = {}
    for datei in sorted(Path(ordner).glob(f"{name}*.txt")):
        for nr, zeile in enumerate(datei.read_text(encoding="utf-8").splitlines(), 1):
            teile = zeile.split()
            if not teile:
                continue
            werte = dict(t.split("=") for t in teile[1:] if t != "-")
            if teile[0] in aus or not set(werte) <= set(felder) or not set(werte.values()) <= {"j", "u", "n"}:
                raise SystemExit(f"{datei.name}:{nr}: {zeile}")
            aus[teile[0]] = werte
    return aus


def uneinig(eins, zwei, felder):
    return {i: [t for t in felder if eins[i].get(t, "n") != zwei[i].get(t, "n")] for i in sorted(set(eins) & set(zwei))
            if any(eins[i].get(t, "n") != zwei[i].get(t, "n") for t in felder)}


def streit(ordner, ziel, png, reisesatz):
    ziel = Path(ziel)
    serien = {}
    for z in satz(reisesatz):
        if z["serie"]:
            serien.setdefault(z["serie"], []).append(z["id"])
    for art, felder in (("fotos", THEMEN), ("serien", PAARE)):
        fragen = uneinig(antworten(ordner, f"{art}-1-", felder), antworten(ordner, f"{art}-2-", felder), felder)
        bilder = [(i, i) for i in fragen] if art == "fotos" else [(f"{s} {x}", i) for s in fragen for x, i in zip("ABC", serien[s])]
        pakete(f"streit-{art}", bilder, Path(png), ziel)
        (ziel / f"streit-{art}-fragen.txt").write_text("".join(f"{i} {' '.join(t)}\n" for i, t in fragen.items()))
        print(art, "uneinig bei", len(fragen))


def kappa(paare):
    n = len(paare)
    gleich = sum(a == b for a, b in paare) / n
    a, b = sum(p[0] for p in paare) / n, sum(p[1] for p in paare) / n
    zufall = a * b + (1 - a) * (1 - b)
    return None if zufall == 1 else round((gleich - zufall) / (1 - zufall), 2)


def lesen(reisesatz, ordner, ziel):
    ziel, zeilen = Path(ziel), satz(reisesatz)
    fertig = {}
    for art, felder in (("fotos", THEMEN), ("serien", PAARE)):
        eins, zwei, drei = (antworten(ordner, n, felder) for n in (f"{art}-1-", f"{art}-2-", f"streit-{art}"))
        fragen = uneinig(eins, zwei, felder)
        if set(fragen) - set(drei):
            raise SystemExit(f"{art}: {len(set(fragen) - set(drei))} Uneinigkeiten ohne dritte Antwort")
        print(art, len(eins), "doppelt", len(set(eins) & set(zwei)), "uneinig", len(fragen))
        for t in felder:
            p = [(eins[i].get(t, "n") == "j", zwei[i].get(t, "n") == "j") for i in set(eins) & set(zwei)]
            print(f"  {t:9} ja {sum(v.get(t) == 'j' for v in eins.values()):4} unklar {sum(v.get(t) == 'u' for v in eins.values()):4}"
                  f"  doppelt ja {sum(a for a, _ in p):3}/{sum(b for _, b in p):3} Kappa {kappa(p) if p else None}")
        for i, felder_offen in fragen.items():
            for t in felder_offen:
                eins[i][t] = drei[i].get(t, "n")
        fertig[art] = eins
    with open(ziel / "themen.tsv", "w") as f:
        f.write("id\tthemen\n")
        for i, w in sorted(fertig["fotos"].items()):
            f.write(f"{i}\t{' '.join(f'{t}={w[t]}' for t in THEMEN if w.get(t, 'n') != 'n') or '-'}\n")
    serien = {}
    for z in zeilen:
        if z["serie"]:
            serien.setdefault(z["serie"], []).append(z)
    with open(ziel / "paare.tsv", "w") as f:
        f.write("a\tb\tgleich\tgruppe\n")
        for s, w in sorted(fertig["serien"].items()):
            z = dict(zip("abc", serien[s]))
            for p in PAARE:
                f.write(f"{z[p[0]]['id']}\t{z[p[1]]['id']}\t{w.get(p, 'n')}\t{z[p[0]]['reise']}\n")


if __name__ == "__main__":
    {"bogen": bogen, "streit": streit, "lesen": lesen}[sys.argv[1]](*sys.argv[2:])
