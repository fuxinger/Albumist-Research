#!/usr/bin/env python3
"""A139 klein: Übereinstimmung zweier Beschriftungen je Thema (Cohens Kappa) und die Liste der Uneinigkeiten.

Kappa zählt „ja“ gegen „nicht ja“ (unklar gilt als nicht ja); dazu Kappa nur über Fotos, bei denen keiner „unklar“ sagt.
Aufruf: python3 uebereinstimmung.py <Beschriftung 1> <Beschriftung 2> [Ausgabe Uneinige]
"""
import sys

THEMEN = ("meer berge seen wald sonne sehen archi kunst essen boote flug zug hund katze pferd vogel auto motorrad fahrrad blumen "
          "beleg ticket karte dokument schild mensch").split()


def lies(pfad):
    aus = {}
    for nr, zeile in enumerate(open(pfad, encoding="utf-8"), 1):
        teile = zeile.split()
        if not teile:
            continue
        werte = dict(t.split("=") for t in teile[1:] if t != "-")
        if teile[0] in aus or not set(werte) <= set(THEMEN) or not set(werte.values()) <= {"j", "u"}:
            raise SystemExit(f"{pfad}:{nr}: {zeile.strip()}")
        aus[teile[0]] = werte
    return aus


def kappa(paare):
    n = len(paare)
    if not n:
        return None
    gleich = sum(a == b for a, b in paare) / n
    a, b = sum(p[0] for p in paare) / n, sum(p[1] for p in paare) / n
    zufall = a * b + (1 - a) * (1 - b)
    return None if zufall == 1 else (gleich - zufall) / (1 - zufall)


def main():
    x, y = lies(sys.argv[1]), lies(sys.argv[2])
    if set(x) != set(y):
        raise SystemExit("verschiedene Fotos")
    f = lambda k: "   –" if k is None else f"{k:.2f}"
    print(f"{len(x)} Fotos\nThema     ja1 ja2 u1 u2 beide-ja ja/nein-Streit Kappa Kappa-ohne-unklar")
    streit = []
    for t in THEMEN:
        paar = [(x[i].get(t, "n"), y[i].get(t, "n")) for i in sorted(x)]
        hart = sum({a, b} == {"j", "n"} for a, b in paar)
        streit += [(i, t, x[i].get(t, "n"), y[i].get(t, "n")) for i in sorted(x) if x[i].get(t, "n") != y[i].get(t, "n")]
        print(f"{t:9} {sum(a == 'j' for a, _ in paar):3} {sum(b == 'j' for _, b in paar):3} {sum(a == 'u' for a, _ in paar):2} {sum(b == 'u' for _, b in paar):2}"
              f" {sum(a == b == 'j' for a, b in paar):8} {hart:14} {f(kappa([(a == 'j', b == 'j') for a, b in paar]))}"
              f"  {f(kappa([(a == 'j', b == 'j') for a, b in paar if 'u' not in (a, b)]))}")
    alle = [(x[i].get(t, "n") == "j", y[i].get(t, "n") == "j") for i in x for t in THEMEN]
    print(f"alle Themen zusammen: Kappa {kappa(alle):.2f}, uneinige Felder {len(streit)} auf {len({s[0] for s in streit})} Fotos")
    if len(sys.argv) > 3:
        open(sys.argv[3], "w").write("".join("\t".join(s) + "\n" for s in streit))


if __name__ == "__main__":
    main()
